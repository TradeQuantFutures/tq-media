"""Checks for the Prop Firm Intelligence Center, Deals and Research pages (build_intel.py). Run after site_build.py:
    python3 tests/intel_test.py
"""
import glob, json, os, re, sys
from urllib.parse import unquote

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DOCS = os.path.join(ROOT, "docs")
sys.path.insert(0, ROOT)
import tq_affiliates as A  # noqa: E402

fails = []


def check(c, m):
    if not c:
        fails.append(m)


def read(p):
    return open(os.path.join(DOCS, p), encoding="utf-8").read()


UNV = "Not verified — check the firm's site"
FIRMS = ["alpha-futures", "apex-trader-funding", "lucid-trading", "my-funded-futures", "take-profit-trader", "topstep", "tradeify"]
PAGES = (["intel/index.html", "intel/compare.html", "intel/mff-vs-lucid.html", "intel/topstep-vs-mff.html",
          "intel/best-prop-firms-ninjatrader-8-automation.html", "deals.html", "research.html",
          "research/trailing-vs-eod-drawdown.html", "research/consistency-rules-math.html", "research/automate-prop-firm-evaluation.html"]
         + [f"intel/{f}.html" for f in FIRMS])
BOILER = [r'<div class="visit">.*?</div>', r'<p class="small intel-disc">.*?</p>', r'<nav class="crumbs".*?</nav>',
          r'<nav class="toc".*?</nav>', r'<ol class="sources">.*?</ol>', r"<script.*?</script>"]


def content_words(h):
    m = re.search(r"<main>(.*)</main>", h, re.S).group(1)
    for b in BOILER:
        m = re.sub(b, " ", m, flags=re.S)
    return len(re.sub(r"<[^>]+>", " ", m).split())


def jsonld(h):
    out = []
    for s in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try:
            out.append(json.loads(s))
        except ValueError as e:
            fails.append(f"invalid JSON-LD: {e}")
    return out


progs = A.load()
for p in PAGES:
    check(os.path.exists(os.path.join(DOCS, p)), f"missing page {p}")
    if not os.path.exists(os.path.join(DOCS, p)):
        continue
    h = read(p)
    url = "https://www.tradequantfutures.com/" + p
    check(f'<link rel="canonical" href="{url}">' in h, f"{p}: canonical")
    check('property="og:title"' in h and 'property="og:description"' in h and f'property="og:url" content="{url}"' in h, f"{p}: Open Graph")
    t = re.search(r"<title>(.*?)</title>", h).group(1)
    d = re.search(r'<meta name="description" content="(.*?)">', h).group(1)
    check(20 <= len(t) <= 90, f"{p}: title length {len(t)}")
    check(70 <= len(d) <= 170, f"{p}: description length {len(d)}")
    lds = jsonld(h)
    types = [x.get("@type") for x in lds]
    check("BreadcrumbList" in types, f"{p}: no BreadcrumbList JSON-LD")
    check("GTM-53M3VQ74" in h, f"{p}: Google tag missing")
    check(re.search(r"\$200\b", h) is None, f"{p}: banned figure")
    check(re.search(r"\bAI\b|virtual presenter|not a real person", re.sub(r"<script.*?</script>", "", h, flags=re.S)) is None, f"{p}: AI/virtual wording")
    for qt in re.findall(r'<q class="fq">(.*?)</q>', h, re.S):
        check(len(qt.split()) <= 15, f"{p}: quote over 15 words: {qt}")
    # every Visit button: correct href/rel for the JSON entry, inline disclosure, disclosure link
    for m in re.finditer(r'<a class="[^"]*" href="([^"]+)" rel="([^"]+)" target="_blank" data-aff="([^"]+)" aria-describedby="([^"]+)">', h):
        href, rel, pid, nid = m.groups()
        pr = progs.get(pid)
        check(pr is not None, f"{p}: unknown affiliate id {pid}")
        if pr:
            exp_href, exp_rel, aff = A.resolve(pr)
            check(href.replace("&amp;", "&") == exp_href and rel == exp_rel, f"{p}: {pid} link/rel mismatch")
        note = re.search(rf'<p class="aff-note" id="{nid}">(.*?)</p>', h, re.S)
        check(note is not None and "legal/affiliate-disclosure.html" in note.group(1), f"{p}: {pid} button without inline disclosure")

for f in FIRMS:
    p = f"intel/{f}.html"
    h = read(p)
    n = content_words(h)
    check(900 <= n <= 1500, f"{p}: {n} content words (want 900-1500)")
    types = [x.get("@type") for x in jsonld(h)]
    check("FAQPage" in types, f"{p}: no FAQPage JSON-LD")
    faq = next(x for x in jsonld(h) if x.get("@type") == "FAQPage")
    check(len(faq["mainEntity"]) == h.count("<details><summary>"), f"{p}: FAQ JSON-LD does not match visible FAQ")
    check("data-aff=" in h, f"{p}: no Visit button")
    check(h.count('id="automation"') == 1 and h.count('id="ninjatrader-8"') == 1 and 'id="multi-account"' in h and 'id="fit"' in h and 'id="planner"' in h,
          f"{p}: missing a required section")
    check("inactivity" in h.lower(), f"{p}: no inactivity rules")
    for link in re.findall(r'href="\.\./tools/eval-planner\.html#firm=([a-z0-9-]+)', h):
        ids = {x["id"] for x in json.load(open(os.path.join(DOCS, "data", "firms.json")))["firms"]}
        check(link in ids, f"{p}: planner deep link to unknown preset {link}")
