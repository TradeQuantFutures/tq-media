/* TradeQuant Futures — Concept B shared behaviour + product UI renderers (uses the real Morning Plan engine, assets/engine.js). */
// ===== TRADEQUANT OS WAITLIST (free Stan product): the ONE place to set its URL. =====
// Paste the product link copied from Stan (never a slug typed from memory), then run python3 free_links.py:
// it writes this URL into the static HTML of every [data-os] link, so the link works without JavaScript.
var OS_WAITLIST = 'https://stan.store/tradequantfutures';
// ===== FREE LEAD MAGNET (Prop Firm Rules Cheat Sheet, free Stan product): the ONE place to set its URL. =====
// Paste the product link copied from Stan (never a slug typed from memory), then run python3 free_links.py:
// it writes this URL into the static HTML of every [data-lm] link on every page, tool pages included.
var LEADMAGNET_URL = 'https://stan.store/tradequantfutures';
var TQ = {
  email: 'tradequantfutures@gmail.com',
  // ===== MORNING PLAN CHECKOUT URL: the ONE place to switch checkout. =====
  // Empty = every [data-buy] button (index, product page, sticky bar, menu) falls back to the
  // "Reserve" mailto (TQ.mpReserve below). To go live, paste the published Stan product URL here,
  // e.g. 'https://stan.store/tradequantfutures/p/<morning-plan-slug>', and every Buy button switches.
  // Also update the note under the buy card in _build/src/product-morning-plan.html ("Checkout is opening shortly…").
  mpCheckout: 'https://stan.store/tradequantfutures/p/morning-plan-for-prop-traders',
  depositUrl: 'https://stan.store/tradequantfutures/p/custom-ninjatrader-8-strategy-build',
  settings: { instrument: 'MNQ', stopTicks: 80, tradesPerDay: 2, dailyPct: 30, buffer: 200, commission: 1.0, slippage: 2, userMax: 0 },
  // Public labels for the engine's statuses (the app itself prints TRADE / REDUCE / LOCK).
  label: { TRADE: 'ELIGIBLE', REDUCE: 'REDUCED', LOCK: 'BLOCKED' }
};
function tqSt(st) { return '<span class="st ' + st + '" title="Morning Plan status: ' + st + '">' + (TQ.label[st] || st) + '</span>'; }
TQ.mpReserve = 'mailto:' + TQ.email + '?subject=' + encodeURIComponent('Reserve Morning Plan ($39 founding)') +
  '&body=' + encodeURIComponent('Hi TradeQuant,\n\nPlease reserve a Morning Plan licence for me at the $39 founding price and send the secure payment link when checkout opens.\n\nName:\n');

