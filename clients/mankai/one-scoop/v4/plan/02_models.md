# 02 — Models & pipeline (AI cinematography & model specialist)

All prices below were pulled with the free `higgsfield generate cost` on 2026-12-20 (account balance 4,101.5; budget for v4 = 500).
Nothing was generated.

## 1. What is actually available (strongest candidates, 9:16)

### Video
| Model (job_type) | Control inputs | 1080p? | Cost (no audio) | Verdict |
|---|---|---|---|---|
| **Seedance 2.5** (`seedance_2_5`, mode `omni_reference`) | start + end image **and** up to 30 image refs in the same call; video refs; **draft mode** (480p preview → finalize with `draft_job_id`) | 1080p / 4k | 4 s 1080p = **64**; 4 s draft = **12**; 5 s 1080p = 80 | **Hero model.** Best physics for hands, liquids, powder; only model that combines first/last frame AND prop references; drafts let us audition motion cheaply. Min duration 4 s. |
| Seedance 2.0 (`seedance_2_0`, mode `std`) | start + end + refs (max 9 incl. frames) | 1080p | 4 s = 48; 5 s = 60 | Fallback hero (same family/look, no draft mode). |
| Veo 3.1 Preview (`veo3_1`, variant `veo-3-1-preview`) | start image only — **no end frame, no refs** | quality basic/high/ultra | 4 s = 40 (ultra 60) | Superb liquids, but zero prop/continuity control → only an emergency fallback for shot 3. |
| Veo 3.1 Fast | start image only | — | 4 s = 16 | Not used. |
| Kling 4.0 (`kling4_0`) | start/end, 10 refs, elements | 1080p/4k/HDR | 4 s = 15; 5 s = 18.75 | Used in v2/v3 — produced the 2nd-hand / sleeve / morph problems. Not for hand shots. |
| **Kling 4.5 Preview** (`kling_4_5_preview`) | start/end + refs, `prompt_mode` precision, draft | 1080p | 4 s = 10; 3 s = 7.5; draft 5 s = 5 | Good value for no-hand, low-motion shots (plants, end frame micro-motion). |
| Kling 3.0 Omni Frames (`kling_o3_flf`, pro) | start/end | pro | 4 s = 5 | Cheap backup for shot 2/5 only. |
| Wan 3.0 Prime / Wan 3.0 | start/end **or** refs (not both) | 1080p | 4 s = 22 / 12 | Can't combine frames + refs → weaker consistency. |
| MiniMax H3 Max | frames **or** refs | max 768p | 5 s = 12.5 | Below 1080p — reject. |
| Gemini Omni Flash 1.2 | i2v start/end, refs (separate modes) | 1080p/4k | 6 s 1080p = 19.5 | Interesting, unproven for macro liquids; not in plan. |
| Happy Horse / Grok 1.5 | start only / no 1080p with refs | — | — | Reject. |
| (No Sora / Runway / Hailuo-02 listed.) | | | | |

### Image (keyframes)
| Model | Refs | Cost @2k 9:16 | Use |
|---|---|---|---|
| **Nano Banana Pro** (`nano_banana_pro`) | up to **14** refs | 2 | **World bible + all keyframes** (best multi-ref identity retention, scene-edit "same shot, now…" behaviour). |
| **Nano Banana 3** (`nano_banana_3`) | refs + **mask** inpaint, thinking high | 0.75 (4k = 2) | Cheap exploration variants + **masked fixes** (label, hand, straw) without re-rolling the whole frame. |
| GPT Image 2.6 (`gpt_image_2_6`, quality high) | refs | 2 (xhigh 3.5, max 7) | Second opinion when text/label must be rendered; previous look came from it — avoid as the base so v4 doesn't inherit the v2/v3 look. |
| Seedream 5.5 | 10 refs | 1.5 | Alternate for plant/greenhouse macro. |
| Kling Image 4.0, Flux 3.1 | 10 refs | 2 | Not needed. |
| Bytedance Image Upscale | — | 2 | Only if a keyframe needs 4k cleanup. |

## 2. Recommended pipeline

**Stills: Nano Banana Pro (+ Nano Banana 3 for masks) → Video: Seedance 2.5 omni_reference for every shot with hands/liquid/powder, Kling 4.5 Preview for the plant shot, end frame built in the edit.**

