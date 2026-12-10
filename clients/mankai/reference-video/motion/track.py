# track 6 table points through the rising-camera clip; fit similarity per frame -> json
import sys, json, subprocess, numpy as np
from PIL import Image
CLIP, CFG, OUT = sys.argv[1:4]
P = json.load(open(CFG))["points"]; names = list(P)
W, H = 720, 1280; D = 2; w, h = W // D, H // D
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", CLIP, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
p0 = np.array([[P[n][0] * W / 1080 / D, P[n][1] * H / 1920 / D] for n in names])
R = 22                                                                # template half-size (half-res px)
def patch(img, c, r): x, y = int(round(c[0])), int(round(c[1])); return img[y - r:y + r, x - r:x + r]
T0 = [patch(F[0], c, R) for c in p0]
def ncc_search(img, tmpl, c, rad):
    best, bp = -2, c
    t = tmpl - tmpl.mean(); tn = np.sqrt((t * t).sum()) + 1e-6; r = tmpl.shape[0] // 2
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            q = patch(img, (c[0] + dx, c[1] + dy), r)
            if q.shape != tmpl.shape: continue
            q = q - q.mean(); v = (q * t).sum() / (np.sqrt((q * q).sum()) * tn + 1e-6)
            if v > best: best, bp = v, (c[0] + dx, c[1] + dy)
    return np.array(bp, float), best
def fit(a, b):                                                        # similarity b = s*a + t (no rotation)
    am, bm = a.mean(0), b.mean(0); A, B = a - am, b - bm
    s = (A * B).sum() / (A * A).sum(); t = bm - s * am; return s, t
par = [(1.0, 0.0, 0.0)]; s, t = 1.0, np.zeros(2)
for k in range(1, len(F)):
    pred = s * p0 + t; found = []; scores = []
    for i, c in enumerate(p0):
        rr = max(6, int(round(R * s)))
        tm = np.asarray(Image.fromarray(T0[i]).resize((2 * rr, 2 * rr), Image.BILINEAR), np.float32)
        q, sc = ncc_search(F[k], tm, pred[i], 4); found.append(q); scores.append(sc)
    found = np.array(found); ok = np.array(scores) > 0.5
    if ok.sum() >= 3:
        s2, t2 = fit(p0[ok], found[ok]); err = np.linalg.norm(s2 * p0 + t2 - found, axis=1)
        good = ok & (err < 3)
        if good.sum() >= 3: s2, t2 = fit(p0[good], found[good])
        s, t = s2, t2
    par.append((float(s), float(t[0] * D), float(t[1] * D)))
    if k % 30 == 0: print(k, round(s, 4), (t * D).round(1), np.round(scores, 2), flush=True)
json.dump(par, open(OUT, "w"))
