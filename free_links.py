"""Points every free cheat-sheet and waitlist link at the URLs set in docs/assets/site.js.

The two free Stan products are set in ONE place each, in docs/assets/site.js:
    var LEADMAGNET_URL = '...';   // Prop Firm Rules Cheat Sheet
    var OS_WAITLIST    = '...';   // TradeQuant OS waitlist
Copy each product's link from Stan (never type a slug from memory), paste it there, then run:
    python3 free_links.py           # rewrites every matching link in docs/
    python3 free_links.py --check   # changes nothing; exit 1 if any link is out of date
A link counts when it carries data-lm / data-os, or its text is "Get the free cheat sheet" /
"Join the free waitlist". Its href becomes the site.js URL, keeping the link's own UTM query; a link
with no query gets utm_source=tqsite&utm_medium=referral&utm_campaign=<page>-cheatsheet (or -waitlist).
Works on static HTML and on hrefs inside page scripts, so pages that don't load site.js still link right.
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, "docs")
SITE_JS = os.path.join(DOCS, "assets", "site.js")
STORE = "https://stan.store/tradequantfutures"


def site_urls():
    js = open(SITE_JS, encoding="utf-8").read()
    out = {}
    for name in ("LEADMAGNET_URL", "OS_WAITLIST"):
        m = re.search(r"var %s = '([^']+)';" % name, js)
        if not m:
            sys.exit("free_links: %s not found in docs/assets/site.js" % name)
        out[name] = m.group(1)
    return out


# <a ...href="<stan url>"...>  Get the free cheat sheet   (also inside JS strings, where quotes may be \")
ANCHOR = re.compile(r'<a (?P<attrs>[^>]*?)href=(?P<q>\\?")(?P<url>https://stan\.store/tradequantfutures(?:/p/[A-Za-z0-9_-]+)?)'
                    r'(?P<query>\?[^"\\]*)?(?P=q)(?P<rest>[^>]*)>(?P<text>[^<]{0,80})')
KINDS = (("data-lm", "get the free cheat sheet", "LEADMAGNET_URL", "cheatsheet"),
         ("data-os", "join the free waitlist", "OS_WAITLIST", "waitlist"))


def fix_page(path, html, urls):
    page = os.path.splitext(os.path.relpath(path, DOCS))[0].replace(os.sep, "-")
    hits = []

    def sub(m):
        attrs, rest, text = m.group("attrs"), m.group("rest"), m.group("text")
        tag = attrs + " " + rest
        for attr, label, var, suffix in KINDS:
            if re.search(r"(^|\s)%s(\s|=|$)" % attr, tag) or label in text.lower():
                query = m.group("query") or "?utm_source=tqsite&utm_medium=referral&utm_campaign=%s-%s" % (page, suffix)
                new_attrs = attrs if re.search(r"(^|\s)%s(\s|=|$)" % attr, tag) else attrs + attr + " "
                q = m.group("q")
                new = '<a %shref=%s%s%s%s%s>%s' % (new_attrs, q, urls[var], query, q, rest, text)
                hits.append((var, new != m.group(0)))
                return new
        return m.group(0)

    return ANCHOR.sub(sub, html), hits


def main():
    check = "--check" in sys.argv
    urls = site_urls()
    changed, counts = [], {"LEADMAGNET_URL": 0, "OS_WAITLIST": 0}
    for path in sorted(glob.glob(os.path.join(DOCS, "**", "*.html"), recursive=True)):
        html = open(path, encoding="utf-8").read()
        new, hits = fix_page(path, html, urls)
        for var, _ in hits:
            counts[var] += 1
        if new != html:
            changed.append(os.path.relpath(path, ROOT))
            if not check:
                open(path, "w", encoding="utf-8").write(new)
    for var, url in urls.items():
        note = "  (store home: slug not set yet)" if url == STORE else ""
        print("%s = %s -> %d links%s" % (var, url, counts[var], note))
    if changed:
        print(("OUT OF DATE: " if check else "updated: ") + ", ".join(changed))
    if check and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()
