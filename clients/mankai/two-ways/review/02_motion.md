# 02 · Motion & physics review: Mankai "two ways" v1
Reviewer lens: VFX supervisor / motion director (hands, product, physics, timing).
Frames pulled at 6–12 fps plus full-size crops of every action. The frames are in
`/tmp/claude-0/s/864491050138/scratchpad/review/motion/` (c*_tile, c2_pour, c2_blend, c3b_act, c4_act, c4_10, c5_cmp, final_tile).
Times are **source-clip seconds** unless marked "final".

## Verdict in one line
None of the AI tells here is subtle. In 3 of the 5 shots the product **changes state by itself**: the blender mixes with nobody switching it on, the eggs go green with nobody whisking, and the powder pours out of an empty spoon. Hands fly out of frame in 2–3 frames, the "same counter" turns into a different room in shot 4, and the dissolves blend two different compositions into ghosts. All of this is fixable by designing simpler actions that can physically happen, and by building every shot from one master plate.

---

## Shot-by-shot findings

### Shot 1: c1 (final 0.0–2.0 s) "powder + capsules"
- Close to a still: one slow push with mild parallax. Labels hold well (c1_cmp), and the shot is not offensive by itself.
- **Impossible prop:** the powder jar is open with a **dome of powder heaped above the rim**. A real jar is never filled above the rim, and its lid would not close. This tells the eye "render" before anything moves. The same dome appears in **every shot** (c2, c4, c5).
- The products fill about 15% of the frame, low and centred. Most of the 9:16 frame is empty wall, so the eye has nothing real to latch onto, and a small product reads as a "miniature".

### Shot 2: c2 (final 2.0–5.5 s) "spoon into blender, turns green"
- **Pour (0.3–1.0 s, c2_pour):** the heaped spoonful drops as **one sculpted block** that keeps its shape as it falls, like a green sponge. Real powder slides off a tipped spoon as 2–3 clumps plus a fine dust trail, and the spoon is mostly empty after about 0.3 s. After the drop, the bowl of the spoon **fills with a green liquid sheen** (1.0–1.6 s), which is a morph.
- **Too much powder:** the banana chunks end up coated bright green on top, as if a quarter cup had gone in.
- **Hand exit (1.5–2.0 s):** the hand moves sideways along the wall plane with the spoon held out, then the spoon **floats on alone** for 2 frames at the edge (frames 1.75–1.9: spoon visible, hand already gone). The hand moves no slower near the end and does not pull back toward the body.
- **Blending (2.0–4.0 s, c2_blend): the worst moment in the reel.**
  - The jug has **no lid**, and the "base" is a small white puck with no motor housing, no controls and no cord.
  - Nobody presses anything, and the contents **dissolve into each other in place**: no vortex, no vibration, no splash on the walls.
  - The liquid level **rises** from about 45% to about 65% of the jug.
  - It ends as a pale **milky mint**. The client already rejected a wrong green and unrealistic drink physics.
- Final edit: the shot starts mid-pour, so the hand-in is never seen and the action has no beginning.

### Shot 3: c3b (final 5.5–9.0 s) "capsules into the bag"
- **It does not read as "into the bag".** The tote lies **flat** on the counter. The hand lowers the bottle cap-first, **rotates it 90°** by pinching the cap, and pushes it into the mouth of the tote sideways. The shot ends with about 70% of the bottle still **outside** the bag. It reads as "laying a bottle on a bag".
- **Grip:** the bottle is held and rotated with only the fingertips on the cap, which nobody does. A real hand grips the body of the bottle.
- **Morph (0.3 → 1.5 s):** the **sunglasses** in the bag mouth disappear, and the **round pale wooden board** to the right of the bag becomes the **bag's handle loop** (compare c3b_03 with c3b_22).
- **Exit (3.0–3.3 s):** the hand lets go with a limp, clawed pose and **jumps up and out** of the top right in about 3 frames. No arm pulls it back.
- Sleeve: sage linen, which matches shot 2 (good).

### Shot 4: c4 (final 9.0–12.5 s) "spoon into the beaten eggs"
- **New room.** There is no window wall: the set has a table lamp, a bare wall and a different counter edge. The brief says "same counter, same camera angle", and this breaks it completely. The dissolve from shot 3 cannot hide it.
- **Sleeve changes** from sage linen to a darker grey-green cuff. The client has listed exactly this ("a hand/sleeve that changes = rejected").
- **Powder waterfall (0.5–1.6 s, c4_10):** a continuous sheet of powder, wider than the spoon, keeps falling **after the spoon is visibly empty**. About 3–4 spoonfuls fall in total. The powder lands as a **flat, uniform green pad floating on the eggs**.
- **Self-mixing (1.6–3.5 s):** the fork **lies untouched**, yet the green pad spreads out and the bowl turns yellow-green with flecks. Nobody whisks.
- **The eggs do not read as eggs:** a thin, glossy, orange liquid like broth, with no froth and no beaten-egg bubbles or opacity.
- **Exit (1.9–2.2 s):** same fault as c2: a sideways slide, the spoon floats out on its own, then **1.5 s of an empty frame** in the edit while the eggs recolour themselves.

