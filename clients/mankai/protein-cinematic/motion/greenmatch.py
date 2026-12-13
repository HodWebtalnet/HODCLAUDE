# Match the stirred drink in the jar clip to the real Mankai-in-water colour from the client's own photos
import numpy as np
from PIL import Image
def rgb2lab(a):
    c = a / 255.0; c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def lab2rgb(l):
    fy = (l[..., 0] + 16) / 116; fx = fy + l[..., 1] / 500; fz = fy - l[..., 2] / 200
    f = np.stack([fx, fy, fz], -1); xyz = np.where(f > 0.2069, f ** 3, (f - 16 / 116) / 7.787) * np.array([0.95047, 1.0, 1.08883])
    Mi = np.linalg.inv(np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]))
    c = xyz @ Mi.T; c = np.where(c > 0.0031308, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055, 12.92 * c)
    return np.clip(c * 255, 0, 255)
def green_px(a, loose=False):                         # green pixels (loose: also the pale see-through parts of the drink)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    if loose: return (g > r * 1.04) & (g > b * 1.12) & (g - np.minimum(r, b) > 10)
    return (g > r * 1.15) & (g > b * 1.3) & (g - np.minimum(r, b) > 25)
def ref_stats():
    px = []
    for f, box in [("v5/ref/p612_A.jpg", (158, 585, 495, 900)), ("v5/ref/v_story612_3.jpg", (200, 384, 432, 560)),
                   ("v5/ref/drink.png", (290, 160, 400, 470))]:
        a = np.asarray(Image.open(f).convert("RGB").crop(box), np.float64); px.append(a[green_px(a)])
    lab = rgb2lab(np.concatenate(px)); return lab.mean(0), lab.std(0)
REF = ref_stats()
def make_matcher(src_frames, region):                 # src stats from the finished drink in the clip
    x0, y0, x1, y1 = region; px = []
    for a in src_frames:
        c = a[y0:y1, x0:x1].astype(np.float64); px.append(c[green_px(c)])
    lab = rgb2lab(np.concatenate(px)); sm, ss = lab.mean(0), lab.std(0); rm, rs = np.array([34.1, -15.3, 39.8]), np.array([9.8, 3.5, 7.1])  # measured on the liquid in the client photo p612_A
    rng = np.random.default_rng(7); from PIL import ImageFilter as _F
    def _blur(n, r): return np.asarray(Image.fromarray(((n - n.min()) / (np.ptp(n) + 1e-9) * 255).astype(np.uint8)).filter(_F.GaussianBlur(r)), np.float64)
    NZ = 0.35 * _blur(rng.random(a_shape := (1920, 1200)), 1.6) + 0.65 * _blur(rng.random(a_shape), 9)
    NZ = (NZ - NZ.mean()) / NZ.std()                  # fine suspended leaf particles + soft cloudiness
    def apply(a, mask, k=0):                          # mask: HxWx1 float, bowl region (feathered); k: frame index
        f = a.astype(np.float64); g = green_px(f, True).astype(np.float64)
        from PIL import ImageFilter
        g = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float64)[..., None] / 255
        lab = rgb2lab(f); lab = (lab - sm) / ss * rs + rm
        off = int(k * 1.5) % 120; lab[..., 0] += 1.6 * NZ[:, off:off + 1080]   # particles drift slowly with the stir
        out = lab2rgb(lab)
        w = g * mask; return (f * (1 - w) + out * w).astype(np.uint8)
    return apply, (sm, ss), REF
