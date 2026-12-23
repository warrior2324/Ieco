/* I'ECO homepage: principles, who we work with, solutions, how we work, eligibility enquiry form.
   Runs after the page template is mounted; nothing here re-renders the template. */
(function () {
  'use strict';
  var RU = (document.documentElement.lang || '').toLowerCase().indexOf('ru') === 0;
  var T = RU ? {
    select: 'Выберите страну', fit0: 'Выберите размер активов, чтобы узнать, подходим ли мы вам.',
    strong: 'Отличное соответствие: это наш основной диапазон.', possible: 'Возможное соответствие: рассматриваем индивидуально.', review: 'Не страшно: мы уточним по открытым данным.',
    req: 'Обязательное поле', email: 'Введите корректный рабочий email', pick: 'Выберите вариант', consent: 'Подтвердите согласие, чтобы продолжить',
    sending: 'Отправка…', submit: 'Отправить в I\'ECO', fail: 'Не удалось отправить запрос. Попробуйте ещё раз или напишите на service@iecoholdings.com.', fix: 'Пожалуйста, заполните отмеченные поля.'
  } : {
    select: 'Select country', fit0: 'Select your asset size to see whether we are a fit.',
    strong: 'Strong fit: this is our core range.', possible: 'Possible fit: we review case by case.', review: 'No problem: we will check from public data.',
    req: 'Required', email: 'Enter a valid work email', pick: 'Please select an option', consent: 'Please confirm to continue',
    sending: 'Sending…', submit: 'Send to I\'ECO', fail: 'We could not send your request. Please try again or email service@iecoholdings.com.', fix: 'Please complete the highlighted fields.'
  };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  /* ---------- Our principles: three pillars, one open at a time ---------- */
  var pillars = document.querySelector('.pillars');
  if (pillars) {
    var pls = pillars.querySelectorAll('.pl');
    var plOn = 0, plTimer = 0, plUser = false, plHover = false, plSeen = false, PL_MS = 7000;
    pillars.style.setProperty('--pl-ms', PL_MS + 'ms');
    var setPl = function (i) {
      plOn = i;
      each(pls, function (p, k) {
        var on = k === i;
        p.classList.toggle('is-on', on);
        var b = p.querySelector('.pl-head'); b.setAttribute('aria-expanded', String(on));
        var body = p.querySelector('.pl-body'); body.setAttribute('aria-hidden', String(!on));
        each(body.querySelectorAll('a, button'), function (a) { a.tabIndex = on ? 0 : -1; });
        var bar = p.querySelector('.pl-progress'); bar.style.animation = 'none'; void bar.offsetWidth; bar.style.animation = '';
      });
    };
    var plStop = function () { clearInterval(plTimer); plTimer = 0; pillars.classList.remove('is-auto'); };
    var plStart = function () {
      if (reduce || plUser || plHover || plTimer || window.innerWidth <= 900) return;
      pillars.classList.add('is-auto'); setPl(plOn);
      plTimer = setInterval(function () { setPl((plOn + 1) % pls.length); }, PL_MS);
    };
    each(pls, function (p, k) {
      p.style.setProperty('--d', (k * 120) + 'ms');
      var b = p.querySelector('.pl-head');
      b.addEventListener('click', function () {
        plUser = true; plStop();
        if (window.innerWidth <= 900 && k === plOn && p.classList.contains('is-on')) { p.classList.remove('is-on'); b.setAttribute('aria-expanded', 'false'); plOn = -1; return; }
        setPl(k);
      });
      b.addEventListener('keydown', function (e) {
        var n = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
        if (n) { e.preventDefault(); var j = (k + n + pls.length) % pls.length; pls[j].querySelector('.pl-head').focus(); }
      });
    });
    pillars.addEventListener('mouseenter', function () { plHover = true; plStop(); });
    pillars.addEventListener('mouseleave', function () { plHover = false; if (plSeen) plStart(); });
    pillars.addEventListener('focusin', function () { plHover = true; plStop(); });
    pillars.addEventListener('focusout', function (e) { if (!pillars.contains(e.relatedTarget)) { plHover = false; if (plSeen) plStart(); } });
    setPl(0);
    if (!reduce && 'IntersectionObserver' in window) {
      document.documentElement.classList.add('pl-anim');
      new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) { pillars.classList.add('is-in'); plSeen = true; plStart(); }
          else { plSeen = false; plStop(); }
        });
      }, { threshold: 0.35 }).observe(pillars);
    } else { pillars.classList.add('is-in'); }
  }

  /* ---------- Who we work with: the chosen side turns green ---------- */
  var duo = document.querySelectorAll('.duo-box');
  if (duo.length) {
    var pick = function (box) {
      each(duo, function (d) { var on = d === box; d.classList.toggle('is-on', on); if (on) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current'); });
    };
    each(duo, function (d) {
      d.addEventListener('click', function (e) { if (!d.classList.contains('is-on') && e.target.closest('a')) e.preventDefault(); pick(d); });
      d.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target === d) { e.preventDefault(); pick(d); } });
    });
  }

  /* ---------- Tabs: shared by Solutions and How we work ---------- */
  function tabs(tabList, panels, opts) {
    var on = 0;
    var set = function (i, focus) {
      var prev = on; on = i;
      each(tabList, function (t, k) {
        t.setAttribute('aria-selected', String(k === i)); t.tabIndex = k === i ? 0 : -1;
        if (opts && opts.done) t.classList.toggle('done', k < i);
      });
      each(panels, function (p, k) {
        var show = k === i;
        if (show && p.hidden) { p.classList.toggle('from-left', i < prev); p.hidden = false; }
        else if (!show) p.hidden = true;
      });
      if (opts && opts.onSet) opts.onSet(i);
      if (focus) tabList[i].focus();
    };
    each(tabList, function (t, k) {
      t.addEventListener('click', function () { if (k !== on) set(k); });
      t.addEventListener('keydown', function (e) {
        var n = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
        if (n) { e.preventDefault(); set((on + n + tabList.length) % tabList.length, true); }
        if (e.key === 'Home') { e.preventDefault(); set(0, true); }
        if (e.key === 'End') { e.preventDefault(); set(tabList.length - 1, true); }
      });
    });
    set(0);
  }
  var svTabs = document.querySelectorAll('.sv-tab');
  var svPanels = document.querySelectorAll('.sv-panel');
  var svStage = document.querySelector('.sv-stage');
  var svReady = false;
  if (svTabs.length) tabs(svTabs, svPanels, {
    onSet: function (i) {
      if (svStage && svPanels[i] && !reduce && svReady) {
        var pnl = svPanels[i];
        pnl.classList.remove('is-enter'); svStage.classList.remove('is-sweep'); void pnl.offsetWidth;
        pnl.classList.add('is-enter'); svStage.classList.add('is-sweep');
      } if (window.innerWidth <= 900) { var t = svTabs[i]; t.parentNode.scrollTo({ left: t.offsetLeft - 20, behavior: reduce ? 'auto' : 'smooth' }); } }
  });
  svReady = true;
  var hwNodes = document.querySelectorAll('.hw-node');
  if (hwNodes.length) {
    var hwFill = document.querySelector('.hw-fill');
    tabs(hwNodes, document.querySelectorAll('.hw-panel'), {
      done: true,
      onSet: function (i) { if (hwFill) hwFill.style.transform = 'scaleX(' + (hwNodes.length > 1 ? i / (hwNodes.length - 1) : 0) + ')'; }
    });
  }

  /* ---------- What we do: institutions slider (swipe, arrows, dots, keys) ---------- */
  var fTrack = document.querySelector('.fsl-track');
  if (fTrack) {
    var fSlides = fTrack.querySelectorAll('.fs');
    var fDots = document.querySelectorAll('.fs-dot');
    var fArrows = document.querySelectorAll('.fsl-arrow');
    var fOn = -1;
    var fMark = function (i) {
      if (i === fOn) return; fOn = i;
      each(fSlides, function (sl, k) { sl.classList.toggle('is-on', k === i); sl.setAttribute('aria-hidden', String(k !== i)); });
      each(fDots, function (d, k) { if (k === i) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current'); d.classList.toggle('done', k < i); });
      fArrows[0].disabled = i === 0; fArrows[1].disabled = i === fSlides.length - 1;
    };
    var fGo = function (i) {
      i = Math.max(0, Math.min(fSlides.length - 1, i));
      fTrack.scrollTo({ left: fSlides[i].offsetLeft - fTrack.offsetLeft, behavior: reduce ? 'auto' : 'smooth' });
      fMark(i);
    };
    each(fArrows, function (a) { a.addEventListener('click', function () { fGo(fOn + Number(a.dataset.dir)); }); });
    each(fDots, function (d, k) { d.addEventListener('click', function () { fGo(k); }); });
    fTrack.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { e.preventDefault(); fGo(fOn + 1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); fGo(fOn - 1); }
    });
    var fRaf = 0;
    fTrack.addEventListener('scroll', function () {
      cancelAnimationFrame(fRaf);
      fRaf = requestAnimationFrame(function () { var step = fSlides.length > 1 ? fSlides[1].offsetLeft - fSlides[0].offsetLeft : 1; fMark(Math.round(fTrack.scrollLeft / Math.max(1, step))); });
    }, { passive: true });
    fMark(0);
  }

  /* ---------- What we do: sectors index swaps the photograph and the story ---------- */
  var sxTabs = document.querySelectorAll('.sx-tab');
  if (sxTabs.length) {
    var sxImgs = document.querySelectorAll('.sx-img');
    tabs(sxTabs, document.querySelectorAll('.sx-panel'), {
      onSet: function (i) {
        each(sxImgs, function (im, k) { im.classList.toggle('is-on', k === i); });
        if (window.innerWidth <= 900) { var t = sxTabs[i]; t.parentNode.scrollTo({ left: t.offsetLeft - 20, behavior: reduce ? 'auto' : 'smooth' }); }
      }
    });
  }

  /* ---------- What we do: mandate stages rise in turn, then the focus moves gently from stage to stage ---------- */
  var mrs = document.querySelector('.mrs');
  if (mrs) {
    var mr = mrs.querySelectorAll('.mr'), mrOn = -1, mrTimer = 0, mrHold = false;
    var mrSet = function (i) { mrOn = i; each(mr, function (x, k) { x.classList.toggle('is-on', k === i); }); };
    var mrRun = function () {
      if (reduce || mrTimer || window.innerWidth <= 900) return;
      mrTimer = setInterval(function () { if (!mrHold) mrSet((mrOn + 1) % mr.length); }, 3200);
    };
    each(mr, function (x, k) { x.addEventListener('mouseenter', function () { mrHold = true; mrSet(k); }); });
    mrs.addEventListener('mouseleave', function () { mrHold = false; });
    if (!reduce && 'IntersectionObserver' in window) {
      document.documentElement.classList.add('mr-anim');
      var mio = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) { mrs.classList.add('is-in'); setTimeout(function () { if (mrOn < 0) mrSet(0); mrRun(); }, 1600); }
          else { clearInterval(mrTimer); mrTimer = 0; }
        });
      }, { threshold: 0.3 });
      mio.observe(mrs);
    } else { mrSet(0); }
  }

  /* ---------- Latest transactions: a card comes forward when chosen ---------- */
  var dls = document.querySelectorAll('.dl');
  each(dls, function (d) {
    var lift = function () { var on = !d.classList.contains('is-up'); each(dls, function (x) { x.classList.remove('is-up'); }); d.classList.toggle('is-up', on); };
    d.addEventListener('click', lift);
    d.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); lift(); } });
  });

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

  // total assets: show whether the institution is in our range
  var fitBox = form.querySelector('.fit');
  var assetsSel = document.getElementById('e-assets');
  var showFit = function () {
    var x = assetsSel.value;
    var fit = !x ? '' : (x === '$500M to $5B' ? 'strong' : (x === 'Under $500M' || x === 'Over $5B') ? 'possible' : 'review');
    fitBox.dataset.fit = fit; fitBox.textContent = fit ? T[fit] : '';
  };
  assetsSel.addEventListener('change', showFit);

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
    ['e-first', 'e-last', 'e-email', 'e-company', 'e-country', 'e-type', 'e-assets', 'e-instr'].forEach(function (id) {
      if (id === 'e-email') { if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(v(id))) { setErr(id, T.email); bad.push(id); } return; }
      if (!v(id)) { setErr(id, document.getElementById(id).tagName === 'SELECT' ? T.pick : T.req); bad.push(id); }
    });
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
      first_name: v('e-first'), last_name: v('e-last'), email: v('e-email'), phone: v('e-phone'),
      company: v('e-company'), country: v('e-country'), institution_type: v('e-type'), assets: v('e-assets'),
      instruments: [v('e-instr')], amount: v('e-amount'), consent: true,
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
    fitBox.dataset.fit = ''; fitBox.textContent = '';
    Array.prototype.forEach.call(form.querySelectorAll('.ef-err'), function (x) { x.textContent = ''; });
    Array.prototype.forEach.call(form.querySelectorAll('.has-err'), function (x) { x.classList.remove('has-err'); });
    done.hidden = true; form.hidden = false; errBox.hidden = true; started = Date.now();
  }
})();

