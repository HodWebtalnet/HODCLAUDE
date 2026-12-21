# "One ingredient" reel #1 v4: complete protein. Edit + motion-typography system (see plan/03_edit.md).
# 1080x1920, 24 fps (Kling's native rate: no 24->30 judder), 15.0 s, hard cuts on motion, one filmic grade.
# Type: brand system, no capsules. Manhattan 650 headline + Simona Pro body, dark green #004312 on the bright
# negative space of the shot, a near-invisible feathered light scrim behind the block for guaranteed contrast,
# one lime "highlighter" stroke on the payoff line. End frame = real jar still/clip + logo + text 5.
#
# Usage (run from one-scoop/v4/):
#   python3 -I edit.py <fonts_dir> <logo.png> <out.mp4> [--stills t1,t2,...] [--music m.mp3] [--sfx dir]
#   --stills  writes a contact sheet (graded, with type) of the given times to <out> instead of a video
#   --music   original 15 s track (mixed, faded, loudness-normalised); --sfx  folder with foley files named as in SFX
# To drop in the real v4 shots: edit SHOTS (clip/still path, source in-point, speed, push-in, per-shot fix).
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD, LOGO, OUT = sys.argv[1:4]
def opt(name, conv=str):
    return conv(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else None
STILLS = opt("--stills", lambda s: [float(x) for x in s.split(",")])
MUSIC, SFXDIR = opt("--music"), opt("--sfx")
W, H, FPS = 1080, 1920, 24
GREEN, LIME, WHITE, INK = (0, 67, 18), (193, 249, 110), (255, 255, 255), (0, 0, 0)
SAFE = (210, 1485)

def clamp(u): return min(max(u, 0.0), 1.0)
def eo(u): u = clamp(u); return 1 - (1 - u) ** 4                 # quart-out: fast start, long soft landing
def eio(u): u = clamp(u); return u * u * (3 - 2 * u)

# ---------------- shots ----------------
# Timing grid: 100 BPM, every cut on a half-beat (0.3 s). 2.4 | 3.3 | 2.7 | 3.6 | 3.0 = 15.0 s. The end frame lands on
# the downbeat of bar 6 (12.0 s), where the music resolves.
# src: .mp4 clip or .png still. s0: source in-point (s). sp: playback speed (<1 = slow-mo of a 24 fps source is
# frame-doubling; only use with 48/60 fps sources or keep >= 0.9). z: digital push-in (start, end), LINEAR so the
# camera is still moving at the cut (cut on motion). ay: vertical anchor of the push (0 top .. 1 bottom).
# fix: per-shot ffmpeg pre-correction to match shots BEFORE the global grade (exposure / white balance).
# xf: transition INTO this shot: 0 = hard cut (default), n = n-frame soft cut (only for a match cut that needs it).
SHOTS = [
    dict(src="clips/s1g.mp4",  s0=0.00, dur=7.2, sp=1.0, z=(1.00, 1.00), ay=0.55, fix="", xf=0),  # 1 heap + spoon (real powder colour), long dolly-in
    dict(src="clips/s3a3.mp4", s0=0.00, dur=3.6, sp=1.0, z=(1.00, 1.03), ay=0.70, fix="", xf=10),  # 3 powder -> greens
    dict(src="clips/s3b.mp4",  s0=0.00, dur=3.6, sp=1.0, z=(1.00, 1.02), ay=0.70, fix="", xf=10),  # 3b mixed + straw
    dict(src="clips/s4e.mp4",  s0=0.10, dur=4.3, sp=1.0, z=(1.00, 1.02), ay=0.65, fix="", xf=10),  # 4 desk: hand lifts glass to drink
    dict(src="clips/s5f.mp4",  s0=0.25, dur=4.6, sp=1.0, z=(1.00, 1.00), ay=0.75, fix="", xf=10),  # 5 hand takes the full glass out
    dict(src="clips/s6f.mp4",  s0=0.20, dur=4.0, sp=1.0, z=(1.00, 1.00), ay=0.75, fix="", xf=4),  # 6 pack shot: three jars
    dict(src="stills/green_end.png", s0=0.0, dur=3.3, sp=1.0, z=(1.00, 1.00), ay=0.5, fix="", xf=10),  # 7 brand-green end card
]
T0 = [0.0]
for s in SHOTS: T0.append(round(T0[-1] + s["dur"], 4))
TOTAL = T0[-1]
NF = int(round(TOTAL * FPS))
print("cuts", T0, "total", TOTAL)

# ---------------- typography ----------------
FONT = {"M": "Manhattan-650.ttf", "B": "SimonaPro-Bold.ttf", "R": "SimonaPro-Regular.ttf"}
_fc = {}
def font(kind, size):
    k = (kind, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(f"{FD}/{FONT[kind]}", size)
    return _fc[k]
# A line: (text, font kind, size, flags). Flags: "mark" = lime highlighter stroke behind the line.
# Line breaks are by meaning; the words are the client's, unchanged (asserted below).
CAPS = [
    dict(shot=0, until=3.5, mode="green", top=250, lines=[
        ("חלבון מלא.", "M", 96, ""),
        ("שומעים את זה הרבה.", "B", 54, ""),
        ("אבל מה זה בעצם?", "B", 54, "")]),
    dict(shot=0, at=3.6, mode="green", top=250, lines=[
        ("יש תשע חומצות אמינו", "M", 80, ""),
        ("שהגוף לא מייצר בעצמו.", "M", 80, ""),
        ("את כולן צריך לקבל מהמזון.", "B", 52, "")]),
    dict(shot=1, mode="green", top=250, lines=[
        ("חלבון שמכיל את כל התשע", "B", 56, ""),
        ("נקרא חלבון מלא.", "M", 92, "mark")]),
    dict(shot=2, mode="green", top=250, lines=[           # same headline/body proportion as the end card
        ("מנקאי הוא ירק", "M", 100, ""),
        ("שמכיל חלבון מלא,", "M", 100, "")]),
    dict(shot=3, until=2.8, mode="green", top=215, lines=[
        ("לצד עושר תזונתי יוצא דופן", "B", 54, ""),
        ("הכולל רכיבי תזונה חיוניים.", "B", 54, "")]),
    dict(shot=5, mode="green", top=215, logo=240, lines=[
        ("כפית אחת ביום.", "M", 100, ""),
        ("מנקאי. עושר תזונתי טבעי", "B", 54, ""),
        ("כחלק מהשגרה שלכם.", "B", 54, "")]),
]
CARD = dict(shot=6, mode="card", top=330, logo=300, lines=[
    ("כפית אחת ביום.", "M", 132, "white"),
    ("מנקאי. עושר תזונתי טבעי", "B", 66, "white"),
    ("כחלק מהשגרה שלכם.", "B", 66, "lime")])
EXACT = ["חלבון מלא. שומעים את זה הרבה. אבל מה זה בעצם?",
         "יש תשע חומצות אמינו שהגוף לא מייצר בעצמו. את כולן צריך לקבל מהמזון.",
         "חלבון שמכיל את כל התשע נקרא חלבון מלא.",
         "מנקאי הוא ירק שמכיל חלבון מלא, לצד עושר תזונתי יוצא דופן הכולל רכיבי תזונה חיוניים.",
         "כפית אחת ביום. מנקאי. עושר תזונתי טבעי כחלק מהשגרה שלכם."]
assert " ".join(l[0] for l in CARD["lines"]) == EXACT[4]
J = lambda c: " ".join(l[0] for l in c["lines"])
for got, e in zip([J(CAPS[0]), J(CAPS[1]), J(CAPS[2]), J(CAPS[3]) + " " + J(CAPS[4]), J(CAPS[5])], EXACT): assert got == e, (got, e)
# timing of a caption (relative to its shot): in at +0.10 s, lines staggered 0.09 s, 0.5 s quart-out rise of 26 px;
# out together over 0.18 s ending 1 frame before the cut, so every cut is a clean picture cut with no type on it.
# The end card builds: logo +0.15, headline +0.35, body +0.65 and holds to the last frame (loops cleanly on IG).
IN0, STAG, DIN, RISE, DOUT = 0.15, 0.12, 0.65, 18, 0.25
MAX_W = W - 2 * 90                                   # 900 px measure: 90 px side margins (UI-safe)

LG = Image.open(LOGO).convert("RGBA"); LG = LG.crop(LG.getbbox())
def tinted_logo(width, col):
    lg = LG.resize((width, int(LG.height * width / LG.width)), Image.LANCZOS)
    return Image.merge("RGBA", (*[Image.new("L", lg.size, v) for v in col], lg.getchannel("A")))

PILL_GAP = 14
def layout(cap):
    """Capsule stack: each line sits centred in its own capsule, height 1.05 x size + 30, gap 14 px."""
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    y, rows = cap["top"], []
    card = cap["mode"] == "card"
    if cap.get("logo"):
        lg = tinted_logo(cap["logo"], LIME if card else GREEN)
        rows.append(("logo", lg, 330 if card else y)); y += 0 if card else lg.height + 40
    if card: y = 800
    for txt, kind, size, flags in cap["lines"]:
        f = font(kind, size)
        bb = d.textbbox((0, 0), txt, font=f, direction="rtl", language="he", anchor="ls")
        ph = int(size * (1.0 if card else 1.05) + (0 if card else 30)); tw = bb[2] - bb[0]
        assert tw + 70 <= MAX_W + 60, (txt, tw)
        # optical centre: middle of the letters' ink box
        base = y + ph / 2 - (bb[1] + bb[3]) / 2
        rows.append(("txt", (txt, f, size, flags, tw, bb, y, ph), base))
        y += ph + ((34 if size > 100 else 6) if card else PILL_GAP)
    bottom = y - PILL_GAP
    assert SAFE[0] <= cap["top"] and bottom <= SAFE[1], ("outside safe zone", cap["top"], bottom)
    return rows, bottom

def scrim_mask(rows, top, bottom):
    """Feathered soft field behind the block: extra contrast without a visible box."""
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    wmax = max([r[1][4] for r in rows if r[0] == "txt"] + [0])
    x0, x1 = (W - wmax) / 2 - 70, (W + wmax) / 2 + 70
    d.rounded_rectangle([x0, top - 50, x1, bottom + 40], radius=120, fill=255)
    return m.filter(ImageFilter.GaussianBlur(85))

for c in CAPS:
    c["rows"], c["bottom"] = layout(c)
    c["scrim"] = scrim_mask(c["rows"], c["top"], c["bottom"])
    s = c["shot"]; e = c.get("last", s); c["ti"] = T0[s] + c.get("at", 0) + IN0
    c["to"] = T0[e + 1] - 1 / FPS - DOUT if e + 1 < len(SHOTS) else 1e9
    if "until" in c: c["to"] = T0[s] + c["until"] - DOUT
    if e == len(SHOTS) - 1: c["ti"] = T0[s] + 0.15

CARD["rows"], CARD["bottom"] = layout(CARD); CARD["ti"] = T0[6] + 0.05; CARD["to"] = 1e9
CAPS.append(CARD)
SCRIM_A = {"green": (WHITE, 0.42), "white": (INK, 0.32)}
def text_layer(t):
    L = Image.new("RGBA", (W, H))
    for c in CAPS:
        if not (c["ti"] - 0.01 <= t <= c["to"] + DOUT + 0.01): continue
        out = 1 - eio((t - c["to"]) / DOUT)
        end = c.get("last", c["shot"]) == len(SHOTS) - 1
        fg = GREEN if c["mode"] == "green" else WHITE
        if c["mode"] == "card":                      # exact flat brand green over the graded plate
            ga = eio((t - T0[6]) / 0.45)
            L.alpha_composite(Image.new("RGBA", (W, H), GREEN + (int(255 * ga),)))
        d = ImageDraw.Draw(L)
        k = 0
        for kind, obj, base in c["rows"]:
            delay = (0.0 if kind == "logo" else 0.20 + (0.30 if k else 0) + STAG * k) if end else STAG * k
            a = eo((t - c["ti"] - delay) / DIN) * out
            if kind == "txt": k += 1
            if a <= 0: continue
            dy = RISE * (1 - a) - 8 * (1 - out)
            if kind == "logo":
                lg = obj.copy(); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
                L.alpha_composite(lg, ((W - lg.width) // 2, int(base + dy))); continue
            txt, f, size, flags, tw, bb, py, ph = obj
            if c["mode"] == "card":
                d.text((W / 2, base + dy), txt, font=f, fill=(LIME if flags == "lime" else WHITE) + (int(255 * a),),
                       anchor="ms", direction="rtl", language="he"); continue
            hi = "mark" in flags
            pw = tw + 2 * 34; x0 = (W - pw) / 2
            pill, ink = ((0, 67, 18, int(230 * a)), LIME) if hi else ((255, 255, 255, int(222 * a)), GREEN)
            d.rounded_rectangle([x0, py + dy, x0 + pw, py + dy + ph], radius=ph // 2, fill=pill)
            d.text((W / 2, base + dy), txt, font=f, fill=ink + (int(255 * a),), anchor="ms",
                   direction="rtl", language="he")
    return L

# ---------------- picture ----------------
def push(im, shot, u):
    """Cover-crop to W x H + digital push-in (linear in time) in ONE resample; box resize keeps it sub-pixel smooth."""
    z0, z1 = shot["z"]; z = z0 + (z1 - z0) * u
    sx, sy = im.width / W, im.height / H; s = min(sx, sy)
    w, h = W * s / z, H * s / z
    x0 = (im.width - w) / 2; y0 = (im.height - h) * shot["ay"]
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))
def decode(shot, n, start=0.0):
    """n frames of a shot from local time `start`, at FPS, source pre-corrected by shot['fix']."""
    if shot["src"].endswith(".png"):
        st = Image.open(shot["src"]).convert("RGB")
        if shot["fix"]:
            st = Image.fromarray(np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", shot["src"], "-vf", shot["fix"],
                 "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout, np.uint8)
                 .reshape(st.height, st.width, 3))
        for i in range(n): yield st
        return
    vf = ",".join(x for x in [shot["fix"], f"setpts=(PTS-STARTPTS)/{shot['sp']}", f"fps={FPS}",
                              f"scale={W}:-2:flags=lanczos"] if x)
    ss = shot["s0"] + start * shot["sp"]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", shot["src"], "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL)              # quiet: we close the pipe early on purpose
    hh = None; last = None
    for i in range(n):
        if hh is None:
            probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0", shot["src"]], capture_output=True, text=True).stdout.split(",")
            sw, sh = int(probe[0]), int(probe[1]); hh = int(round(sh * W / sw / 2) * 2)
        b = p.stdout.read(W * hh * 3)
        if len(b) == W * hh * 3: last = Image.fromarray(np.frombuffer(b, np.uint8).reshape(hh, W, 3))
        elif last is None: raise RuntimeError(f"no frames from {shot['src']}")
        else: print(f"WARNING {shot['src']}: source too short, holding last frame at local {start + i / FPS:.2f}s")
        yield last
    p.stdout.close(); p.kill()
def shot_frames(k, n, start=0.0):
    sh = SHOTS[k]
    for i, im in enumerate(decode(sh, n, start)):
        u = (start + i / FPS) / sh["dur"]
        yield push(im, sh, u)

# ---------------- grade (one recipe for every shot) ----------------
# 1 soften AI micro-contrast  2 temporal denoise (kills generative shimmer)  3 filmic tone curve: lifted blacks,
# soft highlight shoulder  4 split-tone: cool-green shadows, warm highlights  5 a touch less saturation, more
# contrast  6 halation/bloom on highlights  7 gentle vignette  8 fine temporal grain.
GRADE = ("unsharp=5:5:-0.35:5:5:0,hqdn3d=0:0:3:3,"
         "curves=master='0/0.035 0.15/0.15 0.5/0.505 0.85/0.875 1/0.965',"
         "colorbalance=rs=-0.015:gs=0.008:bs=0.012:rm=0.005:bm=-0.005:rh=0.02:gh=0.006:bh=-0.022,"
         "eq=contrast=1.04:saturation=0.96,"
         "format=gbrp,split[a][b];[b]gblur=sigma=28,curves=all='0/0 0.72/0 1/0.55'[g];[a][g]blend=all_mode=screen:all_opacity=0.22,"
         "format=yuv444p,vignette=angle=PI/5,noise=alls=5:allf=t+u")
def grade_still(im):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-i", "-",
                        "-vf", GRADE, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], input=np.asarray(im).tobytes(),
                       capture_output=True, check=True).stdout
    return Image.fromarray(np.frombuffer(p, np.uint8).reshape(H, W, 3))

