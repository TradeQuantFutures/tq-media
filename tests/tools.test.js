// Validates the Trading Calculators math (docs/assets/tools.js) against hand-checked cases.
// Every expected number below was worked out by hand from the formulas shown on each tool page.
// Run: node tests/tools.test.js
const assert = require('assert');
const fs = require('fs');
const T = require('../docs/assets/tools.js');
const RULES = JSON.parse(fs.readFileSync(__dirname + '/../docs/data/firm_rules.json', 'utf8')).firms;
let n = 0;
const near = (a, b, msg) => { assert.ok(Math.abs(a - b) < 1e-6, `${msg}: got ${a}, expected ${b}`); n++; };
const eq = (a, b, msg) => { assert.deepStrictEqual(a, b, msg); n++; };
const count = {};
const tc = (tool, name, fn) => { fn(); count[tool] = (count[tool] || 0) + 1; };

// ---- 1. Position size ------------------------------------------------------------
tc('pos', 'MNQ $250, 20 pt, 1 tick slip, $1.50 fees', () => {
  // per = 20*2 + 1*0.25*2 + 1.50 = 42 ; floor(250/42) = 5 ; risk = 210 ; one NQ = 400+5+5 = 410 > 250
  const o = T.posSize({ ins: 'MNQ', mode: 'usd', risk: 250, room: 2000, stop: 20, unit: 'pts', slip: 1, feeMicro: 1.5, feeMini: 5, cap: 0 });
  near(o.per, 42, 'per'); eq(o.contracts, 5, 'contracts'); near(o.risk, 210, 'risk'); near(o.pctRoom, 0.105, 'pct room');
  eq(o.mix.nMini, 0, 'no NQ fits'); eq(o.mix.allMicro, 5, 'all micro'); assert.ok(/^Use MNQ/.test(o.mix.advice));
});
tc('pos', 'NQ 25% of $2,000, 40 ticks, 2 ticks slip', () => {
  // budget 500 ; stop 10 pts ; per = 200 + 2*0.25*20 + 5 = 215 ; 2 NQ = 430
  // mix: 2 NQ, rest 70 / MNQ per (20 + 1 + 1.5 = 22.5) = 3 MNQ -> 23 micro-eq, risk 497.5 ; all micro floor(500/22.5) = 22
  const o = T.posSize({ ins: 'NQ', mode: 'pct', risk: 25, room: 2000, stop: 40, unit: 'ticks', slip: 2, feeMicro: 1.5, feeMini: 5, cap: 0 });
  near(o.budget, 500, 'budget'); near(o.stopPts, 10, 'stop pts'); near(o.per, 215, 'per'); eq(o.contracts, 2, 'contracts'); near(o.risk, 430, 'risk');
  near(o.mix.perMicro, 22.5, 'per micro'); eq(o.mix.nMini, 2, 'mix minis'); eq(o.mix.nMicro, 3, 'mix micros'); eq(o.mix.mixEquiv, 23, 'equiv');
  near(o.mix.mixRisk, 497.5, 'mix risk'); eq(o.mix.allMicro, 22, 'all micro');
});
tc('pos', 'CL $1,000, 0.20 pt stop, cap 3', () => {
  // per = 0.20*1000 + 2*0.01*1000 + 5 = 225 ; floor(1000/225) = 4 -> capped to 3 ; risk 675
  const o = T.posSize({ ins: 'CL', mode: 'usd', risk: 1000, room: 0, stop: 0.2, unit: 'pts', slip: 2, feeMicro: 1.5, feeMini: 5, cap: 3 });
  near(o.per, 225, 'per'); eq(o.contracts, 3, 'capped'); eq(o.capped, true, 'flag'); near(o.risk, 675, 'risk'); eq(o.pctRoom, null, 'no room');
});
tc('pos', 'GC 50 ticks, $400: zero minis, 7 MGC', () => {
  // GC per = 5.0*100 + 5 = 505 > 400 -> 0 ; MGC per = 5.0*10 + 1.5 = 51.5 -> floor(400/51.5) = 7
  const o = T.posSize({ ins: 'GC', mode: 'usd', risk: 400, room: 2000, stop: 50, unit: 'ticks', slip: 0, feeMicro: 1.5, feeMini: 5, cap: 0 });
  near(o.stopPts, 5, 'stop'); eq(o.contracts, 0, 'zero, not one'); eq(o.mix.allMicro, 7, 'MGC');
  const v = T.views.pos({ ins: 'GC', mode: 'usd', risk: 400, room: 2000, stop: 50, unit: 'ticks', slip: 0, feeMicro: 1.5, feeMini: 5, cap: 0 });
  assert.ok(v.warn.some(w => /zero, not one/.test(w)), 'zero warning');
});
tc('pos', 'YM 30 pt $1,000 and 10 MNQ vs 1 NQ', () => {
  // YM per = 30*5 + 1*1*5 + 5 = 160 ; floor(1000/160) = 6 ; risk 960
  const o = T.posSize({ ins: 'YM', mode: 'usd', risk: 1000, room: 0, stop: 30, unit: 'pts', slip: 1, feeMicro: 1.5, feeMini: 5, cap: 0 });
  near(o.per, 160, 'per'); eq(o.contracts, 6, 'contracts'); near(o.risk, 960, 'risk');
  // MNQ, $830 budget, 20 pt, no slip, fees 1.5 / 5: NQ per 405 -> 2 NQ (810), rest 20 < 41.5 -> 0 MNQ; all micro floor(830/41.5)=20
  const m = T.posSize({ ins: 'MNQ', mode: 'usd', risk: 830, room: 0, stop: 20, unit: 'pts', slip: 0, feeMicro: 1.5, feeMini: 5, cap: 0 });
  eq(m.mix.nMini, 2, 'minis'); eq(m.mix.nMicro, 0, 'micros'); eq(m.mix.allMicro, 20, 'all micros'); assert.ok(/^Use 2 NQ\./.test(m.mix.advice), m.mix.advice);
});