/* ---------- Track record: client profiles, one at a time (arrows, flags, swipe, keys, gentle autoplay) ---------- */
(function () {
  var tp = document.querySelector('.tp'); if (!tp) return;
  var slides = tp.querySelectorAll('.tp-s'), dots = tp.querySelectorAll('.tp-dot'), n = slides.length, cur = 0, timer = 0, MS = 7000, seen = false, hold = false;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  tp.style.setProperty('--tp-ms', MS + 'ms');
  var go = function (i, dir) {
    i = (i + n) % n; if (i === cur) return;
    var d = dir || (i > cur ? 1 : -1), old = slides[cur], nw = slides[i];
    old.style.setProperty('--to', (-40 * d) + 'px'); old.classList.add('is-out'); old.classList.remove('is-on'); old.setAttribute('aria-hidden', 'true');
    nw.style.transition = 'none'; nw.style.setProperty('--from', (40 * d) + 'px'); nw.classList.remove('is-out'); void nw.offsetWidth; nw.style.transition = '';
    nw.classList.add('is-on'); nw.removeAttribute('aria-hidden');
    setTimeout(function () { old.classList.remove('is-out'); }, 700);
    dots[cur].removeAttribute('aria-current'); dots[i].setAttribute('aria-current', 'true');
    var bar = dots[i]; bar.classList.remove('rs'); void bar.offsetWidth;
    cur = i;
  };
  var stop = function () { clearInterval(timer); timer = 0; tp.classList.remove('is-auto'); };
  var start = function () { if (reduce || hold) return; stop(); tp.classList.add('is-auto'); timer = setInterval(function () { go(cur + 1, 1); }, MS); };
  tp.querySelector('.tp-prev').addEventListener('click', function () { go(cur - 1, -1); stop(); });
  tp.querySelector('.tp-next').addEventListener('click', function () { go(cur + 1, 1); stop(); });
  Array.prototype.forEach.call(dots, function (b, k) { b.addEventListener('click', function () { go(k); stop(); }); });
  tp.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight') { go(cur + 1, 1); stop(); } if (e.key === 'ArrowLeft') { go(cur - 1, -1); stop(); } });
  var x0 = null;
  var st = tp.querySelector('.tp-stage');
  st.addEventListener('pointerdown', function (e) { x0 = e.clientX; });
  st.addEventListener('pointerup', function (e) { if (x0 === null) return; var dx = e.clientX - x0; x0 = null; if (Math.abs(dx) > 50) { go(cur + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1); stop(); } });
  tp.addEventListener('mouseenter', function () { hold = true; stop(); });
  tp.addEventListener('mouseleave', function () { hold = false; if (seen) start(); });
  tp.addEventListener('focusin', function () { hold = true; stop(); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { seen = true; start(); } else stop(); }); }, { threshold: 0.4 }).observe(tp);
})();
