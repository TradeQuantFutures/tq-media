/* Performance Lab: in-browser property checks of the Morning Plan engine (tqPlan). Software test, not a trading result. */
function tqLabCheck(n, seed) {
  var s0 = seed || 20261202, r = function () { s0 = s0 + 0x6D2B79F5 | 0; var t = Math.imul(s0 ^ s0 >>> 15, 1 | s0); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  var ri = function (a, b) { return a + Math.floor(r() * (b - a + 1)); };
  var ins = ['MNQ', 'MES', 'MYM', 'MGC', 'NQ', 'ES'], ddt = ['eod', 'intraday', 'static'];
  var res = { n: 0, pass: 0, fail: 0, first: null, counts: { TRADE: 0, REDUCE: 0, LOCK: 0 } };
  function fail(msg, a, s) { res.fail++; if (!res.first) res.first = msg + ' ' + JSON.stringify({ a: a, s: s }); }
  for (var i = 0; i < n; i++) {
    var start = [25000, 50000, 100000, 150000][ri(0, 3)], dd = ri(5, 60) * 100;
    var a = { phase: r() < .5 ? 'eval' : 'funded', start: start, dd: dd, ddt: ddt[ri(0, 2)], dl: r() < .5 ? 0 : ri(3, 30) * 100, tg: ri(10, 90) * 100, cr: r() < .5 ? 0 : ri(20, 50), lock: r() < .6, lockAt: '',
      balance: start - dd + ri(0, dd * 2), peak: 0, pnlToday: r() < .4 ? -ri(0, 1500) : ri(0, 800), maxMinis: ri(0, 15), maxMicros: ri(0, 150) };
    a.peak = a.balance + (r() < .5 ? 0 : ri(0, dd));
    var s = { instrument: ins[ri(0, 5)], stopTicks: ri(4, 200), tradesPerDay: ri(1, 5), dailyPct: ri(5, 100), buffer: ri(0, 500), commission: ri(0, 50) / 10, slippage: ri(0, 4), userMax: r() < .3 ? ri(1, 20) : 0 };
    var p = tqPlan(a, s), ok = true; res.n++; res.counts[p.status]++;
    if (!(p.qty >= 0 && p.qty === Math.floor(p.qty))) { ok = false; fail('qty not a non-negative integer', a, s); }
    if (p.status === 'LOCK' && p.qty !== 0) { ok = false; fail('LOCK with contracts', a, s); }
    if (p.status !== 'LOCK' && p.qty < 1) { ok = false; fail('trade status with zero size', a, s); }
    if (p.qty > 0 && p.qty * p.perContract > p.riskPerTrade + 1e-9) { ok = false; fail('risk above per-trade allowance', a, s); }
    if (p.status === 'REDUCE' && p.qty !== Math.floor(p.fullQty / 2)) { ok = false; fail('REDUCE is not half size', a, s); }
    if (p.status === 'TRADE' && p.qty !== p.fullQty) { ok = false; fail('TRADE below full size', a, s); }
    var worse = {}; for (var k in a) worse[k] = a[k]; worse.pnlToday = a.pnlToday - ri(1, 500);
    if (tqPlan(worse, s).qty > p.qty) { ok = false; fail('a further loss increased size', a, s); }
    var wide = {}; for (var k2 in s) wide[k2] = s[k2]; wide.stopTicks = s.stopTicks + ri(1, 40);
    if (tqPlan(a, wide).qty > p.qty) { ok = false; fail('a wider stop increased size', a, s); }
    if (ok) res.pass++;
  }
  return res;
}
if (typeof module !== 'undefined') module.exports = { tqLabCheck: tqLabCheck };
