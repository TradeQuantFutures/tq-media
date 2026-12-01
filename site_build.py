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

TAGLINE = "Quantitative Precision. Intelligent Automation."
JOURNEY_LINE = "Pass. Protect. Scale. Automate."

# Pages that used to be generated and are now retired. The build deletes ONLY these exact files.
RETIRED_PAGES = ["ai-experiment.html"]
# Pages added to docs/ by hand. The build never writes or deletes them; it only lists them in sitemap.xml.
MANUAL_PAGES = ["research/toolkit-default-study.html"]

# Private components. Both are OFF and must stay off until real, approved content exists.
# NOTE: this repository is public, so anything in this file is readable on GitHub even when it is not rendered.
SHOW_TESTIMONIALS = False
TESTIMONIALS = [  # LAYOUT PLACEHOLDERS ONLY. Fake. Never publish. The build refuses to render any item marked placeholder.
    dict(placeholder=True, quote="PLACEHOLDER quote one. Layout test only.", name="PLACEHOLDER A", detail="Layout test", incentive=""),
    dict(placeholder=True, quote="PLACEHOLDER quote two. Layout test only.", name="PLACEHOLDER B", detail="Layout test", incentive=""),
    dict(placeholder=True, quote="PLACEHOLDER quote three. Layout test only.", name="PLACEHOLDER C", detail="Layout test", incentive=""),
]
SHOW_FOUNDER_BIO = False
FOUNDER_BIO_DRAFT = (  # DRAFT, pending founder approval of every fact. Not rendered while SHOW_FOUNDER_BIO is False.
    "TradeQuant Futures was founded by a futures trader with [PENDING FOUNDER APPROVAL: about 15 years] of market experience "
    "who builds, tests and runs her own NinjaTrader 8 strategies under prop firm rules. [PENDING: name, photo, credentials, "
    "markets traded, any registrations or affiliations.]")

NAV = [("index.html", "Home"), ("tools/eval-planner.html", "Eval Planner"), ("products.html", "Products"),
       ("case-studies.html", "Case Studies"), ("research.html", "Research"),
       ("prop-pass-experiment.html", "Prop Pass Experiment"), ("about.html", "About")]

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
<p>{TAGLINE}<br>{JOURNEY_LINE}</p>
<p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<div><h4>Explore</h4>
<a href="{r}tools/eval-planner.html">Evaluation Planner</a><a href="{r}tools/position-size.html">Position Size Calculator</a>
<a href="{r}products.html">Products</a><a href="{r}case-studies.html">Case Studies</a>
<a href="{r}research.html">Research</a><a href="{r}prop-pass-experiment.html">Prop Pass Experiment</a><a href="{r}about.html">About</a></div>
<div><h4>Legal</h4>
<a href="{r}legal/terms.html">Terms</a><a href="{r}legal/privacy.html">Privacy</a>
<a href="{r}legal/risk-disclosure.html">Risk Disclosure</a><a href="{r}legal/refunds.html">Refunds</a>
<a href="{r}legal/affiliate-disclosure.html">Affiliate Disclosure</a></div>
</div>
<p class="risk">Trading futures involves substantial risk of loss and is not suitable for every investor. Education only, not financial advice.
Hypothetical and simulated results have inherent limitations and do not represent actual trading. TradeQuant Futures is not affiliated with,
endorsed by, or sponsored by any proprietary trading firm or by NinjaTrader. © 2026 TradeQuant Futures.</p>
</div></footer>
{scripts}
</body>
</html>"""
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(html)

RISK_LINE = '<p class="small">Educational estimates. Simulated results do not guarantee future performance. Verify current rules with your firm.</p>'

_RESEARCH_ARTICLES = """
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

"""

# ---------------- SHARED COMPONENTS ----------------
HYPO_LABEL = "Hypothetical example for education. Not actual trading results."
CFTC_441 = ("HYPOTHETICAL OR SIMULATED PERFORMANCE RESULTS HAVE CERTAIN LIMITATIONS. UNLIKE AN ACTUAL PERFORMANCE RECORD, "
            "SIMULATED RESULTS DO NOT REPRESENT ACTUAL TRADING. ALSO, SINCE THE TRADES HAVE NOT BEEN EXECUTED, THE RESULTS MAY "
            "HAVE UNDER- OR OVER-COMPENSATED FOR THE IMPACT, IF ANY, OF CERTAIN MARKET FACTORS, SUCH AS LACK OF LIQUIDITY. "
            "SIMULATED TRADING PROGRAMS IN GENERAL ARE ALSO SUBJECT TO THE FACT THAT THEY ARE DESIGNED WITH THE BENEFIT OF "
            "HINDSIGHT. NO REPRESENTATION IS BEING MADE THAT ANY ACCOUNT WILL OR IS LIKELY TO ACHIEVE PROFIT OR LOSSES SIMILAR "
            "TO THOSE SHOWN.")
FOUNDING_MAILTO = f"mailto:{EMAIL}?subject=Founding%20Member"


def journey(r=""):
    """Pass. Protect. Scale. Automate. Each stage mapped to the products that serve it."""
    st = [
        ("I.", "Pass", "Size to the drawdown you have, not the target you want.",
         [(f"{r}tools/eval-planner.html", "Evaluation Planner", "Free"), (f"{r}products.html#risk-kit", "Prop Eval Risk Kit", "$37")]),
        ("II.", "Protect", "Once funded, the job changes from reaching a target to never breaching the floor.",
         [(f"{r}products.html#hybrid-toolkit", "Hybrid Method Toolkit", "$97")]),
        ("III.", "Scale", "Plan every account by its own phase and see total risk across the portfolio.",
         [(f"{r}products.html#hybrid-toolkit", "Hybrid Method Toolkit: portfolio view, up to 10 accounts", "$97"),
          (None, "Advanced plans", "Coming later")]),
        ("IV.", "Automate", "Put your rules and lockouts into NinjaTrader 8 code.",
         [(f"{r}products.html#strategy-build", "Custom NinjaTrader 8 Strategy Build", "$499"),
          (f"{r}products.html#engine", "Account Intelligence Engine", "In development")]),
    ]
    cols = ""
    for num, name, line, prods in st:
        items = "".join(
            (f'<li><a href="{h}">{t}</a><span>{p}</span></li>' if h else f'<li><b>{t}</b><span>{p}</span></li>') for h, t, p in prods)
        cols += f'<div class="stage"><span class="num">{num}</span><h3>{name}</h3><p>{line}</p><ul>{items}</ul></div>'
    return f'<div class="journey">{cols}</div>'


def chooser(r=""):
    rows = [
        ("I'm starting my first evaluation and want a plan today.", f"{r}tools/eval-planner.html", "Evaluation Planner", "Free"),
        ("I want the full sizing, losing-streak and pass-odds math for one evaluation.", f"{r}products.html#risk-kit", "Prop Eval Risk Kit", "$37"),
        ("I have a funded account, or several accounts in different phases.", f"{r}products.html#hybrid-toolkit", "Hybrid Method Toolkit", "$97"),
        ("I have tested rules and want them coded with prop-rule safeguards.", f"{r}products.html#strategy-build", "Custom NinjaTrader 8 Strategy Build", "$499"),
        ("I want automation that sizes each account from its own data.", f"{r}products.html#engine", "Account Intelligence Engine", "In development"),
    ]
    li = "".join(f'<li><span class="q">{q}</span><a class="a" href="{h}">{t} <span class="arr">→</span><small>{p}</small></a></li>' for q, h, t, p in rows)
    return f'<ul class="chooser">{li}</ul>'


def founding_members():
    return f"""<section class="paper" id="founding-members"><div class="wrap split">
