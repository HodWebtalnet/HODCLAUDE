# "Green routine" v4 edit: 4 Veo 3.1 shots + Kling product shot + end card, approved text standard (scaled x1.5 for 1080x1920).
# Usage: python3 -I edit.py <fonts_dir> <logo.png> <out_video_only.mp4>
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, LOGO, OUT = sys.argv[1:4]
K = 1.5
W, H, FPS = 1080, 1920, 24
GREEN, LIME, WHITE = (0, 67, 18), (192, 249, 110), (255, 255, 255)
FH = lambda s: ImageFont.truetype(f"{FD}/Manhattan-650.ttf", int(s * K))
def eo(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def eio(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
# (name, duration, source clip, source start, caption)
# (name, duration, source clip, source start, playback speed, caption)
SHOTS = [("s1", 6.0, "v4/v1.mp4", 0.0, 1.0, "כפית כשמתחשק לערבב."), ("s2", 4.0, "v4/v2c.mp4", 0.0, 1.0, "כמוסות כשנוח לקחת."),
         ("s3", 5.0, "v4/v3c.mp4", 0.8, 1.0, "או בחביתה של הבוקר."), ("s4", 6.0, "v4/v4.mp4", 0.0, 1.0, "או ביוגורט."),
         ("s5", 5.0, "v2/v5.mp4", 0.0, 1.0, "שיגרה ירוקה. איך שנוח לכם."), ("end", 4.0, None, 0, 1.0, None)]
def pill(d, txt, font, y, t_in, t, fg=GREEN, bg=(255, 255, 255, 235), pad=(33, 18)):
    a = eo((t - t_in) / 0.22)
    if a <= 0: return
    dy = int(18 * (1 - a)); bb = d.textbbox((0, 0), txt, font=font, direction="rtl", language="he"); tw = bb[2] - bb[0]
    ph = int(font.size * 1.05) + 2 * pad[1]; x = (W - tw) // 2; top = y + dy; cy = top + ph / 2
    if bg[3] > 0: d.rounded_rectangle([x - pad[0], top, x + tw + pad[0], top + ph], radius=ph // 2, fill=bg[:3] + (int(bg[3] * a),))
    d.text((x - bb[0], cy - (bb[1] + bb[3]) / 2), txt, font=font, fill=fg + (int(255 * a),), direction="rtl", language="he")
def frames(path, s0, sp):
    mi = f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if sp < 1 else ""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(s0), "-i", path, "-vf", f"setpts=PTS/{sp},{mi}fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: return
        yield Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3))
LG = Image.open(LOGO).convert("RGBA"); LG = LG.crop(LG.getbbox())
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
T = 0.0
for name, dur, src, s0, sp, cap in SHOTS:
    n = int(round(dur * FPS)); it = frames(src, s0, sp) if src else None; last = None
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
# natural foley track from the generated shots (silence where a clip has none)
ins, fl, t0 = [], [], 0.0
for name, dur, src, s0, sp, cap in SHOTS:
    has = src and "audio" in subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", src], capture_output=True, text=True).stdout
    if has:
        k = len(ins) // 2; ins += ["-i", src]; ms = int(t0 * 1000)
        fl.append(f"[{k}:a]atrim={s0}:{s0 + dur * sp},asetpts=PTS-STARTPTS,atempo={sp},afade=t=in:d=0.08,afade=t=out:st={dur - 0.12}:d=0.12,adelay={ms}|{ms}[a{k}]")
    t0 += dur
n = len(fl); lab = "".join(f"[a{i}]" for i in range(len(ins) // 2))
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl) + f";{lab}amix=inputs={n}:normalize=0,apad=whole_dur={T}[o]",
                "-map", "[o]", "-ac", "2", "-ar", "48000", OUT.replace(".mp4", "_foley.wav")], check=True)
