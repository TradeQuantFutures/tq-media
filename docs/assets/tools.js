/* TradeQuant Trading Calculators: core math and result views.
   Shared by the browser pages (tools/*.html) and the node test (tests/tools.test.js).
   Pure functions only: no DOM access in this file. Educational estimates only. */
(function (root) {
  "use strict";

  // Contract specs (CME): tick size in points, dollars per point. tick value = tick * pv.
  var SPECS = {
    MNQ: { name: "MNQ (Micro Nasdaq-100)", tick: 0.25, pv: 2, und: "NQ", micro: true },
    NQ:  { name: "NQ (E-mini Nasdaq-100)", tick: 0.25, pv: 20, und: "NQ", micro: false },
    MES: { name: "MES (Micro S&P 500)", tick: 0.25, pv: 5, und: "ES", micro: true },
    ES:  { name: "ES (E-mini S&P 500)", tick: 0.25, pv: 50, und: "ES", micro: false },
    MYM: { name: "MYM (Micro Dow)", tick: 1, pv: 0.5, und: "YM", micro: true },
    YM:  { name: "YM (E-mini Dow)", tick: 1, pv: 5, und: "YM", micro: false },
    MGC: { name: "MGC (Micro Gold)", tick: 0.1, pv: 10, und: "GC", micro: true },
    GC:  { name: "GC (Gold)", tick: 0.1, pv: 100, und: "GC", micro: false },
    MCL: { name: "MCL (Micro Crude Oil)", tick: 0.01, pv: 100, und: "CL", micro: true },
    CL:  { name: "CL (Crude Oil)", tick: 0.01, pv: 1000, und: "CL", micro: false }
  };
  var PAIRS = { NQ: ["NQ", "MNQ"], ES: ["ES", "MES"], YM: ["YM", "MYM"], GC: ["GC", "MGC"], CL: ["CL", "MCL"] };
  var UNDERLYING = { NQ: "Nasdaq-100", ES: "S&P 500", YM: "Dow", GC: "Gold", CL: "Crude oil" };
  var EQUITY = { NQ: 1, ES: 1, YM: 1 };
  var EPS = 1e-9;

  function num(v, d) { var x = parseFloat(v); return isFinite(x) ? x : (d === undefined ? 0 : d); }
  function fl(x) { return Math.floor(x + EPS); }
  function ce(x) { return Math.ceil(x - EPS); }
  function r2(x) { return Math.round(x * 100) / 100; }
  function money(x, dec) {
    if (x === null || x === undefined || !isFinite(x)) return "—";
    var d = dec === undefined ? (Math.abs(x - Math.round(x)) > 0.004 ? 2 : 0) : dec;
    var s = Math.abs(x).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
    return (x < -0.004 ? "−$" : "$") + s;
  }
  function pct(x, d) { return isFinite(x) ? (x * 100).toFixed(d === undefined ? 1 : d).replace(/\.0$/, "") + "%" : "—"; }
  function plural(n, w) { return n + " " + w + (n === 1 ? "" : (/s$/.test(w) ? "es" : "s")); }

  /* 1. POSITION SIZE ------------------------------------------------------ */
  // inp: ins, mode ('usd'|'pct'), risk, room (drawdown $ for % mode), stop, unit ('pts'|'ticks'),
  //      feeMini / feeMicro (round-trip fees per contract for the mini and the micro of the pair),
  //      slip (ticks per round trip / contract), cap (max contracts, 0 = none)
  function lossPerContract(spec, stopPts, fees, slipTicks) {
    return stopPts * spec.pv + slipTicks * spec.tick * spec.pv + fees;
  }
  function posSize(inp) {
    var spec = SPECS[inp.ins] || SPECS.MNQ;
    var budget = inp.mode === "pct" ? num(inp.risk) / 100 * num(inp.room) : num(inp.risk);
    var stopPts = inp.unit === "ticks" ? num(inp.stop) * spec.tick : num(inp.stop);
    var feeMini = num(inp.feeMini), feeMicro = num(inp.feeMicro);
    var per = lossPerContract(spec, stopPts, spec.micro ? feeMicro : feeMini, num(inp.slip));
    var out = { spec: spec, budget: budget, stopPts: stopPts, stopTicks: stopPts / spec.tick, per: per, contracts: 0, risk: 0, capped: false };
    if (!(per > 0) || !(budget > 0)) { out.invalid = true; return out; }
    var c = fl(budget / per);
    var cap = Math.floor(num(inp.cap));
    if (cap > 0 && c > cap) { c = cap; out.capped = true; }
    out.contracts = c;
    out.risk = c * per;
    out.used = out.risk / budget;
    out.pctRoom = num(inp.room) > 0 ? out.risk / num(inp.room) : null;
    // Copied to several accounts: one signal, one stop, so the losses land together.
    var accts = Math.max(1, Math.floor(num(inp.accts, 1)));
    out.accts = accts;
    out.fleetContracts = c * accts;
    out.fleetRisk = out.risk * accts;
    // Micro vs mini: price the same stop on both contracts of the pair.
    var pair = PAIRS[spec.und], mini = SPECS[pair[0]], micro = SPECS[pair[1]];
    var perMini = lossPerContract(mini, stopPts, feeMini, num(inp.slip));
    var perMicro = lossPerContract(micro, stopPts, feeMicro, num(inp.slip));
    var allMicro = fl(budget / perMicro);
    var nMini = fl(budget / perMini);
    var nMicroRest = fl((budget - nMini * perMini) / perMicro);
    out.mix = {
      mini: pair[0], micro: pair[1], perMini: perMini, perMicro: perMicro,
      allMicro: allMicro, allMicroRisk: allMicro * perMicro,
      nMini: nMini, nMicro: nMicroRest, mixRisk: nMini * perMini + nMicroRest * perMicro,
      mixEquiv: nMini * 10 + nMicroRest
    };
    var m = out.mix;
    if (allMicro < 1) m.advice = "Neither contract fits this budget at this stop. Tighten the stop or lower the risk; do not round up to 1.";
    else if (nMini < 1) m.advice = "Use " + m.micro + ". Your budget does not cover one " + m.mini + " at this stop, so micros are the only way to size it.";
    else if (m.nMicro === 0 && m.mixEquiv >= allMicro) m.advice = "Use " + nMini + " " + m.mini + ". Same exposure as " + (nMini * 10) + " " + m.micro + " with one-tenth the contract count, usually lower total fees.";
    else m.advice = "Best fit: " + nMini + " " + m.mini + " + " + m.nMicro + " " + m.micro + " (" + m.mixEquiv + " micro-equivalents), or " + allMicro + " " + m.micro + " if you prefer one order.";
    return out;
  }

  /* 2. TRAILING FLOOR ----------------------------------------------------- */
  // inp: type ('eod'|'intraday'|'static'), start, dd, hwm, bal, lock ('yes'|'no'), lockOff (floor locks at start + lockOff)
  function trailFloor(inp) {
    var start = num(inp.start), dd = num(inp.dd), bal = num(inp.bal), type = inp.type;
    var hwm = Math.max(num(inp.hwm), start);
    var locks = inp.lock === "yes" && type !== "static";
    var lockLevel = start + num(inp.lockOff);
    var base = start - dd;
    function floorFor(h) {
      if (type === "static") return base;
      var f = h - dd;
      if (locks) f = Math.min(f, lockLevel);
      return Math.max(base, f);
    }
    var effHwm = type === "intraday" ? Math.max(hwm, bal) : hwm; // intraday trail reacts to the live peak now
    var floor = floorFor(effHwm);
    var out = { floor: floor, room: bal - floor, effHwm: effHwm, base: base, locks: locks, lockLevel: lockLevel, breached: bal <= floor };
    if (type === "eod") out.nextFloor = floorFor(Math.max(hwm, bal)); // if today closes at this balance
    if (type === "static") { out.trailStops = null; out.status = "Static: the floor never moves."; }
    else if (!locks) { out.trailStops = null; out.status = "No lock: the floor keeps rising " + money(dd) + " below every new high."; }
    else {
      out.trailStops = lockLevel + dd;                 // peak balance at which the floor reaches the lock level
      out.toLock = Math.max(0, out.trailStops - effHwm);
      out.locked = effHwm >= out.trailStops - EPS;
      out.status = out.locked ? "Locked: the floor is fixed at " + money(lockLevel) + "." :
        "Trailing: the floor stops at " + money(lockLevel) + " once your peak reaches " + money(out.trailStops) + ".";
    }
    out.roomPct = dd > 0 ? out.room / dd : null;
    return out;
  }

  /* 3. DAILY LOSS LOCKOUT ------------------------------------------------- */
  // inp: dll (firm daily loss limit, or your own max), buf (% of dll held back), room (remaining drawdown, 0 = skip), risk (loss per trade), tpd
  function lockout(inp) {
    var dll = num(inp.dll), b = num(inp.buf) / 100, room = num(inp.room), risk = num(inp.risk), tpd = Math.max(1, Math.floor(num(inp.tpd, 1)));
    var out = { dll: dll, risk: risk, tpd: tpd };
    if (!(dll > 0) || !(risk > 0)) { out.invalid = true; return out; }
    var lim = dll, roomBinds = false;
    if (room > 0 && room < dll) { lim = room; roomBinds = true; }
    out.roomBinds = roomBinds;
    out.lockout = lim * (1 - b);                         // personal lockout level ($ loss on the day)
    out.bufferUsd = lim - out.lockout;
    out.lossesFit = fl(out.lockout / risk);              // full losses that fit inside the lockout
    out.lossesToFirm = ce(lim / risk);                   // the loss number that reaches or exceeds the binding limit
    out.worstDay = Math.min(out.lossesFit, tpd) * risk;  // realised loss on a max-loss day under your own rules
    out.tradeCapBinds = tpd < out.lossesFit;
    out.cushion = lim - out.worstDay;
    out.tooBig = out.lossesFit < 1;
    return out;
  }

  /* 4. CONSISTENCY -------------------------------------------------------- */
  // inp: def ('total' best day <= X% of total profit | 'target' best day <= X% of profit target), pct, target, total, best, cap
  function consistency(inp) {
    var x = num(inp.pct) / 100, tg = Math.max(0, num(inp.target)), T = num(inp.total), B = Math.max(0, num(inp.best)), cap = num(inp.cap);
    var out = { def: inp.def, x: x };
    if (!(x > 0 && x <= 1)) { out.invalid = true; return out; }
    if (inp.def === "target") {
      out.maxDay = x * tg;
      out.violated = B > out.maxDay + EPS;
      out.raisedTarget = out.violated ? B / x : null;   // firms that raise the target instead of failing you
      out.minTotal = tg;
      out.required = out.violated ? B / x : tg;
      out.maxToday = out.maxDay;
    } else {
      out.minTotal = B / x;                              // total profit at which today's best day qualifies
      out.required = Math.max(tg, out.minTotal);
      out.maxToday = Math.max(x * tg, B);                // largest day that does not raise the required total
      out.violated = T > 0 ? B > x * T + EPS : false;
    }
    out.remaining = Math.max(0, out.required - T);
    out.fastestDays = out.maxToday > 0 ? ce(out.remaining / out.maxToday) : null;
    if (cap > 0) {
      out.capUsed = Math.min(cap, out.maxToday);
      out.capTooHigh = cap > out.maxToday + EPS;
      out.daysAtCap = out.capUsed > 0 ? ce(out.remaining / out.capUsed) : null;
    }
    return out;
  }

  /* 5. PAYOUT ELIGIBILITY ------------------------------------------------- */
  // inp: start, bal, buffer (balance must stay >= start + buffer), req (requested payout), minReq,
  //      daysNeed, daysHave, pdNeed, pdHave, pct (consistency %, 0 = none), cycle (profit this cycle), best
  function payout(inp) {
    var start = num(inp.start), bal = num(inp.bal), buf = num(inp.buffer), req = num(inp.req), minReq = num(inp.minReq);
    var threshold = start + buf, maxW = Math.max(0, bal - threshold);
    var checks = [];
    function add(ok, label, gap) { checks.push({ ok: ok, label: label, gap: ok ? "" : gap }); }
    var dN = Math.floor(num(inp.daysNeed)), dH = Math.floor(num(inp.daysHave));
    add(dH >= dN, "Trading days: " + dH + " of " + dN, plural(dN - dH, "more trading day") + " needed");
    var pN = Math.floor(num(inp.pdNeed)), pH = Math.floor(num(inp.pdHave));
    add(pH >= pN, "Qualifying profit days: " + pH + " of " + pN, plural(pN - pH, "more qualifying day") + " needed");
    add(bal >= threshold - EPS, "Balance above buffer: " + money(bal) + " vs " + money(threshold), money(threshold - bal) + " more profit needed to reach the buffer");
    if (req > 0) add(req <= maxW + EPS, "Request stays above buffer: " + money(req) + " (max now " + money(maxW) + ")",
      maxW > 0 ? "Lower the request to " + money(maxW) + " or earn " + money(req - maxW) + " more" : "Earn " + money(threshold + req - bal) + " more before requesting " + money(req));
    if (minReq > 0) add(Math.min(req > 0 ? req : maxW, maxW) >= minReq - EPS, "Minimum payout: " + money(minReq),
      "Withdrawable is " + money(maxW) + "; " + money(minReq - maxW) + " more profit needed for the minimum");
    var x = num(inp.pct) / 100, cyc = num(inp.cycle), B = num(inp.best), needCycle = null;
    if (x > 0) {
      needCycle = B / x;
      add(cyc > 0 && B <= x * cyc + EPS, "Consistency: best day " + money(B) + " ≤ " + pct(x, 0) + " of " + money(cyc),
        money(needCycle - cyc) + " more cycle profit needed (best day ÷ " + pct(x, 0) + " = " + money(needCycle) + ")");
    }
    var ready = checks.every(function (c) { return c.ok; });
    return { ready: ready, checks: checks, threshold: threshold, maxW: maxW, needCycle: needCycle, gaps: checks.filter(function (c) { return !c.ok; }).length };
  }

  /* 6. FIRM MATCHER ------------------------------------------------------- */
  // ans: exec ('auto'|'semi'|'manual'), nt8 ('yes'|'no'), dd ('eod'|'static'|'any'), dll ('none'|'any'), budget (max $ per 50K eval, 0 = any),
  //      accts (funded accounts wanted at one firm), copier ('yes'|'no'), multi ('yes'|'no': same bot at other firms too)
  // firm facts: see docs/data/firm_rules.json. Each criterion returns fit 2 / partial 1 / unknown 0 / conflict -1.
  function matchFirms(ans, firms) {
    var res = firms.map(function (f) {
      var crit = [];
      function c(name, score, why) { crit.push({ name: name, score: score, why: why }); }
      // Execution style
      if (ans.exec === "auto") {
        if (f.auto === "allowed") c("Automation", 2, f.auto_note);
        else if (f.auto === "conditional") c("Automation", 1, f.auto_note);
        else if (f.auto === "prohibited") c("Automation", -1, f.auto_note);
        else c("Automation", 0, "Automation policy not verified.");
      } else if (ans.exec === "semi") {
        if (f.semi === "allowed") c("Signals, manual execution", 2, f.semi_note);
        else if (f.auto === "allowed" || f.auto === "conditional") c("Signals, manual execution", 2, "Full automation is allowed, so manual execution of signals is too.");
        else c("Signals, manual execution", 0, f.semi_note || "Manual execution of indicator signals is not addressed on the pages we checked.");
      } else c("Manual trading", 2, "Manual trading is allowed.");
      // NinjaTrader 8
      if (ans.nt8 === "yes") {
        if (f.nt8 === true) c("NinjaTrader 8", 2, f.nt8_note);
        else if (f.nt8 === "limited") c("NinjaTrader 8", -1, f.nt8_note);
        else if (f.nt8 === false) c("NinjaTrader 8", -1, f.nt8_note);
        else c("NinjaTrader 8", 0, "NinjaTrader support not verified.");
      }
      // Drawdown type
      if (ans.dd === "static") {
        if (f.static === true) c("Static drawdown", 2, f.dd_note);
        else if (f.static === "variant") c("Static drawdown", 1, f.dd_note);
        else if (f.static === false) c("Static drawdown", -1, f.dd_note);
        else c("Static drawdown", 0, "Drawdown types not verified.");
      } else if (ans.dd === "eod") {
        if (f.eod === true) c("End-of-day trailing", 2, f.dd_note);
        else if (f.eod === false) c("End-of-day trailing", -1, f.dd_note);
        else c("End-of-day trailing", 0, "Drawdown types not verified.");
      }
      // Daily loss limit
      if (ans.dll === "none") {
        if (f.no_dll === true) c("No hard daily limit", 2, f.dll_note);
        else if (f.no_dll === false) c("No hard daily limit", 1, f.dll_note);
        else c("No hard daily limit", 0, "Daily loss limit not verified.");
      }
      // Budget (list price for a 50K evaluation as shown on the firm's page)
      var budget = num(ans.budget);
      if (budget > 0) {
        if (f.price50 === null || f.price50 === undefined) c("Budget", 0, "50K price not verified on the firm's page.");
        else if (f.price50 <= budget) c("Budget", 2, "50K list price " + money(f.price50) + (f.price_note ? " " + f.price_note : "") + ".");
        else c("Budget", 1, "50K list price " + money(f.price50) + (f.price_note ? " " + f.price_note : "") + ", above your budget. Promotions change often.");
      }
      // Multiple accounts
      var want = Math.floor(num(ans.accts, 1));
      if (want > 1) {
        if (f.max_funded === null || f.max_funded === undefined) c("Accounts", 0, "Account limits not verified.");
        else if (f.max_funded >= want) c("Accounts", 2, "Up to " + f.max_funded + " funded accounts. " + (f.max_note || ""));
        else c("Accounts", -1, "Only " + f.max_funded + " funded accounts allowed. " + (f.max_note || ""));
      }
      if (ans.copier === "yes" && want > 1) {
        if (f.copier === true) c("Trade copier", 2, f.copier_note);
        else if (f.copier === "conditional") c("Trade copier", 1, f.copier_note);
        else c("Trade copier", 0, f.copier_note || "Own-account copying not verified.");
      }
      if (ans.multi === "yes" && ans.exec === "auto") {
        if (f.multi_firm_bot === false) c("Same bot at other firms", -1, f.multi_note);
        else c("Same bot at other firms", 1, "Not addressed on the pages we checked. Ask the firm before running one bot at several firms.");
      }
      var conflicts = crit.filter(function (x) { return x.score < 0; }).length;
      var unknown = crit.filter(function (x) { return x.score === 0; }).length;
      var score = crit.reduce(function (s, x) { return s + Math.max(0, x.score); }, 0);
      var max = crit.length * 2;
      return { id: f.id, name: f.name, firm: f, crit: crit, conflicts: conflicts, unknown: unknown, score: score, max: max,
        fit: max > 0 ? score / max : 1, verdict: conflicts > 0 ? "Not a fit" : (unknown > 0 ? "Possible fit, verify" : (score === max ? "Strong fit" : "Fit with conditions")) };
    });
    res.sort(function (a, b) {
      if (a.conflicts !== b.conflicts) return a.conflicts - b.conflicts;
      if (Math.abs(a.fit - b.fit) > EPS) return b.fit - a.fit;
      if (a.unknown !== b.unknown) return a.unknown - b.unknown;
      return a.name < b.name ? -1 : 1;
    });
    return res;
  }

  /* 7. ACCOUNT STACKING --------------------------------------------------- */
  // rows: [{firm, stage ('eval'|'funded'), ins, n (accounts), qty (contracts each), stop (daily stop $ per account), dir ('long'|'short'|'strategy')}]
  // caps: {firmId: {name, max_eval, max_funded}}; budget: personal max daily portfolio loss (0 = none)
  function stack(rows, caps, budget) {
    var total = 0, und = {}, perFirm = {}, warnings = [], hedges = [];
    rows.forEach(function (r) {
      var n = Math.max(0, Math.floor(num(r.n))), q = Math.max(0, num(r.qty)), stop = Math.max(0, num(r.stop));
      var spec = SPECS[r.ins] || SPECS.MNQ;
      var dayRisk = n * stop;
      total += dayRisk;
      var u = und[spec.und] || (und[spec.und] = { und: spec.und, name: UNDERLYING[spec.und], dpp: 0, accounts: 0, risk: 0, syms: {}, dirs: {} });
      u.dpp += n * q * spec.pv;                      // $ per 1-point move of the underlying across all accounts
      u.accounts += n; u.risk += dayRisk; u.syms[r.ins] = 1;
      if (n > 0 && (r.dir === "long" || r.dir === "short")) u.dirs[r.dir] = 1;
      var k = r.firm + "|" + r.stage;
      perFirm[k] = (perFirm[k] || 0) + n;
    });
    var groups = Object.keys(und).map(function (k) { return und[k]; });
    groups.forEach(function (u) {
      u.microEq = u.dpp / SPECS[PAIRS[u.und][1]].pv; // exposure in micro contracts
      if (Object.keys(u.syms).length > 1) warnings.push(Object.keys(u.syms).join(" and ") + " are the same underlying (" + u.name + "). Treat them as one position: " + money(u.dpp) + " per point combined.");
      else if (u.accounts > 1) warnings.push(plural(u.accounts, "account") + " on " + u.name + " move together. If the strategy is copied, a bad day hits all of them at once.");
      if (u.dirs.long && u.dirs.short) hedges.push("Long and short " + u.name + " at the same time across accounts is cross-account hedging. It is prohibited at every firm we researched and can void payouts or close accounts.");
    });
    var eqGroups = groups.filter(function (u) { return EQUITY[u.und] && u.accounts > 0; });
    if (eqGroups.length > 1) warnings.push("Nasdaq-100, S&P 500 and Dow futures usually move in the same direction intraday. Different symbols do not mean diversified risk.");
    var firmRows = Object.keys(perFirm).map(function (k) {
      var p = k.split("|"), cap = caps[p[0]] || null, max = cap ? (p[1] === "funded" ? cap.max_funded : cap.max_eval) : null;
      return { firm: p[0], name: cap ? cap.name : p[0], stage: p[1], count: perFirm[k], max: max, over: max !== null && max !== undefined && perFirm[k] > max };
    });
    firmRows.forEach(function (f) { if (f.over) warnings.push(f.name + ": " + f.count + " " + f.stage + " accounts exceeds the published limit of " + f.max + "."); });
    var out = { total: total, groups: groups, firms: firmRows, warnings: warnings, hedges: hedges };
    if (num(budget) > 0) { out.budget = num(budget); out.used = total / num(budget); if (total > num(budget) + EPS) warnings.unshift("Total daily risk " + money(total) + " is above your portfolio limit of " + money(num(budget)) + "."); }
    return out;
  }

  /* VIEWS: turn results into rows for the page and the Copy button ------- */
  var views = {
    pos: function (v) {
      var o = posSize(v), rows = [], warn = [];
      if (o.invalid) return { rows: [["Contracts", "—", 1]], warn: ["Enter a risk amount and a stop greater than zero."] };
      rows.push(["Contracts", o.contracts + " " + v.ins, 1]);
      rows.push(["Risk if stopped", money(o.risk)]);
      rows.push(["Risk budget", money(o.budget)]);
      rows.push(["Loss per contract", money(o.per)]);
      rows.push(["Stop", r2(o.stopPts) + " pts / " + r2(o.stopTicks) + " ticks"]);
      if (o.pctRoom !== null) rows.push(["Share of drawdown", pct(o.pctRoom)]);
      if (o.contracts < 1) warn.push("One " + v.ins + " costs " + money(o.per) + " at this stop, more than your " + money(o.budget) + " budget. The answer is zero, not one.");
      if (o.capped) warn.push("Capped by your contract limit.");
      if (o.pctRoom > 0.25) warn.push("This risks over 25% of your drawdown on one trade: four losses in a row would end most accounts.");
      var html = "", text = [];
      if (o.accts > 1 && o.contracts > 0) {
        rows.push(["Accounts copying it", String(o.accts)]);
        rows.push(["Contracts in total", o.fleetContracts + " " + v.ins]);
        rows.push(["Loss on all accounts if stopped", money(o.fleetRisk)]);
        var m = "One signal copied to " + o.accts + " accounts is one position split " + o.accts + " ways: when the stop hits, every account takes " + money(o.risk) + " at once.";
        html = '<p class="tq-note">' + m + ' Copier rules and account caps differ by firm. Check yours in the <a href="prop-firm-matcher.html">Prop Firm Matcher</a> (dated, firm-sourced), then size the whole fleet in the <a href="account-stacking-planner.html">Account Stacking Planner</a>.</p>';
        text.push("", m, "Copier rules and account caps differ by firm: check yours before you copy.");
      }
      return { rows: rows, warn: warn, note: o.mix.advice, html: html, text: text, out: o };
    },
    dd: function (v) {
      var o = trailFloor(v), rows = [], warn = [];
      rows.push(["Floor (max-loss line)", money(o.floor), 1]);
      rows.push(["Room left", money(o.room), 1]);
      if (o.roomPct !== null) rows.push(["Room vs full drawdown", pct(o.roomPct)]);
      if (o.nextFloor !== undefined) rows.push(["Floor after today's close", money(o.nextFloor)]);
      if (o.trailStops) rows.push([o.locked ? "Trail stopped at peak" : "Trail stops at peak", money(o.trailStops)]);
      if (o.trailStops && !o.locked) rows.push(["Profit to lock", money(o.toLock)]);
      if (o.breached) warn.push("Your balance is at or below the floor. On most firms this account has failed.");
      else if (o.roomPct !== null && o.roomPct < 0.35) warn.push("Less than 35% of your drawdown is left. Size from the room left, not the account size.");
      if (v.type === "intraday") warn.push("Intraday trailing can include open profit: a winner that gives back gains still raises the floor.");
      return { rows: rows, warn: warn, note: o.status, out: o };
    },
    lock: function (v) {
      var o = lockout(v), rows = [], warn = [];
      if (o.invalid) return { rows: [["Personal lockout", "—", 1]], warn: ["Enter a daily limit and a loss per trade greater than zero."] };
      rows.push(["Personal lockout", money(-o.lockout), 1]);
      rows.push(["Full losses before lockout", String(o.lossesFit), 1]);
      rows.push(["Loss that hits the " + (o.roomBinds ? "drawdown" : "firm limit"), "#" + o.lossesToFirm]);
      rows.push(["Worst day under your rules", money(-o.worstDay)]);
      rows.push(["Cushion left for slippage", money(o.cushion)]);
      if (o.tooBig) warn.push("One full loss (" + money(o.risk) + ") is bigger than your lockout. Cut size before you trade.");
      if (o.roomBinds) warn.push("Your remaining drawdown is smaller than the daily limit, so the drawdown is the real daily limit.");
      if (!o.tooBig && o.lossesFit >= o.lossesToFirm) warn.push("Your last allowed loss reaches the limit itself. Add a buffer so a bad fill cannot breach it.");
      if (o.tradeCapBinds) warn.push("Your trade cap of " + o.tpd + " ends the day before the lockout can.");
      return { rows: rows, warn: warn, note: "Stop trading for the day after " + plural(o.lossesFit, "full loss") + (o.lossesFit ? " (" + money(o.lossesFit * o.risk) + ")" : "") + ", or at " + money(-o.lockout) + ", whichever comes first.", out: o };
    },
    cons: function (v) {
      var o = consistency(v), rows = [], warn = [];
      if (o.invalid) return { rows: [["Minimum total needed", "—", 1]], warn: ["Enter a consistency percentage between 1 and 100."] };
      rows.push([v.def === "target" ? "Total needed" : "Minimum total needed", money(o.required), 1]);
      rows.push(["Still to earn", money(o.remaining), 1]);
      rows.push(["Max profit today", money(o.maxToday)]);
      if (o.fastestDays !== null) rows.push(["Fewest days possible", String(o.fastestDays)]);
      if (o.daysAtCap !== undefined) rows.push(["Days at your daily cap", o.daysAtCap === null ? "—" : String(o.daysAtCap)]);
      if (v.def === "target" && o.violated) warn.push("Your best day is above " + pct(o.x, 0) + " of the target. Some firms raise the target to " + money(o.raisedTarget) + "; others fail or delay you. Check your firm's wording.");
      if (v.def === "total" && o.minTotal > num(v.target) && num(v.target) > 0) warn.push("Your best day pushes the finish line past the target to " + money(o.minTotal) + ".");
      if (o.capTooHigh) warn.push("Your daily cap is above the max allowed today; the days figure uses " + money(o.capUsed) + ".");
      return { rows: rows, warn: warn, note: v.def === "target" ? "Rule: best day ≤ " + pct(o.x, 0) + " of the profit target." : "Rule: best day ≤ " + pct(o.x, 0) + " of total profit.", out: o };
    },
    pay: function (v) {
      var o = payout(v);
      return { rows: [["Status", o.ready ? "Ready" : "Not ready", 1], ["Max withdrawable now", money(o.maxW)], ["Gaps to close", String(o.gaps)]],
        warn: [], checks: o.checks, note: o.ready ? "Every check you entered passes. Confirm on your firm's dashboard before requesting." : "Close the gaps marked below, then re-check.", out: o };
    }
  };

  var api = { SPECS: SPECS, PAIRS: PAIRS, UNDERLYING: UNDERLYING, posSize: posSize, trailFloor: trailFloor, lockout: lockout,
    consistency: consistency, payout: payout, matchFirms: matchFirms, stack: stack, views: views, money: money, pct: pct, num: num };
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.TQTools = api;
})(this);