// ---- 2. Trailing floor -------------------------------------------------------------
tc('dd', 'EOD, lock at start + $100', () => {
  // floor = max(48000, min(51200-2000, 50100)) = 49200 ; room 1600 ; trail stops at 50100+2000 = 52100 ; 900 to lock
  const o = T.trailFloor({ type: 'eod', start: 50000, dd: 2000, hwm: 51200, bal: 50800, lock: 'yes', lockOff: 100 });
  near(o.floor, 49200, 'floor'); near(o.room, 1600, 'room'); near(o.trailStops, 52100, 'stops'); near(o.toLock, 900, 'to lock');
  near(o.nextFloor, 49200, 'next floor (close below peak)'); eq(o.locked, false, 'not locked');
});
tc('dd', 'Intraday uses the live peak', () => {
  // live 51000 > hwm 50500 -> peak 51000 ; floor = min(48500, 50000) = 48500 ; room 2500 ; stops at 52500
  const o = T.trailFloor({ type: 'intraday', start: 50000, dd: 2500, hwm: 50500, bal: 51000, lock: 'yes', lockOff: 0 });
  near(o.floor, 48500, 'floor'); near(o.room, 2500, 'room'); near(o.trailStops, 52500, 'stops'); near(o.toLock, 1500, 'to lock');
});
tc('dd', 'Static never moves', () => {
  const o = T.trailFloor({ type: 'static', start: 50000, dd: 2000, hwm: 53000, bal: 52500, lock: 'yes', lockOff: 0 });
  near(o.floor, 48000, 'floor'); near(o.room, 4500, 'room'); eq(o.trailStops, null, 'no trail');
});
tc('dd', 'Locked at start', () => {
  // min(52500-2000, 50000) = 50000 ; room 1000
  const o = T.trailFloor({ type: 'eod', start: 50000, dd: 2000, hwm: 52500, bal: 51000, lock: 'yes', lockOff: 0 });
  near(o.floor, 50000, 'floor'); near(o.room, 1000, 'room'); eq(o.locked, true, 'locked');
});
tc('dd', 'No lock, next close and breach', () => {
  const a = T.trailFloor({ type: 'eod', start: 50000, dd: 2000, hwm: 55000, bal: 54000, lock: 'no', lockOff: 0 });
  near(a.floor, 53000, 'no-lock floor'); near(a.room, 1000, 'room');
  const b = T.trailFloor({ type: 'eod', start: 50000, dd: 2000, hwm: 51000, bal: 51500, lock: 'no', lockOff: 0 });
  near(b.floor, 49000, 'floor uses closed peak'); near(b.nextFloor, 49500, 'tomorrow if closed at 51500'); near(b.room, 2500, 'room');
  const c = T.trailFloor({ type: 'eod', start: 50000, dd: 2000, hwm: 51000, bal: 48900, lock: 'yes', lockOff: 0 });
  eq(c.breached, true, 'breached'); near(c.room, -100, 'negative room');
});