<div><p class="eyebrow">Founding Members</p><h2>Help shape the tools. Tell us the truth.</h2>
<p class="lead">We are inviting a small group of early users to use our tools on their own accounts and tell us what works and what doesn't.</p></div>
<div><ul class="ticks">
<li>Founding Members receive 30% off, or free access to a tool, in exchange for honest feedback.</li>
<li>Positive, negative or neutral: all honest feedback counts. No review or rating is required.</li>
<li>We will never publish your feedback without asking first. If we do, we will say that you received a discount or free access.</li></ul>
<div class="btns"><a class="btn solid" href="{FOUNDING_MAILTO}">Apply to be a Founding Member</a></div>
<p class="small" style="margin-top:14px">Places are limited and offered at our discretion. Opens your email app.</p></div>
</div></section>"""


def testimonials_section():
    """Private component. Renders nothing unless SHOW_TESTIMONIALS is True, and never renders placeholders."""
    if not SHOW_TESTIMONIALS:
        return ""
    real = [t for t in TESTIMONIALS if not t.get("placeholder")]
    if len(real) != len(TESTIMONIALS) or not real:
        raise SystemExit("Refusing to build: SHOW_TESTIMONIALS is on but testimonials contain placeholders or are empty.")
    for t in real:
        if not t.get("incentive"):
            raise SystemExit("Refusing to build: every testimonial must state any incentive (FTC), or 'No incentive'.")
    cards = "".join(f'<figure class="quote"><blockquote>{_html.escape(t["quote"])}</blockquote><figcaption>{_html.escape(t["name"])}, '
                    f'{_html.escape(t["detail"])}<br><span class="small">{_html.escape(t["incentive"])}</span></figcaption></figure>' for t in real)
    return f"""<section><div class="wrap"><p class="eyebrow">From traders</p><h2>What users say</h2>
