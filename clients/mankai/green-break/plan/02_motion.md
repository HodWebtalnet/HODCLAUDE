# 02 Motion plan

## 1. Shots: 24.0 s, 24 fps, 120 BPM
One beat = 12 frames. Straight cuts, no push-ins.

| # | In-out (s) | Shot |
|---|---|---|
| S1 | 0-2 | Green glass on work desk |
| S2-S5 | 2-4-6-8-10 | Cream sweater / shirt + blazer / colourful cardigan / floury apron |
| S6 | 10-13.5 | First sweater again: powder into clear water |
| S7 | 13.5-17.5 | Stir, water turns green |
| S8 | 17.5-22 | Hand photographs the glass |
| S9 | 22-24 | Flat green end card |

Captions (need = 0.3 s/word + 0.6; have = fade-in start to fade-out start):

| Caption | Words | Need | Have |
|---|---|---|---|
| 1 | 3 | 1.5 | 9.5 |
| 2a, to "קטן:" | 7 | 2.7 | 2.75 (10.0-12.75) |
| 2b, "כפית…במחקרים." | 12 | 4.2 | 4.25 (12.95-17.2) |
| 3 | 12 | 4.2 | 4.2 (17.5-21.7) |

Two pages keep caption 2 above y=500, clear of the spoon. In `edit.py`: 2a `shot=5, at=-0.15, until=3.0`; 2b `shot=5, last=6, at=2.8`; 3 `shot=7, at=-0.15`. No slack: do not shorten S6-S8.

## 2. Models and credits
| Item | Model | Credits |
|---|---|---|
| Up to 25 stills | nano_banana_pro 2k | 50 |
| S1-S5, 3 s each | kling_4_5_preview 1080p | 37.5 |
| S6, 4 s: 2 drafts + final | seedance_2_5 | 88 |
| S7, 4 s: 2 drafts + final | seedance_2_5 | 88 |
| S8, 5 s | Kling 4.5 | 12.5 |
| S9, post | local | 0 |
| **Planned / reserve** | | **276 / 74** |

The reserve covers one Seedance final (64), or all Kling clips again (50) plus two drafts (24), not both.

Seedance takes frames plus references, so it gets the liquid; Kling only holds near-stills.

Order: approve all stills, then S1-S5, S6, S7, S8. Finalise only approved drafts (`draft_job_id`), and QA the final too. Seedance `generate_audio false`.

## 3. Locking the glass
**Stills.** One master; the others are edits of it. `stills/m2.png` is a good base, but fix the visible chin and the lighter band at the top of the drink. Proposed glass box at 1080x1920 for S1-S8: rim y≈680, base y≈1160, centre x≈540. The poll or link gets y 1200-1485.

Align each still to the master on rim, base and drink line (OpenCV similarity). Reject it if the outline is still over 3 px off.

**Clips.** Same still as Kling start and end frame; use the middle 2 s.

**Post, free:**
1. Mask rim, walls and base, without fingers or liquid.
2. Track each frame to the master (ECC on edge images: shift, rotation, scale).
3. Smooth lightly, warp once (Lanczos, ~4% overscan).
4. Pass: drift under 1 px within a shot, under 2 px across cuts.
5. Glass warps: retake. Only the rim shimmers: patch from the still where no finger crosses.

## 4. Prompts
Append STYLE to each.

**STYLE:** `Locked-off tripod, 50mm lens, no camera movement. Soft winter window light from the left, real shadows, natural skin texture. The clear tapered tumbler keeps its exact shape, size and position. No ice, straw, foam, face or text.`

**S1:** `The glass of cloudy olive-green drink stands still on the desk. The liquid surface trembles very slightly. Nothing enters or leaves.`

**S2-S5** (swap garment): `A person in a [cream ribbed wool sweater] holds the glass still at chest height. One slow breath moves the fabric. The fingers settle slightly without changing grip. The drink sways gently. Same single hand and sleeve throughout.`

**S6** (end frame: powder floating, spoon tip in the water): `Image 1 is the first frame, image 2 the last, image 3 the powder. One right hand in a cream ribbed sweater holds a teaspoon of fine vivid green powder just above a glass of clear still water. 0-1 s: the spoon tilts slowly. 1-2.5 s: dry powder slides off in small loose clumps and grains, the spoon empties, powder floats as an uneven matte patch, a few specks sink. 2.5-4 s: the empty spoon lowers its tip into the water, which stays mostly clear. No other hand.`

**S7** (start = S6 end-frame file; image 3 = `ref/f5f.png`): `Image 1 is the first frame, image 2 the last, image 3 the drink colour only. The same hand stirs with the same spoon in three calm circles. 0-1 s: the floating powder breaks up and is pulled under, green streaks follow the spoon. 1-3 s: the streaks spread, specks swirl, the water clouds evenly to opaque olive-leaf green. 3-4 s: the spoon stops against the inner wall while the liquid keeps turning and slows. Constant water level, shallow swirl, no bubbles, no splashing.`

**S8:** `One hand holds a phone beside the glass, already in frame. The hand steadies, the thumb taps the screen once and lifts, then holds still. The phone never covers the glass, which does not move.`
Composite the phone screen from our own still.

**Split powder and stir: yes.** Same price as one 8 s clip, and each can be retaken alone. Use S6 0.5-4.0 and S7 0-4.0; if the join flickers, blend 3 frames there only.

## 5. Sound
Warm 120 BPM track: felt piano, rimshot, upright bass, one light accent per person cut. At 10 s it thins so foley leads: powder patter, spoon on glass, swirl. Groove returns at 17.5, soft shutter click on the tap, resolve at 22.0. No voice, -14 LUFS.
