# TradeQuant Type & Motion System ("The Hard Stop")

Location: `/home/claude/tq-hq/studio/type/`. Version 1, built 2026-12-01. Every demo here was rendered and checked frame by frame; the tool versions are listed at the end.

## 1. The idea
Prop trading is decided by one line: the stop. So every TradeQuant headline **ends in a hard stop**. The final full stop is set in **Signal Cherry**, and that red period becomes the brand mark. It appears in headlines, in the end-card keyword (`PLAN.`) and after the final figure of a number reveal.

There are three voices, one per typeface:
- **The rule:** TQ Grotesk, heavy ALL CAPS. It says the thing.
- **The wit:** TQ Serif Italic. One lowercase "twist" word per headline (`TRADE THE *rules*.`). This is Alexa's voice inside the headline: refined, warm, a little teasing.
- **The math:** TQ Mono. Figures, labels, sources, compliance tags. Bloomberg-terminal authority.

No other prop-trading account pairs an editorial italic twist with grotesk caps and a red hard stop, so the look is recognisable at thumbnail size [ASSESSMENT, not tested against an audience].

## 2. Font pairing (all SIL Open Font License 1.1; free for commercial use)

| Role | Family (source) | TQ cut(s) built | Why |
|---|---|---|---|
| Headline | **Inter Tight** (Rasmus Andersson; google/fonts `ofl/intertight`) | TQ Grotesk Black 900, Heavy 800, Semi 600, Text 450 | Crisp and dense in caps; Inter's spacing is tightened for display sizes; holds up under H.264 compression and on phones. More modern than the Montserrat/Inter used across finance accounts. |
| Twist / wordmark | **Fraunces** (Undercase Type; `ofl/fraunces`) | TQ Serif Italic (opsz 144, wght 460, SOFT 100, WONK 1), TQ Serif Display (opsz 144, wght 560, SOFT 30), TQ Serif Light | A high-contrast "Old Style soft" display serif. The italic at large optical size with the "wonky" alternates has character the overused Playfair and DM Serif lack: warm and witty rather than fashion-cold. Bodoni Moda was rejected because its hairlines break up in compressed video and it reads fashion-feminine; the brand is gender-neutral. |
| Numbers / labels | **IBM Plex Mono** (`ofl/ibmplexmono`) | TQ Mono Regular, Medium, SemiBold | True tabular figures (counters never jitter), an engineered, institutional feel, and a slab-ish character that reads "data" next to the grotesk. Chosen over JetBrains Mono, which reads more "code editor" than "terminal". |

**Build:** `build_fonts.py` takes the variable fonts downloaded from `raw.githubusercontent.com/google/fonts/main/ofl/…` (kept in `fonts/_dl/`), instantiates static cuts with fontTools and renames each with a unique family (e.g. "TQ Grotesk Heavy") so PIL and libass/ASS both address them exactly. The licences are in `fonts/licenses/`. Rebuild with `python3 -I build_fonts.py`.

**Relationship to the site:** the website uses Cormorant Garamond and Jost. For video and ads, the TQ Serif Display wordmark plus TQ Grotesk replace them. Cormorant's hairlines are too fine for 9:16 video, and Jost lacks weight in caps. Consider moving the site's wordmark to TQ Serif Display for consistency (owner decision).

## 3. Type scale (1080 px wide canvas; major-third ratio 1.25 from 24 px)

| Token | px | Font | Use |
|---|---|---|---|
| micro | 24 | Mono / Grotesk Text | disclaimers, compliance tags |
| label | 30 | Mono Medium | kickers, data labels |
| body | 38 | Grotesk Text | rare body lines |
| sub | 46 | Serif Italic | one-sentence sublines (sentence case) |
| h4 | 58 | Grotesk Heavy | small headlines |
| h3 / captions | 72–74 | Grotesk Heavy | kinetic captions |
| h2 | 92 | Grotesk Heavy | lower-third headline, editorial headline over a Window |
| h1 | 114 | Grotesk Heavy | editorial headline over photos |
| display | 144 | Grotesk Black | centred statement |
| num / num_xl | 180 / 224 | Mono SemiBold | number reveal (auto-shrinks to fit) |
| keyword | 250 (auto-fit) | Grotesk Black | end-card keyword |

