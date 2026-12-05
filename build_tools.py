"""Free Trading Calculators hub (tools/index.html) and its calculators.

Called from site_build.py as build_tools.build(page). Math lives in docs/assets/tools.js (validated by
node tests/tools.test.js); page behaviour (hash, presets, Copy results) in docs/assets/tools-ui.js.
Firm facts for the matcher and the stacking planner come from FIRM_FACTS below, transcribed from
tq-hq/research/prop_rules.json (firm-owned pages only, verified 2026-12-01). Never fill a fact from memory:
unknown stays None and the tools say "not verified".
"""
import html as _html
import json
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs")
VERIFIED = "2026-12-01"
DISCLAIMER = "Educational estimates. Verify rules with your firm. Not financial advice."

# ---------------------------------------------------------------- firm facts (matcher + stacking)
# auto: allowed | conditional | prohibited | None. nt8: True | False | "limited" | None. static: True | False | "variant" | None.
# no_dll: True = at least one evaluation path without a hard daily loss limit. price50: list price of a 50K evaluation on the
# firm's page (None = not verified). max_funded / max_eval: published per-person caps (None = no cap published or not verified).
FIRM_FACTS = [
    dict(id="alpha", name="Alpha Futures",
         auto="prohibited", auto_note="Bots and full automation are prohibited on all account types.",
         semi="allowed", semi_note="Indicator signals are allowed if you place, monitor and manage each trade by hand.",
         nt8=False, nt8_note="NinjaTrader is no longer offered for new Alpha Futures accounts.",
         eod=True, static=False, dd_note="End-of-day trailing drawdown on all accounts.",
         no_dll=True, dll_note="Standard and Advanced evaluations have no daily loss limit.",
         price50=129, price_note="per month (Standard 50K)",
         max_funded=5, max_eval=None, max_note="5 qualified accounts on Standard; 3 if you hold an Advanced account. Excessive evaluations are prohibited.",
         copier=True, copier_note="Copy trading is allowed when one person trades their own Alpha accounts.",
         multi_firm_bot=None, multi_note=None,
         hedge="Reverse trading or hedging is prohibited in Evaluation and Qualified phases.",
         sources=[("Prohibited practices", "https://help.alpha-futures.com/en/articles/9508585-prohibited-trading-practices"),
                  ("Plans", "https://alpha-futures.com/how-it-works"),
                  ("Max allocation", "https://help.alpha-futures.com/en/articles/9492088-maximum-allocation")]),
    dict(id="apex", name="Apex Trader Funding",
         auto="prohibited", auto_note="Automation and algorithm use are prohibited.",
         semi=None, semi_note="Manual execution of indicator signals is not addressed on the page we could verify.",
         nt8=None, nt8_note="Platform support could not be verified.",
         eod=None, static=None, dd_note="Plan figures could not be verified (the firm's help pages blocked automated access).",
         no_dll=None, dll_note=None, price50=None, price_note=None,
         max_funded=None, max_eval=None, max_note="One user profile per person; per-account caps not verified.",
         copier=None, copier_note="Copying with other traders is forbidden; copying your own accounts was not verified.",
         multi_firm_bot=None, multi_note=None,
         hedge="No hedging of any kind on the same or correlated instruments.",
         sources=[("Prohibited activities", "https://apextraderfunding.com/help-center/getting-started/prohibited-activities/")]),
    dict(id="lucid", name="Lucid Trading",
         auto="allowed", auto_note="Automated systems and trade copiers are permitted; high-frequency trading is prohibited.",
         semi="allowed", semi_note="Automation is allowed, so manual execution of signals is too.",
         nt8=True, nt8_note="NinjaTrader is listed as supported on all Lucid account types (CQG).",
         eod=True, static=False, dd_note="End-of-day trailing on LucidFlex and LucidDirect.",
         no_dll=True, dll_note="LucidFlex daily limit is optional at checkout; every Lucid daily limit is a soft lock until the next session.",
         price50=None, price_note=None,
         max_funded=5, max_eval=10, max_note="Per household: 10 evaluations and 5 funded accounts; evaluation and funded combined are capped at 10.",
         copier=True, copier_note="Trade copiers are permitted.",
         multi_firm_bot=None, multi_note=None,
         hedge="Hedging is prohibited, including across your own accounts and between firms.",
         sources=[("Other activities", "https://support.lucidtrading.com/en/articles/11404728-other-activities"),
                  ("Account limits", "https://support.lucidtrading.com/en/articles/11404617-maximum-number-of-accounts"),
                  ("Hedging", "https://support.lucidtrading.com/en/articles/11404734-prohibited-hedging")]),
    dict(id="mff", name="My Funded Futures",
         auto="allowed", auto_note="Automated strategies are allowed; high-frequency trading is not.",
         semi="allowed", semi_note="Automation is allowed, so manual execution of signals is too.",
         nt8=True, nt8_note="Connects through NinjaTrader Desktop (My NinjaTrader connection).",
         eod=True, static=False, dd_note="End-of-day trailing on Builder, Rapid and Pro evaluations.",
         no_dll=True, dll_note="Rapid and Pro have no daily loss limit (a Rapid EOD variant offers an optional soft-pause limit); Builder has a soft-pause daily limit.",
         price50=153, price_note="for Builder 50K (Rapid and Pro prices not verified)",
         max_funded=5, max_eval=10, max_note="5 funded if all are 25K/50K, 3 if any is 100K/150K; Builder 50K allows 1, Rapid 25K/50K allow 3.",
         copier=True, copier_note="Copy trading across your own accounts is allowed on all account types.",
         multi_firm_bot=None, multi_note=None,
         hedge="Hedging is prohibited in any form, including correlated products such as NQ against MNQ.",
         sources=[("Fair play", "https://help.myfundedfutures.com/en/articles/8444599-fair-play-and-prohibited-trading-practices"),
                  ("Account limits", "https://help.myfundedfutures.com/en/articles/16498635-moving-from-evaluation-to-sim-funded-account"),
                  ("Copy trading", "https://help.myfundedfutures.com/en/articles/10771500-copy-trading-at-myfundedfutures"),
                  ("Rapid EOD with DLL", "https://help.myfundedfutures.com/en/articles/18337038-rapid-eod-with-dll-a-detailed-look")]),
    dict(id="tpt", name="Take Profit Trader",
         auto="prohibited", auto_note="Bots, algos and automated execution are not permitted on any account.",
         semi=None, semi_note="All trades must be placed manually; indicator signals are not addressed separately.",
         nt8=True, nt8_note="NinjaTrader is supported through the CQG data feed.",
         eod=True, static=False, dd_note="End-of-day trailing in the Test; intraday trailing in PRO; end-of-day in PRO+.",
         no_dll=True, dll_note="The Classic plan has no daily loss limit.",
         price50=170, price_note="per month (Classic 50K)",
         max_funded=3, max_eval=None, max_note="Conflicting firm pages: TPT Terms of Service say 3 active PRO/PRO+ accounts at once (extras queue) and up to 6 passed Tests activated per rolling 30 days; the TPT FAQ says 5 PRO accounts. We use the lower number until TPT clarifies.",
         copier="conditional", copier_note="Copiers are allowed on your own accounts with approved copiers only.",
         multi_firm_bot=None, multi_note=None,
         hedge="You may not trade accounts you own or control in opposite directions.",
         sources=[("Trading policies", "https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/34431153546397-TakeProfitTrader-Universal-Trading-Policies-UTP"),
                  ("Multiple accounts", "https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/15172695563933-Rules-for-Multiple-Accounts"),
                  ("Copier policy", "https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/34431176505245-Trade-Copier-Policy")]),
    dict(id="topstep", name="Topstep",
         auto="allowed", auto_note="Bots are allowed through the TopstepX/ProjectX API (no HFT; run from your own device, no VPS/VPN). Live Funded Accounts cannot trade via the API; third-party apps are at your own risk.",
         semi="allowed", semi_note="Automation is allowed, so manual execution of signals is too.",
         nt8=False, nt8_note="New Trading Combines run on TopstepX; NinjaTrader 8 is not available for new accounts.",
         eod=True, static="variant", dd_note="End-of-day trailing max loss; static-loss Combine variants exist only where the account parameters say so.",
         no_dll=True, dll_note="The daily loss limit is optional at checkout and is a soft pause, not a failure.",
         price50=49, price_note="per month, plus a $149 activation fee on the standard path",
         max_funded=5, max_eval=None, max_note="Up to 5 active Express Funded Accounts; no limit on Combine purchases.",
         copier=True, copier_note="The TopstepX trade copier is allowed across your own Combine and Express Funded accounts (up to $750K buying power), not on Live Funded Accounts. Coordinated trading with others is prohibited.",
         multi_firm_bot=None, multi_note=None,
         hedge="Cross-account hedging is prohibited.",
         sources=[("Automation (API)", "https://help.topstep.com/en/articles/11187768-topstepx-api-access"),
                  ("Combine parameters", "https://help.topstep.com/en/articles/8284197-trading-combine-parameters"),
                  ("Hedging", "https://help.topstep.com/en/articles/13747047-understanding-hedging")]),
    dict(id="tradeify", name="Tradeify",
         auto="conditional", auto_note="Bots are allowed only if you are the sole owner, use them only at Tradeify, and they are not HFT.",
         semi="allowed", semi_note="Personal bots are allowed with conditions, so manual execution of signals is too.",
         nt8="limited", nt8_note="NinjaTrader is available only at the Elite Live stage, not for Select evaluations.",
         eod=True, static=False, dd_note="End-of-day trailing on the Select plan.",
         no_dll=True, dll_note="The Select evaluation has no daily loss limit (the funded Daily path has one).",
         price50=165, price_note="one-time (Select 50K)",
         max_funded=5, max_eval=None, max_note="Max 5 simulated funded accounts across all types, also per household; one Tradeify user account per person and household.",
         copier="conditional", copier_note="Copying your own accounts only where the help center permits; never with other people.",
         multi_firm_bot=False, multi_note="Tradeify does not allow using the same bot across multiple firms.",
         hedge="Hedging is prohibited, including positions spread across several of your accounts.",
         sources=[("Guidelines", "https://help.tradeify.co/en/articles/10468318-guidelines-for-traders"),
                  ("Select plan", "https://tradeify.co/select-plan"),
                  ("Funded trader agreement", "https://tradeify.co/funded-trader-agreement")]),
]
for _f in FIRM_FACTS:
    _f["verified_on"] = VERIFIED


