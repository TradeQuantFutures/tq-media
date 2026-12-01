/* TradeQuant Trading Calculators: shared page behaviour (inputs, shareable hash, presets, Copy results).
   The math lives in tools.js. No network calls, no storage: everything stays in the browser and the URL. */
(function () {
  "use strict";
  var DISCLAIMER = "Educational estimates. Verify rules with your firm. Not financial advice.";
  function $(id) { return document.getElementById(id); }
  function esc(t) { return String(t).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function names(form) {
    var seen = {}, out = [];
    Array.prototype.forEach.call(form.elements, function (e) { if (e.name && !seen[e.name]) { seen[e.name] = 1; out.push(e.name); } });
    return out;
  }
  function read(form) {
    var v = {};
    names(form).forEach(function (n) { var e = form.elements[n]; v[n] = e.value !== undefined ? e.value : (e[0] && e[0].value); });
    return v;
  }
  function setVal(form, n, val) {
    var e = form.elements[n];
    if (!e) return;
    if (e.length !== undefined && e.tagName !== "SELECT") { Array.prototype.forEach.call(e, function (r) { r.checked = r.value === String(val); }); }
    else e.value = val;
  }
  function copyText(t, done) {
    function fallback() {
      var ta = document.createElement("textarea"); ta.value = t; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select(); try { document.execCommand("copy"); done(true); } catch (e) { done(false); } document.body.removeChild(ta);
    }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).then(function () { done(true); }, fallback); else fallback();
  }
  function flash(btn, msg) { var o = btn.getAttribute("data-label") || btn.textContent; btn.setAttribute("data-label", o); btn.textContent = msg; setTimeout(function () { btn.textContent = o; }, 1800); }

  window.TQUI = {
    esc: esc,
    init: function (cfg) {
      var form = $("f"), res = $("res"), presetSel = $("preset"), last = null, cur = null, presets = cfg.presets || [];
      var pmap = cfg.presetMap || {};
      function byId(id) { for (var i = 0; i < presets.length; i++) if (presets[i].id === id) return presets[i]; return null; }
      if (presetSel) {
        presets.forEach(function (p) { var o = document.createElement("option"); o.value = p.id; o.textContent = p.name; presetSel.appendChild(o); });
      }
      function presetNote(p) {
        var el = $("presetnote"); if (!el) return;
        if (!p) { el.textContent = el.getAttribute("data-default") || ""; return; }
        var d = new Date(p.verified_on + "T12:00:00").toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" });
        el.innerHTML = "Filled from " + esc(p.name) + ", verified on " + esc(d) + ". <a href=\"" + esc(p.source_url) + "\" rel=\"noopener\" target=\"_blank\">Source</a>" +
          (cfg.presetExtra ? " " + esc(cfg.presetExtra(p) || "") : "");
      }
      function render() {
        var v = read(form);
        var m = cfg.compute(v);
        last = m;
        var h = "";
        (m.rows || []).forEach(function (r) { h += '<div class="row' + (r[2] ? " key" : "") + '"><span>' + esc(r[0]) + "</span><b>" + esc(r[1]) + "</b></div>"; });
        if (m.note) h += '<p class="tq-note">' + esc(m.note) + "</p>";
        if (m.checks) {
          h += '<ul class="tq-checks">';
          m.checks.forEach(function (c) { h += '<li class="' + (c.ok ? "ok" : "no") + '"><span class="mk" aria-hidden="true">' + (c.ok ? "✓" : "✕") + '</span><span><b>' + (c.ok ? "Pass" : "Gap") + ":</b> " + esc(c.label) + (c.gap ? '<br><i>' + esc(c.gap) + "</i>" : "") + "</span></li>"; });
          h += "</ul>";
        }
        if (m.html) h += m.html;
        (m.warn || []).forEach(function (w) { h += '<p class="warn">' + esc(w) + "</p>"; });
        res.innerHTML = h;
        var q = new URLSearchParams();
        if (presetSel && presetSel.value !== "custom") q.set("preset", presetSel.value);
        Object.keys(v).forEach(function (k) { q.set(k, v[k]); });
        history.replaceState(null, "", "#" + q.toString());
      }
      function text() {
        var m = last || {}, L = [document.title.split(" | ")[0].split(" — ")[0], ""];
        (m.rows || []).forEach(function (r) { L.push(r[0] + ": " + r[1]); });
        if (m.note) L.push("", m.note);
        (m.checks || []).forEach(function (c) { L.push((c.ok ? "[x] " : "[ ] ") + c.label + (c.gap ? " (" + c.gap + ")" : "")); });
        (m.text || []).forEach(function (t) { L.push(t); });
        if ((m.warn || []).length) { L.push(""); m.warn.forEach(function (w) { L.push("! " + w); }); }
        L.push("", location.href, DISCLAIMER);
        return L.join("\n");
      }
      // Load from hash first, so a shared link reproduces the exact inputs.
      if (location.hash.length > 1) {
        var q = new URLSearchParams(location.hash.slice(1));
        q.forEach(function (val, k) { if (k !== "preset") setVal(form, k, val); });
        if (presetSel && q.get("preset") && byId(q.get("preset"))) { presetSel.value = q.get("preset"); cur = byId(q.get("preset")); presetNote(cur); }
      }
      if (cfg.onLoad) cfg.onLoad(form, render);
      form.addEventListener("input", function (e) {
        if (cur && e.target.name && pmap[e.target.name]) { presetSel.value = "custom"; cur = null; var el = $("presetnote"); if (el) el.textContent = "Edited: you are now using custom values. Verify every rule with your firm."; }
        render();
      });
      form.addEventListener("change", render);
      form.addEventListener("submit", function (e) { e.preventDefault(); });
      if (presetSel) presetSel.addEventListener("change", function () {
        cur = byId(this.value); presetNote(cur);
        if (cur) Object.keys(pmap).forEach(function (k) { var val = pmap[k](cur); if (val !== undefined && val !== null) setVal(form, k, val); });
        if (cfg.onPreset) cfg.onPreset(cur, form);
        render();
      });
      $("copy").addEventListener("click", function () { render(); var b = this; copyText(text(), function (ok) { flash(b, ok ? "Copied" : "Copy failed"); }); });
      $("link").addEventListener("click", function () { render(); var b = this; copyText(location.href, function (ok) { flash(b, ok ? "Link copied" : "Copy failed"); }); });
      render();
      return { render: render, form: form };
    }
  };
})();
