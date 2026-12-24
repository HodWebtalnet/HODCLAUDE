# BLDC Motor Assembly: 7 s Story (9:16) Director's Plan

Output: 1080x1920, 30 fps, 7.00 s (210 frames). Photoreal Keyshot/Octane-style product hero. No text, logos or UI.
Budget: 150 cr. Planned spend 74 cr, retake/contingency pool 56 cr, hard reserve 20 cr.

---

## 0. What went wrong last time (from frames of bldc-motor-assembly-7s.mp4)

| Problem | Evidence | Fix in this plan |
|---|---|---|
| 16:9 with a horizontal explode axis | Parts run left to right. In a 9:16 crop the motor would be tiny. | **Turn the motor upright so the explode axis is vertical.** The parts stack down the tall frame and fill it. |
| All the motion happens in the first ~2.5 s, then it is a still frame for 4.5 s | Contact sheet frames 5–8 are the same | 4 shots with speed ramps. Assembly runs 1.3–5.2 s and the hero shot keeps moving to the end. |
| Static camera, flat grey studio, one soft key | Reads as a stock render | A designed light rig (vertical strip rims, copper kicker, haze), camera moves on every shot, a light sweep on the hero |
| Parts morph (the stator melts into the housing, the rotor vanishes) | Frames 3–4 | The assembly is split into two controlled halves with a **mid-state keyframe**, so fewer parts move per generation. "Rigid bodies, translate along one axis" language. |
| The design looks like a generic AC induction motor with feet and rainbow wires | assembled.png | A premium flange-mount BLDC servo motor: no feet, dark anodized finned body, machined bright end caps, one black cable gland |

---

## 1. Art direction

**Product (lock this in K1; every later frame is an edit of K1):**
- Inrunner BLDC servo motor, round body, about 1.6:1 height to diameter when upright.
- Housing: die-cast aluminium, **dark gunmetal hard-anodized**, fine radial cooling fins, satin finish, with a bead-blasted micro-texture.
- End caps: **bright machined aluminium**, concentric lathe rings with anisotropic highlights, 4 M5 socket-head cap screws in black oxide.
- Stator: laminated silicon-steel stack (visible lamination lines), 12 slots of **glossy copper windings** with dark red-brown enamel variation and white slot insulation paper.
- Rotor: polished chrome shaft with a keyway, 8 black-nickel neodymium magnet segments with thin gaps, plus 2 sealed deep-groove bearings (bright steel, black rubber seals).
- One black cable gland on the side of the housing. No coloured wires, no controller board, no nameplate text.

**Explode axis (top to bottom of the frame, shaft pointing up):**
4 screws → front end cap (shaft hole) → front bearing → rotor + shaft (with rear bearing) → stator → housing → rear end cap.
The stack uses about 78% of the frame height. Gaps between parts are even, about 0.4 part diameters.