def shot_at(t):
    for k in range(len(SHOTS)):
        if T0[k] <= t < T0[k + 1]: return k
    return len(SHOTS) - 1

if STILLS:
    out = []
    for t in STILLS:
        k = shot_at(t); im = next(shot_frames(k, 1, t - T0[k]))
        im = grade_still(im).convert("RGBA"); im.alpha_composite(text_layer(t)); out.append(im.convert("RGB"))
    sheet = Image.new("RGB", (360 * len(out), 640 + 30), (20, 20, 20)); d = ImageDraw.Draw(sheet)
    for k, (t, im) in enumerate(zip(STILLS, out)):
        sheet.paste(im.resize((360, 640), Image.LANCZOS), (360 * k, 30)); d.text((360 * k + 8, 8), f"{t:.2f}s", fill=(230, 230, 230))
    sheet.save(OUT); sys.exit()

# ---------------- render: pass 1 plate (graded), pass 2 type (crisp, ungraded) ----------------
plate = OUT + ".plate.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-vf", GRADE, "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", plate],
                       stdin=subprocess.PIPE)
tail = []                                            # frames of the previous shot that overlap a soft cut
written = 0
for k, sh in enumerate(SHOTS):
    xf_next = SHOTS[k + 1]["xf"] if k + 1 < len(SHOTS) else 0
    n = int(round(T0[k + 1] * FPS)) - int(round(T0[k] * FPS))
    frames = shot_frames(k, n + xf_next)
    for i, im in enumerate(frames):
        if i < len(tail):                            # soft cut: short blend from the previous shot
            im = Image.blend(tail[i], im, eio((i + 1) / (len(tail) + 1)))
        if i >= n: tail.append(im); continue
        enc.stdin.write(np.asarray(im).tobytes()); written += 1
    tail = tail[-xf_next:] if xf_next else []
