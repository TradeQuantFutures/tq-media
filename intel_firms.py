"""Firm content for the Prop Firm Intelligence Center (used by build_intel.py).

Every rule here comes from engine/prop_rules_snapshot.json (a copy of tq-hq/research/prop_rules.json: firm-owned pages only,
verified 2026-12-01) or from the SUPPLEMENT below (firm-owned pages read on 2026-12-01 by the SEO agent).
Quotes from firm pages are capped at 15 words (enforced by q()). Unconfirmed values use UNV, never a guess.
"""
import html

VERIFIED = "2026-12-01"
VERIFIED_HUMAN = "December 1, 2026"
UNV = "Not verified — check the firm's site"
UNVH = f'<span class="unv">{UNV}</span>'
QUOTES = []  # (page, words) for the test suite


def q(text, url):
    """A short quoted fragment from a firm-owned page, with its source link. Hard cap: 15 words."""
    n = len(text.split())
    if n > 15:
        raise SystemExit(f"Quote over 15 words ({n}): {text}")
    QUOTES.append((text, url))
    return f'<q class="fq">{html.escape(text)}</q> <a class="src" href="{url}" rel="noopener" target="_blank">[source]</a>'


def src(url, label="source"):
    return f'<a class="src" href="{url}" rel="noopener" target="_blank">[{label}]</a>'


# Firm-owned pages read on 2026-12-01 in addition to prop_rules.json.
SUPPLEMENT = {
    "tradeify_nt8_setup": "https://intercom.help/tradeify/en/articles/12268716-ninjatrader-8-setup-guide",   # dated 2026-07-31
    "tradeify_platforms": "https://intercom.help/tradeify/en/articles/10468221-supported-platforms",         # dated 2026-10-17
    "tradeify_platform_post": "https://tradeify.co/post/futures-prop-trading-platforms-tradeify",
}

U = {  # frequently cited firm pages
    "mff_fair": "https://help.myfundedfutures.com/en/articles/8444599-fair-play-and-prohibited-trading-practices",
    "mff_copy": "https://help.myfundedfutures.com/en/articles/10771500-copy-trading-at-myfundedfutures",
    "mff_move": "https://help.myfundedfutures.com/en/articles/16498635-moving-from-evaluation-to-sim-funded-account",
    "mff_builder": "https://help.myfundedfutures.com/en/articles/14290805-builder-plan-50k-a-comprehensive-guide",
    "mff_news": "https://help.myfundedfutures.com/en/articles/8230009-news-trading-policy",
    "mff_nt": "https://help.myfundedfutures.com/en/articles/10082979-ninjatrader-login-instructions",
    "mff_rapid": "https://help.myfundedfutures.com/en/articles/13134709-rapid-plan-50k-a-comprehensive-look",
    "mff_pro": "https://myfundedfutures.com/plans/pro",
    "mff_payout": "https://help.myfundedfutures.com/en/articles/13745661-payout-policy-overview-best-and-fastest-prop-firm-payouts",
    "lu_perm": "https://intercom.help/lucid-trading/en/articles/11404728-permitted-activities",
    "lu_hft": "https://intercom.help/lucid-trading/en/articles/11404736-prohibited-high-frequency-trading",
    "lu_plat": "https://support.lucidtrading.com/en/articles/11404614-lucid-trading-supported-platforms",
    "lu_max": "https://support.lucidtrading.com/en/articles/11404617-maximum-number-of-accounts",
    "lu_hedge": "https://support.lucidtrading.com/en/articles/11404734-prohibited-hedging",
    "lu_int": "https://support.lucidtrading.com/en/articles/11404732-trade-with-integrity",
    "lu_inact": "https://support.lucidtrading.com/en/articles/11404632-inactivity-policy",
    "lu_flex_eval": "https://support.lucidtrading.com/en/articles/12945790-lucidflex-evaluation-account",
    "lu_flex_fund": "https://support.lucidtrading.com/en/articles/12945795-lucidflex-funded-account",
    "lu_flex_pay": "https://support.lucidtrading.com/en/articles/12945796-lucidflex-payouts",
    "lu_direct": "https://support.lucidtrading.com/en/articles/12890148-luciddirect-funded-account",
    "lu_micro": "https://support.lucidtrading.com/en/articles/11404742-prohibited-microscalping",
    "ts_auto": "https://help.topstep.com/en/articles/8284097-can-automated-strategies-be-used-in-the-trading-combine-and-funded-account",
    "ts_prohib": "https://help.topstep.com/en/articles/10305426-prohibited-trading-strategies-at-topstep",
    "ts_nt8": "https://intercom.help/topstep-llc/en/articles/8307768-ninjatrader-8-connection-instructions",
    "ts_params": "https://help.topstep.com/en/articles/8284197-trading-combine-parameters",
    "ts_cons": "https://help.topstep.com/en/articles/8284208-consistency-at-topstep",
    "ts_dll": "https://help.topstep.com/en/articles/10490293-daily-loss-limit-in-the-trading-combine-and-express-funded-account",
    "ts_payout": "https://help.topstep.com/en/articles/8284233-topstep-payout-policy",
    "ts_xfa": "https://help.topstep.com/en/articles/8284215-express-funded-account-parameters",
    "ts_limit": "https://help.topstep.com/en/articles/10370307-is-there-a-limit-to-the-number-of-accounts-i-can-have",
    "ts_hedge": "https://help.topstep.com/en/articles/13747047-understanding-hedging",
    "ts_resp": "https://help.topstep.com/en/articles/10406542-what-is-responsible-trading",
    "ts_scale": "https://help.topstep.com/en/articles/8284223-what-is-the-scaling-plan",
    "ts_news": "https://help.topstep.com/en/articles/8284211-economic-releases",
    "ts_price": "https://help.topstep.com/en/articles/14289835-topstep-pricing-and-payment-questions",
    "tpt_utp": "https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/34431153546397-TakeProfitTrader-Universal-Trading-Policies-UTP",
    "tpt_classic": "https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/40866438124957-Classic-Plan-Overview-Specifications",
    "tpt_vs": "https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/40739474201501-Classic-vs-EOD-vs-Intraday-Which-Plan-Is-Right-for-You",
    "tpt_multi": "https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/15172695563933-Rules-for-Multiple-Accounts",
    "tpt_copier": "https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/34431176505245-Trade-Copier-Policy",
    "tpt_ite": "https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/34431223270557-Independent-Trade-Execution-Policy",
    "tpt_pro": "https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/15171769361053-PRO-Account-Rules",
    "tpt_faq": "https://try.takeprofittrader.com/TPT-FAQs-nf30r2-0526",
    "al_how": "https://alpha-futures.com/how-it-works",
    "al_prohib": "https://help.alpha-futures.com/en/articles/9508585-prohibited-trading-practices",
    "al_platform": "https://alpha-futures.com/posts/how-to-pick-your-alpha-futures-platform-2026",
    "al_max": "https://help.alpha-futures.com/en/articles/9492088-maximum-allocation",
    "al_copy": "https://help.alpha-futures.com/en/articles/10573989-copy-trading",
    "al_inact": "https://help.alpha-futures.com/en/articles/12757982-inactivity-rule",
    "al_scale": "https://help.alpha-futures.com/en/articles/9492025-scaling-plan",
    "al_mll": "https://help.alpha-futures.com/en/articles/9491999-maximum-loss-limit-mll",
    "td_guide": "https://help.tradeify.co/en/articles/10468318-guidelines-for-traders",
    "td_plan": "https://tradeify.co/select-plan",
    "td_fta": "https://tradeify.co/funded-trader-agreement",
    "ap_prohib": "https://apextraderfunding.com/help-center/getting-started/prohibited-activities/",
}


def rows(pairs):
    return "".join(f"<tr><th scope=row>{k}</th><td>{v}</td></tr>" for k, v in pairs)


def kv_table(caption, pairs):
    return f'<div class="tablewrap"><table class="kv"><caption>{caption}</caption><tbody>{rows(pairs)}</tbody></table></div>'


# ------------------------------------------------------------------ firm records
# Each firm: slug, name, json name prefix, affiliate id, automation status, NT8 status, sections (HTML), FAQ, related links.
FIRMS = []