<div class="grid g3" style="margin-top:28px">{cards}</div>
<p class="small">Individual experiences. Not typical results and not a guarantee of any outcome.</p></div></section>"""


# Institutional Principles: text adapted from tq-hq/research/hybrid_lineage.md, section 2 (2026-12-01).
# Removed before publishing, per review: the Winton assets figures, any Tudor 1987 return, the Jones statements sourced through
# Morningstar, any Renaissance founding year, and the Renaissance paragraph itself (its classification is sourced only through
# Wikipedia, not a primary or first-hand source). Only firm-published pages and primary research are cited.
LINEAGE_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tq-hq", "research", "hybrid_lineage.md")


def src(u):
    return f' <a class="src" href="{u}" rel="noopener">[source]</a>'


PRINCIPLES_FULL = f"""<section class="dark" id="principles"><div class="wrap">
<p class="eyebrow">Institutional principles</p>
<h2>Institutional Principles. Built for the Modern Prop Trader.</h2>
<div class="split" style="align-items:start;margin-top:28px">
<div>
<p class="lead">Well-known trading firms don't agree on everything. Some are fully systematic, some are led by discretionary traders, and some run both. A shared idea runs through their published approaches: <b>people set the objectives and the limits, and process enforces them.</b> That idea is the basis of our Hybrid Quant methodology.</p>
<h3 style="font-size:24px;margin-top:30px">What the institutions publish</h3>
<p><b>Systematic.</b> Man AHL, founded in 1987, describes itself as a systematic manager that builds risk management into its models and has an independent risk team check them.{src("https://www.man.com/ahl")} David Harding founded Winton in 1997 on a scientific, systematic approach to futures.{src("https://winton.com/history")} Systematic does not mean invulnerable: edges have to be re-validated, not assumed.</p>
<p><b>Hybrid.</b> Graham Capital Management, founded by Ken Tropin in 1994, started with a quantitative program, added discretionary portfolio managers from 1998, and runs both inside one risk infrastructure.{src("https://grahamcapital.com/about-us")} At Bridgewater, Ray Dalio's written investment principles were back-tested and codified into systems that work alongside human judgment.{src("https://www.bridgewater.com/our-founder")} GIC's summary of his 2019 keynote: "The human mind understands and invents, while algorithms process and execute."{src("https://www.gic.com.sg/thinkspace/enterprise-excellence/principles-to-algos-to-success/")}</p>
<p><b>Discretionary-led.</b> Tudor Investment Corporation, founded by Paul Tudor Jones in 1980, began as a single-manager firm and now describes its flagship strategy as spanning discretionary and quantitative strategies.{src("https://www.tudor.com/")}</p>
</div>
<div>
<h3 style="font-size:24px">How the principles translate to prop trading</h3>
<ul class="ticks">
<li><b>Evaluations are a constrained optimization problem.</b> Reach a target without touching a drawdown limit, inside any minimum-day or consistency rule. Size to the drawdown that's left, not to conviction.</li>
<li><b>Trailing drawdowns call for risk budgeting.</b> Treat the buffer as a budget, planned in contracts.</li>
<li><b>Consistency rules call for daily caps.</b> A daily profit lockout is part of the rulebook, not timidity.</li>
<li><b>Account-specific sizing.</b> An evaluation, a funded account and a personal account have different drawdowns and costs of failure. They should not share one position size.</li>
<li><b>Multi-account allocation.</b> Several accounts on correlated strategies are, in effect, one larger position. Measure risk across the portfolio.</li>
<li><b>Funded-account preservation.</b> Once funded, the objective changes from pass to keep paying out.</li>
<li><b>Volatility-aware sizing.</b> Research found that cutting exposure when volatility is high improved risk-adjusted results in the portfolios studied.{src("https://www.nber.org/papers/w22208")} We treat this as a hypothesis to test in futures, not a promise.</li>
<li><b>No overrides during the session.</b> Rules set before the open are enforced while markets trade. Changes come from post-session review.</li></ul>
</div></div>
<div class="grid g2 capability" style="margin-top:44px">
<div class="card"><p class="eyebrow">Institutional inspiration</p><h3>Principles we learn from</h3>
<p>Separate signal from sizing. Give every account its own risk mandate. Measure exposure across the whole portfolio. Validate before trusting, and re-validate over time. Keep risk checks independent of the strategy.</p></div>
<div class="card"><p class="eyebrow">What TradeQuant offers today</p><h3>Our actual capabilities</h3>
<p>Planning tools: the free Evaluation Planner, the Prop Eval Risk Kit and the Hybrid Method Toolkit (spreadsheets; they plan, they don't place trades). Custom NinjaTrader 8 strategy builds with daily lockouts coded in. The Account Intelligence Engine is <b>in development</b>, not available, and not yet validated.</p></div>
</div>
<p style="margin-top:36px"><b>None of the firms or individuals named here use, endorse, sponsor or are affiliated with TradeQuant Futures.</b> Their names appear only as historical and educational context, from their own published pages. Their results do not predict ours or yours. No methodology, however disciplined, guarantees passing an evaluation, receiving a payout or making a profit.</p>
</div></section>"""

PRINCIPLES_TEASER = """<section class="dark"><div class="wrap split">
<div><p class="eyebrow">Institutional principles</p><h2>Institutional Principles. Built for the Modern Prop Trader.</h2></div>
<div><p class="lead">Well-known systematic, hybrid and discretionary firms describe a shared idea in their own published materials: people set the objectives and the limits, and process enforces them. We apply that principle to the constraints prop traders actually face: trailing drawdowns, consistency rules and accounts in different phases.</p>
<p class="small">No firm named on our site is affiliated with or endorses TradeQuant Futures.</p>
<div class="btns"><a class="btn ghost" href="about.html#principles">Read our principles</a></div></div>
</div></section>"""

# ---------------- HOME ----------------
# Headline options (see report): the strongest is live in the hero.
page("index.html", "TradeQuant Futures — Quantitative Tools for Prop Firm Futures Traders",
"Quantitative planning, risk and automation tools for prop firm futures traders on NinjaTrader 8. Pass, protect, scale and automate, one account at a time.", f"""
<section class="hero dark"><div class="wrap hero-grid">
<div>
<p class="eyebrow">TradeQuant Futures</p>
<h1>Every account has its own rules. Your plan should too.</h1>
<p class="lead">Quantitative planning, risk and automation tools for prop firm futures traders on NinjaTrader 8.</p>
<p class="tag">Pass · Protect · Scale · Automate</p>
<div class="btns"><a class="btn solid" href="tools/eval-planner.html">Plan your evaluation, free</a>
<a class="btn ghost" href="products.html">Explore the products</a></div>
</div>
<figure style="margin:0"><div class="frame"><video src="assets/strategy-replay.mp4" poster="assets/replay-poster.jpg" autoplay muted loop playsinline preload="metadata" aria-label="Animated strategy replay showing entries, exits, equity and drawdown"></video></div>
<figcaption class="caption">Hypothetical backtest. Not live trading. Sample data.</figcaption></figure>
</div></section>

<section class="statement"><div class="wrap">
<p class="eyebrow">Our approach</p>
<h2>Engineering the Next Evolution of Prop Firm Trading.</h2>
<div class="split" style="align-items:start;margin-top:24px">
<div><p class="lead">TradeQuant brings together quantitative intelligence, human insight and intelligent automation. The trader sets the objective and the limits. Our models turn each account's rules, phase and remaining drawdown into a specific plan: how much to risk, when to stop, and when to stand aside.</p>
<p>The next step, the <b>Account Intelligence Engine</b> for NinjaTrader 8, is in development. It is designed to read each account before sizing a trade. It is not yet available, and we will publish its testing before we sell it.</p></div>
<blockquote class="pull">One strategy does not fit every trader. One risk model does not fit every account.</blockquote>
</div>
<p class="tagline">{TAGLINE}</p>
</div></section>

<section class="paper"><div class="wrap">
<p class="eyebrow">{JOURNEY_LINE}</p><h2>One path, four stages.</h2>
<p class="lead">Each stage of a prop trader's journey is its own optimization problem. Our products map to each one.</p>
{journey()}
<div class="btns"><a class="btn ghost" href="products.html#chooser">Which product is right for me?</a></div>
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
<h2>Entries get the attention. Risk math decides how long you survive.</h2>
<div class="grid g3" style="margin-top:36px">
<div class="card"><span class="num">I.</span><h3>Oversizing</h3><p>Sizing for the target instead of the drawdown means one ordinary losing streak can end the account.</p></div>
<div class="card"><span class="num">II.</span><h3>Rule blind spots</h3><p>Trailing drawdown, daily limits and consistency rules interact in ways that are easy to misjudge in the moment.</p></div>
<div class="card"><span class="num">III.</span><h3>Discipline under pressure</h3><p>Revenge trades and overtrading after a loss. Systematic stops and lockouts take that decision out of the moment.</p></div>
</div></div></section>

<section><div class="wrap split">
<div><p class="eyebrow">Case studies</p><h2>Five accounts, worked through.</h2>
<p class="lead">Hypothetical educational scenarios, from a first evaluation to account-specific automation, with every fee, losing outcome and limitation shown.</p>
<div class="btns"><a class="btn solid" href="case-studies.html">Read the case studies</a></div></div>
<ul class="ticks links"><li><a href="case-studies.html#case-01">01 The Evaluation Trader</a></li><li><a href="case-studies.html#case-02">02 The Funded Trader</a></li><li><a href="case-studies.html#case-03">03 The Multi-Account Trader</a></li><li><a href="case-studies.html#case-04">04 The Advanced Prop Portfolio</a></li><li><a href="case-studies.html#case-05">05 Hybrid Quant Automation</a></li></ul>
</div></section>

{PRINCIPLES_TEASER}

{testimonials_section()}
{founding_members()}
""")

# ---------------- PRODUCTS ----------------
page("products.html", "Products — TradeQuant Futures",
"Prop firm planning tools and NinjaTrader 8 strategy builds: the Evaluation Planner, Prop Eval Risk Kit, Hybrid Method Toolkit and custom builds.", f"""
<section class="hero dark"><div class="wrap narrow"><p class="eyebrow">Products</p>
<h1>Tools built around the rules you're actually trading under.</h1>
<p class="lead">{JOURNEY_LINE} Secure checkout through our storefront. One-time prices.</p></div></section>

<section class="paper"><div class="wrap">
<p class="eyebrow">The customer journey</p><h2>{JOURNEY_LINE}</h2>
{journey()}
</div></section>

<section id="chooser"><div class="wrap narrow"><p class="eyebrow">Product guide</p><h2>Which product is right for me?</h2>
<p>Start with where you are today. Every product works alongside the free Evaluation Planner.</p>
{chooser()}
</div></section>

<section id="risk-kit" class="paper"><div class="wrap split">
<img src="assets/risk-kit.jpg" alt="Prop Eval Risk Kit" loading="lazy" width="1400" height="788">
<div><p class="eyebrow">Pass · Spreadsheet · Excel & Google Sheets</p><h2>Prop Eval Risk Kit</h2>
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

<section id="hybrid-toolkit"><div class="wrap split">
<div><p class="eyebrow">Protect · Scale · Spreadsheet · Excel, Google Sheets, LibreOffice</p><h2>Hybrid Method Toolkit</h2>
<p class="price">$97 <small>one-time · instant download</small></p>
<p>Every prop account gets its own plan, set by its phase: Evaluation, Funded, Payout or Live. Each morning the Daily Plan gives every account a TRADE, REDUCE or LOCK call with contracts, risk per trade, a daily stop and a consistency-aware profit cap.</p>
<h3 style="font-size:22px">Includes</h3>
<ul class="ticks"><li>Account Profiles for up to 10 accounts</li><li>23 firm presets with source links and verified-on dates</li><li>Consistency &amp; Payout Planner</li><li>Portfolio view: total risk, correlation warnings, fees vs. payouts ledger</li><li>Reset-or-Rebuy calculator</li></ul>
<a class="btn solid" href="{TOOLKIT_URL}" rel="noopener">Get the Toolkit, $97</a>
<p class="small" style="margin-top:14px">Digital product, final sale. Planning tool, not financial advice. Defaults checked in simulation; <a href="research/toolkit-default-study.html">see the study</a>.</p>
</div>
<img src="assets/hybrid-toolkit.png" alt="TradeQuant Hybrid Method Toolkit" loading="lazy" width="1600" height="900">
</div></section>

<section id="strategy-build" class="paper"><div class="wrap split">
<img src="assets/strategy-build.jpg" alt="Custom NinjaTrader 8 strategy build" loading="lazy" width="1400" height="788">
<div><p class="eyebrow">Automate · Service · NinjaTrader 8</p><h2>Custom NinjaTrader 8 Strategy Build</h2>
<p class="price">$499 <small>$249.50 deposit to start</small></p>
<p>Send us your trading rules. We code them as a NinjaTrader 8 strategy with prop-rule safeguards built in, then test it in
simulation and playback before delivery.</p>
<h3 style="font-size:22px">Built in</h3>
<ul class="ticks"><li>Your entries and exits, as you specify them</li><li>Daily loss and profit lockouts</li><li>Max trades per day and loss cooldowns</li><li>Session filters</li><li>Contract sizing from your account limits</li></ul>
<h3 style="font-size:22px">Compatibility</h3>
<p>NinjaTrader 8 desktop (Windows). Strategies cannot run on NinjaTrader Web or Mobile.</p>
<a class="btn solid" href="{BUILD_URL}" rel="noopener">Reserve a build slot</a>
<p class="small" style="margin-top:14px">10 build slots in December. We build and test your rules; we do not promise any trading result.</p>
</div></div></section>

<section id="engine" class="dark"><div class="wrap split">
<div><p class="eyebrow">Automate · In development</p><h2>Account Intelligence Engine</h2>
<p class="lead">A NinjaTrader 8 add-on designed so one strategy signal can be sized differently on each account, from that account's own balance, drawdown, phase and rules.</p>
<p class="badge">In development. Not yet available.</p></div>
<div><ul class="ticks"><li>Status: design and simulation stage. No version is for sale.</li>
<li>Before release: unit tests, NinjaTrader 8 playback testing and weeks of simulated forward testing, published in our research.</li>
<li>Default when data is missing or stale: no new risk.</li></ul>
<div class="btns"><a class="btn ghost" href="mailto:tradequantfutures@gmail.com?subject=Account%20Intelligence%20Engine%20waitlist">Join the waitlist</a></div>
<p class="small" style="margin-top:14px">Joining the waitlist is free and commits you to nothing. We will email you when the Engine is ready for testing.</p></div>
</div></section>

<section><div class="wrap narrow"><p class="eyebrow">Questions</p><h2>FAQ</h2>
<details><summary>How do I receive the Risk Kit or Toolkit?</summary><p>Immediately after checkout, by download link and email.</p></details>
<details><summary>Will these tools help me pass?</summary><p>They help you size and plan within your firm's rules. No tool can guarantee a pass, profits or payouts. Trading outcomes depend on your strategy and market conditions.</p></details>
<details><summary>Which firms are supported?</summary><p>The Risk Kit works with any firm. You enter that firm's current rules. Always verify the rules with your firm, because they change.</p></details>
<details><summary>Refunds?</summary><p>Digital products are final sale. Custom builds follow the terms shown at checkout. See our <a href="legal/refunds.html">refund policy</a>.</p></details>
<details><summary>Do you install the strategy for me?</summary><p>You receive the NinjaScript export plus installation instructions. Setup help is included with custom builds.</p></details>
{RISK_LINE}
</div></section>
{founding_members()}
""")

# ---------------- CASE STUDIES ----------------
# Every number comes from engine/case_studies.json, written by engine/case_studies.py (run it first).
CS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "engine", "case_studies.json")))
CA = CS["assumptions"]


def pct(x):
    if x is None:
        return "—"
    v = x * 100
    if v == 0:
        return "0%"
    if v < 1:
        return f"{v:.2f}%".replace("0.00%", "<0.01%")
    if v > 99 and v < 100:
        return f"{v:.1f}%"
    return f"{v:.0f}%"


def usd(x, d=0):
    return "—" if x is None else (f"${x:,.{d}f}" if x >= 0 else f"−${-x:,.{d}f}")


def bars(rows, segs, note=""):
    """Accessible CSS stacked bar chart. rows: [(label, [v0, v1, ...])] with values as fractions summing to ~1.
    segs: [(name, css_class)]. Every segment carries a tooltip and a visible % label when wide enough."""
    leg = "".join(f'<span><i class="sw {c}"></i>{n}</span>' for n, c in segs)
    body = ""
    for lab, vals in rows:
        cells = ""
        for (n, c), v in zip(segs, vals):
            if v <= 0:
                continue
            txt = pct(v) if v >= 0.07 else ""
            cells += f'<span class="seg {c}" style="width:{v*100:.2f}%" title="{_html.escape(lab)}: {n} {pct(v)}">{txt}</span>'
        body += f'<div class="brow"><div class="blab">{lab}</div><div class="bar2" role="img" aria-label="{_html.escape(lab)}: ' + \
                ", ".join(f"{n} {pct(v)}" for (n, _), v in zip(segs, vals)) + f'">{cells}</div></div>'
    return f'<div class="chart"><div class="legend">{leg}</div>{body}{f"<p class=small>{note}</p>" if note else ""}</div>'


def hbars(rows, unit_fmt, series, note=""):
    """Grouped horizontal bars, one or two series. rows: [(label, [v_series0, v_series1])]."""
    mx = max(v for _, vs in rows for v in vs if v is not None) or 1
    leg = "".join(f'<span><i class="sw {c}"></i>{n}</span>' for n, c in series) if len(series) > 1 else ""
    body = ""
    for lab, vs in rows:
        lines = ""
        for (n, c), v in zip(series, vs):
            w = 0 if v is None else v / mx * 100
            lines += (f'<div class="hb"><span class="seg {c}" style="width:{max(w, .6):.2f}%" title="{_html.escape(lab)}: {n} {unit_fmt(v)}"></span>'
                      f'<b>{unit_fmt(v)}</b></div>')
        body += f'<div class="brow"><div class="blab">{lab}</div><div>{lines}</div></div>'
    return f'<div class="chart">{f"<div class=legend>{leg}</div>" if leg else ""}{body}{f"<p class=small>{note}</p>" if note else ""}</div>'


OUTCOME = [("Passed", "s-gold"), ("Breached drawdown", "s-ink"), ("Not passed in time (incl. parked)", "s-open")]


def case(num, title, who, body, product_links):
    return f"""<article class="case" id="case-{num}">
<div class="case-head"><span class="cnum">{num}</span><div><p class="eyebrow">Hypothetical case study</p><h2>{title}</h2>
<p class="hypo">{HYPO_LABEL}</p></div></div>
<p class="lead">{who}</p>
{body}
<p class="small" style="margin-top:22px"><b>Relevant tools:</b> {product_links}</p>
<p class="disclaimer">{CFTC_441}</p>
</article>"""


SA, SB, SZ = CS["strategies"]["A"], CS["strategies"]["B"], CS["strategies"]["Z"]


def strat(s):
    return f"{s['p']*100:.0f}% win rate at {s['rr']:g}:1" if s["name"] != "Zero edge" else f"{s['p']*100:.1f}% win rate at 2:1"


c1 = {(o["strategy"], o["sizing"]): o for o in CS["c1"]}
C1_ROWS = [(f"{st['name']} · {sz}", [c1[(st["name"], sz)][k] for k in ("pass_", "fail", "open_")])
           for st in (SA, SB, SZ) for sz in ("Planned sizing", "Fixed 4 MNQ")]
c1_table = "".join(
    f'<tr><td>{st["name"]}</td><td>{sz}</td><td class="num">{pct(o["pass_"])}</td><td class="num">{pct(o["fail"])}</td>'
    f'<td class="num">{pct(o["open_"])}</td><td class="num">{"—" if o["median_days"] is None else int(o["median_days"])}</td>'
    f'<td class="num">{"—" if o["exp_attempts"] is None else o["exp_attempts"]}</td><td class="num">{usd(o["exp_cost_funded"])}</td></tr>'
    for st in (SA, SB, SZ) for sz in ("Planned sizing", "Fixed 4 MNQ") for o in [c1[(st["name"], sz)]])

CASE1 = case("01", "The Evaluation Trader",
    f"One $50K evaluation, one MNQ strategy. Does sizing to the drawdown help, and what does a weak strategy cost?",
    f"""<p>The trader takes a hypothetical $50K evaluation: {usd(CA['drawdown'])} end-of-day trailing drawdown, {usd(CA['daily_loss_limit'])} daily loss limit,
{usd(CA['eval_target'])} target, a {CA['eval_consistency']*100:.0f}% consistency rule and {CA['eval_days']} trading days. We simulated {CA['paths']:,} evaluations for three strategies,
each sized two ways: <b>planned sizing</b> (contracts recalculated each morning from the drawdown left, using the Hybrid Method Toolkit's default rules) and a <b>fixed 4 MNQ</b>.</p>
<p>Strategy A ({strat(SA)}) is assumed to have a positive edge of {usd(SA['ev'], 2)} per contract per trade after costs. Strategy B ({strat(SB)}) loses {usd(-SB['ev'], 2)} per contract per trade. The zero-edge strategy ({strat(SZ)}) breaks even after costs.</p>
{bars(C1_ROWS, OUTCOME, "Simulated share of 10,000 evaluations per row. Hover a segment for its value.")}
<div class="tablewrap"><table><thead><tr><th>Strategy</th><th>Sizing</th><th class="num">Passed</th><th class="num">Breached</th><th class="num">Not passed</th><th class="num">Median days</th><th class="num">Expected attempts</th><th class="num">Expected cost to funded</th></tr></thead><tbody>{c1_table}</tbody></table></div>
<h3>Costs and losing outcomes</h3>
<ul class="ticks"><li>Costs assumed: {usd(CA['eval_fee'])} per evaluation, {usd(CA['reset_fee'])} per reset, {usd(CA['activation'])} activation. Expected cost = first fee + resets until the expected pass + activation. A failed or expired attempt counts as needing a reset.</li>
<li>With Strategy B, planned sizing rarely breached but passed only {pct(c1[('Strategy B','Planned sizing')]['pass_'])} of the time; {pct(c1[('Strategy B','Planned sizing')]['stalled'])} of accounts were parked (LOCK) by the end. A parked evaluation is not money saved: the fee is spent.</li>
<li>With fixed 4 MNQ, Strategy B breached {pct(c1[('Strategy B','Fixed 4 MNQ')]['fail'])} of evaluations. The expected cost to reach funded was {usd(c1[('Strategy B','Fixed 4 MNQ')]['exp_cost_funded'])}.</li>
<li>The zero-edge strategy "passed" {pct(c1[('Zero edge','Fixed 4 MNQ')]['pass_'])} of evaluations at fixed 4 MNQ. Those passes are luck, bought by breaching {pct(c1[('Zero edge','Fixed 4 MNQ')]['fail'])} of the time.</li></ul>
<h3>What this shows, and what it doesn't</h3>
<p>With Strategy A's assumed edge, fixed 4 MNQ passed slightly more often and faster than planned sizing, at the price of a {pct(c1[('Strategy A','Fixed 4 MNQ')]['fail'])} breach rate. Planned sizing earns its keep when the edge is weak or unknown. Sizing changes how an edge, or the lack of one, plays out. It cannot create one. Strategy A's edge is an <b>assumption</b>; most traders cannot verify their own edge with this precision, and if yours is lower, these odds fall sharply.
Limitations: independent trades, a fixed stop and target, 3 trades a day, 2 ticks of slippage on stops, no news events, and simplified rules that are not any one firm's.</p>""",
    '<a href="tools/eval-planner.html">Evaluation Planner (free)</a> · <a href="products.html#risk-kit">Prop Eval Risk Kit ($37)</a>')

c2 = {(o["strategy"], o["sizing"], o["stress"]): o for o in CS["c2"]}
F_OUT = [("Reached first payout", "s-gold"), ("Breached drawdown", "s-ink"), ("Not reached in time", "s-open")]
C2_ROWS = [(f"{st['name']} · {sz}{' · gap stress' if g else ''}", [c2[(st['name'], sz, g)][k] for k in ("pass_", "fail", "open_")])
           for st in (SA, SZ) for sz in ("Planned sizing", "Fixed 2 MNQ", "Fixed 4 MNQ") for g in (False, True)]
CASE2 = case("02", "The Funded Trader",
    "A newly funded $50K account. The goal changes from reaching a target to protecting the account long enough to reach a first payout.",
    f"""<p>Hypothetical funded rules: {usd(CA['drawdown'])} end-of-day trailing drawdown that stops at start + $100, a first payout that needs {usd(CA['funded_target'])} of profit,
a {usd(CA['funded_buffer'])} buffer, a 50% consistency rule and 5 minimum days, within {CA['funded_days']} trading days. We compare planned sizing (the Toolkit's Funded and Payout rules) with fixed 2 and 4 MNQ.
"Gap stress" means 10% of losing trades slip 15 points past the stop, as on a fast news move.</p>
{bars(C2_ROWS, F_OUT, "Simulated share of 10,000 funded accounts per row.")}
<h3>Costs and losing outcomes</h3>
<ul class="ticks"><li>Fixed 4 MNQ with Strategy A breached {pct(c2[('Strategy A','Fixed 4 MNQ',False)]['fail'])} of funded accounts, and {pct(c2[('Strategy A','Fixed 4 MNQ',True)]['fail'])} under gap stress. A breached funded account typically means paying for a new evaluation and activation again: {usd(CA['eval_fee'] + CA['activation'])} at our assumed prices, plus the time to re-qualify.</li>
<li>Planned sizing breached none in this simulation, but it was slower: median {int(c2[('Strategy A','Planned sizing',False)]['median_days'])} trading days to the first payout versus {int(c2[('Strategy A','Fixed 4 MNQ',False)]['median_days'])} at fixed 4 MNQ.</li>
<li>A small fixed size can do as well when the edge is real: fixed 2 MNQ with Strategy A reached a payout in {pct(c2[('Strategy A','Fixed 2 MNQ',False)]['pass_'])} of accounts and breached {pct(c2[('Strategy A','Fixed 2 MNQ',False)]['fail'])}. The edge is the assumption doing the work.</li>
<li>With zero edge, planned sizing reached a payout in only {pct(c2[('Zero edge','Planned sizing',False)]['pass_'])} of accounts; {pct(c2[('Zero edge','Planned sizing',False)]['stalled'])} ended parked. Fixed 4 MNQ breached {pct(c2[('Zero edge','Fixed 4 MNQ',False)]['fail'])}.</li></ul>
<h3>Limitations</h3>
<p>"No breach" here is a property of the simulation's assumptions (stops honored, at most 15 points of gap). Real markets can gap further, platforms disconnect and rules change. Payouts are at each firm's discretion.</p>""",
    '<a href="products.html#hybrid-toolkit">Hybrid Method Toolkit ($97)</a>')

c3 = CS["c3"]
N_SEG = [("0 passed", "s-q0"), ("1 passed", "s-q1"), ("2 passed", "s-q2"), ("3 passed", "s-q3")]
C3_ROWS = []
for cc in c3["cases"]:
    C3_ROWS.append((f"{cc['strategy']} · same trades on all 3", [cc["correlated"][str(k)] for k in range(4)]))
    C3_ROWS.append((f"{cc['strategy']} · 3 uncorrelated strategies", [cc["independent"][str(k)] for k in range(4)]))
c3a, c3b = c3["cases"]
CASE3 = case("03", "The Multi-Account Trader",
    "Three $50K evaluations bought on the same day, all trading the same signals at 4 MNQ. Is that three chances, or one chance at triple the price?",
    f"""<p>Portfolio scaling only diversifies if the accounts don't share the same risk. Copying identical trades onto three accounts makes every path move together: all three pass, or all three fail. We compare that with an idealised case of three uncorrelated strategies that have the same individual odds, a setup few traders can actually build.</p>
{bars(C3_ROWS, N_SEG, "Number of the three evaluations that passed. Simulated: 10,000 paths for the copied case; uncorrelated case derived from the same single-account odds.")}
<div class="tablewrap"><table><thead><tr><th>Strategy</th><th class="num">Fees up front</th><th class="num">All 3 breach (copied)</th><th class="num">All 3 breach (uncorrelated)</th><th class="num">Expected passes</th><th class="num">Fees per pass</th></tr></thead><tbody>
{''.join(f'<tr><td>{cc["strategy"]}</td><td class="num">{usd(c3["fees_upfront"])}</td><td class="num">{pct(cc["p_all_breach_corr"])}</td><td class="num">{pct(cc["p_all_breach_ind"])}</td><td class="num">{cc["exp_funded"]:.2f}</td><td class="num">{usd(cc["exp_fees_per_funded"])}</td></tr>' for cc in c3["cases"])}
</tbody></table></div>
<h3>Costs and losing outcomes</h3>
<ul class="ticks"><li>With Strategy B copied, all three accounts breached together {pct(c3b['p_all_breach_corr'])} of the time: {usd(c3['fees_upfront'])} of fees lost at once, every time it happened.</li>
<li>Copying doesn't change the expected number of passes; it concentrates the outcome. The average is the same in both rows; the spread is not.</li>
<li>Even with Strategy A, copied accounts all breached together {pct(c3a['p_all_breach_corr'])} of the time, versus {pct(c3a['p_all_breach_ind'])} if they were truly independent.</li></ul>
<h3>Limitations</h3>
<p>Firms set their own rules on trading the same strategy across several accounts and on copy trading; check them before scaling. Uncorrelated strategies are an idealisation: several strategies on the same index futures are usually correlated.</p>""",
    '<a href="products.html#hybrid-toolkit">Hybrid Method Toolkit portfolio view ($97)</a>')

c4 = CS["c4"]
C4_TABLE = "".join(f'<tr><td>{x["name"]}</td><td>{x["phase"]}</td><td class="num">{usd(x["rem"])}</td><td>{x["status"]}</td><td class="num">{x["contracts"]}</td>'
                   f'<td class="num">{usd(x["risk"], 2)}</td><td class="num">{usd(x["daily_stop"], 2)}</td></tr>' for x in c4["rows"])
C4_AFTER = "".join(f'<tr><td>{x["name"]}</td><td class="num">{usd(-x["loss"], 2)}</td><td class="num">{usd(x["rem"])}</td><td>{x["status"]}</td><td class="num">{x["contracts"]}</td></tr>' for x in c4["after"])
cc4 = c4["costs"]
CASE4 = case("04", "The Advanced Prop Portfolio",
    "Five $50K accounts in different phases: three evaluations, one funded, one in its payout phase. One MNQ signal arrives. How much should each account take?",
    f"""<p>The Toolkit's Daily Plan rules size each account from its own remaining drawdown and phase. Every loss is counted at {usd(CA['loss_per_contract'], 2)} per contract: a 20-point stop, 2 ticks of slippage and $1.20 of fees.</p>
<div class="tablewrap"><table><thead><tr><th>Account</th><th>Phase</th><th class="num">Drawdown left</th><th>Plan</th><th class="num">MNQ</th><th class="num">Risk per trade</th><th class="num">Daily stop</th></tr></thead><tbody>{C4_TABLE}</tbody></table></div>
{hbars([("Same 5 MNQ copied to all 5 accounts", [c4["naive_5_each"]]), ("Account-specific plan", [c4["total_risk"]])], lambda v: usd(v, 0), [("Portfolio risk if the signal stops out", "s-gold")], "Total loss across the portfolio if the one shared signal hits its stop on every account. Computed, not simulated.")}
<h3>Losing outcome: the signal stops out everywhere</h3>
<p>Correlated accounts lose together. If this signal hits its stop on all five, the portfolio loses {usd(c4['total_risk'], 2)} under the account-specific plan, or {usd(c4['naive_5_each'], 2)} with 5 MNQ everywhere. Next morning's plan:</p>
<div class="tablewrap"><table><thead><tr><th>Account</th><th class="num">Loss</th><th class="num">Drawdown left</th><th>Plan</th><th class="num">MNQ</th></tr></thead><tbody>{C4_AFTER}</tbody></table></div>
<h3>Costs are certain; payouts are not</h3>
<p>An assumed month of running this portfolio: {cc4['new_evals']} new evaluations ({usd(cc4['eval_fees'])}), {cc4['resets']} reset ({usd(cc4['reset_fees'])}) and {cc4['activations']} activation ({usd(cc4['activation_fees'])}): <b>{usd(cc4['total'])}</b> before data and platform costs. Those costs are paid whether or not any account reaches a payout.</p>
<h3>Limitations</h3>
<p>A single snapshot with invented balances. It shows how the rules respond, not how a portfolio would perform. Payout rules, splits and timing vary by firm.</p>""",
    '<a href="products.html#hybrid-toolkit">Hybrid Method Toolkit ($97)</a> · <a href="products.html#engine">Account Intelligence Engine (in development)</a>')

c5 = CS["c5"]


def brk(v):
    if v is None:
        return "—"
    if isinstance(v, dict):
        return f"Locks after {v['lock_after']} (with {usd(v['dd_left'])} left)" if v["lock_after"] else f"Locked now ({usd(v['dd_left'])} left)"
    return f"Breach on loss {v}"


C5_ROWS = [(x["name"], [x["std_pct"], x["spec_pct"]]) for x in c5["rows"] if x["std_pct"] is not None]
C5_TABLE = "".join(
    f'<tr><td>{x["name"]}</td><td class="num">{usd(x["dd_left"]) if x["dd_left"] else "n/a (personal)"}</td>'
    f'<td class="num">{x["std_ct"]}</td><td class="num">{x["spec_ct"]}</td><td>{brk(x["std_breach"]) if x["dd_left"] else pct(x["std_live_5"]) + " of capital after 5 losses"}</td>'
    f'<td>{brk(x["spec_breach"]) if x["dd_left"] else pct(x["spec_live_5"]) + " of capital after 5 losses"}</td></tr>' for x in c5["rows"])
pol = c5["policy"]
CASE5 = case("05", "Hybrid Quant Automation",
    "One automated MNQ signal, five accounts. A standard configuration sends the same 5 contracts everywhere. An account-specific configuration sizes each account from its own state.",
    f"""<p>This is a simplified Python illustration of the account-specific idea behind our <b>Account Intelligence Engine, which is in development</b> and not available. The illustration's rules: evaluations risk up to {pol['eval_frac']*100:.0f}% of the drawdown left and size only to finish when close to target; funded accounts risk up to {pol['funded_frac']*100:.0f}% and lock below {pol['funded_min_mult']}× one contract's risk; a payout-ready account locks; a personal account risks {pol['live_pct']*100:.1f}% of capital; at most {pol['max_ct']} contracts. Sizing is re-decided before every trade.</p>
{hbars(C5_ROWS, pct, [("Standard: 5 MNQ everywhere", "s-ink"), ("Account-specific", "s-gold")], "Risk on one trade as a share of the drawdown left. Computed, not simulated.")}
<div class="tablewrap"><table><thead><tr><th>Account</th><th class="num">Drawdown left</th><th class="num">Standard MNQ</th><th class="num">Specific MNQ</th><th>Standard: consecutive full-stop losses</th><th>Account-specific</th></tr></thead><tbody>{C5_TABLE}</tbody></table></div>
<h3>Costs and losing outcomes</h3>
<ul class="ticks"><li>Each loss costs {usd(c5['loss_per_contract'], 2)} per contract including slippage and fees. On the standard configuration, the funded account with $450 left breaches on the 3rd straight loss.</li>
<li>Account-specific sizing does not avoid losses. It shrinks size as drawdown falls and parks the account before the floor, with drawdown left but no further trading. That protects the account and also stops it from recovering.</li>
<li>A payout-ready account that locks gives up any further profit that cycle by design.</li></ul>
<h3>Limitations</h3>
<p>Illustrative rule values, not a validated product. Losses are taken as an unbroken streak; real sequences mix wins and losses. Live accounts carry gap, disconnect and execution risk that no sizing rule removes.</p>""",
    '<a href="products.html#strategy-build">Custom NinjaTrader 8 Strategy Build ($499)</a> · <a href="products.html#engine">Account Intelligence Engine (in development, join the waitlist)</a>')

page("case-studies.html", "Case Studies (Hypothetical) — Prop Firm Sizing, Funded Accounts & Portfolio Scaling | TradeQuant",
"Five hypothetical educational case studies on prop firm evaluations, funded accounts, portfolio scaling and account-specific automation, with fees, losing outcomes and limitations.", f"""
<section class="hero dark"><div class="wrap narrow"><p class="eyebrow">Case studies</p>
<h1>Five accounts, worked through.</h1>
<p class="lead">Hypothetical scenarios for education, from a first evaluation to account-specific automation. Every number is computed by simulation or formula, with costs, losing outcomes and limitations shown.</p>
<p class="hypo hypo-dark">{HYPO_LABEL}</p></div></section>
<section style="padding-top:56px"><div class="wrap">
<nav class="toc" aria-label="Case studies"><a href="#case-01">01 The Evaluation Trader</a><a href="#case-02">02 The Funded Trader</a><a href="#case-03">03 The Multi-Account Trader</a><a href="#case-04">04 The Advanced Prop Portfolio</a><a href="#case-05">05 Hybrid Quant Automation</a></nav>
<details class="assume"><summary>Shared assumptions</summary>
<p>{usd(CA['account'])} account · {usd(CA['drawdown'])} {CA['drawdown_type'].lower()} · {usd(CA['daily_loss_limit'])} daily loss limit · MNQ ($2 per point) · {CA['stop_pts']:g}-point stop · {CA['slip_ticks']} ticks slippage on stops · {usd(CA['fees_rt'], 2)} round-trip fees per contract · {CA['trades_per_day']} trades a day · {CA['paths']:,} simulated paths per scenario, fixed random seed.
Fees ({usd(CA['eval_fee'])} evaluation, {usd(CA['reset_fee'])} reset, {usd(CA['activation'])} activation) are round-number assumptions, not any firm's prices. Rules are simplified and are not any one firm's. The people in these scenarios are not real.</p></details>
{CASE1}{CASE2}{CASE3}{CASE4}{CASE5}
<p class="small" style="margin-top:40px">Educational content, not financial advice. Futures trading involves substantial risk of loss. See our <a href="legal/risk-disclosure.html">risk disclosure</a>.</p>
</div></section>
""")

# ---------------- PROP PASS EXPERIMENT (research series) ----------------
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

# ---------------- RESEARCH ----------------
page("research.html", "Research — Prop Firm Drawdown, Sizing and Losing-Streak Math | TradeQuant",
"Clear explanations of trailing vs static drawdown, losing-streak probability and position sizing for futures prop firm evaluations.", """
<section class="hero dark"><div class="wrap narrow"><p class="eyebrow">Research & education</p>
<h1>The math behind passing.</h1>
<p class="lead">Plain-English explanations of the rules and numbers that decide most evaluations.</p></div></section>
<section style="padding-top:56px;padding-bottom:0"><div class="wrap narrow">
<p class="eyebrow">Studies</p>
<ul class="chooser">
<li><span class="q">Five hypothetical scenarios, from a first evaluation to account-specific automation.</span><a class="a" href="case-studies.html">Case studies <small>Hypothetical</small></a></li>
<li><span class="q">Are the Hybrid Method Toolkit's default risk settings sensible? A Monte Carlo study.</span><a class="a" href="research/toolkit-default-study.html">Default-settings study <small>Simulated</small></a></li>
<li><span class="q">Rule-aware automation on simulated evaluations, every attempt published.</span><a class="a" href="prop-pass-experiment.html">Prop Pass Experiment <small>Ongoing</small></a></li>
</ul></div></section>
<section style="padding-top:24px"><div class="wrap narrow">
""" + _RESEARCH_ARTICLES + """
<p class="small" style="margin-top:40px">Educational content, not financial advice. Examples and simulated figures are hypothetical, have inherent limitations and do not guarantee future results. Prop firm rules change often; verify current rules with your firm. See our <a href="legal/risk-disclosure.html">risk disclosure</a>.</p>
</div></section>
""")

# ---------------- ABOUT ----------------
_bio = f'<p class="founder-bio">{FOUNDER_BIO_DRAFT}</p>' if SHOW_FOUNDER_BIO else ""
page("about.html", "About — TradeQuant Futures",
"TradeQuant Futures is a founder-led quantitative trading-technology company building prop-firm-aware planning, risk and NinjaTrader 8 automation tools.", f"""
<section class="hero dark"><div class="wrap narrow"><p class="eyebrow">About</p>
<h1>Founder-led. Research-driven.</h1>
<p class="lead">TradeQuant Futures builds planning, risk and automation tools for futures traders who trade under prop firm rules. {TAGLINE}</p></div></section>

<section><div class="wrap split" style="align-items:start">
<div><p class="eyebrow">Our story</p><h2>Built from a trader's problem.</h2>
{_bio}
<p>TradeQuant began with a practical problem. The same strategy behaved very differently on an evaluation, a funded account and a personal account, because each had its own drawdown, rules and cost of failure. Most tools sized every account the same way.</p>
<p>So we started building tools that plan each account on its own terms: sizing from the drawdown that's actually left, daily stops inside the firm's limits, and lockouts that protect a funded account. The company is founder-led, and every product is designed, tested and approved by the founder before release.</p></div>
<div><p class="eyebrow">Research philosophy</p><h2>Evidence before claims.</h2>
<ul class="ticks"><li>Sizing manages risk; it cannot create an edge. We say so on every tool.</li>
<li>Evaluation and funded trading are different optimization problems, and we model them separately.</li>
<li>We test the losing cases as hard as the winning ones: losing streaks, slippage, fees, gaps and rule changes.</li>
<li>Simulated results are always labeled as simulated, with their assumptions.</li></ul></div>
</div></section>

<section class="paper"><div class="wrap"><p class="eyebrow">Testing standards</p><h2>How we work</h2>
<div class="grid g3" style="margin-top:28px">
<div class="card"><span class="num">I.</span><h3>Verified rules</h3><p>Prop firm rules come from each firm's official pages, with a source link and a verified-on date. If a rule can't be confirmed, we leave it out rather than guess.</p></div>
<div class="card"><span class="num">II.</span><h3>Checked math</h3><p>The Hybrid Method Toolkit's formulas are cross-checked against an independent Python model. Our simulations run thousands of paths with fees and slippage included.</p></div>
<div class="card"><span class="num">III.</span><h3>Tested code</h3><p>NinjaTrader 8 strategies are compiled and tested in simulation and playback before delivery. We publish failures alongside successes and never promise passes, profits or payouts.</p></div>
</div></div></section>

{PRINCIPLES_FULL}

<section><div class="wrap narrow"><p class="eyebrow">Transparency</p><h2>Our virtual presenter</h2>
<p>Some TradeQuant video content features <b>Alexa Laurent, a virtual presenter</b>. She is not a real person, does not trade, and never presents personal trading results. Content with her is labeled accordingly.</p>
<p>Questions? <a href="mailto:{EMAIL}">{EMAIL}</a></p></div></section>
{founding_members()}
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

for _p in RETIRED_PAGES:  # delete only the exact retired files; nothing else is ever removed
    _f = os.path.join(ROOT, _p)
    if os.path.exists(_f):
        os.remove(_f)
for _p in MANUAL_PAGES:  # hand-made pages: never touched, only listed in the sitemap
    if os.path.exists(os.path.join(ROOT, _p)):
        SITEMAP.append(_p)
    else:
        print("WARNING: manual page missing:", _p)
open(os.path.join(ROOT, ".nojekyll"), "w").close()
open(os.path.join(ROOT, "CNAME"), "w").write("www.tradequantfutures.com\n")
# ---------------- SEO ----------------
open(os.path.join(ROOT, "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{SITE}/{'' if p == 'index.html' else p}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n" for p in SITEMAP) +
    "</urlset>\n")
open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
print("built")
