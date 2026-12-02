// TradeQuant Morning Plan — planning engine (pure functions, no DOM).
// Same principles as the TradeQuant Risk Engine core: size only from remaining room,
// zero is a valid answer, losses can never increase size, unknown/invalid inputs => LOCK.
var TQ_INSTRUMENTS = {
  MNQ: { tick: 0.5, micro: true }, NQ: { tick: 5, micro: false },
  MES: { tick: 1.25, micro: true }, ES: { tick: 12.5, micro: false },
  MYM: { tick: 0.5, micro: true }, YM: { tick: 5, micro: false },
  MGC: { tick: 1, micro: true }, GC: { tick: 10, micro: false },
  MCL: { tick: 1, micro: true }, CL: { tick: 10, micro: false }
};

function tqFloor(a) {
  var start = +a.start, dd = +a.dd, peak = Math.max(+a.peak || start, start);
  var floor = (a.ddt === 'static') ? start - dd : peak - dd;
  if (a.lock && a.ddt !== 'static') { var lockAt = (a.lockAt === '' || a.lockAt == null) ? start : +a.lockAt; if (floor > lockAt) floor = lockAt; }
  return floor;
}

function tqPlan(a, s) {
  var out = { status: 'LOCK', qty: 0, fullQty: 0, lockout: 0, riskPerTrade: 0, perContract: 0, floor: null, room: 0, profitCap: null, notes: [] };
  var ins = TQ_INSTRUMENTS[s.instrument];
  var nums = [a.start, a.dd, a.balance, s.stopTicks, s.tradesPerDay, s.dailyPct, s.buffer, s.commission, s.slippage];
  for (var i = 0; i < nums.length; i++) { if (nums[i] === '' || nums[i] == null || isNaN(+nums[i])) { out.notes.push('Missing or invalid input — fill every field.'); return out; } }
  if (!ins) { out.notes.push('Unknown instrument.'); return out; }
  if (+a.start <= 0 || +a.dd <= 0 || +a.balance <= 0 || +s.stopTicks <= 0 || +s.tradesPerDay < 1 || +s.dailyPct <= 0 || +s.dailyPct > 100 || +s.buffer < 0 || +s.commission < 0 || +s.slippage < 0) { out.notes.push('An input is zero, negative or out of range.'); return out; }
  if (+a.peak && +a.peak < +a.balance && a.ddt !== 'static') out.notes.push('Peak is below today’s balance — using the balance as the new peak.');
  var acct = {}; for (var k in a) acct[k] = a[k];
  if (+acct.peak < +acct.balance) acct.peak = acct.balance;

  var floor = tqFloor(acct); out.floor = floor;
  var pnl = +(a.pnlToday || 0);
  var room = +a.balance - floor - (+s.buffer); out.room = room;
  if (room <= 0) { out.notes.push('At or inside the safety buffer above the drawdown floor. No new trades.'); return out; }

  // Today's lockout: the smallest of the firm daily limit, your daily % of remaining room, and the room itself.
  var lock = room * (+s.dailyPct) / 100;
  if (+a.dl > 0 && +a.dl < lock) lock = +a.dl;
  if (+a.dl > 0) out.notes.push('Firm daily loss limit $' + (+a.dl).toFixed(0) + '.');
  var left = lock + Math.min(pnl, 0);            // a loss today reduces what's left; a gain never increases it
  out.lockout = Math.max(0, Math.floor(lock));
  if (left <= 0) { out.notes.push('Today’s lockout reached. Done for the day.'); return out; }

  var per = (+s.stopTicks + (+s.slippage)) * ins.tick + (+s.commission); out.perContract = per;
  var rpt = left / Math.max(1, Math.floor(+s.tradesPerDay)); out.riskPerTrade = rpt;
  var q = Math.floor(rpt / per);
  var cap = ins.micro ? +(a.maxMicros || 0) : +(a.maxMinis || 0);
  if (cap > 0 && q > cap) { q = cap; out.notes.push('Capped at the plan’s ' + cap + ' ' + (ins.micro ? 'micros' : 'minis') + '.'); }
  if (+s.userMax > 0 && q > +s.userMax) { q = +s.userMax; out.notes.push('Capped at your max of ' + s.userMax + '.'); }
  out.qty = Math.max(0, q);

  if (a.phase === 'eval' && +a.cr > 0 && +a.tg > 0) {
    out.profitCap = Math.floor(+a.tg * (+a.cr) / 100);
    out.notes.push('Consistency ' + a.cr + '%: keep any single day under about $' + out.profitCap + ' (check your firm’s exact rule).');
  }
  if (a.automated && a.autoProhibited) out.notes.push('Warning: this firm prohibits bots/automation on this account type.');
  if (a.automated && a.autoConditional) out.notes.push('Check: this firm allows automation only with conditions (e.g. you must own the bot).');
  if (out.qty === 0) { out.notes.push('One contract would risk $' + per.toFixed(2) + ', more than the $' + Math.floor(rpt) + ' per trade allowed. Size is zero.'); out.status = 'LOCK'; return out; }
  // REDUCE (v1.1): when room is below 40% of the max drawdown, or today's P&L is negative,
  // trade half of the full size, rounded down (after the firm and user caps). If half rounds to 0,
  // the existing zero-size rule applies: zero contracts is never a trade, so the status is LOCK.
  out.fullQty = out.qty;
  if (room < +a.dd * 0.4 || pnl < 0) {
    var half = Math.floor(out.qty / 2);
    var why = room < +a.dd * 0.4 ? 'room above the floor is under 40% of the max drawdown' : 'today’s P&L is negative';
    out.qty = Math.max(0, half);
    if (half === 0) { out.notes.push('Reduce: ' + why + '. Half of ' + out.fullQty + ' rounds to 0, so no trade on this account today.'); out.status = 'LOCK'; return out; }
    out.notes.push('Reduce: ' + why + '. Half size: ' + out.fullQty + ' → ' + half + '.');
    out.status = 'REDUCE';
    return out;
  }
  out.status = 'TRADE';
  return out;
}

if (typeof module !== 'undefined') module.exports = { tqPlan: tqPlan, tqFloor: tqFloor, TQ_INSTRUMENTS: TQ_INSTRUMENTS };