# ---------------- My Funded Futures
FIRMS.append(dict(
    slug="my-funded-futures", name="My Funded Futures", short="MFF", json="My Funded Futures", aff="my-funded-futures",
    auto="Allowed", auto_cls="ok", auto_note="Allowed, no high-frequency trading", nt8="Yes", nt8_cls="ok",
    nt8_note="NinjaTrader Desktop via the “My NinjaTrader” connection",
    title="My Funded Futures (MFF) Rules: Builder, Rapid & Pro, Automation, NT8 (Dec 2026)",
    desc="Verified My Funded Futures rules for Builder, Rapid and Pro plans: drawdown, daily loss limit, consistency, payouts, automation policy, NinjaTrader 8 and copier rules.",
    lead="My Funded Futures (MFF) runs three evaluation plans with different trade-offs: Builder has no evaluation consistency rule and a soft daily limit, Rapid and Pro use a 50% consistency rule. Automated strategies are allowed on its plans, with high-frequency trading excluded, and accounts connect to NinjaTrader Desktop.",
    presets=["my-funded-futures-builder-50k", "my-funded-futures-rapid-50k", "my-funded-futures-pro-50k",
             "my-funded-futures-builder-25k", "my-funded-futures-builder-100k", "my-funded-futures-builder-150k",
             "my-funded-futures-rapid-25k", "my-funded-futures-rapid-100k", "my-funded-futures-rapid-150k"],
    glance=[("Automation", "Allowed, no HFT and nothing that exploits simulated fills"),
            ("NinjaTrader 8", "Supported (NinjaTrader Desktop, “Simulation” account type)"),
            ("50K drawdown", "$2,000 end-of-day trailing in every evaluation"),
            ("Evaluation consistency", "Builder: none. Rapid and Pro: 50%"),
            ("Max active accounts", "10 evaluations; 5 sim-funded (3 if you hold a 100K or 150K)"),
            ("Inactivity", "Sim-funded accounts close after 7 calendar days without a trade")],
    funded=[("Builder 50K", "EOD trailing $2,000. After the first payout the floor resets to $100 (MFF pages describe the lock point differently)",
             "$1,000, soft pause", "50% of cycle profits", "2 qualifying days per cycle; first request 48 hours after the first trade; $500 net above the $2,100 buffer",
             "80/20", "$2,000 per cycle; 5 sim payouts, then Live", "$0"),
            ("Rapid 50K", "Intraday trailing from the equity high; locks at a $100 balance", "None", "None",
             "24 hours after the first trade; $2,100 buffer", "90/10", f"{UNVH}; minimum request $500", "$0"),
            ("Pro 50K", "EOD trailing; locks at start + $100 after the first payout", "None", "No percentage rule (“Consistent Trading Policy”)",
             "14 calendar days from the first trade; $2,100 buffer", "80/20", "Up to $100,000 in total sim payouts; minimum $1,000", "$0")],
    sections=lambda: f"""
<h2 id="plans-explained">How the three plans differ</h2>
<p><b>Builder</b> is the most forgiving evaluation on paper: no consistency rule, a one-day minimum and a daily loss limit that pauses you for the day rather than failing the account. The trailing floor locks permanently once it reaches $100 above your starting balance. The catch arrives after funding: Builder sim-funded accounts carry a 50% consistency rule on each payout cycle, and the Builder 50K allows only one sim-funded account per trader.</p>
<p><b>Rapid</b> keeps an end-of-day trailing drawdown in the evaluation but switches to an <b>intraday</b> trailing drawdown, measured from the equity high-water mark, once you are sim-funded. A strategy sized for end-of-day trailing can find its floor much closer after funding, because open profit that is not banked now raises the floor. Rapid's payout path is the fastest of the three: requests are possible 24 hours after the first trade, at a 90/10 split.</p>
<p><b>Pro</b> uses end-of-day trailing in both phases, and the floor only stops trailing after your first approved payout. Payouts run on a 14-day cycle with a $1,000 minimum request. MFF's plan page lists 3 minis or 30 micros for the 50K.</p>
<p class="small">Conflicts found on MFF's own pages: the Rapid plan page shows two contract limits per size (for example 5/50 and 3/30 on the 50K), while the Rapid help article says 5/50. The Builder lock point after the first payout is described differently in the payout policy and the Live table. Check both before you hard-code either into a strategy.</p>

<h2 id="automation">Automation policy</h2>
<p>MFF's Fair Play page says traders {q("may make use of automated trading strategies tailored to their own specific settings", U["mff_fair"])}, provided the tools do not aim to exploit the favourable fills of the simulated environment. The same page states: {q("High-frequency Trading is not allowed on our plans.", U["mff_fair"])} Accounts that reach Live trading with automation must follow CME guidelines.</p>
<p><b>What this means in practice.</b> A normal NinjaTrader 8 strategy with realistic stops and targets fits the policy. Strategies whose edge depends on simulated fills (very tight brackets, profit from stale quotes in thin contracts, no-slippage scalps) do not. MFF also bans hedging in any form and treats NQ and MNQ as the same underlying, so two strategies that can be long NQ and short MNQ at the same moment need a cross-strategy direction lock.</p>
<p><b>News.</b> MFF's news policy (dated 2026-08-31) sets a 2-minute flat window around Tier 1 releases such as FOMC, CPI and the Employment Report, and prohibits Tier 1 trading in Rapid and Pro sim-funded accounts. The Builder 50K guide calls sim-funded news trading unrestricted. Until MFF reconciles the two, the safe setting for an automated strategy is a 2-minute flat window on every plan. {src(U["mff_news"], "news policy")}</p>

<h2 id="ninjatrader-8">NinjaTrader 8 support</h2>
<p>MFF's NinjaTrader article (dated 2026-08-24) connects <b>NinjaTrader Desktop</b> through Connections → Configure → “My NinjaTrader”, using your MFF dashboard credentials and the “Simulation” account type. The article names NinjaTrader Desktop rather than “NinjaTrader 8” by version, and it does not say which NinjaTrader licence you need. {src(U["mff_nt"], "NinjaTrader instructions")}</p>

<h2 id="inactivity">Inactivity and holding rules</h2>
<p>Sim-funded Builder and Pro accounts close after <b>7 consecutive calendar days</b> without a trade, and the same 7-day rule applies to Rapid evaluations. MFF's plan guides also say no overnight positions. After a Live breach, a 21-day cooldown blocks sim-funded trading and new purchases. For an automated fleet, the 7-day rule is the one that bites: a strategy that sits out a quiet week, or a holiday week, can lose the account without a single losing trade.</p>
""",
    multi=[("Max evaluation accounts", "10 active " + q("Traders may hold a maximum of 10 active Evaluation Accounts at any given time.", U["mff_move"])),
           ("Max sim-funded accounts", "5 if all are 25K/50K; 3 if you hold any 100K or 150K. Plan caps: Builder 50K 1, Builder 25K 2, Rapid EOD 25K/50K 3"),
           ("Trade copier on your own accounts", "Allowed: " + q("MyFunded Futures allows copy trading across all account types.", U["mff_copy"])),
           ("Copying other traders / group trading", "Prohibited: " + q("Traders are not permitted to copy trade one another", U["mff_fair"]) + " Device sharing is also banned."),
           ("Hedging across accounts", "Prohibited in any form, including NQ against MNQ"),
           ("Same strategy across firms", "Not addressed on the pages we read"),
           ("Scaling plan", "None stated on the pages we read")],
    suits=["Traders who run NinjaTrader 8 strategies and want automation explicitly allowed in writing",
           "Traders who want an evaluation with no consistency rule (Builder) and a soft daily stop",
           "Copier users who keep every account under their own name"],
    not_suits=["High-frequency or latency-sensitive scalping strategies",
               "Strategies that cannot stay flat for 2 minutes around Tier 1 news",
               "Fleets that plan several Builder 50K funded accounts (cap: 1) or long idle periods (7-day rule)"],
    planner_note="MFF's Builder floor locks at start + $100; the Planner rounds this to the starting balance, a difference of $100.",
    faq=[("Can I use a NinjaTrader 8 strategy on a My Funded Futures evaluation?",
          "Yes. MFF's Fair Play page allows automated strategies on its plans as long as they are not high-frequency and do not exploit simulated fills. Accounts connect to NinjaTrader Desktop with the “My NinjaTrader” connection and the Simulation account type."),
         ("Does MFF Builder have a daily loss limit?",
          "Yes. The Builder 50K has a $1,000 daily loss limit that pauses trading for the day without failing the account. The 25K, 100K and 150K limits are $600, $1,750 and $2,500."),
         ("Does My Funded Futures have a consistency rule?",
          "Builder has none in the evaluation but 50% of cycle profits once sim-funded. Rapid and Pro use 50% in the evaluation. Rapid has none once funded, and Pro uses a “Consistent Trading Policy” without a fixed percentage."),
         ("How many My Funded Futures accounts can I hold?",
          "Up to 10 active evaluations. Up to 5 sim-funded accounts if they are all 25K or 50K, or 3 if you hold any 100K or 150K. The Builder 50K is capped at 1 sim-funded account."),
         ("Can I copy trades between my own MFF accounts?",
          "Yes. MFF allows copy trading across all account types on your own accounts. Copying another trader, coordinating identical or opposite strategies with others, and sharing devices are prohibited."),
         ("What happens if I don't trade an MFF funded account for a week?",
          "Builder and Pro sim-funded accounts close after 7 consecutive calendar days without a trade. Rapid evaluations follow the same 7-day rule.")],
    related=[("intel/mff-vs-lucid.html", "MFF vs Lucid Trading"), ("intel/topstep-vs-mff.html", "Topstep vs MFF"),
             ("intel/best-prop-firms-ninjatrader-8-automation.html", "Best prop firms for NinjaTrader 8 automation")],
))

