# "One ingredient" reel #1 v2: full protein. One world (bright apartment, morning sun), one character (white linen
# cuff, gold ring), cuts on motion. 1080x1920, 5 frames of ~3 s. Run from one-scoop/v2/.
# Same line as the protein-cinematic video: Simona Bold captions in capsules (white + dark green, punch line in
# green + lime), Manhattan on the green end card, the same grade. Captions sit in the top third on empty space.
# Usage (from one-scoop/): python3 -I edit.py <fonts_dir> <logo.png> <out.mp4> [--stills t1,t2,...]
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
FD, LOGO, OUT = sys.argv[1:4]
STILLS = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")] if "--stills" in sys.argv else None
W, H, FPS = 1080, 1920, 30
GREEN, LIME, WHITE = (0, 67, 18), (192, 249, 110), (255, 255, 255)
def eo(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def eio(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
# (clip, source start, source end, playback speed, shift_down px): shift moves the picture down and extends the
# plain wall above it, so the hand in the glass shot stays clear of the caption block.
SHOTS = [("clips/k1b.mp4", 0.3, 3.3, 1.0, 0),            # hero: the heaped scoop on the mound, slow push-in
         ("clips/k2.mp4", 0.6, 3.3, 1.0, 0),              # origin: the living plant in her hand
         ("clips/k3b.mp4", 0.6, 2.3, 1.0, 300, "stills/b3.png"),   # the scoop blooms into the water...
         ("clips/k3b.mp4", 8.2, 9.4, 1.0, 300, "stills/b3.png"),   # ...spoon out, straw in (the desk glass)
         ("clips/k4.mp4", 1.0, 4.1, 0.9, 0)]                # typing, reach, takes the glass (cut on the lift)
XF = 0.12                                                   # near-cut: a 4-frame soft cut on the motion
END = 3.4
def load(path, s0, s1, sp, shift, band=None):
    n = int(round((s1 - s0) / sp * FPS))
    vf = f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={W}:{H}" if sp != 1 else f"fps={FPS},scale={W}:{H}"
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s0), "-t", str(s1 - s0 + 0.2), "-i", path, "-vf", vf,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)[:n]
    if shift:                                              # a fixed, hand-free wall band (from a clean still or the
        src = np.asarray(Image.open(band).convert("RGB").resize((W, H)), np.float32) if band else fr[0].astype(np.float32)
        top = src[:shift][::-1]                            # first frame) mirrored upward, feathered into the picture
        fb = 48; wgt = np.linspace(1, 0, fb)[:, None, None]
        out = np.empty_like(fr)
        for i, f in enumerate(fr):
            g = np.concatenate([top, f[:H - shift].astype(np.float32)], axis=0)
            g[shift:shift + fb] = g[shift:shift + fb] * (1 - wgt) + src[:fb] * wgt
            out[i] = g.astype(np.uint8)
        fr = out
    return [Image.fromarray(f) for f in fr]
CL = [load(*s) for s in SHOTS]
T0 = [0.0]
for c in CL: T0.append(T0[-1] + len(c) / FPS - XF)
TE = T0[-1] + XF                                            # end card starts (after the last dissolve)
TOTAL = TE + END
print("shots", [round(len(c) / FPS, 2) for c in CL], "T0", [round(t, 2) for t in T0], "total", round(TOTAL, 2))
# ---------- captions ----------
FB = lambda s: ImageFont.truetype(f"{FD}/SimonaPro-Bold.ttf", s)
FR = lambda s: ImageFont.truetype(f"{FD}/SimonaPro-Regular.ttf", s)
FM = lambda s: ImageFont.truetype(f"{FD}/Manhattan-650.ttf", s)
FT, FBODY = FB(60), FB(44)
PAD, GAP = (33, 15), 16
WHITE_PILL, GREEN_PILL = (255, 255, 255, 240), GREEN + (240,)
def ph(f): return int(f.size * 1.05) + 2 * PAD[1]
TOP = 293                                                   # story rule: the text block starts at 15% of the height
CAPS = [([("חלבון מלא.", FT, 0), ("שומעים את זה הרבה. אבל מה זה בעצם?", FBODY, 0)], 0.15, T0[1] + 0.1),
        ([("יש תשע חומצות אמינו", FBODY, 0), ("שהגוף לא מייצר בעצמו.", FBODY, 0), ("את כולן צריך לקבל מהמזון.", FBODY, 0)], T0[1] + 0.3, T0[2] + 0.1),
        ([("חלבון שמכיל את כל התשע", FBODY, 0), ("נקרא חלבון מלא.", FBODY, 1)], T0[2] + 0.35, T0[4] + 0.1),
        ([("מנקאי הוא ירק שמכיל חלבון מלא,", FBODY, 0), ("לצד עושר תזונתי יוצא דופן", FBODY, 0), ("הכולל רכיבי תזונה חיוניים.", FBODY, 0)], T0[4] + 0.25, TE + 0.05)]
LAY = []
for lines, ti, to in CAPS:
    y, rows = TOP, []
    for txt, f, hi in lines: rows.append((txt, f, hi, y)); y += ph(f) + GAP
    LAY.append((rows, ti, to))
    for txt, f, _ in lines:
        bb = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), txt, font=f, direction="rtl", language="he")
        assert bb[2] - bb[0] + 2 * PAD[0] <= 900, (txt, bb[2] - bb[0])
