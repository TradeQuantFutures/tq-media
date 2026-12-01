# TradeQuant Futures: Script, Story & Ad Library (v1, 2026-12-01)

Production-ready scripts for www.tradequantfutures.com. **Nothing here has been posted.** Every script is 9:16 (1080×1920) unless noted.

Contents: house rules → shared prompt blocks → real footage index → 20 scripts (4 A, 4 B, 5 C, 5 D, 2 E) → 30 headlines → 10 static photo ads → the 5 strongest scripts.

---

## 0. House rules (read before producing anything)

**Truth and compliance**
- Only these facts may be stated as facts:
  - A typical $50K evaluation has about **$2,000** of drawdown (always "typical" or "example", plus "verify your firm").
  - **4 MNQ with a 20-point stop is about $170 a loss with fees.** That's $160 of points plus about $2.50 a contract round trip, checked in Python on 2026-12-01. **11 losses fit ($1,870). The 12th fails ($2,040).**
  - Trailing floors rise with new highs.
  - Hedging across firms is banned at every firm we researched.
- Everything else is labelled **example**, **hypothetical** or **simulated**.
- **Clip 01 shows a *simulated* 90% pass rate at an *assumed* 47% win rate.** Any frame of clip 01 that shows it must carry the tag `SIMULATED EXAMPLE · NOT A GUARANTEE` (the overlays.py `tag=` argument).
- Never use:
  - guarantees, income claims, pass or payout claims;
  - fake testimonials or invented credentials;
  - the private business experiment;
  - the Account Intelligence Engine as available;
  - women-only slogans;
  - P&L, cash or cars.
- Every product ad ends with "Educational tool, not financial advice." Every AI shot of Alexa needs the platform AI label (`isAiGenerated: true`). That label is a toggle, not a caption line.
- **$499 build:** say "10 December slots" only if that is still the real count on the day. Otherwise say the real number **[VERIFY count on posting day]**.
- **RULES keyword:** the free Pre-Flight Checklist must exist on Stan before any RULES CTA goes live **[VERIFY]**.

**Comment keywords** (Stan AutoDM; one CTA per piece):

| Keyword | Sends the viewer to |
|---|---|
| `PLAN` | Free Evaluation Planner (`/tools/eval-planner.html`), then the $37 Risk Kit |
| `TOOLKIT` | $97 Hybrid Method Toolkit |
| `RULES` | Free Pre-Flight Checklist + `/intel/compare.html` |
| `BUILD` | $499 custom NinjaTrader 8 build |

**Type system calls** use `studio/type/` (see type_system.md):
- `HL-ED`: headline_lockup, editorial (top-left).
- `HL-LO`: headline_lockup, lower third.
- `HL-ST`: headline_lockup, centred statement.
- `CAP`: captions.py kinetic captions.
- `NUM`: number_reveal.
- `END`: end_card.
- Product-footage treatments: `WIN-TOP` / `WIN-LOW` (the window) and `FOCUS` (focus pull).
- **Never set type directly on UI footage.**

**Safe zones:** headlines between y 250 and 1480. Nothing important in the bottom 22% or the right 120 px.

---

## 1. Shared Higgsfield prompt blocks (paste verbatim)

