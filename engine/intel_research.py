"""Computes every number used in the three Research & Insights articles built by build_intel.py.

Run from the repo root:  python3 engine/intel_research.py
Writes engine/intel_research.json. Fixed random seeds, so the output is reproducible.
All simulated figures are hypothetical: simplified price paths and rules, not any firm's exact engine and not real trades.
"""
import json, math, os
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "intel_research.json")
PATHS = 10_000


# ---------------------------------------------------------------- 1. Trailing vs EOD vs static drawdown
def drawdown_study(drift, paths=PATHS, seed=7):
    """Same simulated MNQ trades scored under three drawdown rules.

    Price moves in a random walk (2-point steps, Gaussian). Each trade exits at a 20-point stop or a 40-point target.
    4 MNQ ($8 per point), $2.48 round-trip fees per contract, 3 trades a day, up to 30 trading days.
    $50,000 account, $2,000 max loss, $3,000 target (checked on the end-of-day balance).
      static:   floor fixed at $48,000.
      eod:      floor = highest end-of-day balance - $2,000, stops rising at $50,000; breach if equity touches it at any time.
      intraday: floor = highest equity seen at any moment, including open profit, - $2,000, stops rising at $50,000.
    """
    rng = np.random.default_rng(seed)
    start, mll, target = 50_000.0, 2_000.0, 3_000.0
    ppv, stop, tgt, fees, step_sd = 8.0, 20.0, 40.0, 4 * 2.48, 2.0
    days, tpd = 30, 3
    rules = ("static", "eod", "intraday")
    bal = np.full(paths, start)
    eod_peak = np.full(paths, start)
    intra_peak = np.full(paths, start)
    state = {r: np.zeros(paths, dtype=np.int8) for r in rules}  # 0 alive, 1 passed, 2 breached
    pass_day = {r: np.full(paths, -1) for r in rules}
    floor_gap = []  # intraday floor minus EOD floor at each day end, alive paths
    wins = trades = 0
    for d in range(days):
        for _ in range(tpd):
            pos = np.zeros(paths)          # open trade, in points
            done = np.zeros(paths, bool)
            res = np.zeros(paths)          # exit, in points (-stop or +tgt)
            min_w = np.zeros(paths)        # worst open excursion, in points
            ib = np.zeros(paths, bool)     # intraday-trailing breach during this trade
            peak = intra_peak.copy()
            idx = np.arange(32)[None, :]
            while not done.all():
                walk = pos[:, None] + np.cumsum(rng.normal(drift, step_sd, size=(paths, 32)), axis=1)
                hit = (walk <= -stop) | (walk >= tgt)
                anyhit = hit.any(1)
                first = np.where(anyhit, hit.argmax(1), 31)
                walk = np.clip(walk, -stop, tgt)
                exitv = walk[np.arange(paths), first]
                walk = np.where(idx > first[:, None], exitv[:, None], walk)   # flat after the exit
                walk = np.where(done[:, None], pos[:, None], walk)            # already closed
                eq = bal[:, None] + walk * ppv
                run_peak = np.maximum(peak[:, None], np.maximum.accumulate(eq, axis=1))
                ib |= (eq <= np.minimum(run_peak - mll, start)).any(1) & ~done
                peak = run_peak[:, -1]
                min_w = np.minimum(min_w, walk.min(1))
                newly = ~done & anyhit
                res = np.where(newly, exitv, res)
                pos = walk[:, -1]
                done |= newly
            wins += int((res > 0).sum()); trades += paths
            low_eq = bal + min_w * ppv
            flags = {"static": low_eq <= start - mll, "eod": low_eq <= np.minimum(eod_peak - mll, start), "intraday": ib}
            for r in rules:
                state[r][(state[r] == 0) & flags[r]] = 2
            bal = bal + res * ppv - fees
            intra_peak = np.maximum(peak, bal)
        # end of day
        eod_peak = np.maximum(eod_peak, bal)
        alive_all = (state["eod"] == 0) & (state["intraday"] == 0)
        if alive_all.any():
            gap = np.minimum(intra_peak - mll, start) - np.minimum(eod_peak - mll, start)
            floor_gap.append(gap[alive_all])
        for r in rules:
            m = (state[r] == 0) & (bal >= start + target)
            state[r][m] = 1
            pass_day[r][m] = d + 1
    out = {}
    for r in rules:
        pd = pass_day[r][state[r] == 1]
        out[r] = {"pass": float((state[r] == 1).mean()), "breach": float((state[r] == 2).mean()),
                  "timeout": float((state[r] == 0).mean()), "median_days": float(np.median(pd)) if pd.size else None}
    fg = np.concatenate(floor_gap) if floor_gap else np.zeros(1)
    wr = wins / trades
    out["win_rate"] = wr
    out["ev_per_trade"] = wr * tgt * ppv - (1 - wr) * stop * ppv - fees
    out["floor_gap_mean"] = float(fg.mean())
    out["floor_gap_p90"] = float(np.percentile(fg, 90))
    return out


