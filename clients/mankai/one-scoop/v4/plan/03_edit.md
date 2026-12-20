# 03 — Edit & motion-typography system (v4)

Implemented in `../edit.py` (run from `one-scoop/v4/`):
`python3 -I edit.py <fonts_dir> <logo.png> <out.mp4> [--stills t1,...] [--music track.mp3] [--sfx foley_dir]`
Tested with v2 placeholder clips: stills sheet `/tmp/claude-0/s/864491050138/ed_test.jpg`, full render with audio
`/tmp/claude-0/s/864491050138/ed_test.mp4` (15.0 s, 1080x1920, 24 fps, AAC; ~2 min render).

## What was wrong with v3a (from its frames)
- Captions were stacked white pills of 44 px Simona: small, "template" look, 3–4 pills per caption, read as an overlay
  instead of a brand piece. Brand rule (TYPOGRAPHY §8) is *no capsule* unless the background is a busy texture.
- No Manhattan in the body of the reel, so no hierarchy; every caption looked the same.
- Soft 4-frame dissolves everywhere, a 3.4 s static end card, 24 fps clips converted to 30 fps (judder).
- Grade did not unify the shots (cool greenhouse vs warm desk vs pink-white end card).

## 1. Timing (15.0 s, all cuts on a 100 BPM half-beat grid)
| # | shot | in–out (s) | dur | caption visible | words | read rate |
|---|------|-----------|-----|-----------------|-------|-----------|
| 1 | hero scoop on powder heap | 0.0–2.4 | 2.4 | 0.10–2.36 | 7 (2-word headline) | instant headline, 5 body words / 2.1 s |
| 2 | living Mankai on water, greenhouse | 2.4–5.7 | 3.3 | 2.50–5.66 | 11 | 3.5 w/s |
| 3 | desk glass: spoon out, straw in, water greens | 5.7–8.4 | 2.7 | 5.80–8.36 | 7 | 2.7 w/s |
| 4 | desk, typing, hand lifts glass | 8.4–12.0 | 3.6 | 8.50–11.96 | 12 | 3.5 w/s |
| 5 | end frame: real jar + glass, logo, text 5 | 12.0–15.0 | 3.0 | builds 12.15–13.2, holds | 9 | — |
Cut 4→5 sits on the downbeat of bar 6 (12.0 s) where the music resolves. Shot 1 is the shortest: it is the hook,
and its headline is two words. Edit `SHOTS[k]["dur"]`; captions follow automatically.

## 2. Transition grammar
- **Hard cuts only**, each on motion (the digital push is linear, so the frame is still moving at the cut; each real
  clip should be cut mid-action). No dissolves. `xf=n` (n-frame soft cut) exists only for a match cut that jumps.
- 1→2 **graphic match**: green powder texture at the bottom of frame → green Wolffia mat at the bottom of frame (same
  screen position, same scale). Push-in on 1, slight pull-out on 2 (z 1.06→1.00) so the energy reverses on the cut.
- 2→3 **action cut**: the hand leaves the water → the spoon leaves the glass.
- 3→4 **object match**: the same glass with the same straw, from close to the wider desk (continuity: same glass,
  same straw, same light direction — the user asked for the desk glass in frame 3).
- 4→5 **cut on the lift**: the glass rises out of frame 4 → in 5 it is set down beside the jar ("set" foley on the
  downbeat). Ideally 5 is a short clip (glass lands, everything settles) rather than a still; the script takes either.
- Type never crosses a cut: each caption is fully out 1 frame before it.

