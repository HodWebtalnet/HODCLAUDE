# 03: The client's eye. Why two-ways v1 "doesn't look real at all"

Reviewer: creative director (client lens). I watched v1 side by side with one-scoop v13, the version they rated well.
Evidence frames are in `/tmp/claude-0/s/864491050138/scratchpad/review/client/`:
- `tw_tile.jpg` / `os_tile.jpg`: one frame per second of each video
- `f_*.jpg`: full frames
- `s2.jpg` / `s3.jpg` / `s4.jpg`: 4 fps strips of shots 2, 3 and 4
- `caps_crop.png`: crop of the capsules

## The verdict in one line
v13 looks like a photograph of a real room with real sun in it. Two-ways v1 looks like a 3D product render of a "kitchen". It is soft, foggy and empty, and things change by themselves: the shake goes green with nobody blending, and the powder vanishes into the eggs with nobody whisking. The client has already rejected each of these failures by name: "flat milky picture, no blacks", "morphing / popping", "text on the package is not correct" and "the action must complete".

## 1. World and look (the main reason)
| | one-scoop v13 (liked, 8/10) | two-ways v1 |
|---|---|---|
| Light | Hard sun. The mullion and olive-leaf shadows have **crisp edges** and real contrast. | The shadows are **blurred and foggy**, as if the sun were behind a cloud. Nothing is sharp. |
| Blacks | Luma floor (YLOW) 46-77 | Luma floor **83-91** in every day shot. This is exactly the client's old complaint: "flat milky picture, no blacks". The grade is the same in both edits, so the cause is the plates themselves. |
| Surface | Pale oak with visible grain | Generic white "quartz" slab with a CG bullnose edge. It reads as a render. |
| Framing | Close. The product or action fills the frame and has texture. | Far. The top 60% of the frame is empty beige wall, and the products are small and plasticky. |
| Camera | Slow, real dolly-ins | Locked off with no air, so it feels like a still. |

## 2. Storytelling: "one day, three moments"
- **You can't read that time passes.** Morning (shot 1-2) and midday (shot 3) have the *identical* shadow pattern in the same place. Then shot 4 jumps to a brown room with a table lamp and no window, which feels like another set. Shot 5 returns to morning sun, so the day runs backwards at the end.
- **Props jump around.** The capsule bottle sits right in shot 1, disappears in shot 2, appears in a bag in shot 3, and in shot 5 it has moved left while the jar has moved right behind the plate. Nothing accumulates, so it doesn't feel like one counter through one day.
- The jar stays **open all day** with a heaped dome of powder above the rim, which is a staging cliché. The lid never appears.
- The sleeve is sage linen in shots 2-3 and looks greyer and darker in shot 4. The client watches for this.

## 3. Product presentation
- **Capsules are wrong.** In v1 they are opaque, solid olive gel pills (`caps_crop`, `f_1.0`). The real product (`ref/caps1.png`, `bundle.png`) has a **translucent clear shell with dark-green granules inside**.
- **The bottle label is garbled in shot 3.** As the bottle tilts, "mankai" reads mirrored or upside down (`f_6.4`, `s3.jpg`). This is the same rejection as before: "the text on the package is not correct".
- The jar label (the post composite) reads correctly and must stay. The powder colour in the jar is acceptable. In shot 4 the powder pours like **liquid sand in a smooth stream**, which reads as AI.
- Shot 1 is a posed packshot with a heap on a spoon. That is "ad render", not "natural photography".

## 4. Food styling
- **Blender (shot 2):** there is no lid and no motor base (just a white puck), and nobody presses anything. Powder sits as green crust on banana chunks floating on milk, and then the whole jug **turns green by itself in still liquid** (`s2.jpg`). That is morphing, which they banned. The shake ends a pale mint milk colour.
- **Eggs (shot 4):** the bowl holds thin orange liquid like broth, with no froth and no bubbles. The powder lands as a flat patch and **dissolves by itself**. The fork lies next to the bowl and is never used (`s4.jpg`).
- **Omelette (shot 5):** a thin pale crepe or tortilla with herb flecks. It has no browning, no thickness and no fold body, so it isn't appetising.
- **Shake (shot 5):** it suddenly appears in a tall glass even though we only saw a blender. That breaks continuity.

## 5. Captions
- The pill system, fonts and exact texts are right and the client already accepted them in v13. **Keep them.**
- The pace is too fast. Text 1 is readable for about 1.6 s (2 s shot minus the fade), and the other texts get about 3 s. Hebrew needs about 0.45 s per word plus 0.6 s.
  - Texts 1-4 need ≥2.5-2.8 s fully visible.
  - Text 5 (8 words, a question) needs ≥3.8 s.
- Placement (y 250-470) is safe and never covers the action. Fine.

## 6. Music
- The track is **usa4-retro-synth**: the same track as v13, the "sound 4" the user picked. I confirmed this with an envelope correlation of 1.0.
- It fits the brand, but two risks:
  1. Reusing the *same* bed on two consecutive reels risks the "recycled" note.
  2. The mix is music only (LRA 1.5 LU). There is no foley at all, and the SFX list in `edit.py` is a stale list from another film (greenhouse, laptop, ice).
