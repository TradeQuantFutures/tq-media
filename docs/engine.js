/* TradeQuant sizing demo: a JavaScript port of the core formula in RiskCore.cs (example accounts, not trading results). */
var TQ_ACCOUNTS = [
  { name: "Account A", plan: "50K Evaluation · intraday trailing drawdown", equity: 51050, hwm: 51300, trail: 2000, lock: 50100, dll: null, open: 0 },
  { name: "Account B", plan: "50K Funded · end-of-day trail · $1,000 daily limit", equity: 50420, hwm: 50900, trail: 2000, lock: 50100, dll: 1000, start: 50900, open: 0 },
  { name: "Account C", plan: "50K Evaluation · close to its floor", equity: 48460, hwm: 50000, trail: 2000, lock: 50100, dll: null, open: 0 },
  { name: "Account D", plan: "50K Funded · daily limit reached today", equity: 49880, hwm: 50880, trail: 2000, lock: 50100, dll: 1000, start: 50880, open: 0, locked: true }
];
function tqDecide(a, stopTicks, opts) {
  opts = opts || {};
  var buffer = opts.buffer == null ? 200 : opts.buffer, tick = 0.5, slip = 2, comm = 1.0, firmMaxMicros = 50, custMax = opts.custMax || 30;
  if (a.locked) return { qty: 0, status: "Locked", reason: "Daily limit reached. Locked until the next session." };
  var floor = Math.min(a.hwm - a.trail, a.lock);
  var dd = a.equity - floor - buffer;
  var daily = a.dll ? a.dll + (a.equity - (a.start || a.equity)) : Infinity;
  var room = Math.min(dd, daily) - a.open;
  var per = (stopTicks + slip) * tick + comm;
  if (room <= 0) return { qty: 0, status: "Zero", reason: "No risk room left above the floor buffer.", room: room, per: per };
  var q = Math.floor(room / per);
  var capped = "";
  if (q > firmMaxMicros) { q = firmMaxMicros; capped = " Capped by the firm limit."; }
  if (q > custMax) { q = custMax; capped = " Capped by your max."; }
  if (q === 0) return { qty: 0, status: "Zero", reason: "One contract would risk $" + per.toFixed(0) + ", more than the $" + Math.max(0, room).toFixed(0) + " of room.", room: room, per: per };
  var reduce = dd < 700 || daily < 400;
  return { qty: q, status: reduce ? "Reduced" : "OK", reason: "$" + room.toFixed(0) + " of room ÷ $" + per.toFixed(2) + " per contract." + capped, room: room, per: per };
}
