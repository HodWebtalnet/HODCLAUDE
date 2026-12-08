# Soft marimba-like tone per counter step, rising C-major pentatonic; chord on the last. Usage: ticks.py '<render json>' out.wav
import sys, json, wave, numpy as np
J = json.loads(sys.argv[1]); OUT = sys.argv[2]; SR = 48000
N = int(J["total"] * SR); y = np.zeros(N)
notes = [72, 74, 76, 79, 81, 84, [84, 88, 91]]                       # C5 D5 E5 G5 A5 C6, then C6-E6-G6
def tone(m, dur=0.6):
    t = np.arange(int(dur * SR)) / SR; f = 440 * 2 ** ((m - 69) / 12)
    env = np.exp(-t * 9) * np.minimum(1, t / 0.004)
    return env * (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 30))
for k, (name, tl) in enumerate(J["land"].items()):
    ms = notes[k] if isinstance(notes[k], list) else [notes[k]]
    s = sum(tone(m, 1.2 if len(ms) > 1 else 0.6) for m in ms) / len(ms)
    i = int(tl * SR); y[i:i + len(s)] += s[:N - i]
y = y / np.abs(y).max() * 0.5
with wave.open(OUT, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
