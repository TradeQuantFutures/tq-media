"""Builds the static TradeQuant site into docs/. Run: python3 site_build.py"""
import os, json, datetime, html as _html
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs")
STORE = "https://stan.store/tradequantfutures"
# Exact Stan product pages (confirmed live on 2026-12-01).
RISK_KIT_URL = STORE + "/p/prop-eval-risk-kit"
BUILD_URL = STORE + "/p/custom-ninjatrader-8-strategy-build"
TOOLKIT_URL = STORE + "/p/tradequant-hybrid-method-toolkit"
SITE = "https://www.tradequantfutures.com"
SITEMAP = []  # (path) of every generated page, for sitemap.xml
EMAIL = "tradequantfutures@gmail.com"

NAV = [("index.html", "Home"), ("tools/eval-planner.html", "Eval Planner"), ("products.html", "Products"),
       ("prop-pass-experiment.html", "Prop Pass Experiment"), ("ai-experiment.html", "$200 Experiment"),
       ("research.html", "Research"), ("about.html", "About")]

def page(path, title, desc, body, extra_head="", scripts=""):
    depth = path.count("/")
    r = "../" * depth
    url = SITE + "/" + ("" if path == "index.html" else path)
    SITEMAP.append(path)
    title, desc = _html.escape(title, quote=True), _html.escape(desc, quote=True)
    nav = "".join(f'<a href="{r}{h}"{" aria-current=page" if h == path else ""}>{t}</a>' for h, t in NAV)
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="TradeQuant Futures">
<meta property="og:image" content="{SITE}/assets/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{SITE}/assets/og.jpg">
<meta name="theme-color" content="#15171A">
<link rel="icon" href="{r}assets/favicon.png">
<link rel="apple-touch-icon" href="{r}assets/apple-touch-icon.png">
<link rel="preload" href="{r}assets/fonts/cormorant.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/style.css">
{extra_head}
</head>
<body>
<header class="site-head"><div class="wrap">
<a class="brand" href="{r}index.html">TradeQuant</a>
<button class="menu-btn" aria-expanded="false" aria-controls="nav" onclick="var n=document.getElementById('nav');n.classList.toggle('open');this.setAttribute('aria-expanded',n.classList.contains('open'))">Menu</button>
<nav class="nav" id="nav" aria-label="Main">{nav}</nav>
</div></header>
<main>
{body}
</main>
<footer class="site-foot"><div class="wrap">
<div class="foot-grid">
<div><a class="brand" href="{r}index.html">TradeQuant</a>
<p>Old-world taste. Next-generation trading.<br>Pass Smarter. Stay Funded. Scale Systematically.</p>
<p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<div><h4>Explore</h4>
<a href="{r}tools/eval-planner.html">Evaluation Planner</a><a href="{r}tools/position-size.html">Position Size Calculator</a>
<a href="{r}products.html">Products</a><a href="{r}prop-pass-experiment.html">Prop Pass Experiment</a>
<a href="{r}ai-experiment.html">The $200 AI Experiment</a><a href="{r}research.html">Research</a></div>
<div><h4>Legal</h4>
<a href="{r}legal/terms.html">Terms</a><a href="{r}legal/privacy.html">Privacy</a>
<a href="{r}legal/risk-disclosure.html">Risk Disclosure</a><a href="{r}legal/refunds.html">Refunds</a>
<a href="{r}legal/affiliate-disclosure.html">Affiliate Disclosure</a></div>
</div>
<p class="risk">Trading futures involves substantial risk of loss and is not suitable for every investor. Education only, not financial advice.
Hypothetical and simulated results have inherent limitations and do not represent actual trading. TradeQuant Futures is not affiliated with,
endorsed by, or sponsored by any proprietary trading firm or by NinjaTrader. Parts of this business are operated with AI assistance. © 2026 TradeQuant Futures.</p>
</div></footer>
{scripts}
</body>
</html>"""
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(html)

RISK_LINE = '<p class="small">Educational estimates. Simulated results do not guarantee future performance. Verify current rules with your firm.</p>'

# ---------------- HOME ----------------
page("index.html", "TradeQuant Futures — The Smarter Way to Approach Prop Firm Trading",
"Prop-firm-aware futures trading tools for NinjaTrader 8 traders: evaluation planning, risk management and systematic execution.", f"""
<section class="hero dark"><div class="wrap hero-grid">
<div>
<p class="eyebrow">TradeQuant Futures</p>
<h1>The Smarter Way to Approach Prop Firm Trading.</h1>
<p class="lead">Intelligent futures trading tools designed around evaluation objectives, risk management and systematic execution.</p>
<p class="tag">Pass Smarter · Stay Funded · Scale Systematically</p>
<div class="btns"><a class="btn solid" href="tools/eval-planner.html">Plan your evaluation, free</a>
<a class="btn ghost" href="products.html">Explore the tools</a></div>
</div>
<figure style="margin:0"><div class="frame"><video src="assets/strategy-replay.mp4" poster="assets/replay-poster.jpg" autoplay muted loop playsinline preload="metadata" aria-label="Animated strategy replay showing entries, exits, equity and drawdown"></video></div>
<figcaption class="caption">Hypothetical backtest. Not live trading. Sample data.</figcaption></figure>
</div></section>

<section><div class="wrap split">
<div><p class="eyebrow">Free tool · Flagship</p>
<h2>The Prop Firm Evaluation Planner</h2>
<p class="lead">Enter your account, rules and trading stats. Get a sizing plan, daily stops, a consistency-aware profit cap and a 5,000-path simulation of your odds, in your browser.</p>
<div class="btns"><a class="btn solid" href="tools/eval-planner.html">Open the planner</a></div></div>
<ul class="ticks">
<li>Recommended contracts from your available drawdown</li>
<li>Daily loss stop and consistency-aware daily profit cap</li>
<li>Losses in a row to your daily limit and to failure</li>
<li>Simulated pass probability and median days to pass</li>
<li>Shareable plan link</li></ul>
</div></section>

<section class="paper"><div class="wrap">
<p class="eyebrow">The problems we solve</p>
<h2>Most evaluations fail on math, not on entries.</h2>
<div class="grid g3" style="margin-top:36px">
<div class="card"><span class="num">I.</span><h3>Oversizing</h3><p>Traders size for the target instead of the drawdown, so one ordinary losing streak ends the account.</p></div>
<div class="card"><span class="num">II.</span><h3>Rule blind spots</h3><p>Trailing drawdown, daily limits and consistency rules interact in ways that are easy to misjudge in the moment.</p></div>
<div class="card"><span class="num">III.</span><h3>Discipline under pressure</h3><p>Revenge trades and overtrading after a loss. Systematic stops and lockouts take that decision out of the moment.</p></div>
</div></div></section>

