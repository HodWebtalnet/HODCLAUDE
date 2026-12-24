# 03 — VFX pipeline plan: BLDC motor, exploded → assembled, 7 s, 9:16 (1080×1920)

Plan only: nothing has been generated. All credit numbers come from `higgsfield generate cost` (run 2026-12-24) unless marked *assumed*.

---

## 1. Review of v1 (`bldc-motor-assembly-7s.mp4`)

How v1 was made: Kling 4.5 start `exploded.png` → end `assembled.png`, 5 s clip (`c1.mp4`, 1924×1076), then stretched to 7 s with an ffmpeg push-in and hold. Frames are in `/tmp/claude-0/s/864491050138/scratchpad/review_bldc_vfx/` (sheet.png, early.png, stills.png).

AI tells, worst first:

| # | Tell | Cause |
|---|------|-------|
| 1 | **The rotor vanishes.** The black magnet rotor melts into the stator bore by ~0.6 s and never visibly slides in. | Part order on the axis was not physically valid (stator sat between the front cap and the rotor), and nothing in the prompt said how the rotor gets in. |
| 2 | **The shaft stretches.** It grows to about 3× its length to bridge the gap, then shrinks. | The model "connects" parts by morphing them, not by moving them. |
| 3 | **The housing changes design.** Exploded housing: short, open, feet at the back. Assembled: long, with a big plain rear bell and a different fin pattern. The rear cap becomes that bell instead of seating. | The two stills were generated separately, so they show two different motors. |
| 4 | **The camera jumps.** The start is a wide, side-on line-up; the end is a close 3/4 hero. The model fakes the move by scaling everything up and rotating the objects instead of the camera, so the floor reflections slide. | Different camera in each still. |
| 5 | **Parts appear from nothing.** Colored lead wires/terminal show up only at the end. Front-cap bolts pop out of existence one by one. | The parts exist in only one of the two stills. |
| 6 | **A fake orange glow** pulses on the copper at ~2.7 s. It reads as an "AI magic" effect. | The prompt invited an energy effect. |
| 7 | **Dead time.** The last ~2 s are a frozen frame with a digital push. The assembly is mushy and linear: no stagger, no snap, no weight. | A 5 s clip padded to 7 s, with no speed ramp. |
| 8 | Wrong format (16:9) and wrong product read: footed AC-induction housing with a terminal box. | |

**Lessons.** (a) Both keyframes must be the same motor, seen by the same camera. (b) One heavy part stays fixed in place (the anchor) and everything else travels to it. (c) Every part is in both frames. (d) The axis order must allow a real assembly path. (e) Fewer, bigger parts. (f) No magic effects. (g) Timing comes from a speed ramp in post, not from the model.

---

## 2. Approach: one continuous hero shot, built from two clips that share an identical frame

7 s timeline (30 fps delivery):

| Time | Beat | Source |
|------|------|--------|
| 0.0–0.8 s | Exploded parts hang in space and drift and rotate a few degrees (alive, not frozen). Slow push-in. | Clip A (assembly), retimed |
| 0.8–4.6 s | Staggered assembly with ease-in snaps: stator slides into the housing → rotor and shaft slide into the stator bore → rear cap seats → front cap closes → 4 bolts drive in. Each lock lands with a hard stop (2-frame micro-shake added in post). | Clip A, speed-ramped |
| 4.6–7.0 s | The motor is whole. A rim-light glint travels across the fins, the shaft spins up, and the camera keeps a slow 10–15° orbit and push. | Clip B (hero tail), whose first frame = clip A's last frame |

Why two clips:

- Clip A can spend all its frames on the assembly. Clip B replaces v1's frozen hold with real motion.
- Clip B is image-to-video from the exact end keyframe C, so the join is invisible. Hide it further inside the final bolt "clunk" (a 2-frame shake and a 4-frame cross-dissolve on the lock).

**Fallback when one clip morphs (three keyframes).** Add a middle keyframe M: stator and rotor already inside the housing, caps and bolts still floating. Run A→M and M→C as two clips (≈3.5 s of screen time each after retiming). Smaller changes per clip means far less morphing. Join on the identical M frame, at the fastest point of the speed ramp.

**Rejected: multi-shot cut sequence** (macro of the rotor entering, then cap, then hero). It looks good, but the user asked to see the exploded motor become whole. Keep it only as a last resort if the continuous shot can't be made clean.

---

## 3. Model choice