// ---- 3. Daily lockout ---------------------------------------------------------------
tc('lock', '$1,000 DLL, 20% buffer, $170 loss, 3 trades', () => {
  // lockout 800 ; floor(800/170)=4 ; ceil(1000/170)=6 ; worst = min(4,3)*170 = 510 ; cushion 490
  const o = T.lockout({ dll: 1000, buf: 20, room: 0, risk: 170, tpd: 3 });
  near(o.lockout, 800, 'lockout'); eq(o.lossesFit, 4, 'fit'); eq(o.lossesToFirm, 6, 'firm'); near(o.worstDay, 510, 'worst'); near(o.cushion, 490, 'cushion'); eq(o.tradeCapBinds, true, 'cap binds');
});
tc('lock', 'Same, 5 trades', () => {
  const o = T.lockout({ dll: 1000, buf: 20, room: 0, risk: 170, tpd: 5 });
  near(o.worstDay, 680, 'worst'); near(o.cushion, 320, 'cushion'); eq(o.tradeCapBinds, false, 'cap does not bind');
});
tc('lock', 'Remaining drawdown binds', () => {
  // lim 700 ; lockout 630 ; floor(630/150)=4 ; ceil(700/150)=5 ; worst 600 ; cushion 100
  const o = T.lockout({ dll: 1000, buf: 10, room: 700, risk: 150, tpd: 10 });
  eq(o.roomBinds, true, 'room binds'); near(o.lockout, 630, 'lockout'); eq(o.lossesFit, 4, 'fit'); eq(o.lossesToFirm, 5, 'firm'); near(o.worstDay, 600, 'worst'); near(o.cushion, 100, 'cushion');
});
tc('lock', 'Too big and zero buffer', () => {
  const a = T.lockout({ dll: 500, buf: 50, room: 0, risk: 300, tpd: 3 });
  near(a.lockout, 250, 'lockout'); eq(a.lossesFit, 0, 'none fit'); eq(a.tooBig, true, 'too big');
  const b = T.lockout({ dll: 1000, buf: 0, room: 0, risk: 250, tpd: 9 });
  eq(b.lossesFit, 4, 'fit exact'); eq(b.lossesToFirm, 4, 'hits limit on 4th');
  assert.ok(T.views.lock({ dll: 1000, buf: 0, room: 0, risk: 250, tpd: 9 }).warn.some(w => /Add a buffer/.test(w)), 'zero-buffer warning');
});

// ---- 4. Consistency -------------------------------------------------------------------
tc('cons', '40% of total, target 3,000', () => {
  // minTotal 900/0.4 = 2250 ; required 3000 ; remaining 1200 ; maxToday max(1200, 900) = 1200 ; ceil(1200/500)=3
  const o = T.consistency({ def: 'total', pct: 40, target: 3000, total: 1800, best: 900, cap: 500 });
  near(o.minTotal, 2250, 'min total'); near(o.required, 3000, 'required'); near(o.remaining, 1200, 'remaining'); near(o.maxToday, 1200, 'max today');
  eq(o.daysAtCap, 3, 'days'); eq(o.fastestDays, 1, 'fastest');
});
tc('cons', '50% of total, best day moves the finish line', () => {
  // minTotal 1700/0.5 = 3400 ; remaining 800 ; maxToday max(1500,1700)=1700 ; ceil(800/600)=2
  const o = T.consistency({ def: 'total', pct: 50, target: 3000, total: 2600, best: 1700, cap: 600 });
  near(o.required, 3400, 'required'); near(o.remaining, 800, 'remaining'); near(o.maxToday, 1700, 'max today'); eq(o.daysAtCap, 2, 'days');
});
tc('cons', '55% of target', () => {
  // cap 1650 ; remaining 2000 ; ceil(2000/700)=3 ; fastest ceil(2000/1650)=2
  const o = T.consistency({ def: 'target', pct: 55, target: 3000, total: 1000, best: 1500, cap: 700 });
  near(o.maxToday, 1650, 'max day'); eq(o.violated, false, 'ok'); near(o.remaining, 2000, 'remaining'); eq(o.daysAtCap, 3, 'days'); eq(o.fastestDays, 2, 'fastest');
  const v = T.consistency({ def: 'target', pct: 55, target: 3000, total: 1000, best: 1800, cap: 700 });
  eq(v.violated, true, 'violated'); near(v.raisedTarget, 1800 / 0.55, 'raised target 3272.73');
});
tc('cons', 'Cap above max, and no target (funded)', () => {
  const a = T.consistency({ def: 'total', pct: 40, target: 3000, total: 0, best: 0, cap: 1500 });
  near(a.maxToday, 1200, 'max'); eq(a.capTooHigh, true, 'cap too high'); eq(a.daysAtCap, 3, 'uses 1200/day');
  const b = T.consistency({ def: 'total', pct: 50, target: 0, total: 1000, best: 800, cap: 0 });
  near(b.required, 1600, 'required'); near(b.remaining, 600, 'remaining'); near(b.maxToday, 800, 'max today'); eq(b.violated, true, '800 > 50% of 1000');
});

