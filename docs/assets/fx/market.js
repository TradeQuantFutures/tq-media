/* TradeQuant FX · market depth layer (v1).
   Decorative only: a seeded synthetic price series drawn as candlesticks, a market grid and indicator lines.
   It is NOT market data and never a result. No libraries. See FX.md.
   <canvas class="fx-market" data-fx-market data-theme="dark|light" data-seed="7" data-opacity=".08" data-layers="2"></canvas> */
(function () {
  'use strict';
  var RM = window.matchMedia ? matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  var STATIC = /[?&]static\b/.test(location.search);
  var THEMES = {
    dark:  { up: '220,227,234', dn: '82,118,157', ind: '189,167,128', ind2: '220,227,234', grid: '220,227,234', band: '82,118,157' },
    light: { up: '20,32,57',    dn: '82,118,157', ind: '150,124,78',  ind2: '20,32,57',    grid: '20,32,57',    band: '82,118,157' }
  };

  function rng(a) { return function () { a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  /* Seeded random walk with volatility regimes, detrended so the last close meets the first open: the loop is seamless. */
  function series(seed, n) {
    var r = rng(seed), out = [], p = 0, v = 0, vol = 1;
    for (var i = 0; i < n; i++) {
      if (r() < 0.04) vol = 0.6 + r() * 1.4;
      v = v * 0.86 + (r() - 0.5) * 0.9 * vol;
      var o = p, c = p + v + (r() - 0.5) * 1.1 * vol;
      out.push([o, Math.max(o, c) + r() * 0.8 * vol, Math.min(o, c) - r() * 0.8 * vol, c, 0.3 + r() * vol]);
      p = c;
    }
    for (var j = 0; j < n; j++) { var d = p * j / n; for (var k = 0; k < 4; k++) out[j][k] -= d; }
    var lo = Infinity, hi = -Infinity;
    out.forEach(function (b) { lo = Math.min(lo, b[2]); hi = Math.max(hi, b[1]); });
    out.lo = lo; out.hi = hi;
    return out;
  }
  function ema(s, per) { var k = 2 / (per + 1), e = s[0][3], o = []; for (var i = 0; i < s.length * 2; i++) { e = s[i % s.length][3] * k + e * (1 - k); if (i >= s.length) o.push(e); } return o; }

  function Market(cv, o) {
    o = o || {};
    var ds = cv.dataset;
    this.cv = cv; this.ctx = cv.getContext('2d');
    this.theme = THEMES[o.theme || ds.theme || 'dark'] || THEMES.dark;
    var op = +(o.opacity || ds.opacity || 0.07), pane = (o.mode || ds.mode) === 'pane';
    // background layers: light theme clamped to 4-10%, dark theme to 4-20% (r6: navy bands read too faint at 10%);
    // 'pane' mode (an Illustrative chart inside a UI panel) may go to 45%
    var dark = (o.theme || ds.theme || 'dark') === 'dark';
    this.op = Math.max(0.04, Math.min(pane ? 0.45 : (dark ? 0.20 : 0.10), op));
    var seed = +(o.seed || ds.seed || 7), nl = Math.max(1, Math.min(3, +(o.layers || ds.layers || 2)));
    this.speed = +(o.speed || ds.speed || 1);
    var specs = [
      { w: 5, gap: 4, v: 3.2, a: 0.55, top: 0.10, h: 0.42, ma: [21] },
      { w: 11, gap: 7, v: 7.5, a: 1, top: 0.30, h: 0.55, ma: [9, 34], band: 1, vol: 1 },
      { w: 18, gap: 12, v: 13, a: 0.7, top: 0.52, h: 0.42, ma: [13] }
    ].slice(0, nl);
    this.layers = specs.map(function (sp, i) {
      var s = series(seed * 31 + i * 977, 320);
      sp.s = s; sp.e = sp.ma.map(function (p) { return ema(s, p); });
      if (sp.band) { // rolling spread around the fast average, for a soft envelope
        sp.dev = s.map(function (b, j) { var m = 0; for (var q = 0; q < 20; q++) { var x = s[(j - q + s.length) % s.length][3] - sp.e[0][j]; m += x * x; } return Math.sqrt(m / 20); });
      }
      return sp;
    });
    this.t0 = 0; this.t = 0; this.frames = 0; this.visible = true; this.running = false; this.last = 0;
    var self = this;
    this.resize = function () {
      var r = cv.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 2);
      self.W = Math.max(1, r.width); self.H = Math.max(1, r.height);
      cv.width = Math.round(self.W * dpr); cv.height = Math.round(self.H * dpr);
      self.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      self.draw(self.t);
    };
    this.loop = function (now) {
      if (!self.running) return;
      requestAnimationFrame(self.loop);
      if (now - self.last < 33) return; // ~30 fps is plenty for a slow drift
      if (!self.t0) self.t0 = now - self.t * 1000;
      self.last = now; self.t = (now - self.t0) / 1000;
      self.draw(self.t); self.frames++;
    };
    if ('ResizeObserver' in window) new ResizeObserver(this.resize).observe(cv); else window.addEventListener('resize', this.resize);
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { self.visible = es[0].isIntersecting; self.sync(); }).observe(cv);
    document.addEventListener('visibilitychange', function () { self.sync(); });
    if (RM.addEventListener) RM.addEventListener('change', function () { self.sync(); });
    this.resize(); this.sync();
  }
  Market.prototype.motion = function () { return !RM.matches && !STATIC; };
  Market.prototype.sync = function () {
    var go = this.motion() && this.visible && !document.hidden;
    if (go && !this.running) { this.running = true; this.t0 = 0; requestAnimationFrame(this.loop); }
    else if (!go && this.running) { this.running = false; }
    if (!this.motion()) { this.t = 0; this.draw(0); } // reduced motion: one static frame
  };
  Market.prototype.draw = function (t) {
    var c = this.ctx, W = this.W, H = this.H, th = this.theme, op = this.op;
    if (!W) return;
    c.clearRect(0, 0, W, H);
    // market grid: fixed horizontal price lines, vertical session lines that drift with the near layer
    c.lineWidth = 1; c.strokeStyle = 'rgba(' + th.grid + ',' + (op * 0.9).toFixed(3) + ')';
    c.beginPath();
    for (var y = 0.5 + (H % 72) / 2; y < H; y += 72) { c.moveTo(0, Math.round(y) + 0.5); c.lineTo(W, Math.round(y) + 0.5); }
    var vx = 144, sh = (t * 7.5 * this.speed) % vx;
    for (var x = -sh; x < W; x += vx) { c.moveTo(Math.round(x) + 0.5, 0); c.lineTo(Math.round(x) + 0.5, H); }
    c.stroke();
    for (var i = 0; i < this.layers.length; i++) this.layer(this.layers[i], t);
  };
  Market.prototype.layer = function (L, t) {
    var c = this.ctx, W = this.W, H = this.H, th = this.theme, a = this.op * L.a;
    var step = L.w + L.gap, n = L.s.length, shift = t * L.v * this.speed;
    var first = Math.floor(shift / step), off = shift - first * step;
    var top = H * L.top, h = H * L.h, lo = L.s.lo, span = (L.s.hi - lo) || 1;
    var Y = function (v) { return top + h - (v - lo) / span * h; };
    var count = Math.ceil(W / step) + 2, i, k, b, x;
    if (L.band) { // soft envelope
      c.fillStyle = 'rgba(' + th.band + ',' + (a * 0.55).toFixed(3) + ')'; c.beginPath();
      for (i = 0; i < count; i++) { k = (first + i) % n; x = i * step - off + L.w / 2; c[i ? 'lineTo' : 'moveTo'](x, Y(L.e[0][k] + 2 * L.dev[k])); }
      for (i = count - 1; i >= 0; i--) { k = (first + i) % n; x = i * step - off + L.w / 2; c.lineTo(x, Y(L.e[0][k] - 2 * L.dev[k])); }
      c.closePath(); c.fill();
    }
    if (L.vol) { // volume bars along the bottom
      c.fillStyle = 'rgba(' + th.grid + ',' + (a * 0.8).toFixed(3) + ')';
      for (i = 0; i < count; i++) { b = L.s[(first + i) % n]; c.fillRect(i * step - off, H - b[4] * H * 0.07, L.w, b[4] * H * 0.07); }
    }
    for (i = 0; i < count; i++) {
      b = L.s[(first + i) % n]; x = i * step - off;
      var up = b[3] >= b[0], col = 'rgba(' + (up ? th.up : th.dn) + ',' + a.toFixed(3) + ')';
      var y1 = Y(Math.max(b[0], b[3])), y2 = Y(Math.min(b[0], b[3]));
      c.strokeStyle = col; c.fillStyle = col; c.lineWidth = 1;
      c.beginPath(); c.moveTo(Math.round(x + L.w / 2) + 0.5, Y(b[1])); c.lineTo(Math.round(x + L.w / 2) + 0.5, Y(b[2])); c.stroke();
      if (up) c.strokeRect(Math.round(x) + 0.5, y1, L.w - 1, Math.max(1, y2 - y1)); else c.fillRect(Math.round(x), y1, L.w, Math.max(1, y2 - y1));
    }
    for (var m = 0; m < L.e.length; m++) { // indicator lines (exponential averages)
      c.strokeStyle = 'rgba(' + (m ? th.ind2 : th.ind) + ',' + Math.min(this.op, a * 1.35).toFixed(3) + ')';
      c.lineWidth = m ? 1 : 1.5; c.beginPath();
      for (i = 0; i < count; i++) { k = (first + i) % n; x = i * step - off + L.w / 2; c[i ? 'lineTo' : 'moveTo'](x, Y(L.e[m][k])); }
      c.stroke();
    }
  };

  var FX = window.TQFX = window.TQFX || {};
  FX.instances = [];
  FX.market = function (cv, o) { var m = new Market(cv, o); FX.instances.push(m); return m; };
  FX.series = series; // exposed for tests: deterministic for a given seed
  function auto() { document.querySelectorAll('canvas[data-fx-market]').forEach(function (cv) { if (!cv._fx) cv._fx = FX.market(cv); }); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', auto); else auto();
})();