function tqEsc(v) { return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
function tqMoney(v) { return v == null || isNaN(v) ? '—' : '$' + Math.round(v).toLocaleString('en-US'); }

/* Port of the Morning Plan app's preset loader (same fields, same rules lookup). */
function tqFromPreset(id, nick, balance, peak, phase) {
  var p = (window.TQ_PRESETS || []).filter(function (x) { return x.id === id; })[0];
  var a = { nick: nick, preset: id, phase: phase || 'eval', start: 50000, balance: balance, peak: peak, pnlToday: 0, dd: 2000, ddt: 'eod', dl: 0, tg: 3000, cr: 0, lock: true, lockAt: '', maxMinis: 4, maxMicros: 40, automated: false, autoProhibited: false, autoConditional: false, planName: '' };
  if (!p) return a;
  a.start = p.acct; a.dd = p.dd; a.ddt = p.ddt; a.dl = p.dl || 0; a.tg = p.tg == null ? '' : p.tg; a.cr = p.cr || 0; a.lock = !!p.lock; a.planName = p.name; a.src = p.source_url;
  // Same loader rules as the Morning Plan v1.1 app: lock offset, phase and contract caps when the preset states them.
  a.lockAt = p.lock_offset != null ? p.acct + p.lock_offset : '';
  if (p.phase && !phase) a.phase = p.phase;
  if (p.max_minis != null) a.maxMinis = p.max_minis;
  if (p.max_micros != null) a.maxMicros = p.max_micros;
  var firm = (p.firm || '').toLowerCase();
  var r = (window.TQ_RULES || []).filter(function (x) { return x.name.toLowerCase() === firm || firm.indexOf(x.name.toLowerCase().split(' ')[0]) === 0; })[0];
  a.autoProhibited = !!(r && r.auto === 'prohibited'); a.autoConditional = !!(r && r.auto === 'conditional');
  return a;
}
/* Site example set: one strategy setting, three accounts under three firms' rules (example balances, not live data).
   Engine v1.1 result with TQ.settings: A ELIGIBLE 5 MNQ · B REDUCED 2 MNQ (half of 4) · C BLOCKED 0 (half of 1 rounds to 0). */
function tqExamples() {
  var a = tqFromPreset('lucid-trading-luciddirect-50k', 'Lucid Direct', 51400, 51800);
  var b = tqFromPreset('my-funded-futures-rapid-50k', 'MFF Rapid', 51050, 51300); b.pnlToday = -120;
  var c = tqFromPreset('topstep-trading-combine-50k', 'Topstep', 48700, 50000);
  a.tag = 'Account A'; b.tag = 'Account B'; c.tag = 'Account C';
  a.desc = 'Lucid Direct 50K · Funded'; b.desc = 'MFF Rapid 50K · Evaluation'; c.desc = 'Topstep 50K · Evaluation';
  a.short = 'Lucid 50K'; b.short = 'MFF 50K'; c.short = 'Topstep 50K';
  return [a, b, c];
}
function tqPlanShort(a) { return ((a.planName || '').split(': ')[1] || '') + ' · ' + (a.phase === 'funded' ? 'Funded' : 'Evaluation'); }
function tqWhy(p) {
  if (p.status === 'REDUCE') return 'Half size: <b>' + p.fullQty + ' → ' + p.qty + '</b>' + (p.notes.join(' ').indexOf('P&L is negative') > -1 ? ' · P&amp;L today below zero' : ' · room under 40% of drawdown');
  if (p.status === 'LOCK') return p.fullQty === 1 ? 'Half of 1 rounds to <b>0</b> · no trade today' : (p.room <= 0 ? 'Inside the floor buffer · <b>no trade</b>' : '<b>No trade</b> today');
  return 'Full size · lockout <b>' + tqMoney(p.lockout) + '</b>';
}
/* Account panels (hero / lab). opts.compact for small screens. */
function tqRenderAccounts(el, accts, s, opts) {
  opts = opts || {};
  el.innerHTML = accts.map(function (a) {
    var p = tqPlan(a, s), pct = tqRoomPct(a, p);
    return '<div class="acx-card ' + p.status + '"><div class="acx-h"><span class="acx-l">' + tqEsc(a.tag || a.nick) + '</span>' + tqSt(p.status) + '</div>' +
      '<div class="acx-f">' + tqEsc(opts.compact && a.short ? a.short : (a.desc || a.nick + ' ' + tqPlanShort(a))) + '</div>' +
      '<div class="acx-q"><b>' + p.qty + '</b><small>' + tqEsc(s.instrument) + '</small></div>' +
      '<div class="room"><i style="width:' + pct.toFixed(1) + '%"></i></div>' +
      '<dl class="acx-m"><div><dt>Lockout today</dt><dd>' + (p.lockout ? tqMoney(p.lockout) : '—') + '</dd></div><div><dt>Room left</dt><dd>' + tqMoney(Math.max(0, p.room)) + '</dd></div></dl>' +
      '<div class="acx-n">' + tqWhy(p) + '</div></div>';
  }).join('');
  el.classList.add('acx'); if (opts.compact) el.classList.add('acx-compact');
}
function tqRoomPct(a, p) { var full = (+a.dd) - TQ.settings.buffer; return Math.max(0, Math.min(100, (p.room / full) * 100)); }

/* Desktop app view (laptop / window). */
function tqRenderDesk(el, accts, s, opts) {
  opts = opts || {};
  var tq = 0, tl = 0, rows = accts.map(function (a) {
    var p = tqPlan(a, s); tq += p.qty; tl += p.lockout;
    var pct = tqRoomPct(a, p);
    return '<div class="ui-row"><div class="nm">' + tqEsc(a.nick) + '<small>' + tqEsc((a.planName || '').split(': ')[1] || '') + '</small></div>' +
      '<div>' + tqSt(p.status) + '</div>' +
      '<div class="q">' + p.qty + '<small>' + tqEsc(s.instrument) + '</small></div>' +
      '<div class="l">' + (p.status === 'LOCK' && p.lockout === 0 ? '—' : tqMoney(p.lockout)) + '</div>' +
      '<div><div class="room"><i style="width:' + pct.toFixed(1) + '%"></i></div><div class="room-lbl"><span>' + tqMoney(Math.max(0, p.room)) + ' of room</span></div></div></div>';
  }).join('');
  el.innerHTML = '<div class="ui"><div class="ui-top"><div class="ui-title">Morning Plan <small>· ' + tqEsc(s.instrument) + ' · ' + s.stopTicks + '-tick stop</small></div><span class="ui-tag">Example accounts · not live data</span></div>' +
    '<div class="ui-kpis"><div class="ui-kpi"><b>' + accts.length + '</b><span>Accounts planned</span></div><div class="ui-kpi"><b>' + tq + ' <span style="font-size:14px">' + tqEsc(s.instrument) + '</span></b><span>Contracts today</span></div><div class="ui-kpi"><b>' + tqMoney(tl) + '</b><span>Combined lockout</span></div></div>' +
    '<div class="ui-rows"><div class="ui-head"><span>Account</span><span>Status</span><span>Contracts</span><span>Lockout</span><span>Room left</span></div>' + rows + '</div>' +
    (opts.foot === false ? '' : '<div class="ui-foot"><span>Calculated by the Morning Plan engine</span><span>Not a trading result</span></div>') + '</div>';
}
/* Phone view. */
function tqRenderPhone(el, accts, s) {
  el.innerHTML = '<div class="ui ui-m"><div class="ui-title">Morning Plan</div><div class="sub">' + tqEsc(s.instrument) + ' · ' + s.stopTicks + '-tick stop · example accounts</div>' +
    accts.map(function (a) {
      var p = tqPlan(a, s), pct = tqRoomPct(a, p);
      return '<div class="ui-card"><div class="r1"><div class="nm">' + tqEsc(a.nick) + '<small>' + tqEsc((a.planName || '').split(': ')[1] || '') + '</small></div>' + tqSt(p.status) + '</div>' +
        '<div class="r2"><div><b>' + p.qty + '</b><span>' + tqEsc(s.instrument) + ' contracts</span></div><div><b>' + (p.status === 'LOCK' && p.lockout === 0 ? '—' : tqMoney(p.lockout)) + '</b><span>Lockout today</span></div></div>' +
        '<div class="room"><i style="width:' + pct.toFixed(1) + '%"></i></div><div class="room-lbl"><span>Floor ' + tqMoney(p.floor) + '</span><span>' + tqMoney(Math.max(0, p.room)) + '</span></div></div>';
    }).join('') + '</div>';
}

(function () {
  var hdr = document.querySelector('.hdr');
  var sticky = document.querySelector('.sticky-buy');
  function onScroll() {
    var y = window.scrollY || 0;
    if (hdr) hdr.classList.toggle('scrolled', y > 8);
    if (sticky) sticky.classList.toggle('show', y > 560 && (window.innerHeight + y) < document.body.scrollHeight - 420);
  }
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  var btn = document.querySelector('.menu-btn'), sheet = document.querySelector('.sheet');
  if (btn && sheet) {
    var close = sheet.querySelector('.sheet-close');
    btn.addEventListener('click', function () { sheet.classList.add('open'); btn.setAttribute('aria-expanded', 'true'); document.body.style.overflow = 'hidden'; close && close.focus(); });
    function shut() { sheet.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); document.body.style.overflow = ''; }
    close && close.addEventListener('click', shut);
    sheet.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', shut); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') shut(); });
  }

  // Buy buttons: Stan checkout when published, otherwise reserve by email.
  document.querySelectorAll('[data-buy]').forEach(function (a) { a.href = TQ.mpCheckout || TQ.mpReserve; });
  // Keep each link's own UTM query so the capture can be attributed to the page that sent it.
  document.querySelectorAll('[data-os]').forEach(function (a) { a.href = OS_WAITLIST + a.search; });
  document.querySelectorAll('[data-lm]').forEach(function (a) { a.href = LEADMAGNET_URL + a.search; });
  document.querySelectorAll('[data-deposit]').forEach(function (a) { a.href = TQ.depositUrl; a.target = '_blank'; a.rel = 'noopener'; });

  var rv = document.querySelectorAll('.rv');
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    rv.forEach(function (n) { io.observe(n); });
  } else rv.forEach(function (n) { n.classList.add('in'); });
  // Screenshot / print mode: show everything.
  if (/[?&]static/.test(location.search)) rv.forEach(function (n) { n.classList.add('in'); });
})();

/* Mini status screen printed on the product packaging. */
function tqPackScreen(el, accts, s) {
  if (!el) return;
  el.innerHTML = accts.map(function (a) { var p = tqPlan(a, s); return '<span>' + tqEsc((a.tag || a.nick).replace('Account ', '')) + '<i class="' + p.status + '">' + (TQ.label[p.status] || p.status) + ' · ' + p.qty + '</i></span>'; }).join('');
}
/* Real numbers for overlay chips. */
function tqFacts(accts, s) {
  var ins = TQ_INSTRUMENTS[s.instrument], per = (s.stopTicks + s.slippage) * ins.tick + s.commission;
  return { per: per, ins: ins, plans: accts.map(function (a) { return tqPlan(a, s); }) };
}
