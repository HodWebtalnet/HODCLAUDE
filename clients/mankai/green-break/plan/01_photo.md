# 01 Photography

## 1. Camera, light, lock
- Full frame, 85 mm, f/8, 0.95 m away, 10° above the glass (as f5f). Tripod.
- Key: one window, **camera right, slightly behind**; shadows fall left. **Direction never changes**; colour and level may.

| Lock, 1080x1920 | px | % |
|---|---|---|
| Glass centre | 540, 1050 | 50 / 54.7 |
| Rim top to base | 770 to 1330 | height 29.2 |
| Rim / base width | 370 / 310 | 34 / 29 |
| Captions | 210 to 620 | |
| Poll / link | 1380 to 1600 | plain wood |

The torso fills the ~20 cm wide frame, as in the inspiration; a blurred strip at x > 76% shows the place.

**Grip:** wrapped fingers would hide the drink, so the base rests on the fingers of one palm-up hand from frame left, thumb on the lower-left wall (below 25% of glass height).

## 2. People
Oat, slate, brick, flax. No other green.

| | Hand | Outfit | Strip, time |
|---|---|---|---|
| P1 | Woman 30s, olive skin, short bare nails | Oat wool sweater | Rainy window, 08:00, cool |
| P2 | Man 40s, light skin, knuckle hair, leather watch | Pale-blue shirt, charcoal blazer | Office shelves, 12:00, neutral |
| P3 | Woman 60s, veins, age spots, thin silver ring | Brick cardigan, cream tee | Armchair, 16:00, low warm sun |
| P4 | Man 20s, deep brown skin, floury knuckles | Flax apron, grey henley | Kitchen, 17:30, blue dusk, one lamp |

P1 returns as the spoon and phone hand.

## 3. Other frames
- **Desk D0:** locked glass, oak, plaster; not f5f's shadow wall.
- **Spoon W0 to W2:** same desk, same lock; hand below y 640.
- **Phone PH:** lock released (a real-size phone cannot fit beside it). Camera at 1.5 m: glass 17% high, centre 33/58%; phone x 60 to 88%, y 44 to 76%. **Composite the screen locally** from D0.

## 4. Prompts
Free first step: crop f5f to the lock (1173x2085 from x188, y756; mirror-pad the bottom 89 px) as `ref/f5f_lock.png`. Run from `green-break/`. 9 stills = 18 credits before retries.

```bash
LOCK="Edit image 1. Keep the glass identical: position, size, angle, rim, thick base. "
DRINK="Drink: Mankai powder in water, cloudy olive-leaf green, one even colour, no foam, ice or straw. "
LOOK=" Real photograph, 85mm f/8, soft winter window light from camera right, shadows falling left, true blacks, natural skin pores, real fabric. Vertical 9:16. No text, logos or face."
SWAP="Replace the person, clothes and background; same pose and grip. "

./gen.sh D0 "$LOCK$DRINK Remove straw, jar, spoon, laptop. Mid-brown scratched oak desk, back edge at 40% of frame height, grey-white plaster wall. Back left, blurred: closed charcoal notebook. Empty wood below the glass.$LOOK" ref/f5f_lock.png

./gen.sh P1 "$LOCK$DRINK Replace table and room with a person behind the glass, cropped collarbone to waist, torso filling the left three quarters. The base rests on the fingers of one palm-up hand from frame left, thumb against the lower left wall. One hand only. Woman in her thirties, olive skin, short bare nails, no jewellery, chunky oat wool sweater. Right edge: blurred rainy window, cool early morning.$LOOK" stills/D0.png

./gen.sh P2 "$LOCK$DRINK$SWAP Man in his forties, light skin, knuckle hair, leather watch, pale blue shirt, open charcoal wool blazer. Right edge: blurred office shelves, neutral midday.$LOOK" stills/P1.png stills/D0.png

./gen.sh P3 "$LOCK$DRINK$SWAP Woman in her sixties, visible veins, age spots, thin silver ring, muted brick cardigan, cream T-shirt. Right edge: blurred armchair, low warm sun.$LOOK" stills/P1.png stills/D0.png

./gen.sh P4 "$LOCK$DRINK$SWAP Man in his twenties, deep brown skin, dry flour on the knuckles, creased floury flax apron, grey henley, sleeves pushed up. Right edge: blurred kitchen, blue dusk, warm lamp.$LOOK" stills/P1.png stills/D0.png

./gen.sh W0 "$LOCK Change the drink to clear still water, same level. The right hand and oat cuff of the woman in image 2 enter from the right edge, holding a steel teaspoon just above the rim, heaped with dry matte green powder like image 3.$LOOK" stills/D0.png stills/P1.png ref/powder1.png

./gen.sh W1 "$LOCK Same hand and cuff. The spoon is in the water, stirring: dry green clumps float, uneven swirls, water half green, no foam.$LOOK" stills/W0.png stills/D0.png

./gen.sh W2 "$LOCK$DRINK Same hand and cuff. Drink matches image 2; the wet spoon is just above the rim.$LOOK" stills/W0.png stills/D0.png

./gen.sh PH "Same desk, wall, light and glass as image 1, camera further back: glass 17% of frame height, centred 33% across, 58% down. $DRINK On the right, nearer the camera, the right hand and oat cuff of the woman in image 2 hold a black phone upright, screen facing us, switched off, not overlapping the glass. Upper 40% plain wall.$LOOK" stills/D0.png stills/P1.png
```

**Glass match:** prompts only get close. Align every P and W still to D0 locally, then composite D0's drink and base into P1 to P4, masking the thumb and keeping each still's clear rim. W0/W1: align only. Repeat on clips.

## 5. AI giveaways
1. **Glass drifts between cuts:** reject over 2 px.
2. **Wrong hands, floating glass:** zoom; check contact shadow.
3. **One model, four costumes:** reject matching or waxy skin.
4. **Powder as rope or ink:** green must follow the spoon.
5. **Pasted light, fake screen:** one window side; composited screen, no lettering.

Never attach `bottle_drink.png`.