<section><div class="wrap">
<p class="eyebrow">Products</p><h2>Tools available now</h2>
<div class="grid g2" style="margin-top:36px">
<div class="product"><img src="assets/risk-kit.jpg" alt="Prop Eval Risk Kit spreadsheet" loading="lazy" width="1400" height="788">
<div class="body"><h3>Prop Eval Risk Kit</h3><p class="price">$37 <small>one-time</small></p>
<p>A spreadsheet that turns your eval rules into a sizing plan: drawdown math, losing-streak survival and pass-odds estimates.</p>
<a class="btn ghost" href="products.html#risk-kit">Details</a></div></div>
<div class="product"><img src="assets/strategy-build.jpg" alt="Custom NinjaTrader 8 strategy build" loading="lazy" width="1400" height="788">
<div class="body"><h3>Custom NinjaTrader 8 Strategy Build</h3><p class="price">$499 <small>50% deposit to start</small></p>
<p>Your rules, coded as a NinjaTrader 8 strategy with prop-rule safeguards built in. Limited slots each month.</p>
<a class="btn ghost" href="products.html#strategy-build">Details</a></div></div>
</div></div></section>

<section class="dark"><div class="wrap grid g2">
<div class="card"><p class="eyebrow">Ongoing research series</p><h3>The Prop Pass Experiment</h3>
<p>We test, in simulation, how efficiently prop-rule-aware automation can pass evaluations. Every attempt is published, failures included.</p>
<a class="btn ghost" href="prop-pass-experiment.html">Follow the experiment</a></div>
<div class="card"><p class="eyebrow">Public business experiment</p><h3>I gave AI $200 to build a trading technology business.</h3>
<p>Real starting capital, real expenses, real revenue, tracked in public as AI agents build this company.</p>
<a class="btn ghost" href="ai-experiment.html">See the ledger</a></div>
</div></section>
""")

# ---------------- PRODUCTS ----------------
page("products.html", "Products — TradeQuant Futures",
"The Prop Eval Risk Kit and custom NinjaTrader 8 strategy builds with prop-firm safeguards.", f"""
<section class="hero dark"><div class="wrap narrow"><p class="eyebrow">Products</p>
<h1>Tools built around the rules you're actually trading under.</h1>
<p class="lead">Secure checkout through our storefront. One-time prices, no subscriptions.</p></div></section>

<section id="risk-kit"><div class="wrap split">
<img src="assets/risk-kit.jpg" alt="Prop Eval Risk Kit" loading="lazy" width="1400" height="788">
<div><p class="eyebrow">Spreadsheet · Excel & Google Sheets</p><h2>Prop Eval Risk Kit</h2>
<p class="price">$37 <small>one-time · instant download</small></p>
<p>Enter your evaluation's rules and your trading stats. The kit shows the position size your drawdown can actually support,
how many losses in a row you can survive, and an estimate of your odds of passing.</p>
<h3 style="font-size:22px">Solves</h3>
<ul class="ticks"><li>Sizing for the target instead of the drawdown</li><li>Not knowing how many losses end the account</li><li>Guessing at daily stop levels</li></ul>
<h3 style="font-size:22px">Includes</h3>
<ul class="ticks"><li>Drawdown and daily-limit calculator</li><li>Losing-streak survival table</li><li>Pass-probability estimate (simulation-validated model; trailing drawdowns are estimated conservatively)</li><li>Works in Excel and Google Sheets</li></ul>
<a class="btn solid" href="{RISK_KIT_URL}" rel="noopener">Buy the Risk Kit, $37</a>
<p class="small" style="margin-top:14px">Digital product, final sale. Educational tool, not financial advice.</p>
</div></div></section>

<section id="hybrid-toolkit" class="paper"><div class="wrap split">
<div><p class="eyebrow">Spreadsheet · Excel, Google Sheets, LibreOffice</p><h2>Hybrid Method Toolkit</h2>
<p class="price">$97 <small>one-time · instant download</small></p>
<p>Every prop account gets its own plan, set by its phase: Evaluation, Funded, Payout or Live. Each morning the Daily Plan gives every account a TRADE, REDUCE or LOCK call with contracts, risk per trade, a daily stop and a consistency-aware profit cap.</p>
<h3 style="font-size:22px">Includes</h3>
<ul class="ticks"><li>Account Profiles for up to 10 accounts</li><li>23 firm presets with source links and verified-on dates</li><li>Consistency &amp; Payout Planner</li><li>Portfolio view: total risk, correlation warnings, fees vs. payouts ledger</li><li>Reset-or-Rebuy calculator</li></ul>
<a class="btn solid" href="{TOOLKIT_URL}" rel="noopener">Get the Toolkit, $97</a>
<p class="small" style="margin-top:14px">Digital product, final sale. Planning tool, not financial advice. Defaults checked in simulation; <a href="research/toolkit-default-study.html">see the study</a>.</p>
</div>
<img src="assets/hybrid-toolkit.png" alt="TradeQuant Hybrid Method Toolkit" loading="lazy" width="1600" height="900">
</div></section>

<section id="strategy-build"><div class="wrap split">
<div><p class="eyebrow">Service · NinjaTrader 8</p><h2>Custom NinjaTrader 8 Strategy Build</h2>
<p class="price">$499 <small>$249.50 deposit to start</small></p>
<p>Send us your trading rules. We code them as a NinjaTrader 8 strategy with prop-rule safeguards built in, then test it in
simulation and playback before delivery.</p>
<h3 style="font-size:22px">Built in</h3>
<ul class="ticks"><li>Your entries and exits, as you specify them</li><li>Daily loss and profit lockouts</li><li>Max trades per day and loss cooldowns</li><li>Session filters</li><li>Contract sizing from your account limits</li></ul>
<h3 style="font-size:22px">Compatibility</h3>
<p>NinjaTrader 8 desktop (Windows). Strategies cannot run on NinjaTrader Web or Mobile.</p>
<a class="btn solid" href="{BUILD_URL}" rel="noopener">Reserve a build slot</a>
<p class="small" style="margin-top:14px">10 build slots in December. We build and test your rules; we do not promise any trading result.</p>
</div>
<img src="assets/strategy-build.jpg" alt="Custom NinjaTrader 8 strategy build" loading="lazy" width="1400" height="788">
</div></section>

