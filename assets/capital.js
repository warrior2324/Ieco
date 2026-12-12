/* I'ECO Capital page (fourth edition, 12 Dec 2026).
   A deliberately light script: reveal on scroll, the building's three views, the rule cards,
   and the register-interest form. The old demo engine (vector.js) no longer loads here. */
(function () {
  'use strict';
  var RU = (document.documentElement.lang || '').toLowerCase().indexOf('ru') === 0;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var each = function (l, f) { Array.prototype.forEach.call(l, f); };

  /* ---- reveal on scroll ---- */
  document.documentElement.classList.add('vx-anim');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } });
    }, { threshold: 0.18 });
    each(document.querySelectorAll('.vx-reveal, .jn, .rl-grid, .cp-cols, .cp-rep, .cp-steps, .bl'), function (el) { io.observe(el); });
  } else {
    each(document.querySelectorAll('.vx-reveal, .jn, .rl-grid, .cp-cols, .cp-rep, .cp-steps, .bl'), function (el) { el.classList.add('is-in'); });
  }

  /* ---- the building: three views ---- */
  var bl = document.querySelector('[data-bl]');
  if (bl) {
    var tabs = bl.querySelectorAll('[data-bview]');
    var rooms = bl.querySelectorAll('.bl-room, .bl-rl');
    var setView = function (v) {
      bl.dataset.view = v;
      each(tabs, function (t) { if (t.tagName === 'BUTTON') t.setAttribute('aria-pressed', String(t.dataset.bview === v)); });
      var lit = (bl.getAttribute('data-lit-' + v) || '').split(';');
      each(rooms, function (r) { r.classList.toggle('lit', lit.indexOf(r.dataset.room) >= 0); });
      /* restart the line's draw */
      var g = bl.querySelector('.bl-view[data-bview="' + v + '"]');
      if (g) { g.classList.remove('run'); void g.getBoundingClientRect(); g.classList.add('run'); }
    };
    each(tabs, function (t) { if (t.tagName === 'BUTTON') t.addEventListener('click', function () { setView(t.dataset.bview); }); });
    setView('capital');
  }

  /* ---- the rules: turn a card over ---- */
  each(document.querySelectorAll('.rl-c'), function (b) {
    b.addEventListener('click', function () {
      var on = b.getAttribute('aria-expanded') === 'true';
      b.setAttribute('aria-expanded', String(!on));
    });
  });

  /* ---- register interest ---- */
  var sf = document.querySelector('form[data-seed]');
  if (sf) {
    var M = RU ? { cat: 'Пожалуйста, выберите подходящую вам категорию.', req: 'Пожалуйста, заполните отмеченные поля.', mail: 'Пожалуйста, укажите корректный адрес электронной почты.', conf: 'Пожалуйста, подтвердите категорию, чтобы продолжить.', sending: 'Отправка…', send: 'Оставить заявку', fail: 'Не удалось отправить. Пожалуйста, напишите на service@iecoinfo.com.' }
      : { cat: 'Please choose the category that applies to you.', req: 'Please complete the highlighted fields.', mail: 'Please enter a valid email.', conf: 'Please confirm your category to continue.', sending: 'Sending…', send: 'Register interest', fail: 'We could not send this. Please email service@iecoinfo.com.' };
    var err = sf.querySelector('.form-error'), btn = sf.querySelector('.submit');
    var label = function (el) { var l = sf.querySelector('label[for="' + el.id + '"]'); return l ? l.childNodes[0].textContent.trim() : el.name; };
    var shown = function (el) { return el.tagName === 'SELECT' ? el.options[el.selectedIndex].text : el.value.trim(); };
    sf.addEventListener('submit', function (e) {
      e.preventDefault(); err.hidden = true;
      var F = sf.elements, bad = [];
      ['name', 'org', 'email', 'type', 'country', 'interest', 'step'].forEach(function (n) { var el = F[n]; var ok = !!el.value.trim() && (n !== 'email' || /^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(el.value.trim())); el.setAttribute('aria-invalid', String(!ok)); if (!ok) bad.push(el); });
      var cat = sf.querySelector('[name="investor-type"]:checked');
      var msg = bad.length ? (bad.length === 1 && bad[0].name === 'email' ? M.mail : M.req) : !cat ? M.cat : !F['confirm'].checked ? M.conf : '';
      if (msg) { err.textContent = msg; err.hidden = false; if (bad[0]) bad[0].focus(); return; }
      var parts = F['name'].value.trim().split(/\s+/), first = parts.shift(), lastn = parts.join(' ') || '-';
      var details = {}; ['type', 'country', 'interest', 'step'].forEach(function (n) { details[label(F[n])] = shown(F[n]); });
      details[RU ? 'Категория' : 'Investor category'] = cat.value;
      btn.disabled = true; btn.textContent = M.sending;
      fetch('https://aaaztuoofxpjszksaqhz.supabase.co/functions/v1/submit-enquiry', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ kind: 'message', persona: 'seed_investor', first_name: first, last_name: lastn, company: F['org'].value.trim(), email: F['email'].value.trim(), phone: F['phone'].value.trim(),
          message: 'I’ECO Capital founding partner registration.' + (F['note'].value.trim() ? '\n\n' + F['note'].value.trim() : ''), details: details, consent: true, website: F['website'].value, locale: RU ? 'ru' : 'en', source: location.pathname })
      }).then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.ok) throw new Error(j.error || ''); }); })
        .then(function () { sf.hidden = true; var d = sf.parentNode.querySelector('[data-done]'); if (d) d.hidden = false; })
        .catch(function (x) { err.textContent = (x && x.message) || M.fail; err.hidden = false; })
        .finally(function () { btn.disabled = false; btn.textContent = M.send; });
    });
  }
})();
