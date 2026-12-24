# 02 — Engineering plan: BLDC motor exploded → assembled (7 s, 9:16, photoreal)

Author role: BLDC motor design engineer, technical-animation consultant.
Scope: what has to be mechanically true. Camera, lighting and grading are left to the other specialists, except where they affect whether an engineer believes the shot.

---

## 1. Review of the previous attempt

Files reviewed: `bldc-motor-assembly-7s.mp4` (1920×1080, 30 fps, 7.0 s), `exploded.png`, `assembled.png`.
Frames: `/tmp/claude-0/s/864491050138/scratchpad/review_bldc_eng/` (f_*.jpg at 0–6.9 s, g_*.jpg at 0.5/1.5/2.5/3.2/3.6 s, st.jpg = the two stills).

| # | Time | Problem | Why it's wrong |
|---|------|---------|----------------|
| 1 | whole clip | It's 16:9. It needs to be 9:16. | It fails the story-format requirement. |
| 2 | 0–1.5 s | **The rotor disappears.** The black magnet rotor visible at 0.5 s is gone by 1.5 s. By then the stator has a bare shaft running through it, with the front bearing sitting in the stator bore. | The rotor melted into or through the stator. Parts aren't conserved, and they interpenetrate. |
| 3 | 1.5 s | The stator "owns" the shaft and the bearing (bearing in the stator bore). | Bearings never seat in the stator. They sit on shaft journals, and their outer races go into the bearing pockets of the **end shields**. The stator is a static part and never touches the shaft. |
| 4 | layout | The exploded order follows the reference infographic: front cover, bearing, stator, rotor, bearing, housing, rear cover. | **That order can't be assembled.** With the rotor between the stator and the housing, the stator can't go into the housing without passing through the rotor. The model "solved" this by deleting the rotor. |
| 5 | 2.5 s | The stator copper glows orange while it slides into the housing. | Emissive "magic" glow. Copper doesn't glow. It reads as CG/sci-fi, not as an assembly. |
| 6 | 3.2 s → end | **Red/green/blue wires appear** out of the side of the finned housing, with no terminal box and no grommet. | They aren't in the exploded state. They come out of a fin face, which isn't a real cable exit. |
| 7 | 3.2 s → end | The rear end cover changes into a plain, bulky cylindrical can. The ribbed rear cover with its central bearing boss is gone. | The assembled motor doesn't match its parts. |
| 8 | 3.6 s | Screws: 3 front and 3 rear in the exploded view, but the front cover has 6+ holes and the assembled front shows ~8 bolt heads. Screws fly in from off-axis after the cover has already seated, extra screws pop into existence, and the 3 rear screws vanish. | The fastener count isn't conserved and the screws don't line up with the holes. |
| 9 | exploded | Stator: copper coil bulges show on the **outer diameter** of the lamination stack (right side, 0 s/0.5 s). | Windings sit in the slots, inside the yoke. Only the end turns stick out, and they stick out *axially*. Copper on the OD is impossible. |
| 10 | exploded | Rotor: a black ribbed cylinder. No discrete magnets, no pole gaps, no N/S alternation. | It reads as a plastic part, not a PM rotor. |
| 11 | exploded vs assembled | The shaft keyway/step changes. The stator stack is visibly longer than the housing it ends up in. The front cover goes from 6 to ~8 holes. | Assembled geometry ≠ exploded geometry. |
| 12 | 3.8–7.0 s | Assembly finishes by ~3.8 s, and the last ~3 s are a static, almost frozen hold. | Wasted time and no payoff. It isn't dynamic. |
| 13 | exploded | Bearings are open-type, floating between parts, not on journals. | Acceptable as a teaching graphic, but not what a real motor build looks like. |
| 14 | assembled | A cast boss on the housing side looks like a terminal box but has no lid or gland. The wires come out next to it instead. | It's an inconsistent design read. |

**Root cause:** the reference infographic's left-to-right order can't be built. The video model had to cheat: it deleted the rotor, welded the shaft to the stator, morphed the rear cover and invented wires. **We have to give it a buildable exploded order.**

