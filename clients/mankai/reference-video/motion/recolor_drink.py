# Recolor the pale drink in the glass to deep Mankai green. Usage: recolor.py in.mp4 out.mp4 [preview_t]
import sys, subprocess, numpy as np
from PIL import Image
SRC, OUT = sys.argv[1:3]; PREV = float(sys.argv[3]) if len(sys.argv) > 3 else None
W, H = 720, 1280
BOX = (0, 430, 285, 720)                         # region the glass travels through (x0,y0,x1,y1)
TARGET = np.array([58, 96, 30], np.float32)      # deep leafy Mankai green
KEYS = [(5.45, -10, 690, 45), (5.5, 12, 670, 50), (5.6, 56, 608, 56), (5.7, 96, 576, 56), (5.8, 120, 576, 51), (5.9, 136, 560, 48),
        (6.0, 138, 553, 46), (6.3, 142, 552, 45), (6.6, 148, 551, 45)]   # (t, cx, cy, liquid radius) tracked by eye
YY, XX = np.mgrid[BOX[1]:BOX[3], BOX[0]:BOX[2]]
def proc(a, t=None):
    x0, y0, x1, y1 = BOX; r = a[y0:y1, x0:x1].astype(np.float32)
    R, G, B = r[..., 0], r[..., 1], r[..., 2]
    disk = 0; lim = 1
    if t is not None:
        if t < 5.45: lim = 0
        elif t <= 6.6:                                                # glass in motion: hand-tracked liquid disk
            kx = [k[0] for k in KEYS]; cx, cy, rr = (np.interp(t, kx, [k[i] for k in KEYS]) for i in (1, 2, 3))
            d = np.hypot(XX - cx, YY - cy)
            disk = np.clip((rr - d) / 5, 0, 1) * ((R - G) < 25) * min(1.0, (6.6 - t) / 0.25); lim = np.clip((rr + 8 - d) / 5, 0, 1)
        else: lim = np.clip((62 - np.hypot(XX - 151, YY - 551)) / 5, 0, 1)
    m = ((B < 0.74 * G) & (R - G < 22) & (G > 40)).astype(np.float32)
    from scipy.ndimage import binary_closing, binary_fill_holes, gaussian_filter
    m = gaussian_filter(binary_fill_holes(binary_closing(m > 0, iterations=3)).astype(np.float32), 1.5)
    m = np.maximum(m * lim, disk)
    lum = (0.3 * R + 0.59 * G + 0.11 * B)[..., None] / 200.0          # keep highlights/shading
    col = np.clip(TARGET * (0.3 + 0.62 * lum) + np.clip(lum - 0.95, 0, None) * 300, 0, 255)
    r = r * (1 - m[..., None]) + col * m[..., None]
    a = a.copy(); a[y0:y1, x0:x1] = r.astype(np.uint8); return a
if PREV is not None:
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(PREV), "-i", SRC, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = np.frombuffer(b, np.uint8).reshape(H, W, 3); Image.fromarray(np.hstack([a, proc(a, PREV)])[380:780, 0:1100]).save(OUT); sys.exit()
    Image.fromarray(np.hstack([a, proc(a)])[380:780, 0:1100]).save(OUT); sys.exit()
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "60", "-i", "-",
                        "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
i = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    enc.stdin.write(proc(np.frombuffer(b, np.uint8).reshape(H, W, 3), i / 60).tobytes()); i += 1
enc.stdin.close(); enc.wait()