# ---------------------------------------------------------------- html helpers
def esc(s):
    return _html.escape(str(s), quote=True)


def jsdata(obj):
    return json.dumps(obj, separators=(",", ":")).replace("</", "<\\/")


def field(name, label, value, step="any", hint=None, minv="0", mode="decimal"):
    h = f'<label for="{name}">{label}</label><input id="{name}" name="{name}" type="number" value="{value}" step="{step}"' \
        f'{f" min={chr(34)}{minv}{chr(34)}" if minv is not None else ""} inputmode="{mode}">'
    if hint:
        h += f'<p class="hint">{hint}</p>'
    return h


def seg(name, label, opts, value):
    items = "".join(f'<input type="radio" id="{name}_{v}" name="{name}" value="{v}"{" checked" if v == value else ""}>'
                    f'<label for="{name}_{v}">{t}</label>' for v, t in opts)
    return f'<fieldset class="seg"><legend>{label}</legend><div class="seg-ctl">{items}</div></fieldset>'


def select(name, label, opts, value):
    o = "".join(f'<option value="{v}"{" selected" if str(v) == str(value) else ""}>{t}</option>' for v, t in opts)
    return f'<label for="{name}">{label}</label><select id="{name}" name="{name}">{o}</select>'


def preset_select(default_note):
    return (f'<label for="preset">Firm preset (optional)</label><select id="preset"><option value="custom">Custom (enter your rules)</option></select>'
            f'<p id="presetnote" class="hint" aria-live="polite" data-default="{esc(default_note)}">{esc(default_note)}</p>')


INSTR_OPTS = [(k, n) for k, n in [("MNQ", "MNQ · Micro Nasdaq · $2/pt"), ("NQ", "NQ · E-mini Nasdaq · $20/pt"),
                                  ("MES", "MES · Micro S&amp;P · $5/pt"), ("ES", "ES · E-mini S&amp;P · $50/pt"),
                                  ("MYM", "MYM · Micro Dow · $0.50/pt"), ("YM", "YM · E-mini Dow · $5/pt"),
                                  ("MGC", "MGC · Micro Gold · $10/pt"), ("GC", "GC · Gold · $100/pt"),
                                  ("MCL", "MCL · Micro Crude · $100/pt"), ("CL", "CL · Crude Oil · $1,000/pt")]]

CTA = {
    "risk-kit": ("../products.html#risk-kit", "Prop Eval Risk Kit, $37"),
    "hybrid-toolkit": ("../products.html#hybrid-toolkit", "Hybrid Method Toolkit, $97"),
    "strategy-build": ("../products.html#strategy-build", "Custom Strategy Build"),
}


def words(html_text):
    t = re.sub(r"<[^>]+>", " ", html_text)
    return len(re.findall(r"[A-Za-z0-9$%][\w$%.,'’/+−-]*", t))


