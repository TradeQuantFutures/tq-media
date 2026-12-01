"""Computes every number on docs/case-studies.html (HYPOTHETICAL, SIMULATED).

Run: python3 engine/case_studies.py   ->  writes engine/case_studies.json, which site_build.py reads.

Reuses the Hybrid Method rules (model.py), the vectorised Monte Carlo (default_study.py) and the toy
account-specific policy (policy.py). Those live outside this public repo; set TQ_TOOLKIT_DIR and
TQ_POLICY_DIR if they are not in the default locations. Every account, fee and strategy statistic below is an
ASSUMPTION for education. None of it is any firm's actual rule set or anyone's actual trading.
"""
import json, math, os, sys
import numpy as np

TOOLKIT = os.environ.get("TQ_TOOLKIT_DIR", "/home/claude/products/hybrid-toolkit")
POLICY = os.environ.get("TQ_POLICY_DIR", "/home/claude/creative/five-accounts")
sys.path[:0] = [TOOLKIT, POLICY]
import model            # noqa: E402
import default_study as ds  # noqa: E402
import policy as toy    # noqa: E402

PATHS = 10000
SEED = 20261201
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "case_studies.json")

# Assumed costs (illustrative round numbers, not any firm's prices)
EVAL_FEE = 150.0      # per evaluation attempt
RESET_FEE = 100.0     # per reset
ACTIVATION = 100.0    # one-time funded activation fee


def r(x, n=4):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), n)


def sim(phase, p, rr, sizing, gap=False, seed=SEED):
    o = ds.simulate(phase, "EOD trailing", p, rr, sizing, PATHS, np.random.default_rng(seed), "v1.1",
                    gap_prob=0.10 if gap else 0.0, gap_pts=15.0 if gap else 0.0)
    return {k: r(v) for k, v in o.items()}


ASSUME = dict(paths=PATHS, seed=SEED, account=ds.SIZE, drawdown=ds.DD, drawdown_type="End-of-day trailing, stops at start + $100",
              daily_loss_limit=ds.DLL, eval_target=ds.TARGET, eval_consistency=ds.CONS, eval_days=ds.EVAL_DAYS,
              funded_buffer=ds.F_BUFFER, funded_target=ds.F_TARGET, funded_days=ds.FUND_DAYS, instrument="MNQ",
              stop_pts=ds.STOP_PTS, slip_ticks=ds.SLIP_TICKS, fees_rt=ds.FEES, loss_per_contract=ds.LOSS_C,
              trades_per_day=ds.TRADES_PER_DAY, eval_fee=EVAL_FEE, reset_fee=RESET_FEE, activation=ACTIVATION)

A = dict(name="Strategy A", p=0.45, rr=2.0)
B = dict(name="Strategy B", p=0.40, rr=1.5)
Z = dict(name="Zero edge", p=ds.P0, rr=2.0)
for s in (A, B, Z):
    s["ev"] = r(ds.ev(s["p"], s["rr"]), 2)
    s["win_c"] = r(ds.WIN_C(s["rr"]), 2)

out = dict(assumptions=ASSUME, strategies=dict(A=A, B=B, Z=Z))

# ---------- 01 The Evaluation Trader ----------
c1 = []
for s in (A, B, Z):
    for sz, lab in (("toolkit", "Planned sizing"), (4, "Fixed 4 MNQ")):
        o = sim("Evaluation", s["p"], s["rr"], sz)
        o.update(strategy=s["name"], sizing=lab)
        rs = model.reset(dict(fee=EVAL_FEE, reset=RESET_FEE, act=ACTIVATION, p=max(o["pass_"], 1e-9), q=1, budget=3 * EVAL_FEE))
        o["exp_attempts"] = r(rs["attempts"], 2) if o["pass_"] > 0 else None
        o["exp_cost_funded"] = r(rs["to_funded"], 0) if o["pass_"] > 0 else None
        o["p_within_3"] = r(rs["p3"])
        c1.append(o)
out["c1"] = c1

# ---------- 02 The Funded Trader ----------
c2 = []
for s in (A, Z):
    for sz, lab in (("toolkit", "Planned sizing"), (2, "Fixed 2 MNQ"), (4, "Fixed 4 MNQ")):
        for gap in (False, True):
            o = sim("Funded", s["p"], s["rr"], sz, gap)
            o.update(strategy=s["name"], sizing=lab, stress=gap)
            c2.append(o)
out["c2"] = c2

# ---------- 03 The Multi-Account Trader (portfolio scaling) ----------
# Three identical evaluations taking the SAME signals at the same size move together: per path, all three
# pass, all three breach, or all three stay open. Contrast: three uncorrelated strategies with the same odds
# (an idealisation few traders can actually build).
c3 = dict(fees_upfront=3 * EVAL_FEE, cases=[])
for st in (A, B):
    base = sim("Evaluation", st["p"], st["rr"], 4)   # the same trades copied to all three accounts at 4 MNQ
    p, f = base["pass_"], base["fail"]
    corr = {0: 1 - p, 1: 0.0, 2: 0.0, 3: p}
    ind = {k: math.comb(3, k) * p ** k * (1 - p) ** (3 - k) for k in range(4)}
    c3["cases"].append(dict(strategy=st["name"], single=base,
                            correlated={str(k): r(v) for k, v in corr.items()},
                            independent={str(k): r(v) for k, v in ind.items()},
                            p_all_breach_corr=r(f), p_all_breach_ind=r(f ** 3),
                            exp_funded=r(3 * p, 3), exp_fees_per_funded=r(3 * EVAL_FEE / (3 * p), 0) if p > 0 else None))