- Recommendation:
  - Keep usa4 (it was approved) and re-cut it to 18.6 s so it resolves on the end card.
  - Add quiet real foley at about -18 dB: capsule rattle, blender pulse, bag handles, fork whisking on ceramic, plate set down.
  - Offer usa5-sunny-groove as the alternative in the same family.

## 7. Ending
- v1 ends on a static morning tableau and simply stops. There is no logo and no **flat-green end screen**, which is the client's own rule and how v13 ends.
- The question to followers needs time to land plus a branded close.

---

## Fix plan (prioritised, within 400 credits; nothing generated by me)

**P0. Rebuild the world (everything else depends on it).**
- Make one new **master plate**: the one-scoop world, cream plaster wall and pale-oak counter. Use a closer 3/4 slightly high angle so the products and action fill the lower 55% (wall ≤ 35%). Add hard sun with crisp mullion and olive-leaf shadows.
- Derive **every** keyframe as an edit of this master, so camera, counter and prop positions stay locked.
- Show time with the sun itself, never a lamp:
  - **Morning:** low, long, slightly cool-gold shadows from the left.
  - **Midday:** high, short, neutral-white shadows.
  - **Evening:** low amber golden-hour raking light, long shadows to the other side.
- Restore real blacks with deeper shadow density in the plates.

**P0. Product truth.**
- Real jar and bottle labels go in by composite in post on every still. That costs nothing and stops label morphs.
- The jar lid sits next to the jar or is closed between uses.
- Capsules: translucent clear shell with dark-green powder (prompt plus `ref/caps1`/`bundle` as references).
- Keep the bottle upright or only slightly tilted so the label can never mirror.

**P0. Real physics: show the cause of every change.**
- Shot 2: blender with lid and motor base. Spoon goes in, the hand puts the lid on and pulses, a vortex, it turns green. Seedance, because it handles multi-step physics.
- Shot 4: frothy pale-yellow beaten eggs. Powder drops in soft clumps, then the fork whisks it into green flecks. Seedance.
- Shot 3: an **upright** structured canvas bag. The hand drops the bottle in, then lifts the bag by its handles **out of frame**. That completes the action, as the client asked before, and tells "leaving home".

**P1. Continuity of the day.**
- Props accumulate. Shot 3 has the empty shake glass with a green film on the counter. In shot 4 the bag is gone and the bottle stands by the jar.
- Shot 5 is the evening golden-hour hero: the shake in the *same* glass, the capsule bottle with 3 real capsules, and a thick golden-spotted folded omelette with green flecks on a plate.
- Same sage linen sleeve in every shot.

**P1. Timing, captions, ending, sound.** Per the table below, plus the flat-green end card (logo + text 5) and foley.

### Credit budget
| Item | Calls | Credits |
|---|---|---|
| Master plate (hard sun), 3 iterations | 3 × 2 | 6 |
| Keyframes (S1; S2 s/e; S3 s/e; S4 s/e; S5) + label/capsule fixes, ~2 tries each | ~17 × 2 | 34 |
| S1: shadow sway + slow push, Kling 5 s × 2 | | 25 |
| S2: blender. Seedance draft × 2 (24), final 1080p 4 s (64) | | 88 |
| S3: bag in and out of frame, Kling 5 s × 3 | | 37.5 |
| S4: powder + whisk. Seedance draft × 2 (24), final (64) | | 88 |
| S5: hero, slow push, Kling 5 s × 2 | | 25 |
| End card, labels, foley, edit | post | 0 |
| **Subtotal** | | **303.5** |
| Reserve for retakes (one more Seedance final, or Kling retries) | | ~96 |
| **Total** | | **≤ 400** |

Use Kling 5 s rather than 4 s for every Kling shot, because the 3.8-4.0 s shots need handles for the dissolves.

### Per-shot timing (~18.6 s, 24 fps, 8-10 frame dissolves)
| # | In-out (s) | Dur | Light | Action | Caption (fully visible) |
|---|---|---|---|---|---|
| 1 | 0.0-2.6 | 2.6 | morning | Jar (lid beside it) + bottle + 3 real capsules, sun shadows sway, slow push | T1: 0.15-2.45 |
| 2 | 2.6-6.6 | 4.0 | morning | Spoon into blender, lid on, pulse, vortex, turns green | T2: 2.8-6.4 |
| 3 | 6.6-10.4 | 3.8 | midday | Bottle into upright bag, hand lifts bag out of frame; empty shake glass stays | T3: 6.8-10.2 |
| 4 | 10.4-14.4 | 4.0 | evening | Spoon of powder into frothy eggs, fork whisks to green flecks | T4: 10.6-14.2 |
| 5 | 14.4-17.0 | 2.6 | golden hour | Shake + bottle/capsules + omelette together, slow push | T5 in at 14.55 |
| End | 17.0-18.6 | 1.6 | flat brand green | Logo + T5 (question) held as the music resolves | T5 continues (≈4.0 s total) |

### What must stay
- The 5-beat structure and the client's exact texts.
- The pill captions in Manhattan/Simona, placed at the top.
- One locked camera angle, hands only, one sage-linen sleeve.
- The composited real jar label (it reads correctly).
- The powder-into-eggs idea.
- The usa4 track family, which was approved.
- Dissolves, never hard cuts.