def tool_page(page_fn, path, title, desc, eyebrow, h1, lead, form, explainer, faqs, cta_key, cta_text, init_js, extra_scripts=""):
    n = words(explainer)
    assert 200 <= n <= 400, f"{path}: explainer has {n} words (need 200-400)"
    href, label = CTA[cta_key]
    faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{a}</p></details>" for q, a in faqs)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in faqs]}
    app = {"@context": "https://schema.org", "@type": "WebApplication", "name": h1, "applicationCategory": "FinanceApplication",
           "operatingSystem": "Any (browser)", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
           "url": "https://www.tradequantfutures.com/" + path}
    head = (f'<link rel="stylesheet" href="../assets/tools.css">\n<script type="application/ld+json">{jsdata(ld)}</script>\n'
            f'<script type="application/ld+json">{jsdata(app)}</script>')
    body = f"""
<section class="hero dark tq-hero"><div class="wrap narrow"><p class="eyebrow"><a href="index.html">Trading Calculators</a> · {eyebrow}</p>
<h1>{h1}</h1><p class="lead">{lead}</p></div></section>
<section class="tq-tool"><div class="wrap calc">
<form id="f" novalidate>{form}</form>
<div class="tq-out">
<div class="results" id="res" aria-live="polite"></div>
<div class="tq-actions"><button type="button" class="btn solid" id="copy">Copy results</button><button type="button" class="btn ghost" id="link">Copy link</button></div>
<p class="tq-disc">{DISCLAIMER}</p>
<div class="tq-cta"><p class="eyebrow">Go further</p><p>{cta_text}</p><a class="btn ghost" href="{href}">{label} →</a></div>
</div></div></section>
<section class="tq-explain paper"><div class="wrap narrow">
<article>{explainer}</article>
<h2 class="tq-faq-h">Questions</h2>{faq_html}
<p class="tq-disc" style="margin-top:28px">{DISCLAIMER}</p>
<p class="small"><a href="index.html">← All trading calculators</a></p>
</div></section>
"""
    scripts = (f'<script src="../assets/tools.js"></script>\n<script src="../assets/tools-ui.js"></script>\n{extra_scripts}'
               f'<script>\n(function(){{var T=window.TQTools;{init_js}}})();\n</script>')
    page_fn(path, title, desc, body, extra_head=head, scripts=scripts)


def presets_script(firms):
    return f"<script>window.TQ_PRESETS={jsdata(firms)};</script>\n"