| Role | Model | Settings | Cost | Why |
|------|-------|----------|------|-----|
| Keyframes | **nano_banana_pro** | 9:16, 2k (4k = 4 cr only for the final C, if needed for crop headroom). Pass the anchor image with `--image`. | 2 / image | Best at edits that keep geometry consistent. "Same camera, take it apart" works far better than generating the two stills separately. |
| Assembly clip A — drafts | **kling_4_5_preview** start+end | `--draft true --resolution 480p --aspect_ratio 9:16 --duration 7 --prompt_mode precision` | **7** / draft | Start+end frame lock, and drafting costs 1 cr/s, so we can afford several tries. Its weakness, morphing between mismatched frames, is fixed by matching the keyframes (§4). |
| Assembly clip A — final | kling_4_5_preview, finalised from the chosen draft (`draft_job_id`, reuses the draft's parameters) | 1080p 9:16 | **17.5** (cost of a fresh 1080p 7 s render; *assumed* the same for finalising, since the cost API won't estimate a finalise) | Keeps the motion we approved. |
| Hero tail clip B | kling_4_5_preview, start image = C only | draft 5 s 480p, then finalise 1080p | 5 + 12.5 | Simple motion, low risk. |
| Challenger (reserve only) | seedance_2_5 omni_reference | start=A, end=C, plus image refs for each part (the cut-out part sheet from §4). 7 s, 480p draft, `--generate_audio false` | 21 draft / 49 at 720p | Seedance holds multi-reference part identity and rigid-body motion better. Use it only if 4 Kling drafts all morph. Its 1080p (128) is out of budget, so finalise at 720p and upscale. |
| Upscale | bytedance_video_upscale `--preset aigc --resolution 2k` (or 4k for crop headroom) | | ~2–4 per 5 s clip | Cheap. topaz_video (cost API has no estimate) is the alternative if bytedance sharpens fins into crawling noise. |

**Not chosen:**
- kling4_0: 26.25 for 7 s at 1080p, 63 at 4k, and no draft mode. Only worth it if 4.5 can't hold the geometry, using reference-to-video with up to 10 images.
- veo3_1: no end frame, so the assembled design isn't locked. Physics is good, but 32–80 credits per try.

---

## 4. Making the keyframes geometrically consistent in 9:16

**Design to lock.** Make it read as brushless, close to the user's ref but cleaner:
- cylindrical finned aluminium housing with a square front mounting flange;
- **no feet, no terminal box**;
- the leads come out of the rear cap as one braided cable, present in **every** frame.

**Parts list** (in assembly order, max 7 + bolts):
1. Rear end cap with bearing and cable
2. Housing (the **anchor**: same pixels in every keyframe)
3. Stator: laminated stack with copper windings
4. Rotor: black/neodymium magnet sleeve on a polished shaft, front bearing pressed on
5. Front end cap
6. 4 large hex bolts

**Layout for 9:16.**
- The shaft axis runs diagonally: rear at upper-right/back, front at lower-left/near camera, ≈35–40° from vertical.
- The exploded line fills the tall frame, and the assembled motor sits in the middle third.
- Camera: 3/4 low angle, 85 mm look, black/graphite studio, wet dark floor with soft reflections, one large softbox overhead and two strip rims.
- The order on the axis is physically valid, so each part only needs to slide along the axis: rear cap → housing (anchor) → stator → rotor + shaft → front cap → bolts.

**Build order (C first, then derive A from it):**

1. **C, assembled hero.** nano_banana_pro, 9:16 2k, `ref.jpg` as design ref (prompt: "ignore all text, labels, controller board"). Make 3 variants, then pick the one with the cleanest fins, a readable flange, and a believable floor. → 6 cr
2. **Part sheet (optional, for Seedance or as Kling refs).** NBP edit of C: "the same motor's components laid out separately, same materials." → 2 cr
3. **A, exploded.** NBP **edit of C** (`--image C.png`, plus `ref.jpg` for the part types):
   > "Same camera, lens, framing, lighting, floor and background. Keep the housing exactly where it is, same size and angle. Disassemble the motor along its shaft axis: rear cap moved up-right behind the housing; stator pulled out of the housing toward camera; rotor with shaft further toward camera; front cap nearest camera, lower-left; four bolts floating in front of the cap's bolt holes. Every part identical in design to the assembled motor. No new parts, no text."

   Budget 3–4 tries. → 8 cr
4. **M, middle keyframe** (only if the fallback is needed): NBP edit of A, "stator and rotor now fully inside the housing; caps and bolts unchanged." → 2–4 cr
5. **QC before spending on video:**
   - `ffmpeg -i A.png -i C.png -filter_complex blend=difference`: the housing region should be near-black. Anything else means the anchor moved, so retry.
   - Count the fins and flange holes on both images. They must match.
   - Check the bolt count is the same, the cable is present in both, and the floor horizon is at the same height.

---

## 5. Video prompt structure (Kling 4.5, precision mode)

Order: **camera → physics → staged action with timing → what must not happen → material/look**. Keep it short and concrete. Kling ignores long lists of things to avoid, so the main ones are phrased positively.

