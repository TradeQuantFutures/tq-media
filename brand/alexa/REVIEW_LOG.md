# Creative review log (every rejection teaches the next prompt)

## Round 1 (2026-12-01), 4 images, all REJECTED by the owner
Why they failed:
1. One composition repeated 4 times: woman at a desk turning to the camera = stock-photo "pose".
2. Empty, generic apartment: no history, objects or personality.
3. Dated tech: the model reads "monitor + Apple" as an old iMac.
4. Flat, unflattering light; makeup-ad skin sheen.
5. Expressions: camera-aware, closed-mouth "model smile" with no story.

## Round 2 (2026-12-01), 4 concepts × 2 (≈8 credits)
Fixes applied: candid moments looking off-camera, collected prewar interior, varied wardrobe, a different scene per concept, laughter and reading.
Findings:
- BEST: Sunday Reset (91635a83): closest to the owner's reference (soft straight bangs, natural face, collected room). Morning Market (96bbcd0e) has the right warmth and laugh.
- Identity drifts heavily between generations (Evening Session produced a different woman). Text-only prompts cannot hold one face → identity lock required.
- The iMac persists even when the prompt says MacBook → next time say "laptop only, no desktop computer" or composite real screens in post.
- Hair rendering is too long/stringy in some shots → specify "shoulder-blade length, healthy, soft".
Rules added:
- Never generate the next round until the owner picks a face.
- After the pick: build a consistent identity (Soul ID or reference-image workflow) before any campaign shots.
- Never use photos of real people as identity references; the owner's references guide style only.