<section><div class="wrap narrow"><p class="eyebrow">Questions</p><h2>FAQ</h2>
<details><summary>How do I receive the Risk Kit?</summary><p>Immediately after checkout, by download link and email.</p></details>
<details><summary>Will these tools help me pass?</summary><p>They help you size and plan within your firm's rules. No tool can guarantee a pass, profits or payouts. Trading outcomes depend on your strategy and market conditions.</p></details>
<details><summary>Which firms are supported?</summary><p>The Risk Kit works with any firm. You enter that firm's current rules. Always verify the rules with your firm, because they change.</p></details>
<details><summary>Refunds?</summary><p>Digital products are final sale. Custom builds follow the terms shown at checkout. See our <a href="legal/refunds.html">refund policy</a>.</p></details>
<details><summary>Do you install the strategy for me?</summary><p>You receive the NinjaScript export plus installation instructions. Setup help is included with custom builds.</p></details>
{RISK_LINE}
</div></section>
""")

# ---------------- PROP PASS EXPERIMENT ----------------
page("prop-pass-experiment.html", "The Prop Pass Experiment — TradeQuant Futures",
"An ongoing, transparent research series testing prop-rule-aware automation on simulated futures evaluations.", """
<section class="hero dark"><div class="wrap narrow"><p class="eyebrow">Research series</p>
<h1>The Prop Pass Experiment</h1>
<p class="lead">How efficiently can rule-aware automation navigate a futures prop firm evaluation? We're testing it in simulation and publishing every attempt, including the failures.</p></div></section>

<section><div class="wrap"><div class="grid g2">
<div><p class="eyebrow">Method</p><h2>How we test</h2>
<ul class="ticks">
<li>Simulated evaluations only: historical backtests and NinjaTrader Market Replay. Never live or funded accounts.</li>
<li>Each attempt uses one firm's published rules, verified on the date of the test.</li>
<li>Every attempt is logged before it starts and published after it ends. No cherry-picking.</li>
<li>Commissions and slippage are included.</li>
<li>Strategies are frozen before testing; out-of-sample periods are reported separately.</li></ul></div>
<div><p class="eyebrow">What we measure</p><h2>Metrics</h2>
<ul class="ticks"><li>Days to pass</li><li>Failure rate across attempts</li><li>Maximum drawdown used</li><li>Total evaluation cost, including resets</li><li>Funded-account survival after passing</li></ul></div>
</div></div></section>

<section class="dark"><div class="wrap">
<p class="eyebrow">Progress</p>
<div class="tracker"><h2>Episode 1 — coming soon</h2>
<p>No results yet. The first simulated attempt will be published here with its full methodology.</p>
<div class="bar"><span></span></div><p class="small">0 attempts published</p></div>
</div></section>

<section><div class="wrap narrow"><p class="small">All results in this series are hypothetical or simulated and have inherent limitations.
They do not represent actual trading and do not guarantee future performance. See our <a href="legal/risk-disclosure.html">risk disclosure</a>.</p></div></section>
""")

# ---------------- AI EXPERIMENT ----------------
page("ai-experiment.html", "The $200 AI Business Experiment — TradeQuant Futures",
"I gave AI $200 to build a futures trading technology business. Real capital, expenses and revenue, tracked in public.", """
<section class="hero dark"><div class="wrap">
<p class="eyebrow">Public experiment · Started December 1, 2026</p>
<h1>I gave AI $200 to build a futures trading technology business.</h1>
<p class="lead">AI agents handle research, product development, design, content and operations. The founder approves spending and major decisions. Here are the real numbers.</p>
<div class="stat-row" style="margin-top:44px">
<div class="stat"><div class="k">Starting capital</div><div class="v">$200</div></div>
<div class="stat"><div class="k">Spent to date</div><div class="v">$0</div></div>
<div class="stat"><div class="k">Revenue to date</div><div class="v">$0</div></div>
<div class="stat"><div class="k">Net profit</div><div class="v">$0</div></div></div>
<p class="small" style="margin-top:14px">Last updated December 1, 2026. Additional founder capital, if any, will be listed separately.</p>
</div></section>

<section><div class="wrap grid g2">
<div><p class="eyebrow">Ledger</p><h2>Every dollar</h2>
<table><thead><tr><th>Date</th><th>Item</th><th class="num">Amount</th></tr></thead><tbody>
<tr><td>Dec 1</td><td>Starting capital</td><td class="num">+$200.00</td></tr>
<tr><td>Dec 1</td><td>Storefront (Stan), in free trial</td><td class="num">$0.00</td></tr>
<tr><td>Dec 1</td><td>Social scheduling (Buffer, free plan)</td><td class="num">$0.00</td></tr>
<tr><td>Dec 1</td><td>Hosting and code (GitHub, free)</td><td class="num">$0.00</td></tr>
</tbody></table>
<p class="small">Payment processing fees and refunds will be recorded here as they occur.</p></div>
<div><p class="eyebrow">Timeline</p><h2>What's been built</h2>
<ul class="timeline">
<li><span class="d">Dec 1</span><br>Brand identity: name, logo, colors and typography.</li>
<li><span class="d">Dec 1</span><br>Storefront live with secure checkout and two products: the Prop Eval Risk Kit and Custom Strategy Builds.</li>
<li><span class="d">Dec 1</span><br>Instagram account set up; first educational carousel scheduled.</li>
<li><span class="d">Dec 1</span><br>Automated content engine: an agent researches, calculates, designs and schedules daily posts.</li>
<li><span class="d">Dec 1</span><br>Weekly analytics and review agents scheduled.</li>
<li><span class="d">Dec 1</span><br>This website and the free Evaluation Planner.</li>
</ul></div>
</div></section>

<section class="paper"><div class="wrap narrow"><p class="eyebrow">Rules of the experiment</p><h2>How it works</h2>
<ul class="ticks"><li>The founder approves every purchase, public commitment and permission.</li>
<li>Personal trading profits are never counted as business revenue.</li>
<li>No fake customers, testimonials or results. Failures get published too.</li>
<li>Goal: $5,000 net profit by December 31, 2026. This is a target, not a promise.</li></ul></div></section>
""")

# ---------------- RESEARCH ----------------
page("research.html", "Research — Prop Firm Drawdown, Sizing and Losing-Streak Math | TradeQuant",
"Clear explanations of trailing vs static drawdown, losing-streak probability and position sizing for futures prop firm evaluations.", """
<section class="hero dark"><div class="wrap narrow"><p class="eyebrow">Research & education</p>
<h1>The math behind passing.</h1>
<p class="lead">Plain-English explanations of the rules and numbers that decide most evaluations.</p></div></section>
<section style="padding-top:24px"><div class="wrap narrow">