```
Locked-off studio product shot, slow steady push-in, camera does not rotate.
Rigid machined metal parts move as solid objects along one straight shaft axis, each part keeps its exact shape and size.
Sequence: the copper-wound stator glides straight into the housing and stops with a firm click;
the magnet rotor on its polished shaft slides straight into the stator bore;
the rear end cap seats onto the housing; the front end cap closes onto the flange;
four hex bolts spin and drive into their holes. Staggered, accelerating, each part decelerates hard into place.
All parts stay visible the whole time; nothing appears, disappears, stretches or melts.
Photoreal brushed aluminium, laminated steel, copper windings, dark studio, wet reflective floor, soft rim light, no glow, no text.
```

**Clip B (tail):**
```
The assembled motor sits still and solid; camera slowly orbits 15 degrees and pushes in;
the output shaft starts spinning smoothly; a thin highlight sweeps across the aluminium fins.
Motor shape unchanged, photoreal, dark studio, no text, no glow.
```

**Direction test.** Also run one draft with the frames **reversed** (start=C, end=A, prompt "the motor smoothly comes apart along its axis…") and play it backwards. Video models often handle disassembly more cleanly, because they start from one coherent object. Played in reverse, an explosion that slows down becomes parts that speed up into a snap lock, which is exactly the feel we want.

---

## 6. Credit plan (≤150)

| Step | Items | Credits |
|------|-------|---------|
| Keyframes C ×3, A ×4, part sheet ×1, M ×2 | 10 × NBP 2k | 20 |
| Clip A drafts: forward ×2 prompts + reversed ×2 | 4 × 7 | 28 |
| Clip A finalise 1080p | 1 | 17.5 *(assumed)* |
| Clip B draft ×1 + finalise | 5 + 12.5 | 17.5 |
| Upscale A + B (bytedance 2k/4k aigc) | 2 | ~6 |
| **Planned total** | | **≈89** |
| **Reserve** | | **≈61** |

How the reserve gets spent, depending on what fails:
- **All Kling drafts morph:** one Seedance draft (21), then 2 more Kling drafts with the M fallback (A→M, M→C at 5 s each = 10).
- **A final shows artefacts the draft didn't:** one retake finalise (17.5).
- **Stop rule:** never finalise a draft that has a morphing part. Fix the keyframes first, because that is cheaper. Keep ≥10 credits unspent for a last upscale.

**Draft pass/fail checklist** (step through each 480p draft frame by frame):
- the rotor is visible as it enters;
- the shaft length is constant;
- the housing doesn't move or change;
- the part count is the same in the first and last frames;
- the camera doesn't rotate;
- nothing pops in during the last 10 frames.

---

## 7. Post (ffmpeg, local)

1. **Conform.** Upscale the finals (bytedance aigc 2k). If going to 60 fps, interpolate first with topaz `frame_interpolation` or `minterpolate=fps=60:mi_mode=mci`, so the speed ramps don't stutter.
2. **Speed ramp clip A** to ≈4.6 s of screen time (piecewise `setpts`, or `trim` segments + `setpts` + `concat`):
   - drift at 0.6×;
   - each part's travel at 1.4–1.8×;
   - lock frames at 1.0×;
   - 2 frames at 0.5× right after the final bolt.
3. **Motion blur** on the fast segments only: `tmix=frames=3:weights="1 2 1"` on the 60 fps source before decimating to 30. This gives a real directional streak instead of AI-smooth motion.
4. **Impact accents.** On each lock: a 2-frame 6–8 px shake (`crop` with a sine offset) and a 1-frame +4 % exposure flick on the final lock. Keep it subtle.
5. **Join to clip B** on the identical C frame, with a 4-frame `xfade` hidden in the last shake. Trim clip B to 2.4 s at a gentle 0.9×.
6. **Global camera.** A continuous 3–5 % digital push across all 7 s (needs 2k/4k source headroom). It ties the two clips into one move.
7. **Grade.**
   - cool graphite shadows, neutral steel mids, copper kept warm (`colorbalance` / `curves`, a gentle `eq=contrast=1.08:saturation=0.95`);
   - soft vignette;
   - fine grain (`noise=alls=4:allf=t`) to mask AI texture shimmer;
   - Rec.709, no crushed blacks.
8. **Deliver.** 1080×1920, 30 fps, H.264 High, CRF 16, `-pix_fmt yuv420p -movflags +faststart`, exactly 7.00 s, no audio (or optional mechanical click/whoosh SFX if requested). No text or logos.

**Final QC:**
- watch at 0.25× for popping or morphing;
- check the first and last frames against A and C;
- check the safe zones for Stories: keep the motor out of the top ~250 px and bottom ~340 px UI bands.
