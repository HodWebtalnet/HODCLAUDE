# Study-typography edit (DIRECT-PLUS texts, 5 typography blocks) of the Mankai reference video. Usage: python3 -I render.py <raw60.mp4> <fonts_dir> <logo.png> <out.mp4>
import sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, FD, LOGO, OUT = sys.argv[1:5]
import json
CFG = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}   # optional per-source config (see motion/hq.json)
SW, SH, SFPS = CFG.get("src_size", [496, 864]) + [60]          # source (interpolated)
W, H, FPS = 720, 1280, 30            # output
GREEN, LIME = (0, 67, 18), (192, 249, 110)
FH = lambda s: ImageFont.truetype(f"{FD}/Manhattan-650.ttf", s)
FB = lambda s: ImageFont.truetype(f"{FD}/SimonaPro-Medium.ttf", s)
FS = lambda s: ImageFont.truetype(f"{FD}/SimonaPro-Bold.ttf", s)       # body copy / small texts (Manhattan = headlines only)
def fit(txt, size=40, maxw=600):                                     # largest Simona size <= size that fits the frame
    while size > 24:
        f = FS(size); bb = f.getbbox(txt, direction="rtl", language="he")
        if bb[2] - bb[0] <= maxw: return f
        size -= 1
    return FS(size)