### Shot 5: c5 (final 12.5–15.5 s) "together"
- A slow push with parallax causes small morphs: the **capsules re-arrange**, and the omelette shifts on its plate between 0 s and 4 s (c5_cmp).
- The shake is in a glass, which is fine, but the colour is again the pale milky mint.
- Light continuity: the evening omelette sits in the morning sun. The brief allows this, but it underlines that the shots have no shared world.

### Edit / dissolves (final)
- The 8-frame (0.33 s) cross-blends join **different compositions**. A ghost blender and a ghost spoon pass through the jar and the bag (final about 2.0 s and about 8.9 s), which reads as a double exposure, not as time passing.
- Hands exit, then the edit holds empty frames while things change by themselves. Those dead frames are exactly where the eye sees the AI.

---

## Root causes (to fix before spending credits)
1. **There is no master plate.** Each keyframe was generated separately, so the counter, framing, wall, props and sleeve all drift.
   → Generate **one master plate**: the counter, the cream plaster wall with mullion and olive-leaf sun, and one camera. Make **every** keyframe as a Nano Banana **edit** of that plate, so the camera and props stay fixed. Shot 4 then becomes the same plate with warm low "evening" sun from the same window plus a practical lamp spill, not a new room.
2. **Ask for actions with no physical cause, and you get a morph.** Kling (and any i2v model) gets from start state to end state by morphing when no believable action connects the two.
   → Every state change must be **caused by a visible action** (a whisk turns the eggs; a running blender with a lid turns the shake), or it must happen **between shots** (a dissolve on a locked frame = time passing).
3. **The hand choreography is undefined.** The models default to "slide out sideways and float".
   → Specify the entry vector, the grip, the action beats, and an exit that pulls back toward the body and slows down. Give the exit at least 0.6 s. End on a clean plate for at least 0.3 s before any dissolve.
4. **Impossible props:** powder domed above the rim, a lidless running blender, a flat tote.
   → Jar powder sits **below the rim**, with the lid lying beside the jar or closed in shots 1 and 5. The blender is a real one with a motor base, controls and a **lid**. The bag is an upright, structured canvas tote with an open mouth.
5. **Camera:** let the AI generate **locked-off tripod** clips only. Add one uniform slow push (1.00→1.03, linear) in post across all shots. The AI camera moves cause the parallax morphs seen in c5.

---

## Timing for the 20%-longer cut (target 18.6 s, 24 fps)
Reading rule: caption in at +0.2 s, then about 0.33 s per word plus 1 s of settle. Caption 5 is the longest at 8 words (needs about 3.7 s). Dissolves are **10 frames (0.42 s) between clean plates only** (no hands in either side of the blend).

| # | Shot | Cut in → out (final) | Dur | Action beats inside the shot |
|---|------|----------------------|-----|------------------------------|
| 1 | Still life, morning | 0.00 → 2.60 | 2.6 s | Static plus leaf-shadow sway; caption 1 at 0.2 s |
| 2a | Powder into blender | 2.60 → 4.70 | 2.1 s | 0.0–0.35 the hand enters already loaded · 0.35–1.1 tip + 2 taps on the rim · 1.1–1.8 the hand withdraws right and down · 1.8–2.1 clean plate |
| 2b | Blender running (lid on) | 4.70 → 6.80 | 2.1 s | Already spinning: deep-green vortex, slight vibration; ends running (an ongoing process, not an unfinished gesture) |
| 3 | Bottle into bag | 6.80 → 10.80 | 4.0 s | 0.0–0.5 enter holding the bottle by its body · 0.5–2.0 lower it vertically into the upright tote until only the cap shows · 2.0–2.4 release · 2.4–3.3 withdraw · 3.3–4.0 clean plate |
| 4a | Powder into eggs (evening) | 10.80 → 12.90 | 2.1 s | Same beats as 2a: tip + tap; the powder floats as irregular dry islands on frothy beaten eggs |
| 4b | Fork whisks | 12.90 → 15.00 | 2.1 s | The hand is already whisking with the fork tilted in the bowl; the green streaks fold in, ending speckled green; dissolve out on a clean beat |
| 5 | Together | 15.00 → 18.60 | 3.6 s | Static plus shadow sway; caption 5 lines staggered; end |

