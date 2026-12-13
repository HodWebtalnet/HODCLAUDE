# Mankai "complete protein" v5. One physical set (4K panorama). Every hand clip is pasted back into the set at the
# exact box it was generated from, and the camera always renders the set, so clips, holds and glides share one world
# (no blends between different shots, no size jumps). Glides use dense motion blur (no strobing copies).
# Captions follow brand/TYPOGRAPHY.md: below the subject at 64-79% of frame height, on the clean counter, no capsule,
# Manhattan for the headline lines, Simona Bold for body, dark green on the light background.
# Usage (from protein-cinematic/): python3 -I motion/edit5.py <fonts_dir> <logo.png> <out.mp4> [--stills t1,t2,...]
import sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, LOGO, OUT = sys.argv[1:4]
STILLS = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")] if "--stills" in sys.argv else None
W, H, FPS = 1080, 1920, 24
GREEN, LIME, WHITE = (0, 67, 18), (192, 249, 110), (255, 255, 255)
def eo(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def eio(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
PANO = Image.open("pano/pano.png").convert("RGB"); PW, PH = PANO.size
Y0, CW0 = 330, 640
def box(cx, w, bottom=None):
    h = w * 16 / 9
    b = bottom if bottom is not None else min(Y0 + CW0 * 16 / 9 + (w - CW0) * 0.6, PH)
    return (cx - w / 2, b - h, cx + w / 2, b)
# generation boxes (where each clip lives in the set) and camera views (cx, w, bottom)
GEN = {"eggs": box(3420, 545), "walnut": box(3200, 545), "jar": box(1930, 800)}
CAM = {"eggs": (3420, 545, 1507), "walnut": (3200, 545, 1507), "jar": (1930, 800, PH), "prod": (575, 920, None)}
# (path, start, hand-exit point, end): the act plays start->exit, the clip keeps playing under the next camera move
# from exit->end, so each hand leaves while the camera is already travelling (no smear on a still frame, no dead air)
CLIP = {"eggs": ("v5/eggs.mp4", 0.30, 4.10, 4.90), "walnut": ("v5/walnut.mp4", 0.40, 4.50, 5.40),
        "jar": ("v5/jar.mp4", 1.55, 6.75, 8.00)}
def cam_box(c): cx, w, b = c; return box(cx, w, b)
def lerp_box(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(4))
def render(bx): return PANO.resize((W, H), Image.LANCZOS, box=bx)
def feather_mask(size, f=36):
    m = Image.new("L", size, 0); ImageDraw.Draw(m).rectangle([f, f, size[0] - f, size[1] - f], fill=255)
    return m.filter(ImageFilter.GaussianBlur(f / 2))
MASKS = {}
def paste(stn, img):                                  # put a clip frame into the set at its generation box
    x0, y0, x1, y1 = [int(round(v)) for v in GEN[stn]]
    sm = img.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    if stn not in MASKS: MASKS[stn] = feather_mask(sm.size)
    PANO.paste(sm, (x0, y0), MASKS[stn])
def clip_frames(path, s0, s1):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{s0}", "-t", f"{s1 - s0 + 0.1}", "-i", path, "-vf", f"fps={FPS},scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        a = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        if path.endswith("jar.mp4"): a = tame_green(a, s0 + len(out) / FPS)
        out.append(Image.fromarray(a))
    return out[:int(round((s1 - s0) * FPS))]
BOWL = np.zeros((H, W), np.float32); BOWL[960:1400, 0:600] = 1
BOWL = np.asarray(Image.fromarray((BOWL * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(25)), np.float64)[..., None] / 255
# the stirred drink is recoloured to the real Mankai-in-water colour measured on the client's photo (motion/greenmatch.py)
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import greenmatch
def _raw(t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", "v5/jar.mp4", "-frames:v", "1", "-vf", f"scale={W}:{H}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(H, W, 3)
GM, _, _ = greenmatch.make_matcher([_raw(t) for t in (6.9, 7.4, 7.9)], (30, 1050, 560, 1350)); _GK = [0]
def tame_green(a, t): _GK[0] += 1; return fix_jar(GM(a, BOWL, _GK[0]), t)
# remove the ghostly powder mound above the jar rim (keep the footage's own jar): the area between the wall above it and
# the back edge of the rim is refilled with the wall row just above, column by column. Anything that differs from the
# clean frame there (the spoon or hand passing) is kept.
JAR_CLEAN = _raw(1.55).astype(np.float32)
_xs = np.arange(W); _xc, _ra = 860.0, 185.0
_rim = 926 - 16 * np.sqrt(np.clip(1 - ((_xs - _xc) / _ra) ** 2, 0, 1))  # back edge of the rim ellipse
_Z = np.zeros((H, W), np.float32); Y0W = 836
for x in range(int(_xc - _ra) + 6, int(_xc + _ra) - 6): _Z[Y0W:int(_rim[x]) - 3, x] = 1
WALL = np.repeat(JAR_CLEAN[Y0W - 6:Y0W - 2].mean(0, keepdims=True), H, 0)          # clean wall colour just above the mound
_Z = np.asarray(Image.fromarray((_Z * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255
def fix_jar(a, t):
    f = a.astype(np.float32)
    sp = np.abs(f - JAR_CLEAN).max(2) > 40
    if t > 2.2:                                       # after the scoop: only the non-green spoon/hand is kept (the mound regrows)
        r, g = f[..., 0], f[..., 1]; sp &= ~(g > r * 1.02)
    sp = Image.fromarray(sp.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(15))
    keep = np.asarray(sp.filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255
    w = _Z * (1 - keep); return (f * (1 - w) + WALL * w).astype(np.uint8)
# the set starts in each clip's first state (the jar station starts after the loose spoon has left the cloth)
for stn in ["walnut", "eggs", "jar"]: paste(stn, clip_frames(CLIP[stn][0], CLIP[stn][1], CLIP[stn][1] + 0.05)[0])
# timeline: ("act", stn) | ("pan", dur, camA, camB, tail_stn) | ("push", dur, camA, camB) | ("end", dur)
TL = [("act", "eggs"), ("pan", 1.4, CAM["eggs"], CAM["walnut"], "eggs"), ("act", "walnut"),
      ("pan", 2.3, CAM["walnut"], CAM["jar"], "walnut"), ("act", "jar"),
      ("pan", 2.4, CAM["jar"], CAM["prod"], "jar"), ("push", 2.3, CAM["prod"], (575, 870, None)), ("end", 2.6)]
def dur(e): return CLIP[e[1]][2] - CLIP[e[1]][1] if e[0] == "act" else e[1]
T0 = []; t = 0
for e in TL: T0.append(t); t += dur(e)
TOTAL = t; TE = T0[-1]
# ---------- captions: capsules, the approved study standard scaled to 1080 ----------
# body Simona Bold 44 (capsule 76), title Simona Bold 60 (capsule 93), gap 16; white capsule + dark green text,
# the punch line in a dark green capsule with lime text. Safe zone y 210..1485; capsules sit on empty cloth/counter
# under the action, the last line on the empty wall above the products.
FB = lambda s: ImageFont.truetype(f"{FD}/SimonaPro-Bold.ttf", s)
FM = lambda s: ImageFont.truetype(f"{FD}/Manhattan-650.ttf", s)
FT, FBODY = FB(60), FB(44)
PAD, GAP = (33, 15), 16
WHITE_PILL, GREEN_PILL = (255, 255, 255, 240), GREEN + (240,)
def ph(f): return int(f.size * 1.05) + 2 * PAD[1]
LOW = 1300
CAPS = [([("חלבון מלא.", FT, 0), ("שומעים את זה הרבה. אבל מה זה בעצם?", FBODY, 0)], 0.0, T0[1] + 0.55, 1288),
        ([("יש תשע חומצות אמינו", FBODY, 0), ("שהגוף לא מייצר בעצמו.", FBODY, 0)], T0[1] + 0.9, T0[2] + 2.6, LOW),
        ([("את כולן צריך לקבל מהמזון.", FBODY, 0)], T0[2] + 2.85, T0[3] + 0.45, LOW),
        ([("חלבון שמכיל את כל התשע", FBODY, 0), ("נקרא חלבון מלא.", FBODY, 1)], T0[3] + 0.8, T0[4] + 2.9, LOW),
        ([("מנקאי הוא ירק שמכיל חלבון מלא,", FBODY, 0), ("לצד כ־60 רכיבי תזונה חיוניים.", FBODY, 0)], T0[4] + 3.2, T0[5] + 0.6, LOW),
        ([("כפית אחת ביום.", FT, 1)], T0[5] + 1.6, TE + 0.3, 300)]
LAY = []
for lines, ti, to, y in CAPS:
    rows = []
    for txt, f, hi in lines: rows.append((txt, f, hi, y)); y += ph(f) + GAP
    assert y - GAP <= 1485, (lines, y)
    LAY.append((rows, ti, to))
for rows, _, _ in LAY:
    for txt, f, hi, y in rows:
        bb = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), txt, font=f, direction="rtl", language="he")
        assert bb[2] - bb[0] + 2 * PAD[0] <= 900, (txt, bb[2] - bb[0])
def pill(d, txt, f, y, a, hi=False):
    fg, bg = (LIME, GREEN_PILL) if hi else (GREEN, WHITE_PILL)
    bb = d.textbbox((0, 0), txt, font=f, direction="rtl", language="he"); tw = bb[2] - bb[0]
    h = ph(f); x = (W - tw) // 2; top = y + int(12 * (1 - a)); cy = top + h / 2
    d.rounded_rectangle([x - PAD[0], top, x + tw + PAD[0], top + h], radius=h // 2, fill=bg[:3] + (int(bg[3] * a),))
    d.text((x - bb[0], cy - (bb[1] + bb[3]) / 2), txt, font=f, fill=fg + (int(255 * a),), direction="rtl", language="he")
def draw_text(d, txt, f, y, a, fg=GREEN):
    bb = d.textbbox((0, 0), txt, font=f, direction="rtl", language="he"); x = (W - (bb[2] - bb[0])) // 2 - bb[0]
    d.text((x, y + int(14 * (1 - a))), txt, font=f, fill=fg + (int(255 * a),), direction="rtl", language="he")
def text_layer(t):
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    for rows, ti, to in LAY:
        for k, (txt, f, hi, y) in enumerate(rows):
            a = eo((t - ti - 0.15 * k) / 0.28) * (1 - eio((t - to) / 0.25))
            if a > 0: pill(d, txt, f, y, a, hi)
    return L
# ---------- picture ----------
def frames_out():
    for k, e in enumerate(TL):
        kind = e[0]
        if kind == "end": return
        n = int(round(dur(e) * FPS))
        if kind == "hold":
            for i in range(n): yield render(cam_box(e[2]))
        elif kind == "act":
            stn = e[1]; cb = cam_box(CAM[stn])
            for im in clip_frames(*CLIP[stn][:3]): paste(stn, im); yield render(cb)
        else:
            A, B = cam_box(e[2]), cam_box(e[3]); ease = eio if kind == "pan" else (lambda u: u)
            tail = clip_frames(CLIP[e[4]][0], CLIP[e[4]][2], CLIP[e[4]][3]) if kind == "pan" and len(e) > 4 else []
            for i in range(n):
                if i < len(tail): paste(e[4], tail[i])
                u0, u1 = ease(i / n), ease((i + 0.5) / n)            # 180-degree shutter
                speed = max(abs(lerp_box(A, B, u1)[j] - lerp_box(A, B, u0)[j]) for j in range(4)) * W / (B[2] - B[0])
                ns = max(1, min(24, math.ceil(speed / 3)))
                acc = None
                for s in range(ns):
                    u = u0 + (u1 - u0) * (s + 0.5) / ns; im = np.asarray(render(lerp_box(A, B, u)), np.float32)
                    acc = im if acc is None else acc + im
                yield Image.fromarray((acc / ns).astype(np.uint8))
LG = Image.open(LOGO).convert("RGBA"); LG = LG.crop(LG.getbbox())
def end_card(u):
    im = Image.new("RGBA", (W, H), GREEN + (255,)); d = ImageDraw.Draw(im)
    lw = 377; lh = int(LG.height * lw / LG.width); lg = LG.resize((lw, lh), Image.LANCZOS)
    lg.putalpha(lg.getchannel("A").point(lambda v: int(v * eo((u - 0.15) / 0.5))))
    im.alpha_composite(lg, ((W - lw) // 2, 560 - lh // 2))
    f = FM(150)
    for k, (txt, fg) in enumerate([("עושר תזונתי טבעי", WHITE), ("כחלק מהשגרה שלכם.", LIME)]):
        draw_text(d, txt, f, 760 + k * 140, eo((u - 0.35 - 0.2 * k) / 0.4), fg)
    return im.convert("RGB")
GRADE = "unsharp=5:5:-0.45:5:5:0,hqdn3d=0:0:4:4,eq=contrast=1.03:saturation=1.02,vignette=angle=PI/6,noise=alls=4:allf=t"
if STILLS:
    want = sorted(STILLS); out = []
    for i, fr in enumerate(frames_out()):
        t = i / FPS
        while want and t >= want[0] - 1e-6:
            im = fr.convert("RGBA"); im.alpha_composite(text_layer(t)); out.append(im.convert("RGB")); want.pop(0)
        if not want: break
    sheet = Image.new("RGB", (360 * len(out), 640))
    for k, im in enumerate(out): sheet.paste(im.resize((360, 640)), (360 * k, 0))
    sheet.save(OUT); print("segments", [round(x, 2) for x in T0], "total", round(TOTAL, 2)); sys.exit()
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-vf", GRADE, "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", OUT + ".plate.mp4"], stdin=subprocess.PIPE)
for fr in frames_out(): enc.stdin.write(np.asarray(fr).tobytes()); last = fr
enc.stdin.close(); enc.wait()
g = subprocess.Popen(["ffmpeg", "-v", "error", "-i", OUT + ".plate.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "19", "-preset", "slow", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
N = int(round(TOTAL * FPS)); pl = None
for i in range(N):
    t = i / FPS
    b = g.stdout.read(W * H * 3)
    if len(b) == W * H * 3: pl = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    im = pl.convert("RGBA"); im.alpha_composite(text_layer(t)); im = im.convert("RGB")
    if t >= TE - 0.4: im = Image.blend(im, end_card(t - TE + 0.4), eio((t - TE + 0.4) / 0.4))
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait()
ins, fl = [], []
for k, e in enumerate(TL):
    if e[0] == "act":
        p, s0, _, s1 = CLIP[e[1]]; j = len(ins) // 2; ins += ["-i", p]; ms = int(T0[k] * 1000); d = s1 - s0
        fl.append(f"[{j}:a]atrim={s0}:{s1},asetpts=PTS-STARTPTS,afade=t=in:d=0.15,afade=t=out:st={d - 0.3}:d=0.3,adelay={ms}|{ms}[a{j}]")
lab = "".join(f"[a{j}]" for j in range(len(ins) // 2))
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl) + f";{lab}amix=inputs={len(ins) // 2}:normalize=0,apad=whole_dur={TOTAL}[o]",
                "-map", "[o]", "-ac", "2", "-ar", "48000", OUT.replace(".mp4", "_foley.wav")], check=True)
print("total", round(TOTAL, 2), "segments", [round(x, 2) for x in T0])
