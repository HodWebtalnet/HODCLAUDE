# Mankai "complete protein" v4: ONE physical set (4K panorama). Camera glides are real moves across that set;
# hand actions are Veo clips generated from the exact station frame (locked-off camera). After each action its
# last frame is baked back into the set, so nothing in the world can jump, morph or vanish.
# Usage (from protein-cinematic/): python3 -I motion/edit3.py <fonts_dir> <logo.png> <out_video_only.mp4>
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, LOGO, OUT = sys.argv[1:4]
K = 1.5; W, H, FPS = 1080, 1920, 24
GREEN, LIME, WHITE = (0, 67, 18), (192, 249, 110), (255, 255, 255)
FH = lambda s: ImageFont.truetype(f"{FD}/Manhattan-650.ttf", int(s * K))
def eo(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def eio(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
PANO = Image.open("pano/pano.png").convert("RGB"); PW, PH = PANO.size
CW0, Y0 = 640, 330                                    # station crop width / top in panorama pixels
ST = {"eggs": 3420, "leg": 2880, "jar": 1960, "water": 1405, "prod": 560}
def view(cx, w):                                      # crop box for camera centre cx and crop width w
    h = w * 16 / 9; bottom = Y0 + CW0 * 16 / 9 + (w - CW0) * 0.6
    return (cx - w / 2, bottom - h, cx + w / 2, bottom)
# timeline: ("pan", dur, cx0, cx1, w0, w1) | ("act", clip, station, s0, s1)
TL = [("pan", 1.2, 3520, ST["eggs"], 640, 640), ("act", "pano/a1.mp4", "eggs", 0.3, 5.05),
      ("pan", 1.7, ST["eggs"], ST["leg"], 640, 640), ("act", "pano/a2.mp4", "leg", 0.0, 3.95),
      ("pan", 2.2, ST["leg"], ST["jar"], 640, 640), ("act", "pano/a3b.mp4", "jar", 0.3, 2.45),   # cut on action ->
      ("act", "pano/a4.mp4", "water", 0.75, 5.3),
      ("pan", 2.8, ST["water"], ST["prod"], 640, 1040), ("pan", 2.2, ST["prod"], ST["prod"], 1040, 990), ("end", 3.8)]
ZW = 545 / 640                                        # tighter framing than the station crop (details read bigger)
dur = lambda e: e[1] if e[0] != "act" else e[4] - e[3]
T0 = []; t = 0
for e in TL: T0.append(t); t += dur(e)
TOTAL = t
CAPS = [(["חלבון מלא.", "שומעים את זה הרבה. אבל מה זה בעצם?"], 0.4, T0[2] + dur(TL[2]) - 0.3),
        (["יש תשע חומצות אמינו שהגוף לא מייצר בעצמו.", "את כולן צריך לקבל מהמזון."], T0[3] + 0.1, T0[4] + 0.6),
        (["חלבון שמכיל את כל התשע", "נקרא חלבון מלא."], T0[4] + 0.9, T0[6] + 0.7),
        (["מנקאי הוא ירק שמכיל חלבון מלא,", "לצד כ־60 רכיבי תזונה חיוניים."], T0[6] + 1.0, T0[7] + 1.0),
        (["כפית אחת ביום."], T0[7] + 1.3, T0[9] - 0.05)]
def pill(d, txt, font, y, t_in, t, fg=GREEN, bg=(255, 255, 255, 235), pad=(33, 18), t_out=None):
    a = eo((t - t_in) / 0.28)
    if t_out is not None: a *= 1 - eio((t - t_out) / 0.25)
    if a <= 0: return
    dy = int(18 * (1 - a)); bb = d.textbbox((0, 0), txt, font=font, direction="rtl", language="he"); tw = bb[2] - bb[0]
    ph = int(font.size * 1.05) + 2 * pad[1]; x = (W - tw) // 2; top = y + dy; cy = top + ph / 2
    if bg[3] > 0: d.rounded_rectangle([x - pad[0], top, x + tw + pad[0], top + ph], radius=ph // 2, fill=bg[:3] + (int(bg[3] * a),))
    d.text((x - bb[0], cy - (bb[1] + bb[3]) / 2), txt, font=font, fill=fg + (int(255 * a),), direction="rtl", language="he")
def clip_frames(path, s0, s1):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(s0), "-t", str(s1 - s0 + 0.2), "-i", path, "-vf", f"fps={FPS},scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        out.append(Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3)))
    return out
def bake(img, station):                               # paste the clip's last frame back into the set, feathered
    global PANO
    x0, y0, x1, y1 = [int(round(v)) for v in view(ST[station], CW0)]
    sm = img.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    m = Image.new("L", sm.size, 0); f = 40; ImageDraw.Draw(m).rectangle([f, f, sm.width - f, sm.height - f], fill=255)
    PANO.paste(sm, (x0, y0), m.filter(ImageFilter.GaussianBlur(f / 2)))
def render_view(cx, w): return PANO.resize((W, H), Image.LANCZOS, box=view(cx, w * ZW))
def clip_view(img):                                    # same tighter framing applied to a station clip
    a = view(0, CW0); b = view(0, CW0 * ZW); sx = W / (a[2] - a[0]); sy = H / (a[3] - a[1])
    return img.resize((W, H), Image.LANCZOS, box=((b[0] - a[0]) * sx, (b[1] - a[1]) * sy, (b[2] - a[0]) * sx, (b[3] - a[1]) * sy))
LG = Image.open(LOGO).convert("RGBA"); LG = LG.crop(LG.getbbox())
GRADE = "eq=contrast=1.04:saturation=1.03,vignette=angle=PI/6,noise=alls=3:allf=t"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", OUT + ".plate.mp4"], stdin=subprocess.PIPE)
TXT = []                                              # text layers rendered afterwards (on top of the grade)
for k, e in enumerate(TL):
    if e[0] == "end": break
    n = int(round(dur(e) * FPS))
    if e[0] == "pan":
        _, d, c0, c1, w0, w1 = e
        for i in range(n):
            acc = None
            for s in range(3):                         # 3-sample motion blur
                u = eio((i + s / 3) / n); im = np.asarray(render_view(c0 + (c1 - c0) * u, w0 + (w1 - w0) * u), np.float32)
                acc = im if acc is None else acc + im
            enc.stdin.write((acc / 3).astype(np.uint8).tobytes())
    else:
        _, path, stn, s0, s1 = e
        fr = clip_frames(path, s0, s1)[:n]; base = render_view(ST[stn], CW0)
        for i, im in enumerate(fr):
            im = clip_view(im)
            if i < 4 and s0 < 0.5: im = Image.blend(base, im, (i + 1) / 5)   # later starts are cuts on action            # soft hand-over from the set to the clip
            enc.stdin.write(np.asarray(im).tobytes())
        bake(fr[-1], stn)
        nb = render_view(ST[stn], CW0)
        # (the next pan starts from the baked set; it now contains this clip's final state)
enc.stdin.close(); enc.wait()
# grade the plate, then add text + end card on top
g = subprocess.Popen(["ffmpeg", "-v", "error", "-i", OUT + ".plate.mp4", "-vf", GRADE, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
N = int(round(TOTAL * FPS)); TE = T0[-1]
for i in range(N):
    t = i / FPS
    if t < TE:
        b = g.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3))
        im = last.convert("RGBA"); d = ImageDraw.Draw(im)
        for lines, ti, to in CAPS:
            if ti - 0.1 <= t <= to + 0.3:
                for k, ln in enumerate(lines): pill(d, ln, FH(44), int((70 + 80 * k) * K), ti + 0.25 * k, t, t_out=to)
    else:
        u = t - TE; im = Image.new("RGBA", (W, H), GREEN + (255,)); d = ImageDraw.Draw(im)
        s = 0.9 + 0.1 * eo(u / 0.6); lw = int(460 * K * s); lh = int(LG.height * lw / LG.width)
        lg = LG.resize((lw, max(lh, 1)), Image.LANCZOS); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * eo(u / 0.5))))
        im.alpha_composite(lg, ((W - lw) // 2, int(380 * K) - lh // 2))
        pill(d, "עושר תזונתי טבעי", FH(62), int(524 * K), TE + 0.35, t, fg=WHITE, bg=(0, 0, 0, 0))
        pill(d, "כחלק מהשגרה שלכם.", FH(62), int(590 * K), TE + 0.55, t, fg=LIME, bg=(0, 0, 0, 0))
    enc.stdin.write(im.convert("RGB").tobytes())
enc.stdin.close(); enc.wait()
# natural sound of each action, placed exactly where the clip plays
ins, fl = [], []
for k, e in enumerate(TL):
    if e[0] == "act":
        j = len(ins) // 2; ins += ["-i", e[1]]; ms = int(T0[k] * 1000); d = e[4] - e[3]
        fl.append(f"[{j}:a]atrim={e[3]}:{e[4]},asetpts=PTS-STARTPTS,afade=t=in:d=0.1,afade=t=out:st={d - 0.3}:d=0.3,adelay={ms}|{ms}[a{j}]")
lab = "".join(f"[a{j}]" for j in range(len(ins) // 2))
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl) + f";{lab}amix=inputs={len(ins) // 2}:normalize=0,apad=whole_dur={TOTAL}[o]",
                "-map", "[o]", "-ac", "2", "-ar", "48000", OUT.replace(".mp4", "_foley.wav")], check=True)
print("total", round(TOTAL, 2), "segments", [round(x, 2) for x in T0])