`overlays._fit_size` picks the largest step at which every art-directed line fits the safe width.

**Tracking (em):** display caps +0.005 · headline caps +0.012 · caption caps +0.02 · kicker (mono) +0.12 to +0.16 · mono figures 0 · serif 0. Word space +0.06 em on caps headlines.
- Strategy.md asked for +4–6%. That suits Inter, but Inter Tight at 92–144 px looks gappy at that setting, so it is tighter here on purpose (visually checked).
- **Leading:** caps headlines 0.95 (no descenders); captions 1.0.
- **Twist word:** 1.10× the headline size, baseline-aligned, lowercase.

## 4. Case rules
- Headlines: ALL CAPS, plus **one** twist word (at most two) in lowercase serif italic. Never twist a number.
- Sublines: sentence case, serif italic, one sentence, ending with a period (ivory or champagne, not cherry).
- Kickers / series names: mono caps with a gold hairline. "ALEXA EXPLAINS · NO. 01" uses a middle dot, never a pipe.
- Figures: always mono, with comma thousands separators. In the number reveal, punctuation gets a tightened 0.42 em advance, which removes the gaps a monospace comma normally leaves.
- The wordmark is sentence case, "TradeQuant", in TQ Serif Display, with "FUTURES" in Grotesk Semi tracked +0.42 below.

## 5. Colour on photos and footage