def pill(d, txt, f, y, a, hi=False):
    fg, bg = (LIME, GREEN_PILL) if hi else (GREEN, WHITE_PILL)
    bb = d.textbbox((0, 0), txt, font=f, direction="rtl", language="he"); tw = bb[2] - bb[0]
    h = ph(f); x = (W - tw) // 2; top = y + int(12 * (1 - a)); cy = top + h / 2
    d.rounded_rectangle([x - PAD[0], top, x + tw + PAD[0], top + h], radius=h // 2, fill=bg[:3] + (int(bg[3] * a),))
    d.text((x - bb[0], cy - (bb[1] + bb[3]) / 2), txt, font=f, fill=fg + (int(255 * a),), direction="rtl", language="he")
def text_layer(t):
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    for rows, ti, to in LAY:
        for k, (txt, f, hi, y) in enumerate(rows):
            a = eo((t - ti - 0.12 * k) / 0.28) * (1 - eio((t - to) / 0.22))
            if a > 0: pill(d, txt, f, y, a, hi)
    return L
# ---------- end frame (frame 5): the real product on the counter, slow push-in, dark green type on the light wall ----------
LG = Image.open(LOGO).convert("RGBA"); LG = LG.crop(LG.getbbox())
LG = Image.merge("RGBA", (*[Image.new("L", LG.size, c) for c in GREEN], LG.getchannel("A")))   # logo in the text colour
EF = Image.open("stills/b5c.png").convert("RGB")
def draw_text(d, txt, f, y, a, fg):
    bb = d.textbbox((0, 0), txt, font=f, direction="rtl", language="he"); x = (W - (bb[2] - bb[0])) // 2 - bb[0]
    d.text((x, y + int(14 * (1 - a))), txt, font=f, fill=fg + (int(255 * a),), direction="rtl", language="he")
def end_card(u):
    z = 1.0 + 0.045 * eio(u / END); w, h = EF.width / z, EF.height / z
    im = EF.resize((W, H), Image.LANCZOS, box=((EF.width - w) / 2, (EF.height - h) * 0.75, (EF.width + w) / 2, (EF.height - h) * 0.75 + h)).convert("RGBA")
    d = ImageDraw.Draw(im)
    lw = 230; lh = int(LG.height * lw / LG.width); lg = LG.resize((lw, lh), Image.LANCZOS)
    lg.putalpha(lg.getchannel("A").point(lambda v: int(v * eo((u - 0.1) / 0.45))))
    im.alpha_composite(lg, ((W - lw) // 2, 300))
    draw_text(d, "כפית אחת ביום.", FM(140), 400, eo((u - 0.3) / 0.4), GREEN)
    for k, txt in enumerate(["מנקאי. עושר תזונתי טבעי", "כחלק מהשגרה שלכם."]):
        draw_text(d, txt, FB(52), 600 + k * 62, eo((u - 0.65 - 0.12 * k) / 0.4), GREEN)
    return im.convert("RGB")
# ---------- picture ----------
def plate(i):
    t = i / FPS
    if t >= TE: return None
    for k in range(len(CL)):
        if T0[k] <= t < T0[k + 1] + XF:
            j = min(int(round((t - T0[k]) * FPS)), len(CL[k]) - 1); im = CL[k][j]
            if k + 1 < len(CL) and t >= T0[k + 1]:          # dissolve into the next shot
                im = Image.blend(im, CL[k + 1][min(int(round((t - T0[k + 1]) * FPS)), len(CL[k + 1]) - 1)], eio((t - T0[k + 1]) / XF))
            return im
    return CL[-1][-1]
GRADE = "unsharp=5:5:-0.45:5:5:0,hqdn3d=0:0:4:4,eq=contrast=1.03:saturation=1.02,vignette=angle=PI/6,noise=alls=4:allf=t"
def frame(i):
    t = i / FPS; p = plate(i)
    if p is None: return None
    im = p.convert("RGBA"); im.alpha_composite(text_layer(t)); return im.convert("RGB")
if STILLS:
    out = []
    for t in STILLS:
        i = int(round(t * FPS)); f = frame(i)
        out.append(f if f is not None else end_card(t - TE))
    sheet = Image.new("RGB", (360 * len(out), 640))
    for k, im in enumerate(out): sheet.paste(im.resize((360, 640)), (360 * k, 0))
    sheet.save(OUT); sys.exit()
N = int(round(TOTAL * FPS))
# plate pass gets the grade; captions and end card go on afterwards so the type stays crisp
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-vf", GRADE, "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", OUT + ".plate.mp4"], stdin=subprocess.PIPE)
for i in range(N):
    p = plate(i); enc.stdin.write(np.asarray(p if p is not None else CL[-1][-1]).tobytes())
enc.stdin.close(); enc.wait()
g = subprocess.Popen(["ffmpeg", "-v", "error", "-i", OUT + ".plate.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(N):
    t = i / FPS; b = g.stdout.read(W * H * 3)
    pl = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    im = pl.convert("RGBA"); im.alpha_composite(text_layer(t)); im = im.convert("RGB")
    if t >= TE - XF: im = Image.blend(im, end_card(max(t - TE, 0)), eio((t - TE + XF) / XF))
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait()
print("total", round(TOTAL, 2))