def eo(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3            # ease-out cubic
def eio(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)         # smoothstep
def back(u): u = min(max(u, 0), 1); c = 1.7; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2

# ---- timeline: (name, out_dur, src_a, src_b, ease) ----
SEG = [("intro", 1.7, None, None, None), ("walnut", 1.3, 0.0, 1.6, eo), ("skip", 0.35, 1.6, 3.7, eio),
       ("tea", 1.4, 3.7, 5.8, eio), ("glass", 1.1, 5.8, 6.7, eo), ("skip", 0.3, 6.7, 7.9, eio),
       ("plate", 1.0, 7.9, 8.9, eo), ("salad", 0.9, 8.9, 10.0, eo), ("shoes", 1.1, 10.0, 11.4, eo),
       ("pull", 3.2, 11.4, 14.6, eio), ("wipe", 0.45, 14.6, 14.9, eio), ("end", 2.6, None, None, None)]
EASE = {"eo": eo, "eio": eio, None: None}
if "seg" in CFG: SEG = [(n, d, a, b, EASE[e]) for n, d, a, b, e in CFG["seg"]]
T0 = {}; t = 0
for s in SEG: T0.setdefault(s[0], t); s_ = s; t += s[1]
TOTAL = t
def seg_at(t):
    a = 0
    for s in SEG:
        if t < a + s[1]: return s, (t - a) / s[1], a
        a += s[1]
    return SEG[-1], 1.0, a - SEG[-1][1]
KX, KY = [], []
_a = 0
for _s in SEG:
    if _s[2] is not None:
        if not KX: KX.append(_a); KY.append(_s[2])
        KX.append(_a + _s[1]); KY.append(_s[3])
    _a += _s[1]
KX, KY = np.array(KX), np.array(KY)
_d = np.diff(KY) / np.diff(KX)
_m = np.concatenate([[_d[0]], [(0 if a * b <= 0 else 2 / (1 / a + 1 / b)) for a, b in zip(_d[:-1], _d[1:])], [_d[-1]]])
def src_time(t):
    s, u, _ = seg_at(t)
    if s[2] is None: return None
    i = min(max(np.searchsorted(KX, t) - 1, 0), len(KX) - 2)
    h = KX[i + 1] - KX[i]; x = (t - KX[i]) / h
    h00, h10, h01, h11 = 2*x**3 - 3*x**2 + 1, x**3 - 2*x**2 + x, -2*x**3 + 3*x**2, x**3 - x**2
    return float(h00 * KY[i] + h10 * h * _m[i] + h01 * KY[i + 1] + h11 * h * _m[i + 1])
LAND = {"walnut": T0["walnut"] + 0.85, "tea": T0["tea"] + 0.95, "glass": T0["glass"] + 0.6, "plate": T0["plate"] + 0.65,
        "salad": T0["salad"] + 0.6, "shoes": T0["shoes"] + 0.7}
if "land_src" in CFG:                                                # output time at which each item lands
    _ts = np.arange(T0["walnut"], T0["ext"] - 0.01, 1 / 120)
    _ss = np.array([src_time(x) for x in _ts])
    LAND = {k: float(_ts[np.argmax(_ss >= v)]) for k, v in CFG["land_src"].items()}
POPS = CFG.get("pops", [])                                           # hard cuts in the source, dissolved over

# ---- camera zoom ----
Z0, ZP, ZS = CFG.get("zoom", [1.12, 0.06, 1.3]); CY = CFG.get("cy", 0.5)   # CY: vertical anchor of the push-in (0 = top)
def zoom(t):
    if t < T0["walnut"]: return 1.0
    zp = Z0 + ZP * eio((t - T0["walnut"]) / (T0["pull"] - T0["walnut"]))          # slow steady push-in
    if t < T0["walnut"] + 0.6: zp = ZS - (ZS - zp) * eio((t - T0["walnut"]) / 0.6)   # soft settle after intro
    z = zp
    if t >= T0["pull"]: z = 1 + (Z0 + ZP - 1) * (1 - eio((t - T0["pull"]) / 2.0))
    return z

# ---- source reader (monotonic) ----
class Reader:
    def __init__(s):
        s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        s.buf = {}; s.n = -1
    def get(s, i):
        while s.n < i:
            b = s.p.stdout.read(SW * SH * 3)
            if not b: break
            s.n += 1; s.buf[s.n] = np.frombuffer(b, np.uint8).reshape(SH, SW, 3)
            for k in [k for k in s.buf if k < s.n - 40]: del s.buf[k]
        return s.buf.get(min(i, s.n), s.buf[max(s.buf)])
R = Reader()
def frame_at(st, dt_src):
    for pt in POPS:                                                  # soft dissolve across a pop in the source
        w = 0.18
        if abs(st - pt) < w:
            k = eio((st - pt + w) / (2 * w)); fa = _frame(pt - w - 0.02, dt_src); fb = _frame(max(st, pt + 0.04), dt_src)
            return Image.blend(fa, fb, k)
    return _frame(st, dt_src)
def _frame(st, dt_src):
    i = int(round(st * SFPS)); n = int(min(8, max(1, round(dt_src * SFPS))))   # motion blur when fast
    fr = [R.get(max(0, i - k)).astype(np.float32) for k in range(n)][::-1]
    return Image.fromarray(np.mean(fr, axis=0).astype(np.uint8))

EMPTY = None
OPEN = sys.argv[7] if len(sys.argv) > 7 else None                    # opening glass shot (still image or clip)
_op = None; _ol = [None]
def open_frame(t):
    global _op
    if OPEN.endswith((".png", ".jpg")):
        if _ol[0] is None: _ol[0] = Image.open(OPEN).convert("RGB").resize((W, H), Image.LANCZOS)
        return _ol[0]
    if _op is None:
        _op = subprocess.Popen(["ffmpeg", "-v", "error", "-i", OPEN, "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    b = _op.stdout.read(W * H * 3)
    if len(b) == W * H * 3: _ol[0] = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    return _ol[0]
LAST_OPEN = [None]
def crop_zoom(img, z, cx=0.5, cy=0.5):
    z = max(z, 1.0); w, h = img.size; cw, ch = w / z, h / z
    x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = min(max(cy * h - ch / 2, 0), h - ch)
    return img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))

# ---- text ----
def pill(d, txt, font, y, t_in, t, fg=GREEN, bg=(255, 255, 255, 235), pad=(22, 10), t_out=None):
    a = eo((t - t_in) / 0.28)
    if t_out is not None: a *= 1 - eio((t - t_out) / 0.25)
    if a <= 0: return
    dy = int(12 * (1 - a))
    bb = d.textbbox((0, 0), txt, font=font, direction="rtl", language="he")
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    ph = int(font.size * 1.05) + 2 * pad[1]                 # fixed capsule height per font size
    x = (W - tw) // 2; top = y + dy; cy = top + ph / 2      # ink centred exactly in the capsule
    if bg[3] > 0: d.rounded_rectangle([x - pad[0], top, x + tw + pad[0], top + ph], radius=ph // 2,
                        fill=bg[:3] + (int(bg[3] * a),))
    d.text((x - bb[0], cy - (bb[1] + bb[3]) / 2), txt, font=font, fill=fg + (int(255 * a),), direction="rtl", language="he")
T1 = ["כולסטרול גבוה?", "מה תזונה יכולה לשנות?"]
T2 = ["במחקר הבינלאומי DIRECT-PLUS", "השוו החוקרים בין", "שלוש גישות תזונתיות:"]
T2B = ["• תזונה בריאה", "• תזונה ים־תיכונית", "• תזונה ים־תיכונית ירוקה"]
INTRO_A = CFG.get("intro_a", 3.4)                                    # T1 hold, then T2 on the same table shot
# type standard (720x1280, copied from the client's reference frames): body pills Simona Bold 29 (capsule 50, gap 11),
# opening title Simona Bold 40 (capsule 62, gap 10), headline Simona Black 35, item labels Simona Bold 25.
# Safe zone for Reels/TikTok UI: nothing above y=140 or below y=990.
FT, FBODY, FHEAD = FS(40), FS(29), ImageFont.truetype(f"{FD}/SimonaPro-Black.ttf", 35)
STEP = 61
WHITE_PILL, GREEN_PILL = (255, 255, 255, 240), GREEN + (240,)
def bp(d, ln, y, t_in, t, t_out=None, hi=False, font=None):
    pill(d, ln, font or FBODY, y, t_in, t, fg=LIME if hi else GREEN, bg=GREEN_PILL if hi else WHITE_PILL, t_out=t_out)
RES = ["לאחר שישה חודשים, הירידה הגדולה ביותר", "ברמות הכולסטרול הרע (LDL) נצפתה", "בקבוצת התזונה הים־תיכונית הירוקה."]
MSG = ["המחקר מדגיש את הפוטנציאל", "הטמון בשינוי הרגלי התזונה", "ואורח החיים", "לשיפור מדדי בריאות הלב."]
EXT_T = {}                                                           # filled after tracking is loaded
def text_layer(t):
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    if t < T0["walnut"]:                                             # opening glass shot: title on screen from frame one
        to = T0["walnut"] - 0.5
        pill(d, T1[0], FT, 374, 0.0, t + 1, t_out=INTRO_A)
        pill(d, T1[1], FT, 446, 0.0, t + 1, t_out=INTRO_A)
        t2 = INTRO_A + 0.35; y0 = 300
        for k, ln in enumerate(T2): bp(d, ln, y0 + k * STEP, t2 + k * 0.18, t, t_out=to)
        for k, ln in enumerate(T2B): bp(d, ln, y0 + 14 + (k + 3) * STEP, t2 + 0.9 + k * 0.35, t, t_out=to, hi=k == 2)
    elif t < T0["salad"]:                                            # lower band (inside the safe zone) is empty cloth here
        to = T0["salad"] - 0.3
        bp(d, "התזונה הים־תיכונית הירוקה כללה", 800, T0["walnut"] + 0.25, t, t_out=to)
        bp(d, "מנקאי, תה ירוק ואגוזי מלך,", 800 + STEP, LAND["glass"] + 0.05, t, t_out=to)
        bp(d, "לצד הפחתת צריכת בשר.", 800 + 2 * STEP, LAND["plate"] + 0.1, t, t_out=to)
    elif t < T0["ext"]:                                              # top-left corner: clear of the tea cup and walnuts
        for k, ln in enumerate(["כל הקבוצות שילבו", "פעילות גופנית."]):
            pill_at(d, ln, FBODY, 205, 140 + k * STEP, LAND["shoes"] + k * 0.15, t, t_out=T0["pull"] + 0.45)
    else:                                                            # rising camera: each line comes in once the cloth under it is free
        e = T0["ext"]; X = EXT_T
        pill(d, "ומה גילו החוקרים?", FHEAD, 140, e + X["title"], t, t_out=e + X["msg"] - 0.35)
        for k, ln in enumerate(RES):
            bp(d, ln, X["res_y"][k], e + X["res"][k], t, t_out=e + X["msg"] - 0.35 + 0.05 * k, hi=k == 2)
        for k, ln in enumerate(MSG):
            bp(d, ln, 140 + k * STEP, e + X["msg"] + 0.2 * k, t, hi=k == 3)
    return L
def pill_at(d, txt, font, cx, y, t_in, t, t_out=None):               # white capsule centred on x=cx
    a = eo((t - t_in) / 0.28)
    if t_out is not None: a *= 1 - eio((t - t_out) / 0.25)
    if a <= 0: return
    bb = d.textbbox((0, 0), txt, font=font, direction="rtl", language="he"); tw = bb[2] - bb[0]
    ph = int(font.size * 1.05) + 20; top = y + int(12 * (1 - a)); x = cx - tw // 2
    d.rounded_rectangle([x - 22, top, x + tw + 22, top + ph], radius=ph // 2, fill=(255, 255, 255, int(240 * a)))
    d.text((x - bb[0], top + ph / 2 - (bb[1] + bb[3]) / 2), txt, font=font, fill=GREEN + (int(255 * a),), direction="rtl", language="he")
# ---- green typography cards (result / message) ----
CARDS = {"res": [("לאחר שישה חודשים,", 0), ("הירידה הגדולה ביותר", 1), ("ברמות הכולסטרול הרע (LDL)", 0),
                 ("נצפתה בקבוצת התזונה", 0), ("הים־תיכונית הירוקה.", 1)],
         "msg": [("המחקר מדגיש את הפוטנציאל", 0), ("הטמון בשינוי הרגלי התזונה", 0), ("ואורח החיים לשיפור", 0), ("מדדי בריאות הלב.", 1)]}
def card(t, name):
    im = Image.new("RGBA", (W, H), GREEN + (255,)); d = ImageDraw.Draw(im); f = FH(54); rows = CARDS[name]
    if name == "res": pill(d, "ומה גילו החוקרים?", FH(50), 70, -1, t)
    y0 = 600 - (len(rows) - 1) * 72 // 2 - 30
    for k, (ln, hi) in enumerate(rows):
        pill(d, ln, f, y0 + k * 72, T0[name] + 0.2 + k * 0.22, t, fg=LIME if hi else (255, 255, 255), bg=(0, 0, 0, 0))
    if name == "res": disclaimer(d, t, T0[name] + 0.8, (220, 235, 220), (0, 0, 0, 0))
    return im
def disclaimer(d, t, t_in, fg, bg):
    f = FB(20)
    for k, ln in enumerate(["מבוסס על מחקר DIRECT-PLUS של אוניברסיטת בן-גוריון.", "המחקר בחן תוכנית תזונה ואורח חיים כוללת ולא את המוצר לבדו."]):
        pill(d, ln, f, 926 + k * 32, t_in, t, fg=fg, bg=bg, pad=(14, 6))

# ---- connecting lines (source coords) ----
P = {k: tuple(v) for k, v in CFG.get("points", {"walnut": (138, 205), "tea": (352, 195), "glass": (98, 358), "plate": (298, 425), "salad": (140, 625), "shoes": (350, 700)}).items()}
E = [("walnut", "tea"), ("walnut", "glass"), ("tea", "plate"), ("glass", "plate"), ("glass", "salad"), ("plate", "salad"), ("plate", "shoes"), ("salad", "shoes")]
def to_out(p, z):
    cw, ch = SW / z, SH / z; x0, y0 = (SW - cw) / 2, min(max(CY * SH - ch / 2, 0), SH - ch)
    return ((p[0] - x0) * W / cw, (p[1] - y0) * H / ch)
TRK = json.load(open(CFG["ext_track"])) if "ext_track" in CFG else None
ZX = CFG.get("ext_zoom", 0.08)                                       # gentle extra push in the rising shot (keeps the top band free)
def zx(tr): return 1 + ZX * eio(tr / 9.0)                          # tr = clip time
# time remap of the rising shot: starts at real speed (continuous with the pull), eases up to (1+amp)x, eases back
_amp, _ri, _ro0, _ro1 = CFG.get("ext_speed", [0.0, 1.0, 3.0, 4.0])
_TAU = np.arange(0, 60, 1 / 600)
_RATE = 1 + _amp * np.array([eio(x / _ri) * (1 - eio((x - _ro0) / (_ro1 - _ro0))) for x in _TAU])
_CT = np.concatenate([[0], np.cumsum(_RATE[:-1]) / 600])
def clip_t(tau): return float(np.interp(tau, _TAU, _CT))
def out_t(c): return float(np.interp(c, _CT, _TAU))
def ext_pt(p, k, z):                                                 # source point -> output, through the tracked camera rise
    s_, tx, ty = TRK[min(k, len(TRK) - 1)]
    x, y = p[0] * W / SW * s_ + tx, p[1] * H / SH * s_ + ty
    return (W / 2 + (x - W / 2) * z, y * z)
def lines_layer(t, k, z):
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L); t1 = T0["ext"] + EXT_T["title"]
    fo = 1 - eio((t - (T0["ext"] + EXT_T["msg"] - 0.4)) / 0.4)
    if t < t1 or fo <= 0: return L
    for j, (a, b) in enumerate(E):
        u = eio((t - t1 - 0.15 - j * 0.12) / 0.35)
        if u <= 0: continue
        pa, pb = ext_pt(P[a], k, z), ext_pt(P[b], k, z)
        d.line([pa, (pa[0] + (pb[0] - pa[0]) * u, pa[1] + (pb[1] - pa[1]) * u)], fill=GREEN + (int(235 * fo),), width=3)
    for j, (n, p) in enumerate(P.items()):
        u = eo((t - t1 - j * 0.1) / 0.35)
        if u <= 0: continue
        x, y = ext_pt(p, k, z); r = 9 * u
        d.ellipse([x - r, y - r, x + r, y + r], fill=LIME + (int(255 * fo),), outline=GREEN + (int(255 * fo),), width=3)
    return L
# item extents (source px) used to time the ext texts so no capsule ever sits on an item
BOX = CFG.get("boxes", {"walnut": [285, 355, 515, 590], "tea": [640, 170, 830, 360], "glass": [150, 730, 330, 910],
                         "plate": [460, 560, 1000, 1050], "salad": [150, 990, 540, 1380], "mat": [500, 1080, 1060, 1760]})
def _clear_time(y0, y1, x0, x1):
    for k in range(len(TRK)):
        z = zx(k / FPS); hit = False
        for bx in BOX.values():
            ax, ay = ext_pt(bx[:2], k, z); bx_, by = ext_pt(bx[2:], k, z)
            if ay < y1 + 10 and by > y0 - 10 and ax < x1 + 6 and bx_ > x0 - 6: hit = True; break
        if not hit: return k / FPS
    return len(TRK) / FPS
def _pill_box(txt, font, y):
    bb = font.getbbox(txt, direction="rtl", language="he"); tw = bb[2] - bb[0]; ph = int(font.size * 1.05) + 20
    return y, y + ph, (W - tw) / 2 - 22, (W + tw) / 2 + 22
if TRK:
    EXT_T["title"] = max(0.8, _clear_time(*_pill_box("ומה גילו החוקרים?", FHEAD, 140)))
    ys = [140 + 56 + 11 + k * STEP for k in range(3)]; EXT_T["res_y"] = ys; prev = EXT_T["title"] + 0.25; EXT_T["res"] = []
    for k, ln in enumerate(RES):
        prev = max(prev + 0.35, _clear_time(*_pill_box(ln, FBODY, ys[k]))); EXT_T["res"].append(prev)
    EXT_T["clip"] = dict(title=EXT_T["title"], res=list(EXT_T["res"]))
    EXT_T["title"] = out_t(EXT_T["title"]); EXT_T["res"] = [out_t(x) for x in EXT_T["res"]]
    EXT_T["msg"] = EXT_T["res"][-1] + CFG.get("res_hold", 3.0)
    print("ext text times", EXT_T)

# ---- small item labels: dot on the item, thin line in the text colour, label fades in with the copy ----
LBL = [("glass", "מנקאי", (240, 690), "u", "glass", 0.2), ("tea", "תה ירוק", (735, 395), "d", "glass", 0.55),
       ("walnut", "אגוזי מלך", (270, 405), "l", "glass", 0.9), ("shoes", "פעילות גופנית", (800, 1205), "u", "shoes", 0.1)]
LBL = CFG.get("labels", LBL)
def labels_layer(t, z):
    TX = []
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L); f = FS(25); t_out = T0["pull"] + 0.45
    for item, txt, anc, side, cue, dt in LBL:
        t_in = LAND[cue] + dt
        fo = 1 - eio((t - t_out) / 0.35)
        u_dot = eo((t - t_in) / 0.25) * fo; u_ln = eio((t - t_in - 0.1) / 0.35); u_tx = eo((t - t_in - 0.3) / 0.35) * fo
        if u_dot <= 0: continue
        (px, py), (ax, ay) = to_out(P[item], z), to_out(anc, z)
        if u_ln > 0:
            d.line([(px, py), (px + (ax - px) * u_ln, py + (ay - py) * u_ln)], fill=GREEN + (int(255 * fo),), width=2)
        r = 6 * u_dot
        d.ellipse([px - r - 2, py - r - 2, px + r + 2, py + r + 2], fill=(255, 255, 255, int(220 * u_dot)))
        d.ellipse([px - r, py - r, px + r, py + r], fill=GREEN + (int(255 * u_dot),))
        if u_tx <= 0: continue
        bb = d.textbbox((0, 0), txt, font=f, direction="rtl", language="he"); tw = bb[2] - bb[0]; g = 8
        cy = ay - (bb[1] + bb[3]) / 2
        if side == "l": x = ax - g - tw
        elif side == "r": x = ax + g
        elif side == "d": x = ax - tw / 2; cy += (bb[3] - bb[1]) / 2 + g
        else: x = ax - tw / 2; cy -= (bb[3] - bb[1]) / 2 + g
        tx = (x - bb[0], cy + 6 * (1 - u_tx)); TX.append((tx, txt, u_tx))
        d.text(tx, txt, font=f, fill=GREEN + (int(255 * u_tx),), direction="rtl", language="he")
    if TX:                                                           # soft light halo under the words (legible on shadows)
        G = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(G)
        for tx, txt, u in TX: gd.text(tx, txt, font=f, fill=(250, 246, 238, int(200 * u)), direction="rtl", language="he", stroke_width=5, stroke_fill=(250, 246, 238, int(200 * u)))
        G = G.filter(ImageFilter.GaussianBlur(5)); G.alpha_composite(L); L = G
    return L

