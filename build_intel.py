"""Prop Firm Intelligence Center, Deals page and Research & Insights. Called from site_build.py:

    import build_intel; build_intel.build(page)

Inputs (all in this repo, so any agent can rebuild):
  engine/prop_rules_snapshot.json  copy of tq-hq/research/prop_rules.json (firm-owned pages only, verified 2026-12-01).
                                   Refresh with:  python3 build_intel.py --sync
  engine/intel_research.json       every simulated/computed article number, written by  python3 engine/intel_research.py
  docs/data/affiliates.json        outbound links (hand-maintained; see tq_affiliates.py)
  docs/data/firms.json             Planner presets (written by site_build.py before this runs)
  intel_firms.py                   per-firm copy, quotes (15-word cap) and curated funded-rule rows
Rules: never order anything by commission; anything not confirmed on a firm page shows "Not verified — check the firm's site".
"""
import html, json, math, os, re, shutil, sys

import intel_firms as F
import tq_affiliates as A

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "docs")
SITE = "https://www.tradequantfutures.com"
SNAP = os.path.join(HERE, "engine", "prop_rules_snapshot.json")
RESEARCH_SRC = os.path.join(HERE, "..", "tq-hq", "research", "prop_rules.json")
PUBLISHED = "2026-12-01"
UNVH, UNV = F.UNVH, F.UNV

ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": "TradeQuant Futures", "url": SITE + "/",
       "logo": SITE + "/assets/apple-touch-icon.png", "email": "tradequantfutures@gmail.com",
       "sameAs": ["https://www.instagram.com/tradequantfutures", "https://www.tiktok.com/@tradequantfutures",
                  "https://www.youtube.com/@tradequantfutures"]}
DISCLAIMER = ('<p class="small intel-disc">Educational information, not financial advice. Prop firm rules change often; '
              'confirm every rule on the firm\'s own site before you buy or trade. TradeQuant Futures is not affiliated with, '
              'endorsed by or sponsored by any firm named here. Trading futures involves substantial risk of loss.</p>')


def poss(name):
    return name + ("'" if name.endswith("s") else "'s")


def esc(s):
    return html.escape(str(s), quote=True)


def money(x, d=0):
    return f"${x:,.{d}f}"


def pct(x, d=0):
    return f"{x * 100:.{d}f}%"


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def crumbs(items):
    """items: [(path or None, label)]. Returns (visible html, JSON-LD dict)."""
    depth = items[-1][0].count("/") if items[-1][0] else 0
    r = "../" * depth
    vis = " <span aria-hidden=true>/</span> ".join(
        (f'<a href="{r}{"" if p == "index.html" else ""}{p}">{esc(t)}</a>' if i < len(items) - 1 else f"<span>{esc(t)}</span>")
        for i, (p, t) in enumerate(items))
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": t, "item": SITE + "/" + ("" if p == "index.html" else p)}
        for i, (p, t) in enumerate(items)]}
    return f'<nav class="crumbs" aria-label="Breadcrumb">{vis}</nav>', data


def faq_block(faqs):
    body = "".join(f"<details><summary>{esc(qq)}</summary><p>{esc(a)}</p></details>" for qq, a in faqs)
    data = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": qq, "acceptedAnswer": {"@type": "Answer", "text": a}} for qq, a in faqs]}
    return f'<h2 id="faq">Frequently asked questions</h2>{body}', data


