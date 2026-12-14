/* Insight: filter the library by theme, and the monthly subscription form. */
(function () {
  if (!window.__iecoT0) window.__iecoT0 = Date.now();
  'use strict';
  var lib = document.querySelector('.in-lib');
  if (lib) {
    var chips = lib.querySelectorAll('.in-chips button'), cards = lib.querySelectorAll('.in-card'), desc = lib.querySelector('.in-desc');
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    lib.dataset.theme = 'all';
    Array.prototype.forEach.call(chips, function (c) {
      c.addEventListener('click', function () {
        var th = c.dataset.theme;
        Array.prototype.forEach.call(chips, function (o) { o.setAttribute('aria-pressed', String(o === c)); });
        lib.dataset.theme = th; if (desc) desc.textContent = c.dataset.desc || '';
        Array.prototype.forEach.call(cards, function (card) {
          var show = th === 'all' || card.dataset.theme === th;
          card.hidden = !show;
          if (show && !reduce) { card.classList.add('is-out'); requestAnimationFrame(function () { requestAnimationFrame(function () { card.classList.remove('is-out'); }); }); }
        });
      });
    });
  }
  var f = document.querySelector('form[data-sub]');
  if (!f) return;
  var RU = (document.documentElement.lang || '').toLowerCase().indexOf('ru') === 0;
  var err = f.querySelector('.in-err'), ok = f.querySelector('.in-ok'), btn = f.querySelector('button[type="submit"]');
  f.addEventListener('submit', function (e) {
    e.preventDefault(); err.hidden = true;
    var v = function (n) { return (f.elements[n].value || '').trim(); }, bad = [];
    ['first_name', 'last_name', 'company'].forEach(function (n) { if (!v(n)) bad.push(n); });
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(v('email'))) bad.push('email');
    ['first_name', 'last_name', 'company', 'email'].forEach(function (n) { f.elements[n].setAttribute('aria-invalid', String(bad.indexOf(n) >= 0)); });
    if (bad.length || !f.elements.consent.checked) { err.textContent = f.dataset.err; err.hidden = false; if (bad.length) f.elements[bad[0]].focus(); return; }
    btn.disabled = true;
    fetch('https://aaaztuoofxpjszksaqhz.supabase.co/functions/v1/submit-enquiry', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ kind: 'message', persona: 'subscriber', first_name: v('first_name'), last_name: v('last_name'), company: v('company'), email: v('email'),
        message: '', consent: true, website: v('website'), locale: RU ? 'ru' : 'en', source: location.pathname, elapsed: Date.now() - (window.__iecoT0 || Date.now()) }) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.ok) throw new Error(j.error || ''); }); })
      .then(function () { Array.prototype.forEach.call(f.querySelectorAll('.in-fg, .in-consent, button'), function (el) { el.hidden = true; }); ok.hidden = false; })
      .catch(function (x) { err.textContent = (x && x.message) || f.dataset.fail; err.hidden = false; btn.disabled = false; });
  });
})();
