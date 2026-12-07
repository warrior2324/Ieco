/* VECTOR page: scroll reveals, the platform walkthrough, the stress test, the portal preview and the seed form. */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var each = function (l, f) { Array.prototype.forEach.call(l, f); };
  var io = function (els, fn, opts) {
    if (!('IntersectionObserver' in window)) { each(els, function (e) { fn(e, true); }); return; }
    var o = new IntersectionObserver(function (es) { es.forEach(function (e) { fn(e.target, e.isIntersecting, o); }); }, opts || { threshold: 0.18 });
    each(els, function (e) { o.observe(e); });
  };

  /* ---- reveals ---- */
  if (!reduce) document.documentElement.classList.add('vx-anim');
  io(document.querySelectorAll('.vx-reveal, .vx-hero'), function (el, on, o) { if (on) { el.classList.add('is-in'); if (o) o.unobserve(el); } }, { threshold: 0.15, rootMargin: '0px 0px -8% 0px' });

  /* ---- the platform walkthrough: one idea moves from evidence to record, then starts again ---- */
  var flow = document.querySelector('.flow');
  if (flow) {
    var parts = flow.querySelectorAll('.f-in'), typeEl = flow.querySelector('.flow-type'), full = typeEl.dataset.text;
    var step = 0, timer = 0, typer = 0;
    var show = function (n) {
      step = n;
      each(parts, function (p) { p.classList.toggle('on', Number(p.dataset.step) <= n); });
      each(flow.querySelectorAll('.flow-link'), function (l, k) { l.classList.toggle('on', (k === 0 && n >= 2) || (k === 1 && n >= 3)); });
      if (n === 2) {
        clearInterval(typer); typeEl.textContent = ''; var i = 0;
        if (reduce) typeEl.textContent = full;
        else typer = setInterval(function () { i += 2; typeEl.textContent = full.slice(0, i); if (i >= full.length) clearInterval(typer); }, 28);
      }
      if (n === 0) { clearInterval(typer); typeEl.textContent = ''; }
    };
    var run = function () {
      if (timer) return;
      if (reduce) { show(5); typeEl.textContent = full; return; }
      var seq = [1, 2, 3, 4, 5, 5, 0], k = 0;
      show(1);
      timer = setInterval(function () { k = (k + 1) % seq.length; show(seq[k]); }, 1900);
    };
    var stop = function () { clearInterval(timer); timer = 0; };
    io([flow], function (el, on) { if (on) run(); else stop(); }, { threshold: 0.3 });
  }

  /* ---- portal preview tabs ---- */
  var pv = document.querySelector('.pv');
  if (pv) {
    var navs = pv.querySelectorAll('.pv-nav'), views = pv.querySelectorAll('.pv-view');
    each(navs, function (b) {
      b.addEventListener('click', function () {
        each(navs, function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        each(views, function (v) { var on = v.dataset.v === b.dataset.v; v.hidden = !on; if (on) { v.classList.remove('is-in'); void v.offsetWidth; v.classList.add('is-in'); } });
      });
    });
  }

  /* ---- stress test ----
     An example futures book, stylised scenario moves (percentage price changes), and VECTOR's rules:
     volatility sizing, exposure caps on correlated themes, and a daily loss limit that de-risks the desk
     once reached (it cannot act on an overnight gap, which is why sizing is set before the event). */
  var st = document.getElementById('stress');
  if (st) {
    var BOOK = [
      { k: 'eq', n: 'Long equity index futures', w: 0.35, vol: 0.70, theme: 'risk' },
      { k: 'rates', n: 'Short government bond futures', w: -0.25, vol: 0.90, theme: 'rates' },
      { k: 'fx', n: 'Long US dollar futures', w: 0.15, vol: 0.90, theme: 'fx' },
      { k: 'energy', n: 'Long energy futures', w: 0.15, vol: 0.65, theme: 'risk' },
      { k: 'metals', n: 'Long gold futures', w: 0.10, vol: 0.85, theme: 'haven' }
    ];
    var SCEN = {
      gfc: { eq: -9, rates: 2, fx: 3, energy: -8, metals: -3, gap: false, t: 'A one-day crash in equities and energy, with bonds rallying.' },
      covid: { eq: -12, rates: 1.5, fx: 2, energy: -10, metals: -4, gap: false, t: 'A broad sell-off as markets price a sudden economic stop.' },
      rates: { eq: -4, rates: -2.5, fx: 1.5, energy: 3, metals: -2, gap: false, t: 'Bonds and equities fall together as interest rates jump.' },
      gap: { eq: -2, rates: 0.5, fx: 0.5, energy: -12, metals: 1, gap: true, t: 'Oil reopens sharply lower after an overnight event, before anyone can trade.' }
    };
    var scen = 'gfc', gross = 100, limit = 2;
    var $ = function (id) { return document.getElementById(id); };
    var fmt = function (x) { return (x < 0 ? '−' : x > 0 ? '+' : '') + Math.abs(x).toFixed(1) + '%'; };
    $('st-book').innerHTML = BOOK.map(function (b) { return '<li><span>' + b.n + '</span><b data-k="' + b.k + '"></b></li>'; }).join('');
    function calc() {
      var sc = SCEN[scen], g = gross / 100, raw = 0, vec = 0, sizedGross = 0, riskOn = 0;
      var sized = BOOK.map(function (b) {
        var w = b.w * g, ws = w * b.vol;                       // volatility sizing
        ws = Math.max(-0.30, Math.min(0.30, ws));             // per-market cap: 30% of capital
        return { b: b, w: w, ws: ws };
      });
      sized.forEach(function (x) { if (x.b.theme === 'risk') riskOn += Math.abs(x.ws); });
      var themeScale = riskOn > 0.40 ? 0.40 / riskOn : 1;     // correlated themes cap: 40% of capital
      sized.forEach(function (x) {
        if (x.b.theme === 'risk') x.ws *= themeScale;
        raw += x.w * sc[x.b.k]; vec += x.ws * sc[x.b.k]; sizedGross += Math.abs(x.ws);
      });
      var hit = false, final = vec;
      if (vec < -limit) {
        if (sc.gap) { hit = false; final = vec; }               // a gap opens beyond the limit: nothing to act on
        else { hit = true; final = -(limit + 0.3); }          // de-risked at the limit, with a little slippage
      }
      return { raw: raw, vec: final, preLimit: vec, sizedGross: sizedGross * 100, themeScale: themeScale, hit: hit, gap: sc.gap && vec < -limit, sized: sized };
    }
    function render() {
      var r = calc(), MAX = 14;
      $('st-raw').textContent = fmt(r.raw); $('st-vec').textContent = fmt(r.vec);
      $('st-raw-bar').style.width = Math.min(100, Math.abs(Math.min(0, r.raw)) / MAX * 100) + '%';
      $('st-vec-bar').style.width = Math.min(100, Math.abs(Math.min(0, r.vec)) / MAX * 100) + '%';
      $('st-raw-bar').classList.toggle('gain', r.raw > 0); $('st-vec-bar').classList.toggle('gain', r.vec > 0);
      $('st-limit-mark').style.left = (limit / MAX * 100) + '%';
      $('st-gross-o').textContent = gross + '%'; $('st-limit-o').textContent = limit.toFixed(1) + '%';
      r.sized.forEach(function (x) { var el = st.querySelector('[data-k="' + x.b.k + '"]'); el.textContent = Math.round(Math.abs(x.w) * 100) + '% → ' + Math.round(Math.abs(x.ws) * 100) + '%'; });
      var flags = [];
      flags.push(['ok', 'Positions sized to volatility: gross exposure ' + gross + '% → ' + Math.round(r.sizedGross) + '%']);
      flags.push([r.themeScale < 1 ? 'ok' : 'idle', r.themeScale < 1 ? 'Correlated themes capped: equities and energy held to 40% combined' : 'Correlated themes within their 40% cap']);
      if (r.hit) flags.push(['warn', 'Daily loss limit reached at ' + fmt(-limit) + ': the desk de-risks automatically']);
      else if (r.gap) flags.push(['bad', 'Overnight gap: the market opened beyond the limit, so the loss limit had nothing to act on']);
      else flags.push(['idle', 'Daily loss limit not reached']);
      flags.push(['idle', 'Drawdown circuit breaker armed at ' + fmt(-limit * 3) + ' from peak (three times the daily limit in this example)']);
      $('st-flags').innerHTML = flags.map(function (f) { return '<li class="' + f[0] + '">' + f[1] + '</li>'; }).join('');
      $('st-explain').textContent = SCEN[scen].t + (r.gap ? ' Here, only the position sizes set before the event protect the portfolio, which is why VECTOR stress-tests against gaps in advance.' : (r.hit ? ' The rules cut the loss at the limit you set.' : ' Sizing and caps keep the move inside the limit.'));
      st.classList.remove('pulse'); void st.offsetWidth; st.classList.add('pulse');
    }
    each(st.querySelectorAll('.st-scen button'), function (b) {
      b.addEventListener('click', function () { scen = b.dataset.s; each(st.querySelectorAll('.st-scen button'), function (x) { x.setAttribute('aria-pressed', String(x === b)); }); render(); });
    });
    $('st-gross').addEventListener('input', function (e) { gross = Number(e.target.value); render(); });
    $('st-limit').addEventListener('input', function (e) { limit = Number(e.target.value); render(); });
    render();
  }

  /* ---- seed partners: register interest (stored, and emailed to the team when email is configured) ---- */
  var sf = document.querySelector('form[data-seed]');
  if (sf) {
    var err = sf.querySelector('.form-error'), btn = sf.querySelector('.submit');
    sf.addEventListener('submit', function (e) {
      e.preventDefault(); err.hidden = true;
      var cat = sf.querySelector('[name="investor-type"]:checked'), F = sf.elements, name = F['name'].value.trim(), org = F['org'].value.trim(), email = F['email'].value.trim();
      var msg = !cat ? 'Please choose the category that applies to you.' : (!name || !org) ? 'Please enter your name and organisation.' : !/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(email) ? 'Please enter a valid email.' : !F['confirm'].checked ? 'Please confirm your category to continue.' : '';
      if (msg) { err.textContent = msg; err.hidden = false; return; }
      var parts = name.split(/\s+/), first = parts.shift(), last = parts.join(' ') || '-';
      btn.disabled = true; btn.textContent = 'Sending…';
      fetch('https://aaaztuoofxpjszksaqhz.supabase.co/functions/v1/submit-enquiry', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ kind: 'message', persona: 'lender_investor', first_name: first, last_name: last, company: org, email: email,
          message: 'VECTOR seed partner interest. Investor category: ' + cat.value + '.', consent: true, website: F['website'].value, locale: 'en', source: location.pathname })
      }).then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.ok) throw new Error(j.error || ''); }); })
        .then(function () { sf.hidden = true; var d = sf.parentNode.querySelector('[data-done]'); if (d) d.hidden = false; })
        .catch(function (x) { err.textContent = (x && x.message) || 'We could not send this. Please email service@iecoinfo.com.'; err.hidden = false; })
        .finally(function () { btn.disabled = false; btn.textContent = 'Send'; });
    });
  }
})();