<article id="drawdown"><p class="eyebrow">Rules</p><h2>Trailing vs. static drawdown, explained</h2>
<p>Your maximum loss limit is the line your account balance must never touch. How that line moves changes everything.</p>
<p><b>Static drawdown</b> never moves. Start at $50,000 with a $2,000 static limit and the line sits at $48,000 forever. Profits give you more room.</p>
<p><b>Trailing drawdown</b> follows your high-water mark upward. On a $2,000 trailing limit, if your balance peaks at $51,000 the line rises to $49,000. Your room does not grow with profits; it stays $2,000 below your best level.</p>
<p><b>End-of-day vs. intraday trailing.</b> End-of-day trailing only moves the line using closing balances. Intraday trailing moves with your peak during the day, sometimes including open profit. That means a trade that runs up and comes back can tighten your limit without you banking anything.</p>
<p>Many firms stop trailing once the line reaches your starting balance. Rules differ by firm and change often, so check your firm's current rules before you size.</p>
<div class="formula">Room left = Current balance − Current max-loss line</div>
<p>Size every trade from <i>room left</i>, not from the account size printed on the plan.</p></article>

<article id="losing-streaks"><p class="eyebrow">Probability</p><h2>Losing streaks are math, not bad luck</h2>
<p>A 45% win-rate strategy sounds like it should rarely lose six in a row. Simulation says otherwise. Over 100 trades, a streak of six or more losses showed up in about <b>73% of 200,000 simulated paths</b>.</p>
<p>That's why sizing must survive the streak you <i>will</i> see, not the one you hope to avoid. If each loss costs $170 and your drawdown is $2,000, you can absorb 11 straight losses and the 12th fails the account. On a $1,000 daily limit, 5 losses fit and the 6th ends the day.</p>
<div class="formula">Losses you can absorb = floor(Drawdown ÷ Loss per trade)</div>
<p>A losing streak doesn't make the next trade more likely to win. Each trade is independent. Sizing can't turn a negative-expectancy strategy into a positive one. It only controls how fast an edge, or the lack of one, shows up.</p>
<p class="small">Simulated result: 100 trades, 45% win rate, independent trades. Hypothetical; actual results vary.</p></article>

<article id="sizing"><p class="eyebrow">Sizing</p><h2>Position sizing for prop evaluations</h2>
<p>Start from the loss you can afford per trade, then work back to contracts:</p>
<div class="formula">Loss per contract = Stop (points) × Point value + Round-trip fees<br>Contracts = floor(Risk budget ÷ Loss per contract)</div>
<p>Example: MNQ is $2 per point. A 20-point stop costs $40 per contract, plus about $2.48 in round-trip fees, so $42.48. At 4 contracts, a full stop costs about $170.</p>
<p>A common approach is to risk a small slice of your <i>remaining</i> drawdown per trade, and to set a daily stop well inside the firm's daily limit. Then one bad day can't end the evaluation. Our free <a href="tools/eval-planner.html">Evaluation Planner</a> runs these numbers, and a simulation, for you.</p></article>

