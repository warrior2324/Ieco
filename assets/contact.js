/* I'ECO contact sheet: send a message, or book an introductory call in a free 30-minute slot.
   Works on any page with a .cx block. Slots come from the submit-enquiry edge function (UK time). */
(function () {
  if (!window.__iecoT0) window.__iecoT0 = Date.now();
  'use strict';
  var ENDPOINT = 'https://aaaztuoofxpjszksaqhz.supabase.co/functions/v1/submit-enquiry';
  var TZ = 'Europe/London';
  var RU = (document.documentElement.lang || '').toLowerCase().indexOf('ru') === 0;
  var LOC = RU ? 'ru-RU' : 'en-GB';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var T = RU ? {
    req: 'Обязательное поле', email: 'Введите корректный email', pick: 'Выберите вариант', consent: 'Подтвердите согласие, чтобы продолжить',
    slot: 'Выберите день и время', fix: 'Пожалуйста, заполните отмеченные поля.', sending: 'Отправка…',
    send: 'Отправить сообщение', book: 'Забронировать звонок', fail: 'Не удалось отправить. Попробуйте ещё раз или напишите на service@iecoholdings.com.',
    loading: 'Загружаем свободное время…', none: 'Свободного времени нет. Пожалуйста, отправьте сообщение.', noload: 'Не удалось загрузить расписание. Пожалуйста, отправьте сообщение.',
    uk: 'по Лондону', yours: 'по вашему времени', chosen: 'Выбрано: ',
    doneMsgT: 'Спасибо', doneMsgP: 'Ваше сообщение получено. Менеджер ответит на ',
    doneBookT: 'Звонок забронирован', doneBookP: 'Ждем разговора с вами: ', doneBookP2: '. Детали подключения придут на ',
    ref: 'Номер обращения', again: 'Отправить ещё одно'
  } : {
    req: 'Required', email: 'Enter a valid email', pick: 'Please select an option', consent: 'Please confirm to continue',
    slot: 'Choose a day and a time', fix: 'Please complete the highlighted fields.', sending: 'Sending…',
    send: 'Send message', book: 'Book this call', fail: 'We could not send this. Please try again or email service@iecoholdings.com.',
    loading: 'Loading available times…', none: 'No times are available at the moment. Please send us a message instead.', noload: 'We could not load the calendar. Please send us a message instead.',
    uk: 'UK time', yours: 'your time', chosen: 'Selected: ',
    doneMsgT: 'Thank you', doneMsgP: 'Your message has reached our team. A relationship manager will reply to ',
    doneBookT: 'Your call is booked', doneBookP: 'We look forward to speaking with you on ', doneBookP2: '. The dial-in details will be sent to ',
    ref: 'Reference', again: 'Send another'
  };
  var each = function (l, f) { Array.prototype.forEach.call(l, f); };
  var fmt = function (opts) { return new Intl.DateTimeFormat(LOC, Object.assign({ timeZone: TZ }, opts)); };
  var dayKey = fmt({ year: 'numeric', month: '2-digit', day: '2-digit' });
  var dayWk = fmt({ weekday: 'short' }), dayNum = fmt({ day: 'numeric' }), dayMon = fmt({ month: 'short' });
  var timeUK = fmt({ hour: '2-digit', minute: '2-digit', hour12: false });
  var longDay = fmt({ weekday: 'long', day: 'numeric', month: 'long' }), monthY = fmt({ month: 'long', year: 'numeric' });
  var longUK = fmt({ weekday: 'long', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit', hour12: false });
  var localTZ = (function () { try { return Intl.DateTimeFormat().resolvedOptions().timeZone; } catch (e) { return TZ; } })();
  var timeLocal = new Intl.DateTimeFormat(LOC, { hour: '2-digit', minute: '2-digit', hour12: false });
  var slotsPromise = null;
  function loadSlots() {
    if (!slotsPromise) slotsPromise = fetch(ENDPOINT + '?slots=1', { method: 'GET' }).then(function (r) { if (!r.ok) throw new Error('slots'); return r.json(); });
    return slotsPromise;
  }

  each(document.querySelectorAll('.cx'), function (cx) {
    var form = cx.querySelector('.cx-form'), done = cx.querySelector('.cx-done');
    var tabs = cx.querySelectorAll('.cx-tab'), msgBox = cx.querySelector('.cx-msg'), bookBox = cx.querySelector('.cx-book');
    var daysEl = cx.querySelector('.cx-days'), timesEl = cx.querySelector('.cx-times'), pickEl = cx.querySelector('.cx-pick'), stateEl = cx.querySelector('.cx-state');
    var errBox = cx.querySelector('.form-error'), btn = cx.querySelector('.cx-submit');
    var mode = 'message', byDay = {}, dayOrder = [], day = '', slot = '', restoring = false;
    var q = function (n) { return form.querySelector('[name="' + n + '"]'); };

    function setMode(m, focus) {
      mode = m;
      each(tabs, function (t) { var on = t.dataset.mode === m; t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1; });
      cx.classList.toggle('is-booking', m === 'booking');
      msgBox.hidden = m !== 'message'; bookBox.hidden = m !== 'booking';
      btn.textContent = m === 'booking' ? T.book : T.send;
      errBox.hidden = true;
      if (m === 'booking') renderSlots();
      if (focus) tabs[m === 'booking' ? 1 : 0].focus();
    }
    each(tabs, function (t, k) {
      t.addEventListener('click', function () { setMode(t.dataset.mode); });
      t.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); setMode(k ? 'message' : 'booking', true); } });
    });

    function renderSlots() {
      if (dayOrder.length || restoring) return;
      stateEl.textContent = T.loading; stateEl.hidden = false;
      loadSlots().then(function (j) {
        byDay = {}; dayOrder = [];
        (j.slots || []).forEach(function (iso) {
          var k = dayKey.format(new Date(iso));
          if (!byDay[k]) { byDay[k] = []; dayOrder.push(k); }
          byDay[k].push(iso);
        });
        if (!dayOrder.length) { stateEl.textContent = T.none; return; }
        stateEl.hidden = true;
        if (cx.classList.contains('ca')) {
          /* Connect: a proper calendar, Monday to Friday, with the month above it */
          var wdIdx = new Intl.DateTimeFormat('en-GB', { timeZone: TZ, weekday: 'short' }), names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'];
          var head = names.map(function (n, i) { var ref = new Date(Date.UTC(2024, 0, 1 + i, 12)); return '<span class="cx-wd">' + dayWk.format(ref) + '</span>'; }).join('');
          var cells = '', first = names.indexOf(wdIdx.format(new Date(byDay[dayOrder[0]][0])));
          for (var b = 0; b < first; b++) cells += '<span class="cx-day cx-day--x"></span>';
          dayOrder.forEach(function (k) {
            var d = new Date(byDay[k][0]);
            cells += '<button type="button" class="cx-day" data-day="' + k + '" aria-pressed="false" aria-label="' + longDay.format(d) + '"><span class="cx-day-n">' + dayNum.format(d) + '</span><span class="cx-day-m">' + dayMon.format(d) + '</span></button>';
          });
          daysEl.innerHTML = '<div class="cx-cal-h">' + head + '</div><div class="cx-cal-g">' + cells + '</div>';
          var mEl = cx.querySelector('.cx-month'); if (mEl) mEl.textContent = monthY.format(new Date(byDay[dayOrder[0]][0]));
        } else {
        daysEl.innerHTML = dayOrder.map(function (k) {
          var d = new Date(byDay[k][0]);
          return '<button type="button" class="cx-day" data-day="' + k + '" aria-pressed="false"><span class="cx-day-w">' + dayWk.format(d) + '</span><span class="cx-day-n">' + dayNum.format(d) + '</span><span class="cx-day-m">' + dayMon.format(d) + '</span></button>';
        }).join('');
        }
        pickDay(dayOrder[0]);
      }).catch(function () { stateEl.textContent = T.noload; stateEl.hidden = false; });
    }
    function pickDay(k) {
      day = k;
      each(daysEl.querySelectorAll('.cx-day'), function (b) { b.setAttribute('aria-pressed', String(b.dataset.day === k)); });
      timesEl.innerHTML = byDay[k].map(function (iso) {
        return '<button type="button" class="cx-time" data-slot="' + iso + '" aria-pressed="' + (iso === slot) + '">' + timeUK.format(new Date(iso)) + '</button>';
      }).join('');
      timesEl.classList.remove('is-in'); void timesEl.offsetWidth; if (!reduce) timesEl.classList.add('is-in');
      var dl = cx.querySelector('.cx-dayl'); if (dl) dl.textContent = longDay.format(new Date(byDay[k][0]));
    }
    function pickSlot(iso) {
      slot = iso;
      each(timesEl.querySelectorAll('.cx-time'), function (b) { b.setAttribute('aria-pressed', String(b.dataset.slot === iso)); });
      var d = new Date(iso), txt = longUK.format(d) + ' ' + T.uk;
      if (localTZ !== TZ && timeLocal.format(d) !== timeUK.format(d)) txt += ' (' + timeLocal.format(d) + ' ' + T.yours + ')';
      pickEl.textContent = T.chosen + txt; pickEl.hidden = false;
      setErr('slot', '');
    }
    daysEl.addEventListener('click', function (e) { var b = e.target.closest('.cx-day'); if (b) pickDay(b.dataset.day); });
    timesEl.addEventListener('click', function (e) { var b = e.target.closest('.cx-time'); if (b) pickSlot(b.dataset.slot); });

    function setErr(name, msg) {
      var el = form.querySelector('[data-err="' + name + '"]'); if (el) el.textContent = msg;
      var f = q(name); if (f) { f.setAttribute('aria-invalid', msg ? 'true' : 'false'); if (f.closest('.ef')) f.closest('.ef').classList.toggle('has-err', !!msg); }
    }
    each(form.querySelectorAll('input, select, textarea'), function (el) {
      var clear = function () { if (el.name) setErr(el.name, ''); };
      el.addEventListener('input', clear); el.addEventListener('change', clear);
    });
    var val = function (n) {
      var f = q(n); if (!f) return '';
      if (f.type === 'radio') { f = form.querySelector('[name="' + n + '"]:checked'); return f ? f.value : ''; }
      return (f.value || '').trim();
    };
    // Connect page: the audience tiles choose which details to ask for and what happens next.
    var nextEl = form.querySelector('.ca-next span');
    function syncAudience() {
      var p = val('persona');
      each(form.querySelectorAll('.ca-d'), function (fs) { fs.hidden = fs.dataset.for !== p; });
      var on = form.querySelector('[name="persona"]:checked');
      if (nextEl && on) nextEl.textContent = on.dataset.next || '';
    }
    each(form.querySelectorAll('input[name="persona"][type="radio"]'), function (r) { r.addEventListener('change', function () { setErr('persona', ''); syncAudience(); }); });
    (function () { var m = /[?&]for=([a-z_]+)/.exec(location.search); if (!m) return; var map = { seed: 'seed_investor', bank: 'financial_institution', lender: 'lender_investor', company: 'corporate_client', client: 'existing_client' }; var r = form.querySelector('input[name="persona"][value="' + (map[m[1]] || m[1]) + '"]'); if (r) r.checked = true; })();
    syncAudience();
    function details() {
      var out = {}, p = val('persona');
      each(form.querySelectorAll('.ca-d[data-for="' + p + '"] [data-detail]'), function (el) { if (el.value) out[el.dataset.detail] = el.value; });
      if (mode === 'booking') each(form.querySelectorAll('.cx-book [data-detail]'), function (el) { if (el.value) out[el.dataset.detail] = el.options ? el.options[el.selectedIndex].text : el.value; });
      return out;
    }
    function validate() {
      var bad = [];
      ['first_name', 'last_name', 'company'].forEach(function (n) { if (!val(n)) { setErr(n, T.req); bad.push(n); } });
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(val('email'))) { setErr('email', T.email); bad.push('email'); }
      if (!val('persona')) { setErr('persona', T.pick); bad.push('persona'); }
      if (mode === 'message' && val('message').length < 2) { setErr('message', T.req); bad.push('message'); }
      if (mode === 'booking' && !slot) { setErr('slot', T.slot); bad.push('slot'); }
      if (!q('consent').checked) { setErr('consent', T.consent); bad.push('consent'); }
      return bad;
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault(); errBox.hidden = true;
      var bad = validate();
      if (bad.length) {
        errBox.textContent = T.fix; errBox.hidden = false;
        var first = q(bad[0]) || form.querySelector('[data-err="' + bad[0] + '"]');
        if (first && first.focus) first.focus();
        return;
      }
      var payload = {
        kind: mode, first_name: val('first_name'), last_name: val('last_name'), email: val('email'), company: val('company'),
        phone: val('phone'), persona: val('persona'), message: mode === 'message' ? val('message') : val('topic'), slot: mode === 'booking' ? slot : '',
        consent: true, website: val('website'), locale: RU ? 'ru' : 'en', source: location.pathname, details: details(), elapsed: Date.now() - (window.__iecoT0 || Date.now())
      };
      btn.disabled = true; btn.textContent = T.sending; form.setAttribute('aria-busy', 'true');
      fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
        .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, status: r.status, j: j }; }); })
        .then(function (res) {
          if (res.status === 409) { slotsPromise = null; dayOrder = []; slot = ''; pickEl.hidden = true; renderSlots(); }
          if (!res.ok || !res.j.ok) throw new Error((res.j && res.j.error) || T.fail);
          showDone(payload, res.j);
        })
        .catch(function (err) { errBox.textContent = (err && err.message && !/fetch|network/i.test(err.message)) ? err.message : T.fail; errBox.hidden = false; })
        .finally(function () { btn.disabled = false; btn.textContent = mode === 'booking' ? T.book : T.send; form.removeAttribute('aria-busy'); });
    });

    function showDone(p, j) {
      var b = p.kind === 'booking';
      done.querySelector('.cx-done-t').textContent = (b ? T.doneBookT : T.doneMsgT) + (b ? '' : ', ' + p.first_name) + '.';
      var body = done.querySelector('.cx-done-p'); body.textContent = '';
      if (b) {
        body.appendChild(document.createTextNode(T.doneBookP));
        var w = document.createElement('b'); w.textContent = longUK.format(new Date(j.slot || p.slot)) + ' ' + T.uk; body.appendChild(w);
        body.appendChild(document.createTextNode(T.doneBookP2));
      } else body.appendChild(document.createTextNode(T.doneMsgP));
      var em = document.createElement('b'); em.textContent = p.email; body.appendChild(em); body.appendChild(document.createTextNode('.'));
      done.querySelector('.cx-done-ref').textContent = j.reference ? T.ref + ' ' + j.reference : '';
      form.hidden = true; cx.querySelector('.cx-tabs').hidden = true; done.hidden = false; done.focus();
    }
    done.querySelector('.cx-again').addEventListener('click', function () {
      form.reset(); syncAudience(); slot = ''; pickEl.hidden = true; slotsPromise = null; dayOrder = []; daysEl.innerHTML = ''; timesEl.innerHTML = '';
      done.hidden = true; form.hidden = false; cx.querySelector('.cx-tabs').hidden = false; setMode(mode); q('first_name').focus();
    });

    // "Book a call" links elsewhere point here with #book
    function fromHash() {
      if (location.hash === '#book') { setMode('booking'); cx.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); }
    }
    setMode('message'); fromHash(); window.addEventListener('hashchange', fromHash);

    // Some pages redraw their template (for example, the Russian homepage's asset-band check).
    // If that resets this card, restore what the visitor had chosen.
    if ('MutationObserver' in window) {
      var busy = false;
      new MutationObserver(function () {
        if (busy) return; busy = true;
        requestAnimationFrame(function () {
          var lost = (mode === 'booking' && bookBox.hidden) || (mode === 'message' && msgBox.hidden) || (dayOrder.length && !daysEl.children.length);
          if (lost) {
            var keep = slot, keepDay = day, list = dayOrder.slice(), cache = byDay;
            restoring = list.length > 0; setMode(mode); restoring = false;
            if (list.length) {
              byDay = cache; dayOrder = list; stateEl.hidden = true;
              daysEl.innerHTML = list.map(function (k) { var d = new Date(byDay[k][0]); return '<button type="button" class="cx-day" data-day="' + k + '" aria-pressed="false"><span class="cx-day-w">' + dayWk.format(d) + '</span><span class="cx-day-n">' + dayNum.format(d) + '</span><span class="cx-day-m">' + dayMon.format(d) + '</span></button>'; }).join('');
              if (keepDay) pickDay(keepDay); if (keep) pickSlot(keep);
            }
            if (!done.hidden || form.hidden) { /* the confirmation stays as drawn */ }
          }
          busy = false;
        });
      }).observe(cx, { attributes: true, attributeFilter: ['hidden'], childList: true, subtree: true });
    }
  });
})();