# ---- end card ----
LG = Image.open(LOGO).convert("RGBA"); LG = LG.crop(LG.getbbox())
def end_card(t):
    u = t - T0["end"]
    im = Image.new("RGBA", (W, H), GREEN + (255,)); d = ImageDraw.Draw(im)
    lw = 251; lh = int(LG.height * lw / LG.width)                     # client layout: small logo on top, big two-line line mid-frame
    lg = LG.resize((lw, max(lh, 1)), Image.LANCZOS); al = lg.getchannel("A").point(lambda v: int(v * eo(u / 0.5))); lg.putalpha(al)
    im.alpha_composite(lg, ((W - lw) // 2, 192 - lh // 2))
    f = FH(105)
    for txt, ytop, col, ti in [("חלק מתזונה", 522, (255, 255, 255), 0.35), ("שנחקרה מדעית.", 641, LIME, 0.55)]:
        a = eo((t - T0["end"] - ti) / 0.35)
        if a <= 0: continue
        bb = d.textbbox((0, 0), txt, font=f, direction="rtl", language="he")
        d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], ytop - bb[1] + 10 * (1 - a)), txt, font=f, fill=col + (int(255 * a),), direction="rtl", language="he")
    disclaimer(d, t, T0["end"] + 0.7, (220, 235, 220), (0, 0, 0, 0))
    return im