<p class="small" style="margin-top:40px">Educational content, not financial advice. Examples and simulated figures are hypothetical, have inherent limitations and do not guarantee future results. Prop firm rules change often; verify current rules with your firm. See our <a href="legal/risk-disclosure.html">risk disclosure</a>.</p>
</div></section>
""")

# ---------------- ABOUT ----------------
page("about.html", "About — TradeQuant Futures",
"TradeQuant Futures builds prop-firm-aware trading tools with transparent testing and AI-assisted operations.", """
<section class="hero dark"><div class="wrap narrow"><p class="eyebrow">About</p>
<h1>Old-world taste. Next-generation trading.</h1>
<p class="lead">TradeQuant Futures builds tools that help futures traders plan, size and execute within prop firm rules. We built it on one belief: credibility comes from transparent testing, not from claims.</p></div></section>
<section><div class="wrap grid g2">
<div><p class="eyebrow">Our standards</p><h2>How we work</h2>
<ul class="ticks"><li>Every calculation is checked, and every simulation is labeled as simulated.</li>
<li>Prop firm rules are taken from each firm's official pages and dated.</li>
<li>Strategies are tested in simulation and Market Replay before release.</li>
<li>We publish failures alongside successes.</li>
<li>We never promise passes, profits or payouts.</li></ul></div>
<div><p class="eyebrow">Transparency</p><h2>AI-assisted, human-approved</h2>
<p>TradeQuant Futures is run as a public experiment. AI agents do much of the research, software development, design and content work. The founder approves spending, products and major decisions.</p>
<p>Our upcoming brand ambassador is a <b>fictional, AI-generated character</b>. She will always be labeled as AI. She presents TradeQuant research and demonstrations and never claims personal trading results.</p>
<p>Questions? <a href="mailto:tradequantfutures@gmail.com">tradequantfutures@gmail.com</a></p></div>
</div></section>
""")

# ---------------- POSITION SIZE ----------------
page("tools/position-size.html", "Prop Firm Position Size Calculator — TradeQuant",
"Free futures position size calculator for prop firm evaluations: contracts, risk per trade and losses to failure.", """
<section class="hero dark" style="padding-bottom:56px"><div class="wrap narrow"><p class="eyebrow">Free tool</p>
<h1>Position Size Calculator</h1><p class="lead">How many contracts can your drawdown actually support?</p></div></section>
<section><div class="wrap calc">
<form id="ps" onsubmit="return false">
<label for="dd">Max drawdown ($)</label><input id="dd" type="number" value="2000" min="1" inputmode="decimal">
<label for="dl">Daily loss limit ($, 0 if none)</label><input id="dl" type="number" value="1000" min="0" inputmode="decimal">
<label for="ins">Instrument</label><select id="ins"><option value="2">MNQ: $2/pt</option><option value="20">NQ: $20/pt</option><option value="5">MES: $5/pt</option><option value="50">ES: $50/pt</option><option value="10">MGC: $10/pt</option><option value="100">GC: $100/pt</option></select>
<label for="st">Stop (points)</label><input id="st" type="number" value="20" min="0.25" step="0.25" inputmode="decimal">
<label for="fe">Round-trip fees per contract ($)</label><input id="fe" type="number" value="2.48" min="0" step="0.01" inputmode="decimal">
<label for="ls">Losses in a row to survive</label><input id="ls" type="number" value="12" min="1" inputmode="numeric">
</form>
<div class="results" aria-live="polite">
<div class="row key"><span>Max contracts</span><b id="o_c">–</b></div>
<div class="row"><span>Risk per trade</span><b id="o_r">–</b></div>
<div class="row"><span>Losses to daily limit</span><b id="o_d">–</b></div>
<div class="row"><span>Losses to account failure</span><b id="o_f">–</b></div>
<p id="o_w" class="warn"></p>
<p class="small" style="margin-top:18px">Educational estimates. Verify current rules with your firm.</p>
<div class="btns"><a class="btn ghost" href="eval-planner.html">Full evaluation plan →</a></div>
</div></div></section>
""", scripts="""<script>
(function(){var $=function(i){return document.getElementById(i)};
function f(v){return '$'+v.toLocaleString(undefined,{maximumFractionDigits:0})}
function calc(){var dd=+$('dd').value,dl=+$('dl').value,pv=+$('ins').value,st=+$('st').value,fe=+$('fe').value,ls=Math.max(1,+$('ls').value);
var per=st*pv+fe;if(!(per>0&&dd>0)){return}
var c=Math.floor(dd/(ls*per));$('o_w').textContent='';
if(c<1){$('o_w').textContent='Even 1 contract cannot survive '+ls+' straight losses at this stop. Tighten the stop, use micros, or accept fewer losses.';c=1}
var r=c*per;$('o_c').textContent=c;$('o_r').textContent=f(r);
$('o_d').textContent=dl>0?Math.floor(dl/r):'—';$('o_f').textContent=Math.floor(dd/r)}
document.querySelectorAll('#ps input,#ps select').forEach(function(e){e.addEventListener('input',calc)});calc()})();
</script>""")

# ---------------- EVAL PLANNER ----------------
page("tools/eval-planner.html", "Free Prop Firm Evaluation Planner — Sizing, Daily Stops & Pass Odds | TradeQuant",
"Free prop firm evaluation planner: recommended contracts, daily loss stop, consistency-aware profit cap and a 5,000-path Monte Carlo of your pass odds.", """
<section class="hero dark" style="padding-bottom:56px"><div class="wrap narrow"><p class="eyebrow">Free tool · Flagship</p>
<h1>Prop Firm Evaluation Planner</h1>
<p class="lead">Turn your firm's rules and your trading stats into a concrete plan: size, daily stops, a profit cap and simulated odds of passing.</p></div></section>
<section><div class="wrap calc">
<form id="ep" onsubmit="return false">
<label for="firm">Prop firm preset (evaluation rules)</label><select id="firm" aria-describedby="firmnote"><option value="custom">Custom (enter your rules)</option></select>
<p id="firmnote" class="small" aria-live="polite" style="margin:6px 0 18px;line-height:1.5">Enter your firm's current rules, or pick a preset. Presets fill the fields below; you can still edit them.</p>
<label for="acct">Account size ($)</label><input id="acct" type="number" value="50000" min="1000" step="1000" inputmode="decimal">
<label for="ddt">Drawdown type</label><select id="ddt"><option value="eod">End-of-day trailing</option><option value="intraday">Intraday trailing</option><option value="static">Static</option></select>
<label for="dd">Max drawdown ($)</label><input id="dd" type="number" value="2000" min="100" inputmode="decimal">
<label for="lock"><input id="lock" type="checkbox" checked style="width:20px;height:20px;margin-right:8px;vertical-align:middle">Trailing stops at starting balance</label>
<label for="dl">Daily loss limit ($, 0 if none)</label><input id="dl" type="number" value="1000" min="0" inputmode="decimal">
<label for="tg">Profit target ($)</label><input id="tg" type="number" value="3000" min="100" inputmode="decimal">
<label for="cr">Consistency rule (% of profit from best day, 0 if none)</label><input id="cr" type="number" value="0" min="0" max="100" inputmode="decimal">
<label for="ins">Instrument</label><select id="ins"></select>
<label for="st">Stop (points)</label><input id="st" type="number" value="20" min="0.25" step="0.25" inputmode="decimal">
<label for="fe">Round-trip fees per contract ($)</label><input id="fe" type="number" value="2.48" min="0" step="0.01" inputmode="decimal">
<label for="wr">Win rate (%)</label><input id="wr" type="number" value="45" min="1" max="99" inputmode="decimal">
<label for="rr">Reward : risk (target ÷ stop)</label><input id="rr" type="number" value="2" min="0.1" step="0.1" inputmode="decimal">
<label for="tpd">Max trades per day</label><input id="tpd" type="number" value="3" min="1" max="20" inputmode="numeric">
<label for="tol">Risk tolerance</label><select id="tol"><option value="conservative">Conservative</option><option value="balanced" selected>Balanced</option><option value="aggressive">Aggressive</option></select>
<div class="btns"><button class="btn solid" id="run" type="button">Build my plan</button></div>
</form>
<div>
<div class="results" aria-live="polite">
<div class="row key"><span>Recommended contracts</span><b id="o_c">–</b></div>
<div class="row"><span>Risk per trade</span><b id="o_r">–</b></div>
<div class="row"><span>Daily loss stop</span><b id="o_ds">–</b></div>
<div class="row"><span>Daily profit cap</span><b id="o_pc">–</b></div>
<div class="row"><span>Trades / days to target</span><b id="o_t">–</b></div>
<div class="row"><span>Losses in a row: daily stop / failure</span><b id="o_l">–</b></div>
<div class="row key"><span>Simulated pass probability</span><b id="o_p">–</b></div>
<div class="row"><span>Median days to pass (simulated)</span><b id="o_m">–</b></div>
<p id="o_w" class="warn"></p>
</div>
<div style="padding:28px 0"><p class="eyebrow">Your plan</p><p id="summary" class="lead" style="font-size:18px">Press "Build my plan."</p>
<div class="btns"><a class="btn ghost" id="share" href="#">Share your plan</a></div>
<p id="copied" class="small"></p>
<hr class="rule">
<p>Want the full spreadsheet version, or your rules coded into NinjaTrader 8?</p>
<div class="btns"><a class="btn ghost" href="../products.html#hybrid-toolkit">Plan every account: Hybrid Method Toolkit, $97</a><a class="btn ghost" href="../products.html#risk-kit">Prop Eval Risk Kit, $37</a><a class="btn ghost" href="../products.html#strategy-build">Custom Strategy Build</a></div>
<p class="small" style="margin-top:22px">Educational estimates. Simulated results do not guarantee future performance. Verify current rules with your firm.
The simulation assumes independent trades that hit either the full stop or the full target at your stated win rate; real trading includes slippage, partial exits and changing conditions. Sizing cannot create an edge.</p>
</div></div></div></section>
""", scripts="""<script src="../assets/planner.js"></script>
<script>
(function(){
var $=function(i){return document.getElementById(i)},P=window.TQPlanner,firms=[];
var initQ=new URLSearchParams(location.hash.slice(1)),pendingFirm=initQ.get('firm');
var ids=['acct','ddt','dd','dl','tg','cr','ins','st','fe','wr','rr','tpd','tol'];
Object.keys(P.INSTRUMENTS).forEach(function(k){var o=document.createElement('option');o.value=k;o.textContent=P.INSTRUMENTS[k].name;$('ins').appendChild(o)});
function m(v){return '$'+Math.round(v).toLocaleString()}
function read(){return{instrument:$('ins').value,drawdown:+$('dd').value,dailyLimit:+$('dl').value,target:+$('tg').value,consistency:+$('cr').value,
stop:+$('st').value,fees:+$('fe').value,winRate:(+$('wr').value)/100,rr:+$('rr').value,tradesPerDay:Math.max(1,Math.round(+$('tpd').value)),
tolerance:$('tol').value,drawdownType:$('ddt').value,lockAtStart:$('lock').checked,maxContracts:0,minDays:1}}
function run(){
 var x=read();if(!(x.drawdown>0&&x.target>0&&x.stop>0)){return}
 var p=P.plan(x);
 $('o_c').textContent=p.contracts+' '+x.instrument;$('o_r').textContent=m(p.risk);$('o_ds').textContent=m(p.dayStop);
 $('o_pc').textContent=p.profitCap===null?'None needed':m(p.profitCap);
 $('o_t').textContent=p.ev>0?(p.tradesNeeded+' / ~'+p.daysNeeded):'—';
 $('o_l').textContent=p.lossesToDaily+' / '+p.lossesToFail;
 var w=[];if(p.tooBig)w.push('Even 1 contract exceeds your risk budget at this stop. Consider a tighter stop or micro contracts.');
 if(p.ev<=0)w.push('At these stats the expected value per trade is negative. No sizing plan can fix that; the simulation will show mostly failures.');
 $('o_w').textContent=w.join(' ');
 $('o_p').textContent='…';$('o_m').textContent='…';
 setTimeout(function(){var s=P.simulate(x,p,{paths:5000,maxDays:60});
  $('o_p').textContent=Math.round(s.passRate*100)+'%';$('o_m').textContent=s.medianDays?s.medianDays+' days':'—';
  var tl=P.TOLERANCE[x.tolerance].label.toLowerCase();
  $('summary').textContent='Trade '+p.contracts+' '+x.instrument+' with a '+x.stop+'-point stop, risking about '+m(p.risk)+' per trade. Stop for the day after losing '+m(p.dayStop)+
   (p.profitCap!==null?', and stop adding trades once you are up '+m(p.profitCap)+' on the day to protect the consistency rule':'')+
   '. Take at most '+x.tradesPerDay+' trades a day. At a '+Math.round(x.winRate*100)+'% win rate and '+x.rr+':1 reward to risk, '+Math.round(s.passRate*100)+
   '% of 5,000 simulated evaluations passed within 60 trading days'+(s.medianDays?' (median '+s.medianDays+' days)':'')+', '+Math.round(s.failRate*100)+'% hit the drawdown, and the rest ran out of time. This is a '+tl+' plan.'+
   (function(){var ev=x.winRate*x.rr-(1-x.winRate);return ' These odds assume your stated stats: an average of '+(ev>=0?'+':'')+ev.toFixed(2)+'R per trade before fees. '+(ev<=0?'With zero or negative expectancy, no sizing plan can make passing likely.':'Use win rate and reward:risk from your own real trade history; if they are lower, your odds fall sharply.')})();
 },20);
 var q={},fv=$('firm').value;if(fv!=='custom')q.firm=fv;else if(pendingFirm)q.firm=pendingFirm;ids.forEach(function(i){q[i]=$(i).value});q.lock=$('lock').checked?1:0;
 var h='#'+new URLSearchParams(q).toString();history.replaceState(null,'',h);$('share').href=location.href;
}
function load(){if(location.hash.length>1){var q=new URLSearchParams(location.hash.slice(1));ids.forEach(function(i){if(q.has(i))$(i).value=q.get(i)});if(q.has('lock'))$('lock').checked=q.get('lock')==='1'}}
$('share').addEventListener('click',function(e){e.preventDefault();run();var u=location.href;
 if(navigator.share){navigator.share({title:'My prop firm evaluation plan',url:u}).catch(function(){})}
 else if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){$('copied').textContent='Link copied.'})}else{prompt('Copy your plan link:',u)}});
