/* TradeQuant Prop Firm Evaluation Planner — core math.
   Shared by the browser page and the node validation test (tests/planner.test.js).
   Educational estimates only. */
(function (root) {
  "use strict";

  var INSTRUMENTS = {
    MNQ: { name: "MNQ (Micro Nasdaq)", pv: 2 },
    NQ:  { name: "NQ (E-mini Nasdaq)", pv: 20 },
    MES: { name: "MES (Micro S&P)", pv: 5 },
    ES:  { name: "ES (E-mini S&P)", pv: 50 },
    MGC: { name: "MGC (Micro Gold)", pv: 10 },
    GC:  { name: "GC (Gold)", pv: 100 }
  };

  // Share of the max drawdown risked per trade, and of the drawdown allowed per day.
  var TOLERANCE = {
    conservative: { perTrade: 0.08, perDay: 0.25, label: "Conservative" },
    balanced:     { perTrade: 0.12, perDay: 0.35, label: "Balanced" },
    aggressive:   { perTrade: 0.20, perDay: 0.50, label: "Aggressive" }
  };

  function plan(inp) {
    var ins = INSTRUMENTS[inp.instrument] || INSTRUMENTS.MNQ;
    var tol = TOLERANCE[inp.tolerance] || TOLERANCE.balanced;
    var lossPerContract = inp.stop * ins.pv + inp.fees;          // fees = round-trip per contract
    var budget = inp.drawdown * tol.perTrade;
    var contracts = Math.floor(budget / lossPerContract);
    var tooBig = false;
    if (contracts < 1) { contracts = 1; tooBig = true; }
    if (inp.maxContracts > 0 && contracts > inp.maxContracts) contracts = inp.maxContracts;
    var risk = contracts * lossPerContract;                       // $ lost on a full-stop loser
    var win = contracts * (inp.stop * inp.rr * ins.pv - inp.fees); // $ won on a full-target winner

    var dayStop = inp.drawdown * tol.perDay;
    if (inp.dailyLimit > 0) dayStop = Math.min(dayStop, inp.dailyLimit * 0.9);
    dayStop = Math.max(dayStop, risk);                            // always allow at least one trade

    var profitCap = null;
    if (inp.consistency > 0) profitCap = (inp.consistency / 100) * inp.target * 0.9;

    var ev = inp.winRate * win - (1 - inp.winRate) * risk;
    var tradesNeeded = ev > 0 ? Math.ceil(inp.target / ev) : Infinity;
    var daysNeeded = ev > 0 ? Math.ceil(tradesNeeded / inp.tradesPerDay) : Infinity;

    return {
      instrument: ins, contracts: contracts, tooBig: tooBig, risk: risk, win: win,
      dayStop: dayStop, profitCap: profitCap, ev: ev,
      tradesNeeded: tradesNeeded, daysNeeded: daysNeeded,
      lossesToDaily: Math.floor(dayStop / risk),
      lossesToFail: Math.floor(inp.drawdown / risk)
    };
  }

  // Small seeded RNG (mulberry32) so results are repeatable and shareable.
  function rng(seed) {
    return function () {
      seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
      var t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /* Monte Carlo of the evaluation.
     drawdownType: "eod" (trails end-of-day high), "intraday" (trails every closed-trade high), "static".
     Trailing floors stop rising once they reach the starting balance (common prop rule; toggle with lockAtStart). */
  function simulate(inp, p, opts) {
    opts = opts || {};
    var paths = opts.paths || 5000, maxDays = opts.maxDays || 60, rand = rng(opts.seed || 12345);
    var passed = 0, failed = 0, timedOut = 0, passDays = [];
    for (var k = 0; k < paths; k++) {
      var bal = 0, peak = 0, floor = -inp.drawdown, best = 0, done = false;
      for (var d = 1; d <= maxDays && !done; d++) {
        var day = 0;
        for (var t = 0; t < inp.tradesPerDay; t++) {
          if (day <= -p.dayStop + 1e-9) break;
          if (p.profitCap !== null && day >= p.profitCap) break;
          var r = rand() < inp.winRate ? p.win : -p.risk;
          day += r; bal += r;
          if (inp.drawdownType === "intraday" && bal > peak) {
            peak = bal; floor = Math.max(floor, Math.min(peak - inp.drawdown, inp.lockAtStart ? 0 : Infinity));
          }
          if (bal <= floor + 1e-9) { failed++; done = true; break; }
        }
        if (done) break;
        if (day > best) best = day;
        if (inp.drawdownType === "eod" && bal > peak) {
          peak = bal; floor = Math.max(floor, Math.min(peak - inp.drawdown, inp.lockAtStart ? 0 : Infinity));
        }
        var consistent = inp.consistency > 0 ? best <= (inp.consistency / 100) * bal + 1e-9 : true;
        if (bal >= inp.target && consistent && d >= (inp.minDays || 1)) { passed++; passDays.push(d); done = true; }
      }
      if (!done) timedOut++;
    }
    passDays.sort(function (a, b) { return a - b; });
    return {
      paths: paths, maxDays: maxDays,
      passRate: passed / paths, failRate: failed / paths, timeoutRate: timedOut / paths,
      medianDays: passDays.length ? passDays[Math.floor(passDays.length / 2)] : null
    };
  }

  var api = { INSTRUMENTS: INSTRUMENTS, TOLERANCE: TOLERANCE, plan: plan, simulate: simulate };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.TQPlanner = api;
})(this);
