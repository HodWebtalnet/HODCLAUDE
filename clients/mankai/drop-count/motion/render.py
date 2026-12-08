# "Drop count" reel renderer (black water tank). Usage: python3 -I render.py <raw60.mp4> <fonts_dir> <logo.png> <out.mp4> <cfg.json>
# Text standard follows ../reference-video/STYLE.md (pill sizes, line pitch, end-card spacing).
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
SRC, FD, LOGO, OUT, CF = sys.argv[1:6]; CFG = json.load(open(CF))
SW, SH = CFG["src_size"]; SFPS = 60
W, H, FPS = 720, 1280, 30
GREEN, LIME, WHITE = (0, 67, 18), (192, 249, 110), (255, 255, 255)
FH = lambda s: ImageFont.truetype(f"{FD}/Manhattan-650.ttf", s)
FB = lambda s: ImageFont.truetype(f"{FD}/SimonaPro-Medium.ttf", s)
def eo(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def eio(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def eo2(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 2              # gentle deceleration
EASE = {"eo": eo, "eio": eio, "eo2": eo2, "lin": lambda u: u, None: None}
SEG = [(n, d, a, b, EASE[e]) for n, d, a, b, e in CFG["seg"]]
T0 = {}; t = 0
for s in SEG: T0.setdefault(s[0], t); t += s[1]
TOTAL = t
def seg_at(t):
    a = 0
    for s in SEG:
        if t < a + s[1]: return s, (t - a) / s[1], a
        a += s[1]
    return SEG[-1], 1.0, a - SEG[-1][1]
KX, KY = [], []; _a = 0
for _s in SEG:
    if _s[2] is not None:
        if not KX: KX.append(_a); KY.append(_s[2])
        KX.append(_a + _s[1]); KY.append(_s[3])
    _a += _s[1]
KX, KY = np.array(KX), np.array(KY); _d = np.diff(KY) / np.diff(KX)
_m = np.concatenate([[_d[0]], [(0 if a * b <= 0 else 2 / (1 / a + 1 / b)) for a, b in zip(_d[:-1], _d[1:])], [_d[-1]]])
LIN = lambda u: u
def src_time(t):
    s, u, _ = seg_at(t)
    if s[2] is None: return None
    if CFG.get("hard_cuts"): return s[2] + (s[3] - s[2]) * (s[4] or LIN)(u)
    i = min(max(np.searchsorted(KX, t) - 1, 0), len(KX) - 2); h = KX[i + 1] - KX[i]; x = (t - KX[i]) / h
    h00, h10, h01, h11 = 2*x**3 - 3*x**2 + 1, x**3 - 2*x**2 + x, -2*x**3 + 3*x**2, x**3 - x**2
    return float(h00 * KY[i] + h10 * h * _m[i] + h01 * KY[i + 1] + h11 * h * _m[i + 1])
ITEMS = ["tomato", "hummus", "parsley", "walnut", "oats", "turmeric", "spoon"]
_ts = np.arange(T0["tomato"], T0["mosaic"] - 0.001, 1 / 120); _ss = np.array([src_time(x) for x in _ts])
LAND = {k: float(_ts[np.argmax(_ss >= CFG["land_src"][k])]) for k in ITEMS}
P = {k: tuple(v) for k, v in CFG["points"].items()}
Z0, ZP, ZS = CFG.get("zoom", [1.06, 0.04, 1.2]); CY = CFG.get("cy", 0.0)
def zoom(t):                                                         # very slow drift-in per shot, never a punch
    s, u, a = seg_at(t); return Z0 + ZP * u
class Reader:
    def __init__(s): s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); s.buf = {}; s.n = -1
    def get(s, i):
        while s.n < i:
            b = s.p.stdout.read(SW * SH * 3)
            if not b: break
            s.n += 1; s.buf[s.n] = np.frombuffer(b, np.uint8).reshape(SH, SW, 3)
            for k in [k for k in s.buf if k < s.n - 40]: del s.buf[k]
        return s.buf.get(min(i, s.n), s.buf[max(s.buf)])
R = Reader()
POPS = CFG.get("pops", [])                                          # hard cuts in the source -> soft dissolve
GR = CFG.get("grade")                                               # olive/yellow -> deep Mankai green in the hero shot
def recolor(img, st):
    if not GR or st < GR["t0"] or st >= GR.get("t1", 1e9): return img
    a = np.asarray(img).astype(np.float32) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(-1); mn = a.min(-1); c = mx - mn + 1e-6
    h = np.where(mx == r, ((g - b) / c) % 6, np.where(mx == g, (b - r) / c + 2, (r - g) / c + 4)) * 60
    sat = c / (mx + 1e-6)
    m = np.clip((h - GR["hue"][0]) / 8, 0, 1) * np.clip((GR["hue"][1] - h) / 8, 0, 1) * np.clip((sat - 0.12) / 0.1, 0, 1)
    v = mx * GR["v"]; s2 = np.clip(sat * 1.15, 0, 1); hh = GR["to_hue"] / 60
    x = v * s2 * (1 - abs(hh % 2 - 1)); cc = v * s2; base = v - cc               # hue fixed in the 60-120 sector
    col = np.stack([base + x, base + cc, base + 0 * x], -1) if 1 <= hh < 2 else np.stack([base + cc, base + x, base], -1)
    out = a * (1 - m[..., None]) + col * m[..., None]
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
def frame_at(st, dt):
    for pt in POPS:
        w = 0.2
        if abs(st - pt) < w:
            return Image.blend(_frame(pt - w - 0.02, dt), _frame(max(st, pt + 0.04), dt), eio((st - pt + w) / (2 * w)))
    return _frame(st, dt)
FLOOR = [0]                                                         # first source frame of the current shot
def _frame(st, dt):
    i = int(round(st * SFPS)); n = int(min(8, max(1, round(dt * SFPS))))
    return recolor(Image.fromarray(np.mean([R.get(max(FLOOR[0], i - k)).astype(np.float32) for k in range(n)], 0).astype(np.uint8)), st)
def crop_zoom(img, z, cy=0.5):
    z = max(z, 1.0); w, h = img.size; cw, ch = w / z, h / z
    x0 = (w - cw) / 2; y0 = min(max(cy * h - ch / 2, 0), h - ch)
    return img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
def to_out(p, z):
    cw, ch = SW / z, SH / z; x0, y0 = (SW - cw) / 2, min(max(CY * SH - ch / 2, 0), SH - ch)
    return ((p[0] - x0) * W / cw, (p[1] - y0) * H / ch)
# ---- text (STYLE.md) ----
def pill(d, txt, font, y, t_in, t, fg=GREEN, bg=(255, 255, 255, 235), pad=(22, 12)):
    a = eo((t - t_in) / 0.28)
    if a <= 0: return
    dy = int(12 * (1 - a)); bb = d.textbbox((0, 0), txt, font=font, direction="rtl", language="he"); tw = bb[2] - bb[0]
    ph = int(font.size * 1.05) + 2 * pad[1]; x = (W - tw) // 2; top = y + dy; cy = top + ph / 2
    if bg[3] > 0: d.rounded_rectangle([x - pad[0], top, x + tw + pad[0], top + ph], radius=ph // 2, fill=bg[:3] + (int(bg[3] * a),))
    d.text((x - bb[0], cy - (bb[1] + bb[3]) / 2), txt, font=font, fill=fg + (int(255 * a),), direction="rtl", language="he")
def build(d, f, y, steps, t):
    cur = None
    for k, (key, txt) in enumerate(steps):
        if t >= LAND[key] - 0.15: cur = (LAND[key] - 0.15, txt)
    if cur: pill(d, cur[1], f, y, cur[0], t)
def text_layer(t):
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    if t < T0["tomato"] + 0.1:
        for k, ln in enumerate(["בלי לבדוק,", "כמה צמחים שונים", "אכלתם השבוע?"]): pill(d, ln, FH(50), 470 + k * 92, 0.15 + k * 0.18, t)
    elif t < T0["spoon"] - 0.4:
        f = FH(44)
        build(d, f, 70, [("tomato", "עגבנייה,"), ("hummus", "עגבנייה, חומוס,"), ("parsley", "עגבנייה, חומוס, פטרוזיליה.")], t)
        build(d, f, 150, [("walnut", "אגוזים,"), ("oats", "אגוזים, שיבולת שועל,"), ("turmeric", "אגוזים, שיבולת שועל, כורכום.")], t)
    elif t < T0["spoon"]: pass                                          # half-second breath before the hero
    elif t < T0["stir"]:
        pill(d, "ועוד צמח אחד", FH(44), 70, T0["spoon"] + 0.2, t); pill(d, "שנכנס בכפית.", FH(44), 150, T0["spoon"] + 0.5, t)
    elif t < T0["mosaic"]:
        pill(d, "כ-60 רכיבי תזונה", FH(44), 70, T0["stir"] + 0.15, t); pill(d, "בכפית אחת ביום.", FH(44), 150, T0["stir"] + 0.45, t)
    elif t < T0["end"] - 0.3:
        pill(d, "כמה יצא לכם?", FH(44), 70, T0["mosaic"] + 0.25, t); pill(d, "כתבו את המספר שלכם בתגובות.", FH(44), 150, T0["mosaic"] + 0.55, t)
    return L
# ---- odometer counter (left, inside Reels safe zone) ----
OX, OY, OH = 118, 380, 150                                          # centre x/y, window height
def counter(d, L, t):
    n = sum(1 for k in ITEMS if t >= LAND[k]); last = max([LAND[k] for k in ITEMS if t >= LAND[k]], default=-9)
    dur = 0.6 if n == 7 else 0.33; u = eio((t - last) / dur); f = FH(150 if n < 7 else int(150 + 18 * eo((t - last) / 0.8)))
    lay = Image.new("RGBA", (W, H)); dl = ImageDraw.Draw(lay)
    def digit(sx, dy):
        bb = dl.textbbox((0, 0), sx, font=f); x = OX - (bb[0] + bb[2]) / 2; y = OY - (bb[1] + bb[3]) / 2 + dy
        dl.text((x, y), sx, font=f, fill=LIME + (255,), stroke_width=4, stroke_fill=GREEN + (255,))
    if u < 1 and n > 0: digit(str(n - 1), -OH * u); digit(str(n), OH * (1 - u))
    else: digit(str(n), 0)
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).rectangle([0, OY - OH / 2, 260, OY + OH / 2], fill=255)
    lay.putalpha(Image.composite(lay.getchannel("A"), Image.new("L", (W, H)), m)); L.alpha_composite(lay)
# ---- mosaic of the 7 (vertical strips sliding in right-to-left) ----
STILLS = {}
def grab(st):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(st), "-i", SRC, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return recolor(Image.fromarray(np.frombuffer(b, np.uint8).reshape(SH, SW, 3)), st).resize((W, H), Image.LANCZOS)
def mosaic(t):
    if not STILLS:
        for k, n in enumerate(ITEMS): STILLS[n] = grab(CFG["stills"][n])
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); sw = W / 7
    for k, n in enumerate(ITEMS):                                   # k=0 lands at the right edge (RTL)
        u = eio((t - T0["mosaic"] - k * 0.12) / 0.45)
        if u <= 0: continue
        x0 = int(W - (k + 1) * sw); cx = CFG["points"][n][0] * W / SW
        strip = STILLS[n].crop((int(cx - sw / 2), 0, int(cx + sw / 2), H)).convert("RGBA")
        strip.putalpha(int(255 * u)); im.alpha_composite(strip, (x0 + int(30 * (1 - u)), 0))
    g = T0["end"] - 0.5                                                 # strips turn Mankai green right-to-left
    for k in range(7):
        v = eio((t - g - k * 0.05) / 0.3)
        if v > 0: im.alpha_composite(Image.new("RGBA", (int(sw) + 2, H), GREEN + (int(255 * v),)), (int(W - (k + 1) * sw), 0))
    return im
# ---- end card ----
LG = Image.open(LOGO).convert("RGBA"); LG = LG.crop(LG.getbbox())
def end_card(t):
    u = t - T0["end"]; im = Image.new("RGBA", (W, H), GREEN + (255,)); d = ImageDraw.Draw(im)
    s = 0.9 + 0.1 * eo(u / 0.6); lw = int(460 * s); lh = int(LG.height * lw / LG.width)
    lg = LG.resize((lw, max(lh, 1)), Image.LANCZOS); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * eo(u / 0.5))))
    im.alpha_composite(lg, ((W - lw) // 2, 380 - lh // 2)); f = FH(62)
    pill(d, "כמה צמחים", f, 524, T0["end"] + 0.35, t, fg=WHITE, bg=(0, 0, 0, 0))
    pill(d, "כבר צרכתם השבוע?", f, 590, T0["end"] + 0.55, t, fg=LIME, bg=(0, 0, 0, 0))
    pill(d, "100% ירק מנקאי טבעי · גדל בקיבוץ בארי", FB(22), H - 210, T0["end"] + 0.75, t, fg=(220, 235, 220), bg=(0, 0, 0, 0), pad=(14, 6))
    return im
# ---- render ----
b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(CFG.get("empty_t", 0.5)), "-i", SRC, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
EMPTY = Image.fromarray(np.frombuffer(b, np.uint8).reshape(SH, SW, 3))
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-vf", "unsharp=5:5:0.5", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
prev = 0.0
for i in range(int(round(TOTAL * FPS))):
    t = i / FPS; s, u, a = seg_at(t)
    if s[0] == "intro":
        st = CFG["intro_src"][0] + (CFG["intro_src"][1] - CFG["intro_src"][0]) * t / s[1]
        base = crop_zoom(frame_at(st, 1 / 60), Z0, 0.5).convert("RGBA")
    elif s[0] == "end": base = end_card(t)
    elif s[0] == "mosaic": base = mosaic(t)
    else:
        FLOOR[0] = int(math.ceil(s[2] * SFPS)) if CFG.get("hard_cuts") else 0
        st = src_time(t); dt = abs(st - prev) if abs(st - prev) < 0.2 else (s[3] - s[2]) / s[1] / FPS; prev = st; z = zoom(t)
        base = crop_zoom(frame_at(st, dt), z, 0.5).convert("RGBA")
    if s[0] != "end":
        base.alpha_composite(text_layer(t))
        if t < T0["end"] - 0.5: counter(None, base, t)
    enc.stdin.write(base.convert("RGB").tobytes())
enc.stdin.close(); enc.wait()
print(json.dumps({"total": round(TOTAL, 2), "land": {k: round(v, 2) for k, v in LAND.items()}, "end": round(T0["end"], 2)}))