$('run').addEventListener('click',run);
var PK=['acct','ddt','dd','dl','tg','cr'],CUSTOM_NOTE=$('firmnote').textContent,cur=null;
function esc(t){var d=document.createElement('div');d.textContent=t;return d.innerHTML}
function note(f){if(!f){$('firmnote').textContent=CUSTOM_NOTE;return}
 var d=new Date(f.verified_on+'T12:00:00').toLocaleDateString('en-US',{year:'numeric',month:'long',day:'numeric'});
 $('firmnote').innerHTML='Rules verified on '+esc(d)+'. Always confirm with your firm. <a href="'+esc(f.source_url)+'" rel="noopener" target="_blank">Source</a><br>'+
  esc(f.automation)+' <a href="'+esc(f.automation_source_url)+'" rel="noopener" target="_blank">Policy</a>'+(f.note?'<br>'+esc(f.note):'')}
function apply(f){PK.forEach(function(k){if(f[k]!==undefined&&f[k]!==null)$(k).value=f[k]});$('lock').checked=f.lock===true}
function byId(id){for(var i=0;i<firms.length;i++)if(firms[i].id===id)return firms[i];return null}
fetch('../data/firms.json').then(function(r){return r.json()}).then(function(d){firms=(d&&d.firms)||[];
 firms.forEach(function(f){var o=document.createElement('option');o.value=f.id;o.textContent=f.name;$('firm').appendChild(o)});
 var f=pendingFirm?byId(pendingFirm):null;pendingFirm=null;
 if(f&&PK.every(function(j){return String($(j).value)===String(f[j])})){$('firm').value=f.id;cur=f;note(f)}
 run()}).catch(function(){});
$('firm').addEventListener('change',function(){cur=byId(this.value);note(cur);if(cur){apply(cur);run()}});
PK.concat(['lock']).forEach(function(k){$(k).addEventListener('change',function(){
 if(!cur)return;var same=PK.every(function(j){return String($(j).value)===String(cur[j])})&&$('lock').checked===(cur.lock===true);
 if(!same){$('firm').value='custom';cur=null;$('firmnote').textContent='Edited: you are now using custom rules. Verify every value with your firm.'}})});