// ---- 5. Payout ----------------------------------------------------------------------------
const PAY = { start: 50000, bal: 52600, buffer: 2100, req: 500, minReq: 500, daysNeed: 5, daysHave: 6, pdNeed: 5, pdHave: 4, pct: 50, cycle: 2600, best: 1100 };
tc('pay', 'Example: one profit day short', () => {
  const o = T.payout(PAY);
  eq(o.ready, false, 'not ready'); eq(o.gaps, 1, 'one gap'); near(o.maxW, 500, 'withdrawable 52600-52100'); near(o.needCycle, 2200, 'cycle needed');
  assert.ok(/1 more qualifying day needed/.test(o.checks.find(c => !c.ok).gap));
});
tc('pay', 'All conditions met', () => {
  const o = T.payout(Object.assign({}, PAY, { pdHave: 5 }));
  eq(o.ready, true, 'ready'); eq(o.gaps, 0, 'no gaps');
});
tc('pay', 'Request above buffer room and below minimum', () => {
  // maxW = 52300-52100 = 200 -> request 500 fails ("earn $300 more"), minimum 500 fails
  const o = T.payout(Object.assign({}, PAY, { pdHave: 5, bal: 52300 }));
  near(o.maxW, 200, 'withdrawable'); eq(o.gaps, 2, 'two gaps'); assert.ok(o.checks.some(c => /earn \$300 more/.test(c.gap)));
});
tc('pay', 'Consistency and buffer gaps', () => {
  const a = T.payout(Object.assign({}, PAY, { pdHave: 5, best: 1500 }));
  eq(a.ready, false, 'consistency fails'); near(a.needCycle, 3000, 'need 3000'); assert.ok(a.checks.some(c => /^\$400 more cycle profit/.test(c.gap)));
  const b = T.payout(Object.assign({}, PAY, { pdHave: 5, bal: 52000 }));
  near(b.maxW, 0, 'nothing withdrawable'); assert.ok(b.checks.some(c => /\$100 more profit needed to reach the buffer/.test(c.gap)));
  assert.ok(b.checks.some(c => /Earn \$600 more before requesting \$500/.test(c.gap)));
});

