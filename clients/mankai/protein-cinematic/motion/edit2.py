# Mankai "complete protein" cinematic edit v2: one continuous Kling 4.0 take along the counter, approved text standard (x1.5 for 1080x1920).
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
# one continuous take (4 chained first/last-frame segments) + short hold on the products + end card
SHOTS = [("oner/oner.mp4", 0.0, 24.1, 0), ("hold", 0, 1.5, 0), (None, 0, 3.8, -1)]
CAPS = {1: ["חלבון מלא.", "שומעים את זה הרבה. אבל מה זה בעצם?"],
        2: ["יש תשע חומצות אמינו שהגוף לא מייצר בעצמו.", "את כולן צריך לקבל מהמזון."],
        3: ["חלבון שמכיל את כל התשע", "נקרא חלבון מלא."],
        4: ["מנקאי הוא ירק שמכיל חלבון מלא,", "לצד כ־60 רכיבי תזונה חיוניים."],
        5: ["כפית אחת ביום."]}
# captions change while the camera glides between stations: (id, in, out)
CAPT = [(1, 0.25, 4.2), (2, 4.45, 9.4), (3, 9.65, 13.6), (4, 13.85, 19.6), (5, 19.85, 25.6)]
TOTAL = sum(x[2] for x in SHOTS)
def pill(d, txt, font, y, t_in, t, fg=GREEN, bg=(255, 255, 255, 235), pad=(33, 18), t_out=None):
    a = eo((t - t_in) / 0.28)
    if t_out is not None: a *= 1 - eio((t - t_out) / 0.25)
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
    n = int(round(dur * FPS)); it = frames(src, s0) if src and src != "hold" else None; last = None
    for i in range(n):
        t = T + i / FPS
        if src == "hold":                                            # gentle push-in on the final frame
            z = 1 + 0.018 * eio((t - T) / dur); cw, ch = W / z, H / z
            im = HOLD.resize((W, H), Image.LANCZOS, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)).convert("RGBA")
        elif src:
            fr = next(it, None); last = fr if fr is not None else last; im = last.convert("RGBA"); HOLD = last
        else:
            u = t - T; im = Image.new("RGBA", (W, H), GREEN + (255,)); d = ImageDraw.Draw(im)
            s = 0.9 + 0.1 * eo(u / 0.6); lw = int(460 * K * s); lh = int(LG.height * lw / LG.width)
            lg = LG.resize((lw, max(lh, 1)), Image.LANCZOS); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * eo(u / 0.5))))
            im.alpha_composite(lg, ((W - lw) // 2, int(380 * K) - lh // 2))
            pill(d, "עושר תזונתי טבעי", FH(62), int(524 * K), T + 0.35, t, fg=WHITE, bg=(0, 0, 0, 0))
            pill(d, "כחלק מהשגרה שלכם.", FH(62), int(590 * K), T + 0.55, t, fg=LIME, bg=(0, 0, 0, 0))
        if c == 0:
            L = Image.new("RGBA", (W, H)); dl = ImageDraw.Draw(L)
            for cid, ti, to in CAPT:
                if ti - 0.1 <= t <= to + 0.3:
                    for k, ln in enumerate(CAPS[cid]): pill(dl, ln, FH(44), int((70 + 80 * k) * K), ti + 0.25 * k, t, t_out=to)
            im.alpha_composite(L)
        enc.stdin.write(im.convert("RGB").tobytes())
    T += dur
enc.stdin.close(); enc.wait(); print("total", round(T, 2))