Captions 2 and 4 span their a/b pairs (one caption over 4.2 s). Hard cut or 4-frame soft cut between 2a→2b and 4a→4b, because the frame is identical: a jump-cut in time on a locked camera, the honest "recipe reel" grammar.

---

## Per-shot action design, model and prompt

**Global prompt suffix (append to every video prompt):**
`Locked-off tripod camera, no camera movement, no zoom. Real handheld-free commercial footage, natural speed, real weight. Single right hand and forearm in a sage-green linen sleeve, no other hands, no face, no body. Objects keep their exact shape, size, position and label; nothing appears, disappears or changes. Hard morning sun through a window, mullion and olive-leaf shadows on a cream plaster wall swaying gently.`

**Global negative (Kling):** `morphing, melting, objects changing shape, extra fingers, second hand, floating objects, spoon moving by itself, liquid changing colour by itself, self-stirring, camera shake, zoom, flicker, text distortion, label warping, new objects appearing`

### Shot 1: still life (2.6 s)
- **Design:** no hand. The jar has its **lid on** (or the lid leans against the jar with powder below the rim), the capsule bottle stands next to it, and 3 capsules lie in front. Life comes from the swaying shadows only. Products sit about 35% of the frame height, at the lower third.
- **Model:** Kling 4.5, 5 s, **start = end frame** (the same still twice keeps it frozen) = 12.5 cr. Fallback (0 cr): the still with a post push and the shadow animation done in comp.
- **Prompt:** `Still life on a pale stone kitchen counter: a Mankai powder jar with its lid closed and a Mankai capsule bottle side by side, three green capsules in front. Nothing moves except the soft olive-leaf shadows on the wall drifting slightly in a breeze. Dust motes in the sun beam.` + suffix.

### Shot 2a: powder into blender (2.1 s used from a 5 s clip)
- **Keyframes:** START = the master plate + a real blender (motor base with controls, glass jug about one-third full of **water and ice**, no lid; the lid lies beside the base) + the jar open (powder below the rim) + the hand entering from the right edge holding a **level teaspoon** of powder, about 25 cm above the jug. END = the same plate, the hand gone, a small dark-green island of powder floating on the water, a light dust haze settling.
- **Avoid:** heaped spoons, continuous pour columns, the spoon emptying on its own, banana or milk (they turn it pale).
- **Model:** Kling 4.5 precision, start + end, 5 s = 12.5 cr. Write the beats into the prompt: Kling follows timed verbs reasonably well.
- **Prompt:** `A right hand holding a teaspoon of bright green powder moves in from the right, stops above the open glass blender jug, tilts the spoon and taps it twice on the rim; the powder slides off in two small clumps with a fine puff of green dust and floats on the water surface as an irregular island. The hand then pulls back to the right, toward the body, slowing as it leaves frame, the spoon staying in the hand. Real speed, the action is unhurried.` + suffix.

### Shot 2b: blender running (2.1 s)
- **Keyframes:** START = the same plate, **lid on** the jug, contents already deep vivid green (the Mankai-in-water green, sampled from the real product/bottle_drink ref), a vortex in the centre, ice fragments. END = the same, still running. No hand (a blender left running is normal).
- **Why not show the transformation:** the white-to-green morph *is* the AI tell. The 2a→2b time jump on a locked camera is how real recipe reels are cut.
- **Model:** this is the physics-heavy one. First run a **Seedance 2.5 omni draft at 480p (12 cr)**, with refs = the master plate + the real drink ref, against a **Kling 5 s (12.5 cr)**. Pay for the Seedance 1080p final (64 cr) only if the draft's vortex is clearly more real. Kling often freezes liquid or "breathes" the colour.
- **Prompt:** `The blender is switched on and running at high speed with its lid on: deep vivid green liquid spins in a strong vortex, small ice fragments whirl, the liquid climbs and splashes against the glass walls, the jug vibrates very slightly on its base. The colour stays the same throughout. Nothing else moves.` + suffix.