// ---- 6. Matcher -------------------------------------------------------------------------------
const order = r => r.map(x => x.firm.id);
tc('match', 'Automated + NT8 + copier, 3 accounts', () => {
  const r = T.matchFirms({ exec: 'auto', nt8: 'yes', dd: 'eod', dll: 'any', budget: 0, accts: 3, copier: 'yes', multi: 'no' }, RULES);
  eq(order(r).slice(0, 2), ['lucid', 'mff'], 'only Lucid and MFF fit, tie broken by name');
  r.slice(0, 2).forEach(x => { eq(x.conflicts, 0, 'no conflict'); near(x.fit, 1, 'full fit'); eq(x.verdict, 'Strong fit', 'verdict'); });
  r.slice(2).forEach(x => assert.ok(x.conflicts > 0, x.name + ' should conflict'));
  eq(r.find(x => x.firm.id === 'tradeify').crit.find(c => c.name === 'NinjaTrader 8').score, -1, 'Tradeify NT8 limited = conflict');
});
tc('match', 'Manual, static drawdown required', () => {
  // Topstep: manual 2 + static variant 1 = 3/4 ; Apex: manual 2 + unknown 0 = 2/4 ; others conflict
  const r = T.matchFirms({ exec: 'manual', nt8: 'no', dd: 'static', dll: 'any', budget: 0, accts: 1, copier: 'yes', multi: 'no' }, RULES);
  eq(order(r).slice(0, 2), ['topstep', 'apex'], 'order'); near(r[0].fit, 0.75, 'topstep fit'); near(r[1].fit, 0.5, 'apex fit');
  eq(r[1].verdict, 'Possible fit, verify', 'apex verdict'); eq(r.filter(x => x.conflicts).length, 5, 'five conflicts');
});
tc('match', 'Same bot at several firms', () => {
  // auto 2 + multi 1 = 0.75 for Lucid, MFF, Topstep ; Tradeify conflicts on multi-firm bot use
  const r = T.matchFirms({ exec: 'auto', nt8: 'no', dd: 'any', dll: 'any', budget: 0, accts: 1, copier: 'no', multi: 'yes' }, RULES);
  eq(order(r).slice(0, 3), ['lucid', 'mff', 'topstep'], 'order'); r.slice(0, 3).forEach(x => near(x.fit, 0.75, 'fit'));
  const td = r.find(x => x.firm.id === 'tradeify');
  eq(td.crit.find(c => c.name === 'Automation').score, 1, 'Tradeify automation is conditional (partial)'); eq(td.conflicts, 1, 'one conflict: multi-firm bot use');
});
tc('match', 'Budget is partial, never a conflict', () => {
  const r = T.matchFirms({ exec: 'semi', nt8: 'no', dd: 'any', dll: 'none', budget: 100, accts: 1, copier: 'no', multi: 'no' }, RULES);
  const alpha = r.find(x => x.firm.id === 'alpha'), top = r.find(x => x.firm.id === 'topstep');
  eq(alpha.crit.find(c => c.name === 'Budget').score, 1, '129 > 100 partial'); eq(top.crit.find(c => c.name === 'Budget').score, 2, '49 <= 100');
  eq(alpha.conflicts, 0, 'no conflicts on semi');
});

// ---- 7. Stacking -------------------------------------------------------------------------------
const CAPS = {}; RULES.forEach(f => { CAPS[f.id] = { name: f.name, max_funded: f.max_funded, max_eval: f.max_eval }; });
tc('pos', 'Copied to 5 accounts; missing or bad count = 1 account', () => {
  // 5 MNQ x $42 = $210 per account ; x5 accounts = 25 MNQ, $1,050 ; no accts field (old shared links) = 1
  const base = { ins: 'MNQ', mode: 'usd', risk: 250, room: 2000, stop: 20, unit: 'pts', slip: 1, feeMicro: 1.5, feeMini: 5, cap: 0 };
  const o = T.posSize(Object.assign({}, base, { accts: 5 }));
  eq(o.accts, 5, 'accts'); eq(o.fleetContracts, 25, 'fleet contracts'); near(o.fleetRisk, 1050, 'fleet risk');
  const v = T.views.pos(Object.assign({}, base, { accts: 5 }));
  assert.ok(v.rows.some(r => r[0] === 'Loss on all accounts if stopped' && r[1] === '$1,050')); n++;
  assert.ok(/prop-firm-matcher\.html/.test(v.html) && /account-stacking-planner\.html/.test(v.html)); n++;
  eq(T.posSize(base).accts, 1, 'missing = 1'); eq(T.posSize(Object.assign({}, base, { accts: 0 })).accts, 1, '0 = 1');
  eq(T.views.pos(base).html, '', 'single account shows no copy note');
  // NQ 3 contracts, 20-tick stop, no fees/slip: $300 per account, $1,500 across 5 (Intel 2026-12-04 brief)
  const q = T.posSize({ ins: 'NQ', mode: 'usd', risk: 300, room: 2000, stop: 20, unit: 'ticks', slip: 0, feeMicro: 0, feeMini: 0, cap: 0, accts: 5 });
  eq(q.contracts, 3, 'NQ 3'); near(q.risk, 300, 'NQ risk'); near(q.fleetRisk, 1500, 'NQ fleet');
});

