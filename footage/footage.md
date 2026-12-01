# TradeQuant Futures: product footage log

Recorded 2026-12-01 from the generated site (`/home/claude/tq-media/docs`) served on localhost. These are genuine screen recordings of the real tools in headless Chromium driven by Playwright. Every number on screen was computed by the site's own JavaScript (or, for clip 08, by the workbook's own formulas). Nothing has been posted.

**Specs:** H.264 High, yuv420p, CRF 16, `-preset veryfast`, 30 fps CFR, no audio stream, faststart. Vertical clips are 1080×1920 and wide clips are 1920×1080. No text overlays.

**How they were captured:**
- **Native resolution.** The mobile layout is 390 CSS px wide, rendered natively at 2.77× into a 1080×1920 surface, so the text is sharp and not upscaled. The 16:9 clips use the desktop layout at 1280 CSS px, rendered at 1.5× into 1920×1080.
- **Frame capture.** Frames came from the Chrome DevTools screencast as JPEG q95, at about 30–60 fps during motion. They were retimed to 30 fps CFR from their real timestamps. Playwright's `record_video` was tested and not used because it encodes VP8 at about 1 Mbps, which is too soft for ads.
- **Motion.** Scrolling is eased with a cubic in/out curve and the scrollbar is hidden. Typing runs at about 120–200 ms per key.
- **Tap indicator.** A subtle gold tap ripple (no text) shows where each tap lands. It is part of the footage and cannot be removed in the edit.
- **Blocked requests.** Requests to anything other than localhost (GTM/analytics) were blocked during recording.

**Post:**
- Start and end were trimmed to the action.
- Smooth 0.3–0.4 s crossfades were added where the site swaps values instantly (planner results) and on the page navigation (clip 05).
- One speed ramp (1.6×) is on the first scroll of 04 (16:9).
- Motion blur was not added. Frame blending ghosted the text during value changes, and the high capture rate already makes the scrolls smooth.

| # | File | Duration | What it shows | Best 3-second hook |
|---|------|----------|---------------|--------------------|
| 01 | `tq_01_eval-planner_mff-builder-50k_9x16.mp4` | 16.3 s | Evaluation Planner: hero → preset select **My Funded Futures: Builder 50K** (verified-rules note appears) → stop 20→**16**, win rate 45→**47** → tap Build my plan → results crossfade **5→6 MNQ, 86%→90% simulated pass** → scroll into the written plan | **10.5–13.5 s**: Build tap and results morph |
| 01 | `tq_01_eval-planner_mff-builder-50k_16x9.mp4` | 16.5 s | Same flow in the desktop layout (form left, results card right), ending on the updated results card (6 MNQ, 90%) | **12.8–15.8 s**: scroll up reveals the finished plan |
| 02 | `tq_02_position-size_mnq-nq-zero-contracts_9x16.mp4` | 10.8 s | Position Size Calculator: 5 MNQ → switch to **NQ** → **0 NQ** with "budget does not cover one NQ" warning → stop 20→**10** → **1 NQ** | **4.2–7.2 s**: 0 NQ and the red warning |
| 03 | `tq_03_drawdown-calculator_trailing-floor_9x16.mp4` | 10.2 s | Trailing Drawdown Calculator: high-water mark 51,200 → 51,800 (floor 49,200→**49,800**) → 52,800 (floor locks at **$50,000**, "trail stopped at peak $52,000") → scroll to full results | **5.3–8.3 s**: floor locks at $50,000 |
| 04 | `tq_04_account-stacking_hedging-warning_9x16.mp4` | 12.7 s | Account Stacking Planner: **+ Add accounts** twice → row 4 MFF MNQ set **Long** → row 5 Lucid **NQ Short** → scroll to results: red **cross-account hedging** warning, total risk $3,900 over a $3,000 limit | **9.7–12.7 s**: hedging warning lands |
| 04 | `tq_04_account-stacking_hedging-warning_16x9.mp4` | 14.4 s | Same in the desktop layout. The results card sits alongside, so you see the totals update live as rows change | **11.2–14.2 s**: hedging warning in the results card |
| 05 | `tq_05_prop-firm-intel_compare-sort-firm-page_9x16.mp4` | 13.1 s | Compare page hero → Firm policies table → horizontal swipe through the columns → sort **Automation** (Allowed firms rise to the top) → tap **My Funded Futures** → crossfade into the firm page ("At a glance") | **6.4–9.4 s**: sort, then open the firm page |
| 05 | `tq_05_prop-firm-intel_compare-sort-firm-page_16x9.mp4` | 13.0 s | Desktop: sort Firm policies by Automation → scroll to **50K evaluation plans** → sort **Eval price** (Topstep $49/mo first) → open My Funded Futures → firm page | **6.2–9.2 s**: price sort, then open the firm page |
| 06 | `tq_06_products_hybrid-toolkit-buy_9x16.mp4` | 7.7 s | Products page: Risk Kit → **Hybrid Method Toolkit** ($97, TRADE/REDUCE/LOCK copy, Includes list) → tap ripple on **Get the toolkit, $97** (not clicked) | **4.6–7.6 s**: buy button |
| 07 | `tq_07_homepage_hero-scroll_9x16.mp4` | 8.1 s | Homepage hero: "Every account has its own rules. Your plan should too." → slow scroll to the live strategy-replay chart (the site's own MP4, which plays at its native 10 fps) | **0.0–3.0 s**: headline and CTAs |
| 08 | `tq_08_hybrid-toolkit_daily-plan-pan_9x16.mp4` | 12.0 s | Hybrid Method Toolkit **Daily Plan** tab rendered by LibreOffice: a smooth left-to-right crop pan (no zoom) across 7 accounts with **TRADE / REDUCE / LOCK** status, contracts, risk, daily stop, profit cap and reason | **4.0–7.0 s**: the STATUS column passes through the frame |

## Notes and caveats for the edit
- **Clip 08 uses demo inputs.** The shipped workbook has one example account, which shows only a TRADE row. I entered 7 demo accounts (firm = "Demo", based on the 4 test scenarios in `model.py` plus 3 more) in **Account Profiles inputs only**, in a render copy. Every Daily Plan value was computed by the workbook's formulas in LibreOffice. For the render only, column widths were nudged to stop header wrapping caused by LibreOffice's font substitution. The product file itself was not modified. Script: `_work/make_dp_demo.py`. Render: `_work/daily_plan_demo_render.pdf` and `_work/daily_plan_strip.png`.
- **Simulated numbers on screen.** Clip 01 shows a "simulated pass probability" of 90%, based on an *assumed* 47% win rate at 2:1. The tool itself states this is an assumed edge of +0.41R per trade. Any ad using this clip should keep the "simulated, not a guarantee" framing. I deliberately avoided a 52% input, which showed 98%.
- **Firm names on screen.** Firm names (MFF, Lucid, Topstep, etc.) appear on screen as the site displays them, so check affiliate and trademark wording in the captions.
- **Light/dark cut in clip 05.** The light-to-dark cut in clip 05 is the real page navigation, softened with a 0.3 s crossfade.
- **Contact sheets.** There is one row of 4 frames per clip in `_work/sheets/`. All were reviewed: no blank frames, cut-off UI or debug artifacts. An automated scan at 4 fps found no uniform frames.
- **Re-recording.** Serve the site with `cd /home/claude/tq-media/docs && python3 -m http.server 8765`, then run `python3 _work/clips.py eval_planner eval_planner:wide position_size drawdown stacking stacking:wide compare compare:wide products home`. Encoding settings are in `_work/post.py` and `_work/harness.py`.
