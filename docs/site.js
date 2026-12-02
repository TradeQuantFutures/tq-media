{
  var $ = function (s) { return document.querySelector(s); };
  var menu = $('.menu'), drawer = $('.drawer');
  if (menu) menu.addEventListener('click', function () { drawer.classList.toggle('open'); });

  // A: fleet panel
  var stop = $('#stop'), fleet = $('#fleet'), stopv = $('#stopv');
  function drawFleet() {
    var t = +stop.value; stopv.textContent = t + ' ticks · ' + (t / 4) + ' pts';
    fleet.innerHTML = TQ_ACCOUNTS.map(function (a) {
      var d = tqDecide(a, t, { custMax: 20 });
      return '<div class="row"><div><div class="n">' + a.name + '</div><div class="s">' + a.plan + '</div><div class="why">' + d.reason + '</div></div><div class="qty"><div class="num">' + d.qty + '<small>MNQ</small></div><span class="tag t-' + d.status + '">' + d.status + '</span></div></div>';
    }).join('');
  }
  if (stop && fleet) { stop.addEventListener('input', drawFleet); drawFleet(); }

  // C: decision console
  var cs = $('#cstop'), cf = $('#cfleet'), cl = $('#clog'), csv = $('#cstopv');
  function drawConsole() {
    var t = +cs.value, out = []; csv.textContent = t + ' ticks';
    cf.innerHTML = TQ_ACCOUNTS.map(function (a) {
      var d = tqDecide(a, t, { custMax: 20 }); out.push([a.name, d]);
      return '<div class="ac"><div class="nm">' + a.name + '</div><div class="pl">' + a.plan + '</div><div class="big">' + d.qty + '<small> MNQ</small></div><span class="tag t-' + d.status + '">' + d.status + '</span></div>';
    }).join('');
    cl.innerHTML = out.map(function (o) { var d = o[1]; return '<b>' + o[0] + '</b> → ' + (d.qty > 0 ? '<span class="ok">ALLOW ' + d.qty + '</span>' : '<span class="no">BLOCK</span>') + ' · ' + d.reason; }).join('<br>');
  }
  if (cs && cf) { cs.addEventListener('input', drawConsole); drawConsole(); }
  var steps = document.querySelectorAll('.stp'), si = 0;
  if (steps.length && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    setInterval(function () { steps.forEach(function (e, j) { e.className = 'stp' + (j < si ? ' done' : j === si ? ' on' : ''); }); si = (si + 1) % (steps.length + 2); }, 750);
  }

  // test-log terminal
  var term = $('#term');
  if (term) {
    var lines = ["PASS  worked example capped at firm 50 micros", "PASS  risk per contract 22.00", "PASS  drawdown-limited 22", "PASS  daily-limit-limited 4", "PASS  zero contracts when room < 1 contract", "PASS  firm limit reached blocks", "PASS  floor locks at 50,100", "PASS  stale data blocks", "PASS  duplicate entry blocks", "PASS  lockout holds after recovery same day", "PASS  permanent disable survives new day", "PASS  state round-trips through disk", "PASS  corrupt file loads nothing (=> blocks)", "PASS  200,000 random property cases", "passed 30, failed 0"];
    var i = 0;
    (function tick() { if (i >= lines.length) { i = 0; term.innerHTML = ''; } var l = lines[i++]; term.innerHTML += (l.indexOf('PASS') === 0 ? '<span class="ok">PASS</span>' + l.slice(4) : '<span class="ok">' + l + '</span>') + '<br>'; setTimeout(tick, i >= lines.length ? 2800 : 360); })();
  }

  // email capture: opens the visitor's email app addressed to us (explicit consent, nothing sent silently)
  document.querySelectorAll('form.em').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault(); var v = f.querySelector('input').value;
      location.href = 'mailto:tradequantfutures@gmail.com?subject=' + encodeURIComponent('Send me the Prop Rulebook') + '&body=' + encodeURIComponent('Please send the free Prop Rulebook and Lab notes to: ' + v + '\n\nI agree to receive these emails and can unsubscribe anytime.');
    });
  });

  // start-here quiz
  var quiz = $('#quiz');
  if (quiz) {
    var ans = {};
    quiz.querySelectorAll('.opts').forEach(function (g) {
      g.addEventListener('click', function (e) {
        var b = e.target.closest('button'); if (!b) return;
        g.querySelectorAll('button').forEach(function (x) { x.classList.remove('sel'); }); b.classList.add('sel');
        ans[g.dataset.q] = b.dataset.v; render();
      });
    });
    function render() {
      if (!ans.stage || !ans.accts || !ans.auto) return;
      var r = $('#result'), t, p, href;
      if (ans.auto === 'code') { t = 'Custom NT8 Strategy Build · $499'; p = 'You already have tested rules. We code them in NinjaScript with prop-rule safeguards and deliver for simulation testing first.'; href = 'products.html#build'; }
      else if (ans.stage === 'eval' && ans.accts === '1') { t = 'Start free, then the Prop Eval Risk Kit · $37'; p = 'Run the free Evaluation Planner first. The Risk Kit adds losing-streak survival and your pass-odds estimate.'; href = 'products.html#kit'; }
      else { t = 'Morning Plan · $39'; p = 'Several accounts or funded ones? Morning Plan gives every account its own contracts, lockout and status before the open, using verified firm presets.'; href = 'products.html#plan'; }
      if (ans.auto === 'auto') p += ' Want it automatic inside NinjaTrader? Join the Risk Monitor waitlist as well.';
      r.querySelector('h3').textContent = t; r.querySelector('p').textContent = p; r.querySelector('a').href = href; r.classList.add('show');
    }
  }
}
