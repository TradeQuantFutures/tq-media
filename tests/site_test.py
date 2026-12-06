"""Site content and compliance checks for the generated docs/. Run after `python3 site_build.py`:
    python3 tests/site_test.py
"""
import glob, os, re, sys
from urllib.parse import urlparse

DOCS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


pages = {os.path.relpath(f, DOCS): open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(DOCS, "**", "*.html"), recursive=True)}
sitemap = open(os.path.join(DOCS, "sitemap.xml")).read()

# 1. Retired pages are gone; the hand-made study page is kept and listed.
check("ai-experiment.html" not in pages, "ai-experiment.html still exists")
check("research/toolkit-default-study.html" in pages, "manual page research/toolkit-default-study.html is missing")
check("research/toolkit-default-study.html" in sitemap, "manual study page not in sitemap")
check("ai-experiment" not in sitemap, "sitemap still lists ai-experiment")

# 2. Banned public messaging (business experiment, AI operations, old tagline, fake content).
BANNED = [r"\$200\b", r"AI agents?", r"AI[- ]assist", r"operated with AI", r"\brevenue\b", r"net profit", r"starting capital",
          r"Human Intelligence", r"farming", r"PLACEHOLDER", r"ai-experiment", r"business experiment", r"\[PENDING", r"founder approval"]
for path, html in pages.items():
    for pat in BANNED:
        m = re.search(pat, html, re.I)
        check(m is None, f"{path}: banned text /{pat}/ found: ...{html[max(0, m.start()-40):m.end()+40] if m else ''}...")
    for m in re.finditer(r"experiment", html, re.I):
        ctx = html[max(0, m.start() - 12):m.end()]
        check(re.search(r"prop.pass.experiment", ctx, re.I) is not None, f"{path}: 'experiment' outside Prop Pass Experiment: {ctx}")
    check(re.search(r"<!--", html) is None, f"{path}: HTML comment found (drafts must not ship in page source)")
    check('class="quote"' not in html, f"{path}: testimonial component rendered")

# 3. Every generated page carries the risk footer; manual page is exempt.
for path, html in pages.items():
    if path == "research/toolkit-default-study.html":
        continue
    check("substantial risk of loss" in html, f"{path}: missing risk disclosure footer")
    check("Quantitative Precision. Intelligent Automation." in html, f"{path}: missing tagline in footer")

# 4. Case studies: labels and hypothetical disclaimers on every case.
cs = pages.get("case-studies.html", "")
check(cs.count('<article class="case"') == 5, "case-studies: expected 5 cases")
check(cs.count("Hypothetical example for education. Not actual trading results.") >= 6, "case-studies: hypothetical label missing")
check(cs.count("HYPOTHETICAL OR SIMULATED PERFORMANCE RESULTS HAVE CERTAIN LIMITATIONS") == 5, "case-studies: CFTC 4.41 text missing on a case")
check("portfolio scaling" in cs.lower(), "case-studies: 'portfolio scaling' phrase missing")
for k in ("case-studies.html",):
    check(f'href="{k}"' in pages["index.html"], f"index: no link to {k}")

# 5. Engine is always described as in development.
for path, html in pages.items():
    for m in re.finditer(r"Account Intelligence Engine", html):
        window = html[m.start():m.start() + 600]
        check(re.search(r"in development", window, re.I), f"{path}: Account Intelligence Engine mention without 'in development' nearby")

# 6. Founding Members invite discloses the incentive and requires no positive review.
idx = pages["index.html"]
check("30% off" in idx and "No review or rating is required" in idx and "mailto:tradequantfutures@gmail.com?subject=Founding%20Member" in idx,
      "index: Founding Members block incomplete")

# 7. Internal links resolve.
for path, html in pages.items():
    base = os.path.dirname(path)
    for href in re.findall(r'href="([^"]+)"', html):
        u = urlparse(href)
        if u.scheme or href.startswith(("#", "mailto:")) or "'+" in href:  # skip JS-built links
            continue
        target = os.path.normpath(os.path.join(base, u.path))
        check(os.path.exists(os.path.join(DOCS, target)), f"{path}: broken link {href}")

# 8. Free capture links: every free tool page offers the cheat sheet, and every cheat-sheet / waitlist link
#    matches the one URL set in assets/site.js (fix: python3 free_links.py).
sys.path.insert(0, os.path.join(DOCS, ".."))
import free_links
urls = free_links.site_urls()
for path, html in pages.items():
    _, hits = free_links.fix_page(os.path.join(DOCS, path), html, urls)
    for var, stale in hits:
        check(not stale, f"{path}: a {var} link does not match assets/site.js (run python3 free_links.py)")
    if path.startswith("tools" + os.sep):
        check(any(v == "LEADMAGNET_URL" for v, _ in hits), f"{path}: free tool page without a cheat-sheet capture link")

if fails:
    print("\n".join("FAIL " + f for f in fails))
    sys.exit(1)
print(f"site_test: all checks passed on {len(pages)} pages")
