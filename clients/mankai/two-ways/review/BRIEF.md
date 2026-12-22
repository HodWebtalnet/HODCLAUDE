# Review brief: Mankai "two ways" reel v1 (client says: "does not look realistic at all")

## What to review
- Video: clients/mankai/two-ways/mankai-two-ways-v1.mp4 (1080x1920, 24 fps, 15.5 s, 5 shots)
- Keyframe stills (Nano Banana Pro): two-ways/stills/{k1_f,k2s_f,k2e_f,k3u,k3e,k4s_f,k4e_f,k5_f}.png
- Source clips (Kling 4.5, 4 s each): two-ways/clips/{c1,c2,c3b,c4,c5}.mp4
- Edit script: two-ways/edit.py (grade, capsule captions, dissolves)
- Real product photos from the client's site: two-ways/ref/*.png|jpg (powder jar, capsule bottle, bundle)
- Use ffmpeg to pull frames (e.g. `ffmpeg -ss T -i file -frames:v 1 out.jpg`, or fps=6 tiles) into
  /tmp/claude-0/s/864491050138/scratchpad/review/<your-name>/ and LOOK at them with the Read tool,
  full-size crops of hands/products/liquids, frame-by-frame around the actions.

## Brief from the client (unchanged texts)
5 moments, same kitchen counter, same camera angle, hands only, natural photography:
1 morning: powder + capsules side by side | 2 morning: spoon of powder into a blender, shake turns green |
3 daytime: hand puts capsules into a bag on the counter | 4 evening: spoon of powder into a bowl of beaten eggs |
5 same counter: shake, capsules, omelette together. Ends with a question to followers.
New: the video must be 20% longer (~18.5-19 s) so the messages can be read.

## What this user has complained about in earlier Mankai videos (their eye)
- "Nothing may look AI-generated"; "natural, real motion, no jumps, no morphing, no popping".
- Hands/forearms only, never faces/bodies; second hands or a hand/sleeve that changes = rejected.
- Real product: the AI garbled Hebrew label text -> rejected ("the text on the package is not correct").
- Powder colour was wrong (olive/khaki) -> must match the real vivid green Mankai powder.
- Drinks: wrong green, foam, layering, unrealistic physics were rejected; the drink must look like real Mankai in water.
- Takes must flow (dissolves, no abrupt cuts); a take that ends before the action completes was rejected
  ("the glass doesn't fully leave the frame"). A gesture must read correctly ("looks like she puts the glass aside, not drinking").
- Text must be readable, never cover elements; capsules (pills) + Manhattan/Simona fonts; end screens flat green.
- Earlier rejected versions: "visual not good at all", "recycled takes", "flat milky picture, no blacks", "plants look like beads".
- What they liked (8/10 direction): one-scoop v4+ - a single hard-sun world (cream plaster wall, pale oak, real sun with window-mullion
  and olive-leaf shadows that sway), consistent props, slow real camera moves.

## Tools/costs (Higgsfield CLI, team workspace). Budget for the fix: 400 credits.
- nano_banana_pro still 2k: 2 cr (up to 14 reference images; edits of an existing still keep camera/props).
- kling_4_5_preview image-to-video 1080p: 4 s = 10, 5 s = 12.5, 10 s = 25 (start + optional end image, precision mode).
- seedance_2_5 omni_reference: draft 480p 12 / 4 s, final 1080p 64 / 4 s (start+end + many refs). veo3_1 preview possible.
- Real labels can be composited onto stills in post (done already for the powder jar), then animated.