# ---------------- Lucid Trading
FIRMS.append(dict(
    slug="lucid-trading", name="Lucid Trading", short="Lucid", json="Lucid Trading", aff="lucid-trading",
    auto="Allowed", auto_cls="ok", auto_note="Allowed, including trade copiers; no HFT", nt8="Yes", nt8_cls="ok",
    nt8_note="NinjaTrader listed under CQG-supported platforms for all account types",
    title="Lucid Trading Rules: LucidFlex & LucidDirect, Automation, NinjaTrader (Dec 2026)",
    desc="Verified Lucid Trading rules for LucidFlex evaluations and LucidDirect funded accounts: drawdown, consistency, payouts, automation, NinjaTrader, household account limits.",
    lead="Lucid Trading sells LucidFlex, a one-step evaluation, and LucidDirect, a straight-to-funded account with no evaluation. Its help center permits automated trading systems and trade copiers, bans high-frequency trading and microscalping, and lists NinjaTrader among its supported platforms.",
    presets=[],
    glance=[("Automation", "Allowed, including trade copiers; HFT and microscalping prohibited"),
            ("NinjaTrader 8", "NinjaTrader listed via CQG for all account types (version not named)"),
            ("50K drawdown", "$2,000 end-of-day trailing; locks at start + $100"),
            ("Evaluation consistency", "LucidFlex 40% (50% with a paid add-on)"),
            ("Max active accounts", "Per household: 10 evaluations, 5 funded, 5 LucidLive"),
            ("Inactivity", "30 days without $1 of net profit or loss: account deleted")],
    funded=[("LucidFlex 50K (funded)", "EOD trailing $2,000; locks at start + $100 (a payout request also moves it there)", "Optional, soft",
             "None", "5 profitable days of at least $150 per cycle", "90/10",
             "50% of profit, up to $2,000 per request; minimum $500; 5 payouts, then LucidLive", UNVH),
            ("LucidDirect 50K", "EOD trailing $2,000; locks at start + $100", "$1,200, later 60% of peak end-of-day profit (soft)",
             "20% of cycle profit", "Profit goal $3,000 for payout 1, $2,500 after", "90/10",
             "$2,000 for payouts 1–3, $2,500 for payouts 4–5; minimum $500", UNVH)],
    sections=lambda: f"""
<h2 id="plans-explained">LucidFlex vs LucidDirect</h2>
<p><b>LucidFlex</b> is the evaluation route. On the 50K you need $3,000 of profit with a $2,000 end-of-day trailing drawdown and a 40% consistency rule (50% if you buy the add-on). The floor trails your highest end-of-day close until the balance exceeds the starting balance plus the drawdown plus $100 ($52,100 on the 50K), then locks at $50,100. Lucid states no minimum number of days but says you can pass in “as few as” 3 days at 40%, or 2 days with the add-on. That follows from the arithmetic: if no day may exceed 40% of total profit, at least three days are needed. The 25K target is $1,250, not the $1,500 many firms use.</p>
<p>Once funded, LucidFlex drops the consistency rule. Payouts need 5 profitable days per cycle, with a threshold that grows with account size: 100, 150, 200 and 250 US dollars for the 25K, 50K, 100K and 150K. Each request is capped at 50% of profit, and after 5 payouts the account moves to LucidLive.</p>
<p><b>LucidDirect</b> skips the evaluation. You start funded with a $2,000 end-of-day trailing drawdown on the 50K, but with a tighter 20% consistency rule per payout cycle and a dynamic daily loss limit: $1,200 until the balance clears its initial trail level, then 60% of peak end-of-day profit. The 100K and 150K LucidDirect drawdowns are $3,500 and $5,000, not the $3,000 and $4,500 common elsewhere.</p>
<p class="small">LucidDirect's 20% consistency rule means at least 5 profitable days before a payout, because no single day can carry more than a fifth of the cycle's profit. See our <a href="../research/consistency-rules-math.html">consistency math article</a>.</p>

<h2 id="automation">Automation policy</h2>
<p>Lucid's Permitted Activities article is the clearest automation statement among the firms we track: {q("Automated trading systems and trade copiers are permitted", U["lu_perm"])}. It adds that automated activity must comply with Lucid's rules and that {q("Traders are fully responsible for any software errors, malfunctions, or unintended outcomes", U["lu_perm"])}.</p>
<p>Two limits matter for strategy design. First, {q("HFT is strictly prohibited.", U["lu_hft"])} Profits from HFT activity are removed. Second, Lucid flags microscalping when more than half of your profits come from trades it describes as {q("held for 5 seconds or less", U["lu_micro"])}. A scalping strategy that exits most winners within seconds needs to be checked against that rule before it goes near a Lucid account.</p>
<p><b>News.</b> Lucid's Permitted Activities page lets traders enter or exit around news without it being a breach on the plans it lists, with one exception: trading red-folder news on LucidDaily is a hard breach. The page does not list exactly which plans “these plans” covers.</p>

<h2 id="ninjatrader-8">NinjaTrader 8 support</h2>
<p>Lucid's supported-platforms article (dated 2026-10-12) lists NinjaTrader under its CQG-supported platforms and says {q("All listed platforms work with all Lucid account types.", U["lu_plat"])} It does not name NinjaTrader 8 by version or say which licence is needed. Lucid also sells Rithmic-labelled products; we did not confirm NinjaTrader on those.</p>

<h2 id="hedging">Hedging, including across firms</h2>
<p>Lucid's hedging ban is the broadest we found. It covers your own accounts, other users' accounts, and {q("Hedging between different firms or funded platforms", U["lu_hedge"])}. If you run strategies at Lucid and another firm on the same underlying, a long at one firm and a short at the other can breach Lucid's rule. A fleet-wide net-direction lock per underlying (NQ/MNQ, ES/MES and so on) is the practical safeguard.</p>

<h2 id="inactivity">Inactivity</h2>
<p>Lucid's inactivity rule is the harshest in this group. An account that does not reach at least $1 of net profit or loss within 30 calendar days {q("will be deemed abandoned and will be permanently deleted from our systems", U["lu_inact"])}. Deleted, not paused: a funded account you parked to protect a payout buffer can disappear if it sits for a month.</p>
""",
    multi=[("Max evaluation accounts", q("Up to 10 active evaluation accounts per household or family.", U["lu_max"])),
           ("Max funded accounts", q("Up to 5 active funded accounts per household or family.", U["lu_max"]) + " LucidLive: also 5 per household."),
           ("Trade copier on your own accounts", "Allowed (trade copiers are named as permitted)"),
           ("Copying other traders / group trading", "Only cross-user hedging is explicitly banned on the pages we read"),
           ("Hedging across accounts", "Prohibited across your own accounts, between users, and between firms"),
           ("Same strategy across firms", "No rule found beyond the cross-firm hedging ban"),
           ("Scaling plan", "LucidFlex funded: yes (tiers not listed)")],
    suits=["NinjaTrader users who want automation and copiers allowed in plain words",
           "Traders who prefer no consistency rule once funded (LucidFlex)",
           "Traders who want to skip the evaluation and accept a 20% consistency rule (LucidDirect)"],
    not_suits=["Microscalping strategies that earn most profit on trades of a few seconds",
               "Households with several traders (limits are per household, not per person)",
               "Accounts that may sit untouched for 30 days"],
    planner_note="There is no Lucid preset in the Planner yet, because the LucidFlex daily loss limit amount is not listed on Lucid's pages. The link below pre-fills the verified LucidFlex 50K numbers as custom rules with the daily limit set to 0 (no limit chosen). If you bought the optional daily limit, enter its amount.",
    planner_custom=("LucidFlex 50K (custom rules)", "acct=50000&ddt=eod&dd=2000&dl=0&tg=3000&cr=40&lock=1"),
    faq=[("Does Lucid Trading allow trading bots?",
          "Yes. Lucid's help center says automated trading systems and trade copiers are permitted, provided they follow Lucid's rules. High-frequency trading and microscalping are prohibited, and the trader is responsible for any software error."),
         ("Can I use NinjaTrader with Lucid Trading?",
          "Lucid lists NinjaTrader among its CQG-supported platforms and says all listed platforms work with all Lucid account types. The page does not name NinjaTrader 8 by version."),
         ("What is the LucidFlex consistency rule?",
          "In the evaluation, your best day may not exceed 40% of total profit, or 50% with a paid add-on. Funded LucidFlex accounts have no consistency rule."),
         ("How many Lucid accounts can I have?",
          "Up to 10 active evaluations, 5 funded and 5 LucidLive accounts per household or family, not per person."),
         ("What happens if I don't trade a Lucid account?",
          "If an account does not reach at least $1 of net profit or loss within 30 calendar days, Lucid deems it abandoned and permanently deletes it."),
         ("How much does a LucidFlex evaluation cost?",
          "We could not verify Lucid's prices: its pricing pages blocked automated access on our verification date. Check the current price on Lucid's own site.")],
    related=[("intel/mff-vs-lucid.html", "MFF vs Lucid Trading"),
             ("intel/best-prop-firms-ninjatrader-8-automation.html", "Best prop firms for NinjaTrader 8 automation")],
))

