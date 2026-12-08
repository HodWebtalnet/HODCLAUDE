# "Green routine" v2 edit: 5 Kling 4.0 shots + end card, approved text standard (scaled x1.5 for 1080x1920).
# Usage: python3 -I edit.py <fonts_dir> <logo.png> <out_video_only.mp4>
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, LOGO, OUT = sys.argv[1:4]
K = 1.5
SP = 1.35  # footage playback speed
W, H, FPS = 1080, 1920, 24
GREEN, LIME, WHITE = (0, 67, 18), (192, 249, 110), (255, 255, 255)
FH = lambda s: ImageFont.truetype(f"{FD}/Manhattan-650.ttf", int(s * K))
def eo(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def eio(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
# (name, duration, source clip, source start, caption)
SHOTS = [("s1", 3.7, "v2/v1.mp4", 0.0, "כפית כשמתחשק לערבב."), ("s2", 3.7, "v2/v2.mp4", 0.0, "כמוסות כשנוח לקחת."),
         ("s3", 3.7, "v2/v3.mp4", 0.0, "או בחביתה של הבוקר."), ("s4", 3.7, "v2/v4.mp4", 0.0, "או ביוגורט."),
         ("s5", 4.4, "v2/v5.mp4", 0.0, "שיגרה ירוקה. איך שנוח לכם."), ("end", 3.0, None, 0, None)]
def pill(d, txt, font, y, t_in, t, fg=GREEN, bg=(255, 255, 255, 235), pad=(33, 18)):
    a = eo((t - t_in) / 0.22)
    if a <= 0: return
    dy = int(18 * (1 - a)); bb = d.textbbox((0, 0), txt, font=font, direction="rtl", language="he"); tw = bb[2] - bb[0]
    ph = int(font.size * 1.05) + 2 * pad[1]; x = (W - tw) // 2; top = y + dy; cy = top + ph / 2
    if bg[3] > 0: d.rounded_rectangle([x - pad[0], top, x + tw + pad[0], top + ph], radius=ph // 2, fill=bg[:3] + (int(bg[3] * a),))
    d.text((x - bb[0], cy - (bb[1] + bb[3]) / 2), txt, font=font, fill=fg + (int(255 * a),), direction="rtl", language="he")
def frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"setpts=PTS/{SP},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: return
        yield Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3))
LG = Image.open(LOGO).convert("RGBA"); LG = LG.crop(LG.getbbox())
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
T = 0.0
for name, dur, src, s0, cap in SHOTS:
    n = int(round(dur * FPS)); it = frames(src) if src else None; last = None
    for i in range(n):
        t = i / FPS
        if src:
            fr = next(it, None); last = fr if fr is not None else last; im = last.convert("RGBA")
        else:
            im = Image.new("RGBA", (W, H), GREEN + (255,)); d = ImageDraw.Draw(im)
            s = 0.9 + 0.1 * eo(t / 0.6); lw = int(460 * K * s); lh = int(LG.height * lw / LG.width)
            lg = LG.resize((lw, max(lh, 1)), Image.LANCZOS); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * eo(t / 0.5))))
            im.alpha_composite(lg, ((W - lw) // 2, int(380 * K) - lh // 2))
            pill(d, "ירק מים טבעי.", FH(62), int(524 * K), 0.35, t, fg=WHITE, bg=(0, 0, 0, 0)); pill(d, "גדל בקיבוץ בארי.", FH(62), int(590 * K), 0.55, t, fg=LIME, bg=(0, 0, 0, 0))
        if cap: L = Image.new("RGBA", (W, H)); pill(ImageDraw.Draw(L), cap, FH(44), int(70 * K), 0.25, t); im.alpha_composite(L)
        enc.stdin.write(im.convert("RGB").tobytes())
    T += dur
enc.stdin.close(); enc.wait(); print("total", T)
