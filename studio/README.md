# TradeQuant Studio

The creative production kit for TradeQuant Futures video, ads and static creative.
- `scripts.md`: 20 production-ready scripts, 30 headlines and 10 static photo-ad specs.
- `type/`: the type and motion system, with fonts, Python generators, demos and `type_system.md`.

Nothing in this folder posts anything. Publishing follows `/home/claude/tq-media/AGENT.md`.

## Studio roles

- **Script (scriptwriter).**
  - Owns `scripts.md`: the word-for-word VO, beat timing, on-screen lines and CTAs.
  - Keeps every claim inside the verified-facts list in §0 of `scripts.md`, and labels everything else example, hypothetical or simulated.
  - One CTA keyword per piece: PLAN, TOOLKIT, RULES or BUILD.
- **Story (storyteller / creative director).**
  - Owns the formats (A–E), the recurring series and Alexa's visual universe: wardrobe codes W1–W6, settings, and the `{ALEXA}` / `{GRADE}` / `{NEG}` prompt blocks.
  - Decides which script runs and keeps the mix at 35% entertain / 25% cinematic / 25% direct response / 10% education / 5% carousel.
  - Never changes Alexa's approved appearance.
- **Ad (direct-response creative).**
  - Owns the Format D ads, the headlines and the static photo ads.
  - Builds every product ad on REAL screen recordings from `/home/claude/tq-hq/footage/` (index in `scripts.md` §2), using the structure problem → cost → mechanism → offer → one CTA.
  - Tags example data. Clip 01 always carries `SIMULATED EXAMPLE · NOT A GUARANTEE`.
  - Shows only real prices, deadlines and slot counts.
- **Type (typographer / motion).**
  - Owns `type/`: the Hard Stop system. That means Inter Tight caps, one Fraunces italic twist word, IBM Plex Mono figures and the Signal Cherry final period.
  - Renders headlines, captions, number reveals and end cards with the generators.
  - Never sets type on UI text: product footage uses the Window or Focus treatment.
  - Checks frames before anything ships.

## How the daily agent uses these files

1. Read `AGENT.md` (CREATIVE RESET), `brand/references/TRENDS.md` and the last 30 days of `posts/LOG.md`.
2. Pick the next script from `scripts.md`. Start with the five strongest in §10, rotating formats and series, and never repeat a topic from the last 30 days. If Higgsfield or approved Alexa assets aren't available, choose only scripts that run on real footage alone (D1–D4 today) or that have a footage fallback.
3. Generate the AI shots with the exact prompts: the `{ALEXA}` + shot + `{GRADE}` + `{NEG}` blocks, within the credit budget. Set the AI label on anything with AI imagery or voice.
4. Cut the real footage at the listed timecodes. Then add type with `type/overlays.py` and `type/captions.py`, using the treatments named in each script: `HL-ED`, `HL-LO`, `HL-ST`, `CAP`, `NUM`, `END`, `WIN-TOP`, `WIN-LOW` and `FOCUS` (see `type/type_system.md` §9).
5. Recompute any number shown in Python that run. Check frames with the Read tool: first frame, headline frame, last frame. Run the QA checklist in `AGENT.md` and strategy.md §20. Reject anything that looks like a slideshow.
6. Log the script ID (e.g. "D3"), the hook variant and any footage gaps in `posts/LOG.md`. Still to record: F09 Risk Kit, F10 NT8 playback lockout, F11 NT8 parameter panel.