# ---------------- Topstep
FIRMS.append(dict(
    slug="topstep", name="Topstep", short="Topstep", json="Topstep", aff="topstep",
    auto="Allowed", auto_cls="ok", auto_note="Allowed, but new accounts run on TopstepX", nt8="No (new accounts)", nt8_cls="no",
    nt8_note="New Trading Combines and resets are TopstepX-only",
    title="Topstep Rules: Trading Combine, Funded Account, Automation & NinjaTrader (Dec 2026)",
    desc="Verified Topstep Trading Combine and Express Funded Account rules: drawdown, optional daily loss limit, 55% consistency, payouts, automation policy and why NinjaTrader 8 is not available for new accounts.",
    lead="Topstep allows automated strategies in both the Trading Combine and its funded accounts. For NinjaTrader 8 users the larger issue is the platform: Topstep's NinjaTrader article says new Combines and resets run only on TopstepX, so an NT8 strategy cannot be used on a new Topstep account.",
    presets=["topstep-trading-combine-50k", "topstep-trading-combine-100k", "topstep-trading-combine-150k"],
    glance=[("Automation", "Allowed in the Combine and funded accounts"),
            ("NinjaTrader 8", "Not available for new accounts (TopstepX only)"),
            ("50K drawdown", "$2,000 trailing on the end-of-day balance, monitored in real time"),
            ("Evaluation consistency", "Best day must stay below 55% of the profit target"),
            ("Max active accounts", "No limit on Combines; 5 Express Funded Accounts"),
            ("Inactivity", "Express Funded Account: over 30 days without trading may close it")],
    funded=[("Express Funded Account 50K", "Starts at a $0 balance with a −$2,000 trailing floor; locks at $0; set to $0 after the first payout",
             "$1,000 optional, soft", "Standard path: none. Consistency path: 40% of total net profit",
             "Standard: 5 winning days of at least $150 net. Consistency path: 3 trading days", "90/10",
             "50% of balance per request, up to $2,000 (Standard) or $3,000 (Consistency); minimum $125",
             "$149 (Standard path); $0 (No-Activation-Fee path)")],
    sections=lambda: f"""
<h2 id="plans-explained">How the Trading Combine works</h2>
<p>The Combine is a monthly subscription: $49, $99 or $199 a month for the 50K, 100K and 150K on the Standard path, or $95, $149 and $229 on the No-Activation-Fee path, which removes the $149 activation fee later. A reset costs the same as the Combine price. On the 50K you need $3,000 of profit, at least 2 trading days, and must keep your best single day below 55% of the profit target, which is $1,650 on the 50K. Topstep treats that as a hard line, and going over raises the target rather than failing the account. {src(U["ts_cons"], "consistency")}</p>
<p>The maximum loss limit trails your end-of-day balance but is <b>monitored in real time</b>, including open profit and loss, and touching it intraday liquidates the account. It stops trailing permanently when it reaches the starting balance. The daily loss limit ($1,000, $2,000 or $3,000 by size) is optional, chosen at checkout, and works as a pause: Topstep says triggering it is not a rule violation. Positions are flattened and trading resumes at the next session. {src(U["ts_dll"], "daily loss limit")}</p>
<p class="small">Topstep pages conflict on payout caps: an older rules page (last updated June 26, 2025) shows a flat $5,000 Standard cap, while the help-center payout policy shows caps by size. We use the help-center values. The TopstepX migration dates (“July 7” and “August 1”) appear without a year.</p>

<h2 id="automation">Automation policy</h2>
<p>Topstep's help center answers the question directly: {q("Automated strategies can be used in the Trading Combine and Funded Accounts.", U["ts_auto"])} Topstep will not set up or troubleshoot your strategy, and it makes no exceptions for errant trades. Its prohibited-strategies page bans, among other things, {q("Running scalping algorithms designed to exploit unrealistic SIM fills", U["ts_prohib"])}, and technology that manipulates or gains an unfair advantage on the platform.</p>
<p><b>News.</b> Topstep restricts trading for a short period around Tier 1 news events, without stating the exact window or account types on the page we read, and it prohibits trading your full maximum position size directly into a scheduled major news event. {src(U["ts_news"], "economic releases")}</p>

<h2 id="ninjatrader-8">NinjaTrader 8 support</h2>
<p>Topstep's NinjaTrader 8 article says new Trading Combines are available only on TopstepX, and resets only on TopstepX. Legacy accounts connected NinjaTrader 8 through Rithmic. For a trader whose strategies are written in NinjaScript, that means automation is allowed at Topstep in principle but has to run through TopstepX or its API, not NinjaTrader 8. {src(U["ts_nt8"], "NinjaTrader 8 article")}</p>

<h2 id="inactivity">Inactivity and scaling</h2>
<p>An Express Funded Account with no trading for more than 30 days may be closed. We did not find an inactivity rule for the Combine. Funded accounts use a balance-based scaling plan; Topstep notes {q("Your max contracts do not increase mid-session.", U["ts_scale"])} The tier values are shown only as an image, so we have not verified them.</p>
""",
    multi=[("Max evaluation accounts", "No limit on Trading Combine purchases; resets limited to 2 per account per day " + src(U["ts_limit"])),
           ("Max funded accounts", "5 active Express Funded Accounts " + src(U["ts_xfa"])),
           ("Trade copier on your own accounts", "Allowed. Topstep's own tip: you can " + q("automate the duplication of your trades across multiple accounts with a trade copier", U["ts_auto"])),
           ("Copying other traders / group trading", "Prohibited: " + q("no coordinated group trading, no account-sharing", U["ts_resp"])),
           ("Hedging across accounts", q("Cross-account hedging is prohibited at Topstep.", U["ts_hedge"])),
           ("Same strategy across firms", "Not addressed on the pages we read"),
           ("Scaling plan", "Express Funded Account only; tier values not verified")],
    suits=["Traders who will trade on TopstepX, manually or through its API",
           "Traders who want a soft, optional daily loss limit",
           "Traders who prefer a monthly subscription to a one-time fee"],
    not_suits=["Anyone whose strategy must run in NinjaTrader 8",
               "Traders whose profit tends to come from one or two large days (55% rule)",
               "Anyone counting on a $0 activation fee on the Standard path ($149)"],
    planner_note="The Topstep presets use the Combine's evaluation rules. The daily loss limit is optional: set it to 0 if you did not choose one. The Planner applies the 55% rule as a daily profit cap.",
    faq=[("Can I use a bot on Topstep?",
          "Yes. Topstep says automated strategies can be used in the Trading Combine and Funded Accounts. Strategies built to exploit unrealistic simulated fills, and technology that manipulates the platform, are prohibited."),
         ("Can I use NinjaTrader 8 with a new Topstep account?",
          "No. Topstep's NinjaTrader 8 article says new Trading Combines and resets are available only on TopstepX. Legacy accounts used NinjaTrader 8 through Rithmic."),
         ("What is Topstep's consistency rule?",
          "In the Trading Combine your best single day must stay below 55% of the profit target: $1,650 on the 50K. Going over raises the target instead of failing the account."),
         ("Is Topstep's daily loss limit a hard rule?",
          "No. It is optional at checkout and works as a pause: positions are flattened and trading resumes at the next session. Topstep says triggering it is not a rule violation."),
         ("How much is the Topstep activation fee?",
          "$149 on the Standard path. The No-Activation-Fee path has no activation fee but a higher monthly Combine price ($95 instead of $49 on the 50K).")],
    related=[("intel/topstep-vs-mff.html", "Topstep vs MFF"),
             ("intel/best-prop-firms-ninjatrader-8-automation.html", "Best prop firms for NinjaTrader 8 automation")],
))