out["c3"] = c3

# ---------- 04 The Advanced Prop Portfolio ----------
COMMON = dict(size=50000, ddtype="EOD trailing", dd=2000, dll=1000, instr="MNQ", stop=20, fees=1.20, maxc=40, lock=100)
PORT = [
    dict(name="Eval 1 (new)", phase="Evaluation", bal=50000, hwm=50000, target=3000, cons=0.5, best=0, days=0, mindays=2, buffer=0),
    dict(name="Eval 2 (near target)", phase="Evaluation", bal=52550, hwm=52600, target=3000, cons=0.5, best=900, days=5, mindays=2, buffer=0),
    dict(name="Eval 3 (in drawdown)", phase="Evaluation", bal=48900, hwm=50000, target=3000, cons=0.5, best=300, days=4, mindays=2, buffer=0),
    dict(name="Funded 1", phase="Funded", bal=51200, hwm=51400, target=2600, cons=0.5, best=700, days=3, mindays=5, buffer=2100),
    dict(name="Funded 2 (payout phase)", phase="Payout", bal=52300, hwm=52400, target=2600, cons=0.5, best=800, days=6, mindays=5, buffer=2100),
]
rows, total_risk, after = [], 0.0, []
for a in PORT:
    a = {**COMMON, **a}
    m = model.account(a)
    rows.append(dict(name=a["name"], phase=a["phase"], rem=r(m["rem"], 2), status=m["status"], contracts=m["contracts"],
                     risk=r(m["risk_trade"], 2), daily_stop=r(m["daily_stop"], 2), riskclass=m["risk"]))
    total_risk += m["risk_trade"]
    # losing outcome: the shared signal stops out on every trading account (full stop incl. slippage and fees)
    loss = m["risk_trade"]
    b = dict(a, bal=a["bal"] - loss)
    m2 = model.account(b)
    after.append(dict(name=a["name"], loss=r(loss, 2), rem=r(m2["rem"], 2), status=m2["status"], contracts=m2["contracts"]))
naive = 5 * ds.LOSS_C * len(PORT)
out["c4"] = dict(rows=rows, total_risk=r(total_risk, 2), after=after, naive_5_each=r(naive, 2),
                 costs=dict(new_evals=2, eval_fees=2 * EVAL_FEE, resets=1, reset_fees=RESET_FEE, activations=1,
                            activation_fees=ACTIVATION, total=2 * EVAL_FEE + RESET_FEE + ACTIVATION))

# ---------- 05 Hybrid Quant Automation: standard configuration vs account-specific ----------
LOSS = ds.LOSS_C  # realistic loss per contract: 20-pt stop + 2 ticks slippage + $1.20 fees
STD = toy.SAME_EVERYWHERE_CT


def losses_to_breach(acct, specific, cap=40):
    """Consecutive full-stop losses until the account's drawdown is gone. Account-specific sizing re-decides
    before every trade from what is left; LOCK means no new risk, so it never breaches."""
    a = dict(acct)
    for k in range(1, cap + 1):
        if a["dd_left"] is None:  # personal live: report % of capital lost after 5 losses instead
            return None
        if specific:
            d = toy.decide(a); ct = d["contracts"]
            if ct == 0:
                return dict(lock_after=k - 1, dd_left=round(a["dd_left"], 2))
        else:
            ct = STD
        a["dd_left"] -= ct * LOSS
        if a["dd_left"] <= 0:
            return k
    return f">{cap}"


c5 = []
for acct in toy.ACCOUNTS:
    d = toy.decide(acct)
    row = dict(name=acct["name"], phase=acct["phase"], dd_left=acct["dd_left"], std_ct=STD, std_risk=r(STD * LOSS, 2),
               spec_ct=d["contracts"], spec_status=d["status"], spec_risk=r(d["contracts"] * LOSS, 2),
               std_pct=r(STD * LOSS / acct["dd_left"]) if acct["dd_left"] else None,
               spec_pct=r(d["contracts"] * LOSS / acct["dd_left"]) if acct["dd_left"] else None,
               std_breach=losses_to_breach(acct, False), spec_breach=losses_to_breach(acct, True))
    if acct["dd_left"] is None:
        row["std_live_5"] = r(5 * STD * LOSS / acct["balance"])
        row["spec_live_5"] = r(5 * d["contracts"] * LOSS / acct["balance"])
    c5.append(row)
out["c5"] = dict(rows=c5, loss_per_contract=r(LOSS, 2), standard_ct=STD,
                 policy=dict(eval_frac=toy.EVAL_DD_FRACTION, funded_frac=toy.FUNDED_DD_FRACTION, live_pct=toy.LIVE_RISK_PCT,
                             funded_min_mult=toy.FUNDED_MIN_DD_MULT, max_ct=toy.MAX_CT))

json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps(out, indent=1)[:6000])