apex = read("intel/apex-trader-funding.html")
check(apex.count(UNV) + apex.count('title="' + UNV.replace("'", "&#x27;") + '"') + apex.count("Not verified</span>") >= 15, "apex: should be mostly unverified")
check("No Automation or Algorithm Usage allowed" in apex, "apex: verified automation quote missing")

# compare: default order alphabetical, sortable, no commission column
cmp_ = read("intel/compare.html")
for tb in re.findall(r'<table class="sortable.*?</table>', cmp_, re.S):
    firsts = re.findall(r'<tr><td data-v="([^"]*)"', tb)
    check(firsts == sorted(firsts), "compare: default order is not alphabetical")
    check("commission" not in re.sub(r"<[^>]+>", " ", tb.split("<tbody>")[0]).lower(), "compare: commission column")
check('aria-sort=ascending' in cmp_ and "table.sortable" in cmp_, "compare: sort JS/state missing")

# deals: empty state, never a code without a verified date
deals = read("deals.html")
coded = [x for x in progs.values() if x.get("code")]
if not coded:
    check("No verified codes right now" in deals and "<code>" not in deals, "deals: empty state")
for x in coded:
    check(bool(x.get("code_verified_on")), f"affiliates.json: {x['id']} has a code without code_verified_on")
check("tradesyncer" not in deals.lower().split("why some companies")[0], "deals: Tradesyncer must not be listed (its terms ban deal sites)")

# affiliates.json
data = json.load(open(A.PATH))
check([p["name"].lower() for p in data["programs"] if p["category"] == "prop firm"] ==
      sorted(p["name"].lower() for p in data["programs"] if p["category"] == "prop firm"), "affiliates.json: prop firms not alphabetical")
for x in data["programs"]:
    for k in ("id", "name", "official_url", "affiliate_url", "status", "disclosure"):
        check(k in x, f"affiliates.json: {x.get('id')} missing {k}")
# helper behaviour with an approved link
fake = {"id": "x", "name": "X", "official_url": "https://x.example", "affiliate_url": "https://x.example/?ref=tq"}
check(A.resolve(fake) == ("https://x.example/?ref=tq", "sponsored noopener", True), "resolve: affiliate")
fake["affiliate_url"] = None
check(A.resolve(fake) == ("https://x.example", "noopener", False), "resolve: fallback")

# articles: Article JSON-LD, og:type article, simulated labels
for p in ("research/trailing-vs-eod-drawdown.html", "research/consistency-rules-math.html", "research/automate-prop-firm-evaluation.html"):
    h = read(p)
    check("Article" in [x.get("@type") for x in jsonld(h)], f"{p}: Article JSON-LD")
    check('<meta property="og:type" content="article">' in h, f"{p}: og:type")
for p in ("research/trailing-vs-eod-drawdown.html", "research/consistency-rules-math.html"):
    h = read(p)
    check("HYPOTHETICAL OR SIMULATED PERFORMANCE RESULTS" in h and "Simulated" in h, f"{p}: simulated labels")
res = read("research.html")
for cat in ("Prop Firm Rules", "Risk &amp; Sizing", "NinjaTrader 8", "Quant Research", "Case Studies"):
    check(cat in res, f"research.html: category {cat}")
for anchor in ('id="drawdown"', 'id="losing-streaks"', 'id="sizing"'):
    check(anchor in res, f"research.html: legacy anchor {anchor} lost")

# nav, sitemap, llms.txt
idx = read("index.html")
check('href="intel/index.html">Prop Firms</a>' in idx and 'href="deals.html">Deals</a>' in idx, "nav: Prop Firms / Deals")
sm = open(os.path.join(DOCS, "sitemap.xml")).read()
locs = re.findall(r"<loc>(.*?)</loc>", sm)
check(len(locs) == len(set(locs)), "sitemap: duplicate URLs")
check(all("<lastmod>" in l for l in sm.splitlines() if "<loc>" in l), "sitemap: lastmod")
for p in PAGES:
    check(f"https://www.tradequantfutures.com/{p}" in locs, f"sitemap: {p} missing")
llms = open(os.path.join(DOCS, "llms.txt"), encoding="utf-8").read()
check(llms.startswith("# TradeQuant Futures") and "intel/compare.html" in llms, "llms.txt content")
for pat in (r"\$200\b", r"AI agents?", r"\brevenue\b", r"business experiment", r"\bAI\b"):
    check(re.search(pat, llms, re.I if pat != r"\bAI\b" else 0) is None, f"llms.txt: banned /{pat}/")

if fails:
    print("\n".join("FAIL " + f for f in fails))
    sys.exit(1)
print(f"intel_test: all checks passed ({len(PAGES)} pages)")