# ---------------- Take Profit Trader
FIRMS.append(dict(
    slug="take-profit-trader", name="Take Profit Trader", short="TPT", json="Take Profit Trader", aff="take-profit-trader",
    auto="Prohibited", auto_cls="no", auto_note="Bots and algorithmic execution prohibited on all account types", nt8="Manual only", nt8_cls="mid",
    nt8_note="NinjaTrader available (via CQG); automation is banned",
    title="Take Profit Trader Rules: Classic Plan, PRO & PRO+, Bot Ban, Copiers (Dec 2026)",
    desc="Verified Take Profit Trader Classic plan rules: prices, drawdown in Test, PRO and PRO+, consistency, payouts from day one, the bot ban, approved trade copiers and account limits.",
    lead="Take Profit Trader (TPT) bans trading bots and algorithmic execution on every account type, so it is a firm for manual NinjaTrader traders, not automated ones. Its Classic plan is notable for payouts from day one of the PRO account and for drawdown rules that change from end-of-day in the Test to intraday in PRO.",
    presets=["take-profit-trader-classic-50k", "take-profit-trader-classic-25k", "take-profit-trader-classic-150k"],
    glance=[("Automation", "Prohibited on all account types"),
            ("NinjaTrader 8", "NinjaTrader available for manual trading (version not stated)"),
            ("50K drawdown", "$2,000: EOD trailing in Test, intraday trailing in PRO, EOD in PRO+"),
            ("Evaluation consistency", "50% in the Test"),
            ("Max active accounts", "Unlimited Tests; 5 funded (PRO/PRO+) per person"),
            ("Inactivity", f"{UNV} (no rule found)")],
    funded=[("PRO 50K", "Intraday trailing $2,000", "None (a $10,000 daily profit limit pauses trading)", "None",
             "Withdrawals from day one; $2,000 buffer", "80/20", "None", "$130 (a promotion on TPT's site can waive it)"),
            ("PRO+ 50K", "EOD trailing", "None", "None", "Daily withdrawals; no buffer", "90/10", "None", "Included in the PRO path")],
    sections=lambda: f"""
<h2 id="plans-explained">How the Classic plan works</h2>
<p>TPT changed its line-up on 2026-11-23. Accounts bought before then keep the legacy rules; this page covers the new <b>Classic</b> plan, offered at 25K, 50K and 150K only. The Classic 50K costs $170 a month at list price, with a $3,000 target, a $2,000 drawdown, no daily loss limit, a 50% consistency rule and a 3-day minimum. Test resets cost $99 and PRO resets $649 on the 50K.</p>
<p>The drawdown changes as you progress, and that matters more than the headline number. The Test uses <b>end-of-day</b> trailing. The PRO account uses <b>intraday</b> trailing, so open profit that you do not bank raises the floor. PRO+ returns to end-of-day trailing. A position size that was comfortable in the Test can be too large in PRO. Our article on <a href="../research/trailing-vs-eod-drawdown.html">trailing vs EOD drawdown</a> puts numbers on the difference.</p>
<p>TPT's other new plans (Intraday and EOD) share targets, drawdown amounts and contract limits with Classic, but we did not retrieve their prices or the EOD plan's daily loss limit. Where the drawdown stops trailing is not stated on the pages we read.</p>

<h2 id="automation">Automation policy</h2>
<p>TPT's Universal Trading Policies, which apply to Test, PRO and PRO+ accounts, open with {q("No Trading Bots or Algos.", U["tpt_utp"])} The policy continues: {q("Automated trading systems, bots, or algorithmic execution tools are not permitted.", U["tpt_utp"])} The PRO account rules repeat the ban.</p>
<p><b>The grey area: order-management tools.</b> The pages we read do not say whether NinjaTrader ATM strategies (automatic stop and target brackets attached to a manual entry) count as “algorithmic execution tools”. Many manual traders use them. Ask TPT support in writing before you rely on ATM brackets, and keep the reply.</p>
<p><b>News.</b> News trading is allowed in the Test. In PRO, TPT does not allow trading on specific major events, and PRO+ carries a similar restriction.</p>

<h2 id="ninjatrader-8">NinjaTrader 8 support</h2>
<p>TPT's FAQ says {q("Yes you can trade on TradingView, Tradovate, NinjaTrader and many other popular platforms.", U["tpt_faq"])} Its homepage lists NinjaTrader under the CQG data feed. The version is not stated. Because bots are banned, NinjaTrader at TPT means manual trading and charting, not running NinjaScript strategies.</p>

<h2 id="copiers">Trade copiers and independent execution</h2>
<p>TPT is the only firm here with a named list of approved copiers. It {q("permits the use of trade copiers solely for managing accounts owned and controlled by you", U["tpt_copier"])}. Approved: Tradesyncer, TradeCopia, Affordable Indicators, Replikanto Flowbot (Compliance Edition only), and platform-native copiers including NinjaTrader's. TPT's Independent Trade Execution Policy adds surveillance of trade-timing correlation and strategy similarity across identities. It also states that {q("Coordinated, centrally managed, or statistically structured activity across multiple identities is prohibited.", U["tpt_ite"])}</p>
""",
    multi=[("Max evaluation accounts", q("Traders can have as many test accounts as they want", U["tpt_multi"])),
           ("Max funded accounts", q("The limit is 5 active funded accounts per person.", U["tpt_multi"]) + " Up to 10 passed-test activations per 30 days."),
           ("Trade copier on your own accounts", "Allowed with approved copiers only"),
           ("Copying other traders / group trading", "Prohibited (Independent Trade Execution Policy)"),
           ("Hedging across accounts", "Prohibited: " + q("you may not trade accounts you own or control in opposite directions", U["tpt_utp"])),
           ("Same strategy across firms", "Not addressed on the pages we read"),
           ("Scaling plan", q("There is no funded consistency rule or scaling plan.", U["tpt_vs"]))],
    suits=["Manual traders who want withdrawals from the first day of PRO",
           "Traders who want no daily loss limit on the Classic plan",
           "Copier users who use one of TPT's approved copiers"],
    not_suits=["Anyone running an automated NinjaTrader 8 strategy (prohibited)",
               "Traders whose size only works with end-of-day trailing (PRO is intraday)",
               "Traders who want a one-time evaluation fee (Classic is monthly)"],
    planner_note="The TPT presets use the Classic Test rules. Where the trailing floor stops is not confirmed, so the Planner leaves “trailing stops at starting balance” unchecked, the conservative choice. Plan your PRO sizing separately for intraday trailing.",
    faq=[("Does Take Profit Trader allow bots?",
          "No. TPT's Universal Trading Policies say automated trading systems, bots and algorithmic execution tools are not permitted, on Test, PRO and PRO+ accounts."),
         ("Can I use NinjaTrader with Take Profit Trader?",
          "Yes, for manual trading. TPT lists NinjaTrader among supported platforms through CQG. Running an automated NinjaScript strategy would breach the bot ban."),
         ("Which trade copiers does Take Profit Trader approve?",
          "Tradesyncer, TradeCopia, Affordable Indicators, Replikanto Flowbot (Compliance Edition only) and platform-native copiers such as NinjaTrader's, for accounts you own and control."),
         ("Is the PRO drawdown end-of-day or intraday?",
          "On the Classic plan the PRO account uses intraday trailing drawdown. The Test and PRO+ use end-of-day trailing."),
         ("How many funded accounts can I have at Take Profit Trader?",
          "Five active PRO or PRO+ accounts per person, with up to 10 passed-test activations per 30 days. Test accounts are unlimited.")],
    related=[("intel/compare.html", "Compare all firms"), ("research/automate-prop-firm-evaluation.html", "Can you automate a prop firm evaluation?")],
))