load();run();
})();
</script>""")

# ---------------- LEGAL ----------------
LEGAL_DESC = {
    "terms.html": "Terms of use for the TradeQuant Futures website, free tools and products: educational purpose, no guarantees, licenses and liability.",
    "privacy.html": "How TradeQuant Futures handles your data: browser-only calculators, no tracking cookies, and checkout through our storefront provider.",
    "risk-disclosure.html": "Futures trading risk and hypothetical performance disclosure for TradeQuant Futures tools, simulations and research.",
    "refunds.html": "TradeQuant Futures refund policy for digital products, custom NinjaTrader 8 strategy builds and preorders.",
    "affiliate-disclosure.html": "How TradeQuant Futures discloses affiliate links and commissions in its website and content.",
}
def legal(path, title, body):
    page("legal/" + path, f"{title} — TradeQuant Futures", LEGAL_DESC[path],
         f'<section class="legal"><div class="wrap narrow"><p class="eyebrow">Legal</p><h1>{title}</h1><p class="small">Last updated December 1, 2026</p>{body}</div></section>')

legal("terms.html", "Terms of Use", f"""
<p>By using this website or purchasing from TradeQuant Futures ("we," "us"), you agree to these terms.</p>
<h2>Educational purpose</h2><p>All content, tools, calculators, simulations and products are for educational and informational purposes only. Nothing here is investment, financial, tax or legal advice, or a recommendation to buy or sell any security or futures contract. We are not a registered investment adviser, commodity trading advisor or broker.</p>
<h2>No guarantees</h2><p>We do not guarantee passing any evaluation, profitability, payouts or any trading result. Prop firm rules are set by those firms and can change at any time; you are responsible for verifying current rules.</p>
<h2>Products and licenses</h2><p>Digital products are licensed for your personal use. You may not resell, redistribute or publicly share them. Custom strategy builds are licensed to the purchasing customer. Scope, delivery and terms are confirmed at checkout.</p>
<h2>Software</h2><p>Trading software can malfunction and markets can gap. You are solely responsible for testing any strategy in simulation before use, for monitoring it, and for all trades in your accounts.</p>
<h2>Limitation of liability</h2><p>To the maximum extent permitted by law, our total liability for any claim is limited to the amount you paid us for the product concerned. We are not liable for trading losses or indirect damages.</p>
<h2>Third parties</h2><p>We are not affiliated with, endorsed by or sponsored by any proprietary trading firm, NinjaTrader or exchange. Their names are used only to describe compatibility.</p>
<h2>Contact</h2><p><a href="mailto:{EMAIL}">{EMAIL}</a></p>""")

legal("privacy.html", "Privacy Policy", f"""
<p>This site is static and sets no tracking cookies of its own. The free calculators run entirely in your browser; your inputs are not sent to us. A shared plan link keeps your inputs in the link itself.</p>
<h2>Purchases</h2><p>Checkout is handled by our storefront provider (Stan) and its payment processor. They collect the information needed to complete your order under their own privacy policies. We receive your name, email and order details to deliver the product and support you.</p>
<h2>Email</h2><p>If you join our email list, we use your address to send the content you requested and occasional product updates. You can unsubscribe at any time.</p>
<h2>Third-party services</h2><p>This site is hosted on GitHub Pages, which may log basic technical data such as IP addresses.</p>
<h2>Your requests</h2><p>To access or delete your data, email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>""")

legal("risk-disclosure.html", "Risk & Hypothetical Performance Disclosure", """
<h2>Trading risk</h2><p>Trading futures and other leveraged products involves substantial risk of loss and is not suitable for all investors. You can lose more than your initial deposit. Only risk capital should be used. Past performance, whether actual or simulated, is not indicative of future results.</p>
<h2>Hypothetical and simulated performance</h2><p>HYPOTHETICAL OR SIMULATED PERFORMANCE RESULTS HAVE CERTAIN LIMITATIONS. UNLIKE AN ACTUAL PERFORMANCE RECORD, SIMULATED RESULTS DO NOT REPRESENT ACTUAL TRADING. ALSO, SINCE THE TRADES HAVE NOT BEEN EXECUTED, THE RESULTS MAY HAVE UNDER- OR OVER-COMPENSATED FOR THE IMPACT, IF ANY, OF CERTAIN MARKET FACTORS, SUCH AS LACK OF LIQUIDITY. SIMULATED TRADING PROGRAMS IN GENERAL ARE ALSO SUBJECT TO THE FACT THAT THEY ARE DESIGNED WITH THE BENEFIT OF HINDSIGHT. NO REPRESENTATION IS BEING MADE THAT ANY ACCOUNT WILL OR IS LIKELY TO ACHIEVE PROFIT OR LOSSES SIMILAR TO THOSE SHOWN.</p>
<h2>Calculators and simulations</h2><p>Our calculators and Monte Carlo simulations use simplified assumptions you provide (win rate, reward-to-risk, stops, fees). Real trading includes slippage, partial fills, changing volatility and correlated outcomes. Results are educational estimates only.</p>
<h2>Prop firm evaluations</h2><p>Evaluation and funded-account rules belong to each firm and change frequently. Simulated accounts are not live accounts. Payouts and funding are at the sole discretion of each firm.</p>""")

legal("refunds.html", "Refund Policy", f"""
<h2>Digital products</h2><p>Because digital products are delivered instantly and can't be returned, all sales of digital products, including the Prop Eval Risk Kit, are final. If a file is damaged or doesn't arrive, email us and we will fix it or resend it.</p>
<h2>Custom strategy builds</h2><p>Custom builds follow the terms shown at checkout, including the deposit, scope and delivery timeline. Builds are coded to the rules you specify; trading performance is not guaranteed and is not grounds for a refund.</p>
<h2>Preorders</h2><p>If we offer a preorder and do not deliver by the stated date, you may request a full refund.</p>
<h2>Contact</h2><p><a href="mailto:{EMAIL}">{EMAIL}</a></p>""")

legal("affiliate-disclosure.html", "Affiliate Disclosure", """
<p>Some links on this site or in our content may be affiliate links. If you buy through them, we may earn a commission at no extra cost to you. We only mention products and services we believe are relevant to our audience, and we disclose these relationships in the content where they appear. Affiliate relationships do not change our testing methods or how we report results.</p>""")

# ---------------- FIRM PRESETS ----------------
# Source: tq-hq/research/prop_rules.json (firm-owned pages only, verified 2026-12-01).
# Inclusion rule: profit target, drawdown type + amount, daily loss limit and evaluation consistency must all be
# confirmed on the firm's own page. Plans with any of those unverified are left out, never filled from memory.
# Values are the EVALUATION stage. lock: True = trailing stops at starting balance, False = never stops in eval,
# None = lock point not verified (the planner unchecks the box, the conservative choice, and says so).
# Excluded on 2026-12-01: Apex (all plan figures unverified, site blocked); LucidFlex (DLL amount not listed);
# LucidDirect (no evaluation profit target; dynamic DLL); Alpha Futures Zero (DLL hard/soft enforcement unverified).
FIRM_INFO = {
    "Alpha Futures": ("Firm prohibits bots/algos. Signal indicators are allowed only with manual execution.",
                      "https://help.alpha-futures.com/en/articles/9508585-prohibited-trading-practices"),
    "My Funded Futures": ("Firm allows automated strategies. High-frequency trading is not allowed.",
                          "https://help.myfundedfutures.com/en/articles/8444599-fair-play-and-prohibited-trading-practices"),
    "Take Profit Trader": ("Firm prohibits bots/algos on all account types.",
                           "https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/34431153546397-TakeProfitTrader-Universal-Trading-Policies-UTP"),
    "Topstep": ("Firm allows automated strategies. New accounts run on TopstepX, not NinjaTrader 8.",
                "https://help.topstep.com/en/articles/8284097-can-automated-strategies-be-used-in-the-trading-combine-and-funded-account"),
    "Tradeify": ("Firm allows bots only with conditions: sole ownership, Tradeify-only use, no HFT.",
                 "https://help.tradeify.co/en/articles/10468318-guidelines-for-traders"),
}
VERIFIED = "2026-12-01"
_TS = "https://help.topstep.com/en/articles/8284197-trading-combine-parameters"
_MFFB = "https://myfundedfutures.com/plans/builder"
_MFFR = "https://help.myfundedfutures.com/en/articles/11802636-traders-evaluation-simplified"
_TPT = "https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/40866438124957-Classic-Plan-Overview-Specifications"
_ALPHA = "https://alpha-futures.com/how-it-works"
_TDF = "https://tradeify.co/select-plan"
#        firm, plan, acct, ddt, dd, dl, tg, cr, lock, source_url, note
_P = [
    ("Alpha Futures", "Standard", 50000, "eod", 2000, 0, 3000, 50, True, _ALPHA, None),
    ("Alpha Futures", "Standard", 100000, "eod", 3000, 0, 6000, 50, True, _ALPHA, None),
    ("Alpha Futures", "Standard", 150000, "eod", 4500, 0, 9000, 50, True, _ALPHA, None),
    ("Alpha Futures", "Advanced", 50000, "eod", 1750, 0, 4000, 40, None, _ALPHA, None),
    ("My Funded Futures", "Builder", 25000, "eod", 1000, 600, 1500, 0, True, _MFFB, "Trailing locks at start + $100; the planner rounds this to the starting balance. Daily limit is a soft pause."),
    ("My Funded Futures", "Builder", 50000, "eod", 2000, 1000, 3000, 0, True, "https://help.myfundedfutures.com/en/articles/14290805-builder-plan-50k-a-comprehensive-guide", "Trailing locks at start + $100; the planner rounds this to the starting balance. Daily limit is a soft pause."),
    ("My Funded Futures", "Builder", 100000, "eod", 3000, 1750, 6000, 0, True, _MFFB, "Trailing locks at start + $100; the planner rounds this to the starting balance. Daily limit is a soft pause."),
    ("My Funded Futures", "Builder", 150000, "eod", 4500, 2500, 9000, 0, True, _MFFB, "Trailing locks at start + $100; the planner rounds this to the starting balance. Daily limit is a soft pause."),
    ("My Funded Futures", "Pro", 50000, "eod", 2000, 0, 3000, 50, False, "https://myfundedfutures.com/plans/pro", "Trailing locks only after the first funded payout, so it never stops during the evaluation."),
    ("My Funded Futures", "Rapid", 25000, "eod", 1000, 0, 1500, 50, None, _MFFR, None),
    ("My Funded Futures", "Rapid", 50000, "eod", 2000, 0, 3000, 50, None, "https://help.myfundedfutures.com/en/articles/13134709-rapid-plan-50k-a-comprehensive-look", None),
    ("My Funded Futures", "Rapid", 100000, "eod", 3000, 0, 6000, 50, None, _MFFR, None),
    ("My Funded Futures", "Rapid", 150000, "eod", 4500, 0, 9000, 50, None, _MFFR, None),
    ("Take Profit Trader", "Classic", 25000, "eod", 1000, 0, 1500, 50, None, _TPT, None),
    ("Take Profit Trader", "Classic", 50000, "eod", 2000, 0, 3000, 50, None, _TPT, None),
    ("Take Profit Trader", "Classic", 150000, "eod", 4500, 0, 9000, 50, None, _TPT, None),
    ("Topstep", "Trading Combine", 50000, "eod", 2000, 1000, 3000, 55, True, _TS, "Daily loss limit is optional at checkout; set it to 0 if you did not choose one. Consistency is 55% of the profit target."),
    ("Topstep", "Trading Combine", 100000, "eod", 3000, 2000, 6000, 55, True, _TS, "Daily loss limit is optional at checkout; set it to 0 if you did not choose one. Consistency is 55% of the profit target."),
    ("Topstep", "Trading Combine", 150000, "eod", 4500, 3000, 9000, 55, True, _TS, "Daily loss limit is optional at checkout; set it to 0 if you did not choose one. Consistency is 55% of the profit target."),
    ("Tradeify", "Select", 25000, "eod", 1000, 0, 1500, 40, None, _TDF, None),
    ("Tradeify", "Select", 50000, "eod", 2000, 0, 3000, 40, None, _TDF, None),
    ("Tradeify", "Select", 150000, "eod", 4500, 0, 9000, 40, None, _TDF, None),
]
FIRMS = []
for firm, plan_, acct, ddt, dd, dl, tg, cr, lock, src, note in sorted(_P, key=lambda x: (x[0].lower(), x[1].lower(), x[2])):
    auto, auto_src = FIRM_INFO[firm]
    if lock is None:
        note = ((note + " ") if note else "") + "Where trailing stops is not confirmed on the firm's page, so the box is unchecked (conservative)."
    FIRMS.append({"id": f"{firm}-{plan_}-{acct // 1000}k".lower().replace(" ", "-"),
                  "name": f"{firm}: {plan_} {acct // 1000}K", "firm": firm, "plan": plan_,
                  "acct": acct, "ddt": ddt, "dd": dd, "dl": dl, "tg": tg, "cr": cr, "lock": lock,
                  "note": note, "automation": auto, "automation_source_url": auto_src,
                  "source_url": src, "verified_on": VERIFIED})
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump({"_comment": "Evaluation-stage firm presets for the Evaluation Planner. Generated by site_build.py from "
           "tq-hq/research/prop_rules.json (firm-owned pages only). Only plans with verified profit target, drawdown type "
           "and amount, daily loss limit and consistency are included. Sorted alphabetically by firm. Never fill from memory.",
           "verified_on": VERIFIED, "firms": FIRMS}, open(os.path.join(ROOT, "data", "firms.json"), "w"), indent=2)

open(os.path.join(ROOT, ".nojekyll"), "w").close()
open(os.path.join(ROOT, "CNAME"), "w").write("www.tradequantfutures.com\n")
# ---------------- SEO ----------------
open(os.path.join(ROOT, "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{SITE}/{'' if p == 'index.html' else p}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n" for p in SITEMAP) +
    "</urlset>\n")
open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
print("built")