# ---------------------------------------------------------------- pages
def build(page_fn):
    firms_path = os.path.join(ROOT, "data", "firms.json")
    presets = json.load(open(firms_path))["firms"] if os.path.exists(firms_path) else []
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    json.dump({"_comment": "Firm-level rule facts for the Prop Firm Account Matcher and Account Stacking Planner. Generated by "
               "build_tools.py from tq-hq/research/prop_rules.json (firm-owned pages only). null = not verified. Never fill from memory.",
               "verified_on": VERIFIED, "firms": FIRM_FACTS}, open(os.path.join(ROOT, "data", "firm_rules.json"), "w"), indent=2)
    ps = presets_script(presets)

    # 1. Position size ------------------------------------------------------
    form = (preset_select("Optional: fills the drawdown with your plan's max loss. Use your remaining room if you are already in drawdown.") +
            select("ins", "Instrument", INSTR_OPTS, "MNQ") +
            seg("mode", "Risk per trade in", [("usd", "Dollars"), ("pct", "% of drawdown")], "usd") +
            field("risk", "Risk per trade ($ or %)", 250, hint="In % mode this is the share of the drawdown below.") +
            field("room", "Drawdown room left ($)", 2000, hint="Current balance minus your max-loss line.") +
            seg("unit", "Stop measured in", [("pts", "Points"), ("ticks", "Ticks")], "pts") +
            field("stop", "Stop distance", 20) +
            field("slip", "Slippage (ticks per round trip)", 1, hint="Total ticks lost on entry plus exit.") +
            field("feeMicro", "Fees per micro, round trip ($)", 1.5, hint="Commission plus exchange fees. Edit to your firm's schedule.") +
            field("feeMini", "Fees per mini, round trip ($)", 5) +
            field("cap", "Max contracts allowed (0 = no cap)", 0, step="1", mode="numeric") +
            field("accts", "Accounts copying this trade", 1, step="1", minv="1", mode="numeric",
                  hint="Using a trade copier? Enter how many accounts take the same signal to see the total loss if the stop hits."))
    exp = """<h2>How the position size calculator works</h2>
<p>Every futures contract moves a fixed number of dollars per point. A stop is therefore a dollar amount per contract, and the number of contracts is simply how many of those losses fit inside the risk you chose.</p>
<div class="formula">Loss per contract = Stop (pts) × Point value + Slippage (ticks) × Tick value + Round-trip fees<br>Risk budget = $ risk, or % × Drawdown room<br>Contracts = floor(Risk budget ÷ Loss per contract)</div>
<p>Example: MNQ pays $2 per point and $0.50 per tick. A 20-point stop with one tick of slippage and $1.50 of fees costs $42 per contract. A $250 budget fits 5 contracts, and a full stop costs $210. The calculator always rounds down: rounding up quietly raises your risk.</p>
<h3>Points or ticks</h3>
<p>Tick sizes differ by market: 0.25 for NQ and ES, 1.0 for YM, 0.10 for gold and 0.01 for crude oil. Ticks are converted with Stop (pts) = Ticks × Tick size, so a 40-tick NQ stop is 10 points.</p>
<h3>Micro or mini</h3>
<p>Each micro is one-tenth of its mini: MNQ $2 vs NQ $20, MES $5 vs ES $50, MYM $0.50 vs YM $5, MGC $10 vs GC $100, MCL $100 vs CL $1,000 per point. If your budget cannot cover one mini, micros are the only honest way to size the trade. If it covers several minis, minis usually cost less in fees for the same exposure, and a mini-plus-micros mix can use the budget more fully.</p>
<h3>Copying one trade to several accounts</h3>
<p>A trade copier sends the same signal, size and stop to every follower account. That makes the accounts one position split into pieces, not separate bets: when the stop hits, each account takes the same loss at the same moment. With the example above copied to 5 accounts, that is 25 MNQ in total and $1,050 lost if the stop hits. Whether you may copy at all, with which copier and into how many accounts depends on the firm, so check its rules first in the <a href="prop-firm-matcher.html">Prop Firm Matcher</a> and size the whole fleet in the <a href="account-stacking-planner.html">Account Stacking Planner</a>.</p>
<h3>Why size from drawdown room</h3>
<p>On a prop account the limit that matters is the distance to your max-loss line, not the account size on the plan. Sizing from a percentage of the room left means your risk shrinks after losses and you can survive the losing streak you will eventually see.</p>"""
    faqs = [("How many MNQ contracts can I trade on a 50K prop account?",
             "It depends on your stop and your risk, not the account size. With a $2,000 drawdown, a 12.5% risk budget ($250) and a 20-point stop, about 5 MNQ fit once fees and one tick of slippage are included."),
            ("Should I include slippage in position sizing?",
             "Yes. Stops are market orders when they trigger, and fast markets fill worse. One or two ticks per round trip is a sensible starting assumption; check your own fills in NinjaTrader 8 trade performance."),
            ("Is 1 NQ the same as 10 MNQ?",
             "The dollar exposure per point is the same ($20). Fees usually differ: ten micro round trips typically cost more than one mini round trip, and some firms cap micros and minis separately."),
            ("If I copy this trade to 5 accounts, what is my risk?",
             "Five times the single-account loss, all at once. In the example of 5 MNQ with a $42 loss per contract, each account risks $210, so 5 copied accounts lose $1,050 together if the stop hits. Enter your account count in the calculator to see your own total.")]
    tool_page(page_fn, "tools/position-size.html",
              "Futures Position Size Calculator: NQ, MNQ, ES, MES, GC, YM, CL | TradeQuant",
              "Free futures position size calculator for prop traders: risk in $ or % of drawdown, stops in points or ticks, fees, slippage and a micro-vs-mini suggestion.",
              "Position size", "Position Size Calculator",
              "Contracts from your real risk: dollars or % of drawdown, stops in points or ticks, with fees and slippage counted.",
              form, exp, faqs, "risk-kit",
              "The Prop Eval Risk Kit adds losing-streak survival tables and pass-odds estimates to this sizing math, in Excel or Google Sheets.",
              "TQUI.init({presets:window.TQ_PRESETS,presetMap:{room:function(f){return f.dd}},compute:function(v){return T.views.pos(v)}});",
              ps)

    # 2. Drawdown / trailing floor -------------------------------------------
    form = (preset_select("Optional: fills drawdown type, size and lock from verified evaluation rules.") +
            seg("type", "Drawdown type", [("eod", "EOD trailing"), ("intraday", "Intraday trailing"), ("static", "Static")], "eod") +
            field("start", "Starting balance ($)", 50000) +
            field("dd", "Max drawdown ($)", 2000) +
            field("hwm", "High-water mark ($)", 51200, hint="EOD: your highest end-of-day balance. Intraday: your highest balance, including open profit if your firm counts it.") +
            field("bal", "Current balance ($)", 50800) +
            seg("lock", "Trail stops at a lock level", [("yes", "Yes"), ("no", "No")], "yes") +
            field("lockOff", "Lock level above starting balance ($)", 0, minv=None, hint="0 = the floor stops at the starting balance. Some plans lock at start + $100."))
    exp = """<h2>How trailing drawdown floors work</h2>
<p>Your max-loss line, or floor, is the balance you must never touch. How it moves depends on the drawdown type, and the right number to watch is the room between your balance and that floor.</p>
<div class="formula">Static floor = Start − Max drawdown<br>Trailing floor = max(Start − Max drawdown, min(Peak − Max drawdown, Lock level))<br>Room left = Current balance − Floor<br>Trail stops when Peak = Lock level + Max drawdown</div>
<p><b>Static</b> floors never move, so every dollar of profit adds room. <b>Trailing</b> floors follow your peak up and keep your room capped at the max drawdown until they lock.</p>
<p><b>End-of-day trailing</b> uses your highest closing balance. The floor only moves after the session closes, so the calculator also shows where it will sit tomorrow if you close at today's balance. <b>Intraday trailing</b> moves with your highest balance during the session, and on many plans that includes open profit. A trade that runs $600 in your favour and comes back to breakeven can raise the floor by $600 while you bank nothing.</p>
<p>Example: a $50,000 account with a $2,000 end-of-day trail that locks at the starting balance. After a best close of $51,200 the floor is $49,200. At a $50,800 balance you have $1,600 of room, and the trail stops for good once a close reaches $52,000.</p>
<p>Firms define the lock differently: at the starting balance, at start plus $100, or only after a payout. Pick a preset or enter your firm's exact lock level, and confirm how your firm counts open profit.</p>"""
    faqs = [("What is the difference between EOD and intraday trailing drawdown?",
             "End-of-day trailing moves the floor only from closing balances. Intraday trailing moves it with your highest balance during the session, often including unrealized profit, so it can tighten even when you close flat."),
            ("When does a trailing drawdown stop trailing?",
             "On plans with a lock, when your peak reaches the lock level plus the max drawdown. With a $2,000 drawdown that locks at a $50,000 start, the floor stops once your peak reaches $52,000."),
            ("How much room do I have left?",
             "Room left is your current balance minus the floor. Size your trades from that number, not from the account size.")]
    tool_page(page_fn, "tools/drawdown-calculator.html",
              "Trailing Drawdown Calculator: EOD vs Intraday vs Static Floor | TradeQuant",
              "Free trailing drawdown calculator: find your max-loss floor, room left and when the trail stops for EOD, intraday and static prop firm drawdowns.",
              "Drawdown", "Trailing Drawdown Calculator",
              "Where is your max-loss line right now, how much room is left, and when does the trail stop?",
              form, exp, faqs, "risk-kit",
              "The Prop Eval Risk Kit turns your room left into a position size and a losing-streak survival table.",
              "TQUI.init({presets:window.TQ_PRESETS,presetMap:{type:function(f){return f.ddt},start:function(f){return f.acct},dd:function(f){return f.dd},"
              "lock:function(f){return f.lock===true?'yes':'no'},lockOff:function(f){return f.note&&/start \\+ \\$100/.test(f.note)?100:0}},"
              "presetExtra:function(f){return f.lock===true?'':'Lock not confirmed for this plan, so it is set to No (the conservative choice).'},"
              "onPreset:function(f,form){if(f){form.elements.hwm.value=f.acct;form.elements.bal.value=f.acct}},"
              "compute:function(v){return T.views.dd(v)}});",
              ps)

    # 3. Daily loss lockout ----------------------------------------------------
    form = (preset_select("Optional: fills the firm's daily loss limit. Plans with no limit show 0; enter your own daily max instead.") +
            field("dll", "Daily loss limit ($)", 1000, hint="Your firm's limit, or your own daily max if the plan has none.") +
            field("buf", "Your buffer (% of the limit held back)", 20, hint="Room for slippage and a stop that fills late.") +
            field("room", "Remaining drawdown ($, 0 to skip)", 0, hint="If this is smaller than the daily limit, it becomes the real limit.") +
            field("risk", "Loss per trade at full stop ($)", 170, hint="Contracts × (stop × point value + fees + slippage).") +
            field("tpd", "Max trades per day", 3, step="1", minv="1", mode="numeric"))
    exp = """<h2>How a personal daily lockout is set</h2>
<p>A firm's daily loss limit is the line that ends your day or your account. Your personal lockout sits inside it, so a late fill or a gap never turns a bad day into a broken rule.</p>
<div class="formula">Binding limit = min(Daily limit, Remaining drawdown)<br>Lockout = Binding limit × (1 − Buffer %)<br>Losses before lockout = floor(Lockout ÷ Loss per trade)<br>Loss that hits the limit = ceil(Binding limit ÷ Loss per trade)<br>Worst day = min(Losses before lockout, Trades per day) × Loss per trade</div>
<p>Example: a $1,000 daily limit with a 20% buffer gives an $800 lockout. At $170 per full loss, four losses ($680) fit, and the fifth would cross $800, so you stop after the fourth. The firm's limit would be hit on loss number six ($1,020). Under your rules the worst day is $680, leaving $320 of cushion for slippage.</p>
<p>If you also cap trades at three per day, the cap ends the day first and your worst day becomes $510. That is fine: whichever rule triggers first wins.</p>
<p>When your remaining drawdown is smaller than the daily limit, the drawdown is the real limit. A $1,000 daily limit means nothing if only $700 separates you from the max-loss line, so the calculator uses the smaller number.</p>
<p>A lockout only works if it is enforced. In NinjaTrader 8 that means a strategy or account-level rule that flattens and blocks new orders when the loss is reached, not a sticky note on the monitor.</p>"""
    faqs = [("What should my daily loss lockout be on a prop account?",
             "Set it inside the firm's limit with a buffer, commonly 10% to 30%, and inside your remaining drawdown. Then make sure your loss per trade lets at least two or three full losses fit."),
            ("Why not just use the firm's daily loss limit?",
             "Stops can fill worse than planned and some firms measure open losses in real time. A buffer keeps one bad fill from becoming a rule breach."),
            ("How many losing trades before I should stop for the day?",
             "floor(Lockout ÷ Loss per trade). With an $800 lockout and $170 per loss, stop after four losses.")]
    tool_page(page_fn, "tools/daily-loss-lockout.html",
              "Daily Loss Limit Lockout Calculator for Prop Traders | TradeQuant",
              "Free daily loss lockout calculator: set a personal lockout inside your prop firm's daily loss limit and see how many losses until it hits.",
              "Daily lockout", "Daily Loss Lockout Calculator",
              "Set a personal stop-for-the-day level inside your firm's limit, and know exactly how many losses it allows.",
              form, exp, faqs, "strategy-build",
              "A Custom NinjaTrader 8 Strategy Build codes your daily lockout, trade cap and loss cooldowns into the strategy itself.",
              "TQUI.init({presets:window.TQ_PRESETS,presetMap:{dll:function(f){return f.dl}},"
              "presetExtra:function(f){return f.dl>0?'':'This plan has no firm daily limit: enter your own daily max.'},"
              "compute:function(v){return T.views.lock(v)}});",
              ps)

    # 4. Consistency ------------------------------------------------------------
    form = (preset_select("Optional: fills the consistency % and profit target from verified evaluation rules.") +
            seg("def", "Rule definition", [("total", "Best day ≤ X% of total profit"), ("target", "Best day ≤ X% of target")], "total") +
            field("pct", "Consistency rule (%)", 40) +
            field("target", "Profit target ($, 0 if none)", 3000) +
            field("total", "Total profit so far ($)", 1800, minv=None) +
            field("best", "Best day so far ($)", 900) +
            field("cap", "Your daily profit cap ($, 0 to skip)", 500))
    exp = """<h2>How consistency rules work</h2>
<p>A consistency rule limits how much of your profit can come from one day. Firms phrase it two ways, and the difference changes your plan.</p>
<p><b>Best day ≤ X% of total profit.</b> The finish line moves. If your best day is $900 under a 40% rule, you need at least $900 ÷ 0.40 = $2,250 of total profit before that day qualifies, and never less than the target.</p>
<div class="formula">Minimum total = max(Target, Best day ÷ X%)<br>Max profit today = max(X% × Target, Best day)<br>Still to earn = Minimum total − Profit so far</div>
<p>A day up to the max keeps the finish line where it is. A bigger day becomes your new best day and pushes the required total higher.</p>
<p><b>Best day ≤ X% of the profit target.</b> The cap is fixed. On a $3,000 target with a 55% rule, no single day may exceed $1,650. Some firms raise the target to Best day ÷ X% when you go over; others treat it as a breach.</p>
<div class="formula">Max profit today = X% × Target<br>Days at your cap = ceil(Still to earn ÷ min(Daily cap, Max profit today))</div>
<p>Example: a 40% total-profit rule, $3,000 target, $1,800 earned and a $900 best day. The minimum total stays $3,000, $1,200 is left, and any day up to $1,200 is safe. With a $500 daily cap that takes three more days.</p>
<p>Check your firm's exact wording: whether "profit" means net of losing days, whether the check runs at pass time or at payout, and whether going over fails the account or just moves the target.</p>"""
    faqs = [("How do I calculate a prop firm consistency rule?",
             "For a best-day-of-total rule, divide your best day by the percentage: that is the minimum total profit you need. For a best-day-of-target rule, multiply the target by the percentage: that is the largest day allowed."),
            ("What happens if my best day breaks the consistency rule?",
             "It depends on the firm. Some raise the required profit, some delay a payout until the ratio is met, and some fail the evaluation. Read your firm's current rule page."),
            ("Should I use a daily profit cap?",
             "A cap below the max allowed day keeps one big day from moving your finish line. It costs nothing on average days and protects you on outlier days.")]
    tool_page(page_fn, "tools/consistency-rule-calculator.html",
              "Prop Firm Consistency Rule Calculator: Best Day % of Total or Target | TradeQuant",
              "Free consistency rule calculator: minimum total profit, max profit allowed today and days needed, for best-day-of-total and best-day-of-target rules.",
              "Consistency", "Consistency Rule Calculator",
              "How much more do you need, how big can today be, and how many days will it take at your cap?",
              form, exp, faqs, "hybrid-toolkit",
              "The Hybrid Method Toolkit applies a consistency-aware profit cap to every account in its Daily Plan, across evaluation, funded and payout phases.",
              "TQUI.init({presets:window.TQ_PRESETS,presetMap:{pct:function(f){return f.cr},target:function(f){return f.tg}},"
              "presetExtra:function(f){return f.cr>0?(f.firm==='Topstep'?'Topstep measures the best day against the profit target.':'Check whether this firm measures the best day against total profit or the target.'):'This plan has no evaluation consistency rule.'},"
              "onPreset:function(f,form){if(f&&f.firm==='Topstep'){form.elements.def.value='target'}},"
              "compute:function(v){return T.views.cons(v)}});",
              ps)

    # 5. Payout eligibility -------------------------------------------------------
    form = (field("start", "Starting balance ($)", 50000) +
            field("bal", "Current balance ($)", 52600) +
            field("buffer", "Required buffer above start ($)", 2100, hint="Balance that must remain after the payout, above the start. 0 if none.") +
            field("req", "Payout you want to request ($)", 500) +
            field("minReq", "Minimum payout request ($, 0 if none)", 500) +
            field("daysNeed", "Trading days required", 5, step="1", mode="numeric") +
            field("daysHave", "Trading days completed", 6, step="1", mode="numeric") +
            field("pdNeed", "Qualifying profit days required", 5, step="1", mode="numeric") +
            field("pdHave", "Qualifying profit days completed", 4, step="1", mode="numeric", hint="Days that met your firm's minimum daily profit.") +
            field("pct", "Consistency rule (%, 0 if none)", 50) +
            field("cycle", "Profit this payout cycle ($)", 2600, minv=None) +
            field("best", "Best day this cycle ($)", 1100))
    exp = """<h2>How the payout checker works</h2>
<p>Funded accounts usually attach several conditions to a payout. Missing one delays the request, so the checker tests each condition you enter and lists the exact gap for any that fail.</p>
<div class="formula">Buffer level = Start + Required buffer<br>Max withdrawable = max(0, Balance − Buffer level)<br>Days gap = Required − Completed<br>Consistency passes when Best day ≤ X% × Cycle profit<br>Cycle profit needed = Best day ÷ X%</div>
<p><b>Trading days and profit days.</b> Many firms count total trading days, and some also count winning days above a minimum, such as $150 or more. Enter only days that meet your firm's definition.</p>
<p><b>Buffer.</b> Some plans require the balance to stay a set amount above the start after the withdrawal. On a $50,000 account with a $2,100 buffer, nothing is withdrawable below $52,100. At $52,600 the most you can take is $500.</p>
<p><b>Minimum request.</b> If the withdrawable amount is below the firm's minimum, you are not ready, even if every other check passes.</p>
<p><b>Consistency.</b> With a 50% rule and a $1,100 best day, the cycle needs at least $2,200 of profit. At $2,600 it passes.</p>
<p>The example on this page fails one check: four qualifying days out of five. One more qualifying day makes it ready.</p>
<p>Rules vary widely: some firms cap each payout, limit how often you can request, or count calendar days instead of trading days. Treat this as a checklist, then confirm eligibility on your firm's dashboard before you request.</p>"""
    faqs = [("When am I eligible for a prop firm payout?",
             "When every condition on your plan is met at once: trading or profit days, balance above any buffer, a request at or above the minimum, and any consistency rule. The checker lists each one."),
            ("What is a payout buffer?",
             "An amount your balance must keep above the starting balance after the withdrawal. Only the profit above Start + Buffer is withdrawable."),
            ("How much profit do I need to pass a consistency check?",
             "Divide your best day by the rule percentage. A $1,100 best day under a 50% rule needs $2,200 of cycle profit.")]
    tool_page(page_fn, "tools/payout-eligibility.html",
              "Prop Firm Payout Eligibility Checker | TradeQuant",
              "Free prop firm payout eligibility checker: trading days, profit days, buffer, minimum request and consistency in one ready / not-ready checklist.",
              "Payout", "Payout Eligibility Checker",
              "Enter your plan's payout conditions and your numbers. Get a ready or not-ready checklist with every gap spelled out.",
              form, exp, faqs, "hybrid-toolkit",
              "The Hybrid Method Toolkit's Consistency &amp; Payout Planner tracks these conditions for up to 10 accounts.",
              "TQUI.init({compute:function(v){return T.views.pay(v)}});")

    # 6. Prop firm matcher ----------------------------------------------------------
    form = (seg("exec", "How do you trade?", [("auto", "Automated"), ("semi", "Signals, manual entry"), ("manual", "Manual")], "auto") +
            seg("nt8", "Must the firm support NinjaTrader 8?", [("yes", "Yes"), ("no", "No")], "yes") +
            seg("dd", "Drawdown preference", [("eod", "EOD trailing"), ("static", "Static"), ("any", "No preference")], "eod") +
            seg("dll", "Daily loss limit", [("none", "Prefer none"), ("any", "Don't mind")], "any") +
            select("budget", "Budget per 50K evaluation", [(0, "No limit"), (100, "Up to $100"), (150, "Up to $150"), (250, "Up to $250")], 0) +
            select("accts", "Funded accounts at one firm", [(1, "1"), (3, "2 to 3"), (5, "4 to 5"), (6, "6 or more")], 3) +
            seg("copier", "Copy trades across your accounts?", [("yes", "Yes"), ("no", "No")], "yes") +
            seg("multi", "Run the same bot at other firms too?", [("yes", "Yes"), ("no", "No")], "no"))
    exp = """<h2>How the matcher ranks firms</h2>
<p>The matcher compares your answers with rules we verified on each firm's own pages. It ranks strictly by rule fit. Price, popularity and any affiliate relationship play no part in the order, and no result links to a referral offer.</p>
<div class="formula">Each answer scores: Fit = 2, Partial = 1, Not verified = 0, Conflict = blocks the match<br>Fit score = Points earned ÷ (2 × Questions that apply)<br>Order: no conflicts first, then fit score, then fewest unverified rules</div>
<p><b>Conflicts</b> are hard rule clashes. Examples: you trade with a bot and the firm bans automation, or you need NinjaTrader 8 and the firm no longer offers it for new accounts. A firm with any conflict drops below every firm without one, however well it scores elsewhere.</p>
<p><b>Partial</b> means the rule allows what you want with conditions: bots allowed only if you own the code and use it at that firm alone, or a copier allowed only from an approved list.</p>
<p><b>Not verified</b> means the firm's pages did not confirm the fact, or blocked access when we checked. It never counts against a firm, but it never counts for one either.</p>
<p>Budget uses the list price of a 50K evaluation shown on the firm's site on the verified date. Promotions change weekly and some firms bill monthly, so a price above your budget is a partial fit, not a conflict.</p>
<p>Firms update rules often. Use the ranking to build a shortlist, then read each firm's current rules, especially automation, platforms, account limits and hedging, before you buy.</p>"""
    faqs = [("Which prop firms allow automated trading on NinjaTrader 8?",
             "Of the firms we researched, My Funded Futures and Lucid Trading allow automation and support NinjaTrader. Tradeify allows bots with conditions but offers NinjaTrader only at its Elite Live stage. Verify before you buy."),
            ("Does the ranking depend on affiliate commissions?",
             "No. The order comes only from how each firm's verified rules fit your answers. Results contain no referral links."),
            ("Why is a firm marked not verified?",
             "The fact was not confirmed on the firm's own pages when we checked, or the site blocked access. Treat it as unknown and ask the firm.")]
    match_js = ("var F=window.TQ_FIRMS,E=TQUI.esc;var MK={'2':['ok','✓'],'1':['part','~'],'0':['unk','?'],'-1':['no','✕']};"
                "TQUI.init({compute:function(v){var R=T.matchFirms(v,F),h='<ol class=\"tq-match\">',tx=[];"
                "R.forEach(function(r,i){var cls=r.conflicts?'no':(r.unknown?'unk':'ok');"
                "h+='<li class=\"'+cls+'\"><div class=\"mh\"><span class=\"rk\">'+(i+1)+'</span><b>'+E(r.name)+'</b><span class=\"vd\">'+E(r.verdict)+'</span></div>';"
                "h+='<div class=\"fitbar\"><span style=\"width:'+Math.round(r.fit*100)+'%\"></span></div><ul>';"
                "tx.push((i+1)+'. '+r.name+': '+r.verdict+' ('+Math.round(r.fit*100)+'% fit)');"
                "r.crit.forEach(function(c){var m=MK[String(c.score)];h+='<li class=\"'+m[0]+'\"><span class=\"mk\">'+m[1]+'</span><span><b>'+E(c.name)+'.</b> '+E(c.why||'')+'</span></li>';tx.push('   '+m[1]+' '+c.name+': '+(c.why||''))});"
                "h+='</ul><p class=\"src\">Sources: '+r.firm.sources.map(function(s){return '<a href=\"'+E(s[1])+'\" rel=\"noopener\" target=\"_blank\">'+E(s[0])+'</a>'}).join(' · ')+' · verified '+E(r.firm.verified_on)+'</p></li>'});"
                "h+='</ol>';var top=R.filter(function(r){return !r.conflicts});"
                "return{rows:[['Firms without a rule conflict',String(top.length)+' of '+R.length,1],['Top match',top.length?top[0].name:'None',1]],"
                "note:top.length?'Ranked by rule fit only. Verify each rule on the firm\\'s site before you buy.':'No researched firm fits every answer. Relax one requirement or check firms we have not covered.',"
                "html:h,text:[''].concat(tx)}}});")
    tool_page(page_fn, "tools/prop-firm-matcher.html",
              "Prop Firm Account Matcher: Automation, NinjaTrader 8, Drawdown | TradeQuant",
              "Free prop firm matcher: answer a few questions on automation, NinjaTrader 8, drawdown, budget and account count, and see firms ranked by verified rule fit.",
              "Firm matcher", "Prop Firm Account Matcher",
              "Eight questions. Firms ranked strictly by how their verified rules fit the way you trade, with the reason for every score.",
              form, exp, faqs, "risk-kit",
              "Picked a shortlist? The Prop Eval Risk Kit sizes your trades and daily stops for that firm's drawdown and daily limit.",
              match_js, f"<script>window.TQ_FIRMS={jsdata(FIRM_FACTS)};</script>\n")

    # 7. Account stacking ----------------------------------------------------------
    firm_opts = [(f["id"], f["name"]) for f in FIRM_FACTS] + [("other", "Other firm")]
    caps = {f["id"]: {"name": f["name"], "max_funded": f["max_funded"], "max_eval": f["max_eval"]} for f in FIRM_FACTS}
    caps["other"] = {"name": "Other firm", "max_funded": None, "max_eval": None}
    form = ('<div id="rowsui"></div><button type="button" class="btn ghost tq-add" id="addrow">+ Add accounts</button>'
            '<input type="hidden" name="rows" id="rows" value="mff,funded,MNQ,3,4,500,strategy;lucid,eval,NQ,2,1,600,strategy;lucid,funded,MES,1,4,400,strategy">' +
            field("budget", "Your max total loss per day, all accounts ($, 0 to skip)", 3000))
    exp = """<h2>Running several accounts is portfolio risk</h2>
<p>Each prop account has its own rules, but your capital, your strategy and the market are shared. When the same signal runs on every account, the accounts are not independent bets. They are one position split into pieces, and they tend to have their bad days together.</p>
<div class="formula">Total daily risk = Σ (Accounts × Daily stop per account)<br>Exposure per point = Σ (Accounts × Contracts × Point value), grouped by underlying<br>Micro-equivalents = Exposure per point ÷ Micro point value</div>
<p>Example: three accounts trading 4 MNQ with a $500 daily stop, two accounts trading 1 NQ with $600, and one account trading 4 MES with $400. If all of them hit their stops on the same day, the total loss is $3,100. The two Nasdaq rows are one exposure: 3 × 4 × $2 + 2 × 1 × $20 = $64 per Nasdaq point, or 32 MNQ-equivalents.</p>
<p><b>Same underlying.</b> NQ and MNQ, ES and MES, YM and MYM, GC and MGC, CL and MCL track the same index or commodity. Count them together. Nasdaq, S&amp;P and Dow futures also tend to move together intraday, so three index symbols are not three uncorrelated bets.</p>
<p><b>Account limits.</b> Each firm publishes a maximum number of evaluation and funded accounts. The planner compares your rows with the limits we verified and flags any row above them.</p>
<p><b>Hedging is banned.</b> Holding long on one account and short on another of the same or a correlated market is prohibited at every firm we researched, including across your own accounts and, at some firms, across firms. This planner treats opposite positions as a red flag. It is a tool for sizing total risk, not for working around firm rules.</p>"""
    faqs = [("How much total risk am I taking across multiple prop accounts?",
             "Add up each account's daily stop. If the same strategy runs on all of them, assume they can all hit it on the same day, because they often do."),
            ("Are NQ and MNQ positions on different accounts separate risks?",
             "No. They track the same index, so their dollar exposure adds up. Firms also treat NQ against MNQ as the same underlying for hedging rules."),
            ("Can I go long on one prop account and short on another?",
             "No. Cross-account hedging is prohibited at every firm we researched and can lead to closed accounts or voided payouts.")]
    hedge_html = "".join(f'<li><b>{esc(f["name"])}:</b> {esc(f["hedge"])} <a class="src" href="{esc(dict(f["sources"]).get("Hedging", f["sources"][0][1]))}" rel="noopener" target="_blank">Source</a></li>' for f in FIRM_FACTS)
    stack_js = ("var CAPS=window.TQ_CAPS,FO=window.TQ_FIRMOPTS,INS=Object.keys(T.SPECS),E=TQUI.esc,M=T.money;"
                "var hid=document.getElementById('rows'),box=document.getElementById('rowsui');"
                "function parse(){return (hid.value||'').split(';').filter(Boolean).map(function(s){var p=s.split(',');return{firm:p[0]||'other',stage:p[1]||'funded',ins:p[2]||'MNQ',n:p[3]||1,qty:p[4]||1,stop:p[5]||0,dir:p[6]||'strategy'}})}"
                "function ser(R){hid.value=R.map(function(r){return [r.firm,r.stage,r.ins,r.n,r.qty,r.stop,r.dir].join(',')}).join(';')}"
                "function opt(list,v){return list.map(function(o){return '<option value=\"'+E(o[0])+'\"'+(String(o[0])===String(v)?' selected':'')+'>'+E(o[1])+'</option>'}).join('')}"
                "function draw(){var R=parse();box.innerHTML=R.map(function(r,i){return '<fieldset class=\"acct\" data-i=\"'+i+'\"><legend>Row '+(i+1)+'</legend>'+"
                "'<label>Firm<select data-k=\"firm\">'+opt(FO,r.firm)+'</select></label>'+"
                "'<label>Stage<select data-k=\"stage\">'+opt([['eval','Evaluation'],['funded','Funded']],r.stage)+'</select></label>'+"
                "'<label>Instrument<select data-k=\"ins\">'+opt(INS.map(function(k){return[k,k]}),r.ins)+'</select></label>'+"
                "'<label>Accounts<input data-k=\"n\" type=\"number\" min=\"0\" step=\"1\" inputmode=\"numeric\" value=\"'+E(r.n)+'\"></label>'+"
                "'<label>Contracts each<input data-k=\"qty\" type=\"number\" min=\"0\" step=\"1\" inputmode=\"numeric\" value=\"'+E(r.qty)+'\"></label>'+"
                "'<label>Daily stop each ($)<input data-k=\"stop\" type=\"number\" min=\"0\" inputmode=\"decimal\" value=\"'+E(r.stop)+'\"></label>'+"
                "'<label>Direction<select data-k=\"dir\">'+opt([['strategy','Follows strategy'],['long','Long'],['short','Short']],r.dir)+'</select></label>'+"
                "'<button type=\"button\" class=\"rm\" data-rm=\"'+i+'\" aria-label=\"Remove row '+(i+1)+'\">Remove</button></fieldset>'}).join('')}"
                "function sync(){var R=[];box.querySelectorAll('fieldset.acct').forEach(function(fs){var r={};fs.querySelectorAll('[data-k]').forEach(function(e){r[e.getAttribute('data-k')]=e.value});R.push(r)});ser(R)}"
                "var ui;box.addEventListener('input',function(e){e.stopPropagation();sync();ui.render()});box.addEventListener('change',function(e){e.stopPropagation();sync();ui.render()});"
                "box.addEventListener('click',function(e){var i=e.target.getAttribute('data-rm');if(i===null)return;var R=parse();R.splice(+i,1);ser(R);draw();ui.render()});"
                "document.getElementById('addrow').addEventListener('click',function(){var R=parse();R.push({firm:'mff',stage:'funded',ins:'MNQ',n:1,qty:2,stop:400,dir:'strategy'});ser(R);draw();ui.render()});"
                "ui=TQUI.init({onLoad:function(){draw()},compute:function(v){var o=T.stack(parse(),CAPS,v.budget),h='',tx=[];"
                "h+='<div class=\"tq-tbl\"><table><thead><tr><th>Underlying</th><th class=\"num\">Accts</th><th class=\"num\">$/pt</th><th class=\"num\">Micro-eq</th><th class=\"num\">Day risk</th></tr></thead><tbody>';"
                "o.groups.forEach(function(g){h+='<tr><td>'+E(g.name)+'</td><td class=\"num\">'+g.accounts+'</td><td class=\"num\">'+M(g.dpp)+'</td><td class=\"num\">'+(Math.round(g.microEq*10)/10)+'</td><td class=\"num\">'+M(g.risk)+'</td></tr>';tx.push(g.name+': '+g.accounts+' accounts, '+M(g.dpp)+' per point, day risk '+M(g.risk))});"
                "h+='</tbody></table></div><div class=\"tq-tbl\"><table><thead><tr><th>Firm</th><th>Stage</th><th class=\"num\">Accts</th><th class=\"num\">Limit</th></tr></thead><tbody>';"
                "o.firms.forEach(function(f){h+='<tr'+(f.over?' class=\"over\"':'')+'><td>'+E(f.name)+'</td><td>'+E(f.stage)+'</td><td class=\"num\">'+f.count+'</td><td class=\"num\">'+(f.max===null||f.max===undefined?'n/v':f.max)+'</td></tr>';tx.push(f.name+' '+f.stage+': '+f.count+(f.max!=null?' of '+f.max+' allowed':''))});"
                "h+='</tbody></table><p class=\"tq-mini\">n/v: no published limit verified. Funded limits can depend on account size; see each firm.</p></div>';"
                "o.hedges.forEach(function(x){h+='<p class=\"warn hedge\">'+E(x)+'</p>'});"
                "var rows=[['Total risk if every account hits its daily stop',M(o.total),1]];if(o.budget)rows.push(['Share of your daily limit',T.pct(o.used)]);"
                "return{rows:rows,html:h,warn:o.warnings,text:[''].concat(tx,o.hedges),note:'Assumes the worst realistic day: correlated accounts all stop out together.'}}});")
    stack_extra = (f"<script>window.TQ_CAPS={jsdata(caps)};window.TQ_FIRMOPTS={jsdata(firm_opts)};</script>\n")
    tool_page(page_fn, "tools/account-stacking-planner.html",
              "Prop Account Stacking & Rotation Planner: Total Risk Across Accounts | TradeQuant",
              "Free multi-account planner for prop traders: total daily risk across accounts, same-underlying exposure, firm account limits and hedging warnings.",
              "Multi-account", "Account Stacking &amp; Rotation Planner",
              "Several accounts, one market. See your total risk on a bad day, your combined exposure per point, and each firm's account limits.",
              form + f'<div class="tq-hedge"><p class="eyebrow">Hedging rules we verified</p><ul>{hedge_html}</ul></div>',
              exp, faqs, "hybrid-toolkit",
              "The Hybrid Method Toolkit's portfolio view tracks total risk, correlation warnings and fees against payouts for up to 10 accounts.",
              stack_js, stack_extra)

    # Hub ---------------------------------------------------------------------------
    tools = [
        ("eval-planner.html", "Flagship", "Evaluation Planner", "Contracts, daily stop, consistency-aware profit cap and a 5,000-path simulation of your pass odds."),
        ("position-size.html", "Sizing", "Position Size Calculator", "Contracts for NQ, MNQ, ES, MES, YM, MYM, GC, MGC, CL and MCL from $ or % risk, with fees, slippage and a micro-vs-mini suggestion."),
        ("drawdown-calculator.html", "Drawdown", "Trailing Drawdown Calculator", "Your floor, room left and when the trail stops, for end-of-day, intraday and static drawdowns."),
        ("daily-loss-lockout.html", "Daily risk", "Daily Loss Lockout Calculator", "A personal lockout inside the firm's daily limit, and how many full losses it allows."),
        ("consistency-rule-calculator.html", "Consistency", "Consistency Rule Calculator", "Minimum total, max profit today and days needed, for best-day-of-total and best-day-of-target rules."),
        ("payout-eligibility.html", "Payouts", "Payout Eligibility Checker", "A ready / not-ready checklist for days, profit days, buffer, minimum request and consistency."),
        ("prop-firm-matcher.html", "Firms", "Prop Firm Account Matcher", "Firms ranked strictly by verified rule fit for automation, NinjaTrader 8, drawdown, budget and account count."),
        ("account-stacking-planner.html", "Portfolio", "Account Stacking &amp; Rotation Planner", "Total risk across accounts, same-underlying exposure, firm account limits and hedging warnings."),
    ]
    cards = "".join(f'<a class="tq-card" href="{h}"><span class="num">{i:02d} · {e}</span><h3>{t}</h3><p>{d}</p><span class="go">Open →</span></a>'
                    for i, (h, e, t, d) in enumerate(tools, 1))
    hub_faqs = [("Are these trading calculators free?", "Yes. Every calculator runs in your browser with no sign-up, and your inputs stay in the page link."),
                ("Which prop firms do the presets cover?", "Evaluation presets cover plans whose rules we verified on the firm's own pages, with a source link and verified-on date for each. Always confirm current rules with your firm."),
                ("Can I share my results?", "Yes. Every calculator keeps your inputs in the URL. Use Copy link to share the exact scenario, or Copy results for a plain-text summary.")]
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in hub_faqs]}
    body = f"""
<section class="hero dark tq-hero"><div class="wrap narrow"><p class="eyebrow">Free tools</p>
<h1>Trading Calculators</h1>
<p class="lead">Prop rule math for futures traders: sizing, drawdown floors, daily lockouts, consistency, payouts, firm fit and multi-account risk. Fast, private and free.</p></div></section>
<section><div class="wrap"><div class="tq-hub">{cards}</div>
<p class="tq-disc" style="margin-top:36px">{DISCLAIMER}</p></div></section>
<section class="paper"><div class="wrap narrow">
<h2>Built on the rules, not on hope</h2>
<p>Each calculator shows its formulas, so you can check the math yourself. Firm presets come only from rules we verified on each firm's own pages, with a source link and the date we checked. Nothing you type leaves your browser, and every result can be shared as a link.</p>
<h2 class="tq-faq-h">Questions</h2>{"".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in hub_faqs)}
<div class="btns"><a class="btn ghost" href="../products.html#risk-kit">Prop Eval Risk Kit, $37</a><a class="btn ghost" href="../products.html#hybrid-toolkit">Hybrid Method Toolkit, $97</a><a class="btn ghost" href="../products.html#strategy-build">Custom Strategy Build</a></div>
</div></section>
"""
    page_fn("tools/index.html", "Free Trading Calculators for Prop Futures Traders | TradeQuant",
            "Free futures trading calculators: position size, trailing drawdown, daily loss lockout, consistency rule, payout eligibility, prop firm matcher and multi-account risk.",
            body, extra_head=f'<link rel="stylesheet" href="../assets/tools.css">\n<script type="application/ld+json">{jsdata(ld)}</script>')