# ---------------- Tradeify
FIRMS.append(dict(
    slug="tradeify", name="Tradeify", short="Tradeify", json="Tradeify", aff="tradeify",
    auto="Conditional", auto_cls="mid", auto_note="Bots allowed only if solely owned, Tradeify-only and non-HFT", nt8="Conflicting", nt8_cls="mid",
    nt8_note="Help articles describe NT8 on evaluations; a plan page says Elite Live only",
    title="Tradeify Rules: Select Plan, Bot Conditions, NinjaTrader 8 & Payouts (Dec 2026)",
    desc="Verified Tradeify Select rules: prices, EOD drawdown, 40% consistency, Daily vs Flex funded paths, the conditional bot policy, NinjaTrader 8 support and account limits.",
    lead="Tradeify allows trading bots only under conditions: you must be the sole owner, use the bot only at Tradeify, avoid high-frequency trading and be ready to prove it, possibly on a live video. Its Select evaluation is a one-time purchase with a 40% consistency rule and no daily loss limit.",
    presets=["tradeify-select-50k", "tradeify-select-25k", "tradeify-select-150k"],
    glance=[("Automation", "Conditional: sole owner, Tradeify only, no HFT, verification on request"),
            ("NinjaTrader 8", "Conflicting pages; confirm with Tradeify"),
            ("50K drawdown", "$2,000 end-of-day trailing"),
            ("Evaluation consistency", "40%"),
            ("Max active accounts", "One user account per person; 5 sim-funded accounts"),
            ("Inactivity", "At least one trade per week per account")],
    funded=[("Select 50K, Daily path", "EOD $2,000", "$1,000 (hard/soft not verified)", "None", "Daily", "90%", "$1,000 per payout", "$0"),
            ("Select 50K, Flex path", "EOD $2,000", "None", "None", "Every 5 days", "90%", "$3,000 per payout", "$0")],
    sections=lambda: f"""
<h2 id="plans-explained">The Select plan and its two funded paths</h2>
<p>Select is a one-time purchase: $109, $165 and $369 list for the 25K, 50K and 150K, with lower promotional prices shown on Tradeify's site (one promotion label referenced a code that may be out of date). Resets are $75, $99 and $239 at list. The 50K needs $3,000 of profit under a $2,000 end-of-day trailing drawdown and a 40% consistency rule, with no daily loss limit in the evaluation. Tradeify states no minimum number of days but says you can pass in as few as 3, which matches the 40% rule. We could not confirm where the trailing floor stops.</p>
<p>After passing you choose a funded path. <b>Daily</b> pays out daily, capped at $1,000 per payout on the 50K, and adds a $1,000 daily loss limit. <b>Flex</b> pays every 5 days, up to $3,000, with no daily limit. Neither path has a consistency rule. On the 150K, the Daily path's drawdown is $3,500, tighter than the evaluation's $4,500. Funded accounts also carry a microscalping condition for payouts: more than 50% of trades and of profit must come from trades held longer than 10 seconds. Growth and Lightning plans were not retrieved.</p>

<h2 id="automation">Automation policy</h2>
<p>Tradeify's Guidelines for Traders (dated 2026-10-17) say {q("we allow the use of bots and algorithms under certain conditions", U["td_guide"])}. The conditions:</p>
<ul class="ticks">
<li><b>Ownership.</b> You must {q("prove that you are the sole owner of the bot or strategy", U["td_guide"])}. Tradeify scans for similar orders on other accounts and may {q("require a live video of you enabling the code on your own PC", U["td_guide"])}.</li>
<li><b>Exclusive use.</b> You may run the bot on your own Tradeify accounts, but {q("using it across multiple firms is against Tradeify's policy.", U["td_guide"])}</li>
<li><b>No HFT.</b> {q("Personal bots are allowed as long as they are not high-frequency trading (HFT) bots.", U["td_guide"])}</li>
<li><b>Verification.</b> Tradeify may request documentation if its risk checks flag an account. The Funded Trader Agreement, section 6.6, repeats the conditions. {src(U["td_fta"], "agreement")}</li></ul>
<p><b>The practical consequence.</b> The exclusive-use clause means a NinjaScript strategy that already runs at MFF or Lucid cannot also run at Tradeify. Commercial bots you buy rather than own may fail the ownership test. Tradeify has no news rules.</p>

<h2 id="ninjatrader-8">NinjaTrader 8 support: Tradeify's pages disagree</h2>
<p>Tradeify's supported-platforms article (dated 2026-10-17) lists {q("NinjaTrader — Desktop platform that connects using your Tradovate credentials.", SUPPLEMENT["tradeify_platforms"])} Its NinjaTrader 8 setup guide (dated 2026-07-31) tells traders to {q("choose 'Simulation' if you are on an Evaluation or Sim Funded", SUPPLEMENT["tradeify_nt8_setup"])} account, under Tradeify's company licence. A Tradeify platform page, by contrast, says {q("NinjaTrader is available only at the Tradeify Elite Live stage, through the NinjaTrader brokerage.", SUPPLEMENT["tradeify_platform_post"])} The two help-center articles are dated and more specific, but we have not resolved the conflict. Confirm with Tradeify support before you buy for NinjaTrader 8.</p>
""",
    multi=[("Max evaluation accounts", UNVH),
           ("Max funded accounts", "5 simulated funded accounts. " + q("Each individual may register for and hold only one (1) Tradeify account.", U["td_fta"])),
           ("Trade copier on your own accounts", "Only where Tradeify's help center permits; copying with any other person is prohibited"),
           ("Copying other traders / group trading", "Prohibited, including team and collaborative trading (agreement §6.7)"),
           ("Hedging across accounts", "Prohibited, including positions " + q("spread across several of your accounts", U["td_guide"]) + " and within a product group"),
           ("Same strategy across firms", "Bots: prohibited across firms (exclusive-use condition)"),
           ("Scaling plan", "Elite Live only; details not verified")],
    suits=["Traders who wrote their own strategy and will run it only at Tradeify",
           "Traders who want a one-time evaluation fee and no evaluation daily limit",
           "Traders who want to choose daily or 5-day payouts"],
    not_suits=["Anyone running one strategy across several firms",
               "Users of commercial or shared bots they do not solely own",
               "Strategies that hold most trades under 10 seconds (funded payout rule)"],
    planner_note="The Tradeify presets use the Select evaluation rules. Where the trailing floor stops is not confirmed, so the Planner leaves that box unchecked, the conservative choice.",
    faq=[("Does Tradeify allow trading bots?",
          "Conditionally. You must be the sole owner, use the bot only at Tradeify, avoid high-frequency trading, and be ready to verify ownership, possibly with a live video of you enabling it."),
         ("Can I run the same bot at Tradeify and another prop firm?",
          "No. Tradeify's guidelines say using a bot across multiple firms is against its policy."),
         ("Does Tradeify support NinjaTrader 8 on evaluations?",
          "Tradeify's pages conflict. Two dated help articles describe NinjaTrader on evaluation and sim-funded accounts; a platform page says Elite Live only. Confirm with Tradeify before buying."),
         ("What is Tradeify's consistency rule?",
          "In the Select evaluation, your best day may not exceed 40% of total profit. Neither funded path has a consistency rule."),
         ("What is Tradeify's inactivity rule?",
          "You must place at least one trade per week, Monday through Friday, on each evaluation and funded account.")],
    related=[("intel/best-prop-firms-ninjatrader-8-automation.html", "Best prop firms for NinjaTrader 8 automation"),
             ("intel/compare.html", "Compare all firms")],
))

