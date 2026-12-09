# Mankai "complete protein" cinematic edit: Veo/Kling shots, hard cuts, approved text standard (x1.5 for 1080x1920).
# Usage (from protein-cinematic/): python3 -I motion/edit.py <fonts_dir> <logo.png> <out_video_only.mp4>
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
FD, LOGO, OUT = sys.argv[1:4]
K = 1.5
W, H, FPS = 1080, 1920, 24
GREEN, LIME, WHITE = (0, 67, 18), (192, 249, 110), (255, 255, 255)
FH = lambda s: ImageFont.truetype(f"{FD}/Manhattan-650.ttf", int(s * K))
FB = lambda s: ImageFont.truetype(f"{FD}/SimonaPro-Medium.ttf", int(s * K))
def eo(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def eio(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
# shots: (source, start, duration, caption id)
SHOTS = [("shots/v1.mp4", 0.0, 2.8, 1), ("shots/v2.mp4", 0.2, 2.8, 1),
         ("shots/v3.mp4", 0.0, 2.2, 2), ("shots/v3.mp4", 3.05, 2.95, 2),
         ("shots/v4.mp4", 0.0, 3.9, 3),
         ("shots/v5.mp4", 0.0, 3.8, 4), ("shots/v6.mp4", 0.2, 2.4, 4), ("shots/v6.mp4", 2.6, 3.3, 5),
         ("shots/v7.mp4", 0.5, 4.5, 0), (None, 0, 3.8, -1)]
CAPS = {1: ["חלבון מלא.", "שומעים את זה הרבה. אבל מה זה בעצם?"],
        2: ["יש תשע חומצות אמינו שהגוף לא מייצר בעצמו.", "את כולן צריך לקבל מהמזון."],
        3: ["חלבון שמכיל את כל התשע", "נקרא חלבון מלא."],
        4: ["מנקאי הוא ירק שמכיל חלבון מלא,", "לצד כ־60 רכיבי תזונה חיוניים."],
        5: ["כפית אחת ביום."]}
T0 = {}; t = 0
for src, s0, dur, c in SHOTS:
    T0.setdefault(c, t); t += dur
TOTAL = t
def pill(d, txt, font, y, t_in, t, fg=GREEN, bg=(255, 255, 255, 235), pad=(33, 18)):
    a = eo((t - t_in) / 0.28)
    if a <= 0: return
    dy = int(18 * (1 - a)); bb = d.textbbox((0, 0), txt, font=font, direction="rtl", language="he"); tw = bb[2] - bb[0]
    ph = int(font.size * 1.05) + 2 * pad[1]; x = (W - tw) // 2; top = y + dy; cy = top + ph / 2
    if bg[3] > 0: d.rounded_rectangle([x - pad[0], top, x + tw + pad[0], top + ph], radius=ph // 2, fill=bg[:3] + (int(bg[3] * a),))
    d.text((x - bb[0], cy - (bb[1] + bb[3]) / 2), txt, font=font, fill=fg + (int(255 * a),), direction="rtl", language="he")
def frames(path, s0):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(s0), "-i", path, "-vf",
                          f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},eq=contrast=1.04:saturation=1.03,vignette=angle=PI/6,noise=alls=3:allf=t",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: return
        yield Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3))
LG = Image.open(LOGO).convert("RGBA"); LG = LG.crop(LG.getbbox())
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", OUT],
                       stdin=subprocess.PIPE)
T = 0.0
for src, s0, dur, c in SHOTS:
    n = int(round(dur * FPS)); it = frames(src, s0) if src else None; last = None
    for i in range(n):
        t = T + i / FPS
        if src:
            fr = next(it, None); last = fr if fr is not None else last; im = last.convert("RGBA")
        else:
            u = t - T; im = Image.new("RGBA", (W, H), GREEN + (255,)); d = ImageDraw.Draw(im)
            s = 0.9 + 0.1 * eo(u / 0.6); lw = int(460 * K * s); lh = int(LG.height * lw / LG.width)
            lg = LG.resize((lw, max(lh, 1)), Image.LANCZOS); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * eo(u / 0.5))))
            im.alpha_composite(lg, ((W - lw) // 2, int(380 * K) - lh // 2))
            pill(d, "עושר תזונתי טבעי", FH(62), int(524 * K), T + 0.35, t, fg=WHITE, bg=(0, 0, 0, 0))
            pill(d, "כחלק מהשגרה שלכם.", FH(62), int(590 * K), T + 0.55, t, fg=LIME, bg=(0, 0, 0, 0))
        if c > 0:
            L = Image.new("RGBA", (W, H)); dl = ImageDraw.Draw(L)
            for k, ln in enumerate(CAPS[c]): pill(dl, ln, FH(44), int((70 + 80 * k) * K), T0[c] + 0.3 + 0.25 * k, t)
            im.alpha_composite(L)
        enc.stdin.write(im.convert("RGB").tobytes())
    T += dur
enc.stdin.close(); enc.wait(); print("total", round(T, 2))
# natural sound from the shots, cut exactly with the picture
ins, fl, t0 = [], [], 0.0
for src, s0, dur, c in SHOTS:
    if src and "audio" in subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", src], capture_output=True, text=True).stdout:
        k = len(ins) // 2; ins += ["-i", src]; ms = int(t0 * 1000)
        fl.append(f"[{k}:a]atrim={s0}:{s0 + dur},asetpts=PTS-STARTPTS,afade=t=in:d=0.06,afade=t=out:st={dur - 0.1}:d=0.1,adelay={ms}|{ms}[a{k}]")
    t0 += dur
lab = "".join(f"[a{i}]" for i in range(len(ins) // 2))
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl) + f";{lab}amix=inputs={len(ins) // 2}:normalize=0,apad=whole_dur={T}[o]",
                "-map", "[o]", "-ac", "2", "-ar", "48000", OUT.replace(".mp4", "_foley.wav")], check=True)
