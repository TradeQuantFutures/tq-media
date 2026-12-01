// Validates every Evaluation Planner firm preset: required fields, sort order, and that the planner math runs on it.
// Run: node tests/firms.test.js
const assert = require('assert');
const P = require('../docs/assets/planner.js');
const data = JSON.parse(require('fs').readFileSync(__dirname + '/../docs/data/firms.json', 'utf8'));
const F = data.firms;
assert.ok(F.length > 0, 'no presets');
const firmsOrder = F.map(f => f.firm.toLowerCase());
assert.deepStrictEqual(firmsOrder, [...firmsOrder].sort(), 'presets must be sorted alphabetically by firm');
assert.strictEqual(new Set(F.map(f => f.id)).size, F.length, 'duplicate preset ids');
for (const f of F) {
  for (const k of ['id', 'name', 'firm', 'acct', 'ddt', 'dd', 'dl', 'tg', 'cr', 'source_url', 'verified_on', 'automation', 'automation_source_url'])
    assert.ok(f[k] !== undefined && f[k] !== null && f[k] !== '', `${f.name}: missing ${k}`);
  assert.ok(['eod', 'intraday', 'static'].includes(f.ddt), `${f.name}: bad ddt`);
  assert.ok(/^\d{4}-\d{2}-\d{2}$/.test(f.verified_on), `${f.name}: bad verified_on`);
  assert.ok(/^https:\/\//.test(f.source_url) && /^https:\/\//.test(f.automation_source_url), `${f.name}: bad url`);
  assert.ok(/^Firm (allows|prohibits) /.test(f.automation), `${f.name}: automation note`);
  assert.ok(f.automation.split(/\s+/).length <= 15, `${f.name}: automation note too long`);
  assert.ok(f.dd > 0 && f.tg > 0 && f.dl >= 0 && f.cr >= 0 && f.cr <= 100 && f.dd < f.acct, `${f.name}: bad numbers`);
  assert.ok(f.lock === true || f.lock === false || f.lock === null, `${f.name}: bad lock`);
  const inp = { instrument: 'MNQ', drawdown: f.dd, dailyLimit: f.dl, target: f.tg, consistency: f.cr, stop: 20, fees: 2.48,
    winRate: 0.45, rr: 2, tradesPerDay: 3, tolerance: 'balanced', drawdownType: f.ddt, lockAtStart: f.lock === true, maxContracts: 0, minDays: 1 };
  const p = P.plan(inp);
  assert.ok(p.contracts >= 1 && isFinite(p.risk) && p.risk > 0 && p.dayStop >= p.risk, `${f.name}: plan`);
  if (f.dl > 0) assert.ok(p.dayStop <= Math.max(f.dl * 0.9, p.risk) + 1e-9, `${f.name}: day stop above firm DLL`);
  if (f.cr > 0) assert.ok(p.profitCap > 0 && p.profitCap < f.tg, `${f.name}: profit cap`);
  const s = P.simulate(inp, p, { paths: 2000 });
  assert.ok(Math.abs(s.passRate + s.failRate + s.timeoutRate - 1) < 1e-9, `${f.name}: sim rates`);
  console.log(`${f.name.padEnd(34)} ${String(p.contracts).padStart(2)} MNQ  risk $${p.risk.toFixed(0).padStart(4)}  dayStop $${p.dayStop.toFixed(0).padStart(4)}  pass ${(s.passRate * 100).toFixed(1)}%  fail ${(s.failRate * 100).toFixed(1)}%`);
}
console.log(`OK: ${F.length} presets`);