# ---------------- Alpha Futures
FIRMS.append(dict(
    slug="alpha-futures", name="Alpha Futures", short="Alpha", json="Alpha Futures", aff="alpha-futures",
    auto="Prohibited", auto_cls="no", auto_note="Full automation prohibited; signal indicators with manual execution only", nt8="No (new accounts)", nt8_cls="no",
    nt8_note="NinjaTrader no longer offered for new accounts",
    title="Alpha Futures Rules: Zero, Standard & Advanced, Automation Ban, Platforms (Dec 2026)",
    desc="Verified Alpha Futures rules for Zero, Standard and Advanced plans: prices, EOD drawdown, consistency, payouts, scaling plan, the automation ban and why NinjaTrader is no longer offered.",
    lead="Alpha Futures prohibits full automation on every account type and no longer offers NinjaTrader or Tradovate for new accounts. It is a firm for manual traders on its own AlphaTrader platform or the other platforms it lists, with three evaluation plans that trade price against strictness.",
    presets=["alpha-futures-standard-50k", "alpha-futures-advanced-50k", "alpha-futures-standard-100k", "alpha-futures-standard-150k"],
    glance=[("Automation", "Prohibited; semi-automated signals allowed with manual execution"),
            ("NinjaTrader 8", "No longer offered for new accounts"),
            ("50K drawdown", "$2,000 end-of-day trailing (Advanced: $1,750); locks at the starting balance"),
            ("Evaluation consistency", "Zero: none. Standard: 50%. Advanced: 40%"),
            ("Max active accounts", "5 qualified (Zero, Standard, Direct); 3 if you hold an Advanced"),
            ("Inactivity", "Trade at least once every 10 trading days")],
    funded=[("Zero 50K (qualified)", "EOD trailing $2,000", "$1,000 Daily Loss Guard (hard/soft not verified)", "40%",
             "5 winning days of 200 USD or more per request; up to 4 requests a month", "90%", "$1,500 per payout; up to 50% of profit", "$0"),
            ("Standard 50K (qualified)", "EOD trailing $2,000, locks at start", "$1,000 (hard/soft not verified)", "40%",
             "5 winning days of 200 USD or more per request; up to 4 requests a month", "90%", "$3,000 per payout; up to 50% of profit; minimum $500", "$0"),
            ("Advanced 50K (qualified)", "EOD trailing $1,750", "None", "None",
             "5 winning days of 200 USD or more per request; up to 4 requests a month", "90%", "$15,000 per payout; up to 50% of profit", "$0")],
    sections=lambda: f"""
<h2 id="plans-explained">Zero, Standard and Advanced</h2>
<p>All three are monthly subscriptions at the prices on Alpha's How It Works page, which itself asks you to confirm live pricing before purchase: $139 (Zero), $129 (Standard) and $209 (Advanced) for the 50K. <b>Zero</b> has no evaluation consistency rule and a one-day minimum, but a $1,000 Daily Loss Guard and a 3-mini limit. <b>Standard</b> uses a 50% consistency rule, no evaluation daily limit and 5 minis. <b>Advanced</b> asks for $4,000 on the 50K with a tighter $1,750 drawdown and a 40% rule, and in return pays up to $15,000 per payout with no scaling plan. Alpha also sells a no-evaluation Direct account (50K: $519, 20% consistency).</p>
<p>Alpha's drawdown is end-of-day trailing on all accounts, but a breach can be triggered by floating equity, not just the closing balance. It stops trailing at the starting balance: the 50K locks at $50,000 once the end-of-day balance reaches $52,000. That lock is stated as a general rule and is not separately confirmed for the Advanced $1,750 drawdown. {src(U["al_mll"], "max loss article")}</p>
<p><b>Scaling.</b> Standard and Zero qualified accounts scale contracts by profit. Standard 50K: 2 minis below $1,500 of profit, 3 from $1,500 to $2,000, then 5. Zero 50K: 1, 2 and 3 minis at the same steps up to $3,000. {q("There is no Scaling Plan on Advanced Accounts.", U["al_scale"])}</p>

<h2 id="automation">Automation policy</h2>
<p>Alpha's Prohibited Trading Practices article bans bots across all account types and says {q("any other type of full automation is strictly forbidden", U["al_prohib"])}. Semi-automation has a narrow exception: {q("a custom indicator that gives buy or sell signals, is permissible", U["al_prohib"])}, on condition that {q("the user manually places, monitors, and manages the trade", U["al_prohib"])}. Alpha also restricts high-frequency systems, particularly those producing over 100 trades a day.</p>
<p>In practice: an NT8 indicator that plots signals is fine; a strategy that places orders is not, and neither is a copier fed by an automated master account.</p>

<h2 id="ninjatrader-8">NinjaTrader 8 support</h2>
<p>Alpha's platform post (dated 2026-07-12) states: {q("NinjaTrader and Tradovate are no longer offered for new Alpha Futures accounts.", U["al_platform"])} Supported platforms listed there: AlphaTrader, TradingView (via Plus500), WealthCharts, Quantower and DeepChart.</p>

<h2 id="inactivity">Inactivity</h2>
<p>You must trade {q("at least once every 10 trading days", U["al_inact"])} on evaluation and qualified accounts. Ten trading days is about 14 calendar days without holidays.</p>
""",
    multi=[("Max evaluation accounts", "No number stated; “Account Rolling” and “Account Stacking” are prohibited"),
           ("Max qualified accounts", "5 each for Zero, Standard and Direct. " + q("Any user that has an active Advanced Qualified account will be limited to 3.", U["al_max"])),
           ("Trade copier on your own accounts", "Allowed for one user: " + q("permitted as long as it is a single user executing the trades", U["al_copy"])),
           ("Copying other traders / group trading", "Prohibited (automated, group and reverse trading)"),
           ("Hedging across accounts", "“Reverse trading” or hedging prohibited in evaluation and qualified phases"),
           ("Same strategy across firms", "Not addressed on the pages we read"),
           ("Scaling plan", "Zero and Standard qualified only")],
    suits=["Manual traders comfortable on AlphaTrader, TradingView (Plus500), WealthCharts, Quantower or DeepChart",
           "Traders who want large single payouts (Advanced: up to $15,000)",
           "Traders who use signal indicators but place every order by hand"],
    not_suits=["Anyone running automated strategies (prohibited)",
               "Anyone who needs NinjaTrader 8 (not offered to new accounts)",
               "Traders who want a one-time evaluation fee"],
    planner_note="The Alpha presets use evaluation rules. The Advanced preset leaves “trailing stops at starting balance” unchecked because that lock is not separately confirmed for its $1,750 drawdown.",
    faq=[("Does Alpha Futures allow automated trading?",
          "No. Alpha prohibits bots and full automation on all account types. A custom indicator that gives signals is allowed if you place, monitor and manage every trade manually."),
         ("Can I use NinjaTrader with Alpha Futures?",
          "Not on new accounts. Alpha's July 2026 platform post says NinjaTrader and Tradovate are no longer offered for new Alpha Futures accounts."),
         ("What is the Alpha Futures consistency rule?",
          "Evaluation: none on Zero, 50% on Standard, 40% on Advanced. Qualified Zero and Standard accounts use 40%; Advanced qualified has none."),
         ("How often can I request a payout from Alpha Futures?",
          "Up to 4 times a month, after every 5 winning days of at least 200 USD, with up to 50% of profit per request."),
         ("Does Alpha Futures have an inactivity rule?",
          "Yes. You must trade at least once every 10 trading days on evaluation and qualified accounts.")],
    related=[("intel/compare.html", "Compare all firms"), ("research/automate-prop-firm-evaluation.html", "Can you automate a prop firm evaluation?")],
))

