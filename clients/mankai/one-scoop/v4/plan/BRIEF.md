# Mankai — "One Ingredient" reel #1: Complete Protein — v4 brief (shared by the expert team)

Client: Mankai (Israeli brand; Mankai = Wolffia water-lentil, a tiny aquatic vegetable grown in hydroponic greenhouse pools,
sold as a green powder in an amber glass jar with a lime-green label). Reviewer on the client side is very picky.
Deliverable: a 9:16 Instagram reel, 1080x1920, ~15 s, Hebrew captions, original music.

## Client brief (verbatim, translated)
- Frame 1 (3 s): close-up of a spoon of Mankai powder on a light surface, daylight. Text 1.
- Frame 2 (3 s): living Mankai plants floating on water in the greenhouse, close-up. Text 2.
- Frame 3 (3 s): the spoon goes into a glass of water and the water turns green. Text 3.
- Frame 4 (3 s): a glass of Mankai on a work desk, a hand lifts it between tasks. Text 4.
- Frame 5 (3 s): clean end frame, text 5.
- Take the opening and look from the Mankai USA reel "What's Inside One Scoop" (spoon on a heap of powder, clean headline),
  but stay with ONE ingredient: complete protein. (Series idea: each month another ingredient — iron, B12, folic acid.)

## Captions (exact Hebrew text, must not change)
1. "חלבון מלא." / "שומעים את זה הרבה. אבל מה זה בעצם?"
2. "יש תשע חומצות אמינו שהגוף לא מייצר בעצמו." / "את כולן צריך לקבל מהמזון."
3. "חלבון שמכיל את כל התשע" / "נקרא חלבון מלא."
4. "מנקאי הוא ירק שמכיל חלבון מלא," / "לצד עושר תזונתי יוצא דופן הכולל רכיבי תזונה חיוניים."
5. "כפית אחת ביום." / "מנקאי. עושר תזונתי טבעי כחלק מהשגרה שלכם."

## Hard rules from the user (standing preferences)
- Only hands/forearms of people, never faces or bodies.
- No jumps, morphs, popping, objects appearing/disappearing; smooth real motion. Nothing may look AI-generated.
- Text must be readable and must never cover a subject (hands, glass, product). Safe zone y 210..1485 of 1920.
- Brand typography: see ../../brand/TYPOGRAPHY.md (Manhattan 650 for headlines, Simona Pro for body, dark green #004312,
  lime #C1F96E). Previous approved videos used white rounded capsules with dark-green Simona Bold text.
- Drink colour must match the REAL Mankai-in-water look: deep olive-forest green, slightly translucent, NO foam
  (reference photo: ../../protein-cinematic/v5/site/real_glass.png).
- The real product jar label must be legible and correct (never AI-garbled). A clean, correct jar is in
  ./v2/stills/a5.png (lower right) and ../../protein-cinematic/v5/g_start.png.

## History — what the user rejected
- v1 (./mankai-one-scoop-protein-v1.mp4): rejected — "recycled takes": reused the beige-wall/linen set, glass and knit
  sleeve from the earlier protein video.
- v2 (./mankai-one-scoop-protein-v2.mp4) and v3 (./mankai-one-scoop-protein-v3a.mp4): rejected — "the visuals are not good
  at all"; v2 opening hand-held scoop disliked; user asked for the desk glass in frame 3 with spoon out / straw in;
  v3 still rejected. User now wants an AMAZING version, much higher level, with CONSISTENCY between takes.
- Tools so far: stills with gpt_image_2_6 (Higgsfield), video with Kling 4.0 image-to-video 1080p (5 s = 18.75 credits,
  10 s = 37.5), start/end-frame control. Edit in Python/PIL + ffmpeg (./v2/edit.py), grade
  "unsharp=5:5:-0.45:5:5:0,hqdn3d=0:0:4:4,eq=contrast=1.03:saturation=1.02,vignette=angle=PI/6,noise=alls=4:allf=t".

## Budget
- Up to 500 Higgsfield credits for this version (CLI: `higgsfield`; `higgsfield model list`, `higgsfield model get <m>`,
  `higgsfield generate cost <model> ...` are FREE). Planning agents must NOT run `higgsfield generate create`.

## Assets
- Brand social references: ../../brand/social-ref/*.jpg (c2211_2/c1112_4 = real Mankai plant macro, c2211_5 = spoon of powder).
- Fonts: /tmp/claude-0/s/864491050138/scratchpad/mankai/fonts ; logo: /tmp/claude-0/s/864491050138/scratchpad/mankai/site/logo_green.png