### 2.1 One world, built once ("world bible")
1. **WB-1 Master set still** (9:16, 2k, Nano Banana Pro): the desk world — surface material, wall, window direction, laptop edge, plant, the *hero glass* (straw already defined), the *hero spoon*, the *real jar*. Refs: `plan/real_glass.png` (drink colour), `../../protein-cinematic/v5/g_start.png` (correct jar), `../../brand/social-ref/c2211_5.jpg` (spoon of powder), brand palette swatch. Must look NEW (not the v1 beige-wall/linen/knit set).
2. **WB-2 Prop & hand sheet** (same model): on the same surface/light — hero spoon with powder heap, empty glass of clear water with the straw, green glass with straw, and ONE right forearm with the exact cuff/skin tone/nails/no jewellery (or one fixed accessory). This sheet is the "casting" reference passed to every video call.
3. Lock a **style string** reused verbatim in every image and video prompt: light (e.g. "soft north-window daylight from camera-left, 5500K, gentle falloff, no hard shadows"), lens ("100mm macro look, f/2.8, shallow depth of field, natural film grain"), palette (off-white / pale stone / brand greens), and drink description ("deep olive-forest green, slightly translucent, no foam, no bubbles on top").
4. Every keyframe = an **edit of WB-1** (pass WB-1 + WB-2 + the specific real ref; prompt "same scene, same light and lens, now …"). Never prompt a keyframe from scratch.
5. **Chain the cut points:** the end keyframe of shot N is reused byte-identical as the start keyframe of shot N+1 wherever the action is continuous (S3-end = S4-start: same green glass, same straw, same desk). Shot 1 spoon = shot 3 spoon (same WB-2 crop as ref).
6. **Label policy:** the jar is never asked to move or be re-rendered by a video model. Where the jar is visible, keep it static/small/out of focus, and in post overlay the real jar plate (from `g_start.png` / `v2/stills/a5.png`) on a static jar region if the model garbles it. The end frame (S5) is composited in the edit from real assets → label is guaranteed correct.

### 2.2 Model per shot (edit length 3 s; generate 4 s for handles — Seedance minimum is 4 s)
| Shot | Content | Model & settings | Keyframes | Takes |
|---|---|---|---|---|
| S1 | Macro: spoon resting on powder heap, daylight, slow push-in / slight slide, a few grains settle | `seedance_2_5` omni_reference, 9:16, 1080p, 4 s, `generate_audio false`, start+end + refs (WB-1, WB-2) | start + end (end = 6–8 % tighter) | 3 drafts → 1 final |
| S2 | Living Mankai fronds floating on water in greenhouse, macro, gentle drift + light ripple | `kling_4_5_preview`, 9:16, 1080p, 4 s, `prompt_mode precision`, start+end + ref `c2211_2.jpg`/`c1112_4.jpg` | start + end | 2 takes |
| S3 | Desk glass of clear water with straw (per user: desk glass, spoon out, straw in): spoon tips powder in, green blooms through the water, spoon lifts out of frame, straw remains | `seedance_2_5` omni_reference 1080p 4 s, start+end + refs (WB-1, WB-2, real_glass.png) | start (clear water, spoon above) + end (= S4 start: green glass + straw, spoon gone) | 4 drafts → 1 final |
| S4 | Same green glass by the laptop; ONE right hand enters from frame-right already-in-motion, lifts glass, exits up | `seedance_2_5` omni_reference 1080p 4 s, start+end + refs (WB-1, WB-2 hand crop) | start (= S3 end, hand fingertips already at frame edge) + end (glass lifted, hand+glass leaving top-right) | 4 drafts → 1 final |
| S5 | Clean end frame: real jar + spoon + logo, text 5 | **Built in edit** (real jar PNG + WB still, slow 3 % ffmpeg zoom, grain) — optional micro-motion with `kling_4_5_preview` 3 s | 1 still | 0 (+2 optional) |