def table(head, rows, cls="", caption=""):
    th = "".join(f'<th scope="col">{h}</th>' for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    cap = f"<caption>{caption}</caption>" if caption else ""
    return unv_legend(f'<div class="tablewrap"><table class="{cls}">{cap}<thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>')


LEGEND = f'<p class="small unv-legend"><span class="unv">Not verified</span> = {UNV}.</p>'


def unv_legend(h):
    """Inside tables, unconfirmed cells use the compact label; one legend line under the table gives the full wording."""
    h = h.replace(UNVH, F.UNVT)
    return h + LEGEND if F.UNVT in h else h


def article_ld(path, headline, desc, section):
    return {"@context": "https://schema.org", "@type": "Article", "headline": headline, "description": desc,
            "datePublished": PUBLISHED, "dateModified": PUBLISHED, "author": {"@id": SITE + "/#org"},
            "publisher": ORG, "mainEntityOfPage": SITE + "/" + path, "image": SITE + "/assets/og.jpg",
            "articleSection": section, "inLanguage": "en"}


# ------------------------------------------------------------------ data
def load_rules():
    return json.load(open(SNAP, encoding="utf-8"))


RULES = load_rules()
RES = json.load(open(os.path.join(HERE, "engine", "intel_research.json"), encoding="utf-8"))
VERIFIED = RULES["verified_on"]


def recs(prefix):
    return [r for r in RULES["records"] if r["firm"].startswith(prefix)]


def size_k(r):
    m = re.match(r"(\d+)K", r["account_size"])
    return int(m.group(1)) if m else 0


PLAN_NAMES = {"Trading Combine": "Trading Combine", "Builder": "Builder", "Rapid": "Rapid", "Pro": "Pro", "LucidFlex": "LucidFlex",
              "LucidDirect": "LucidDirect (no evaluation)", "Classic": "Classic", "Zero": "Zero", "Standard": "Standard",
              "Advanced": "Advanced", "Select": "Select", "All plans": "All plans"}


def plan_name(r):
    for k, v in PLAN_NAMES.items():
        if r["plan"].startswith(k):
            return v
    return r["plan"]


def f_price(ep):
    if not ep:
        return UNVH
    if "standard_path_usd_per_month" in ep:
        return f"{money(ep['standard_path_usd_per_month'])}/mo Standard; {money(ep['no_activation_fee_path_usd_per_month'])}/mo No-Activation-Fee"
    if "list_usd" in ep:
        return f"{money(ep['list_usd'])} one-time (list)"
    if "monthly_usd" in ep:
        return f"{money(ep['monthly_usd'])}/mo"
    if "list_one_time_usd" in ep:
        return f"{money(ep['list_one_time_usd'])} one-time (list)"
    return UNVH


def f_reset(rp):
    if rp is None:
        return UNVH
    if isinstance(rp, str):
        return esc(rp.split(" (")[0])
    if "usd" in rp:
        return "Same as the Combine price"
    if "test_usd" in rp:
        return f"Test {money(rp['test_usd'])} / PRO {money(rp['pro_usd'])}"
    if "eval_usd" in rp:
        qv = rp["qualified_usd"]
        return f"Eval {money(rp['eval_usd'])} / Qualified {money(qv) if isinstance(qv, (int, float)) else 'none'}"
    return UNVH


def f_stops(r):
    f, p = r["firm"], plan_name(r)
    if f.startswith("Topstep"):
        return "At the starting balance"
    if f.startswith("My Funded"):
        return {"Builder": "At start + $100", "Pro": "After the 1st payout, at start + $100"}.get(p, UNVH)
    if f.startswith("Lucid"):
        return "At start + $100"
    if f.startswith("Alpha"):
        return "At the starting balance" + (" (general rule)" if p == "Advanced" else "")
    return UNVH


def f_dll(r):
    d, f, p = r["daily_loss_limit"], r["firm"], plan_name(r)
    a = d.get("amount")
    if a is None:
        return UNVH
    if isinstance(a, (int, float)):
        return money(a) + (", optional, soft pause" if f.startswith("Topstep") else ", soft pause")
    if p == "LucidFlex":
        return "Optional, soft (amount not listed)"
    if p.startswith("LucidDirect"):
        return "None" if a.startswith("none") else a.split(" fixed")[0] + ", later 60% of peak EOD profit (soft)"
    if p == "Zero":
        return "$1,000 Daily Loss Guard (hard/soft not verified)"
    if a.lower().startswith(("none", "eval: none")):
        return "None"
    return esc(a)


def f_cons(r):
    c = (r["consistency"] or {}).get("eval")
    if c is None:
        return UNVH
    if r["firm"].startswith("Topstep"):
        return "Best day below 55% of the target"
    if c == "none":
        return "None"
    if c == "n/a":
        return "No evaluation"
    if c.startswith("40% (50%"):
        return "40% (50% with paid add-on)"
    return esc(c)


def f_days(r):
    d = r["min_trading_days"]
    if d is None:
        return "No evaluation" if plan_name(r).startswith("LucidDirect") else UNVH
    if isinstance(d, int):
        return str(d)
    if d[0].isdigit():
        return d.split(" ")[0]
    return "None stated"


def f_target(r):
    t = r["profit_target"]
    if t is None:
        return UNVH
    return money(t) if isinstance(t, (int, float)) else "No evaluation"


def f_ml(r):
    m = r["max_loss"]
    if m.get("amount") is None:
        return UNVH
    t = "EOD trailing" + (", monitored in real time" if r["firm"].startswith("Topstep") else "")
    return f"{money(m['amount'])} {t}"


def f_ct(r):
    c = r["max_contracts"]
    return UNVH if c.get("minis") is None else f"{c['minis']} / {c['micros']}"


EVAL_HEAD = ["Plan", "Size", "Evaluation price", "Reset", "Profit target", "Max loss", "Stops trailing",
             "Daily loss limit", "Consistency", "Min days", "Max contracts<br><small>minis / micros</small>"]


def eval_table(firm):
    rs = sorted(recs(firm["json"]), key=lambda r: (plan_name(r), size_k(r)))
    rows = [[plan_name(r), esc(r["account_size"].split(" ")[0]), f_price(r["eval_price"]), f_reset(r["reset_price"]), f_target(r),
             f_ml(r), f_stops(r), f_dll(r), f_cons(r), f_days(r), f_ct(r)] for r in rs]
    return table(EVAL_HEAD, rows, "intel-t", f"{firm['name']}: evaluation-stage rules by plan and size. Verified on {VERIFIED} from {poss(firm['name'])} own pages.")


FUND_HEAD = ["Plan", "Drawdown", "Daily limit", "Consistency", "Payout eligibility", "Split", "Payout cap", "Activation fee"]


def presets():
    return {f["id"]: f for f in json.load(open(os.path.join(DOCS, "data", "firms.json")))["firms"]}


def preset_link(p, r="../"):
    h = f"firm={p['id']}&acct={p['acct']}&ddt={p['ddt']}&dd={p['dd']}&dl={p['dl']}&tg={p['tg']}&cr={p['cr']}&lock={1 if p['lock'] is True else 0}"
    return f"{r}tools/eval-planner.html#{h}"


# ------------------------------------------------------------------ page emitter
class Emitter:
    def __init__(self, page_fn):
        self.page_fn = page_fn
        self.pages = []  # (path, title, desc, kind)

    def __call__(self, path, title, desc, body, ld_objs=(), og_type="website", scripts="", kind="page"):
        head = "".join(ld(o) for o in ld_objs)
        head += f'\n<meta property="og:image:alt" content="TradeQuant Futures: quantitative tools for prop firm futures traders">'
        if og_type == "article":
            head += f'\n<meta property="article:published_time" content="{PUBLISHED}">'
        if re.search(r"\$200\b", body):
            m = re.search(r"\$200\b", body); raise SystemExit(f"{path}: banned dollar figure: {body[max(0, m.start()-80):m.end()+40]}")
        self.page_fn(path, title, desc, body, extra_head=head, scripts=scripts)
        if og_type != "website":
            fp = os.path.join(DOCS, path)
            s = open(fp, encoding="utf-8").read().replace('<meta property="og:type" content="website">',
                                                          f'<meta property="og:type" content="{og_type}">', 1)
            open(fp, "w", encoding="utf-8").write(s)
        self.pages.append((path, title, desc, kind))


AFF_SCRIPT = lambda r: f'<script src="{r}assets/affiliate.js" data-base="{r}" defer></script>'


def pill(label, cls):
    return f'<span class="pill {cls}">{esc(label)}</span>'


# ------------------------------------------------------------------ firm pages
def firm_page(emit, firm, pmap):
    path = f"intel/{firm['slug']}.html"
    vis, bc = crumbs([("index.html", "Home"), ("intel/index.html", "Prop Firms"), (path, firm["name"])])
    glance = "".join(f"<div><dt>{esc(k)}</dt><dd>{v if '<' in v else esc(v)}</dd></div>" for k, v in firm["glance"])
    fund = (table(FUND_HEAD, [list(x) for x in firm["funded"]], "intel-t",
                  f"{firm['name']}: funded-stage rules for the 50K plans. Other sizes scale; see the firm's pages.")
            if firm["funded"] else f"<p>{UNVH}. None of {poss(firm['name'])} funded or payout rules could be read on its own site on our verification date.</p>")
    multi = unv_legend(F.kv_table(f"{firm['name']}: account limits, copiers, hedging and scaling", firm["multi"]))
    suits = "".join(f"<li>{esc(s)}</li>" for s in firm["suits"])
    nots = "".join(f"<li>{esc(s)}</li>" for s in firm["not_suits"])
    plist = [pmap[i] for i in firm["presets"] if i in pmap]
    others = [p for p in plist if p["acct"] != 50000]
    plist = [p for p in plist if p["acct"] == 50000]
    if plist:
        pl = "".join(f'<li><a href="{preset_link(p)}">{esc(p["name"])}</a> <span class="small">target {money(p["tg"])}, max loss {money(p["dd"])}'
                     f'{", daily limit " + money(p["dl"]) if p["dl"] else ", no daily limit"}{", consistency " + str(p["cr"]) + "%" if p["cr"] else ""}</span></li>' for p in plist)
        planner = (f"<p>The <a href=\"../tools/eval-planner.html\">Evaluation Planner</a> has verified presets for {esc(firm['short'])}. Each link below opens the Planner with that preset selected; "
                   f"add your own stop, win rate and reward-to-risk from your real trade history, then press “Build my plan”.</p><ul class=\"ticks links\">{pl}</ul>" + (("<p>Other sizes: " + " · ".join(f'<a href="{preset_link(p)}">{esc(p["plan"])} {p["acct"] // 1000}K</a>' for p in others) + "</p>") if others else ""))
    else:
        planner = ""
    if firm.get("planner_custom"):
        lab, h = firm["planner_custom"]
        planner += f'<p><a class="btn ghost" href="../tools/eval-planner.html#{h}">Open the Planner with {esc(lab)}</a></p>'
    planner += f'<p class="small">{esc(firm["planner_note"])}</p>'
    planner += ('<p>Related free tools: <a href="../tools/consistency-rule-calculator.html">consistency rule calculator</a>, '
                '<a href="../tools/drawdown-calculator.html">trailing drawdown calculator</a> and <a href="../tools/position-size.html">position size calculator</a>.</p>')
    faq_html, faq_ld = faq_block(firm["faq"])
    sections = firm["sections"]()
    body_core = sections + multi
    # sources: every firm-owned URL behind this page
    urls = []
    for r in recs(firm["json"]):
        for u in [r.get("source_url")] + (r.get("additional_source_urls") or []):
            if u and u not in urls:
                urls.append(u)
    for u in re.findall(r'class="src" href="([^"]+)"', body_core):
        if u not in urls:
            urls.append(u)
    srcs = "".join(f'<li><a href="{esc(u)}" rel="noopener" target="_blank">{esc(re.sub(r"^https://", "", u)[:90])}</a></li>' for u in urls)
    rel = "".join(f'<li><a href="../{p}">{esc(t)}</a></li>'
                  for p, t in firm["related"] + [("intel/compare.html", "Compare every firm side by side"), ("intel/index.html", "All firm profiles")])
    toc = ('<nav class="toc" aria-label="On this page"><a href="#rules">Plans &amp; rules</a><a href="#funded">Funded</a><a href="#automation">Automation</a>'
           '<a href="#ninjatrader-8">NinjaTrader 8</a><a href="#multi-account">Multi-account</a><a href="#fit">Who it suits</a><a href="#planner">Planner</a><a href="#faq">FAQ</a></nav>')
    body = f"""
<section class="hero dark intel-hero"><div class="wrap narrow">
<p class="eyebrow">Prop Firm Intelligence · Verified {F.VERIFIED_HUMAN}</p>
<h1>{esc(firm['name'])} rules for futures traders</h1>
<p class="lead">{esc(firm['lead'])}</p>
<p class="pills">{pill('Automation: ' + firm['auto'], firm['auto_cls'])} {pill('NinjaTrader 8: ' + firm['nt8'], firm['nt8_cls'])}</p>
{A.visit_button(firm['aff'], '../')}
</div></section>
<section class="intel-main"><div class="wrap intel-body">
{vis}
{toc}
<h2 id="glance">At a glance</h2>
<dl class="facts">{glance}</dl>
<h2 id="rules">Plans and evaluation rules</h2>
<p>Every value below was read on {esc(poss(firm['name']))} own website or help center on {F.VERIFIED_HUMAN}. Where we could not confirm a value, the cell says so. Prices are list prices; firms often run promotions.</p>
{eval_table(firm)}
<h2 id="funded">Funded account rules</h2>
{fund}
{sections}
<h2 id="multi-account">Multi-account, copier and hedging rules</h2>
{multi}
<h2 id="fit">Who {esc(firm['short'])} suits, and who it doesn't</h2>
<p>A rule-based fit, not a rating. It follows only from the rules on this page.</p>
<div class="grid g2 fit"><div><h3>Suits</h3><ul class="ticks">{suits}</ul></div><div><h3>Doesn't suit</h3><ul class="ticks">{nots}</ul></div></div>
<h2 id="planner">Using the Evaluation Planner with {esc(firm['short'])}</h2>
{planner}
{faq_html}
<h2 id="sources">Sources</h2>
<p class="small">Firm-owned pages only, read on {F.VERIFIED_HUMAN}. No third-party reviews, ratings or blogs were used for any rule on this page.</p>
<ol class="sources">{srcs}</ol>
<h2 id="related">Related</h2>
<ul class="ticks links">{rel}</ul>
{DISCLAIMER}
</div></section>"""
    page_ld = {"@context": "https://schema.org", "@type": "WebPage", "name": firm["title"], "description": firm["desc"],
               "url": SITE + "/" + path, "dateModified": VERIFIED, "publisher": ORG,
               "about": {"@type": "Organization", "name": firm["name"], "url": A.load()[firm["aff"]]["official_url"]}}
    emit(path, firm["title"], firm["desc"], body, [page_ld, bc, faq_ld], scripts=AFF_SCRIPT("../"), kind="firm")


# ------------------------------------------------------------------ hub
CRITERIA = [
    ("I.", "Rules", "Drawdown type and amount, where it stops trailing, daily loss limits, profit targets, minimum days and contract limits. Drawdown type decides your position size more than any other rule."),
    ("II.", "NinjaTrader 8 support", "Whether a new account can connect NinjaTrader 8 today, through which data feed, and at which stage. Several firms dropped or restricted NinjaTrader in 2026."),
    ("III.", "Automation policy", "What the firm's own policy says about bots, algorithms, copiers and high-frequency trading, quoted in short fragments with a link to the full text."),
    ("IV.", "Consistency", "Any rule that caps your best day as a share of profit or of the target, in the evaluation and at payout. We show the math in a dedicated article."),
    ("V.", "Payouts", "Eligibility days, buffers, caps per request, split and frequency. Payouts are at each firm's discretion; we report the published rules only."),
    ("VI.", "Costs", "List evaluation price, resets and activation fees. Promotions change daily, so we do not use them for comparisons."),
]


def hub(emit, pmap):
    path = "intel/index.html"
    vis, bc = crumbs([("index.html", "Home"), (path, "Prop Firms")])
    crit = "".join(f'<div class="card"><span class="num">{n}</span><h3>{t}</h3><p>{d}</p></div>' for n, t, d in CRITERIA)
    rows = []
    for f in F.FIRMS:
        main = [r for r in recs(f["json"]) if r["account_size"].startswith("50K")]
        m = main[0] if main else None
        dd = f_ml(m) if m else UNVH
        rows.append([f'<a href="{f["slug"]}.html"><b>{esc(f["name"])}</b></a>', pill(f["auto"], f["auto_cls"]), pill(f["nt8"], f["nt8_cls"]),
                     dd, f_cons(m) if m else UNVH, f'<a href="{f["slug"]}.html">Full rules →</a>'])
    directory = table(["Firm", "Automation", "NinjaTrader 8", "50K max loss (main plan)", "Evaluation consistency (main plan)", ""], rows, "intel-t dir",
                      "Firms in alphabetical order. Main plan = the first 50K plan listed on each firm page.")
    cards = "".join(f'<a class="fcard" href="{f["slug"]}.html"><span class="eyebrow">{esc(f["short"])}</span><b>{esc(f["name"])}</b>'
                    f'<span>{esc(f["auto_note"])}</span><span class="small">NinjaTrader 8: {esc(f["nt8_note"])}</span></a>' for f in F.FIRMS)
    il = {"@context": "https://schema.org", "@type": "ItemList", "name": "Prop firm profiles", "itemListOrder": "https://schema.org/ItemListOrderAscending",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/intel/{f['slug']}.html", "name": f["name"]} for i, f in enumerate(F.FIRMS)]}
    org = dict(ORG, **{"@context": "https://schema.org"})
    body = f"""
<section class="hero dark intel-hero"><div class="wrap narrow">
<p class="eyebrow">Prop Firm Intelligence Center</p>
<h1>Futures prop firm rules, verified at the source.</h1>
<p class="lead">Seven futures prop firms, read rule by rule on their own websites: drawdown, daily limits, consistency, payouts, costs, automation policy and NinjaTrader 8 support. Every value carries a source link. Anything we could not confirm says so.</p>
<p class="verified">Rules verified on <b>{F.VERIFIED_HUMAN}</b></p>
<div class="btns"><a class="btn solid" href="compare.html">Compare all firms</a><a class="btn ghost" href="best-prop-firms-ninjatrader-8-automation.html">Best firms for NT8 automation</a></div>
</div></section>
<section class="intel-main"><div class="wrap intel-body">
{vis}
<h2 id="firms">Firm profiles</h2>
<div class="fcards">{cards}</div>
{directory}
<h2 id="method">How we evaluate firms</h2>
<p>We look at the same six things for every firm, because together they decide whether an evaluation fits your strategy before a single trade is placed.</p>
<div class="grid g3 crit">{crit}</div>
<h2 id="standard">Our verification standard</h2>
<ul class="ticks">
<li><b>Firm-owned pages only.</b> Help centers, plan pages and trader agreements. No third-party blogs, review sites or ratings are used for any rule.</li>
<li><b>Dated and linked.</b> Every firm page lists its sources and the date we read them: {F.VERIFIED_HUMAN} for this edition.</li>
<li><b>“{UNV}”</b> means exactly that. We do not fill gaps from memory. Apex Trader Funding's plan pages blocked our research browser, so its profile is mostly unverified, and says so.</li>
<li><b>Conflicts are shown, not hidden.</b> When a firm's own pages disagree, we report both and the safer reading.</li>
<li><b>No ratings, no invented reviews.</b> We describe rules and who they suit. We do not score firms.</li>
<li><b>Order never follows money.</b> Firms are listed alphabetically. Tables sort by the column you choose and never by commission. Affiliate status can change a link's URL, never a firm's position, colour or wording. <a href="../legal/affiliate-disclosure.html">Affiliate disclosure</a>.</li></ul>
<h2 id="conflicts">Conflicts we found on firms' own pages</h2>
<ul class="ticks">
<li><b>MFF news:</b> the news policy sets a 2-minute Tier 1 window; the Builder 50K guide says sim-funded news is unrestricted.</li>
<li><b>MFF Rapid contracts:</b> the plan page shows two limits per size; the help article shows one.</li>
<li><b>Topstep payout caps:</b> an older rules page shows a flat cap; the help-center payout policy shows caps by size.</li>
<li><b>Tradeify and NinjaTrader 8:</b> two dated help articles describe NinjaTrader on evaluations; a platform page says Elite Live only.</li></ul>
<h2 id="more">Go deeper</h2>
<ul class="ticks links">
<li><a href="compare.html">Sortable comparison: automation, NinjaTrader 8, drawdown, daily limits, consistency, accounts and price</a></li>
<li><a href="mff-vs-lucid.html">MFF vs Lucid Trading, rule by rule</a></li>
<li><a href="topstep-vs-mff.html">Topstep vs MFF, rule by rule</a></li>
<li><a href="best-prop-firms-ninjatrader-8-automation.html">Best prop firms for NinjaTrader 8 automation</a></li>
<li><a href="../research/automate-prop-firm-evaluation.html">Can you automate a prop firm evaluation? Firm-by-firm rules</a></li>
<li><a href="../research/trailing-vs-eod-drawdown.html">Trailing vs EOD drawdown: how much risk you really have</a></li>
<li><a href="../research/consistency-rules-math.html">Consistency rules explained with the math</a></li>
<li><a href="../deals.html">Prop firm deals and discount codes</a></li>
<li><a href="../tools/eval-planner.html">Evaluation Planner with verified firm presets</a></li></ul>
{DISCLAIMER}
</div></section>"""
    emit(path, "Prop Firm Intelligence Center: Verified Futures Prop Firm Rules (Dec 2026)",
         "Verified rules for 7 futures prop firms: drawdown, daily loss limits, consistency, payouts, costs, automation policy and NinjaTrader 8 support, with sources.",
         body, [org, bc, il], kind="hub")


# ------------------------------------------------------------------ compare
SORT_JS = """<script>
(function(){document.querySelectorAll('table.sortable').forEach(function(t){
var ths=t.tHead.rows[0].cells;
Array.prototype.forEach.call(ths,function(th,i){var b=th.querySelector('button');if(!b)return;
b.addEventListener('click',function(){var asc=th.getAttribute('aria-sort')!=='ascending';
Array.prototype.forEach.call(ths,function(h){h.removeAttribute('aria-sort')});th.setAttribute('aria-sort',asc?'ascending':'descending');
var body=t.tBodies[0],rows=Array.prototype.slice.call(body.rows);
rows.sort(function(a,b){var x=a.cells[i].getAttribute('data-v'),y=b.cells[i].getAttribute('data-v'),xe=!x,ye=!y;
if(xe&&ye)return a.cells[0].getAttribute('data-v').localeCompare(b.cells[0].getAttribute('data-v'));if(xe)return 1;if(ye)return -1;
var nx=parseFloat(x),ny=parseFloat(y),c=(!isNaN(nx)&&!isNaN(ny))?nx-ny:x.localeCompare(y);
if(c===0)c=a.cells[0].getAttribute('data-v').localeCompare(b.cells[0].getAttribute('data-v'));return asc?c:-c});
rows.forEach(function(r){body.appendChild(r)})})})})})();
</script>"""

AUTO_RANK = {"Allowed": 1, "Conditional": 2, "Prohibited": 3}
NT8_RANK = {"Yes": 1, "Conflicting": 2, "Manual only": 3, "No (new accounts)": 4, "Not verified": None}


def sortable(head, rows, caption, first_label):
    """head: [label]; rows: [[(html, sortvalue or None)]]; default order is alphabetical on column 0."""
    th = "".join(f'<th scope="col"{" aria-sort=ascending" if i == 0 else ""}><button type="button">{h}</button></th>' for i, h in enumerate(head))
    rows = sorted(rows, key=lambda r: (str(r[0][1]), str(r[1][1]) if len(r) > 1 else ""))
    tr = "".join("<tr>" + "".join(f'<td data-v="{esc("" if v is None else v)}">{h}</td>' for h, v in r) + "</tr>" for r in rows)
    return unv_legend(f'<div class="tablewrap"><table class="sortable intel-t"><caption class="vh">{caption}</caption><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'
                      f'<p class="small tnote">{caption} Default order: {first_label}, A to Z. Select a column heading to sort; unverified values always sort last.</p>')


MAX_FUNDED = {"Alpha Futures": ("5 (3 with an Advanced)", 5), "Apex Trader Funding": (UNVH, None), "Lucid Trading": ("5 per household", 5),
              "My Funded Futures": ("5 (3 with a 100K/150K; Builder 50K: 1)", 5), "Take Profit Trader": ("3 active (Terms); FAQ says 5", 3),
              "Topstep": ("5 Express Funded", 5), "Tradeify": ("5 sim-funded", 5)}
INACT = {"Alpha Futures": ("Trade every 10 trading days", 14), "Apex Trader Funding": (UNVH, None), "Lucid Trading": ("30 days, then deleted", 30),
         "My Funded Futures": ("7 calendar days (sim-funded)", 7), "Take Profit Trader": (UNVH, None),
         "Topstep": ("Over 30 days may close (funded)", 30), "Tradeify": ("1 trade per week", 7)}
COPIER = {"Alpha Futures": "Single user only", "Apex Trader Funding": UNVH, "Lucid Trading": "Allowed", "My Funded Futures": "Allowed",
          "Take Profit Trader": "Approved copiers only", "Topstep": "Allowed (not Live Funded)", "Tradeify": "Where help center permits"}


def dd_type_cell(r):
    if r["max_loss"]["type"] is None:
        return UNVH, None
    t = r["max_loss"]["type"]
    lab = "EOD trailing" if ("EOD" in t or "end-of-day" in t) else esc(t)
    return lab, lab


def compare(emit):
    path = "intel/compare.html"
    vis, bc = crumbs([("index.html", "Home"), ("intel/index.html", "Prop Firms"), (path, "Compare")])
    pol_rows = []
    for f in F.FIRMS:
        pol_rows.append([(f'<a href="{f["slug"]}.html">{esc(f["name"])}</a>', f["name"].lower()),
                         (pill(f["auto"], f["auto_cls"]), AUTO_RANK[f["auto"]]),
                         (pill(f["nt8"], f["nt8_cls"]), NT8_RANK.get(f["nt8"])),
                         (COPIER[f["name"]], None if COPIER[f["name"]] == UNVH else COPIER[f["name"]].lower()),
                         MAX_FUNDED[f["name"]], INACT[f["name"]]])
    pol = sortable(["Firm", "Automation", "NinjaTrader 8 (new accounts)", "Copier on own accounts", "Max funded accounts", "Inactivity rule"],
                   pol_rows, "Firm-level policies, verified on " + F.VERIFIED_HUMAN + ".", "firm")
    plan_rows = []
    for f in F.FIRMS:
        for r in sorted(recs(f["json"]), key=lambda r: plan_name(r)):
            if not r["account_size"].startswith("50K") or plan_name(r).startswith("LucidDirect"):
                continue
            ep = r["eval_price"]
            pv = None
            if ep:
                pv = ep.get("standard_path_usd_per_month") or ep.get("list_usd") or ep.get("monthly_usd") or ep.get("list_one_time_usd")
            billing = "" if not ep else ("/mo" if ("monthly_usd" in ep or "standard_path_usd_per_month" in ep) else " one-time")
            dl = f_dll(r)
            dlv = None if dl == UNVH else (r["daily_loss_limit"]["amount"] if isinstance(r["daily_loss_limit"]["amount"], (int, float)) else
                                            (1000 if dl.startswith("$1,000") else (0 if dl == "None" else 0.5)))
            cv = {"None": 0, "No evaluation": None}.get(re.sub("<[^>]+>", "", f_cons(r)), None)
            cons_txt = f_cons(r)
            if cv is None and cons_txt not in (UNVH, "No evaluation"):
                m = re.search(r"(\d+)%", cons_txt)
                cv = int(m.group(1)) if m else None
            ml = r["max_loss"]["amount"]
            plan_rows.append([(f'<a href="{f["slug"]}.html">{esc(f["name"])}</a>', f["name"].lower()), (esc(plan_name(r)), plan_name(r).lower()),
                              dd_type_cell(r), (money(ml) if ml else UNVH, ml), (dl, dlv), (cons_txt, cv),
                              (f"{money(pv)}{billing}" if pv else UNVH, pv)])
    plans = sortable(["Firm", "Plan", "Drawdown type (eval)", "Max loss", "Daily loss limit (eval)", "Consistency (eval)", "Eval price (list)"],
                     plan_rows, "50K evaluation plans. Monthly and one-time prices are not directly comparable: a monthly plan costs more the longer you take.", "firm")
    body = f"""
<section class="hero dark intel-hero"><div class="wrap narrow">
<p class="eyebrow">Prop Firm Intelligence · Verified {F.VERIFIED_HUMAN}</p>
<h1>Compare futures prop firms, rule by rule.</h1>
<p class="lead">Automation policy, NinjaTrader 8 support, drawdown type, daily loss limits, consistency, account limits and list price for seven firms. Sort any column. Nothing here is ordered by commission.</p>
</div></section>
<section class="intel-main"><div class="wrap intel-body wide">
{vis}
<h2 id="policies">Firm policies</h2>
{pol}
<h2 id="plans">50K evaluation plans</h2>
{plans}
<p class="small">LucidDirect is left out of this table because it has no evaluation; see the <a href="lucid-trading.html">Lucid profile</a>. Apex's plan figures could not be verified on its own site. Topstep's price is the Standard path; its No-Activation-Fee path costs more per month and drops the $149 activation fee.</p>
<h2 id="read">How to read these tables</h2>
<p><b>Automation</b> is the firm's written policy on bots and algorithms, not our opinion; the exact wording is quoted on each firm page. <b>NinjaTrader 8</b> means whether a new account can connect it today. <b>Drawdown type</b> is the evaluation rule; several firms change it after funding (MFF Rapid and Take Profit Trader PRO move to intraday trailing). A soft daily loss limit pauses your day; it does not fail the account. Consistency is shown as the cap on your best day; Topstep measures it against the profit target, the others against total profit, which our <a href="../research/consistency-rules-math.html">consistency article</a> explains.</p>
<h2 id="head-to-head">Head-to-head comparisons</h2>
<ul class="ticks links">
<li><a href="mff-vs-lucid.html">My Funded Futures vs Lucid Trading</a></li>
<li><a href="topstep-vs-mff.html">Topstep vs My Funded Futures</a></li>
<li><a href="best-prop-firms-ninjatrader-8-automation.html">Best prop firms for NinjaTrader 8 automation</a></li></ul>
{DISCLAIMER}
</div></section>"""
    data = {"@context": "https://schema.org", "@type": "WebPage", "name": "Futures prop firm comparison", "url": SITE + "/" + path,
            "dateModified": VERIFIED, "publisher": ORG}
    emit(path, "Futures Prop Firm Comparison: Automation, NT8, Drawdown & Rules (Dec 2026)",
         "Sortable comparison of 7 futures prop firms: automation policy, NinjaTrader 8, drawdown type, daily loss limit, consistency, max funded accounts and price.",
         body, [data, bc], scripts=SORT_JS, kind="compare")


# ------------------------------------------------------------------ head-to-heads
def h2h(emit, path, title, desc, h1, lead, a, b, rows, verdicts, prose, faqs, label):
    vis, bc = crumbs([("index.html", "Home"), ("intel/index.html", "Prop Firms"), ("intel/compare.html", "Compare"), (path, label)])
    tb = table(["Rule", esc(a["name"]), esc(b["name"]), "What the difference means"], rows, "intel-t h2h",
               f"Rules verified on {F.VERIFIED_HUMAN} from each firm's own pages. 50K accounts unless stated.")
    vd = "".join(f"<li><b>{esc(k)}</b> {v}</li>" for k, v in verdicts)
    faq_html, faq_ld = faq_block(faqs)
    body = f"""
<section class="hero dark intel-hero"><div class="wrap narrow">
<p class="eyebrow">Head to head · Verified {F.VERIFIED_HUMAN}</p>
<h1>{esc(h1)}</h1>
<p class="lead">{esc(lead)}</p>
</div></section>
<section class="intel-main"><div class="wrap intel-body">
{vis}
<h2 id="table">Rule by rule</h2>
{tb}
{prose}
<h2 id="verdict">Verdict, by what you need</h2>
<p>These verdicts follow only from the published rules above. They are not ratings, and they would read the same with every affiliate link removed.</p>
<ul class="ticks verdict">{vd}</ul>
<div class="grid g2 visit2"><div>{A.visit_button(a['aff'], '../')}<p class="small"><a href="{a['slug']}.html">Full {esc(a['name'])} rules</a></p></div>
<div>{A.visit_button(b['aff'], '../')}<p class="small"><a href="{b['slug']}.html">Full {esc(b['name'])} rules</a></p></div></div>
{faq_html}
{DISCLAIMER}
</div></section>"""
    emit(path, title, desc, body, [article_ld(path, h1, desc, "Prop Firm Rules"), bc, faq_ld], og_type="article",
         scripts=AFF_SCRIPT("../"), kind="h2h")


def firm(slug):
    return next(f for f in F.FIRMS if f["slug"] == slug)


def head_to_heads(emit):
    mff, lu, ts = firm("my-funded-futures"), firm("lucid-trading"), firm("topstep")
    rows = [
        ["Automation", "Allowed; no HFT, no exploiting sim fills", "Allowed, copiers named; no HFT; microscalping rule (5 seconds)", "Both permit NT8 strategies. Lucid adds a holding-time test for scalpers."],
        ["NinjaTrader", "NinjaTrader Desktop via “My NinjaTrader”", "NinjaTrader via CQG, all account types", "Both connect; neither names the NT8 version or licence."],
        ["Evaluation plans", "Builder, Rapid, Pro", "LucidFlex (plus LucidDirect, no evaluation)", "MFF offers more evaluation variants."],
        ["Eval drawdown (50K)", "$2,000 EOD trailing", "$2,000 EOD trailing", "Identical amount and type."],
        ["Where trailing stops", "Builder: start + $100. Pro: after 1st payout. Rapid: " + UNV, "Start + $100, once balance passes $52,100", "Builder and LucidFlex lock at the same level."],
        ["Eval daily loss limit", "Builder $1,000 soft; Rapid/Pro none", "Optional, soft; amount not listed", "Both are pauses, not failures."],
        ["Eval consistency", "Builder none; Rapid/Pro 50%", "40% (50% with paid add-on)", "Only MFF Builder has no evaluation consistency rule."],
        ["Funded consistency", "Builder 50%; Rapid none; Pro policy-based", "LucidFlex none; LucidDirect 20%", "LucidFlex is the only no-consistency funded path here besides MFF Rapid."],
        ["Funded drawdown", "Builder/Pro EOD; Rapid intraday trailing", "EOD trailing", "MFF Rapid tightens after funding; Lucid stays EOD."],
        ["Payout (50K)", "Builder 80/20, up to $2,000 per cycle; Rapid 90/10", "LucidFlex 90/10, up to 50% of profit, max $2,000", "Lucid pays a higher split than MFF Builder and Pro."],
        ["List price (50K)", "Builder $153 one-time", UNVH, "Lucid's pricing pages blocked our research browser."],
        ["Account limits", "10 evals; 5 funded (Builder 50K: 1) per trader", "10 evals; 5 funded per household", "Lucid counts per household, MFF per trader."],
        ["Inactivity", "7 calendar days (sim-funded)", "30 days without $1 of P&L: deleted", "MFF's window is shorter; Lucid's penalty is harsher."],
        ["Hedging", "Banned in any form, NQ vs MNQ included", "Banned, including across firms", "Run a net-direction lock per underlying at both."]]
    verdicts = [("Running an NT8 strategy?", "Both firms allow it in writing. Check scalpers against Lucid's 5-second rule, and add a 2-minute Tier 1 news filter for MFF."),
                ("Want no consistency rule in the evaluation?", "MFF Builder is the only option of the two."),
                ("Want no consistency rule after funding?", "LucidFlex (funded) or MFF Rapid. Rapid switches to intraday trailing after funding; LucidFlex stays end-of-day."),
                ("Want the higher payout split?", "LucidFlex and MFF Rapid pay 90/10; MFF Builder and Pro pay 80/20."),
                ("Several traders in one household?", "Lucid's limits are per household, which may cap you sooner than MFF's per-trader limits."),
                ("Strategy that may sit idle?", "MFF closes sim-funded accounts after 7 days; Lucid deletes accounts after 30. Both need an inactivity watchdog.")]
    prose = """<h2 id="analysis">Where they really differ</h2>
<p>On the headline numbers the two firms are almost identical at 50K: $3,000 target, $2,000 end-of-day trailing drawdown, a lock at $100 above the starting balance, and soft daily limits. The real differences are in the consistency rules and what happens after funding.</p>
<p>MFF Builder lets you pass with one large day, then applies a 50% consistency rule to every payout cycle. LucidFlex does the opposite: a 40% rule in the evaluation, none once funded. If your strategy produces lumpy days, you will meet the consistency rule at one firm or the other; the question is whether you would rather meet it before or after funding. Our <a href="../research/consistency-rules-math.html">consistency math</a> shows that a 40% rule delayed about a third of simulated passes by a median of 3 days.</p>
<p>For automation, both firms say yes in writing, both ban high-frequency trading, and both ban hedging, with Lucid's ban explicitly reaching across firms. If you run the same NinjaScript strategy at both, a net-direction lock across firms is the safeguard Lucid's rule implies.</p>"""
    faqs = [("Is MFF or Lucid better for automated trading?", "Both allow automated strategies and copiers on your own accounts and ban high-frequency trading. Lucid adds a microscalping rule and a cross-firm hedging ban; MFF adds Tier 1 news restrictions. Choose by those rules, not by a rating."),
            ("Which has a consistency rule, MFF or Lucid?", "MFF Builder has none in the evaluation and 50% once funded. LucidFlex has 40% in the evaluation (50% with an add-on) and none once funded."),
            ("Do MFF and Lucid support NinjaTrader 8?", "MFF connects NinjaTrader Desktop through its “My NinjaTrader” connection. Lucid lists NinjaTrader among its CQG-supported platforms for all account types. Neither names the version.")]
    h2h(emit, "intel/mff-vs-lucid.html", "MFF vs Lucid Trading: Rules, Automation & Payouts Compared (Dec 2026)",
        "My Funded Futures vs Lucid Trading, rule by rule: drawdown, consistency, daily limits, payouts, NinjaTrader, automation, hedging and account limits. Verified Dec 2026.",
        "My Funded Futures vs Lucid Trading", "Two firms that both allow NinjaTrader 8 automation, with near-identical 50K drawdowns. The differences are in consistency rules, funded drawdown, payouts and account limits.",
        mff, lu, rows, verdicts, prose, faqs, "MFF vs Lucid")

    rows = [
        ["Automation", "Allowed in Combine and funded accounts", "Allowed; no HFT", "Both permit automation in writing."],
        ["NinjaTrader 8 (new accounts)", "No: new Combines are TopstepX-only", "Yes, NinjaTrader Desktop", "The deciding difference for NinjaScript users."],
        ["Pricing (50K)", "$49/mo Standard or $95/mo No-Activation-Fee", "Builder $153 one-time (list)", "Topstep costs more the longer you take; MFF is paid once."],
        ["Activation fee", "$149 Standard; $0 No-Activation-Fee path", "$0", ""],
        ["Eval drawdown (50K)", "$2,000 trailing on EOD balance, monitored in real time", "$2,000 EOD trailing", "Topstep liquidates on an intraday touch of the floor."],
        ["Where trailing stops", "At the starting balance", "Builder: start + $100", "$100 apart."],
        ["Eval daily loss limit", "$1,000 optional, soft", "Builder $1,000 soft; Rapid/Pro none", "Both are pauses."],
        ["Eval consistency", "Best day below 55% of target ($1,650)", "Builder none; Rapid/Pro 50% of profit", "Topstep caps against the target, MFF against profit."],
        ["Min days", "2", "Builder 1; Rapid/Pro 2", ""],
        ["Contracts (50K)", "5 / 50", "Builder 4 / 40; Rapid 5 / 50; Pro 3 / 30", ""],
        ["Funded payout", "90/10; 50% of balance up to $2,000 (Standard)", "Builder 80/20, up to $2,000 per cycle; Rapid 90/10", ""],
        ["Account limits", "No limit on Combines; 5 funded", "10 evals; 5 funded (Builder 50K: 1)", ""],
        ["Inactivity", "Over 30 days may close (funded)", "7 calendar days (sim-funded)", "MFF's window is much shorter."]]
    verdicts = [("Strategy must run in NinjaTrader 8?", "MFF. Topstep's new accounts run on TopstepX, not NinjaTrader 8."),
                ("Automating on TopstepX or its API?", "Topstep allows automated strategies; MFF does not offer TopstepX."),
                ("Expect to take several weeks?", "MFF's one-time price does not grow with time; Topstep's subscription does."),
                ("Profits come in a few big days?", "MFF Builder has no evaluation consistency rule; Topstep caps your best day at 55% of the target."),
                ("Want the highest split?", "Topstep and MFF Rapid pay 90/10; MFF Builder and Pro pay 80/20.")]
    m = RES["consistency"]["math"]
    prose = f"""<h2 id="analysis">Where they really differ</h2>
<p>The single biggest difference for our readers is the platform. Topstep allows automation, but its NinjaTrader 8 article says new Trading Combines and resets are available only on TopstepX. MFF connects NinjaTrader Desktop directly. If your edge lives in NinjaScript, that settles it before any other rule.</p>
<p>The consistency rules also work differently. Topstep's 55% applies to the <i>profit target</i>: on the 50K no single day may reach {money(m['topstep_55_cap'])}, and going over raises the target. MFF's Rapid and Pro rules apply to <i>total profit</i>: a $1,500 day at 50% requires at least $3,000 of total profit, which the target already demands. MFF Builder has no evaluation rule at all.</p>
<p>Cost structure differs too. Topstep is a monthly subscription; MFF switched to one-time pricing on 2026-08-25. At list prices, a Topstep Standard 50K that takes three months costs {money(49 * 3)} plus the {money(149)} activation fee, compared with MFF Builder's {money(153)} one-time.</p>"""
    faqs = [("Can I use NinjaTrader 8 at Topstep like at MFF?", "Not on new accounts. Topstep's new Trading Combines and resets are TopstepX-only. MFF supports NinjaTrader Desktop."),
            ("Do Topstep and MFF both allow bots?", "Yes. Topstep allows automated strategies in the Combine and funded accounts; MFF allows them on its plans with no high-frequency trading."),
            ("Which is cheaper, Topstep or MFF?", f"It depends on time. Topstep's Standard 50K is $49 a month plus a $149 activation fee; MFF Builder 50K is $153 one-time at list. Three months at Topstep costs {money(49 * 3 + 149)} including activation.")]
    h2h(emit, "intel/topstep-vs-mff.html", "Topstep vs My Funded Futures: NT8, Rules & Costs Compared (Dec 2026)",
        "Topstep vs My Funded Futures, rule by rule: NinjaTrader 8 access, automation, drawdown, consistency, pricing, activation fees and payouts. Verified Dec 2026.",
        "Topstep vs My Funded Futures", "Both firms allow automated strategies. Only one lets a new account run them in NinjaTrader 8. Here is every rule side by side.",
        ts, mff, rows, verdicts, prose, faqs, "Topstep vs MFF")


def best_nt8(emit):
    path = "intel/best-prop-firms-ninjatrader-8-automation.html"
    vis, bc = crumbs([("index.html", "Home"), ("intel/index.html", "Prop Firms"), (path, "Best firms for NT8 automation")])
    tiers = [("Automation allowed, NinjaTrader 8 available", ["lucid-trading", "my-funded-futures"]),
             ("Automation conditional, NinjaTrader 8 conflicting", ["tradeify"]),
             ("Automation allowed, NinjaTrader 8 not available for new accounts", ["topstep"]),
             ("Automation prohibited", ["alpha-futures", "apex-trader-funding", "take-profit-trader"])]
    blocks = ""
    for t, slugs in tiers:
        items = ""
        for s in slugs:
            f = firm(s)
            items += (f'<div class="tierfirm"><h4><a href="{s}.html">{esc(f["name"])}</a></h4><p>{pill("Automation: " + f["auto"], f["auto_cls"])} '
                      f'{pill("NinjaTrader 8: " + f["nt8"], f["nt8_cls"])}</p><p>{esc(f["auto_note"])}. {esc(f["nt8_note"])}.</p>'
                      f'{A.visit_button(f["aff"], "../", cls="btn ghost")}</div>')
        blocks += f'<div class="tier"><h3>{esc(t)}</h3>{items}</div>'
    faqs = [("Which prop firms allow NinjaTrader 8 automated strategies?", "On our verification date, My Funded Futures and Lucid Trading both allowed automated strategies in writing and supported NinjaTrader for new accounts. Tradeify allows bots only under conditions, and its pages conflict on NinjaTrader 8 for evaluations."),
            ("Does Topstep allow NinjaTrader 8 bots?", "Topstep allows automated strategies, but its NinjaTrader 8 article says new Trading Combines are TopstepX-only, so NinjaTrader 8 is not available for new accounts."),
            ("Which prop firms ban trading bots?", "Alpha Futures, Apex Trader Funding and Take Profit Trader prohibit automated trading on their own policy pages.")]
    faq_html, faq_ld = faq_block(faqs)
    a = RES["automation"]
    body = f"""
<section class="hero dark intel-hero"><div class="wrap narrow">
<p class="eyebrow">Prop Firm Intelligence · Verified {F.VERIFIED_HUMAN}</p>
<h1>Best prop firms for NinjaTrader 8 automation</h1>
<p class="lead">“Best” here has one meaning: a firm whose own policy allows a fully automated NinjaScript strategy and whose new accounts can connect NinjaTrader 8. Two firms qualify today. Within each tier firms are listed alphabetically.</p>
</div></section>
<section class="intel-main"><div class="wrap intel-body">
{vis}
<h2 id="tiers">The four tiers</h2>
<div class="tiers">{blocks}</div>
<h2 id="checks">Five checks before you switch a strategy on</h2>
<ol class="steps">
<li><b>High-frequency limits.</b> Every firm that allows automation bans HFT. Lucid also flags accounts where more than half of profit comes from trades of {a['lucid_micro_seconds']} seconds or less. Tradeify's funded payout rule needs more than half of trades and profit from trades held over {a['tradeify_micro_seconds']} seconds.</li>
<li><b>Simulated-fill exploits.</b> MFF and Topstep both ban strategies designed to profit from unrealistic simulated fills. Test with realistic slippage before you go live on an evaluation.</li>
<li><b>News windows.</b> MFF requires a 2-minute flat window around Tier 1 releases and bans Tier 1 trading in Rapid and Pro funded accounts. Build the filter into the strategy, not into your memory.</li>
<li><b>Hedging across accounts and firms.</b> MFF treats NQ and MNQ as one underlying; Lucid bans hedging between firms. A net-direction lock per underlying across your whole fleet covers both.</li>
<li><b>Inactivity.</b> MFF closes sim-funded accounts after {a['mff_calendar_days']} calendar days without a trade; Lucid deletes accounts after {a['lucid_calendar_days']}. An automated watchdog that alerts you before either deadline is cheap insurance.</li></ol>
<p>The full firm-by-firm analysis is in our article <a href="../research/automate-prop-firm-evaluation.html">Can you automate a prop firm evaluation?</a></p>
{faq_html}
{DISCLAIMER}
</div></section>"""
    desc = "Which futures prop firms allow automated NinjaTrader 8 strategies in Dec 2026: firm policies quoted, NT8 support verified, and five compliance checks before going live."
    emit(path, "Best Prop Firms for NinjaTrader 8 Automation (Dec 2026, Verified)", desc, body,
         [article_ld(path, "Best prop firms for NinjaTrader 8 automation", desc, "NinjaTrader 8"), bc, faq_ld], og_type="article",
         scripts=AFF_SCRIPT("../"), kind="h2h")


# ------------------------------------------------------------------ deals
def deals(emit):
    path = "deals.html"
    vis, bc = crumbs([("index.html", "Home"), (path, "Deals")])
    progs = sorted([p for p in A.load().values() if p.get("deals_page_allowed")], key=lambda p: (p["category"] != "prop firm", p["name"].lower()))
    with_code = [p for p in progs if p.get("code") and p.get("code_verified_on")]
    rows = []
    for p in progs:
        code = (f'<code>{esc(p["code"])}</code>' if p in with_code else '<span class="small">No verified code</span>')
        terms = esc(p["code_terms"]) if p in with_code and p.get("code_terms") else "—"
        ver = esc(p["code_verified_on"]) if p in with_code else "—"
        rows.append([f'<b>{esc(p["name"])}</b>', esc(p["category"].capitalize()), code, terms, ver,
                     A.visit_button(p["id"], "", label="Official site", cls="btn ghost sm")])
    empty = "" if with_code else ('<div class="empty" role="status"><p class="eyebrow">Status</p><h2>No verified codes right now.</h2>'
                                  '<p>We list a discount code only after we have confirmed it on the company\'s own dashboard or terms, with the date we checked. '
                                  'Today that list is empty. Firms run their own promotions on their sites; those change daily, so check there.</p></div>')
    head = ["Company", "Type", "Code", "Terms", "Verified on", "Link"]
    tr = "".join("<tr>" + "".join(f'<td data-l="{h}">{c}</td>' for h, c in zip(head, r)) + "</tr>" for r in rows)
    tb = ('<div class="tablewrap"><table class="intel-t deals-t"><caption>Prop firms first, then trading tools, each in alphabetical order. '
          'Never ordered by commission or discount size.</caption><thead><tr>' + "".join(f'<th scope="col">{h}</th>' for h in head) +
          f'</tr></thead><tbody>{tr}</tbody></table></div>')
    body = f"""
<section class="hero dark intel-hero"><div class="wrap narrow">
<p class="eyebrow">Deals</p>
<h1>Prop firm deals and discount codes</h1>
<p class="lead">Verified codes only. No expired codes, no guessed percentages, no “up to 90% off” headlines.</p>
</div></section>
<section class="intel-main"><div class="wrap intel-body">
{vis}
{empty}
<h2 id="table">Codes by company</h2>
{tb}
<h2 id="policy">How a code gets onto this page</h2>
<ul class="ticks">
<li>It comes from the company's own affiliate dashboard or published terms, never from a coupon site or a social post.</li>
<li>We record what it does, any conditions, and the date we verified it. A code we cannot re-verify is removed.</li>
<li>A discount changes what you pay, not what the evaluation asks of you. Compare the rules first in our <a href="intel/compare.html">comparison tables</a>.</li>
<li>If a code is an affiliate code, it says so next to it, and we may earn a commission at no extra cost to you. See our <a href="legal/affiliate-disclosure.html">affiliate disclosure</a>.</li></ul>
<h2 id="not-listed">Why some companies are not listed</h2>
<p>Some programs do not allow listings on coupon or deal pages. Tradesyncer's affiliate terms exclude coupon, deal and cashback sites, so it does not appear here even if we join its program later.</p>
<h2 id="before-you-buy">Before you buy any evaluation</h2>
<p>The cheapest evaluation is the one you pass. Check the drawdown type, consistency rule and automation policy on the <a href="intel/index.html">firm profiles</a>, then size the plan in the free <a href="tools/eval-planner.html">Evaluation Planner</a>. A monthly subscription costs more the longer you take; a one-time fee does not.</p>
{DISCLAIMER}
</div></section>"""
    emit(path, "Prop Firm Deals & Discount Codes (Verified Only) | TradeQuant",
         "Verified prop firm discount codes only, with terms and the date checked. No expired or invented codes. Prop firms and trading tools listed alphabetically.",
         body, [dict(ORG, **{"@context": "https://schema.org"}), bc], scripts=AFF_SCRIPT(""), kind="deals")


# ------------------------------------------------------------------ research articles
SEG3 = [("Passed", "s-gold"), ("Breached max loss", "s-ink"), ("Not passed in time", "s-open")]


def art_shell(path, eyebrow, h1, lead, body, label):
    vis, bc = crumbs([("index.html", "Home"), ("research.html", "Research"), (path, label)])
    return bc, f"""
<section class="hero dark intel-hero"><div class="wrap narrow"><p class="eyebrow">{eyebrow} · {F.VERIFIED_HUMAN}</p>
<h1>{esc(h1)}</h1><p class="lead">{esc(lead)}</p></div></section>
<section class="intel-main"><div class="wrap intel-body article-body">
{vis}
{body}
</div></section>"""


def art_drawdown(emit, g):
    path = "research/trailing-vs-eod-drawdown.html"
    D = RES["drawdown"]
    A_, B_ = D["examples"]["A"], D["examples"]["B"]
    a = D["assumptions"]
    e, z = D["edge"], D["zero"]
    bars = g["bars"]
    rowsA = [["Static", money(A_["static_floor"]), money(A_["static_room"])],
             ["End-of-day trailing", money(A_["eod_floor"]), money(A_["eod_room"])],
             ["Intraday trailing", money(A_["intraday_floor"]), money(A_["intraday_room"])]]
    rowsB = [[f"Day {i + 1}", ("+" if d["closed"] >= 0 else "−") + money(abs(d["closed"])), money(d["open_hi"]), money(d["balance"]),
              money(d["static_room"]), money(d["eod_room"]), money(d["intraday_room"])] for i, d in enumerate(B_)]
    chart = bars([(f"{lab} · positive edge", [e[k]["pass"], e[k]["breach"], e[k]["timeout"]]) for k, lab in
                  (("static", "Static"), ("eod", "EOD trailing"), ("intraday", "Intraday trailing"))] +
                 [(f"{lab} · no edge", [z[k]["pass"], z[k]["breach"], z[k]["timeout"]]) for k, lab in
                  (("static", "Static"), ("eod", "EOD trailing"), ("intraday", "Intraday trailing"))],
                 SEG3, f"Simulated: {RES['paths']:,} evaluations per row, the same trades scored under each rule.")
    simrows = [[lab, pct(s[k]["pass"]), pct(s[k]["breach"]), pct(s[k]["timeout"])] for s, nm in ((e, "Positive edge"), (z, "No edge")) for k, lab in
               (("static", nm + ", static"), ("eod", nm + ", EOD trailing"), ("intraday", nm + ", intraday trailing"))]
    rel_e = e["intraday"]["breach"] / e["static"]["breach"]
    firms_tbl = table(["Firm", "Evaluation", "Funded"], [
        ["Alpha Futures", "EOD trailing (breach can trigger on floating equity)", "EOD trailing"],
        ["Apex Trader Funding", UNVH, UNVH],
        ["Lucid Trading", "EOD trailing", "EOD trailing"],
        ["My Funded Futures", "EOD trailing (all plans)", "Builder/Pro EOD; Rapid intraday trailing"],
        ["Take Profit Trader", "EOD trailing (Test)", "PRO intraday; PRO+ EOD"],
        ["Topstep", "EOD balance, monitored in real time", "Trailing from a $0 start"],
        ["Tradeify", "EOD trailing", "EOD trailing"]], "intel-t", f"Drawdown types from each firm's own pages, verified {F.VERIFIED_HUMAN}.")
    body = f"""
<p class="hypo">{g['HYPO_LABEL']}</p>
<p>Every futures evaluation has a maximum loss line your account must never touch. The dollar amount gets the attention, but how the line <i>moves</i> decides how much risk you really have on any given day. Two accounts with the same $2,000 limit can leave you very different room after the same trades.</p>
<h2>Three ways to draw the line</h2>
<div class="formula">Static: floor = start − max loss (never moves)<br>EOD trailing: floor = highest end-of-day balance − max loss<br>Intraday trailing: floor = highest equity at any moment, open profit included − max loss<br>Room = equity − floor</div>
<p>Most firms stop the trailing once the floor reaches the starting balance, or $100 above it. From then on, a trailing drawdown behaves like a static one.</p>
<h2>Example 1: one trade that gives back its open profit</h2>
<p>A $50,000 account with a $2,000 max loss. A trade runs to {money(A_['peak_open'])} of open profit, then reverses and is stopped out for −{money(abs(A_['close_pnl']))}. The day closes at {money(A_['end_balance'])}.</p>
{table(["Rule", "Floor after the trade", "Room left"], rowsA, "intel-t")}
<p>The end-of-day account never saw the {money(A_['peak_open'])} because it was never banked. The intraday account did: the floor rose by {money(A_['peak_open'])} while the trade was open and stayed there. Same trade, {money(A_['eod_room'] - A_['intraday_room'])} less room.</p>
<h2>Example 2: three ordinary days</h2>
<p>Day 1 closes +{money(B_[0]["closed"])} at its high. Day 2 loses {money(abs(B_[1]["closed"]))}. Day 3 runs to +{money(B_[2]["open_hi"])} of open profit and closes +{money(B_[2]["closed"])}.</p>
{table(["Day", "Closed P&amp;L", "Peak open profit", "Balance", "Static room", "EOD room", "Intraday room"], rowsB, "intel-t")}
<p>After a winning first day, static room grows to {money(B_[0]['static_room'])}, but both trailing rules stay at {money(B_[0]['eod_room'])}: profit moves the floor up with you. By day 3 the intraday account has {money(B_[2]['eod_room'] - B_[2]['intraday_room'])} less room than the end-of-day account, purely from open profit that was not kept.</p>
<h2>Simulation: the same trades under each rule</h2>
<p>We simulated {RES['paths']:,} evaluations of a {a['contracts']} {a['instrument']} strategy ({money(a['ppv'])} per point) with a {a['stop']}-point stop and {a['tgt']}-point target, {a['trades_per_day']} trades a day for up to {a['days']} days, {money(a['fees_rt'], 2)} round-trip fees per contract, on a $50,000 account with a $2,000 max loss and a $3,000 target. Prices follow a random walk; the “positive edge” case has a small upward drift that produced a {pct(e['win_rate'], 1)} simulated win rate ({money(e['ev_per_trade'], 2)} per trade after fees), and the “no edge” case has none ({pct(z['win_rate'], 1)} win rate, {money(z['ev_per_trade'], 2)} per trade after fees).</p>
{chart}
{table(["Scenario", "Passed", "Breached", "Not passed in 30 days"], simrows, "intel-t")}
<h2>What the numbers say</h2>
<ul class="ticks">
<li><b>Same trades, different failure rates.</b> With a positive edge, intraday trailing breached {pct(e['intraday']['breach'])} of simulated accounts against {pct(e['eod']['breach'])} for end-of-day and {pct(e['static']['breach'])} for static: {rel_e:.1f} times the static rate.</li>
<li><b>Pass rates moved much less than breach rates</b> ({pct(e['static']['pass'])}, {pct(e['eod']['pass'])} and {pct(e['intraday']['pass'])}). The stricter rules mostly convert slow accounts into failed ones.</li>
<li><b>The intraday floor sat higher.</b> At each day's end it was on average {money(e['floor_gap_mean'])} above the end-of-day floor (90th percentile {money(e['floor_gap_p90'])}): that is risk room spent on open profit that was never banked.</li>
<li><b>No rule creates an edge.</b> With no edge, {pct(z['intraday']['breach'])} of intraday accounts and {pct(z['static']['breach'])} of static accounts breached. Gentler drawdown rules only make a missing edge fail more slowly.</li></ul>
<h2>How to size for the rule you actually have</h2>
<p>Size from <b>room left</b>, not from the account size. Under intraday trailing, count open profit as already spent: if a trade can run {money(A_['peak_open'])} in your favour before reversing, your floor can rise by that much. Practical responses are smaller size, partial exits that bank profit, or a firm with end-of-day trailing. Our free <a href="../tools/drawdown-calculator.html">trailing drawdown calculator</a> and <a href="../tools/eval-planner.html">Evaluation Planner</a> do this arithmetic for you.</p>
<h2>Which firms use which rule</h2>
{firms_tbl}
<p>Details and sources for each firm are on its <a href="../intel/index.html">profile</a>. Rules change; confirm them before you trade.</p>
<p class="small">Limitations: random-walk prices, fixed stop and target filled exactly, no slippage beyond fees, no daily loss limit, no news gaps. Trailing floors lock at the starting balance. Simplified rules that are not any one firm's. Script: engine/intel_research.py, fixed seeds.</p>
<p class="disclaimer">{g['CFTC_441']}</p>"""
    lead = "The same $2,000 limit can leave you very different room after the same trades. Worked examples and a 10,000-path simulation of static, end-of-day and intraday trailing drawdown."
    bc, html_ = art_shell(path, "Prop Firm Rules · Risk & Sizing", "Trailing vs EOD drawdown: how much risk you really have", lead, body, "Trailing vs EOD drawdown")
    desc = "Trailing vs end-of-day vs static drawdown in prop firm evaluations: worked examples and a 10,000-path simulation of how much risk room each rule really leaves."
    emit(path, "Trailing vs EOD Drawdown: How Much Risk You Really Have | TradeQuant", desc, html_,
         [article_ld(path, "Trailing vs EOD drawdown: how much risk you really have", desc, "Risk & Sizing"), bc], og_type="article", kind="article")


def art_consistency(emit, g):
    path = "research/consistency-rules-math.html"
    C = RES["consistency"]
    m, e, z, asm = C["math"], C["edge"], C["zero"], C["assumptions"]
    T = m["target"]
    mrows = [[pct(r["c"]), money(r["max_best_day_at_target"]), str(r["min_days"]), money(r["hero_1500_total_needed"]),
              money(r["hero_1500_extra"]), money(r["hero_2000_total_needed"]), money(r["hero_2000_extra"])] for r in m["rows"]]
    names = [("none", "No rule"), ("50", "50%"), ("40", "40%"), ("30", "30%"), ("20", "20%")]
    srows = [[lab, pct(s[k]["pass"]), pct(s[k]["breach"]), "—" if s[k]["median_days"] is None else f"{s[k]['median_days']:.0f}",
              pct(s[k]["delayed_share_of_passes"]), "—" if s[k]["median_extra_days_when_delayed"] is None else f"{s[k]['median_extra_days_when_delayed']:.0f}"]
             for s, nm in ((e, "edge"), (z, "zero")) for k, lab in [(k, f"{'Positive edge' if nm == 'edge' else 'No edge'}, {l}") for k, l in names]]
    chart = g["bars"]([(f"{'Positive edge' if s is e else 'No edge'} · {l}", [s[k]["pass"], s[k]["breach"], s[k]["timeout"]])
                       for s in (e, z) for k, l in names], SEG3, f"Simulated: {RES['paths']:,} evaluations per row, the same daily P&L paths under each rule.")
    r40 = next(r for r in m["rows"] if r["c"] == 0.4)
    firms_tbl = table(["Firm", "Evaluation", "Funded / payout"], [
        ["Alpha Futures", "Zero none; Standard 50%; Advanced 40%", "Zero and Standard 40%; Advanced none"],
        ["Apex Trader Funding", UNVH, UNVH],
        ["Lucid Trading", "LucidFlex 40% (50% add-on)", "LucidFlex none; LucidDirect 20%"],
        ["My Funded Futures", "Builder none; Rapid and Pro 50%", "Builder 50%; Rapid none; Pro policy-based"],
        ["Take Profit Trader", "50% (Classic Test)", "None"],
        ["Topstep", "Best day below 55% of the profit target", "Standard none; Consistency path 40%"],
        ["Tradeify", "40% (Select)", "None"]], "intel-t", f"From each firm's own pages, verified {F.VERIFIED_HUMAN}.")
    body = f"""
<p class="hypo">{g['HYPO_LABEL']}</p>
<p>A consistency rule caps how much of your profit may come from your best day. It sounds like a style rule. It is really arithmetic, and the arithmetic decides how many days you need and how much extra profit one big day costs you.</p>
<h2>The rule as a formula</h2>
<div class="formula">Rule: best day ≤ c × total profit<br>Profit needed to pass = max(target, best day ÷ c)<br>Minimum winning days = ceiling(1 ÷ c)<br>Daily cap that never extends the evaluation = c × target</div>
<p>Most firms measure against <b>total profit</b>. Topstep measures against the <b>profit target</b> instead: on the 50K your best day must stay below 55% × {money(T)} = {money(m['topstep_55_cap'])}, and going over raises the target. Lucid's LucidDirect applies 20% to each payout cycle's profit. LucidFlex evaluations use 40%, or 50% with a paid add-on: <a href="lucidflex-consistency-40-vs-50.html">the LucidFlex numbers by account size</a>.</p>
<h2>What each percentage costs on a {money(T)} target</h2>
{table(["Rule (c)", "Largest day that still passes at the target", "Minimum days", "Profit needed after a $1,500 day", "Extra beyond target", "Profit needed after a $2,000 day", "Extra beyond target"], mrows, "intel-t")}
<p>Read the 40% row: with a {money(T)} target, no day may exceed {money(r40['max_best_day_at_target'])} if you want to finish exactly at the target, and you need at least {r40['min_days']} winning days. One {money(2000)} day lifts the profit you need to {money(r40['hero_2000_total_needed'])}, {money(r40['hero_2000_extra'])} more than the target. At 20% the same day forces {money(next(r for r in m['rows'] if r['c'] == 0.2)['hero_2000_total_needed'])} of total profit.</p>
<h2>Simulation: how often does the rule bite?</h2>
<p>We simulated {RES['paths']:,} evaluations with daily P&amp;L drawn from a normal distribution (mean {money(asm['mu_edge'])} a day for the positive-edge case, $0 for no edge; standard deviation {money(asm['sigma'])}), a soft {money(asm['dll'])} daily loss limit, a {money(asm['mll'])} end-of-day trailing max loss that locks at the starting balance, a {money(asm['target'])} target and up to {asm['days']} trading days. Each rule was applied to the same daily paths. Breaches are checked on the daily close.</p>
{chart}
{table(["Scenario", "Passed", "Breached", "Median days to pass", "Passes delayed by the rule", "Median extra days when delayed"], srows, "intel-t")}
<h2>What the numbers say</h2>
<ul class="ticks">
<li><b>With an edge, the rule mostly costs time.</b> At 40%, {pct(e['40']['delayed_share_of_passes'])} of passes reached the target before the rule was satisfied and needed a median {e['40']['median_extra_days_when_delayed']:.0f} more days. The pass rate moved from {pct(e['none']['pass'])} to {pct(e['40']['pass'])}.</li>
<li><b>Tight rules cost passes, not only days.</b> At 20%, passes fell to {pct(e['20']['pass'])} and the median evaluation took {e['20']['median_days']:.0f} days instead of {e['none']['median_days']:.0f}.</li>
<li><b>The rule filters luck.</b> With no edge, {pct(z['none']['pass'])} of accounts passed with no rule but only {pct(z['20']['pass'])} at 20%. Consistency rules hit lucky streaks harder than steady edges, which is presumably why firms use them.</li>
<li><b>Extra days mean extra drawdown risk.</b> At 40%, {pct(e['40']['target_hit_then_failed'], 1)} of all accounts reached the target, failed the consistency test, and breached before they could fix it.</li></ul>
<h2>How to trade with a consistency rule</h2>
<p>Set a <b>daily profit cap</b> of c × target and stop adding trades once you reach it: {money(r40['max_best_day_at_target'])} a day under a 40% rule on a {money(T)} target. A capped day never extends the evaluation. If a big day happens anyway, recompute the profit you now need with max(target, best day ÷ c) rather than guessing. Our free <a href="../tools/consistency-rule-calculator.html">consistency rule calculator</a> does it, and the <a href="../tools/eval-planner.html">Evaluation Planner</a> builds the cap into your plan.</p>
<h2>Consistency rules by firm</h2>
{firms_tbl}
<p class="small">Limitations: daily P&amp;L is drawn independently from a normal distribution floored at the daily loss limit; real P&amp;L is fat-tailed and autocorrelated. Intraday drawdown touches are not modelled. Rules are simplified and are not any one firm's. Script: engine/intel_research.py, fixed seeds.</p>
<p class="disclaimer">{g['CFTC_441']}</p>"""
    lead = "A consistency rule is arithmetic: it sets how many days you need and what one big day costs. Formulas, a table for 20% to 50% rules, and a 10,000-path simulation."
    bc, html_ = art_shell(path, "Prop Firm Rules · Quant Research", "Consistency rules explained with the math", lead, body, "Consistency rules math")
    desc = "Prop firm consistency rules explained with formulas: minimum days, daily profit caps, what a big day costs at 20–50%, and a 10,000-path simulation of pass rates."
    emit(path, "Prop Firm Consistency Rules Explained With the Math | TradeQuant", desc, html_,
         [article_ld(path, "Consistency rules explained with the math", desc, "Prop Firm Rules"), bc], og_type="article", kind="article")


def art_automation(emit, g):
    path = "research/automate-prop-firm-evaluation.html"
    a = RES["automation"]
    counts = {}
    for f in F.FIRMS:
        counts[f["auto"]] = counts.get(f["auto"], 0) + 1
    both = [f["name"] for f in F.FIRMS if f["auto"] == "Allowed" and f["nt8"] == "Yes"]
    rows = [[f'<a href="../intel/{f["slug"]}.html">{esc(f["name"])}</a>', pill(f["auto"], f["auto_cls"]), esc(f["auto_note"]),
             pill(f["nt8"], f["nt8_cls"]), esc(f["nt8_note"])] for f in F.FIRMS]
    tbl = table(["Firm", "Automation", "What the policy says", "NinjaTrader 8", "Detail"], rows, "intel-t",
                f"Alphabetical. From each firm's own pages, verified {F.VERIFIED_HUMAN}. Exact quotes and links are on each firm profile.")
    q = F.q
    U = F.U
    body = f"""
<p>Short answer: at {counts.get('Allowed', 0)} of the {len(F.FIRMS)} firms we track, the written policy allows automated strategies; at {counts.get('Conditional', 0)} it allows them under conditions; at {counts.get('Prohibited', 0)} it prohibits them. Only {len(both)} — {' and '.join(both)} — combine an automation-friendly policy with NinjaTrader 8 for new accounts.</p>
{tbl}
<h2>The firms that say yes</h2>
<p><b>My Funded Futures</b> allows traders to use {q("automated trading strategies tailored to their own specific settings", U["mff_fair"])}, but not high-frequency trading or tools that exploit simulated fills. <b>Lucid Trading</b> is the most direct: {q("Automated trading systems and trade copiers are permitted", U["lu_perm"])}. <b>Topstep</b> says {q("Automated strategies can be used in the Trading Combine and Funded Accounts.", U["ts_auto"])} New Topstep accounts, however, run only on TopstepX, not NinjaTrader 8.</p>
<h2>The firm that says “yes, if”</h2>
<p><b>Tradeify</b> allows bots under conditions: you must be the sole owner, run it only at Tradeify, avoid HFT and accept verification, possibly {q("a live video of you enabling the code on your own PC", U["td_guide"])}. The exclusive-use condition rules out running one strategy across Tradeify and another firm.</p>
<h2>The firms that say no</h2>
<p><b>Alpha Futures</b>: {q("any other type of full automation is strictly forbidden", U["al_prohib"])}; signal indicators are fine if you place every trade by hand. <b>Apex Trader Funding</b>: {q("No Automation or Algorithm Usage allowed", U["ap_prohib"])}. <b>Take Profit Trader</b>: {q("No Trading Bots or Algos.", U["tpt_utp"])}, on every account type.</p>
<h2>Limits that apply even where automation is allowed</h2>
{table(["Limit", "Where", "Threshold"], [
        ["High-frequency trading", "Every firm that allows automation", "Banned; Alpha cites over " + str(a['alpha_hft_trades_per_day']) + " trades a day (about " + str(a['alpha_hft_trades_per_hour_6_5h']) + " an hour over a 6.5-hour session)"],
        ["Microscalping", "Lucid Trading", f"Flagged if over {pct(a['lucid_micro_share'])} of profit comes from trades of {a['lucid_micro_seconds']} seconds or less"],
        ["Payout holding time", "Tradeify (funded)", f"Over {pct(a['tradeify_micro_share'])} of trades and profit from trades held over {a['tradeify_micro_seconds']} seconds"],
        ["Tier 1 news", "My Funded Futures", "Flat 2 minutes before and after; banned in Rapid and Pro funded"],
        ["Simulated-fill exploits", "MFF, Topstep, Lucid", "Banned"],
        ["Inactivity", "MFF / Tradeify / Alpha / Lucid", f"{a['mff_calendar_days']} days / 1 trade a week / 10 trading days (about {a['alpha_10_trading_days_calendar']} calendar days) / {a['lucid_calendar_days']} days, then deleted"]], "intel-t")}
<h2>Evaluation vs funded: the rules can change under your bot</h2>
<p>An automated strategy tuned on the evaluation can meet different rules after funding. MFF Rapid moves from end-of-day to intraday trailing drawdown. Take Profit Trader's PRO account does the same, though automation is banned there anyway. MFF Builder adds a 50% consistency rule per payout cycle. Lucid's LucidDirect uses a 20% rule. Re-run your sizing for the funded rules; our article on <a href="trailing-vs-eod-drawdown.html">trailing vs EOD drawdown</a> shows how much an intraday floor can cost.</p>
<h2>A compliance checklist for an automated evaluation</h2>
<ol class="steps">
<li>Save a dated copy of the firm's automation policy and of any support answer you rely on.</li>
<li>Confirm the platform: NinjaTrader 8 on a new account, at the stage you are buying.</li>
<li>Test with realistic slippage and fees; a strategy that only works on perfect simulated fills is exactly what firms ban.</li>
<li>Code a news filter, a daily loss stop inside the firm's limit, and a daily profit cap for any consistency rule.</li>
<li>Lock net direction per underlying across every account and firm, to stay clear of hedging rules.</li>
<li>Run an inactivity watchdog with alerts before each firm's deadline.</li>
<li>Keep one owner per strategy and never share devices, IP addresses or copiers with another trader.</li></ol>
<p>Related: <a href="../intel/best-prop-firms-ninjatrader-8-automation.html">best prop firms for NinjaTrader 8 automation</a> and the <a href="../intel/compare.html">full comparison</a>.</p>
{DISCLAIMER}"""
    lead = "Firm-by-firm automation policies from the firms' own pages, NinjaTrader 8 support, the limits that still apply, and a compliance checklist for running a strategy on an evaluation."
    bc, html_ = art_shell(path, "NinjaTrader 8 · Prop Firm Rules", "Can you automate a prop firm evaluation? Firm-by-firm rules (Dec 2026)", lead, body, "Automating an evaluation")
    desc = "Can you use a bot on a futures prop firm evaluation? Verified Dec 2026 automation policies for 7 firms, NinjaTrader 8 support, HFT and news limits, and a checklist."
    emit(path, "Can You Automate a Prop Firm Evaluation? Firm-by-Firm Rules (Dec 2026)", desc, html_,
         [article_ld(path, "Can you automate a prop firm evaluation? Firm-by-firm rules (Dec 2026)", desc, "NinjaTrader 8"), bc], og_type="article",
         kind="article")


# ------------------------------------------------------------------ research index
def research_index(emit, g):
    cats = [
        ("Prop Firm Rules", [("research/lucidflex-consistency-40-vs-50.html", "LucidFlex consistency rule: 40% standard, 50% add-on (Dec 2026)", "Best-day cap and minimum days for every LucidFlex size, verified.", "New"),
                             ("research/consistency-rules-math.html", "Consistency rules explained with the math", "Formulas, minimum days and a 10,000-path simulation.", "New"),
                             ("research/automate-prop-firm-evaluation.html", "Can you automate a prop firm evaluation? Firm-by-firm rules (Dec 2026)", "Automation policies of seven firms, quoted and dated.", "New"),
                             ("intel/index.html", "Prop Firm Intelligence Center", "Verified rules for seven futures prop firms.", "Hub"),
                             ("intel/compare.html", "Prop firm comparison tables", "Sortable: automation, NT8, drawdown, consistency, price.", "Tables")]),
        ("Risk & Sizing", [("research/trailing-vs-eod-drawdown.html", "Trailing vs EOD drawdown: how much risk you really have", "Worked examples and a simulation of three drawdown rules.", "New"),
                           ("research.html#drawdown", "Trailing vs static drawdown, explained", "The primer: where the max-loss line sits.", "Primer"),
                           ("research.html#losing-streaks", "Losing streaks are math, not bad luck", "How often six losses in a row really happen.", "Primer"),
                           ("research.html#sizing", "Position sizing for prop evaluations", "From loss per trade back to contracts.", "Primer")]),
        ("NinjaTrader 8", [("intel/best-prop-firms-ninjatrader-8-automation.html", "Best prop firms for NinjaTrader 8 automation", "Which firms allow NT8 strategies on new accounts.", "Guide"),
                           ("research/automate-prop-firm-evaluation.html", "Automating an evaluation: compliance checklist", "HFT, news, hedging and inactivity limits.", "Checklist")]),
        ("Quant Research", [("research/toolkit-default-study.html", "Hybrid Method Toolkit: default settings study", "A Monte Carlo check of the Toolkit's defaults.", "Simulated"),
                            ("prop-pass-experiment.html", "The Prop Pass Experiment", "Rule-aware automation on simulated evaluations.", "Ongoing")]),
        ("Case Studies", [("case-studies.html", "Five accounts, worked through", "Hypothetical scenarios from a first evaluation to automation.", "Hypothetical")]),
    ]
    toc = "".join(f'<a href="#{re.sub("[^a-z0-9]+", "-", c.lower()).strip("-")}">{esc(c)}</a>' for c, _ in cats)
    blocks = ""
    for c, items in cats:
        cid = re.sub("[^a-z0-9]+", "-", c.lower()).strip("-")
        li = "".join(f'<li><span class="q"><b>{esc(t)}</b><br>{esc(d)}</span><a class="a" href="{p}">Read <span class="arr">→</span><small>{esc(tag)}</small></a></li>' for p, t, d, tag in items)
        blocks += f'<div class="pubcat" id="{cid}"><p class="eyebrow">{esc(c)}</p><ul class="chooser">{li}</ul></div>'
    itemlist = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "TradeQuant Research & Insights", "url": SITE + "/research.html",
                "publisher": ORG, "hasPart": [{"@type": "Article", "headline": t, "url": SITE + "/" + p.split("#")[0]}
                                              for _, items in cats for p, t, _d, _t in items if p.startswith("research/")]}
    vis, bc = crumbs([("index.html", "Home"), ("research.html", "Research")])
    body = f"""
<section class="hero dark"><div class="wrap narrow"><p class="eyebrow">Research &amp; Insights</p>
<h1>The math behind passing.</h1>
<p class="lead">Original, sourced research on prop firm rules, risk and NinjaTrader 8 automation. Every number is computed in Python; every simulated result is labeled as simulated.</p></div></section>
<section style="padding-top:48px;padding-bottom:0"><div class="wrap narrow">
{vis}
<nav class="toc" aria-label="Categories">{toc}</nav>
{blocks}
</div></section>
<section style="padding-top:40px"><div class="wrap narrow">
<p class="eyebrow" id="primers">Primers</p>
{g['_RESEARCH_ARTICLES']}
<p class="small" style="margin-top:40px">Educational content, not financial advice. Examples and simulated figures are hypothetical, have inherent limitations and do not guarantee future results. Prop firm rules change often; verify current rules with your firm. See our <a href="legal/risk-disclosure.html">risk disclosure</a>.</p>
</div></section>"""
    emit("research.html", "Research & Insights: Prop Firm Rules, Risk Math & NinjaTrader 8 | TradeQuant",
         "Original, sourced research for futures prop traders: drawdown and consistency math, firm-by-firm automation rules, NinjaTrader 8 guides and simulations.",
         body, [itemlist, bc], kind="index")


# ------------------------------------------------------------------ llms.txt
def llms(pages):
    lines = ["# TradeQuant Futures", "",
             "> Quantitative planning, risk and NinjaTrader 8 automation tools and research for futures prop firm traders. "
             "Prop firm rules are verified on each firm's own website, dated, and linked to sources; unconfirmed values are labeled "
             "\"Not verified\". Firms are listed alphabetically and never ordered by commission. Education only, not financial advice.", "",
             f"Rules last verified: {VERIFIED}.", "",
             "## Prop Firm Intelligence Center"]
    for p, t, d, k in pages:
        if k in ("hub", "firm", "compare", "h2h"):
            lines.append(f"- [{t}]({SITE}/{p}): {d}")
    lines += ["", "## Research"]
    for p, t, d, k in pages:
        if k in ("article", "index"):
            lines.append(f"- [{t}]({SITE}/{p}): {d}")
    lines += ["", "## Tools",
              f"- [Evaluation Planner]({SITE}/tools/eval-planner.html): free planner with verified firm presets; sizing, daily stops, consistency cap and a Monte Carlo of pass odds.",
              f"- [Trading calculators]({SITE}/tools/index.html): position size, trailing drawdown, daily loss lockout, consistency rule, payout eligibility.",
              f"- [Firm presets (JSON)]({SITE}/data/firms.json): evaluation-stage rules with source_url and verified_on per preset.", "",
              "## Other", f"- [Deals]({SITE}/deals.html): verified discount codes only (currently none).",
              f"- [Products]({SITE}/products.html)", f"- [Affiliate disclosure]({SITE}/legal/affiliate-disclosure.html)",
              f"- [Risk disclosure]({SITE}/legal/risk-disclosure.html)", ""]
    open(os.path.join(DOCS, "llms.txt"), "w", encoding="utf-8").write("\n".join(lines))


# ------------------------------------------------------------------ entry point
def build(page_fn):
    g = page_fn.__globals__
    emit = Emitter(page_fn)
    pmap = presets()
    hub(emit, pmap)
    for f in F.FIRMS:
        firm_page(emit, f, pmap)
    compare(emit)
    head_to_heads(emit)
    best_nt8(emit)
    deals(emit)
    art_drawdown(emit, g)
    art_consistency(emit, g)
    art_automation(emit, g)
    research_index(emit, g)  # replaces the research.html written earlier by site_build.py
    sm = g.get("SITEMAP")
    if isinstance(sm, list):  # keep one sitemap entry per page
        seen = set()
        sm[:] = [p for p in sm if not (p in seen or seen.add(p))]
    llms(emit.pages)
    return emit.pages


if __name__ == "__main__" and "--sync" in sys.argv:
    shutil.copyfile(RESEARCH_SRC, SNAP)
    print("synced", SNAP)