tc('stack', 'Default example', () => {
  const o = T.stack([
    { firm: 'mff', stage: 'funded', ins: 'MNQ', n: 3, qty: 4, stop: 500, dir: 'strategy' },
    { firm: 'lucid', stage: 'eval', ins: 'NQ', n: 2, qty: 1, stop: 600, dir: 'strategy' },
    { firm: 'lucid', stage: 'funded', ins: 'MES', n: 1, qty: 4, stop: 400, dir: 'strategy' }], CAPS, 3000);
  // total 1500 + 1200 + 400 = 3100 ; Nasdaq $/pt 3*4*2 + 2*1*20 = 64 -> 32 MNQ ; ES 4*5 = 20 -> 4 MES
  near(o.total, 3100, 'total'); const nq = o.groups.find(g => g.und === 'NQ'), es = o.groups.find(g => g.und === 'ES');
  near(nq.dpp, 64, 'NQ $/pt'); near(nq.microEq, 32, 'NQ micro-eq'); near(nq.risk, 2700, 'NQ risk'); near(es.microEq, 4, 'ES micro-eq');
  assert.ok(o.warnings.some(w => /MNQ and NQ are the same underlying/.test(w)), 'same-underlying warning');
  assert.ok(o.warnings.some(w => /usually move in the same direction/.test(w)), 'index correlation');
  assert.ok(/above your portfolio limit/.test(o.warnings[0]), 'budget warning first'); near(o.used, 3100 / 3000, 'used');
  eq(o.hedges.length, 0, 'no hedge'); eq(o.firms.filter(f => f.over).length, 0, 'within limits');
});
tc('stack', 'Opposite directions = hedging flag', () => {
  const o = T.stack([
    { firm: 'mff', stage: 'funded', ins: 'MNQ', n: 1, qty: 2, stop: 300, dir: 'long' },
    { firm: 'topstep', stage: 'funded', ins: 'NQ', n: 1, qty: 1, stop: 500, dir: 'short' }], CAPS, 0);
  near(o.total, 800, 'total'); eq(o.hedges.length, 1, 'hedge flagged'); eq(o.budget, undefined, 'no budget');
});
tc('stack', 'Account limits', () => {
  const o = T.stack([
    { firm: 'mff', stage: 'funded', ins: 'MNQ', n: 6, qty: 2, stop: 400, dir: 'strategy' },
    { firm: 'tpt', stage: 'eval', ins: 'MES', n: 12, qty: 1, stop: 100, dir: 'strategy' }], CAPS, 0);
  near(o.total, 6 * 400 + 12 * 100, 'total'); const m = o.firms.find(f => f.firm === 'mff');
  eq(m.over, true, '6 > 5 funded'); eq(m.max, 5, 'max'); eq(o.firms.find(f => f.firm === 'tpt').over, false, 'unlimited tests');
  assert.ok(o.warnings.some(w => /exceeds the published limit of 5/.test(w)));
});
tc('stack', 'Gold pair', () => {
  const o = T.stack([
    { firm: 'other', stage: 'funded', ins: 'GC', n: 1, qty: 1, stop: 800, dir: 'strategy' },
    { firm: 'other', stage: 'funded', ins: 'MGC', n: 2, qty: 3, stop: 300, dir: 'strategy' }], CAPS, 0);
  const g = o.groups[0]; near(g.dpp, 160, 'GC $/pt'); near(g.microEq, 16, 'MGC eq'); near(o.total, 1400, 'total');
});

// ---- data sanity ------------------------------------------------------------------------------
for (const f of RULES) {
  assert.ok(/^\d{4}-\d{2}-\d{2}$/.test(f.verified_on) && f.sources.length > 0 && f.sources.every(s => /^https:\/\//.test(s[1])), f.name + ': sources');
  assert.ok(typeof f.hedge === 'string' && f.hedge.length > 10, f.name + ': hedging rule');
}
for (const k of ['pos', 'dd', 'lock', 'cons', 'pay', 'match', 'stack']) assert.ok(count[k] >= 3, k + ': fewer than 3 cases');
console.log('OK: ' + n + ' assertions; cases per tool ' + JSON.stringify(count));
