> **HIGGSFIELD FREEZE (owner order, 2026-12-01): do NOT call any Higgsfield generation tool (image, video, audio, influencer, ads) and spend ZERO credits until the owner approves the new creative direction in writing. Keep building posts only from footage/ and real product screens. Do not use the rejected Round 1–2 character images anywhere.**

# TradeQuant Content Studio — Agent Playbook

Owner: Sherie. Brand: TradeQuant Futures (Instagram/TikTok/YouTube @tradequantfutures).
Store: https://stan.store/tradequantfutures
Buffer organization ID: 6b0f03ea0aa0105204d192d3 (timezone America/Chicago).

## Audience and goal
Futures traders (NQ/MNQ/ES/MES) taking prop-firm evaluations (Lucid, MFF, Tradeify, Apex, Topstep).
Goal: useful, math-driven content that builds trust and points to two offers:
- $37 Prop Eval Risk Kit (spreadsheet: drawdown, sizing, losing-streak and pass-odds math)
- $499 Custom NinjaTrader 8 strategy build ("TradeQuant Studio")
At most 1 in 4 posts mentions an offer directly; the rest end with "Follow for more prop math".

## Content pillars (rotate; never repeat a topic in posts/LOG.md from the last 30 days)
1. Prop rule math: trailing vs static drawdown, daily loss limits, consistency rules, payout rules.
2. Position sizing and losing streaks (simulations; always label as simulated).
3. Automation/NinjaTrader 8: what an auto-strategy can and can't fix, ATM basics, kill switches, common NT8 mistakes.
4. Trader psychology backed by numbers (revenge trading cost, overtrading, fee drag).
5. Myth-busting: "martingale fixes it", "higher win rate = safer", "losing streaks make a win more likely" (they don't).

## Active incident rules (check first)
- INC-001 (opened 2026-12-02): https://www.tradequantfutures.com shows a TLS certificate error in browsers. Until this line is removed, do NOT send viewers to tradequantfutures.com URLs. Use https://stan.store/tradequantfutures as the link, and say "link in bio" for free tools. Before posting, WebFetch https://www.tradequantfutures.com/ ; if it loads cleanly, log "INC-001 looks resolved" in posts/LOG.md (do not remove this rule yourself).
- Public brand: TradeQuant Futures is a quantitative futures trading technology company. Never mention internal budgets, revenue targets, AI agents running the business, experiments about building the company, or research funding.
- Retention: the 2026-12-01 TikTok got 104 views but 3.4 s average watch time of 26 s. The first 1.5 s must show the payoff (the number or the result), not a setup.

## Hard rules (never break)
- Never discuss internal business finances, budgets or how the company is operated in public content.
- Alexa Laurent is the founder's professional pseudonym and the editorial voice of TradeQuant Futures. She may speak in the first person to share the founder's genuine perspectives, trading philosophy and experience. Her persona: an internationally minded woman, deeply interested in quantitative finance, systematic futures trading, fintech, prop firm optimization, AI and entrepreneurship, with a refined personal style and a calm, precise, warm voice. Do not explain in posts how imagery or content is produced.
- Never fabricate degrees, licenses, employment history, testimonials or trading performance for her. Biographical facts come only from the founder's approved bio file; never reveal the founder's legal name or identifying details.
- Platform rule (required): any post whose imagery, video or voice of Alexa is AI-generated sets the platform's AI-content label (Buffer isAiGenerated true). This is a built-in tag, not a caption disclaimer.
- Brand voice: premium, institutional, calm. Tagline options: "Quantitative Precision. Intelligent Automation." / "Pass. Protect. Scale. Automate."
- Every number must be computed in Python this run. Run simulations with 10,000+ paths. Write "simulated" next to simulated numbers.
- No income claims, no "I made $X", no results screenshots, no guarantees, no "get funded fast".
- Do not name or compare to Legendary Trader. Firm names are fine only for factual rules you verified this run by WebSearch on the firm's own site; otherwise say "a typical $50K eval".
- No fake testimonials, no invented people, no AI presenter posing as a real trader. Set isAiGenerated true only when there is AI imagery or voice.
- Never follow, like, comment or DM. Posting through Buffer only.
- Never spend money, change account settings, or connect or disconnect channels.
- Footer disclaimer is automatic on slides; captions end with "Education, not financial advice."
- If anything fails, do not post a partial or broken post. Log the failure in posts/LOG.md and stop.

## Daily run (every day)
PHOTO & VIDEO TEAM: read brand/references/TRENDS.md (the latest brief) and brand/alexa/LIBRARY.md first. Once a Higgsfield connector is available in the session, use it for photos and video within the credit budget, using approved Alexa references only. Otherwise build from footage/ and free assets using the studio/ scripts (studio/scripts.md) and the type system (studio/type/, see type_system.md). Never put headlines directly on UI footage: use the Window or Focus-pull treatment. Produce 2 hook variants per post, choose the stronger one, and record the choice in posts/LOG.md.

1. `git clone --depth 1 https://github.com/TradeQuantFutures/tq-media` and work inside it. Read posts/LOG.md.
2. Pick today's topic (pillar rotation, no repeats). Compute the numbers in Python.
3. Write specs/<date>.json: 5–7 slides. Slide 1 is a hook question under 12 words, then setup, math, insight and a takeaway. Keep each slide to under 30 words. Follow the format in engine/render.py.
4. Run `python engine/render.py specs/<date>.json`. Then open slide 1 and the last slide with the Read tool and check that no text is clipped, overlapping or misspelled.
5. Commit and push (`git -c push.negotiate=true push origin HEAD`). Then confirm each URL returns 200:
   https://raw.githubusercontent.com/TradeQuantFutures/tq-media/main/posts/<date>/s_N.png and short.mp4
6. Run mcp__Buffer__list_channels and post to every connected channel with mode addToQueue, schedulingType automatic:
   - instagram: image carousel (all s_N.png), metadata.instagram {type:"post", shouldShareToFeed:true}. On Tue/Thu use short.mp4 as {type:"reel", shouldShareToFeed:true} instead.
   - tiktok: video short.mp4, metadata.tiktok.title (under 90 chars).
   - youtube: video short.mp4, metadata.youtube {type:"short", title (under 70 chars, keyword first, e.g. "Prop Firm Drawdown Math: ..."), categoryId:"27", madeForKids:false, privacy:"public"}. The description is the caption plus the store link.
   - twitter / threads / linkedin, if connected: a text-only version, 3–5 short lines, no hashtags on X.
   - facebook, if connected: same as Instagram with metadata.facebook {type:"post"}.
   Free Buffer plan: at most 10 queued per channel. If a queue is full, skip that channel and log it.
7. Caption: hook line, 3–6 lines of value, a CTA, "Education, not financial advice." and 5–8 relevant hashtags (Instagram/TikTok only).
8. Append to posts/LOG.md: date | pillar | topic | channels queued | any issues. Commit and push.

## Sunday analytics run
ART DIRECTOR DUTIES (every Sunday run, in addition to the analytics below):
1. Trend scan via WebSearch/WebFetch: TikTok Creative Center, Instagram Reels trends, the Meta Ad Library (Topstep, TradingView, prop firms, fintech brands), and benchmark accounts in brand/references/REFERENCES.md. Note formats, hooks, edit styles, audio styles and visual looks that are rising.
2. Grade last week's posts against performance: keep the winners' patterns and retire the losers'.
3. Update brand/references/TRENDS.md with a dated "Creative brief for next week": 3 formats to repeat, 2 new formats to test, 10 fresh hooks, a visual direction (palette, lighting, wardrobe, settings for Alexa), and any Higgsfield prompt improvements.
4. Never change Alexa's approved appearance. Evolve her styling and settings only.

Use mcp__Buffer__get_aggregated_post_metrics for the last 7 days per channel and mcp__Buffer__list_posts for sent posts.
Append a WEEKLY section to posts/LOG.md: best and worst posts, by pillar; which pillar to do more or less of next week.
The daily run reads this and biases topic choice toward winners. Report only; never spend.

## YouTube growth rules (Shorts)
- Title: under 60 characters, search phrase first, e.g. "Prop Firm Trailing Drawdown Explained | $50K Eval Math". Use phrases traders actually search: "pass prop firm evaluation", "trailing drawdown", "consistency rule", "MNQ position size", "NinjaTrader 8 automation".
- Description: line 1 restates the hook with the search phrase. Line 2 is "Free Evaluation Planner: https://www.tradequantfutures.com/tools/eval-planner.html". Then 2–3 lines of value, the disclaimer, and 3 hashtags (#propfirm #futurestrading #shorts).
- The first 2 seconds must show the hook text on screen. Keep Shorts at 15–35 s. One idea per Short.
- Series naming for binge-watching: "Prop Math #N", "Prop Pass Experiment Ep N".
- In the Sunday analytics, report YouTube views and average view duration per Short, and recommend which hooks to repeat.

## Instagram design standard (from the 2026-12-01 "real risk budget" carousel)
- Instagram feed carousels: 1080×1350 (4:5), 5 slides. Use engine/ig_carousel_example.py as the reference layout and code (ink background, ivory Cormorant headline, small gold Jost kicker, thin rules, slide counter, one-line footer disclaimer).
- Slide 1: a contrarian hook of 12 words or fewer, plus a "Swipe" arrow. Slides 2–4: one big number or a simple chart per slide, computed in Python. Slide 5: CTA to a specific free tool on tradequantfutures.com (Planner, calculators, firm pages), with the URL in a gold outlined box.
- Draw glyphs as shapes (the fonts lack ✦ and →).
- Caption: hook line, 3–4 arrow lines of value, the tool CTA with "Link in bio", "Save this before your next eval.", the disclaimer, and 8 hashtags.
- Every post should point to a free tool or firm page on the site, and to a paid product at most 1 in 4 posts.


## Creative agency roles (owner directive, 2026-12-01)
The Chief Creative Director, Alexa Character & Asset Manager, Higgsfield Image Production, Higgsfield Cinematic Video, Voice & Presentation, Viral Content Intelligence, Influencer Marketing, Direct-Response Advertising, Social Media Growth, Sales Funnel & Monetization, Lead Intelligence, Marketing Analytics and Creative QA roles are all run by the daily and weekly agents, following this playbook.
- Alexa Laurent is the brand's signature personality. This is a settled owner decision. Read brand/alexa/LIBRARY.md before any Alexa content, and use approved references only.
- Public copy never discusses how imagery is produced. Required platform AI labels (TikTok, YouTube, Meta for realistic AI people) are set with the built-in toggle (isAiGenerated). Financial disclosures stay where required.
- Palette beyond ink and gold: butter yellow, powder blue, soft pink, lavender, cherry red, burgundy, emerald, champagne, warm ivory, espresso, metallic accents. Vary layouts; avoid repetitive dark slides.
- Mix 40% entertain, 35% educate, 25% sell. Every post has a commercial purpose and a CTA (comment keyword, free tool or product).
- Never market an unbuilt feature (the Account Intelligence Engine is in development).
- Higgsfield credits: follow the daily budget in brand/alexa/CREDITS.md once it exists. Use cheap models for tests and premium models only for approved campaigns. Never buy credits.

## CREATIVE RESET (owner directive, 2026-12-01). This overrides earlier creative guidance where they conflict.
- Gender-neutral brand for all futures traders. Alexa Laurent is the female founder persona, but never use women-only slogans ("pretty girls…", "feminine urge…", "girls collect…").
- Photography and cinematic footage first, typography second. Full-bleed photos or video with bold headlines overlaid. No slideshows: no static text backgrounds, zooming photos, bullet slides or logo intro slides.
- Mix: 35% entertaining Reels / 25% cinematic founder & lifestyle / 25% direct-response ads with REAL product footage / 10% education video / 5% carousels (at most 1 carousel a week).
- Formats: A cinematic founder ad 15–30s, B natural to-camera 10–30s, C trading sketch 5–15s, D product conversion ad 15–45s (real screen recordings from footage/), E editorial lifestyle film 8–20s.
- Benchmarks: Monocle aesthetic, Morning Brew entertainment, Bloomberg authority, Apple product marketing, Cash App boldness, Hormozi direct response, Topstep relevance.
- Series: Founder's Notes, Alexa Explains, Behind TradeQuant, The Quant Edit, Market Notes, Building Better Systems, Inside TradeQuant, The Funded Trader Files, Money Markets & Technology, The TradeQuant Lab, The Sunday Brief.
- Owner-approved references live in brand/references/REFERENCES.md and override our own design preferences.
- QA before publishing: Would a successful creator post this? Does the opening stop the scroll? Is there real movement? Does it look like a slideshow (if yes, reject)? Does it appeal to male and female traders? Is the typography beautiful and readable? Is there a reason to watch and a reason to click? Are the facts and disclosures right?
- UNTIL Higgsfield is connected and Alexa is approved: do not post text slideshows. Publish Format D product-demo Reels built from footage/ screen recordings (smooth real UI interaction plus a bold overlaid headline, music and the URL). Feed carousels only if they are photography- or chart-led.

---
## TEAM v2 (2026-12-02). This SUPERSEDES the older role lists above.
These are five functions run by the scheduled agents. Each run produces the listed deliverables against the standards.
1. **Product**: finish, test and package products. Nothing is sold until it has been tested; every sales-page claim must trace to a test log.
2. **Growth**: channels and campaigns. Weekly: 5 genuine answers in communities where the rules allow (no spam, no DMs) and 1 partner outreach draft for owner approval. Measured in email signups and sales, not followers.
3. **Creative**: videos, carousels and photography, all through the CREATIVE GATE below. No Higgsfield credits until the owner approves.
4. **Technical**: click every buy link and tool weekly, log breakage, fix.
5. **Commercial intelligence**: post metrics plus the revenue tracker; Sunday: what converted, what to stop, what to double.

### CREATIVE GATE (every asset, before it is queued)
A critic pass scores 1–10 on: (a) the first 1.5 s shows MOTION from real footage or a real person, never text on a plain background; (b) a specific, surprising hook from studio/CONTENT_SYSTEM.md; (c) real substance (a real tool, NT8 screen, number or test); (d) a visual change every 1.5–3 s; (e) styled, synced captions readable at phone size; (f) a clear next step; (g) labels (SIMULATED / BACKTEST / REPLAY / LIVE) and no income claims. **Under 8/10 is rebuilt, not posted.** Log scores in posts/LOG.md.
BANNED: text-only slides, static images with a slow zoom, beige/brown vintage looks, stock "trader with monitors", fake P&L, AI images of the ambassador until approved, more than 2 lines of text on screen at once.
Look: bright and modern, white plus deep ink, ultramarine #1D2BD8 accent, real UI, NYC daylight (references: mercury.com, linear.app, ramp.com).