def drawdown_examples():
    """Deterministic, hand-checkable examples on a $50,000 account with a $2,000 max loss."""
    start, mll = 50_000, 2_000
    ex = {}
    # A: one trade runs +$600 open profit, then is stopped out for -$300 (closed). Day ends at 49,700.
    peak_open, close_pnl = 600, -300
    end = start + close_pnl
    ex["A"] = {"peak_open": peak_open, "close_pnl": close_pnl, "end_balance": end,
               "static_floor": start - mll, "eod_floor": start - mll,
               "intraday_floor": start + peak_open - mll,
               "static_room": end - (start - mll), "eod_room": end - (start - mll),
               "intraday_room": end - (start + peak_open - mll)}
    # B: three days: +1,000 closed, -400 closed, +600 open at the high that day but closes +100.
    days = [(1000, 1000), (-400, 0), (100, 600)]  # (closed pnl, max open profit above the day's start balance)
    bal, eod_hi, intra_hi = start, start, start
    rows = []
    for closed, open_hi in days:
        intra_hi = max(intra_hi, bal + open_hi)
        bal += closed
        eod_hi = max(eod_hi, bal)
        intra_hi = max(intra_hi, bal)
        sf, ef, inf_ = start - mll, min(eod_hi - mll, start), min(intra_hi - mll, start)
        rows.append({"closed": closed, "open_hi": open_hi, "balance": bal, "static_room": bal - sf,
                     "eod_room": bal - ef, "intraday_room": bal - inf_})
    ex["B"] = rows
    # C: how much open profit you can give back before the intraday floor tightens (always: all of it counts)
    return ex


# ---------------------------------------------------------------- 2. Consistency rules
def consistency_math():
    T = 3_000
    rows = []
    for c in (0.20, 0.30, 0.40, 0.50):
        rows.append({"c": c, "max_best_day_at_target": c * T, "min_days": math.ceil(round(1 / c, 9)),
                     "hero_1500_total_needed": max(T, 1500 / c), "hero_1500_extra": max(0, 1500 / c - T),
                     "hero_2000_total_needed": max(T, 2000 / c), "hero_2000_extra": max(0, 2000 / c - T)})
    topstep_cap = 0.55 * T
    return {"target": T, "rows": rows, "topstep_55_cap": topstep_cap}


