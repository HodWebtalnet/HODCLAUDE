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
CAM = {"eggs": (3420, 545, 1487), "walnut": (3200, 545, 1487), "jar": (1930, 800, PH), "prod": (575, 920, None)}
CLIP = {"eggs": ("v5/eggs.mp4", 0.30, 4.80), "walnut": ("v5/walnut.mp4", 0.35, 4.95), "jar": ("v5/jar.mp4", 1.35, 7.95)}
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
        out.append(Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3)))
    return out[:int(round((s1 - s0) * FPS))]
# the set starts in each clip's first state (the jar station starts without the loose spoon: the clip's frame at 1.35s)
for stn in ["walnut", "eggs", "jar"]: paste(stn, clip_frames(*CLIP[stn][:2], CLIP[stn][1] + 0.05)[0])
# timeline: ("hold", dur, cam) | ("act", stn) | ("pan", dur, camA, camB) | ("push", dur, camA, camB) | ("end", dur)
TL = [("hold", 0.35, CAM["eggs"]), ("act", "eggs"), ("pan", 1.3, CAM["eggs"], CAM["walnut"]), ("act", "walnut"),
      ("pan", 2.3, CAM["walnut"], CAM["jar"]), ("act", "jar"),
      ("push", 3.2, CAM["prod"], (575, 870, None)), ("end", 2.6)]
def dur(e): return CLIP[e[1]][2] - CLIP[e[1]][1] if e[0] == "act" else e[1]
T0 = []; t = 0
for e in TL: T0.append(t); t += dur(e)
TOTAL = t; TE = T0[-1]
# ---------- captions ----------
FM = lambda s: ImageFont.truetype(f"{FD}/Manhattan-650.ttf", s)
FB = lambda s: ImageFont.truetype(f"{FD}/SimonaPro-Bold.ttf", s)
HEAD, BODY = FM(104), FB(48)
# (lines [(text, font)], t_in, t_out); block top is placed so the block sits inside 64-79% of the frame
CAPS = [([("חלבון מלא.", HEAD), ("שומעים את זה הרבה. אבל מה זה בעצם?", BODY)], 0.0, T0[2] + 0.5),
        ([("יש תשע חומצות אמינו", BODY), ("שהגוף לא מייצר בעצמו.", BODY), ("את כולן צריך לקבל מהמזון.", BODY)], T0[2] + 0.95, T0[4] + 0.3),
        ([("חלבון שמכיל את כל התשע,", BODY), ("נקרא חלבון מלא.", HEAD)], T0[4] + 0.75, T0[5] + 2.9, 1355),
        ([("מנקאי הוא ירק שמכיל חלבון מלא,", BODY), ("לצד כ־60 רכיבי תזונה חיוניים.", BODY)], T0[5] + 3.3, T0[6] - 0.35, 1360),
        ([("כפית אחת ביום.", HEAD)], T0[6] + 0.6, TE + 0.3, 293)]
TOP = 1320                                            # block ink top: below every subject, block ends above 79% (1517)
def ink(f):                                           # ink top/bottom of a Hebrew line (letters without descenders)
    b = f.getbbox("אבגדהמשת", direction="rtl", language="he"); return b[1], b[3]
def layout(lines, ytop=TOP):                                    # ink gaps: body->body 20px (leading ~1.0), headline<->body 52px
    rows = []; y = 0
    for k, (txt, f) in enumerate(lines):
        if k:
            pf = lines[k - 1][1]; y += ink(pf)[1] + (20 if pf is f is BODY else 52) - ink(f)[0]
        rows.append((txt, f, y))
    top = rows[0][2] + ink(rows[0][1])[0]; bot = rows[-1][2] + ink(rows[-1][1])[1]
    y0 = ytop - top; assert ytop + bot - top <= 1517 or ytop < 960, (lines, ytop + bot - top)
    return [(txt, f, int(y0 + y)) for txt, f, y in rows]
LAY = [(layout(c[0], *c[3:]), c[1], c[2]) for c in CAPS]
for rows, _, _ in LAY:
    for txt, f, y in rows:
        bb = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), txt, font=f, direction="rtl", language="he")
        assert bb[2] - bb[0] <= 860, (txt, bb[2] - bb[0])
def draw_text(d, txt, f, y, a, fg=GREEN):
    bb = d.textbbox((0, 0), txt, font=f, direction="rtl", language="he"); x = (W - (bb[2] - bb[0])) // 2 - bb[0]
    d.text((x, y + int(14 * (1 - a))), txt, font=f, fill=fg + (int(255 * a),), direction="rtl", language="he")
def text_layer(t):
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    for rows, ti, to in LAY:
        for k, (txt, f, y) in enumerate(rows):
            a = eo((t - ti - 0.12 * k) / 0.35) * (1 - eio((t - to) / 0.3))
            if a > 0: draw_text(d, txt, f, y, a)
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
            for im in clip_frames(*CLIP[stn]): paste(stn, im); yield render(cb)
        else:
            A, B = cam_box(e[2]), cam_box(e[3]); ease = eio if kind == "pan" else (lambda u: u)
            for i in range(n):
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
        p, s0, s1 = CLIP[e[1]]; j = len(ins) // 2; ins += ["-i", p]; ms = int(T0[k] * 1000); d = s1 - s0
        fl.append(f"[{j}:a]atrim={s0}:{s1},asetpts=PTS-STARTPTS,afade=t=in:d=0.15,afade=t=out:st={d - 0.3}:d=0.3,adelay={ms}|{ms}[a{j}]")
lab = "".join(f"[a{j}]" for j in range(len(ins) // 2))
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl) + f";{lab}amix=inputs={len(ins) // 2}:normalize=0,apad=whole_dur={TOTAL}[o]",
                "-map", "[o]", "-ac", "2", "-ar", "48000", OUT.replace(".mp4", "_foley.wav")], check=True)
print("total", round(TOTAL, 2), "segments", [round(x, 2) for x in T0])