# ---------------- Apex
FIRMS.append(dict(
    slug="apex-trader-funding", name="Apex Trader Funding", short="Apex", json="Apex Trader Funding", aff="apex-trader-funding",
    auto="Prohibited", auto_cls="no", auto_note="“No Automation or Algorithm Usage allowed”", nt8="Not verified", nt8_cls="unv",
    nt8_note="Not verified (site blocked automated access)",
    title="Apex Trader Funding Rules: What We Could and Couldn't Verify (Dec 2026)",
    desc="Apex Trader Funding rules we verified on its own site (automation ban, hedging, copying, account sharing) and the plan numbers we could not verify, with a checklist before you buy.",
    lead="Apex Trader Funding prohibits automation and algorithmic trading. That much is verified on its own Prohibited Activities page. Almost everything else is not: on our verification date, Apex's plan, payout and support pages blocked automated access behind a bot check, which we did not try to bypass. This page shows what is confirmed, what is not, and what to check yourself.",
    presets=[],
    glance=[("Automation", "Prohibited"),
            ("NinjaTrader 8", UNVH),
            ("50K drawdown", UNVH),
            ("Evaluation consistency", UNVH),
            ("Max active accounts", UNVH + "; multiple user accounts are prohibited"),
            ("Inactivity", UNVH)],
    funded=[],
    sections=lambda: f"""
<h2 id="why-unverified">Why most of this page says “not verified”</h2>
<p>Our rule is simple: a number appears on this site only if we read it on the firm's own page, with a source link and a date. On {VERIFIED_HUMAN}, Apex's help-center pages for its EOD evaluations, intraday trailing drawdown and payouts, and its support site, returned a human-verification check or a 403 error to our research browser. We did not attempt to get around it. Only the Prohibited Activities page loaded. So we show Apex's plan rules as <span class="unv">{UNV}</span> rather than fill them in from memory, third-party blogs or old screenshots.</p>
<p>Third-party sites report several Apex rule changes during 2026, including changes to resets and to its consistency rule. We have not confirmed any of them on Apex's own pages, so we do not repeat them here. On our verification date Apex's site showed a promotional banner advertising a large discount on evaluations; promotional prices are not list prices, and we could not read the list prices.</p>

<h2 id="automation">Automation policy (verified)</h2>
<p>Apex's Prohibited Activities page is unambiguous: {q("No Automation or Algorithm Usage allowed", U["ap_prohib"])}. Its explanation is that rewards are {q("intended to recognize human traders actively participating in the learning process", U["ap_prohib"])}, not automated systems running preprogrammed logic. The same page prohibits manipulating or exploiting the simulation environment in any way, including high-frequency trading.</p>
<p>For a NinjaTrader 8 strategy user this settles the main question regardless of the unverified numbers: an automated NinjaScript strategy is not allowed at Apex. Whether order-management features such as ATM brackets on manual entries are acceptable is not addressed on the page we read; ask Apex in writing.</p>

<h2 id="conduct">Conduct rules (verified)</h2>
<ul class="ticks">
<li><b>Copying and sharing.</b> Sharing MAC addresses, computers, IPs or credit cards, or {q("trade copying with other traders is strictly forbidden", U["ap_prohib"])}.</li>
<li><b>One user per person.</b> {q("Creating multiple user accounts is prohibited and is a bannable offense.", U["ap_prohib"])}</li>
<li><b>Hedging.</b> “No Hedging of Any Kind”: no holding {q("long and short positions simultaneously on the same or correlated instrument", U["ap_prohib"])}. The page does not spell out whether this covers separate accounts or separate firms; treat it as if it does.</li>
<li><b>Stockpiling.</b> Buying discounted evaluations to cycle through and deliberately “blow up” for a windfall is not permitted.</li>
<li><b>News.</b> {q("Trading during news is allowed for your normal trading strategy.", U["ap_prohib"])} Strategies that chase the market or place orders on both sides to gamble on the outcome are not.</li></ul>

<h2 id="checklist">What to check on Apex's site before you buy</h2>
<p>Because we could not verify them, these are the questions to answer from Apex's own current pages, in this order:</p>
<ol class="steps">
<li><b>Drawdown type and amount</b> for the plan you are buying: intraday trailing or end-of-day, and where it stops trailing. This decides your position size more than anything else; see <a href="../research/trailing-vs-eod-drawdown.html">trailing vs EOD drawdown</a>.</li>
<li><b>Daily loss limit</b>, if any, and whether it fails the account or only pauses the day.</li>
<li><b>Consistency rule</b> in the evaluation and at payout, and how it is calculated. Our <a href="../research/consistency-rules-math.html">consistency math article</a> shows how much a percentage cap can extend an evaluation.</li>
<li><b>Payout rules</b>: minimum days, buffer, caps, split and how often you can request.</li>
<li><b>Account limits</b> per person, and the rules for copiers across your own accounts.</li>
<li><b>Platforms</b>, including whether NinjaTrader 8 is supported for the plan, and which licence is required.</li>
<li><b>Fees</b>: evaluation price outside promotions, activation fee, and whether resets exist for the plan.</li>
<li><b>Inactivity</b>: how long an account can sit without trading.</li></ol>
<p>Save a copy or screenshot of each answer with its date. Rules change, and a dated record helps if there is a dispute later.</p>
""",
    multi=[("Max evaluation accounts", UNVH), ("Max funded accounts", UNVH),
           ("Trade copier on your own accounts", UNVH),
           ("Copying other traders / group trading", "Prohibited (verified)"),
           ("Hedging across accounts", "“No Hedging of Any Kind” (verified); cross-account wording not explicit"),
           ("Same strategy across firms", UNVH), ("Scaling plan", UNVH)],
    suits=["Manual traders who have confirmed the current plan rules on Apex's own site"],
    not_suits=["Anyone running an automated NinjaTrader 8 strategy (prohibited)",
               "Anyone who plans to share a computer, IP address or trade copier with another trader"],
    planner_note="There is no Apex preset because no Apex plan number is verified. Enter the rules you confirm on Apex's site as custom values. The Planner will not fill them for you.",
    faq=[("Does Apex Trader Funding allow automated trading?",
          "No. Apex's Prohibited Activities page says no automation or algorithm usage is allowed, and it also prohibits exploiting the simulation environment, including high-frequency trading."),
         ("What is Apex's drawdown on a 50K account?",
          "We could not verify it. Apex's plan pages blocked automated access on our verification date. Check the current figure on Apex's own site."),
         ("Can I copy trades with another trader at Apex?",
          "No. Apex forbids trade copying with other traders and sharing computers, IP addresses, MAC addresses or credit cards."),
         ("Can I trade the news at Apex?",
          "Apex allows trading during news as part of your normal strategy. Chasing the market or placing orders on both sides to gamble on the outcome is not allowed."),
         ("Why doesn't TradeQuant list Apex prices?",
          "We publish only numbers we read on a firm's own page. Apex's pricing and plan pages were not readable to our research browser, and promotional banners are not list prices.")],
    related=[("intel/compare.html", "Compare all firms"), ("research/automate-prop-firm-evaluation.html", "Can you automate a prop firm evaluation?")],
))

FIRMS.sort(key=lambda f: f["name"].lower())