def consistency_sim(mu, sigma=600.0, dll=1000.0, paths=PATHS, days=60, seed=11):
    """Daily P&L ~ Normal(mu, sigma), floored at -dll (a soft daily loss limit that stops the day).
    $50,000 account, $2,000 EOD trailing max loss (stops at $50,000), $3,000 target.
    Pass = total profit >= target AND best day <= c x total profit (c = None means no rule)."""
    rng = np.random.default_rng(seed)
    pnl = np.maximum(rng.normal(mu, sigma, size=(paths, days)), -dll)
    cum = np.cumsum(pnl, axis=1)
    bal = 50_000 + cum
    eod_peak = np.maximum.accumulate(np.maximum(bal, 50_000), axis=1)
    floor = np.minimum(eod_peak - 2_000, 50_000)
    # floor for day d is set by the peak through day d-1
    prev_floor = np.concatenate([np.full((paths, 1), 48_000.0), floor[:, :-1]], axis=1)
    breached = bal <= prev_floor
    best = np.maximum.accumulate(np.maximum(pnl, 0), axis=1)
    first_breach = np.where(breached.any(1), breached.argmax(1), days)
    res = {}
    reach_target = cum >= 3_000
    first_target = np.where(reach_target.any(1), reach_target.argmax(1), days)
    for name, c in (("none", None), ("50", 0.50), ("40", 0.40), ("30", 0.30), ("20", 0.20)):
        ok = reach_target if c is None else (reach_target & (best <= c * cum + 1e-9))
        first_ok = np.where(ok.any(1), ok.argmax(1), days)
        passed = (first_ok < first_breach) & (first_ok < days)
        breach = (first_breach <= first_ok) & (first_breach < days)
        delayed = passed & (first_ok > first_target)
        extra_days = (first_ok - first_target)[delayed]
        res[name] = {"pass": float(passed.mean()), "breach": float(breach.mean()),
                     "timeout": float(1 - passed.mean() - breach.mean()),
                     "median_days": float(np.median(first_ok[passed] + 1)) if passed.any() else None,
                     "delayed_share_of_passes": float(delayed.sum() / max(passed.sum(), 1)),
                     "median_extra_days_when_delayed": float(np.median(extra_days)) if extra_days.size else None,
                     "target_hit_then_failed": float(((first_target < first_breach) & ~passed & breach).mean())}
    return res


# ---------------------------------------------------------------- 3. Automation article helpers
def automation_numbers():
    # inactivity windows converted to calendar days (approximation: 5 trading days per 7 calendar days, no holidays)
    return {"alpha_10_trading_days_calendar": math.floor(10 / 5 * 7),
            "tradeify_week_days": 7, "mff_calendar_days": 7, "lucid_calendar_days": 30,
            "alpha_hft_trades_per_day": 100, "alpha_hft_trades_per_hour_6_5h": round(100 / 6.5, 1),
            "lucid_micro_seconds": 5, "lucid_micro_share": 0.5, "tradeify_micro_seconds": 10, "tradeify_micro_share": 0.5}


if __name__ == "__main__":
    # drift chosen so the simulated win rate is about 40% at 2:1 (drift 0.02 points per step) (positive edge before fees) and zero drift (no edge)
    dd_edge = drawdown_study(drift=0.02)
    dd_zero = drawdown_study(drift=0.0, seed=8)
    data = {
        "paths": PATHS,
        "drawdown": {"edge": dd_edge, "zero": dd_zero, "examples": drawdown_examples(),
                     "assumptions": {"account": 50000, "mll": 2000, "target": 3000, "contracts": 4, "instrument": "MNQ",
                                     "ppv": 8, "stop": 20, "tgt": 40, "fees_rt": 2.48, "trades_per_day": 3, "days": 30,
                                     "step_sd": 2.0}},
        "consistency": {"math": consistency_math(), "edge": consistency_sim(mu=150.0), "zero": consistency_sim(mu=0.0, seed=12),
                        "assumptions": {"sigma": 600, "mu_edge": 150, "dll": 1000, "days": 60, "target": 3000, "mll": 2000}},
        "automation": automation_numbers(),
    }
    json.dump(data, open(OUT, "w"), indent=1)
    print(json.dumps({k: data["drawdown"][k] for k in ("edge", "zero")}, indent=1))
    print(json.dumps(data["consistency"]["edge"], indent=1))
    print(json.dumps(data["consistency"]["zero"], indent=1))