Every generated shot = `{ALEXA}` (if she's in it) + the shot prompt + `{GRADE}` + `{NEG}`. Generate stills with the approved Alexa Soul ID / character reference, then animate them image-to-video with the camera move stated. Generate at 9:16 unless noted. **Never generate screens with legible UI. Real screens are composited or cut in from footage/.**

```
{ALEXA} = Alexa Laurent (use approved character reference only), a late-20s woman with
champagne-bronde soft layered collarbone-length hair and light wispy straight bangs, natural
skin-first makeup, soft brown brows, rosy lips, small gold hoop earrings, a thin gold watch on her
left wrist. Calm, precise, warm expression; composed posture. Same face in every frame.

{GRADE} = shot to look like 35mm motion picture film, shallow depth of field, subtle fine film grain,
warm neutral grade with creamy highlights and soft espresso shadows, palette of warm ivory,
champagne, butter yellow, espresso and a single cherry-red accent, understated luxury, Monocle
editorial restraint, realistic skin texture, natural motion.

{NEG} = no text, no letters, no numbers, no logos, no brand names, no watermarks, no legible screens,
no charts with numbers, no cash, no sports cars, no neon, no RGB light, no ring-light glare, no heavy
makeup, no cleavage-led framing, no extra fingers, no distorted hands, no resemblance to any real
person or celebrity.
```

**Wardrobe codes** (from the Alexa guide):
- **W1** Butter-yellow cashmere crewneck, ivory wide-leg trousers.
- **W2** Ivory silk blouse, espresso trousers.
- **W3** Powder-blue Oxford shirt, sleeves rolled, deep-olive trench.
- **W4** Burgundy fine-knit cardigan over a white tee.
- **W5** Champagne knit, soft blush slip skirt.
- **W6** Charcoal tailored blazer over ivory.

**Settings**
- **S-APT** Parisian apartment: herringbone floor, tall windows, linen curtains, gilded mirror.
- **S-DESK** Antique walnut writing desk: brass lamp, ledger, cream notebook with a cherry-red ribbon, porcelain tea.
- **S-WS** Trading workstation: two monitors showing soft abstract blurred light only, warm desk lamp.
- **S-CAFE** Café terrace: marble table, café crème, folded newspaper.
- **S-LIB** Old library: green banker's lamp, rolling brass ladder.
- **S-TRAIN** Train window or hotel desk.

**Negative-space rule:** every generated shot states where the headline will go, and that zone must be calm, low-detail and evenly lit. Names: `NS-TOP40` (top 40% clear), `NS-LEFT45`, `NS-CENTRE`, `NS-LOW35`.

---

## 2. Real product footage index (`/home/claude/tq-hq/footage/`)

| Clip | File (9:16 unless noted) | Best hook window | Use for |
|---|---|---|---|
| **F01** | `tq_01_eval-planner_mff-builder-50k_9x16.mp4` (16.3 s) | 10.5–13.5 s: Build tap → results morph | Planner. **SIMULATED tag mandatory** |
| F01w | `tq_01_..._16x9.mp4` | 12.8–15.8 s | YouTube / web |
| **F02** | `tq_02_position-size_mnq-nq-zero-contracts_9x16.mp4` (10.8 s) | 4.2–7.2 s: **0 NQ** + red warning | Sizing, "the answer is zero" |
| **F03** | `tq_03_drawdown-calculator_trailing-floor_9x16.mp4` (10.2 s) | 5.3–8.3 s: floor locks at **$50,000** | Trailing drawdown |
| **F04** | `tq_04_account-stacking_hedging-warning_9x16.mp4` (12.7 s) | 9.7–12.7 s: red **cross-account hedging** warning | Hedging, multi-account risk |
| **F05** | `tq_05_prop-firm-intel_compare-sort-firm-page_9x16.mp4` (13.1 s) | 6.4–9.4 s: sort → open firm page | Rules, RULES CTA |
| **F06** | `tq_06_products_hybrid-toolkit-buy_9x16.mp4` (7.7 s) | 4.6–7.6 s: "Get the toolkit, $97" | Offer frame |
| **F07** | `tq_07_homepage_hero-scroll_9x16.mp4` (8.1 s) | 0–3 s: "Every account has its own rules." | Brand / URL proof |
| **F08** | `tq_08_hybrid-toolkit_daily-plan-pan_9x16.mp4` (12 s) | 4–7 s: STATUS column (TRADE/REDUCE/LOCK) | Toolkit. Tag `EXAMPLE DATA` |

**Footage still needed** (flagged in the scripts that want it):
- **F09**: Risk Kit workbook, losing-streak table scroll.
- **F10**: NinjaTrader 8 Sim101/playback, the strategy disabling at its daily loss limit.
- **F11**: NT8 strategy parameter panel.

Until these exist, the scripts use the fallback shown.

---

## 3. FORMAT A: Cinematic founder ads (15–30 s)

### A1 · "Before the Open" · Founder's Notes · 24 s · CTA PLAN
- **Objective:** top-of-funnel brand film that converts to the free Planner (the owner's concept, tightened).
- **Audience:** every futures trader about to buy or restart a 50K evaluation.
- **Hook, 0–2 s:**
  - **Visual:** a hand pulls linen curtains open and gold light floods an ivory room (slow push-in).
  - **Line (on screen):** `BEFORE THE OPEN`. The VO starts at 1.2 s.

| # | Time | Shot / camera | Action | VO | On-screen (type call) |
|---|---|---|---|---|---|
| 1 | 0.0–2.0 | AI · 35mm · slow push-in | Curtains open, dust in light | — | `BEFORE THE OPEN` (HL-ST, small, no kicker) |
| 2 | 2.0–4.5 | AI · 85mm macro · rack focus cup→laptop | Tea pours; laptop lid opens behind | "Before I look at a chart…" | — |
| 3 | 4.5–10.0 | **F01 10.5–16.0 s**, WIN-LOW | Build tap → 6 MNQ / results | "…I check what my drawdown can actually support." | `SIZE FOR THE *floor*.` (HL-ED above window) + tag `SIMULATED EXAMPLE · NOT A GUARANTEE` |
| 4 | 10.0–14.5 | AI · 50mm · locked-off, to camera | Alexa takes off her glasses, speaks | "Your account size is a label. Your drawdown is the account." | CAP (kinetic captions) |
| 5 | 14.5–19.0 | **F08 4.0–8.5 s**, WIN-TOP | STATUS column passes | "Then one word per account: trade, reduce or lock." | `TRADE. REDUCE. *lock*.` (HL-LO) + tag `EXAMPLE DATA` |
| 6 | 19.0–24.0 | F07 0–5 s, FOCUS | Homepage racks to soft | "Comment PLAN. I'll send you the free planner." | END: `PLAN.` "for the free Evaluation Planner" |

- **Music & sound:** sparse felt piano, 72 BPM, with a soft sub pulse entering at shot 3 and resolving on the end card. Foley: curtain swish, porcelain clink, laptop hinge. Duck the music −8 dB under the VO.
- **CTA:** comment `PLAN` · tradequantfutures.com/tools/eval-planner.html
- **Real footage:** F01 (simulated tag), F08, F07.
- **Higgsfield prompts:**
  - S1: `A woman's hand with a thin gold watch pulls tall linen curtains open in a Parisian apartment with herringbone floors; warm golden morning light floods across an ivory plaster wall; dust motes float in the light. Camera: slow push-in, 35mm, eye level. The CENTRE of the frame is a calm, evenly lit ivory wall (NS-CENTRE) for a headline. 9:16. {GRADE} {NEG}`
  - S2: `Macro close-up, 85mm: tea pours from a porcelain teapot into a white porcelain cup on an antique walnut writing desk beside a cream notebook with a cherry-red ribbon; behind, out of focus, a silver laptop lid opens. Camera: rack focus from the cup to the laptop. Soft north-window daylight. 9:16. {GRADE} {NEG}`
  - S4: `{ALEXA} Wardrobe W2 (ivory silk blouse, espresso trousers), tortoiseshell reading glasses in her hand. Setting S-DESK, seated, medium close-up, looking into the lens, speaking calmly and warmly. Camera: locked-off, 50mm, f/2, eye level. Soft north-window daylight from frame left; the LOWER 35% of the frame is the desk surface and soft shadow (NS-LOW35) for captions. 9:16. {GRADE} {NEG}`

### A2 · "What We Will Never Sell You" · Founder's Notes · 20 s · CTA RULES
- **Objective:** a trust ad. It differentiates the brand from hype prop marketing and warms people up for every product.
- **Audience:** sceptical traders who have seen payout screenshots and "guaranteed pass" ads.
- **Hook, 0–2 s:**
  - **Visual:** Alexa slides a thick stack of glossy "PASS GUARANTEED"-style flyers (blank, no legible text) into a wastepaper basket without looking. Low angle.
  - **Line:** `WHAT WE WILL NEVER SELL YOU`.

| # | Time | Shot / camera | Action | VO | On-screen |
|---|---|---|---|---|---|
| 1 | 0–2.5 | AI · low angle 28mm · slow dolly-in | Flyers into the basket | — | `WHAT WE WILL NEVER *sell* YOU.` (HL-ED) |
| 2 | 2.5–5.5 | AI · 50mm · handheld drift | Alexa at the desk, a half-smile | "No signals. No guaranteed passes. No payout screenshots." | Three lines appear in sync: `NO SIGNALS.` / `NO GUARANTEED PASSES.` / `NO PAYOUT SCREENSHOTS.` (HL-LO, word stagger) |
| 3 | 5.5–11.0 | **F05 6.4–11.9 s**, WIN-TOP | Compare sort → firm page | "Just the rules, the math and the systems. Sourced, and dated." | `JUST RULES, MATH AND *systems*.` (HL-LO) + tag `SOURCE-LINKED · VERIFY WITH YOUR FIRM` |
| 4 | 11.0–15.0 | AI · 85mm · slow push | Alexa closes the rulebook | "If anyone promises you a pass, ask what they're selling." | CAP |
| 5 | 15.0–20.0 | F05 tail, FOCUS | Firm page goes soft | "Comment RULES for the pre-flight checklist." | END `RULES.` "for the free Pre-Flight Checklist" |

- **Music & sound:** a low cello drone with a single kick on each "No…" line, which works like a gavel. Room tone.
- **CTA:** comment `RULES` · tradequantfutures.com/intel/compare.html **[VERIFY: checklist live]**
- **Real footage:** F05.
- **Higgsfield prompts:**
  - S1: `Low-angle shot, 28mm, of a polished antique walnut desk edge and a woven brass wastepaper basket; a woman's hand with a thin gold watch slides a stack of glossy blank brochures (no text, no images) into the basket. The TOP 40% of the frame is a calm warm-ivory wall in soft light (NS-TOP40). Camera: slow dolly-in. 9:16. {GRADE} {NEG}`
  - S2: `{ALEXA} Wardrobe W6 (charcoal tailored blazer over ivory). Setting S-DESK, seated slightly angled, a subtle knowing half-smile, eyes to lens. Camera: gentle handheld drift, 50mm, f/2. Warm tungsten desk lamp plus cool window fill. The LOWER 35% is dark walnut desk (NS-LOW35). 9:16. {GRADE} {NEG}`
  - S4: `{ALEXA} Wardrobe W6. Close-up, 85mm, she closes a leather-bound book with both hands and looks up to camera. Camera: slow push-in. Brass lamp glow, espresso shadows; the LOWER 35% is soft shadow (NS-LOW35). 9:16. {GRADE} {NEG}`

### A3 · "A Lockout Is a Line of Code" · Building Better Systems · 26 s · CTA BUILD
- **Objective:** sell the $499 custom NT8 build to traders who already have rules but break them.
- **Audience:** NT8 users and discretionary traders with written rules. Many own several "bots".
- **Hook, 0–2 s:**
  - **Visual:** extreme close-up of a finger hovering over a mouse at 9:31. A second hand (Alexa's, gold watch) calmly lifts it away.
  - **Line:** `WILLPOWER IS A FEELING.`

| # | Time | Shot / camera | Action | VO | On-screen |
|---|---|---|---|---|---|
| 1 | 0–2.5 | AI · 85mm macro · locked | Hand lifted off the mouse | — | `WILLPOWER IS A *feeling*.` (HL-ST) |
| 2 | 2.5–5.0 | AI · 35mm · slow lateral track | Alexa writes in the notebook: four short ruled lines (illegible) | "A lockout is a line of code." | `A LOCKOUT IS A LINE OF CODE.` (HL-ST, replaces line 1) |
| 3 | 5.0–9.0 | AI · 50mm · push-in | Notebook page close: four ruled items, pen ticks each | "Your max loss. Your daily stop. Your max trades. Your session." | Mono labels pop beside each tick: `MAX LOSS` `DAILY STOP` `MAX TRADES` `SESSION` (kicker style) |
| 4 | 9.0–15.0 | **F10 needed** (NT8 playback: strategy disables at the daily limit). **Fallback:** F04 9.7–12.7 s WIN-TOP, then F07 | Real software | "We code your rules into a NinjaTrader 8 strategy, and test them in sim and playback before delivery." | `TESTED IN SIM + *playback*.` (HL-LO) |
| 5 | 15.0–20.0 | AI · 50mm · handheld | Alexa to camera | "Your rules. Your edge. We just make them non-negotiable." | CAP |
| 6 | 20.0–26.0 | F06 0–3 s, FOCUS → END | — | "Comment BUILD. Ten December slots." **[VERIFY real count]** | END `BUILD.` price line `CUSTOM NT8 BUILD · $499 · NT8 DESKTOP ONLY` |

- **Music & sound:** a dark minimal synth pulse at 90 BPM, with one percussive hit on "line of code" and a clean stop at 20 s (silence under the end card for 0.3 s, then a soft pad).
- **CTA:** comment `BUILD` · stan.store/tradequantfutures/p/custom-ninjatrader-8-strategy-build. Small line: "We build and test your rules; we don't promise trading results."
- **Real footage:** F10/F11 (to record); fallback F04 + F06.
- **Higgsfield prompts:**
  - S1: `Extreme close-up, 85mm macro: a hand hovers tensely over a matte black computer mouse on a walnut desk; a second, calm hand with a thin gold watch gently lifts it away by the wrist. Warm desk-lamp light, deep espresso shadows. The TOP 45% is dark, smooth, empty shadow (NS-TOP40). Camera: locked-off. 9:16. {GRADE} {NEG}`
  - S2: `{ALEXA} Wardrobe W6. Setting S-WS at dusk: two monitors glow with soft abstract blurred light, nothing legible. She writes in a cream notebook with a cherry-red ribbon. Camera: slow lateral track left-to-right, 35mm. Blue-hour window behind, warm brass lamp on her face. The CENTRE-TOP is a dark smooth wall (NS-CENTRE). 9:16. {GRADE} {NEG}`
  - S3: `Overhead close-up, 50mm: a fountain pen ticks four short handwritten lines in a cream notebook (handwriting illegible, abstract strokes). Camera: slow push-in. Warm lamp light. The RIGHT 40% of the page is blank cream paper for labels. 9:16. {GRADE} {NEG}`
  - S5: `{ALEXA} Wardrobe W6, setting S-WS, medium close-up, speaking to lens with quiet confidence. Camera: subtle handheld, 50mm, f/2. The LOWER 35% is dark desk (NS-LOW35). 9:16. {GRADE} {NEG}`

### A4 · "Different Accounts. Different Rules." · Inside TradeQuant · 28 s · CTA TOOLKIT
- **Objective:** launch film for the $97 Hybrid Method Toolkit.
- **Audience:** traders running two or more prop accounts in different phases.
- **Hook, 0–2 s:**
  - **Visual:** overhead on marble, five porcelain cups in a row; the camera slides left and each cup carries a paper tag: EVAL / FUNDED / PAYOUT / FUNDED / EVAL (tags added in post).
  - **Line:** `FIVE ACCOUNTS.`

| # | Time | Shot / camera | Action | VO | On-screen |
|---|---|---|---|---|---|
| 1 | 0–2.0 | AI · overhead 50mm · slide left | Five cups | — | `FIVE ACCOUNTS.` (HL-ED) |
| 2 | 2.0–4.0 | AI · same, tags drop in (post) | Paper tags | — | `FIVE *phases*.` (HL-ED, replaces) |
| 3 | 4.0–12.0 | **F08 0–8 s**, WIN-TOP | Daily Plan pan: STATUS column | "Every account gets its own plan, set by its phase. One call each morning." | `ONE MORNING *plan*.` (HL-LO) + tag `EXAMPLE DATA` |
| 4 | 12.0–16.0 | **F04 9.7–12.7 s**, WIN-TOP | Hedging warning lands | "And it flags what you can't see in your head, like total risk across accounts." | `TOTAL RISK. *one* SCREEN.` (HL-LO) |
| 5 | 16.0–21.0 | AI · 50mm · slow push | Alexa to camera with tea | "If you run more than one account, stop doing this in your head." | CAP |
| 6 | 21.0–24.0 | **F06 4.6–7.6 s**, WIN-TOP | Buy button | "Five tools, one file, ninety-seven dollars, one time." | `$97 · ONE TIME · NO SUBSCRIPTION` (NUM-style mono line) |
| 7 | 24.0–28.0 | END | — | "Comment TOOLKIT." | END `TOOLKIT.` "for the Hybrid Method Toolkit" |

- **Music & sound:** chic minimal house at 104 BPM; a porcelain "tink" on each tag drop; a cut to half-time under the to-camera line.
- **CTA:** comment `TOOLKIT` · stan.store/tradequantfutures/p/tradequant-hybrid-method-toolkit
- **Real footage:** F08, F04, F06. **Note:** F04 shows the Account Stacking Planner, a free tool. In VO, say "TradeQuant also flags…" if the Toolkit's portfolio view isn't the clip shown; never imply the free tool is inside the $97 file **[VERIFY wording vs Toolkit contents]**.
- **Higgsfield prompts:**
  - S1/S2: `Overhead flat-lay, 50mm, on warm white Carrara marble: five identical white porcelain cups of tea on saucers in a straight row, each with a small blank cream paper tag on a string; a cream notebook with a cherry-red ribbon at the edge. The TOP 40% is clean empty marble (NS-TOP40). Camera: slow slide left. Soft even morning daylight. 9:16. {GRADE} {NEG}`
  - S5: `{ALEXA} Wardrobe W1 (butter-yellow cashmere crewneck, ivory trousers), holding a porcelain teacup. Setting S-APT by a tall window, medium close-up, speaking to lens, light amused smile. Camera: slow push-in, 50mm, f/2. Golden-hour light through sheer curtains; the LOWER 35% is a soft out-of-focus room (NS-LOW35). 9:16. {GRADE} {NEG}`

---

## 4. FORMAT B: Natural to-camera (10–30 s)

*Shoot style:* handheld iPhone feel, eye level, AI-generated Alexa with lip sync (or the owner's own VO over hands-and-notebook B-roll). Captions run throughout via `captions.py` (CAP). Real word timings come from Whisper JSON → `--words`.

### B1 · "Your $50K Account Is Not What You Think It Is" · Alexa Explains · 22 s · CTA PLAN
- **Objective:** the #1-scored hook in strategy.md; drive Planner opt-ins.
- **Audience:** new and mid-level eval buyers.
- **Hook, 0–2 s:**
  - **Visual:** Alexa holds up a café receipt reading "$50,000" (the number is added in post with NUM). She folds it to "$2,000".
  - **Line (VO + on screen):** "Your fifty-K account is not what you think it is."

| # | Time | Shot | Action | VO | On-screen |
|---|---|---|---|---|---|
| 1 | 0–2.0 | AI · 50mm handheld | Holds up a paper slip | "Your fifty-K account is not what you think it is." | `YOUR $50K ACCOUNT IS NOT WHAT YOU *think* IT IS.` (HL-ED) |
| 2 | 2.0–7.5 | F03 2.5–8.0 s, FOCUS + **NUM** `$50,000 → $2,000` | Number counts down | "On a typical fifty-K evaluation, the money you can actually lose is about two thousand." | NUM, label `A TYPICAL $50K EVALUATION`, sub "is the money you can actually lose.", note `EXAMPLE · VERIFY YOUR FIRM` |
| 3 | 7.5–13.0 | AI · to camera | Taps the table | "That's the account. So size for two thousand, not fifty." | CAP |
| 4 | 13.0–18.0 | **F01 10.5–15.5 s**, WIN-LOW | Planner results | "The free planner does that math with your firm's rules." | `SIZE FOR THE *floor*.` (HL-ED) + tag `SIMULATED EXAMPLE · NOT A GUARANTEE` |
| 5 | 18.0–22.0 | END | — | "Comment PLAN." | END `PLAN.` |

- **Music & sound:** a light lo-fi beat at 85 BPM, low under the VO; a tick-tick sound while the number counts.
- **CTA:** `PLAN` · /tools/eval-planner.html
- **Real footage:** F03, F01.
- **Higgsfield prompt:**
  - S1/S3: `{ALEXA} Wardrobe W3 (powder-blue Oxford shirt, sleeves rolled), tortoiseshell reading glasses. Setting S-CAFE, seated at a marble table with a café crème, holding up a small blank paper slip to camera, then speaking with a teasing smile. Camera: handheld iPhone-style, 50mm equivalent, eye level. Soft overcast daylight. The TOP 40% is a softly blurred butter-yellow café wall (NS-TOP40). 9:16. {GRADE} {NEG}`

### B2 · "The Twelfth Loss" · Alexa Explains · 20 s · CTA PLAN
- **Objective:** make the losing-streak math unforgettable; bridge to the $37 Risk Kit.
- **Audience:** traders who size by feel.
- **Hook, 0–2 s:**
  - **Visual:** Alexa lines up 12 sugar cubes on a saucer and flicks the twelfth off the edge.
  - **Line:** "Eleven losses fit. The twelfth doesn't."

| # | Time | Shot | Action | VO | On-screen |
|---|---|---|---|---|---|
| 1 | 0–2.0 | AI · 85mm overhead | Twelfth cube falls | "Eleven losses fit. The twelfth doesn't." | `ELEVEN FIT. THE *twelfth* DOESN'T.` (HL-ST) |
| 2 | 2.0–8.0 | AI · to camera | Counts on fingers | "Four MNQ, a twenty-point stop: about a hundred and seventy dollars a loss with fees. Eleven of those is eighteen-seventy." | CAP (numbers auto-switch to mono) |
| 3 | 8.0–12.0 | NUM over F02 FOCUS: `$1,870 → $2,040` | Count past the line | "The twelfth takes you to two-oh-four-oh. Past a typical two-thousand drawdown." | NUM label `12 × ~$170`, sub "and the evaluation is over.", note `EXAMPLE · 4 MNQ · 20-PT STOP · FEES INCL.` |
| 4 | 12.0–16.0 | **F02 4.2–8.2 s**, WIN-TOP | 0 NQ warning | "Before you size, count your streak." | `COUNT THE *streak*.` (HL-LO) |
| 5 | 16.0–20.0 | END | — | "Comment PLAN." | END `PLAN.` price line `FULL STREAK MATH · $37 RISK KIT` |

- **Music & sound:** a pizzicato loop; each cube "tink" in sync with the counted fingers; a low thud on the twelfth.
- **CTA:** `PLAN` (the AutoDM sends the Planner, then the Risk Kit).
- **Real footage:** F02. Add F09 (Risk Kit streak table) at 12–16 s once it is recorded.
- **Higgsfield prompts:**
  - S1: `Overhead macro, 85mm: a woman's fingers with a thin gold watch line up twelve white sugar cubes along the rim of a porcelain saucer on marble, then flick the last cube off the edge. The TOP 40% is clean marble (NS-TOP40). Camera: locked-off. 9:16. {GRADE} {NEG}`
  - S2: `{ALEXA} Wardrobe W1. Setting S-DESK, medium close-up, counting on her fingers while explaining, expressive but composed. Camera: handheld, 50mm. Window daylight. NS-LOW35. 9:16. {GRADE} {NEG}`

### B3 · "The Floor Only Moves Up" · Alexa Explains · 18 s · CTA PLAN
- **Objective:** explain trailing drawdown with an everyday object (the croissant principle).
- **Audience:** first-time eval buyers.
- **Hook, 0–2 s:**
  - **Visual:** Alexa slides a gold ribbon up the side of a stack of books, one book at a time.
  - **Line:** "Your floor follows you up. It never follows you down."

| # | Time | Shot | Action | VO | On-screen |
|---|---|---|---|---|---|
| 1 | 0–2.0 | AI · 50mm | Ribbon slides up the stack | "Your floor follows you up. It never follows you down." | `THE FLOOR ONLY MOVES *up*.` (HL-ED) |
| 2 | 2.0–9.0 | **F03 2.5–9.5 s**, WIN-LOW | HWM rises; floor locks at $50,000 | "On a trailing drawdown, every new high lifts your max-loss line. On many plans it stops trailing once it reaches your starting balance." | `NEW HIGH → NEW *floor*.` (HL-ED) + tag `EXAMPLE · VERIFY YOUR FIRM'S LOCK LEVEL` |
| 3 | 9.0–14.0 | AI · to camera | Removes a book; the ribbon stays | "So a winning week can leave you with *less* room than you started with. Know where your floor is today." | CAP |
| 4 | 14.0–18.0 | END | — | "Comment PLAN." | END `PLAN.` |

- **Music & sound:** a rising harp gliss on each new high, then a dull "lock" click when the floor freezes.
- **Real footage:** F03.
- **Compliance:** "on many plans" (lock levels vary), plus "verify your firm".
- **Higgsfield prompt:**
  - S1/S3: `{ALEXA} Wardrobe W4 (burgundy fine-knit cardigan over white tee). Setting S-LIB, standing at a reading table with a stack of six cloth-bound books (no legible titles); she slides a thin gold satin ribbon upward along the stack, then removes the top book while the ribbon stays. Camera: 50mm, slow push-in. Green banker's lamp and late-afternoon window light. NS-TOP40 over the shelves fading into warm shadow. 9:16. {GRADE} {NEG}`

### B4 · "Tell Me Your Firm" · Rulebook Q&A · 25 s · CTA RULES
- **Objective:** comment engagement (people name firms) plus RULES opt-ins; the hedging myth-bust.
- **Audience:** multi-firm traders.
- **Hook, 0–2 s:**
  - **Visual:** Alexa opens a ledger like a maître d' checking a reservation.
  - **Line:** "Long at one firm, short at another? Let's talk."

| # | Time | Shot | Action | VO | On-screen |
|---|---|---|---|---|---|
| 1 | 0–2.5 | AI · 50mm | Opens the ledger, raises an eyebrow | "Long at one firm, short at another? Let's talk." | `LONG HERE. SHORT *there*?` (HL-ED) |
| 2 | 2.5–9.5 | **F04 3.0–10.0 s**, WIN-TOP | Row 4 Long, row 5 Short, scroll | "Hedging across firms is banned at every firm we researched. It's one of the fastest ways to lose an account you already passed." | `BANNED AT EVERY FIRM WE *researched*.` (HL-LO) |
| 3 | 9.5–12.5 | **F04 9.7–12.7 s**, WIN-TOP | The red warning lands | — | (let the warning breathe; no headline) |
| 4 | 12.5–20.0 | AI · to camera | Closes the ledger | "Tell me your firm in the comments and I'll point you to the rule worth reading twice. Then check it on the firm's own site." | CAP |
| 5 | 20.0–25.0 | F05 6.4–9.4 s → END | Compare sort | "Or comment RULES for the checklist." | END `RULES.` |

- **Music & sound:** a playful jazz walking bass; a cash-register "ding" replaced by a soft gavel tap on "banned".
- **Real footage:** F04, F05.
- **Higgsfield prompt:**
  - S1/S4: `{ALEXA} Wardrobe W2. Setting S-DESK, she opens a large leather ledger like a maître d', raises one eyebrow at camera with playful scepticism, later closes it. Camera: 50mm handheld, eye level. Warm brass lamp plus window fill. NS-TOP40 plain ivory wall behind. 9:16. {GRADE} {NEG}`

---

## 5. FORMAT C: Trading-humour sketches (5–15 s)

*Tone:* Litquidity × Morning Brew. Insider jokes about rules, not about markets. Generic characters only. Never mock a named firm or real person.
- **Recurring cast:**
  - **Alexa** (the straight man).
  - **THE TRADER**, an unnamed everyperson. Alternate the casting between male and female each episode so the series reads universal.
- AI label on all generated shots.
- **CTA lives in the caption** (comment keyword); the sketch itself stays pure.

**THE TRADER prompt block** (paste for consistency within an episode):
```
{TRADER_M} = a man in his early 30s, short dark hair, light stubble, navy crewneck sweater over a
white tee, expressive face, comedic timing, sitting at a home trading desk with two monitors showing
soft abstract blurred light.
{TRADER_F} = a woman in her early 30s, dark curly shoulder-length hair, oversized grey hoodie,
expressive face, comedic timing, same home trading desk setup.
```

### C1 · "The Evaluation Sommelier" · The Quant Edit · 14 s · CTA PLAN
- **Objective:** shareable laugh about reset fees; soft Planner CTA.
- **Hook, 0–2 s:** in a candlelit restaurant, Alexa (as sommelier, white towel over her arm) presents a "bottle" to THE TRADER. **Line:** "Tonight I recommend… the Reset."

| # | Time | Shot | Action / line | On-screen |
|---|---|---|---|---|
| 1 | 0–2.5 | AI · 50mm, candlelit table | Alexa presents a bottle with a blank label: "Tonight I recommend… the Reset." | `THE EVALUATION *sommelier*` (HL-ED kicker style) |
| 2 | 2.5–6.5 | AI · close on Alexa | "Notes of revenge trading. A bold FOMC finish. Pairs beautifully with ignoring your daily stop." | CAP |
| 3 | 6.5–9.0 | AI · THE TRADER (M) | Swirls, sniffs: "…Is it the same as last month's?" | CAP |
| 4 | 9.0–11.5 | AI · Alexa deadpan | "Sir, it's the same as the last *four*." | CAP (`*four*` in serif twist) |
| 5 | 11.5–14.0 | Freeze + type | — | `SAME STRATEGY. SAME *reset*.` (HL-ST) · caption CTA |

- **Music & sound:** a restaurant string quartet (royalty-free), cork pop, a record-scratch at the freeze.
- **Caption CTA:** "Before the fifth bottle: comment PLAN for the free Evaluation Planner."
- **Higgsfield prompts:**
  - S1/S2/S4: `{ALEXA} dressed as an elegant sommelier: charcoal waistcoat over an ivory shirt, white linen towel over her forearm, presenting a dark wine bottle with a plain blank cream label. Candlelit Parisian bistro, brass and dark wood, bokeh candles. Camera: 50mm, slow push-in, eye level. Deadpan expression. NS-TOP40 dark ceiling. 9:16. {GRADE} {NEG}`
  - S3: `{TRADER_M} seated at the same candlelit bistro table in a navy sweater, swirling red wine in a glass with exaggerated seriousness, then looking up worried. Camera: 50mm, locked-off. 9:16. {GRADE} {NEG}`

### C2 · "Velvet Rope" · The Quant Edit · 12 s · CTA PLAN
- **Objective:** the verified streak math as a joke; very rewatchable.
- **Hook, 0–2 s:** a nightclub velvet rope with a bouncer holding a tally clicker. A queue of identical people in grey hoodies, each with a paper badge reading "−$170" (added in post). **Line:** `TONIGHT'S CAPACITY: $2,000.`

| # | Time | Shot | Action | On-screen |
|---|---|---|---|---|
| 1 | 0–2.0 | AI · wide 28mm | Bouncer at the rope, queue | `TONIGHT'S CAPACITY: $2,000` (HL-ED, mono numerals) |
| 2 | 2.0–7.0 | AI · fast cuts 0.5 s each | Losses walk in; clicker counts 1…11 | Big mono counter in the corner `1 … 11` (NUM, integer mode), small `−$170 EACH · 4 MNQ · 20-PT STOP` |
| 3 | 7.0–9.5 | AI · close | Loss #12 steps up. Bouncer: "Sorry. Evaluation's full." | CAP |
| 4 | 9.5–12.0 | Type | — | `ELEVEN FIT. THE *twelfth* ENDS IT.` (HL-ST) |

- **Music & sound:** muffled club bass behind a door; each clicker click is audible; the bass cuts out at #12.
- **Caption CTA:** "4 MNQ × 20-pt stop ≈ $170 a loss with fees. 11 = $1,870. 12 = $2,040. Comment PLAN to size for your own streak. (Example; verify your firm.)"
- **Higgsfield prompts:**
  - S1: `Wide shot, 28mm: a black velvet rope with brass stanchions outside an unmarked dark doorway at night; a stern bouncer in a black overcoat holds a silver tally counter; a queue of identical people in plain grey hoodies with blank cream paper badges on their chests. Warm sodium streetlight, wet pavement. The TOP 40% is a dark brick wall (NS-TOP40). Camera: locked-off. 9:16. {GRADE} {NEG}`
  - S3: `Close-up, 50mm: the same bouncer raises a palm to stop the next person in a grey hoodie, apologetic deadpan expression. 9:16. {GRADE} {NEG}`

### C3 · "Uncorrelated in Spirit" · The Quant Edit · 15 s · CTA RULES
- **Objective:** courtroom parody busting the cross-firm hedging myth.
- **Hook, 0–2 s:** a judge's gavel slams. THE TRADER (F) stands at the defence table. **Line (judge):** "Long MNQ at one firm. Short NQ at another. Same minute."

| # | Time | Shot | Action | On-screen |
|---|---|---|---|---|
| 1 | 0–2.5 | AI · 35mm courtroom | Gavel; judge reads the charge | CAP |
| 2 | 2.5–5.5 | AI · close on THE TRADER | "Your honour, they're two different strategies." | CAP |
| 3 | 5.5–7.5 | AI · judge | "Same chart." | CAP |
| 4 | 7.5–10.0 | AI · THE TRADER | "…Uncorrelated in *spirit*." | CAP (twist word) |
| 5 | 10.0–12.5 | **F04 9.7–12.2 s**, WIN-TOP | The hedging warning lands like evidence | `EXHIBIT A` (kicker) |
| 6 | 12.5–15.0 | Type | — | `HEDGING ACROSS FIRMS: BANNED AT EVERY FIRM WE *researched*.` (HL-ST) |

- **Music & sound:** a courtroom-drama string sting on the gavel, a murmuring gallery, a comic "dun-dun".
- **Caption CTA:** "Comment RULES for the pre-flight checklist. Verify your own firm's rules."
- **Higgsfield prompts:**
  - S1/S3: `Wood-panelled courtroom, a stern judge in black robes at the bench brings down a wooden gavel, reading from a blank paper sheet. Warm window light through tall windows. Camera: 35mm, slight low angle, locked-off. NS-TOP40 panelled wall. 9:16. {GRADE} {NEG}`
  - S2/S4: `{TRADER_F} wearing a slightly-too-big blazer over her hoodie, standing at a courtroom defence table, earnestly pleading with exaggerated innocence. Camera: 50mm, slow push-in. 9:16. {GRADE} {NEG}`

### C4 · "Prop Trader → English" · The Quant Edit · 13 s · CTA PLAN
- **Objective:** a subtitle-translation meme. Very high share potential [ASSESSMENT].
- **Hook, 0–2 s:** THE TRADER (M) at the desk, smiling: "Just a small position." The subtitle bar translates: `TRANSLATION: MY ENTIRE DAILY LOSS LIMIT`.

| # | Time | Line (said) | Translation subtitle (ALL CAPS, butter, mono kicker "TRANSLATION") |
|---|---|---|---|
| 1 | 0–2.5 | "Just a small position." | `MY ENTIRE DAILY LOSS LIMIT` |
| 2 | 2.5–5.0 | "I'll stop after this one." | `I WILL NOT STOP AFTER THIS ONE` |
| 3 | 5.0–7.5 | "I'm up on the week." | `ONE DAY IS DOING ALL THE WORK (HELLO, CONSISTENCY RULE)` |
| 4 | 7.5–10.0 | "I'm just watching the open." | `I HAVE ALREADY TAKEN NINE TRADES` |
| 5 | 10.0–13.0 | Alexa enters frame, sets a sticky note on his monitor bezel: three blank lines | `TRANSLATION: WRITE YOUR THREE NUMBERS BEFORE THE OPEN.` (HL-LO) |

- **Shots:** AI, one locked-off 35mm angle on THE TRADER (it reads as a real vlog), with a jump-cut between lines.
- **Type:** the spoken line in CAP; the translation in a separate ASS style (mono kicker + grotesk caps, butter) at y 1360.
- **Music & sound:** none. Room tone and a keyboard clack only (the deadpan is the joke).
- **Caption CTA:** "Your three numbers: max loss, daily stop, max trades. Comment PLAN and the free planner finds them."
- **Higgsfield prompts:**
  - S1–S4: `{TRADER_M} at a home trading desk, talking to the camera like a vlog, overconfident smile, coffee mug, two monitors with soft abstract blurred light behind. Camera: locked-off, 35mm, eye level, slightly wide. Natural window light. NS-LOW35 desk surface. 9:16. {GRADE} {NEG}`
  - S5: `{ALEXA} Wardrobe W3, entering frame from the right behind the seated trader, pressing a small blank yellow sticky note onto the monitor bezel, deadpan glance to camera. Same desk and framing. 9:16. {GRADE} {NEG}`

### C5 · "It Follows (Your High-Water Mark)" · The Quant Edit · 10 s · CTA PLAN
- **Objective:** a horror-trailer parody of the trailing drawdown; a 10-second loop.
- **Hook, 0–2 s:** a dark hallway. THE TRADER (F) climbs a staircase; a long shadow on the wall climbs one step behind her. **Line (title card):** `IT ONLY MOVES UP.`

| # | Time | Shot | Action | On-screen |
|---|---|---|---|---|
| 1 | 0–2.0 | AI · 28mm low angle | Stairs; the shadow follows | `IT ONLY MOVES *up*.` (HL-ST) |
| 2 | 2.0–4.5 | AI · close | She stops on a landing and looks back; the shadow stops one step below | CAP: "New high." |
| 3 | 4.5–7.0 | AI · close | She steps DOWN; the shadow doesn't move. It waits. | CAP: "It doesn't follow you down." |
| 4 | 7.0–10.0 | **F03 5.3–8.3 s**, FOCUS → type | Floor locks at $50,000 | `THE TRAILING *floor*. NOW IN YOUR ACCOUNT.` (HL-ST) + tag `EXAMPLE` |

- **Music & sound:** a horror drone, heartbeat, a creaking stair. Silence on "It doesn't follow you down", then a sting.
- **Caption CTA:** "Know where your floor is before the open. Comment PLAN (free Evaluation Planner + drawdown calculator)."
- **Higgsfield prompts:**
  - S1: `Dim moody old-house staircase at night, a woman in an oversized grey hoodie (dark curly hair) climbs slowly; a long dark shadow on the plaster wall climbs one step behind her, independent of her body. Single warm sconce light. Camera: low angle 28mm, slow tilt up. NS-CENTRE dark wall above. 9:16. {GRADE} {NEG}`
  - S2/S3: `Same staircase, close-up, the woman in the grey hoodie looks back over her shoulder at the shadow, then cautiously steps down one stair while the shadow stays still on the wall. Horror-film suspense, warm sconce light. Camera: 50mm, locked-off. 9:16. {GRADE} {NEG}`

---

## 6. FORMAT D: Product conversion ads (real footage, 15–45 s)

*Structure (Hormozi, honest):* problem → cost → mechanism (real UI) → what you get → price → one CTA. **The real UI is the hero. Type sits beside it (WIN-TOP / WIN-LOW) or over a focus-pulled plate, never on top of UI text.** Example data is always tagged.

### D1 · "Thirty Seconds Before You Buy" · Free Evaluation Planner · 30 s · CTA PLAN
- **Objective:** Planner opt-ins (the lead magnet that feeds every paid product).
- **Audience:** anyone about to buy an evaluation this week.
- **Hook, 0–2 s:**
  - **Visual:** F01's preset dropdown snapping to a firm plan.
  - **Line:** `BEFORE YOU BUY THE EVALUATION, OPEN THIS.`

| # | Time | Footage / camera | VO | On-screen |
|---|---|---|---|---|
| 1 | 0–2.5 | **F01 2.0–4.5 s** WIN-LOW (preset select) | "Before you buy an evaluation, open this." | `BEFORE YOU BUY, *open* THIS.` (HL-ED) |
| 2 | 2.5–7.0 | F01 4.5–9.0 s WIN-LOW (stop + win rate typed) | "Pick your firm's plan. Enter your stop and your real win rate." | `YOUR FIRM. YOUR *numbers*.` (HL-ED) + tag `EXAMPLE INPUTS` |
| 3 | 7.0–11.0 | **F01 10.5–14.5 s** WIN-LOW (Build → results morph) | "It tells you the size your drawdown can actually support…" | `SIZE · DAILY STOP · MAX TRADES` (kicker line) + tag `SIMULATED EXAMPLE · NOT A GUARANTEE` |
| 4 | 11.0–16.0 | F01 13.0–16.3 s, FOCUS | "…and a simulated pass estimate based on the stats you entered. If your real stats are worse, so are your odds." | NUM-style mono line `5,000 SIMULATED EVALUATIONS · ASSUMED 47% WIN RATE` |
| 5 | 16.0–21.0 | **F02 4.2–9.2 s** WIN-TOP | "Plus seven free calculators: position size, trailing drawdown, daily lockout, consistency, payouts and more." | `+ 7 FREE *calculators*` (HL-LO) |
| 6 | 21.0–25.0 | F07 0–4 s WIN-TOP | "Free. No signup to use it." **[VERIFY: no signup required]** | `FREE. ON THE *website*.` (HL-LO) |
| 7 | 25.0–30.0 | END | "Comment PLAN and I'll send the link." | END `PLAN.` |

- **Music & sound:** a clean minimal tech pulse at 110 BPM; UI ticks on taps, synced to the gold tap ripples.
- **CTA:** `PLAN` · tradequantfutures.com/tools/eval-planner.html
- **Real footage:** F01 (simulated tag mandatory), F02, F07.
- **Higgsfield:** none (pure product ad). Optional 1.5 s opener: `Hands holding a phone over a marble café table, screen blank matte grey (real screen composited later), café crème, morning light, 50mm, NS-TOP40. 9:16. {GRADE} {NEG}`.

### D2 · "The Answer Is Zero" · Position Size Calculator → $37 Risk Kit · 22 s · CTA PLAN
- **Objective:** a pattern-interrupt product ad that converts to the Planner and the Risk Kit.
- **Audience:** traders who jump from MNQ to NQ.
- **Hook, 0–2 s:**
  - **Visual:** F02 at 4.2 s; the result flips to **0 NQ** and the red warning appears.
  - **Line:** `HOW MANY NQ CAN YOU TRADE? ZERO.`

| # | Time | Footage | VO | On-screen |
|---|---|---|---|---|
| 1 | 0–3.0 | **F02 4.2–7.2 s** WIN-TOP | "How many NQ can you trade on a two-fifty risk budget and a twenty-point stop? Zero." | `THE ANSWER IS *zero*.` (HL-LO) |
| 2 | 3.0–6.0 | F02 7.2–10.2 s WIN-TOP (stop 20 → 10, 1 NQ) | "One NQ at that stop risks about four hundred ten. Halve the stop, and you get one." | tag `EXAMPLE INPUTS` · `NOT ONE. *zero*.` |
| 3 | 6.0–11.0 | NUM over F02 FOCUS: `0 → 11` losses | "Now the real question: how many losses in a row can your evaluation take?" | NUM label `LOSSES IN A ROW · 4 MNQ · 20-PT STOP`, end 11, sub "fit in a typical $2,000 drawdown." |
| 4 | 11.0–17.0 | **F09 needed** (Risk Kit streak table). **Fallback:** F06 0–4.6 s WIN-TOP (Risk Kit card on the products page) | "The Prop Eval Risk Kit maps drawdown, sizing and losing streaks for your plan. Excel and Google Sheets. Thirty-seven dollars, one time." | `$37 · ONE TIME · INSTANT DOWNLOAD` (mono line) |
| 5 | 17.0–22.0 | END | "Comment PLAN: free planner first, the kit if you want the deep math." | END `PLAN.` price line `PROP EVAL RISK KIT · $37` |

- **Music & sound:** a staccato string ostinato; a hard cut to silence on "Zero" (0.4 s).
- **Real footage:** F02, F06 (F09 to record).

### D3 · "One Word Per Account" · Hybrid Method Toolkit $97 · 35 s · CTA TOOLKIT
- **Objective:** core Toolkit sales ad.
- **Audience:** traders running two to ten prop accounts.
- **Hook, 0–2 s:**
  - **Visual:** F08 at 4.0 s; the STATUS column slides in: TRADE / TRADE / REDUCE / LOCK.
  - **Line:** `EVERY MORNING, ONE WORD PER ACCOUNT.`

| # | Time | Footage | VO | On-screen |
|---|---|---|---|---|
| 1 | 0–3.0 | **F08 4.0–7.0 s** WIN-TOP | "Every morning, one word per account." | `ONE WORD PER *account*.` (HL-LO) + tag `EXAMPLE DATA` |
| 2 | 3.0–6.0 | Type beat over F08 FOCUS | "Trade. Reduce. Lock." | HL-ST, three words in sequence: `TRADE.` / `REDUCE.` / `LOCK.` (the last carries the cherry hard stop) |
| 3 | 6.0–13.0 | **F08 0–7 s** WIN-TOP (full pan) | "You enter each account's phase and rules once: evaluation, funded, payout. The daily plan gives you contracts, risk per trade and a daily stop for each." | `CONTRACTS · RISK · DAILY STOP` (kicker) |
| 4 | 13.0–18.0 | F08 7–12 s WIN-TOP (the reason column) | "And it tells you *why*: the cushion is thin, or it's payout-ready, so lock it." | `IT TELLS YOU *why*.` |
| 5 | 18.0–24.0 | AI · Alexa to camera (optional) or F04 9.7–12.7 s | "If you run more than one account, stop doing this math in your head at nine-twenty-nine." | CAP |
| 6 | 24.0–30.0 | **F06 2.0–7.6 s** WIN-TOP | "Up to ten accounts. One file. Ninety-seven dollars, one time." | `UP TO 10 ACCOUNTS · $97 · ONE TIME` (mono) |
| 7 | 30.0–35.0 | END | "Comment TOOLKIT." | END `TOOLKIT.` |

- **Music & sound:** a minimal house beat at 104 BPM; stamps on "Trade. Reduce. Lock.", the last stamp harder.
- **CTA:** `TOOLKIT` · stan.store/tradequantfutures/p/tradequant-hybrid-method-toolkit. Small line: "Planning tool. Educational, not financial advice."
- **Real footage:** F08 (demo inputs → `EXAMPLE DATA`), F06.
- **Higgsfield (optional S5):** `{ALEXA} Wardrobe W1, setting S-WS morning, to camera with tea, NS-LOW35, 50mm slow push-in. 9:16. {GRADE} {NEG}`

### D4 · "Read the Rulebook You're Actually Playing In" · Prop Firm Intel (free) · 24 s · CTA RULES
- **Objective:** RULES opt-ins and the email list; authority positioning.
- **Audience:** firm shoppers comparing automation and NT8 rules.
- **Hook, 0–2 s:**
  - **Visual:** F05; the Automation column sort makes the "Allowed" firms jump to the top.
  - **Line:** `CAN YOUR BOT EVEN RUN THERE?`

| # | Time | Footage | VO | On-screen |
|---|---|---|---|---|
| 1 | 0–3.0 | **F05 6.4–9.4 s** WIN-TOP | "Can your bot even run at that firm?" | `CAN YOUR BOT EVEN *run* THERE?` (HL-LO) |
| 2 | 3.0–8.0 | F05 0–5 s WIN-TOP (swipe through the columns) | "Automation. NinjaTrader. Copiers. News rules. Every firm writes a different book." | `EVERY FIRM WRITES A DIFFERENT *book*.` |
| 3 | 8.0–13.0 | F05 9.4–13.1 s WIN-TOP (firm page) | "Each rule links to the firm's own page, with the date we checked it." | tag `SOURCE-LINKED · VERIFY WITH YOUR FIRM` |
| 4 | 13.0–19.0 | **F04 9.7–12.7 s** WIN-TOP | "And the one rule that's the same everywhere we looked: no hedging across firms." | `NO CROSS-FIRM *hedging*.` |
| 5 | 19.0–24.0 | END | "Comment RULES for the pre-flight checklist." | END `RULES.` |

- **Music & sound:** a light orchestral pizzicato with page-turn foley.
- **Real footage:** F05, F04. **[VERIFY checklist live]**

### D5 · "Your Rules, Coded" · Custom NinjaTrader 8 Build $499 · 40 s · CTA BUILD
- **Objective:** fill the December build slots with qualified leads.
- **Audience:** NT8 desktop users with written rules.
- **Hook, 0–2 s:**
  - **Visual:** an AI macro shot of a hand writing "DAILY STOP" in a notebook (illegible) cuts to the real NT8 strategy disabling **(F10)**.
  - **Line:** `YOUR RULES, CODED SO THEY'RE NOT OPTIONAL.`

| # | Time | Footage | VO | On-screen |
|---|---|---|---|---|
| 1 | 0–2.5 | AI · macro (Higgsfield S1) | "Your rules, coded so they're not optional." | `YOUR RULES, CODED SO THEY'RE NOT *optional*.` (HL-ED) |
| 2 | 2.5–9.0 | **F11 needed** (NT8 parameter panel). **Fallback:** F05 6.4–9.4 s (automation allowed) + F07 | "You send your rules: entries, stops, daily loss and profit lockouts, max trades, session times, contract sizing." | Kicker list: `LOCKOUTS · MAX TRADES · SESSIONS · SIZING` |
| 3 | 9.0–17.0 | **F10 needed** (playback: the strategy disables at its daily limit) | "We code them as a NinjaTrader 8 strategy, then test it in simulation and playback before delivery." | `TESTED IN SIM + *playback*.` + tag `SIMULATION / PLAYBACK FOOTAGE` |
| 4 | 17.0–24.0 | AI · Alexa to camera (S4) | "We don't sell you a black box. We build *your* system, and we don't promise results." | CAP |
| 5 | 24.0–30.0 | F05 9.4–13.1 s WIN-TOP | "Check that your firm allows automation first. That's on the compare page too." | `CHECK YOUR FIRM *first*.` |
| 6 | 30.0–35.0 | Type over a FOCUS plate | "Four ninety-nine total. Half to start. NT8 desktop only." | `$499 · $249.50 DEPOSIT · NT8 DESKTOP ONLY` (mono, NUM style) + `10 DECEMBER SLOTS` **[VERIFY real count]** |
| 7 | 35.0–40.0 | END | "Comment BUILD." | END `BUILD.` disclaimer: "We build and test your rules; we don't promise trading results." |

- **Music & sound:** a modern cinematic pulse at 95 BPM; keyboard foley in the coding beat; a clean "power-down" sound when the strategy disables in F10.
- **Real footage:** F10 and F11 **must be recorded before this ad runs at full strength**; F05 and F07 are the fallback.
- **Higgsfield prompts:**
  - S1: `Macro, 85mm: a fountain pen writes two short words in a cream notebook (handwriting illegible abstract strokes), warm lamp light, cherry-red ribbon bookmark in frame. The TOP 40% is soft dark desk shadow (NS-TOP40). Camera: slow push-in. 9:16. {GRADE} {NEG}`
  - S4: `{ALEXA} Wardrobe W6, setting S-WS, medium close-up, calm and direct to lens. Camera: locked-off, 50mm, f/2. Brass lamp key, blue-hour window fill. NS-LOW35. 9:16. {GRADE} {NEG}`

---

## 7. FORMAT E: Editorial lifestyle films

### E1 · "Monday, 9:29" · Notes from the Antique Desk · 16 s · CTA PLAN (caption only)
- **Objective:** brand desire and saves. Shows the ritual, not the result.
- **Audience:** the whole following; Monday-morning posting slot.
- **Hook, 0–2 s:**
  - **Visual:** macro of a gold watch second hand sweeping to 9:29 (the watch has no brand).
  - **Line:** none at first, then the mono time stamp `09:29`.

| # | Time | Shot / camera | Action | Sound | On-screen |
|---|---|---|---|---|---|
| 1 | 0–2.0 | AI · 100mm macro · locked | Watch hand to 9:29 | Ticking | `09:29` (mono, NUM-style, tiny, top-left) |
| 2 | 2.0–5.0 | AI · 35mm · slow dolly | Alexa sets the tea down, opens the notebook to three ruled lines | Porcelain | — |
| 3 | 5.0–8.0 | AI · 85mm · rack focus | Pen writes three short entries (illegible) | Nib scratch | Kickers fade beside them: `MAX LOSS` `DAILY STOP` `MAX TRADES` |
| 4 | 8.0–11.0 | AI · 50mm over-shoulder | She looks at the softly glowing monitor (abstract light only) | Room tone swells | — |
| 5 | 11.0–13.5 | AI · 35mm · locked | She closes the notebook; the cherry ribbon falls across it | Soft thump | — |
| 6 | 13.5–16.0 | Type over the AI plate | — | Piano resolve | `RULES *first*.` (HL-ST), then a small `tradequantfutures.com` (END-lite, no keyword) |

- **Music & sound:** solo piano, 60 BPM; no VO at all. The sound design carries it.
- **Caption CTA:** "Three numbers before the open. Comment PLAN and I'll send the free planner that finds yours."
- **Higgsfield prompts:**
  - S1: `Extreme macro, 100mm: an unbranded thin gold wristwatch with a cream dial (no logo, no numerals legible), the second hand sweeping, on a woman's wrist resting on walnut. Warm morning light, shallow focus. NS-TOP40 soft blur. 9:16. {GRADE} {NEG}`
  - S2–S5: `{ALEXA} Wardrobe W2. Setting S-DESK at morning: she sets down a porcelain teacup, opens a cream notebook with a cherry-red ribbon, writes three short lines (illegible), glances at a monitor glowing with soft abstract light, then closes the notebook as the ribbon falls across the cover. Camera: {S2 slow dolly 35mm | S3 rack focus 85mm | S4 over-the-shoulder 50mm | S5 locked-off 35mm}. North-window daylight. The CENTRE-TOP of each frame stays calm for a closing headline (NS-CENTRE). 9:16. {GRADE} {NEG}`

### E2 · "Different City. Same Rules." · Founder's Notes · 18 s · CTA PLAN
- **Objective:** the international, aspirational side of the brand (Monocle), still tied to the product.
- **Audience:** the whole following; weekend slot.
- **Hook, 0–2 s:**
  - **Visual:** a train-window reflection; countryside blurs past and the focus racks to Alexa's reflection.
  - **Line:** `DIFFERENT CITY.`

| # | Time | Shot / camera | Action | VO | On-screen |
|---|---|---|---|---|---|
| 1 | 0–3.0 | AI · 50mm · reflection rack focus | Train window | — | `DIFFERENT *city*.` (HL-ED) |
| 2 | 3.0–6.0 | AI · 35mm · match cut on the laptop lid | Hotel desk; she opens the laptop | — | `SAME *rules*.` (HL-ED, replaces) |
| 3 | 6.0–11.0 | **F01 10.5–15.5 s** WIN-LOW (or composite it onto a phone in her hand) | Real Planner | "Wherever I am, the plan is the same: size for the floor." | tag `SIMULATED EXAMPLE · NOT A GUARANTEE` |
| 4 | 11.0–14.0 | AI · 35mm · slow pan | Café terrace; she closes the notebook and stands | "Then I go and live my day." | — |
| 5 | 14.0–18.0 | END over a FOCUS café plate | — | — | END `PLAN.` |

- **Music & sound:** a French café jazz trio with brushed drums, train ambience fading into café chatter.
- **Real footage:** F01.
- **Higgsfield prompts:**
  - S1: `{ALEXA} Wardrobe W3 with deep-olive trench, seated by a train window, countryside blurring past in golden light; her reflection in the glass. Camera: 50mm, rack focus from the landscape to her reflection. NS-TOP40 bright sky through glass. 9:16. {GRADE} {NEG}`
  - S2: `{ALEXA} Wardrobe W3, elegant hotel room writing desk by a tall window, she opens a silver laptop (screen faces away from camera). Camera: 35mm, slow push-in, shot designed for a match cut on the closing lid. NS-TOP40 plain wall. 9:16. {GRADE} {NEG}`
  - S4: `{ALEXA} Wardrobe W3, Parisian café terrace, marble table, café crème; she closes a cream notebook with a cherry-red ribbon, smiles, and rises to leave. Camera: 35mm slow pan right. Late-morning sun. NS-CENTRE soft awning. 9:16. {GRADE} {NEG}`

---

## 8. Thirty standalone ad headlines (ALL CAPS, original)

The `*twist*` word renders in TQ Serif Italic via the type system. Any figure is an example and needs "verify your firm" nearby.

1. TRADE THE *RULES*. NOT THE ACCOUNT SIZE.
2. YOUR $50K ACCOUNT IS A $2,000 *ACCOUNT*.
3. ELEVEN LOSSES FIT. THE *TWELFTH* DOESN'T.
4. SIZE FOR THE *FLOOR*. NOT THE TARGET.
5. THE FLOOR ONLY MOVES *UP*.
6. WILLPOWER IS A FEELING. A LOCKOUT IS *CODE*.
7. ONE WORD PER ACCOUNT. EVERY *MORNING*.
8. TRADE. REDUCE. *LOCK*.
9. READ THE RULEBOOK BEFORE YOU BUY THE *EVALUATION*.
10. THE CHEAPEST EVALUATION IS THE ONE YOU DON'T *RESET*.
11. HOW MANY NQ CAN YOU AFFORD? OFTEN, *ZERO*.
12. LONG HERE, SHORT THERE IS NOT A *STRATEGY*.
13. YOUR BEST DAY CAN BE YOUR *PROBLEM*. (consistency rules)
14. STOP COLLECTING BOTS. START BUILDING *SYSTEMS*.
15. FIVE ACCOUNTS. FIVE PHASES. ONE *PLAN*.
16. RULES FIRST. *ROMANCE* LATER.
17. ELEGANT IS *REPEATABLE*.
18. THE MARKET DIDN'T END YOUR EVAL. THE *RULEBOOK* DID.
19. DRAWDOWN IS THE ACCOUNT. EVERYTHING ELSE IS *MARKETING*.
20. NO SIGNALS. NO PROMISES. JUST *MATH*.
21. YOUR DAILY STOP IS A LOCK, NOT A *SUGGESTION*.
22. KNOW YOUR STREAK BEFORE YOU KNOW YOUR *SIZE*.
23. PASS SLOWLY. *KEEP* IT.
24. A BIGGER ACCOUNT WON'T FIX A BIGGER *POSITION*.
25. THE TRAILING FLOOR READS EVERY NEW *HIGH*.
26. 9:29 IS FOR RULES. 9:30 IS FOR *TRADING*.
27. DIFFERENT FIRM. DIFFERENT *BOOK*.
28. EVALUATION ONE IS MATH. EVALUATION FIVE IS *HABIT*.
29. YOUR RULES, CODED SO THEY'RE NOT *OPTIONAL*.
30. LOCK IT. THEN GO TO *LUNCH*.

---

## 9. Ten static full-bleed photo-ad specs (4:5 at 1080×1350, plus a 9:16 variant)

**Type rules for all ten:**
- Headline in TQ Grotesk Heavy caps with one TQ Serif Italic twist word and the Signal Cherry hard stop.
- Kicker in TQ Mono, tracked.
- The CTA is a mono line `COMMENT · KEYWORD` with a gold hairline above it, at bottom-left. **No pills or boxes.**
- Wordmark (TradeQuant in TQ Serif Display) at bottom-right, 8% margins.
- A gradient scrim on the headline side only.
- Grid crop: keep the face and headline inside the centre 3:4.
- In the 9:16 version, nothing in the bottom 20%.
- Each prompt ends with `{GRADE} {NEG}` and is generated at 4:5.

| # | Photo prompt (Higgsfield) | Headline | Subline | CTA | Type placement |
|---|---|---|---|---|---|
| P1 | `{ALEXA} W2, S-DESK, seated in the RIGHT third writing in the ribbon notebook; LEFT 45% a calm ivory plaster wall in window light (NS-LEFT45). 50mm f/2.` | TRADE THE *RULES*. NOT THE ACCOUNT SIZE. | Free Evaluation Planner. Sizing your drawdown can actually support. | COMMENT · PLAN | HL-ED, left 45%, vertically centred |
| P2 | `Hands with thin gold watch writing in a cream notebook on a marble café table, café crème; TOP 40% out-of-focus butter-yellow wall (NS-TOP40). 85mm.` | YOUR $50K ACCOUNT IS A $2,000 *ACCOUNT*. | A typical $50K evaluation has about $2,000 of drawdown. Verify yours. | COMMENT · PLAN | Top 40%, left-aligned, 2–3 lines |
| P3 | `Overhead marble: twelve white sugar cubes in a row on a saucer edge, the twelfth tipping off; TOP 40% clean marble. 85mm, soft daylight.` | ELEVEN FIT. THE *TWELFTH* DOESN'T. | 4 MNQ, 20-pt stop ≈ $170 a loss with fees. 11 = $1,870. 12 = $2,040. Example. | COMMENT · PLAN | Top band, centred statement |
| P4 | `{ALEXA} W6, S-WS at dusk on the LEFT half, brass lamp on her face, monitors abstract glow; RIGHT 40% a deep espresso wall in shadow. 35mm.` | WILLPOWER IS A FEELING. A LOCKOUT IS *CODE*. | Custom NinjaTrader 8 builds. Tested in sim and playback. $499. | COMMENT · BUILD | Right 40%, left-aligned inside that column |
| P5 | `Overhead marble flat-lay: open silver laptop, matte grey blank screen (composite the REAL F08 Daily Plan frame later, labelled EXAMPLE DATA), tea, ribbon notebook, tortoiseshell glasses; TOP 30% empty marble.` | ONE WORD PER ACCOUNT. EVERY *MORNING*. | TRADE · REDUCE · LOCK. Hybrid Method Toolkit, $97, one time. | COMMENT · TOOLKIT | Top 30%, centred. Use **espresso type, no scrim** (light ground) |
| P6 | `{ALEXA} W4, S-LIB, on the second rung of a brass ladder lower-right, pulling a book; TOP 35% coffered ceiling fading to warm shadow. 28mm.` | READ THE RULEBOOK BEFORE YOU BUY THE *EVALUATION*. | Source-linked firm rules, verified-on dates. Free. | COMMENT · RULES | Top 35%, centred |
| P7 | `A long staircase in warm sconce light, a single shadow on the wall one step above an empty stair; CENTRE wall clean and dark. 28mm low angle.` | THE FLOOR ONLY MOVES *UP*. | Trailing drawdowns rise with new highs. Know today's floor. | COMMENT · PLAN | Centred statement |
| P8 | `{ALEXA} W3 + olive trench at a train window, golden landscape blur, she is in the lower-right third; TOP 40% bright sky through glass. 50mm.` | DIFFERENT CITY. SAME *RULES*. | Free Evaluation Planner, on any screen. | COMMENT · PLAN | Top-left editorial |
| P9 | `Candlelit bistro table: a wine bottle with a blank cream label, one glass, a folded linen napkin; TOP 40% dark ceiling bokeh. 50mm.` | THE CHEAPEST EVALUATION IS THE ONE YOU DON'T *RESET*. | Plan the size before you pay the fee. | COMMENT · PLAN | Top 40%, left-aligned |
| P10 | `{ALEXA} W1 at the S-APT window with tea, golden light, she is in the lower half looking out; TOP 40% sheer curtain glow. 50mm.` | RULES FIRST. *ROMANCE* LATER. | TradeQuant Futures: rules, math and systems for prop traders. | FOLLOW · @TRADEQUANTFUTURES | Top-left editorial; brand ad with no product |

---

## 10. The five strongest scripts (produce these first)

1. **D3 "One Word Per Account" (Toolkit $97).**
   - It is built entirely on the best real footage (F08), and the hook *is* the product.
   - It offers a clear mechanism (TRADE/REDUCE/LOCK), honest value stacking and one CTA.
   - It is shootable today with no AI.
2. **C2 "Velvet Rope".**
   - It turns the one verified streak fact into a visual joke that's easy to rewatch, gender-neutral and very shareable for prop traders.
   - The caption carries the exact math.
3. **B1 "Your $50K Account Is Not What You Think It Is".**
   - It uses the top-scored hook from strategy.md and the NUM count-down ($50,000 → $2,000) as a scroll-stopping visual.
   - It converts to the free Planner (the lead magnet that feeds every product).
4. **A1 "Before the Open".**
   - This is the owner's own concept, tightened: a number by 5 s, the to-camera line as the conclusion and a single CTA.
   - It sets Alexa's visual universe for everything else.
5. **D2 "The Answer Is Zero".**
   - It is a pattern interrupt on real footage (F02 0 NQ), with an honest bridge to the $37 Risk Kit.
   - It is producible now. It gets stronger once F09 is recorded.

**Production order:**
- **This week:** D3 → D2 → B1, all of which work with today's footage. C2 and A1 follow once Higgsfield and Alexa are approved.
- **Before D5 runs:** record F09–F11.