## 3. Credit math (≤ 500)
| Line | Unit | Qty | Credits |
|---|---|---|---|
| World bible WB-1 (Nano Banana Pro 2k) | 2 | 6 variants | 12 |
| Prop/hand sheet WB-2 (Nano Banana Pro) | 2 | 4 | 8 |
| Keyframes S1–S5 (8 frames × ~3 variants, NB Pro) | 2 | 24 | 48 |
| Masked fixes / cheap variants (Nano Banana 3 2k) | 0.75 | 16 | 12 |
| **Images subtotal** | | | **80** |
| S1 Seedance 2.5 drafts | 12 | 3 | 36 |
| S1 final 1080p | 64 | 1 | 64 |
| S2 Kling 4.5 Preview 1080p 4 s | 10 | 2 | 20 |
| S3 Seedance 2.5 drafts | 12 | 4 | 48 |
| S3 final 1080p | 64 | 1 | 64 |
| S4 Seedance 2.5 drafts | 12 | 4 | 48 |
| S4 final 1080p | 64 | 1 | 64 |
| S5 optional micro-motion (Kling 4.5 3 s) | 7.5 | 0 (reserve) | 0 |
| **Video subtotal** | | | **344** |
| **Planned total** | | | **424** |
| **Reserve (15.2 %)** — one extra Seedance final (64) or 6 extra drafts, or S5 motion | | | **76** |
| **Grand total** | | | **500** |

Fallbacks inside the reserve: if a Seedance finalize does not match its draft, re-final once (64) — if it happens twice, switch the remaining shots to direct 1080p Seedance 2.0 (48 per 4 s) with no drafts. Veo 3.1 Preview (40) only for S3 if the powder bloom never looks real in Seedance.

Process gate: generate ALL images first (80) and get art-director sign-off on WB-1/WB-2 + keyframes before any video credit is spent. Then drafts for all shots, review drafts as a cut together, finalize only the winners.

## 4. Kling failure modes seen in v2/v3 → mitigations
| Problem | Mitigation |
|---|---|
| Extra second hand appears | Start AND end frames both show exactly one right hand (or none); hand already partly in frame at frame 0, so the model never "invents" an entrance. Prompt positively: "a single right hand only; the left hand never appears". Seedance obeys refs/frames far better than Kling 4.0. Short clips (4 s). |
| Sleeves/cuffs change between shots | One wardrobe defined once in WB-2 (bare forearm or one plain rolled cuff), passed as ref to every hand shot; same words in every prompt. Avoid knits/patterns (they shimmer and morph). |
| Hand re-enters / extra action | One action per clip, written as a timeline; end frame shows the post-action state; trim in edit to the clean 3 s. |
| Objects morph (glass, straw, spoon, jar) | Same prop crops from WB-2 as refs; S3-end = S4-start byte-identical; jar static and overlaid with the real plate in post; avoid prompts that make objects rotate. |
| Drink colour drift / foam | `real_glass.png` ref on every glass shot + exact colour sentence; correct residual hue in grade (HSL lock toward reference). |
| "AI look" | Seedance 1080p, natural grain in grade, no extreme slow-mo, motivated camera (max one slow move), macro DOF consistent, no hyper-saturated greens. |

## 5. Prompt-writing rules for Seedance 2.5 (omni_reference)
1. Order: **refs roles → subject/start state → one action as a timeline → camera → light/lens (style string) → end state → constraints.**
2. Name each reference by its role: "Image 1 is the first frame, image 2 is the last frame, image 3 = the hero glass and straw, image 4 = the right forearm" (Higgsfield also accepts @image tags — use one convention consistently).
3. One continuous action, with times: "0–1 s spoon tilts, 1–2.5 s powder falls and blooms into green clouds, 2.5–4 s spoon lifts out of frame top; straw stays still."
4. One camera instruction only ("locked-off tripod" or "very slow push-in"); never orbit/handheld for hand shots.
5. Positive constraints (no negative-prompt field): "exactly one right hand", "glass shape, straw and spoon stay identical to the references", "no text, no logos except the jar label as in the reference", "no foam, no bubbles on the surface".
6. Describe real physics with verbs: powder "sinks, swirls and diffuses", water "darkens to deep olive-forest green"; avoid magic words ("transforms", "turns into", "appears").
7. `generate_audio false` (music comes from the edit); aspect 9:16; resolution 1080p for finals, drafts with `draft true`.
8. Keep prompts ≤ ~90 words; reuse the style string verbatim so all shots share grade cues.
9. Kling 4.5 (S2): `prompt_mode precision`, same style string, "gentle drift, slow ripples, no new fronds appear".