---

## 2. Correct architecture (one design, used in every frame)

Use a **12-slot / 8-pole inner-rotor BLDC (12N8P)** in a foot-mounted, finned aluminium frame, roughly IEC 80-frame proportions. Overall length is about 1.6× the frame outer diameter. The shaft sticks out of the **front (drive end, DE)** only. The rear (non-drive end, NDE) is closed.

Part list. These are the only parts, in both the exploded and the assembled state.

| Part | Qty | Notes |
|------|-----|-------|
| Shaft + rotor (one rigid assembly) | 1 | Ground steel shaft, DE journal and keyway, NDE journal |
| Front (DE) deep-groove ball bearing | 1 | On the DE journal of the shaft |
| Rear (NDE) deep-groove ball bearing | 1 | On the NDE journal of the shaft |
| Wound stator | 1 | Laminated core + 12 concentrated coils |
| Housing / frame | 1 | Finned, with feet and an integral closed terminal box |
| Front end shield (DE) | 1 | Bearing pocket, centre bore for the shaft, spigot |
| Rear end shield (NDE) | 1 | Bearing pocket, closed centre, spigot |
| Socket-head cap screws | 4 front + 4 rear = **8** | One per hole, holes at 45°/135°/225°/315° |
| (optional) Wave spring washer | 1 | In the rear bearing pocket (engineer Easter egg) |

**Controller board: exclude it.** It isn't part of the motor's mechanical stack and can't "assemble into" the motor. It would add a floating PCB that has nowhere to go, and the user asked for a clean shot. Leave out wiring of any kind as well (see §4.7).

---

## 3. Exploded layout and assembly order

### 3.1 Axis
- Put all parts on **one straight common axis** (the shaft centreline). No part may leave that axis in the last 40% of its travel.
- For 9:16, run the axis **diagonally through the frame**: drive end/shaft tip at the top or near the camera, the rear at the bottom or far side. Tilt it about 30–40° off vertical so the tall frame holds the whole explode. Seen in 3/4 view, every part shows a face and its side.
  - Alternative: a fully vertical stack, rear shield at the bottom, shaft pointing up. It's very clean for 9:16, but the housing feet then point sideways and look odd. Only use it if the art director wants a "tower" look.
- Exploded spacing: the gaps between parts should be about 0.3–0.6× the frame diameter. Keep the parts close enough that the motor still reads as one object.

### 3.2 Exploded order along the axis (front/DE → rear/NDE)

The rotor goes *into* the stator, and the stator goes *into* the housing, so the parts explode in nesting order. The buildable sequence:

```
FRONT (top of frame / near camera)
  4 × front screws (on the bolt circle, aligned with their holes)
  Front end shield (inner side, with the bearing pocket, facing the motor)
  Front bearing  (just in front of the shaft's DE journal)
  ROTOR + SHAFT  (shaft tip pointing forward)
  Rear bearing   (just behind the shaft's NDE journal)
  WOUND STATOR
  HOUSING (feet down, terminal box up)
  Rear end shield
  4 × rear screws
REAR (bottom of frame / far)
```

**Note on the rear bearing:** it's mounted on the shaft's NDE journal, so it travels *with* the rotor through the stator bore. That works because a 6204-size bearing (Ø47 mm) is smaller than the stator bore (~Ø52–60 mm). **The rear bearing OD must be visibly smaller than the stator bore.** The shaft-end bearings and the rotor are all smaller than the bore. That is the geometric fact that makes the build work, and engineers will check it.

### 3.3 Assembly sequence: physically correct, and it reads as a story