## 3. Typography (brand system, no pills — justification)
Brand videos (social-ref v_car1112_*, v_story612_3) use clean type on empty space: Manhattan punch + Simona body.
The shots are bright daylight, so per TYPOGRAPHY §7 the type is **dark green #004312 on the light negative space**.
For guaranteed contrast without a box, a **feathered light scrim** (white, max 42 % alpha, Gaussian 85 px, invisible
as a shape) breathes in behind each block. `mode="white"` exists (white type, soft shadow, dark scrim) for a darker
shot. One accent only: a **lime highlighter stroke** (#C1F96E, behind the lower 50 % of the glyphs) wipes in right→left
under the payoff line "נקרא חלבון מלא." — lime used for one line, as the brand rules say.

Sizes @1080 (font size, px) and line breaks (text unchanged; asserted in code):
1. Manhattan 150 `חלבון מלא.` / Simona Bold 60 `שומעים את זה הרבה.` / `אבל מה זה בעצם?`
2. Manhattan 104 `יש תשע חומצות אמינו` / `שהגוף לא מייצר בעצמו.` / Simona Bold 58 `את כולן צריך לקבל מהמזון.`
3. Simona Bold 62 `חלבון שמכיל את כל התשע` / Manhattan 138 + lime mark `נקרא חלבון מלא.` (build → punch)
4. Manhattan 104 `מנקאי הוא ירק` / `שמכיל חלבון מלא,` / Simona Bold 56 `לצד עושר תזונתי יוצא דופן` / `הכולל רכיבי תזונה חיוניים.`
5. Logo 220 w (tinted #004312) / 56 px gap / Manhattan 150 `כפית אחת ביום.` / Simona Bold 60 `מנקאי. עושר תזונתי טבעי` / `כחלק מהשגרה שלכם.`

Metrics: centred, block top y=293 (story rule, 15 %), end card y=300; Manhattan leading 0.90×, Simona 1.00×,
headline→body gap 0.42× headline size (≈44–63 px, inside the 40–75 px rule); measure ≤ 900 px (90 px margins);
blocks end by y≈720, far inside the safe zone 210..1485 (asserted). Headline:body ≈ 1.8–2.5×.
**Shot constraint for the DoP/generation:** the top 38 % of every frame (y < 730) must be clean, bright, out-of-focus
background (curtain/wall/greenhouse roof); subjects (hands, glass, spoon, jar) live in y 760..1700. The v2 placeholder
k3b violates this (hand at y 200–500) — the new clip 3 must not.

Motion: lines rise 26 px + fade, quart-out 0.50 s, 0.09 s stagger, enter 0.10 s after the cut; exit together 0.18 s
(fade + 8 px up). End card builds logo (+0.15) → headline (+0.35) → body (+0.65, +0.74) and holds to the last frame.

## 4. End frame
Real, label-correct jar (v2/stills/b5c.png now; replace with the new end clip/still) with the glass; slow push 1.00→1.045
anchored low (ay .75) so the jar label stays whole and large; text block y 300–700 on the clean wall above the
products; no CTA pill (not requested). Products must occupy y 1000..1700.

## 5. Grade (one recipe after per-shot matching)
Per shot `fix` (ffmpeg, before the grade) to match exposure/white balance, e.g. `eq=brightness=0.01,colortemperature=temperature=6300`.
Global (`GRADE` in edit.py), applied to the plate only, type composited after so it stays crisp:
```
unsharp=5:5:-0.35:5:5:0,hqdn3d=0:0:3:3,
curves=master='0/0.035 0.15/0.15 0.5/0.505 0.85/0.875 1/0.965',
colorbalance=rs=-0.015:gs=0.008:bs=0.012:rm=0.005:bm=-0.005:rh=0.02:gh=0.006:bh=-0.022,
eq=contrast=1.04:saturation=0.96,
format=gbrp,split[a][b];[b]gblur=sigma=28,curves=all='0/0 0.72/0 1/0.55'[g];[a][g]blend=all_mode=screen:all_opacity=0.22,
format=yuv444p,vignette=angle=PI/5,noise=alls=5:allf=t+u
```
= soften AI micro-contrast, kill generative shimmer, lifted blacks + soft highlight shoulder, cool-green shadows / warm
highlights, highlight halation (blend in RGB — in YUV it tints magenta), vignette, fine film grain. Keep the drink
deep olive-forest: if a clip's drink reads lime/neon, fix it in that shot's `fix` (`hue=s=0.85` + slight darken), not globally.
Output 24 fps (Kling native) — no frame-rate conversion judder.

## 6. Sound
**Music brief (elevenlabs_music_v2_5), exactly 15 s:** "Original instrumental, 100 BPM, 4/4, warm organic-modern
wellness commercial, bright morning daylight feeling. Soft felt piano and a plucked nylon-guitar ostinato, light
shaker and muted finger snaps, subtle warm sub-bass entering at 2.4 s, gentle build through 8.4 s, a clean resolving
major chord at 12.0 s with a short airy tail to 15 s. Uncluttered mid-range, no vocals, no risers or EDM drops,
premium, calm, confident." (Generate 2–3 takes; pick the one whose resolve lands nearest 12.0 s; the script trims to
15 s, 0.7 s fade-out.)

**Foley** (drop files named as below into a folder, pass `--sfx`; missing ones are skipped; times in `SFX`):
room tone 0.0 (−26 dB) · powder settle 0.15 (−14) · water lap + greenhouse air 2.4 (−18) · spoon taps rim 6.25 (−16)
· straw in / ice shift 7.2 (−15) · soft typing 8.4 (−20) · glass lift ice rattle 10.7 (−15) · glass set on marble
12.05 (−13). Mix: music −2 dB, foley under it, `loudnorm I=-14 TP=-1.5`. Nudge cue times to the real action frames.

## 7. Dropping in the real shots
Edit `SHOTS` only: `src` (.mp4 or .png), `s0` in-point, `dur`, `sp` (keep ≥0.9 at 24 fps), `z` push, `ay`, `fix`, `xf`.
Check with `--stills 0.9,2.3,3.6,5.6,6.9,8.3,9.6,11.9,12.6,14.9` (covers each caption and each pre-cut frame).