| Token | Hex | Use |
|---|---|---|
| Ivory | `#FAF6EE` | **Main type colour** over photos and video |
| Champagne | `#E9D8B4` | kickers, sublines, tags |
| Butter | `#F3E3A3` | accent word, the active caption word, final figures |
| Powder | `#BFD3E6` | cool data accent (charts and labels only) |
| Gold / Gold light | `#B8975A` / `#D6B77A` | hairlines only; never text |
| **Signal Cherry** | `#E0434F` | the hard stop, bars and marks on dark grounds |
| Cherry | `#B8232F` | the hard stop on light grounds (espresso type) |
| Espresso | `#3B2A20` | type on light grounds (flat-lays, ivory walls) |
| Ink | `#140F0C` | the scrim colour (warm black, never #000) |
| Burgundy / Emerald | `#6E1F2E` / `#2F6B4F` | seasonal fills (Funded Trader Files, Plan 2027); never type |

**Contrast** (WCAG, computed): on `#141110` ink, ivory 17.4:1, butter 14.6, champagne 13.4, gold-light 9.8, Signal Cherry 4.55. **Brand cherry `#B8232F` is only 2.97:1 on dark.** That's why dark grounds use Signal Cherry, and only for marks (a period, a dot, a bar), never for words.

## 6. Legibility: gradient scrims, never boxes
- **Photos and AI footage (full-bleed):** a warm-ink gradient on the headline side only, generated in `tqtype.scrim()` with smoothstep falloff and light dither so it doesn't band in 8-bit video.
  - `top` (editorial): strength 0.74 → 0 by y 1250.
  - `bottom` (lower third): 0 at y 760 → 0.86.
  - `center` (statement): an elliptical vignette at 0.62.
  - A 0.34-strength soft shadow is baked into each word sprite. It reads as a natural light falloff, not an outline.
- **Product screen recordings: NEVER put type on top of UI text.** QA proved this: the first renders had headlines over the Planner and compare tables, and scrims could not rescue them on white pages. Use one of the two treatments built into `tqtype.render(treatment=…)`:
  1. **Window** (`'window'`): the sharp recording sits in a rounded 28 px window (900 px wide) with a soft drop shadow and a champagne keyline, over a defocused, tone-mapped copy of itself.
     - `WINDOW_LOW` puts the window at y 860–1680, with the headline above it (editorial).
     - `WINDOW_TOP` puts it at y 250–1150, with the headline or captions below.
     - `src_y` chooses which part of the UI shows.
  2. **Focus pull** (`'focus'`): the recording starts sharp, then racks to a soft, darkened plate as the type lands (`focus_at`, `focus_dur`). Use it for statements, number reveals and end cards.
  - Defocused plates are tone-mapped with `colorlevels` (`PLATE_GRADE`), so white UI becomes warm espresso-grey and ivory type keeps a ratio above 7:1.
- **Kinetic captions:** a second ASS layer draws a blurred ink outline (a soft glow) behind the words. No opaque box.
- **Compliance tags** (`EXAMPLE DATA`, `SIMULATED EXAMPLE · NOT A GUARANTEE`): mono micro in champagne, top-right, or under a top Window (`tag_y`). Clip 01 always carries the simulated tag.

## 7. Safe zones (9:16 Reels, TikTok, Shorts)
- Text lives between x 96 and 984 and between y 250 and 1480 (`SAFE`).
- Captions are centred at y 1300.
- Nothing important goes in the bottom ~22% (UI and caption overlap) or under the right-hand action buttons.
- Grid covers: keep the headline inside the centre 3:4 crop.

## 8. Motion language
- **Mask rise:** each word slides up 0.55 em out of a mask under its own line, with ease-out-expo over 0.62 s and a 75 ms stagger. It reads editorial, not "PowerPoint fly-in".
- **Kicker draw:** the gold hairline and kicker wipe on left-to-right (0.7 s) just before the headline.
- **Sublines:** fade and rise 14 px after the last headline word lands.
- **Exit:** everything fades together over 0.4 s (`t_out`). Never slide out.
- **Focus pull** for product plates; **slow dolly** (push-in plus drift) on the placeholder plate.
- **Number count:** ease-in-out-quint, so the start and end figures linger and stay readable. The number turns from ivory to butter as it lands, the hard-stop dot pops, and the gold proportion bar shrinks to the remaining fraction, then turns Signal Cherry.
- **Captions:** a 140 ms "focus pull" per word (blur 6 → 0, alpha 40% → 100%) in butter, settling to ivory when the next word arrives. Upcoming words are laid out but invisible, so lines never reflow.
- **Grain:** light temporal film grain (`noise alls=7`) over the final composite, so type sits *in* the picture.
- **Timing:** hold a fully revealed headline for at least 1.5 s, or about 0.3 s per word, whichever is longer.

## 9. The generators (Python 3, PIL + ffmpeg/libass)

| File | What it does |
|---|---|
| `tqtype.py` | Core: palette, fonts, scale, safe zones, tracked rich-text layout (`Block`), headline markup parser, scrims, easing, `figure_sprite`, placeholder plate, `render()` compositor (RGBA frames piped into ffmpeg, the background treatments, ASS burn-in, grain, x264 `-preset veryfast`), `still()`, `contact_sheet()` |
| `overlays.py` | **(a)** `headline_lockup(text, layout='editorial'\|'lower'\|'statement', kicker, sub, tag, tag_y, size, t_out, light_ground)` · **(c)** `number_reveal(label, start, end, prefix, sub, note)` · **(d)** `end_card(keyword, promise, url, disclaimer, price)`. CLI: `python3 overlays.py headline\|number\|endcard …` |
| `captions.py` | **(b)** Word-by-word kinetic ASS: `build_ass(words, out)`. Timings come from Whisper JSON (`--words`) or `estimate_timings()` for drafts. Figures switch to Mono; `*word*` switches to the Serif Italic twist. |
| `build_fonts.py` | Rebuilds the TQ font cuts from the OFL sources |
| `demos.py` | Renders every demo plus the showreel: `python3 -I demos.py [editorial lower statement captions number endcard reel]` |

**Headline markup:**
- `*word*` gives the serif twist.
- `[word]` gives the butter accent.
- `|` forces a line break (always art-direct the breaks).
- The final `.` becomes the hard stop automatically.

**Typical calls:**
```python
import sys; sys.path.insert(0, '/home/claude/tq-hq/studio/type')
from tqtype import render, WINDOW_TOP
from overlays import headline_lockup, end_card
ov = headline_lockup('ONE WORD PER *account*.', 'lower', kicker='Inside TradeQuant',
                     tag='Example data', tag_y=1154, dur=5)
render('out.mp4', ov, bg='/home/claude/tq-hq/footage/tq_08_hybrid-toolkit_daily-plan-pan_9x16.mp4',
       bg_start=4.0, treatment='window', window=dict(win=(90, 250, 900, 860), src_y=40))
render('end.mp4', end_card('TOOLKIT', 'for the Hybrid Method Toolkit', price='$97 · one time'),
       bg='/home/claude/tq-hq/footage/tq_06_products_hybrid-toolkit-buy_9x16.mp4', treatment='focus')
```
Over an approved full-bleed Alexa photo or video, omit `treatment` (the scrim does the work). Over a bright flat-lay where espresso type reads better, pass `light_ground=True` (no scrim, cherry hard stop).

Burn captions on a to-camera clip:
```
python3 captions.py --words whisper_words.json --out caps.ass
ffmpeg -i clip.mp4 -vf "subtitles=caps.ass:fontsdir=/home/claude/tq-hq/studio/type/fonts" -c:v libx264 -preset veryfast -crf 20 out.mp4
```

## 10. Demos (rendered 2026-12-01, all 1080×1920, 30 fps, H.264 `-preset veryfast`, on REAL footage)

| File | Shows | Background |
|---|---|---|
| `demos/demo_a1_headline_editorial.mp4` (6.0 s) | (a) Top-left editorial + kicker + sub + **simulated tag** | Clip 01 Eval Planner in a lower Window |
| `demos/demo_a2_headline_lowerthird.mp4` (6.0 s) | (a) Lower third + `EXAMPLE DATA` tag | Clip 08 Toolkit Daily Plan in a top Window |
| `demos/demo_a3_headline_statement.mp4` (5.5 s) | (a) Centred statement + source tag | Clip 05 compare/firm page, focus pull |
| `demos/demo_b_kinetic_captions.mp4` (13.1 s) | (b) Word-by-word captions (VO-over-demo use) + `demo_b_captions.ass` | Clip 02 Position Size in a top Window |
| `demos/demo_c_number_reveal.mp4` (6.5 s) | (c) $50,000 → $2,000 count, bar, hard stop | Clip 03 Drawdown calculator, focus pull |
| `demos/demo_d_endcard.mp4` (4.5 s) | (d) End card, PLAN + URL + disclaimer | Clip 02, focus pull |
| `demos/tq_type_system_showreel.mp4` (41.6 s) | All six, back to back | — |
| `demos/contact_sheet.jpg` | One frame per demo | — |

The placeholder plate (`make_placeholder_plate`: a graded gradient, window-light shaft, lamp bokeh, slow dolly and grain) is still the fallback whenever a footage file is missing.

**QA done:**
- Every demo was checked at several frames. Fixes made along the way:
  - type on UI text → the Window and Focus treatments;
  - a white page washing out the statement → `PLATE_GRADE`;
  - a tag colliding with the Window → `tag_y`;
  - the counter clipping off-frame → auto-fit plus a centred glide;
  - monospace comma gaps → tightened punctuation.
- **Not yet verified:**
  - playback on a phone with the Instagram, TikTok and YouTube UIs overlaid (do one test upload to drafts or a private account);
  - caption timing against a real VO (the demo uses estimated timings);
  - 4:5 (1080×1350) static-ad output. The generators are 9:16 only; add a `H=1350` profile before producing the static photo ads in scripts.md §9.

**Environment:** ffmpeg 6.1.1 (libass, libx264), Pillow 12.3, numpy 2.5, fontTools 4.67.