| Step | Time (7.0 s total) | Motion | Physics notes |
|------|------|--------|---------------|
| 0 | 0.0–0.7 s | Hold the exploded state. Parts hover with a very slow common drift (≤1% of frame per second). Camera slowly pushes in or arcs. | No bobbing, no rotation of parts relative to each other. |
| 1 | 0.6–1.4 s | **Bearings onto the shaft.** Front and rear bearings slide axially onto their journals and stop against the shaft shoulders. | Press fit: fast approach, hard decel over the last ~10% of travel, dead stop. Inner race against the shoulder. |
| 2 | 1.0–2.2 s (overlaps) | **Stator into the housing.** The wound stator slides rearward into the housing bore and stops flush, centred lengthwise, with the end turns clear of both housing faces. | Interference/shrink fit look: confident, slightly heavy motion, settles with zero bounce. |
| 3 | 2.0–3.2 s | **Rotor into the stator.** Rotor + shaft + both bearings travel rearward through the stator bore. In the last ~25% of travel it **accelerates slightly**: neodymium magnets get pulled into the stator iron. It then stops dead when the rear bearing reaches the rear pocket position. | The rotor stays perfectly coaxial: a thin dark annular air gap ring stays visible the whole time and never closes. That gap is the shot's "truth" detail. |
| 4 | 3.0–4.0 s | **End shields close in from both ends at the same time.** The rear shield comes forward and its pocket swallows the rear bearing. The front shield comes rearward, the shaft passes through its centre bore, and its pocket swallows the front bearing. Both spigots register into the housing's machined rebates. | They meet the housing faces flush, with no visible gap at the seam. A tiny, single-frame camera micro-jolt on contact is allowed. Parts must not bounce. |
| 5 | 3.8–5.0 s | **Screws.** 4 front + 4 rear cap screws travel axially into their holes, **spinning clockwise (right-hand thread) while advancing**, staggered about 60–80 ms apart in a cross pattern (1-3-2-4). Each one ends with a quick deceleration and the head sits flush on the shield face. | About 3–5 visible turns in the last 15 mm of travel. They stop rotating at the same moment they stop advancing. No screw ever appears or vanishes. |
| 6 | 5.0–7.0 s | **Hero payoff.** The complete motor. The shaft **spins up briefly** (about ½–2 revolutions, with the keyway visible to prove rotation), then eases to a stop. Or it keeps a slow steady spin to the end. The camera finishes its arc to a 3/4 front view, drive end toward the camera. | Only the shaft and key rotate. The housing and shields stay perfectly still. That proves the bearings work. |

Overlapping the steps (each starts before the previous one ends) is what makes it "dynamic" without breaking physics. **Never run two parts into the same space at the same time.**

**If the video model can't hold 6 stages in 7 s,** use a simpler but still correct 3-beat version:
1. Stator → housing, and bearings → shaft (0.5–2.0 s).
2. Rotor → stator (2.0–3.2 s).
3. Both end shields + screws (3.2–4.8 s), then the hero spin (4.8–7.0 s).

---

## 4. What each part must look like

### 4.1 Wound stator (hero part, most scrutiny)
- **Core:** a stack of thin electrical-steel laminations, 0.35–0.5 mm each. You can see fine parallel lines all around the OD and inside the bore. Mid grey, slightly dark and satin, with a faint blue-grey oxide/insulation tint. Never mirror-chrome.
- 4–6 thin **axial weld seams** (or interlock cleats) run along the OD of the stack.
- **12 slots, 12 teeth** with tooth tips (slot openings narrow at the bore). The bore surface is the inner ends of the teeth, a smooth interrupted cylinder.
- **12 concentrated coils**, one around each tooth, made of **enamelled copper magnet wire**: neat parallel turns, warm copper-orange to reddish-amber, glossy varnish, slight colour variation turn to turn.
- **The copper sits inside the slots.** Only the rounded **end turns stick out axially** beyond both ends of the stack, by about 10–20% of stack length. There is **no copper on the outer diameter.**
- **Slot liners:** thin cream/white insulation paper (Nomex) edges peek out at each slot end, between the copper and the steel.
- Optional realism: a little varnish meniscus where the coils meet the teeth, and thin lacing cord tying the end turns. No loose lead wires (see §4.7).

