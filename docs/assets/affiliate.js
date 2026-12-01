/* Outbound "Visit" buttons: affiliate_url when present, else official_url (data/affiliates.json).
   Affiliate links get rel="sponsored noopener" and an affiliate disclosure line. Mirrors tq_affiliates.py. */
(function () {
  var btns = document.querySelectorAll('a[data-aff]');
  if (!btns.length || !window.fetch) return;
  var me = document.currentScript, base = (me && me.getAttribute('data-base')) || '';
  var AFF = 'Affiliate link: TradeQuant may earn a commission if you buy through it, at no extra cost to you. It never changes our rankings, tables or Planner results.';
  var PLAIN = 'Plain link to the official site. TradeQuant has no affiliate relationship with this company today.';
  fetch(base + 'data/affiliates.json').then(function (r) { return r.json(); }).then(function (d) {
    var m = {};
    (d.programs || []).forEach(function (p) { m[p.id] = p; });
    Array.prototype.forEach.call(btns, function (a) {
      var p = m[a.getAttribute('data-aff')];
      if (!p) return;
      var aff = /^https:\/\//.test(p.affiliate_url || '');
      var url = aff ? p.affiliate_url : p.official_url;
      if (!/^https:\/\//.test(url || '')) return;
      a.href = url;
      a.rel = aff ? 'sponsored noopener' : 'noopener';
      var n = document.getElementById(a.getAttribute('aria-describedby'));
      if (n && n.firstChild) n.firstChild.textContent = aff ? AFF : PLAIN;
    });
  }).catch(function () {});
})();
