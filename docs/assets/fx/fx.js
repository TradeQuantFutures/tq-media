/* TradeQuant FX · dimensional reveal, depth parallax and data chips (v1). No libraries. See FX.md.
   [data-fx-tilt="rx,ry"]   element starts tilted by rx/ry degrees and settles to its resting tilt (CSS --fx-rx0/--fx-ry0) as it scrolls to mid-screen.
   [data-fx-depth="0.3"]    parallax: drifts with scroll and (fine pointers only) with the pointer inside its [data-fx-scene].
   [data-fx-chip]           fades/lifts in, staggered by data-fx-delay (ms).
   Under prefers-reduced-motion (or ?static) nothing moves: elements keep their resting CSS state. */
(function () {
  'use strict';
  var RM = window.matchMedia ? matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  var STATIC = /[?&]static\b/.test(location.search);
  var FX = window.TQFX = window.TQFX || {};
  function still() { return RM.matches || STATIC; }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }

  /* Data overlay chip markup. tone: ok | warn | stop | info. value/label/sub are text (escaped). meter: 0..100 optional. */
  FX.chip = function (o) {
    var e = function (v) { return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
    return '<div class="fx-chip' + (o.tone ? ' fx-' + o.tone : '') + (o.light ? ' fx-chip-light' : '') + '"' + (o.depth ? ' data-fx-depth="' + o.depth + '"' : '') + ' data-fx-chip' + (o.delay ? ' data-fx-delay="' + o.delay + '"' : '') + (o.style ? ' style="' + e(o.style) + '"' : '') + '>' +
      '<span class="fx-chip-l">' + e(o.label) + '</span><b class="fx-chip-v">' + e(o.value) + '</b>' + (o.sub ? '<span class="fx-chip-s">' + e(o.sub) + '</span>' : '') +
      (o.meter != null ? '<i class="fx-chip-m"><i style="width:' + clamp(+o.meter, 0, 100).toFixed(1) + '%"></i></i>' : '') + '</div>';
  };

  function init() {
    var tilts = [].slice.call(document.querySelectorAll('[data-fx-tilt]'));
    var depths = [].slice.call(document.querySelectorAll('[data-fx-depth]'));
    var chips = [].slice.call(document.querySelectorAll('[data-fx-chip]'));
    document.documentElement.classList.add('fx-ready');
    if (still()) { chips.forEach(function (c) { c.classList.add('in'); }); return; }

    // chips: reveal when their scene enters
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (en) { if (!en.isIntersecting) return; var c = en.target; setTimeout(function () { c.classList.add('in'); }, +(c.dataset.fxDelay || 0)); io.unobserve(c); });
      }, { rootMargin: '0px 0px -5% 0px' });
      chips.forEach(function (c) { io.observe(c); });
    } else chips.forEach(function (c) { c.classList.add('in'); });

    var vis = new Set(), px = 0, py = 0, fine = window.matchMedia && matchMedia('(pointer: fine)').matches, queued = false;
    if ('IntersectionObserver' in window) {
      var vo = new IntersectionObserver(function (es) { es.forEach(function (en) { en.isIntersecting ? vis.add(en.target) : vis.delete(en.target); }); tick(); });
      tilts.concat(depths).forEach(function (n) { vo.observe(n); });
    } else tilts.concat(depths).forEach(function (n) { vis.add(n); });

    function frame() {
      queued = false;
      var vh = window.innerHeight;
      tilts.forEach(function (n) {
        if (!vis.has(n)) return;
        var r = n.getBoundingClientRect(), mid = r.top + r.height / 2;
        var p = clamp((vh - mid) / (vh * 0.5), 0, 1); // 0 entering at the bottom → 1 at mid-screen
        var a = (n.dataset.fxTilt || '14,0').split(','), k = 1 - p * p * (3 - 2 * p);
        n.style.setProperty('--fx-rx', (+a[0] * k).toFixed(2) + 'deg');
        n.style.setProperty('--fx-ry', (+(a[1] || 0) * k).toFixed(2) + 'deg');
        n.style.setProperty('--fx-ty', (k * 28).toFixed(1) + 'px');
      });
      depths.forEach(function (n) {
        if (!vis.has(n)) return;
        var d = +n.dataset.fxDepth || 0, sc = n.closest('[data-fx-scene]') || n.parentElement, r = sc.getBoundingClientRect();
        var sy = clamp(-(r.top + r.height / 2 - vh / 2) * d * 0.25, -48, 48);
        n.style.setProperty('--fx-px', (fine ? px * d * 18 : 0).toFixed(1) + 'px');
        n.style.setProperty('--fx-py', (sy + (fine ? py * d * 12 : 0)).toFixed(1) + 'px');
      });
    }
    function tick() { if (!queued) { queued = true; requestAnimationFrame(frame); } }
    window.addEventListener('scroll', tick, { passive: true });
    window.addEventListener('resize', tick);
    if (fine) document.querySelectorAll('[data-fx-scene]').forEach(function (sc) {
      sc.addEventListener('pointermove', function (e) { var r = sc.getBoundingClientRect(); px = (e.clientX - r.left) / r.width - 0.5; py = (e.clientY - r.top) / r.height - 0.5; tick(); });
      sc.addEventListener('pointerleave', function () { px = py = 0; tick(); });
    });
    if (RM.addEventListener) RM.addEventListener('change', function () { if (RM.matches) location.reload(); });
    frame();
  }
  FX.init = init;
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