### 4.2 Rotor + shaft
- **Shaft:** ground alloy steel, bright satin finish with a fine circumferential grind texture. Chamfered ends. Stepped diameters: DE output end, a step to the bearing journal, a shoulder, then the rotor seat, then the NDE journal. **A keyway (with or without a key) on the DE output stub.** A centre-drill dimple on the shaft-end face is a nice extra.
- **Rotor core:** a short laminated steel cylinder (the same lamination look as the stator, but darker) carrying **8 surface-mounted arc magnets** (8 poles).
- **Magnets:** curved arc segments, equal width, with thin uniform gaps between them, running the full rotor length. Two finishes are both correct:
  - **nickel-plated NdFeB:** bright satin silver with a slight warm tint (the most common and realistic choice), or
  - **black epoxy-coated NdFeB:** deep satin black (matches the reference).
  - Optional: magnets in 2–3 **axial skew steps** (a slight staggered offset along the length), or a thin **retaining sleeve** (fibreglass banding/thin stainless can). If you use a sleeve, the magnets are seen faintly through it or not at all. Don't show both a sleeve and bare magnets.
- No painted "N/S" letters, no red/blue poles (that's textbook iconography).
- **Rotor OD is just smaller than the stator bore:** about a 0.5–1 mm air gap at real scale. Visually it should look like it "barely fits". The rotor's axial length equals the stator stack length (not the coils' length).

### 4.3 Bearings (×2)
- Deep-groove ball bearings, 6204/6205 proportions: thin outer ring, inner ring, wide relative to the bore.
- Either **2Z metal shields** (flat grey steel discs with a small inner lip, very realistic) or **2RS rubber seals** (black or dark-orange rubber faces). Open bearings with a visible steel cage and ~8 polished balls are acceptable if the director wants the balls readable.
- Rings: bright ground bearing steel with a darker edge chamfer. **No printed text or brand.**
- Placement: inner ring on the shaft journal against the shoulder. Outer ring goes into the end-shield pocket. A bearing never sits in the stator or the housing.

### 4.4 Housing / frame
- **Die-cast aluminium**: matte cast surface, slightly grainy, light silver-grey. Machined surfaces are brighter and smoother with fine turning marks: the end faces, the spigot rebates and the stator bore.
- Straight **axial cooling fins** all around, except at the feet and the terminal-box pad. Keep the fin count the same in every frame (for example 24–32 fins).
- **Two cast feet** with slotted mounting holes at the bottom.
- **An integral terminal box** on top or on the side: a rectangular cast box with a screwed flat lid (4 small screws) and a **closed cable gland / blanking plug**. It's present from frame 1.
- On each end face, **4 tapped holes** at 45°/135°/225°/315° that match the screw positions exactly. A machined spigot rebate (a step ring) sits at each end.
- Length = stator stack + end turns + a few mm each side. The stator must be fully hidden once it's inside.