# ---- rising-camera extension shot (pre-interpolated to 30 fps) ----
EXT = sys.argv[6] if len(sys.argv) > 6 else None
_xp = subprocess.Popen(["ffmpeg", "-v", "error", "-i", EXT, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE) if EXT else None
_xl = [None]
_xb = {}
def _xget(i):
    while (max(_xb) if _xb else -1) < i:
        b = _xp.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        n = (max(_xb) if _xb else -1) + 1; _xb[n] = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        for q in [q for q in _xb if q < n - 4]: del _xb[q]
    return _xb.get(i, _xb[max(_xb)])
def ext_frame(cf):                                                   # fractional clip frame -> blended image
    i0 = int(math.floor(cf)); u = cf - i0
    a = _xget(i0).astype(np.float32); b = _xget(i0 + 1).astype(np.float32)
    return Image.fromarray((a * (1 - u) + b * u).astype(np.uint8))
# ---- render ----
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-vf", "unsharp=5:5:0.6", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
N = int(round(TOTAL * FPS)); prev = 0.0
for i in range(N):
    t = i / FPS; s, u, a = seg_at(t)
    if s[0] == "intro":
        if EMPTY is None:
            b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(CFG.get("empty_t", 3)), "-i", SRC, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            EMPTY = Image.fromarray(np.frombuffer(b, np.uint8).reshape(SH, SW, 3)).crop(tuple(CFG.get("empty_box", (130, 450, 368, 864))))
        k = max(0, (t - (T0["walnut"] - 0.3)) / 0.3)                       # whip zoom out of intro
        z = 1.0 + 0.05 * t / T0["walnut"] + 0.3 * eio(k)
        if OPEN:                                                          # slow push toward the glass
            z = 1.0 + 0.05 * eio(t / T0["walnut"])
            base = crop_zoom(open_frame(t), z, 0.66, 0.70).convert("RGBA"); LAST_OPEN[0] = base
        if OPEN: pass
        elif False:
            fr = [np.asarray(crop_zoom(EMPTY, z - 0.12 * j * k).convert("RGB"), np.float32) for j in range(5)]
            base = Image.fromarray(np.mean(fr, 0).astype(np.uint8)).convert("RGBA")
        else: base = crop_zoom(EMPTY, z).convert("RGBA")
    elif s[0] == "end":
        base = end_card(t)
    elif s[0] == "ext":
        ct = clip_t(t - T0["ext"]); cf = ct * FPS; k = int(round(cf)); z = zx(ct)
        base = crop_zoom(ext_frame(cf), z, 0.5, 0.0).convert("RGBA")
        base.alpha_composite(lines_layer(t, k, z))
    else:
        st = src_time(t); dt = abs(st - prev); prev = st
        z = zoom(t); base = crop_zoom(frame_at(st, dt), z, 0.5, CY).convert("RGBA")
        if OPEN and t < T0["walnut"] + 0.5:                                  # soft dissolve from the glass shot
            base = Image.blend(base, LAST_OPEN[0], max(0.0, 1 - eio((t - T0["walnut"]) / 0.5)))
        elif t < T0["walnut"] + 0.35:
            base = Image.blend(base, crop_zoom(EMPTY, 1.35).convert("RGBA"), max(0.0, 1 - eio((t - T0["walnut"]) / 0.35)))
        base.alpha_composite(labels_layer(t, z))
        if False:
            pass
        if s[0] == "wipe":                                                   # green circle wipe from the glass
            r = int(1500 * eio(u)); gx, gy = to_out(P["glass"], z)
            m = Image.new("L", (W, H)); ImageDraw.Draw(m).ellipse([gx - r, gy - r, gx + r, gy + r], fill=255)
            base.paste(Image.new("RGBA", (W, H), GREEN + (255,)), (0, 0), m)
    if s[0] not in ("end", "res", "msg"): base.alpha_composite(text_layer(t))
    enc.stdin.write(base.convert("RGB").tobytes())
enc.stdin.close(); enc.wait()
ev = {"total": round(TOTAL, 2), "whip": round(T0["walnut"] - 0.3, 2), "ext": round(T0.get("ext", 0), 2), "end": round(T0["end"], 2),
      "skips": [round(T0["skip"], 2), round(T0["plate"] - 0.3, 2)], "lands": {k: round(v, 2) for k, v in LAND.items()}}
print(ev)