### Shot 3: bottle into the bag (4.0 s)
- **Keyframes:** START = the plate, an **upright structured canvas tote** standing on the counter with its mouth open toward camera and slightly angled, keys and sunglasses next to it on the counter (not inside the bag), and the hand entering from the right holding the capsule bottle **around its body**, label facing camera, upright. END = the hand gone, only the **black cap and the top of the label** peeking out of the tote's mouth, the tote slightly slumped from the weight. Keys and sunglasses unchanged.
- **Avoid:** rotating the bottle (the label warps), flat totes, grips on the cap, a bottle half outside the bag.
- **Model:** Kling 4.5 precision, start + end, 5 s = 12.5 cr. A vertical drop into a container is a strong motion for Kling.
- **Prompt:** `A right hand holding an amber capsule bottle by its body, label facing camera, moves in from the right and lowers the bottle straight down into the open canvas tote bag; the bottle slides in until only the black cap shows, the bag's fabric sags slightly with the weight. The fingers release, and the hand pulls back out to the right toward the body, slowing as it exits. The bottle never rotates; the keys and sunglasses on the counter do not move.` + suffix.

### Shot 4a: powder into eggs, evening (2.1 s)
- **Keyframes:** **the same master plate** with only the light changed: low warm golden-hour sun from the same window (long amber mullion shadows) plus a warm lamp spill. A white bowl of **frothy, opaque yellow beaten eggs** (bubbles on the surface). A fork rests **in** the bowl, handle on the rim, toward the right. The jar is open, with powder below the rim. **Same sage linen sleeve.** END = the hand gone, irregular green islands and flecks floating on the egg froth.
- **Model:** Kling 4.5 precision, start + end, 5 s = 12.5 cr.
- **Prompt:** like 2a, with `…stops above the white bowl of frothy beaten eggs, tilts and taps the spoon on the rim; the powder falls in two small clumps with a light dust puff and floats on the egg foam as irregular green flecks…` + suffix with `low warm golden evening sun` in place of the morning sun.

### Shot 4b: fork whisks (2.1 s)
- **Keyframes:** START = the hand holding the fork tilted in the bowl, mid-whisk, the green flecks starting to streak. END = the same hand still whisking (keep it in frame), the eggs evenly pale yellow with fine dark-green speckles (matching the omelette in shot 5). The colour change must be **driven by the fork strokes**.
- **Model:** Kling 5 s (12.5) vs Seedance 480p draft (12); use the same decision rule as 2b.
- **Prompt:** `The right hand whisks the beaten eggs briskly with a fork tilted in the white bowl, fast small circular strokes, the egg foam swirls and the green powder folds in as streaks that break into fine speckles with each stroke; the bowl stays still on the counter. Real speed.` + suffix (evening light).

### Shot 5: together (3.6 s)
- **Design:** no hand. On the same plate (morning light, or a neutral "late" light that matches shot 1): a glass of **deep green** shake, the capsule bottle with 3 capsules, a folded speckled omelette on a plate, and the jar with its lid on.
- **Model:** Kling start = end, 5 s = 12.5 cr, with **no AI camera move** (the push is done in post). Fallback: a still.
- **Prompt:** as shot 1, with the new props listed and `nothing moves except the leaf shadows`.

---

## Model notes and budget (out of 400 cr)
- **Kling 4.5 precision, start + end:** the best value for single-hand, locked-frame actions with clear start and end states. Its weaknesses are fast exits, floating props, and colour "breathing" in liquids. Mitigate with explicit exit verbs and by using 5 s clips trimmed to about 2–4 s, so the action is never rushed.
- **Seedance 2.5 omni:** better physics for liquids and product identity through multiple refs (label refs). It costs 5× at 1080p, so draft at 480p and finalise only the winners (likely 2b, maybe 4b).
- **Veo 3.1:** an option for 2b if both fail (strong fluid realism), but there is no end-frame control. Cost not listed; check first.

| Item | Count | Credits |
|---|---|---|
| Master plate + 9 keyframes (Nano Banana edits), ×2 tries | 20 | 40 |
| Kling 5 s clips (1, 2a, 2b, 3, 4a, 4b, 5), ×2 takes | 14 | 175 |
| Seedance 480p drafts (2b, 4b) | 2 | 24 |
| Seedance 1080p final (2b, if it wins) | 1 | 64 |
| **Total** | | **≈ 303** (≈ 97 reserve for a 3rd take on shots 3/4a, the riskiest) |

## QC checklist before delivery (frame-step every action at 24 fps)
- [ ] The spoon empties in ≤ 0.4 s, and the amount that falls matches what was on the spoon
- [ ] No object ever moves without a hand or a motor
- [ ] The hand exits along the forearm axis, slows down, and stays attached to its arm; the spoon stays in the hand
- [ ] Every dissolve is between two hand-free frames of the identical plate
- [ ] The same sleeve, the same counter and the same wall in all shots; the jar powder is below the rim
- [ ] The labels never rotate or warp; real labels are composited onto the keyframes before animation
- [ ] The shake is deep Mankai green, not mint; the eggs are opaque and frothy; the omelette speckles match 4b