### 4.5 End shields (front DE, rear NDE)
- Cast aluminium in the **same material and colour as the housing**. The OD matches the housing's end diameter.
- **Outside face:** a raised central bearing boss, 4 radial stiffening ribs, and **4 counterbored screw holes** on the bolt circle.
- **Inside face:** a **machined bearing pocket** (bright ring) and a spigot lip that registers into the housing.
- **Front (DE):** a through-bore for the shaft with a black rubber **shaft seal (V-ring/lip seal)** around the shaft exit.
- **Rear (NDE):** a closed centre (blind pocket), optionally with a **wave spring washer** visible in the pocket before the rear bearing enters.
- **The assembled rear must be exactly this rear shield.** No new cylindrical can, no fan cowl. (A BLDC servo-style motor here is totally enclosed with no external fan. If you want a fan cowl, it has to be a separate part in the exploded view. Don't.)

### 4.6 Fasteners
- **8 socket-head cap screws** (4 per end), black-oxide alloy steel: dark satin black, with a visible hex socket and knurled heads. The thread is visible on the shank before insertion. Length about 1.2× the shield thickness.
- Each screw floats coaxially in front of its own hole in the exploded view, so you can see which screw goes where.

### 4.7 Wires: none
- Real BLDC motors have 3 phase leads + 5 Hall-sensor wires. In an animation they have nothing coherent to do and they caused the worst error last time.
- **Decision:** no visible wires anywhere. The closed terminal box implies the connection. If someone insists on leads, they must exist from frame 1, come out of the stator end turns, and route out through the terminal box gland, and the video models we use won't keep that consistent. Don't.

---

## 5. The final assembled motor (must match the parts 1:1)

Checklist: run it on the first frame and the last frame side by side.
- [ ] Shaft: the same diameter, length, step and keyway as the exploded shaft, sticking out of the front shield only, with the black lip seal around it.
- [ ] Front shield: 4 cap-screw heads at 45°/135°/225°/315°, flush and seated. The central boss and ribs are the same as in the exploded view.
- [ ] Housing: the same fin count, the same feet, the same terminal box with its closed lid and blanking plug.
- [ ] Rear shield: the same ribbed shield and 4 screw heads, not a new can.
- [ ] Shield/housing seams: thin, tight, uniform lines (machined spigot fit), no gap.
- [ ] Nothing internal visible: no copper, no magnets, no bearings. They are all enclosed now.
- [ ] Proportions: the assembled length is about equal to housing + both shield thicknesses. It is **not** longer than the sum of the parts, and the parts didn't shrink.
- [ ] No wires, no glow, no text, no logos, no nameplate text (a blank rectangular nameplate pad on the housing is OK and adds realism).

---

## 6. Motion physics rules (for prompts and for judging takes)

1. **Pure axial insertion.** Every mating part travels straight along the shaft axis for at least the last 40% of its path. No spiralling, no swinging in from the side, no rotation while mating (except the screws and the final shaft spin).
2. **Mass reads through easing.** Heavy parts (housing, stator, rotor) use ease-in-out with a long, firm deceleration. Light parts (bearings, screws) move faster and snappier.
3. **Metal-to-metal contact stops dead.** No springy overshoot, no bounce, no squash. At most, add a 1–2 frame camera micro-shake on the big seats (stator, end shields).
4. **The magnetic pull is the one non-linear moment:** the rotor speeds up for the last ~25% of its travel into the stator, then stops abruptly.
5. **Conservation:** the same number of parts in every frame. Nothing appears, disappears, merges, morphs, duplicates or changes shape or colour.
6. **No interpenetration.** A part only enters a cavity it fits: bearing < stator bore, rotor < stator bore, stator = housing bore, spigot = rebate.
7. **Screws** rotate clockwise while advancing. Rotation stops exactly when the head seats. They're staggered in a cross pattern.
8. **Payoff spin:** only the shaft rotates, smoothly, with no wobble. The keyway makes the rotation readable.
9. **No glows, sparks, particles, energy fields, lens-flare "power-up" or light trails.** Realism comes from the materials and the motion, not from effects.

---

## 7. Details that make engineers trust it (pick 3–5, don't overload)
- The visible **annular air gap** as the rotor slides into the stator.
- **Lamination lines** on both stator and rotor cores, plus **weld seams** on the stator OD.
- **Slot-liner paper edges** and end-turn **lacing cord**.
- **Arc magnets with uniform gaps** (optionally skewed) instead of a solid drum.
- **Machined vs cast contrast:** turned bright rings at bearing pockets, spigots and housing ends, against matte cast faces.
- **Shaft keyway and lip seal** at the drive end.
- **Wave spring** in the rear bearing pocket.
- **Cross-pattern screw tightening.**
- **The shaft spins freely while the frame is still.**

---

## 8. Prompt language (paste-ready, English)

### 8.1 Global part description (reuse in the image and video prompts)
```
Photorealistic product render of a brushless DC (BLDC) electric motor, inner-rotor design.
Parts: a ground steel shaft with a keyway on the drive end; a short laminated steel rotor
covered with eight curved nickel-plated neodymium arc magnets separated by thin even gaps;
two deep-groove ball bearings with grey metal shields pressed on the shaft journals;
a wound stator made of a stack of thin grey electrical-steel laminations with fine visible
lamination lines and axial weld seams, twelve teeth each wrapped with a neat concentrated coil
of glossy enamelled copper magnet wire, copper end turns protruding from both ends of the
stack, cream insulation paper slot liners; a die-cast aluminium motor housing with straight
axial cooling fins, two mounting feet, and a closed rectangular terminal box with a screwed lid;
front and rear cast aluminium end shields with machined bearing pockets, radial ribs and four
screw holes each; eight black-oxide socket head cap screws, four per end.
Matte cast aluminium contrasted with bright machined rings. No wires, no text, no logos.
```

### 8.2 Exploded keyframe (first frame, 9:16)
```
Vertical 9:16 photorealistic studio render. Exploded view of a brushless DC motor along one
straight diagonal axis, drive end at top near the camera, rear at the bottom. Parts in order
along the axis, evenly spaced and perfectly coaxial: four black socket head screws aligned with
their holes; front aluminium end shield with shaft seal, inner bearing pocket facing the motor;
front ball bearing; rotor and shaft with eight silver arc magnets and keyway at the shaft tip;
rear ball bearing; wound stator with copper coils and grey laminations; finned aluminium
housing with feet and closed terminal box; rear aluminium end shield; four black screws.
[global part description]. Dark graphite seamless studio, soft key light, crisp rim light on
metal edges, subtle reflective floor. No text, no labels, no arrows, no icons, no wires, no circuit board.
```

### 8.3 Assembled keyframe (last frame, 9:16)
```
Vertical 9:16 photorealistic studio render of the same brushless DC motor fully assembled,
three-quarter front view, drive-end shaft with keyway and black lip seal pointing toward camera.
Finned die-cast aluminium housing with two feet and a closed terminal box with lid and
blanking plug, front and rear ribbed aluminium end shields each fastened with exactly four
black socket head cap screws, tight machined seams, nothing internal visible.
Identical parts, proportions, fin count and screws as the exploded view. Same dark studio,
same lighting. No text, no logos, no wires, no glow.
```

### 8.4 Video motion prompt (first frame → last frame)
```
Precise mechanical assembly, all parts moving strictly along the shaft axis, no part ever
passing through another. The ball bearings slide onto the shaft and stop against the shoulders.
The wound stator slides into the aluminium housing and seats flush. The rotor with its silver
magnets slides into the stator bore keeping a thin dark air gap, accelerating slightly at the end
as the magnets are pulled in, then stops dead. Both end shields close in from front and rear
at the same time, swallowing the bearings, and seat flush against the housing. Eight black
screws spin clockwise into their holes in a cross pattern and seat flush. Finally the shaft
spins smoothly while the motor body stays perfectly still. Heavy, confident, eased motion with
firm metal-to-metal stops, no bounce. Slow cinematic camera arc. Photorealistic, studio lighting.
```

### 8.5 Negative prompt / avoid list
```
text, labels, captions, arrows, icons, logos, watermark, circuit board, PCB, wires, cables,
colored leads, glowing copper, emissive glow, sparks, particles, energy, lens flare, light trails,
parts merging, parts disappearing, morphing, duplicated parts, extra screws, missing screws,
parts passing through each other, copper on the outside of the stator, bearing inside the stator,
plastic look, cartoon, toy, blurry, warped geometry, bent shaft, wobbling shaft, bouncing parts,
rubbery deformation, rear cover changing shape, red and blue magnet poles, N/S letters
```
(Fix the typo "magnets" → "magnets" in 8.4 before use.)

---

## 9. Acceptance checks for any generated take (engineer QA)
1. Count the parts on frame 0 and frame N: 8 screws, 2 shields, 2 bearings, rotor, stator, housing.
2. Step through the frames: does the rotor exist in every frame until it's hidden inside the stator?
3. Does any copper, wire, glow or text appear at any point? Reject.
4. Does the rear of the assembled motor match the exploded rear shield? Fins and feet the same?
5. Is the shaft identical (length, keyway) at the start and the end?
6. Do the screws line up with their holes and stay 4 + 4?
7. Is the motion axial with firm stops, no jelly, no bounce?
8. Is the format 9:16 with the full motor in frame and a safe margin top and bottom (story UI covers about the top 14% and bottom 20%)?