enc.stdin.close(); enc.wait()
assert written == NF, (written, NF)
g = subprocess.Popen(["ffmpeg", "-v", "error", "-i", plate, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
silent = OUT + ".silent.mp4" if MUSIC or SFXDIR else OUT
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "slow", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", silent], stdin=subprocess.PIPE)
for i in range(NF):
    t = i / FPS; b = g.stdout.read(W * H * 3)
    im = Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3)).convert("RGBA")
    im.alpha_composite(text_layer(t)); enc.stdin.write(im.convert("RGB").tobytes())
enc.stdin.close(); enc.wait(); g.wait()

# ---------------- sound: original track + subtle foley, -14 LUFS ----------------
# (name, time in s, gain dB). Times follow the picture; nudge to the real clips' action frames once they exist.
SFX = [("room", 0.00, -26),                     # quiet daylight room tone under everything
       ("powder", 0.15, -14),                   # 1 soft powder settle / spoon on the heap
       ("water", T0[1] + 0.00, -18),            # 2 greenhouse: gentle water lap + air
       ("clink", T0[2] + 0.55, -16),            # 3 spoon taps the rim as it leaves the glass
       ("straw", T0[2] + 1.50, -15),            # 3 straw slides in, ice shifts
       ("keys", T0[3] + 0.00, -20),             # 4 soft laptop typing (2 s, fades)
       ("ice", T0[3] + 2.30, -15),              # 4 glass lifted, ice rattle
       ("set", T0[4] + 0.05, -13)]              # 5 glass set down on marble next to the jar, on the downbeat
if MUSIC or SFXDIR:
    ins, flt, labs = ["-i", silent], [], []
    if MUSIC:
        ins += ["-i", MUSIC]
        flt.append(f"[1:a]atrim=0:{TOTAL},asetpts=N/SR/TB,afade=t=in:d=0.08,afade=t=out:st={TOTAL - 0.7}:d=0.7,volume=-2dB[m]")
        labs.append("[m]")
    for name, t, db in SFX:
        f = next((os.path.join(SFXDIR, name + e) for e in (".wav", ".mp3", ".flac") if SFXDIR and os.path.exists(os.path.join(SFXDIR, name + e))), None)
        if not f: continue
        j = len(ins) // 2; ins += ["-i", f]; ms = int(t * 1000)
        flt.append(f"[{j}:a]aresample=48000,adelay={ms}|{ms},volume={db}dB[s{j}]"); labs.append(f"[s{j}]")
    flt.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{TOTAL},"
               f"loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(flt), "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    os.remove(silent)
print("total", TOTAL, "->", OUT)
