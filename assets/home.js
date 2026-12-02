/* I'ECO homepage: principles reveal, "How we work" timeline, eligibility enquiry form.
   Runs after the page template is mounted; nothing here re-renders the template. */
(function () {
  'use strict';
  var RU = (document.documentElement.lang || '').toLowerCase().indexOf('ru') === 0;
  var T = RU ? {
    select: 'Выберите страну', fit0: 'Выберите размер активов, чтобы узнать, подходим ли мы вам.',
    strong: 'Отличное соответствие: это наш основной диапазон.', possible: 'Возможное соответствие: рассматриваем индивидуально.', review: 'Не страшно: мы уточним по открытым данным.',
    req: 'Обязательное поле', email: 'Введите корректный рабочий email', pick: 'Выберите хотя бы один вариант', consent: 'Подтвердите согласие, чтобы продолжить',
    sending: 'Отправка…', submit: 'Отправить в I’ECO', fail: 'Не удалось отправить запрос. Попробуйте ещё раз или напишите на service@iecoinfo.com.', fix: 'Пожалуйста, заполните отмеченные поля.'
  } : {
    select: 'Select country', fit0: 'Select your asset size to see whether we are a fit.',
    strong: 'Strong fit: this is our core range.', possible: 'Possible fit: we review case by case.', review: 'No problem: we will check from public data.',
    req: 'Required', email: 'Enter a valid work email', pick: 'Select at least one option', consent: 'Please confirm to continue',
    sending: 'Sending…', submit: 'Submit to I’ECO', fail: 'We could not send your request. Please try again or email service@iecoinfo.com.', fix: 'Please complete the highlighted fields.'
  };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Our principles: rows reveal as they enter the view ---------- */
  var rows = document.querySelectorAll('.pr-row, .focus-item');
  if (rows.length) {
    if (reduce || !('IntersectionObserver' in window)) {
      Array.prototype.forEach.call(rows, function (r) { r.classList.add('is-in'); });
    } else {
      document.documentElement.classList.add('pr-anim');
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } });
      }, { rootMargin: '0px 0px -12% 0px', threshold: 0.25 });
      Array.prototype.forEach.call(rows, function (r, i) { r.style.setProperty('--d', (r.classList.contains('focus-item') ? i * 90 : 0) + 'ms'); io.observe(r); });
    }
  }

  /* ---------- How we work: scrollable, step-addressable timeline ---------- */
  var track = document.querySelector('.tl-track');
  if (track) {
    var cards = track.querySelectorAll('.tl-card');
    var nodes = document.querySelectorAll('.tl-node');
    var fill = document.querySelector('.tl-rail-fill');
    var count = document.querySelector('.tl-count b');
    var arrows = document.querySelectorAll('.tl-arrow');
    var active = 0;
    function setActive(i) {
      active = i;
      Array.prototype.forEach.call(nodes, function (n, k) {
        n.setAttribute('aria-selected', String(k === i));
        n.classList.toggle('done', k < i);
        n.tabIndex = k === i ? 0 : -1;
      });
      Array.prototype.forEach.call(cards, function (c, k) { c.classList.toggle('is-active', k === i); });
      if (fill) fill.style.transform = 'scaleX(' + (cards.length > 1 ? i / (cards.length - 1) : 0) + ')';
      if (count) count.textContent = ('0' + (i + 1)).slice(-2);
      arrows[0].disabled = i === 0; arrows[1].disabled = i === cards.length - 1;
    }
    function go(i, focus) {
      i = Math.max(0, Math.min(cards.length - 1, i));
      var c = cards[i];
      track.scrollTo({ left: c.offsetLeft - track.offsetLeft - parseFloat(getComputedStyle(track).paddingLeft || 0), behavior: reduce ? 'auto' : 'smooth' });
      setActive(i);
      if (focus) nodes[i].focus({ preventScroll: true });
    }
    Array.prototype.forEach.call(nodes, function (n, k) {
      n.addEventListener('click', function () { go(k); });
      n.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight') { e.preventDefault(); go(active + 1, true); }
        if (e.key === 'ArrowLeft') { e.preventDefault(); go(active - 1, true); }
        if (e.key === 'Home') { e.preventDefault(); go(0, true); }
        if (e.key === 'End') { e.preventDefault(); go(cards.length - 1, true); }
      });
    });
    Array.prototype.forEach.call(arrows, function (a) { a.addEventListener('click', function () { go(active + Number(a.dataset.dir)); }); });
    track.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { e.preventDefault(); go(active + 1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(active - 1); }
    });
    Array.prototype.forEach.call(cards, function (c, k) { c.addEventListener('click', function () { if (k !== active) go(k); }); });
    // keep the rail in sync when the visitor swipes or scrolls the track themselves
    var raf = 0;
    track.addEventListener('scroll', function () {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(function () {
        var left = track.scrollLeft, best = 0, bestD = Infinity;
        Array.prototype.forEach.call(cards, function (c, k) {
          var d = Math.abs(c.offsetLeft - track.offsetLeft - left - parseFloat(getComputedStyle(track).paddingLeft || 0));
          if (d < bestD) { bestD = d; best = k; }
        });
        if (track.scrollLeft + track.clientWidth >= track.scrollWidth - 4) best = cards.length - 1;
        if (best !== active) setActive(best);
      });
    }, { passive: true });
    setActive(0);
  }

  /* ---------- Eligibility enquiry ---------- */
  var form = document.getElementById('enquiry');
  if (!form) return;
  var ENDPOINT = 'https://aaaztuoofxpjszksaqhz.supabase.co/functions/v1/submit-enquiry';
  var done = form.parentNode.querySelector('.enquiry-done');
  var started = Date.now();

  // countries, named in the page language
  var CC = 'AF AX AL DZ AS AD AO AI AG AR AM AW AU AT AZ BS BH BD BB BY BE BZ BJ BM BT BO BA BW BR VG BN BG BF BI KH CM CA CV KY CF TD CL CN CO KM CG CD CK CR CI HR CU CW CY CZ DK DJ DM DO EC EG SV GQ ER EE SZ ET FO FJ FI FR GF PF GA GM GE DE GH GI GR GL GD GP GU GT GG GN GW GY HT HN HK HU IS IN ID IR IQ IE IM IL IT JM JP JE JO KZ KE KI XK KW KG LA LV LB LS LR LY LI LT LU MO MG MW MY MV ML MT MH MQ MR MU YT MX FM MD MC MN ME MS MA MZ MM NA NR NP NL NC NZ NI NE NG MK NO OM PK PW PS PA PG PY PE PH PL PT PR QA RE RO RU RW KN LC VC WS SM ST SA SN RS SC SL SG SX SK SI SB SO ZA KR SS ES LK SD SR SE CH SY TW TJ TZ TH TL TG TO TT TN TR TM TC TV UG UA AE GB US UY UZ VU VA VE VN YE ZM ZW'.split(' ');
  var sel = document.getElementById('e-country');
  try {
    var dn = new Intl.DisplayNames([RU ? 'ru' : 'en'], { type: 'region' });
    var list = CC.map(function (c) { return { c: c, n: dn.of(c) || c }; });
    list.sort(function (a, b) { return a.n.localeCompare(b.n, RU ? 'ru' : 'en'); });
    sel.insertAdjacentHTML('beforeend', list.map(function (x) { return '<option value="' + x.c + '">' + x.n.replace(/</g, '') + '</option>'; }).join(''));
  } catch (e) {
    sel.insertAdjacentHTML('beforeend', CC.map(function (c) { return '<option value="' + c + '">' + c + '</option>'; }).join(''));
  }

  // chips: single (assets) and multiple (instruments)
  var chosen = { assets: '', instruments: [] };
  var fitBox = form.querySelector('.fit');
  Array.prototype.forEach.call(form.querySelectorAll('.chips'), function (group) {
    var name = group.dataset.name, multi = group.dataset.multi === 'true';
    group.addEventListener('click', function (e) {
      var b = e.target.closest('.chip'); if (!b) return;
      var v = b.dataset.value;
      if (multi) {
        var on = b.getAttribute('aria-pressed') !== 'true';
        b.setAttribute('aria-pressed', String(on));
        chosen[name] = on ? chosen[name].concat(v) : chosen[name].filter(function (x) { return x !== v; });
      } else {
        Array.prototype.forEach.call(group.querySelectorAll('.chip'), function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        chosen[name] = v;
        if (name === 'assets') {
          var fit = v === '$500M – $5B' ? 'strong' : (v === 'Under $500M' || v === 'Over $5B') ? 'possible' : 'review';
          fitBox.dataset.fit = fit; fitBox.textContent = T[fit];
        }
      }
      setErr(name === 'assets' ? 'e-assets' : 'e-instruments', '');
    });
  });

  function setErr(id, msg) {
    var el = document.getElementById(id + '-err'); if (el) el.textContent = msg;
    var input = document.getElementById(id);
    if (input) { input.setAttribute('aria-invalid', msg ? 'true' : 'false'); input.closest('.ef') && input.closest('.ef').classList.toggle('has-err', !!msg); }
    var grp = document.getElementById(id + '-err'); if (grp && grp.closest('.ef')) grp.closest('.ef').classList.toggle('has-err', !!msg);
  }
  Array.prototype.forEach.call(form.querySelectorAll('input, select, textarea'), function (el) {
    el.addEventListener('input', function () { if (el.id) setErr(el.id, ''); });
    el.addEventListener('change', function () { if (el.id) setErr(el.id, ''); });
  });

  function v(id) { return (document.getElementById(id).value || '').trim(); }
  function validate() {
    var bad = [];
    [['e-first'], ['e-last'], ['e-company'], ['e-country'], ['e-type']].forEach(function (x) { if (!v(x[0])) { setErr(x[0], T.req); bad.push(x[0]); } });
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(v('e-email'))) { setErr('e-email', T.email); bad.push('e-email'); }
    if (!chosen.assets) { setErr('e-assets', T.pick); bad.push('e-assets'); }
    if (!chosen.instruments.length) { setErr('e-instruments', T.pick); bad.push('e-instruments'); }
    if (!document.getElementById('e-consent').checked) { setErr('e-consent', T.consent); bad.push('e-consent'); }
    return bad;
  }

  var errBox = form.querySelector('.form-error');
  var submitBtn = form.querySelector('.submit');
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    errBox.hidden = true;
    var bad = validate();
    if (bad.length) {
      errBox.textContent = T.fix; errBox.hidden = false;
      var first = document.getElementById(bad[0]) || document.getElementById(bad[0] + '-err');
      if (first) { first.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' }); if (first.focus) first.focus({ preventScroll: true }); }
      return;
    }
    var payload = {
      first_name: v('e-first'), last_name: v('e-last'), job_title: v('e-title'), email: v('e-email'), phone: v('e-phone'),
      company: v('e-company'), country: v('e-country'), institution_type: v('e-type'), assets: chosen.assets,
      instruments: chosen.instruments, amount: v('e-amount'), message: v('e-msg'), consent: true,
      website: v('e-website'), locale: RU ? 'ru' : 'en', source: location.pathname, elapsed: Date.now() - started
    };
    submitBtn.disabled = true; submitBtn.textContent = T.sending; form.setAttribute('aria-busy', 'true');
    fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
      .then(function (res) {
        if (!res.ok || !res.j.ok) throw new Error((res.j && res.j.error) || T.fail);
        showDone(payload, res.j.reference);
      })
      .catch(function (err) {
        errBox.textContent = (err && err.message && !/fetch|network/i.test(err.message)) ? err.message : T.fail;
        errBox.hidden = false;
      })
      .finally(function () { submitBtn.disabled = false; submitBtn.textContent = T.submit; form.removeAttribute('aria-busy'); });
  });

  var timer = 0;
  function showDone(p, ref) {
    done.querySelector('.done-name').textContent = p.first_name ? ', ' + p.first_name : '';
    done.querySelector('.done-email').textContent = p.email;
    done.querySelector('.done-code').textContent = ref || '';
    done.querySelector('.done-ref').hidden = !ref;
    form.hidden = true; done.hidden = false;
    done.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' });
    done.focus({ preventScroll: true });
    var n = 30, c = done.querySelector('.done-count'); c.textContent = n;
    clearInterval(timer);
    timer = setInterval(function () { n -= 1; c.textContent = n; if (n <= 0) { clearInterval(timer); reset(); } }, 1000);
  }
  function reset() {
    form.reset();
    chosen = { assets: '', instruments: [] };
    Array.prototype.forEach.call(form.querySelectorAll('.chip'), function (b) { b.setAttribute('aria-pressed', 'false'); });
    fitBox.dataset.fit = ''; fitBox.textContent = T.fit0;
    Array.prototype.forEach.call(form.querySelectorAll('.ef-err'), function (x) { x.textContent = ''; });
    Array.prototype.forEach.call(form.querySelectorAll('.has-err'), function (x) { x.classList.remove('has-err'); });
    done.hidden = true; form.hidden = false; errBox.hidden = true; started = Date.now();
  }
})();
