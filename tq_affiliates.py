"""Shared outbound-link helper for every "Visit" button on the site.

Source of truth: docs/data/affiliates.json (hand-maintained, never overwritten by the build).
Rule: use affiliate_url when present, else official_url. An affiliate link gets rel="sponsored noopener"; a plain link
gets rel="noopener". Every button carries an inline disclosure line and a link to the Affiliate Disclosure page.
assets/affiliate.js applies the same rule in the browser, so a JSON edit takes effect even before the next rebuild.
"""
import html, json, os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs", "data", "affiliates.json")
AFF_NOTE = ("Affiliate link: TradeQuant may earn a commission if you buy through it, at no extra cost to you. "
            "It never changes our rankings, tables or Planner results.")
PLAIN_NOTE = "Plain link to the official site. TradeQuant has no affiliate relationship with this company today."
_n = [0]


def load():
    data = json.load(open(PATH, encoding="utf-8"))
    progs = {}
    for p in data["programs"]:
        for k in ("id", "name", "official_url"):
            if not p.get(k):
                raise SystemExit(f"affiliates.json: {p} is missing {k}")
        if not p["official_url"].startswith("https://"):
            raise SystemExit(f"affiliates.json: {p['id']} official_url must be https")
        if p.get("affiliate_url") and not p["affiliate_url"].startswith("https://"):
            raise SystemExit(f"affiliates.json: {p['id']} affiliate_url must be https")
        progs[p["id"]] = p
    return progs


def resolve(p):
    """(href, rel, is_affiliate) for one program entry."""
    aff = bool(p.get("affiliate_url"))
    return (p["affiliate_url"] if aff else p["official_url"]), ("sponsored noopener" if aff else "noopener"), aff


def visit_button(pid, r="", label=None, cls="btn solid"):
    """HTML for an outbound Visit button plus its inline disclosure. r = relative prefix to the docs root."""
    p = load()[pid]
    href, rel, aff = resolve(p)
    _n[0] += 1
    nid = f"aff-{pid}-{_n[0]}"
    label = label or f"Visit {p['name']}"
    e = lambda s: html.escape(s, quote=True)
    return (f'<div class="visit"><a class="{cls}" href="{e(href)}" rel="{rel}" target="_blank" data-aff="{e(pid)}" '
            f'aria-describedby="{nid}">{e(label)} <span aria-hidden="true">↗</span></a>'
            f'<p class="aff-note" id="{nid}"><span>{AFF_NOTE if aff else PLAIN_NOTE}</span> '
            f'<a href="{r}legal/affiliate-disclosure.html">Affiliate disclosure</a></p></div>')
