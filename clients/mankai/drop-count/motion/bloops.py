# Tuned water-drop "bloop" per counter step (no clicks) + hero boom. Usage: bloops.py '<render json>' <root_midi> out.wav
import sys, json, wave, numpy as np
J = json.loads(sys.argv[1]); ROOT = int(sys.argv[2]); OUT = sys.argv[3]; SR = 48000
N = int(J["total"] * SR); y = np.zeros(N); rng = np.random.default_rng(1)
steps = [0, 2, 4, 7, 9, 12]                                            # major pentatonic from the root
def bloop(m, dur=0.45):
    t = np.arange(int(dur * SR)) / SR; f0 = 440 * 2 ** ((m - 69) / 12)
    f = f0 * (1 + 0.4 * np.minimum(t / 0.05, 1))                      # pitch glides up 1.4x in 50 ms
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1, t / 0.008) * np.exp(-t / 0.12)
    return env * (np.sin(ph) + 0.3 * np.sin(2 * ph))
def whoosh(dur=0.2):
    n = int(dur * SR); w = np.cumsum(rng.standard_normal(n)); w -= np.convolve(w, np.ones(400) / 400, "same")   # soft noise
    a = 0.0; out = np.zeros(n)
    for i in range(n):                                                  # one-pole low-pass sweeping 400 Hz -> 3 kHz
        fc = 400 * (3000 / 400) ** (i / n); k = 1 - np.exp(-2 * np.pi * fc / SR); a += k * (w[i] - a); out[i] = a
    return out / (np.abs(out).max() + 1e-9) * np.sin(np.linspace(0, np.pi, n)) * 0.25
def add(sig, at):
    i = int(at * SR)
    if i < 0: sig = sig[-i:]; i = 0
    y[i:i + len(sig)] += sig[:N - i]
for k, (name, tl) in enumerate(J["land"].items()):
    if k < 6:
        add(whoosh(), tl - 0.2); add(bloop(ROOT + 12 + steps[k]), tl)
    else:                                                               # hero: chord bloom + soft sub boom
        for m in (ROOT + 24, ROOT + 31): add(bloop(m, 1.6) * 0.7, tl)
        t = np.arange(int(1.2 * SR)) / SR; add(np.sin(2 * np.pi * 50 * t) * np.exp(-t / 0.4) * np.minimum(1, t / 0.01) * 0.8, tl)
y = y / np.abs(y).max() * 0.6
with wave.open(OUT, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
