/* I'ECO Capital page (fifth edition, 12 Dec 2026).
   A deliberately light script: reveal on scroll, the building and its three lines, the five pillars,
   the rule cards and the register-interest form. The old demo engine (vector.js) no longer loads here. */
(function () {
  'use strict';
  var RU = (document.documentElement.lang || '').toLowerCase().indexOf('ru') === 0;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var each = function (l, f) { Array.prototype.forEach.call(l, f); };

  /* ---- reveal on scroll ---- */
  document.documentElement.classList.add('vx-anim');
  var RV = '.vx-reveal, [data-rv], .ax';
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } });
    }, { threshold: 0.12 });
    each(document.querySelectorAll(RV), function (el) { io.observe(el); });
  } else {
    each(document.querySelectorAll(RV), function (el) { el.classList.add('is-in'); });
  }

  /* ---- the building: read it floor by floor, or follow one of three lines ---- */
  var ax = document.querySelector('[data-ax]');
  if (ax) {
    var tabs = ax.querySelectorAll('.ax-tabs button');
    var floors = ax.querySelectorAll('.ax-fl'), labs = ax.querySelectorAll('.ax-lab'), nodes = ax.querySelectorAll('.ax-node'), cards = ax.querySelectorAll('.ax-dir li');
    var setView = function (v) {
      ax.dataset.view = v;
      each(tabs, function (t) { t.setAttribute('aria-pressed', String(t.dataset.axv === v)); });
      var lit = (ax.getAttribute('data-lit-' + v) || '').split(';'), nl = (ax.getAttribute('data-nodes-' + v) || '').split(';');
      each(floors, function (f) { f.classList.toggle('lit', lit.indexOf(f.dataset.fl) >= 0); f.classList.remove('hot'); });
      each(labs, function (l) { l.classList.toggle('lit', lit.indexOf(l.dataset.fl) >= 0); l.classList.remove('hot'); });
      each(nodes, function (n) { n.classList.toggle('lit', nl.indexOf(n.dataset.node) >= 0); });
      each(cards, function (c) { c.classList.remove('hot'); });
      var g = ax.querySelector('.ax-view[data-axv="' + v + '"]');
      if (g) { g.classList.remove('run'); void g.getBoundingClientRect(); g.classList.add('run'); }
    };
    each(tabs, function (t) { t.addEventListener('click', function () { setView(t.dataset.axv); }); });
    /* on a narrow screen the drawing scrolls sideways: start with the building itself in view */
    var dr = ax.querySelector('.ax-draw');
    if (dr && dr.scrollWidth > dr.clientWidth + 4) dr.scrollLeft = (dr.scrollWidth - dr.clientWidth) * 0.46;
    /* a floor and its entry in the directory answer to each other */
    var hot = function (k, on) {
      if (ax.dataset.view !== 'building') return;
      each(floors, function (f) { if (f.dataset.fl === k) f.classList.toggle('hot', on); });
      each(labs, function (l) { if (l.dataset.fl === k) l.classList.toggle('hot', on); });
      each(cards, function (c) { if (c.dataset.fl === k) c.classList.toggle('hot', on); });
    };
    var wire = function (el) {
      var k = el.dataset.fl;
      el.addEventListener('mouseenter', function () { hot(k, true); }); el.addEventListener('mouseleave', function () { hot(k, false); });
      el.addEventListener('focus', function () { hot(k, true); }); el.addEventListener('blur', function () { hot(k, false); });
    };
    each(floors, wire); each(cards, wire);
    each(floors, function (f) {
      var go = function () { if (ax.dataset.view !== 'building') setView('building'); var c = ax.querySelector('.ax-dir li[data-fl="' + f.dataset.fl + '"]'); if (c && c.scrollIntoView && window.innerWidth < 1021) c.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' }); hot(f.dataset.fl, true); };
      f.addEventListener('click', go);
      f.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
    });
  }

  /* ---- why I'ECO Capital: five pillars, advancing on their own until someone takes over ---- */
  var wy = document.querySelector('[data-wy]');
  if (wy) {
    var wt = wy.querySelectorAll('[role="tab"]'), wp = wy.querySelectorAll('.wy-pane'), cur = 0, timer = null, DUR = 9000;
    var show = function (i, focus) {
      cur = (i + wt.length) % wt.length;
      each(wt, function (t, k) { var on = k === cur; t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1; if (on && focus) t.focus(); if (on && t.scrollIntoView && window.innerWidth < 1021 && focus !== undefined) t.scrollIntoView({ inline: 'center', block: 'nearest' }); });
      each(wp, function (p, k) { var on = k === cur; p.hidden = !on; p.classList.toggle('on', on); });
    };
    var stop = function () { if (timer) clearInterval(timer); timer = null; wy.classList.remove('auto'); };
    var start = function () { if (reduce || timer || window.innerWidth < 1021) return; wy.style.setProperty('--wy-t', DUR + 'ms'); wy.classList.add('auto'); timer = setInterval(function () { if (!wy.classList.contains('hold')) show(cur + 1); }, DUR); };
    each(wt, function (t, k) {
      t.addEventListener('click', function () { stop(); show(k, false); });
      t.addEventListener('keydown', function (e) {
        var d = (e.key === 'ArrowDown' || e.key === 'ArrowRight') ? 1 : (e.key === 'ArrowUp' || e.key === 'ArrowLeft') ? -1 : 0;
        if (d) { e.preventDefault(); stop(); show(cur + d, true); }
      });
    });
    wy.addEventListener('mouseenter', function () { wy.classList.add('hold'); }); wy.addEventListener('mouseleave', function () { wy.classList.remove('hold'); });
    wy.addEventListener('focusin', function () { wy.classList.add('hold'); }); wy.addEventListener('focusout', function () { wy.classList.remove('hold'); });
    if ('IntersectionObserver' in window) { new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) start(); else if (timer) { clearInterval(timer); timer = null; } }); }, { threshold: 0.35 }).observe(wy); }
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
          message: 'I’ECO Capital seed partner registration.' + (F['note'].value.trim() ? '\n\n' + F['note'].value.trim() : ''), details: details, consent: true, website: F['website'].value, locale: RU ? 'ru' : 'en', source: location.pathname })
      }).then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.ok) throw new Error(j.error || ''); }); })
        .then(function () { sf.hidden = true; var d = sf.parentNode.querySelector('[data-done]'); if (d) d.hidden = false; })
        .catch(function (x) { err.textContent = (x && x.message) || M.fail; err.hidden = false; })
        .finally(function () { btn.disabled = false; btn.textContent = M.send; });
    });
  }
})();