**Environment (built for vertical):**
- An infinite graphite-charcoal cyclorama (#141518 to #0B0C0E) that falls off to near-black at the top.
- **Glossy black acrylic floor** in the bottom 15% of the frame, with a soft, blurred reflection of the rear cap.
- Light haze/atmosphere, with very sparse floating dust specks catching the backlight (depth cue, realism).

**Lighting rig:**
1. Key: a large overhead octa softbox, slightly in front. It gives soft gradients down the cylinder.
2. **Two tall vertical strip softboxes** behind and to each side, cool white at about 6500 K. They give crisp rim lines down both edges of every part, which separates the parts from the dark background and suits the vertical format.
3. **Warm copper kicker**, about 3200 K, low and from camera-left. It makes the windings glow and warms the brushed caps.
4. Faint cool-blue fill from camera-right in the shadows (teal/copper split palette).
5. Hero shot only: a narrow softbox swept across the body (moving specular band).

**Lens/look:** 85 mm-equivalent product lens, f/5.6 look on wide shots and f/2.8 shallow depth of field on the macro shot. Crisp micro-detail, no CG plasticity, real-world imperfections (fine machining marks, a hint of fingerprint-free dust).

---

## 2. Shot list / edit (7.00 s)

| # | Time | Frames | Content | Camera | Source |
|---|---|---|---|---|---|
| S1 | 0.00–1.30 | 39 | **Macro tease:** extreme close-up on the floating stator. Copper windings in shallow depth of field, a shaft and magnets drifting through the frame, dust in the backlight. | Slow lateral glide + slight push, rack focus from the windings to the lamination edge | V1 (kling_4_5, 5 s, K3 → K3b), use about 1.3 s of the cleanest middle section at 1.0–1.15x |
| S2 | 1.30–3.50 | 66 | **Exploded reveal, then assembly part 1.** Opens on the full vertical exploded stack (hold about 0.5 s, parts breathing slightly). Then the housing rises onto the rear cap and the stator slides down into the housing. | Starts higher and wider, descending crane + slow orbit of about 15° | V2 (kling_4_5, 5 s, K1 → K5), ramp: 1.0x for 0.5 s, 1.0→2.4x ease-in for the remainder |
| S3 | 3.50–5.25 | 52 | **Assembly part 2 + lock.** The rotor/shaft drops into the stator, the front bearing and cap seat, and the 4 screws drive in. **Lock moment at about 5.05 s.** | Cut-in at the match frame (scale punch 1.0→1.18), continuing descent to a low 3/4 angle | V3 (kling_4_5, 5 s, K5 → K2), ramp: 1.6x → 2.6x → snap to 0.6x at the seating frame |
| S4 | 5.25–7.00 | 53 | **Hero:** the complete motor on the acrylic floor. A specular light band sweeps across the fins, the shaft spins up (keyway reads the rotation), and the copper kicker fades down. | Slow low-angle orbit of about 25° + gentle push-in, ending framed with headroom | V4 (kling_4_5, 5 s, K2 → K4), 1.0x then 0.85x for the last 0.5 s (ease-out ending) |

Cuts: S1→S2 is a hard cut on a fast flash of light (a 2-frame exposure lift). S2→S3 is a match cut on K5 with a punch-in, which feels continuous but adds energy. S3→S4 cuts on the lock impact. No dissolves.

---

## 3. Keyframes (nano_banana_pro, 2k, 9:16, 2 cr each)

Common suffix appended to every prompt below (= **[LOOK]**):
> photoreal product visualization render, Keyshot/Octane quality, 85mm lens, infinite graphite charcoal studio cyclorama fading to black at top, glossy black acrylic floor with soft reflection, two tall vertical strip softboxes behind creating crisp cool-white rim lights on both edges, large overhead softbox key, warm copper-orange kicker light from low left, faint cool blue fill from right, subtle atmospheric haze with a few floating dust particles in backlight, anodized and machined metal micro-detail, lathe ring anisotropic highlights, crisp focus, high dynamic range, no text, no labels, no logos, no icons, no watermark, no UI, vertical 9:16 composition

### K1: exploded vertical stack (the anchor; make 3 variants = 6 cr)
`--image ref.jpg --image exploded.png`
> Using the reference images only for the component design, create a premium brushless DC servo motor shown as a perfectly aligned vertical exploded view. All parts float stacked along one vertical axis, shaft pointing up, with even gaps between them, centered in a tall vertical frame and filling about 78% of the height. From top to bottom: four black-oxide socket head cap screws hovering in a square pattern; a bright machined aluminium front end cap with concentric lathe rings and a center shaft hole; a sealed steel ball bearing; the rotor, a polished chrome shaft with a keyway carrying eight black-nickel neodymium magnet segments, with a second bearing at its lower end; the stator, a laminated silicon-steel core with twelve glossy copper winding coils and white slot insulation; a dark gunmetal hard-anodized die-cast aluminium motor housing with fine cooling fins and one black cable gland, with no mounting feet; and at the bottom, a bright machined aluminium rear end cap hovering just above the reflective floor. Camera slightly above, 3/4 view, about 20 degrees elevation. [LOOK]

Pick the variant with the clearest silhouette separation and the most physically plausible proportions. **All later frames use the chosen K1 as the first `--image`.**

### K5: mid-assembly state (2 variants = 4 cr)
`--image K1.png`
> Edit this exact image, keeping the identical camera, lighting, background, and the identical design of every part. Change only the assembly state: the housing now sits fully seated on the rear end cap, and the stator is fully inserted inside the housing (only the top edge of the copper windings is visible at the housing opening). The rotor with shaft and bearings, the front bearing, the front end cap and the four screws still float above in the same vertical stack, now closer together, gaps reduced by about 40%. The camera is slightly lower and closer than the original, about 12 degrees elevation, with the whole stack still fully in frame. Rigid metal parts with no deformation. [LOOK]

### K2: fully assembled, same world (2 variants = 4 cr)
`--image K5.png --image K1.png`
> Edit this exact scene, keeping identical lighting, background, floor and design of every part. The motor is now fully assembled and standing upright on its rear end cap on the glossy floor, shaft pointing up: the rotor is inside the stator, the front bearing is seated, the front end cap is closed, and all four black screws are fully tightened flush. A complete, compact, premium BLDC servo motor with a dark anodized finned body, bright machined end caps and a chrome keyed shaft protruding from the top. Low hero camera angle, about 8 degrees elevation, 3/4 view, motor centered and filling about 62% of the frame height, with a crisp reflection on the floor. [LOOK]

### K3 / K3b: macro tease pair (2 + 2 = 4 cr)
`--image K1.png`
> Extreme macro close-up of the floating stator from this exact motor design: glossy copper winding coils with enamel color variation, white slot insulation paper, fine silicon-steel lamination lines, and the chrome rotor shaft with black magnet segments slightly out of focus in the foreground. Shallow depth of field f/2.8, warm copper kicker making the copper glow, a cool rim light on the lamination edges, dark haze, and a few dust particles sparkling in the backlight. Vertical 9:16. [LOOK]

K3b: `--image K3.png` with "same scene, camera moved 10 cm to the right and slightly closer, focus pulled to the lamination edges, the rotor shaft has drifted slightly downward".

### K4: hero end frame (2 cr)
`--image K2.png`
> Same motor, studio, and lighting, camera orbited about 25 degrees to the right around the motor and lowered slightly, pushed in so the motor fills about 70% of the frame height. A bright narrow softbox reflection band runs diagonally across the cooling fins, the copper kicker is dimmer, and the keyway on the shaft is rotated to a different angle. [LOOK]

**Keyframe total: K1×3 (6) + K5×2 (4) + K2×2 (4) + K3 + K3b (4) + K4 (2) = 20 cr**, plus a fix pool of 2 re-edits (4 cr) = **24 cr**.

QC gate before any video: lay K1/K5/K2 side by side and check the same screw count, fin pattern, cap rings, magnet count, cable gland position and light direction. Do not animate until they match.

---

## 4. Video generations

**Model choice: kling_4_5_preview start+end, 5 s (12.5 cr) for all four clips.**
- Start+end frame control is the whole game here. Our keyframes define the camera move and the assembly state, and the model only interpolates rigid motion over short distances. That is exactly why the assembly is split at K5.
- At 12.5 cr per clip we can afford retakes. 5 s clips sped up 1.5–2.6x in post are what give the dynamic "snap" feel, and they hide micro-wobble.
- veo3_1 was rejected (start frame only, so no control over the end state). seedance_2_5 (best part consistency with up to 30 refs, but 56 cr at 720p and 128 at 1080p) is held as the contingency below. kling4_0 7–10 s (26–37 cr) is an alternative for a single continuous assembly, but it gives less control than the two halves.

Common Kling prompt tail (= **[MOTION]**):
> rigid solid metal parts, no deformation, no morphing, parts move only by translation along the vertical axis and rotation about it, precise mechanical engineering motion with ease-in ease-out, physically accurate reflections, photoreal product commercial, smooth cinematic camera, no text.
Negative: `morphing, melting, warping, extra parts, parts disappearing, text, logo, watermark, flicker, cartoon, low detail`.

| Clip | Start → End | Prompt (+ [MOTION]) | cr |
|---|---|---|---|
| V1 | K3 → K3b | Macro product shot, the camera glides slowly sideways past glossy copper stator windings with a gentle rack focus, the chrome rotor shaft drifts slowly downward through the frame, dust particles float in the backlight, shallow depth of field. | 12.5 |
| V2 | K1 → K5 | Exploded BLDC motor floating in a vertical stack. Parts hover with a subtle breathing drift, then the housing glides down and seats onto the rear end cap, and the stator slides smoothly down into the housing, while the upper parts descend closer together. The camera cranes down and orbits slightly. | 12.5 |
| V3 | K5 → K2 | The rotor with its shaft drops precisely down into the stator inside the housing, the front bearing seats onto the shaft, the front end cap lowers and closes, and the four black screws descend and spin into their holes until flush. The camera lowers to a heroic low angle. A final solid mechanical seating. | 12.5 |
| V4 | K2 → K4 | Fully assembled motor standing on a glossy floor. The camera slowly orbits right and pushes in, a bright softbox reflection band sweeps across the cooling fins, and the chrome shaft spins up steadily. | 12.5 |

**Video first pass: 50 cr.**

### Retake / contingency decision tree (pool 56 cr)
- V2 or V3 shows minor morphing → retake that clip only, up to 2 retakes (25 cr). Or crop to the clean section and lean harder on speed ramping.
- Both assembly halves morph badly after one retake each → stop spending on Kling. Use **seedance_2_5 omni_reference 8 s at 720p (56 cr)** with start K1, end K2, and refs K5, K3 and isolated crops of each part (screws, cap, rotor, stator, housing). Upscale to 1080x1920 in post (lanczos + unsharp). Use its 8 s as S2+S3 (ramped into 3.95 s).
- Do not take both branches. Max spend: 24 + 50 + 56 = **130 cr**, which keeps **≥20 cr hard reserve**.

---

## 5. Credit tally

| Item | cr |
|---|---|
| Keyframes (8 renders + 2 fix edits) | 24 |
| V1–V4 first pass (kling_4_5 5 s ×4) | 50 |
| **Planned subtotal** | **74** |
| Retakes (≤2 × 12.5) *or* Seedance 720p contingency (56) | ≤56 |
| **Worst case** | **130** |
| Hard reserve (untouched) | 20 |
| **Total cap** | **150** |

---

## 6. Post-production (ffmpeg)

1. **Normalize:** scale/crop every clip to 1080x1920 (`scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920`), fps=30.
2. **Speed ramps:** split each clip into segments with `trim` + `setpts=PTS/k` and concat. Put the ramps inside a motion so the jumps are not visible, and never slow below 0.6x except on the lock snap. For that, use `minterpolate=fps=60:mi_mode=mci` on the 0.4 s window around the seating frame only, then drop back to 30.
3. **Camera energy in post:**
   - S1: a slow `zoompan`/scale-crop push of 3%.
   - S2→S3: a punch-in cut (crop scale 1.00 → 1.18 at the cut, easing back to 1.10 over 15 frames).
   - Lock impact (≈5.05 s): a 4-frame micro shake (crop x/y offsets of ±6, ±3, ±1, 0 px at 1.03 overscale) + a 2-frame exposure lift (`eq=brightness=0.06`), fading out.
   - S4: a continuous 4% push-in to the end.
4. **Transitions:** S1→S2 gets a 2-frame white-hot flash (eq brightness 0.25 → 0). Everything else is a hard cut. No light-leak stock overlays (they cheapen the realism). Instead use a self-made **anamorphic streak/bloom**: `split` → `gblur=sigma=40` on the highlights (`curves` crush below 0.8) → `blend=all_mode=screen:all_opacity=0.25`, with a horizontal-only blur variant at 0.12 opacity on S4 for a subtle streak off the specular band.
5. **Grade (unified across clips):** gentle S-curve; blacks lifted to about 0.03 with a teal tint (`colorbalance=bs=0.04:bm=-0.01`), highlights slightly warm (`hr` +0.03) to match the copper; `vibrance` +0.1; match each clip's exposure to K1 with `eq` by eye on scopes (`waveform`).
6. **Finishing:** `vignette=PI/5` (subtle); `noise=alls=3:allf=t` fine grain to glue the AI clips together and kill banding; `unsharp=5:5:0.6`; deband if needed. Last frame: hold the final 3 frames of S4 (ease-out), and no fade to black (it loops cleanly for stories).
7. **Encode:** H.264 High, `-crf 16 -preset slow -pix_fmt yuv420p -movflags +faststart`, 1080x1920, 30 fps, exactly 210 frames. Optional: a whoosh + mechanical "clunk" SFX bed on the lock (not requested, so deliver a silent master plus an optional SFX version only if asked).
8. **QC:** extract a contact sheet at 4 fps. Check for no morphing near the cuts, consistent screw count, no text artefacts, and that the motor stays inside the story safe zone (avoid the top 250 px and bottom 300 px for key detail; the shaft tip and screws must sit below y≈260).
