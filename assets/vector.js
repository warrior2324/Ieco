/* VECTOR page, third edition: reveals, the hero instrument, the platform (entrance, guided tour, explore),
   I'ECO Capital (the bank), the Today screen, the comparative stress test, the client portal tour and the
   seed form. Every visible string comes from the page itself, so the Russian page needs no separate script. */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var RU = (document.documentElement.lang || '').slice(0, 2) === 'ru';
  var each = function (l, f) { Array.prototype.forEach.call(l, f); };
  var $ = function (id) { return document.getElementById(id); };
  var io = function (els, fn, opts) {
    if (!('IntersectionObserver' in window)) { each(els, function (e) { fn(e, true); }); return; }
    var o = new IntersectionObserver(function (es) { es.forEach(function (e) { fn(e.target, e.isIntersecting, o); }); }, opts || { threshold: 0.18 });
    each(els, function (e) { o.observe(e); });
  };

  if (!reduce) document.documentElement.classList.add('vx-anim');
  io(document.querySelectorAll('.vx-reveal, .rk-grid, .ry, .pp, .pf-head, .mon'), function (el, on, o) { if (on) { el.classList.add('is-in'); if (o) o.unobserve(el); } }, { threshold: 0.15, rootMargin: '0px 0px -6% 0px' });

  /* ---- hero instrument: the heading turns to a new direction, the previous one fades behind it ---- */
  var vxe = document.querySelector('.vxe');
  if (vxe) {
    var needle = vxe.querySelector('.vxe-needle'), ghost = vxe.querySelector('.vxe-ghost'), arc = vxe.querySelector('.vxe-arc');
    var heads = [38, 64, 22, 51, 12, 47, 71, 29], hi = 0, prevA = 38;
    var arcPath = function (a0, a1) {
      var r = 186, rad = function (a) { return (a - 90) * Math.PI / 180; };
      var x0 = 380 + r * Math.cos(rad(a0)), y0 = 380 + r * Math.sin(rad(a0)), x1 = 380 + r * Math.cos(rad(a1)), y1 = 380 + r * Math.sin(rad(a1));
      return 'M' + x0.toFixed(1) + ' ' + y0.toFixed(1) + 'A' + r + ' ' + r + ' 0 0 ' + (a1 > a0 ? 1 : 0) + ' ' + x1.toFixed(1) + ' ' + y1.toFixed(1);
    };
    var turn = function () {
      hi = (hi + 1) % heads.length; var a = heads[hi];
      ghost.style.transform = 'rotate(' + prevA + 'deg)'; needle.style.transform = 'rotate(' + a + 'deg)';
      arc.setAttribute('d', arcPath(prevA, a)); prevA = a;
    };
    needle.style.transform = 'rotate(38deg)'; ghost.style.transform = 'rotate(38deg)';
    if (!reduce) setInterval(turn, 3800);
  }

  /* ---- desk monitors: the screens are drawn at one size and scaled to each monitor ---- */
  var monFit = function () { each(document.querySelectorAll('.mon-screen'), function (sc) { var ui = sc.querySelector('.mo-ui'); if (ui) ui.style.transform = 'scale(' + (sc.clientWidth / 640) + ')'; }); };
  monFit(); window.addEventListener('resize', monFit);

  /* ---- the intelligence software: steps light up their part of the Today screen ---- */
  var vo = document.querySelector('.vo'), abBtns = document.querySelectorAll('.ab-steps button');
  if (vo && abBtns.length) {
    var abI = 0, abT = 0, DUR = 4200;
    var abSet = function (i) {
      abI = i; vo.classList.add('has-z');
      each(vo.querySelectorAll('.vo-z'), function (z) { z.classList.toggle('on', Number(z.dataset.z) === i); });
      each(abBtns, function (b) { b.setAttribute('aria-selected', String(Number(b.dataset.z) === i)); b.style.setProperty('--dur', (reduce ? 0 : DUR) + 'ms'); });
    };
    var abRun = function () { clearInterval(abT); if (reduce) return; abT = setInterval(function () { abSet((abI + 1) % 3); }, DUR); };
    each(abBtns, function (b) { b.addEventListener('click', function () { abSet(Number(b.dataset.z)); abRun(); }); });
    io([vo], function (el, on) { if (on) { abSet(abI); abRun(); } else clearInterval(abT); }, { threshold: 0.35 });
  }

  /* ---------------------------------------------------------------------------------------------
     Guided tours. The recreated app is laid out at a fixed size and scaled to fit. A scripted cursor
     works through chapters; visitors can choose a chapter, pause, or (on the platform) explore.
     --------------------------------------------------------------------------------------------- */
  function Tour(root, chapters, opts) {
    opts = opts || {};
    var stage = root.querySelector('.tour-stage'), scaler = root.querySelector('.tour-scale'), app = scaler.firstElementChild;
    var cursor = app.querySelector('.vp-cursor'), chBtns = root.querySelectorAll('.tour-ch button'), cap = root.querySelector('.tour-cap');
    var caps = (cap.dataset.caps || '').split('|');
    var self = this, scale = 1, token = 0, cur = 0, userPaused = false, visible = false, running = false, explore = false, started = false, t0 = 0, raf = 0, last = Date.now();
    this.app = app; this.root = root;
    var fit = function () {
      var w = app.offsetWidth, h = app.offsetHeight; scale = stage.clientWidth / w;
      scaler.style.transform = 'scale(' + scale + ')'; stage.style.height = Math.round(h * scale) + 'px';
      if (self.onFit) self.onFit(scale);
    };
    this.pos = function (el) {
      var r = el.getBoundingClientRect(), a = app.getBoundingClientRect();
      return { x: (r.left - a.left) / scale, y: (r.top - a.top) / scale, w: r.width / scale, h: r.height / scale };
    };
    this.scale = function () { return scale; };
    function Cancel() {}
    var ctx = function (tok, fast) {
      var alive = function () { if (tok !== token) throw new Cancel(); };
      var wait = function (ms) {
        return new Promise(function (res, rej) {
          if (fast) { res(); return; }
          var left = ms, prev = Date.now();
          var tick = function () {
            if (tok !== token) { rej(new Cancel()); return; }
            var now = Date.now(); if (!userPaused && visible) left -= now - prev; prev = now;
            if (left <= 0) res(); else setTimeout(tick, 30);
          };
          setTimeout(tick, 30);
        });
      };
      var C = {
        fast: fast, wait: wait, q: function (sel) { return app.querySelector(sel); },
        move: function (el, dx, dy, ms) {
          alive(); if (typeof el === 'string') el = app.querySelector(el);
          if (!el) return wait(0);
          var p = self.pos(el); if (!p.w && !p.h) return wait(0);
          var x = p.x + (dx == null ? p.w / 2 : dx), y = p.y + (dy == null ? p.h / 2 : dy);
          ms = fast ? 0 : (ms || 620);
          cursor.style.setProperty('--ct', ms / 1000 + 's');
          cursor.style.setProperty('--cx', x.toFixed(1) + 'px'); cursor.style.setProperty('--cy', y.toFixed(1) + 'px');
          return wait(ms);
        },
        click: function () { alive(); cursor.classList.remove('click'); void cursor.offsetWidth; cursor.classList.add('click'); return wait(180); },
        type: function (el, text, speed) {
          alive(); if (typeof el === 'string') el = app.querySelector(el);
          if (fast) { el.textContent = text; return Promise.resolve(); }
          el.classList.add('caret'); var i = 0;
          var step = function () { alive(); i += 2; el.textContent = text.slice(0, i); if (i >= text.length) { el.textContent = text; el.classList.remove('caret'); return Promise.resolve(); } return wait(speed || 22).then(step); };
          return step();
        },
        stream: function (el, text, speed) {
          alive(); if (typeof el === 'string') el = app.querySelector(el);
          if (fast) { el.textContent = text; return Promise.resolve(); }
          var words = text.split(' '), i = 0;
          var step = function () { alive(); i += 1; el.textContent = words.slice(0, i).join(' '); if (i >= words.length) return Promise.resolve(); return wait(speed || 30).then(step); };
          return step();
        }
      };
      return C;
    };
    var loop = function () {
      var now = Date.now();
      if (!userPaused && visible && running) t0 += now - last;
      last = now;
      var p = Math.min(1, t0 / chapters[cur].dur);
      each(chBtns, function (b, k) { b.style.setProperty('--p', k < cur ? 1 : (k === cur ? p : 0)); });
      raf = requestAnimationFrame(loop);
    };
    var mark = function (i) {
      cur = i; t0 = 0;
      each(chBtns, function (b, k) { if (k === i) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current'); });
      cap.textContent = caps[i] || '';
      if (self.onChapter) self.onChapter(i);
    };
    var play = function (i, fast) {
      var tok = ++token; running = true; mark(i);
      var C = ctx(tok, fast || reduce);
      chapters[i].setup(C);
      return chapters[i].run(C).then(function () {
        if (tok !== token) return;
        if (reduce || fast) { running = false; each(chBtns, function (b, k) { b.style.setProperty('--p', k <= i ? 1 : 0); }); return; }
        return C.wait(500).then(function () { play((i + 1) % chapters.length); });
      }).catch(function (e) { if (!(e instanceof Cancel)) throw e; });
    };
    this.play = play;
    this.stop = function () { token++; running = false; };
    this.setPaused = function (p) { userPaused = p; root.classList.toggle('is-paused', p); var b = root.querySelector('.tour-play'); if (b) b.setAttribute('aria-label', p ? (RU ? 'Продолжить тур' : 'Play the tour') : (RU ? 'Приостановить тур' : 'Pause the tour')); };
    this.setExplore = function (on) {
      explore = on; root.classList.toggle('is-explore', on);
      if (on) { self.stop(); self.setPaused(true); each(chBtns, function (b) { b.style.setProperty('--p', 0); b.removeAttribute('aria-current'); }); cap.textContent = cap.dataset.explore || ''; if (self.onExplore) self.onExplore(); }
      else { self.setPaused(false); if (self.onTour) self.onTour(); play(0); }
    };
    this.start = function () { if (started) return; started = true; if (reduce) { play(0, true); return; } play(0); };
    each(chBtns, function (b, k) { b.addEventListener('click', function () { if (explore) { root.querySelector('[data-mode="tour"]') && root.querySelector('[data-mode="tour"]').click(); } started = true; self.setPaused(false); play(k); }); });
    var pb = root.querySelector('.tour-play');
    if (pb) pb.addEventListener('click', function () { if (explore) { var t = root.querySelector('[data-mode="tour"]'); if (t) t.click(); return; } started = true; if (!running) play(cur); self.setPaused(!userPaused); });
    window.addEventListener('resize', fit); fit();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
    io([root], function (el, on) { visible = on; if (on && !opts.manualStart) self.start(); }, { threshold: 0.12 });
    loop();
  }

  /* ---------------------------------------------------------------- the platform */
  var vpRoot = document.querySelector('.tour--vp');
  if (vpRoot) (function () {
    var A = vpRoot.querySelector('.vp-app'), qa = function (s) { return A.querySelector(s); }, qall = function (s) { return A.querySelectorAll(s); };
    var tip = qa('.vp-tip');
    var desk = function (d) { A.dataset.desk = d; each(qall('.vp-seg span'), function (s) { s.classList.toggle('on', s.dataset.d === d); }); };
    var setLayer = function (name, on) { var b = qa('.vp-layers [data-l="' + name + '"]'); if (b) b.classList.toggle('on', on); if (name === 'news') A.classList.toggle('l-news', on); };
    var setNav = function (v) { A.dataset.view = v; each(qall('.vp-nav span'), function (s) { s.classList.toggle('on', s.dataset.v === v); }); each(qall('.vp-pane'), function (p) { p.classList.toggle('on', p.dataset.pane === v); }); };
    var setTab = function (t) { each(qall('.vp-atabs span[data-t]'), function (s) { s.classList.toggle('on', s.dataset.t === t); }); each(qall('.vp-at'), function (p) { p.classList.toggle('on', p.dataset.t === t); }); };
    var marks = function () { return A.querySelectorAll('.vp-nms[data-chart="' + A.dataset.desk + '"] .vp-nm'); };
    var showTip = function (m) {
      each(qall('.vp-nm'), function (n) { n.classList.toggle('hot', n === m); });
      if (!m) { tip.classList.remove('on'); return; }
      var wrap = qa('.vp-cwrap'), r = m.getBoundingClientRect(), w = wrap.getBoundingClientRect(), sc = T.scale();
      tip.innerHTML = ''; if (m.dataset.date) { var em = document.createElement('em'); em.textContent = m.dataset.date; tip.appendChild(em); } tip.appendChild(document.createTextNode(m.dataset.tip)); tip.style.left = Math.max(140, Math.min((r.left + r.width / 2 - w.left) / sc, wrap.offsetWidth - 140)) + 'px'; tip.style.top = ((r.top - w.top) / sc) + 'px'; tip.classList.add('on');
    };
    var sizeMax = function () { return A.dataset.desk === 'dig' ? 3 : 4; };
    var setSize = function (n) { qa('.vp-slide').style.setProperty('--lev', ((n - 1) / (sizeMax() - 1) * 100) + '%'); var v = qa('.vp-levv'); v.querySelector('.d-fut').textContent = String(n); v.querySelector('.d-dig').textContent = n + 'x'; var q = qa('.vp-qty .d-fut'); if (q) q.textContent = String(n); var nt = qa('.vp-sum div:nth-child(3) b .d-fut'); if (nt) nt.textContent = '$' + (n * 6869.75 * 50).toLocaleString('en-US', { maximumFractionDigits: 0 }); };
    var reset = function () {
      A.classList.remove('ask-open', 'ans-done', 'side-long', 'toast', 'thinking'); desk('fut'); setLayer('news', false); setLayer('team', false); showTip(null);
      qa('.vp-q').textContent = ''; qa('.vp-a').textContent = ''; qa('.vp-in').textContent = ''; A.classList.remove('q-sent'); setNav('trade'); setTab('pos');
      each(qall('.vp-br span'), function (s) { s.classList.remove('on'); }); setSize(1); qa('.vp-thesis').textContent = '';
      each(qall('.vp-checks li'), function (l) { l.classList.remove('ok'); }); qa('.vp-ras').textContent = qa('.vp-ras').dataset.empty || ''; qa('.vp-go').classList.remove('press');
      each(qall('.vi-w'), function (w) { w.classList.remove('hot'); });
    };
    var D = function (f, d) { return A.dataset.desk === 'dig' ? d : f; };
    var chapters = [
      { dur: 8600, setup: function () { reset(); }, run: function (C) {
        return C.move('.vp-layers [data-l="news"]').then(C.click).then(function () { setLayer('news', true); return C.wait(350); })
          .then(function () { var m = marks(); return C.move(m[1], null, null, 700).then(function () { showTip(m[1]); return C.wait(1500); })
            .then(function () { return C.move(m[4], null, null, 650); }).then(function () { showTip(m[4]); return C.wait(1500); })
            .then(function () { return C.move(m[5], null, null, 520); }).then(function () { showTip(m[5]); return C.wait(1700); }); })
          .then(function () { showTip(null); });
      } },
      { dur: 7400, setup: function () { reset(); setLayer('news', true); }, run: function (C) {
        var w = qall('.vi-w');
        return C.move('.vp-nav [data-v="intel"]').then(C.click).then(function () { setNav('intel'); return C.wait(500); })
          .then(function () { return C.move('.vi-sum', 60, 20, 600); }).then(function () { return C.wait(1100); })
          .then(function () { return C.move(w[0], 120, null, 520); }).then(function () { w[0].classList.add('hot'); return C.wait(1300); })
          .then(function () { return C.move(w[1], 120, null, 380); }).then(function () { w[0].classList.remove('hot'); w[1].classList.add('hot'); return C.wait(900); })
          .then(function () { return C.move('.vi-c', 80, null, 520); }).then(function () { return C.wait(900); });
      } },
      { dur: 11800, setup: function () { reset(); setLayer('news', true); setNav('intel'); }, run: function (C) {
        return C.move('.vp-ask').then(C.click).then(function () { A.classList.add('ask-open'); return C.wait(600); })
          .then(function () { return C.move('.vp-in', 40, null, 520); }).then(C.click)
          .then(function () { return C.type('.vp-in', qa('.vp-q').dataset.text, 16); })
          .then(function () { return C.move('.vp-send', null, null, 420); }).then(C.click)
          .then(function () { qa('.vp-q').textContent = qa('.vp-q').dataset.text; qa('.vp-in').textContent = ''; A.classList.add('q-sent', 'thinking'); return C.wait(1000); })
          .then(function () { A.classList.remove('thinking'); return C.stream('.vp-a', qa('.vp-a').dataset.text, 26); }).then(function () { A.classList.add('ans-done'); return C.wait(2200); })
          .then(function () { return C.move('.vp-x', null, null, 480); }).then(C.click).then(function () { A.classList.remove('ask-open'); return C.wait(300); });
      } },
      { dur: 9000, setup: function () { reset(); setLayer('news', true); }, run: function (C) {
        var br = qall('.vp-br span'), ck = qall('.vp-checks li');
        return C.move('.vp-long').then(C.click).then(function () { A.classList.add('side-long'); return C.move(br[1], null, null, 460); }).then(C.click)
          .then(function () { br[1].classList.add('on'); return C.move('.vp-knob', null, null, 480); })
          .then(function () {
            var sl = qa('.vp-slide'), p = T.pos(sl), f = 1 / (sizeMax() - 1);
            A.classList.add('dragging'); setSize(2);
            return C.move(sl, p.w * f, p.h / 2, 700);
          })
          .then(function () { A.classList.remove('dragging'); qa('.vp-ras').textContent = D('$6,869.75 · 1 : 2', '$100.02 · 1 : 2'); return C.wait(450); })
          .then(function () { return C.move('.vp-thesis', 30, null, 460); }).then(C.click)
          .then(function () { return C.type('.vp-thesis', D(qa('.vp-thesis').dataset.fut || 'Softer CPI, breadth improving. Stop below 6,801.', ''), 18); })
          .then(function () { return C.move('.vp-checks', null, null, 460); })
          .then(function () { var k = 0; var nx = function () { if (k >= ck.length) return Promise.resolve(); ck[k++].classList.add('ok'); return C.wait(240).then(nx); }; return nx(); })
          .then(function () { return C.move('.vp-go', null, null, 460); }).then(C.click)
          .then(function () { qa('.vp-go').classList.add('press'); A.classList.add('toast'); return C.wait(1900); })
          .then(function () { A.classList.remove('toast'); qa('.vp-go').classList.remove('press'); });
      } },
      { dur: 6200, setup: function () { reset(); }, run: function (C) {
        return C.move('.vp-seg [data-d="dig"]').then(C.click).then(function () { desk('dig'); return C.wait(700); })
          .then(function () { return C.move('.vp-cwrap', 500, 120, 700); }).then(function () { return C.wait(700); })
          .then(function () { var rows = A.querySelectorAll('tbody.d-dig tr'); return C.move(rows[rows.length - 1], 420, null, 700); }).then(function () { return C.wait(1500); });
      } },
      { dur: 6200, setup: function () { reset(); desk('dig'); }, run: function (C) {
        return C.move('.vp-nav [data-v="portfolio"]').then(C.click).then(function () { setNav('portfolio'); return C.wait(900); })
          .then(function () { return C.move('.vp-pk div', null, null, 560); }).then(function () { return C.wait(900); })
          .then(function () { return C.move('.vp-card--heat', null, null, 700); }).then(function () { return C.wait(1400); });
      } },
      { dur: 6400, setup: function () { reset(); setNav('portfolio'); }, run: function (C) {
        return C.move('.vp-nav [data-v="trade"]').then(C.click).then(function () { setNav('trade'); return C.move('.vp-atabs [data-t="team"]', null, null, 560); })
          .then(C.click).then(function () { setTab('team'); setLayer('team', true); return C.wait(1700); })
          .then(function () { return C.move('.vp-note:last-child', 80, null, 700); }).then(function () { return C.wait(1700); });
      } }
    ];
    var T = new Tour(vpRoot, chapters, { manualStart: true });
    var thesis = qa('.vp-thesis'); thesis.dataset.fut = RU ? 'Инфляция ниже прогноза, рынок расширяется. Стоп ниже 6 801.' : 'Softer CPI, breadth improving. Stop below 6,801.';
    /* the entrance: a line of light, the screen opens, the interface assembles, then the tour begins */
    var booted = false;
    io([vpRoot], function (el, on) {
      if (!on || booted) return; booted = true; vpRoot.classList.add('is-boot');
      setTimeout(function () { if (!vpRoot.classList.contains('is-explore')) T.start(); }, reduce ? 0 : 2300);
    }, { threshold: 0.3 });
    var clocks = qall('.vp-clock b');
    var tickClock = function () { var d = new Date(); each(clocks, function (c) { try { c.textContent = d.toLocaleTimeString('en-GB', { timeZone: c.dataset.tz, hour12: false }); } catch (e) {} }); };
    tickClock(); setInterval(tickClock, 1000);
    each(qall('.vp-nm'), function (m) { m.addEventListener('mouseenter', function () { showTip(m); }); m.addEventListener('mouseleave', function () { showTip(null); }); });
    /* Explore */
    var hs = JSON.parse(vpRoot.dataset.hs || '[]'), layer = vpRoot.querySelector('.tour-hs'), pop = vpRoot.querySelector('.tour-pop'), stageEl = vpRoot.querySelector('.tour-stage'), zone = null, btns = [];
    var needs = { brief: 'intel', wire: 'intel', cal: 'intel', posn: 'intel' };
    hs.forEach(function (h, k) {
      var b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', h.t);
      if (k === 0) { var lab = document.createElement('span'); lab.textContent = RU ? 'Нажмите' : 'Click me'; b.appendChild(lab); }
      b.addEventListener('click', function (e) { e.stopPropagation(); openHs(h, b); });
      layer.appendChild(b); btns.push([b, h]);
    });
    var place = function () {
      var sc = T.scale(), pane = A.querySelector('.vp-pane.on');
      btns.forEach(function (p) {
        var el = A.querySelector('[data-hs="' + p[1].id + '"]'), need = needs[p[1].id];
        var show = el && (!need || (pane && pane.dataset.pane === need)) && !(p[1].id === 'chart' && pane && pane.dataset.pane !== 'trade') && !(p[1].id === 'layers' && pane && pane.dataset.pane !== 'trade') && !(p[1].id === 'tf' && pane && pane.dataset.pane !== 'trade');
        p[0].hidden = !show; if (!show) return;
        var r = T.pos(el), big = r.w > 220 || r.h > 120;
        /* the point sits exactly on the top-right corner of the thing it explains (inset for large panels) */
        p[0].style.left = ((big ? r.x + r.w - 16 : r.x + r.w) * sc) + 'px'; p[0].style.top = ((big ? r.y + 16 : r.y) * sc) + 'px';
      });
    };
    var closeHs = function () { pop.hidden = true; if (zone) zone.classList.remove('tour-zone'); zone = null; };
    var openHs = function (h, b) {
      closeHs(); b.classList.add('seen'); var lab = layer.querySelector('span'); if (lab) lab.remove();
      var el = A.querySelector('[data-hs="' + h.id + '"]'); if (el) { el.classList.add('tour-zone'); zone = el; }
      pop.querySelector('b').textContent = h.t; pop.querySelector('p').textContent = h.d; pop.querySelector('.tour-why').textContent = h.w || ''; pop.hidden = false;
      var sw = stageEl.clientWidth, sh = stageEl.clientHeight, bx = parseFloat(b.style.left), by = parseFloat(b.style.top), pw = pop.offsetWidth, ph = pop.offsetHeight;
      var x = Math.max(10, Math.min(sw - pw - 10, bx - pw / 2)), y = by + 24; if (y + ph > sh - 10) y = Math.max(10, by - ph - 24);
      pop.style.left = x + 'px'; pop.style.top = y + 'px';
      vpRoot.querySelector('.tour-cap').textContent = h.t + ': ' + h.d;
    };
    pop.querySelector('button').addEventListener('click', closeHs);
    stageEl.addEventListener('click', function (e) { if (!pop.hidden && !pop.contains(e.target)) closeHs(); });
    /* in Explore, the screen itself responds: desk switch, workspaces and tabs */
    each(qall('.vp-seg span'), function (s) { s.addEventListener('click', function () { if (!vpRoot.classList.contains('is-explore')) return; desk(s.dataset.d); closeHs(); place(); }); });
    each(qall('.vp-nav span'), function (s) { s.addEventListener('click', function () { if (!vpRoot.classList.contains('is-explore')) return; var v = s.dataset.v; if (v === 'today' || v === 'teamv') v = 'trade'; setNav(v); closeHs(); place(); }); });
    each(qall('.vp-atabs span[data-t]'), function (s) { s.addEventListener('click', function () { if (!vpRoot.classList.contains('is-explore')) return; if (s.dataset.t === 'pos' || s.dataset.t === 'team') { setTab(s.dataset.t); place(); } }); });
    A.style.pointerEvents = 'auto';
    T.onFit = function () { place(); };
    T.onExplore = function () { reset(); setLayer('news', true); setTimeout(place, 60); };
    T.onTour = function () { closeHs(); };
    each(vpRoot.querySelectorAll('.tour-modes button'), function (b) {
      b.addEventListener('click', function () {
        var on = b.dataset.mode === 'explore'; each(vpRoot.querySelectorAll('.tour-modes button'), function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        if (!booted) { booted = true; vpRoot.classList.add('is-boot'); }
        T.setExplore(on);
      });
    });
  })();

  /* ---------------------------------------------------------------- the client portal */
  var ptRoot = document.querySelector('.tour--pt');
  if (ptRoot) (function () {
    var P = ptRoot.querySelector('.pt-app'), pq = function (s) { return P.querySelector(s); }, pall = function (s) { return P.querySelectorAll(s); };
    var view = function (v) { each(pall('.pt-nav'), function (n) { n.classList.toggle('on', n.dataset.v === v); }); each(pall('.pt-view'), function (n) { n.classList.toggle('on', n.dataset.v === v); }); };
    var msgs = pall('.pm-m'), typing = pq('.pm-typing'), field = pq('.pm-field');
    var chart = pq('.pw-chart'), series = JSON.parse(chart.dataset.series || '[]');
    var hover = function (f) {
      if (f == null) { chart.classList.remove('hov'); return; }
      var svg = chart.querySelector('svg'), vb = svg.viewBox.baseVal, poly = chart.querySelector('.pw-line').points;
      var n = poly.numberOfItems, i = Math.max(0, Math.min(n - 1, Math.round(f * (n - 1)))), p = poly.getItem(i);
      chart.querySelector('.pw-x').setAttribute('x1', p.x); chart.querySelector('.pw-x').setAttribute('x2', p.x);
      var c = chart.querySelector('.pw-c'); c.setAttribute('cx', p.x); c.setAttribute('cy', p.y);
      var v = series[Math.round(f * (series.length - 1))] || 0, d = new Date(2025, 11, 10); d.setDate(d.getDate() + Math.round(f * 365));
      var t = chart.querySelector('.pw-tip'); t.textContent = d.toLocaleDateString(RU ? 'ru-RU' : 'en-GB', { day: 'numeric', month: 'short' }) + ' · $' + v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
      t.style.left = (14 + (chart.clientWidth - 28) * p.x / vb.width) + 'px'; chart.classList.add('hov');
    };
    chart.addEventListener('mousemove', function (e) { var r = chart.getBoundingClientRect(); hover(Math.max(0, Math.min(1, (e.clientX - r.left - 14 * PT.scale()) / (r.width - 28 * PT.scale())))); });
    chart.addEventListener('mouseleave', function () { hover(null); });
    var reset = function (v, keepNew) {
      P.classList.remove('pdf-open', 'show-note', 'show-opp', 'toast', 'has-note'); if (!keepNew) P.classList.remove('has-new');
      each(pall('.pdc-list li'), function (l) { l.classList.remove('on'); }); each(msgs, function (m) { m.classList.remove('on'); m.querySelector('p').textContent = ''; });
      typing.classList.remove('on', 'me'); field.textContent = ''; pq('.po-save').classList.remove('on'); pq('.po-int').classList.remove('on'); hover(null); view(v);
    };
    var nav = function (C, v) { return C.move('.pt-nav[data-v="' + v + '"]').then(C.click).then(function () { view(v); return C.wait(650); }); };
    var say = function (C, i) {
      var m = msgs[i], t = m.querySelector('p').dataset.text;
      if (m.classList.contains('pm-m--me')) {
        return C.move('.pm-field', 60, null, 420).then(function () { return C.type(field, t, 14); }).then(function () { return C.move('.pm-send', null, null, 320); }).then(C.click)
          .then(function () { field.textContent = ''; m.querySelector('p').textContent = t; m.classList.add('on'); return C.wait(500); });
      }
      typing.classList.add('on'); typing.classList.remove('me');
      return C.wait(1300).then(function () { typing.classList.remove('on'); m.querySelector('p').textContent = t; m.classList.add('on'); return C.wait(900); });
    };
    var pch = [
      { dur: 6200, setup: function () { reset('overview'); }, run: function (C) {
        return C.move('.pc-val', 80, 30, 700).then(function () { return C.wait(500); }).then(function () { return C.move('.pc-c-deals .pc-deal', 160, null, 650); })
          .then(function () { return C.move('.pc-c-deals .pc-deal:last-child', 160, null, 900); })
          .then(function () { return C.move('.pc-split', 60, null, 650); }).then(function () { return C.wait(350); })
          .then(function () { return C.move('.pc-tl', 80, 30, 650); }).then(function () { return C.wait(600); });
      } },
      { dur: 9600, setup: function () { reset('overview'); }, run: function (C) {
        return C.wait(300).then(function () { P.classList.add('has-note', 'show-note'); return C.wait(1300); })
          .then(function () { return C.move('.po-view', null, null, 650); }).then(C.click).then(function () { P.classList.add('show-opp'); P.classList.remove('show-note'); return C.wait(1600); })
          .then(function () { return C.move('.po-save', null, null, 520); }).then(C.click).then(function () { pq('.po-save').classList.add('on'); return C.wait(500); })
          .then(function () { return C.move('.po-int', null, null, 380); }).then(C.click).then(function () { pq('.po-int').classList.add('on'); return C.wait(500); })
          .then(function () { P.classList.remove('show-opp', 'has-note'); P.classList.add('has-new', 'toast'); return C.wait(700); })
          .then(function () { return C.move('.pc-deal--new', 160, null, 650); }).then(function () { return C.wait(1600); }).then(function () { P.classList.remove('toast'); });
      } },
      { dur: 7200, setup: function () { reset('overview', true); P.classList.add('has-new'); }, run: function (C) {
        return nav(C, 'deals').then(function () { return C.move('.pd-steps > li.now', 40, 10, 600); }).then(function () { return C.wait(1200); })
          .then(function () { return C.move('.pd-next li.you', 120, null, 560); }).then(function () { return C.wait(1000); })
          .then(function () { return C.move('.pd-ln', 100, null, 560); }).then(function () { return C.wait(1100); });
      } },
      { dur: 9800, setup: function () { reset('deals', true); P.classList.add('has-new'); }, run: function (C) {
        var cur = P.querySelector('.vp-cursor');
        var ride = function () {
          var svg = chart.querySelector('svg'), vb = svg.viewBox.baseVal, poly = chart.querySelector('.pw-line').points, n = poly.numberOfItems, box = PT.pos(svg);
          var at = function (f) { var p = poly.getItem(Math.max(0, Math.min(n - 1, Math.round(f * (n - 1))))); return { x: box.x + p.x / vb.width * box.w, y: box.y + p.y / vb.height * box.h }; };
          var f = 0, STEP = 1 / 150;
          var go = function () {
            if (f > 1) { cur.style.setProperty('--ct', '.6s'); return Promise.resolve(); }
            var q = at(f); cur.style.setProperty('--ct', '0s'); cur.style.setProperty('--cx', q.x.toFixed(1) + 'px'); cur.style.setProperty('--cy', q.y.toFixed(1) + 'px'); hover(f);
            f += STEP; return C.wait(C.fast ? 0 : 22).then(go);
          };
          var q0 = at(0); return C.move(svg, q0.x - box.x, q0.y - box.y, 700).then(go);
        };
        return nav(C, 'wealth').then(function () { return C.wait(400); })
          .then(ride).then(function () { return C.wait(900); })
          .then(function () { hover(null); return C.move('.pw-tab tbody tr:nth-child(5)', 300, null, 600); }).then(function () { return C.wait(1200); });
      } },
      { dur: 6600, setup: function () { reset('wealth', true); P.classList.add('has-new'); }, run: function (C) {
        return nav(C, 'docs').then(function () { return C.move('.pdc-list li', 120, null, 600); }).then(C.click)
          .then(function () { pq('.pdc-list li').classList.add('on'); P.classList.add('pdf-open'); return C.wait(1000); })
          .then(function () { return C.move('.pdoc tr.t', 200, null, 600); }).then(function () { return C.wait(1700); });
      } },
      { dur: 12000, setup: function () { reset('docs', true); P.classList.add('has-new'); }, run: function (C) {
        return nav(C, 'msgs').then(function () { return say(C, 0); }).then(function () { return say(C, 1); }).then(function () { return say(C, 2); }).then(function () { return say(C, 3); }).then(function () { return C.wait(1400); });
      } }
    ];
    var PT = new Tour(ptRoot, pch);
    var feat = null;
    if (reduce) PT.play(0, true);
  })();

  /* ---------------------------------------------------------------- I'ECO Capital: the cutaway */
  var cw = document.querySelector('[data-cw]');
  if (cw) (function () {
    var svg = cw.querySelector('.cw-svg'), items = cw.querySelectorAll('.cw-legend li'), marks = cw.querySelectorAll('.cw-m');
    var rooms = { 1: 'hall', 2: 'vault', 3: 'engine', 4: 'fut dig', 5: 'check', 6: 'report' };
    var set = function (n) {
      svg.classList.toggle('has-on', !!n);
      var rs = n ? rooms[n].split(' ') : [];
      each(svg.querySelectorAll('.cw-room, .cw-ic'), function (r) { r.classList.toggle('on', rs.indexOf(r.dataset.room) >= 0); });
      each(marks, function (m) { m.classList.toggle('on', m.dataset.n === String(n)); });
      each(items, function (li) { li.classList.toggle('on', li.dataset.n === String(n)); });
    };
    each(marks, function (m) {
      m.addEventListener('mouseenter', function () { set(m.dataset.n); }); m.addEventListener('mouseleave', function () { set(0); });
      m.addEventListener('focus', function () { set(m.dataset.n); }); m.addEventListener('blur', function () { set(0); });
      m.addEventListener('click', function () { set(m.dataset.n); });
    });
    each(items, function (li) { li.addEventListener('mouseenter', function () { set(li.dataset.n); }); li.addEventListener('mouseleave', function () { set(0); }); });
    io([cw], function (el, on, o) { if (on) { cw.classList.add('is-in'); if (o) o.unobserve(cw); } }, { threshold: 0.3 });
  })();

  /* ---------------------------------------------------------------- I'ECO Capital: the bank */
  var bk = document.querySelector('.bk');
  if (bk) (function () {
    var D = JSON.parse(bk.dataset.bank), scene = bk.querySelector('.bk-scene'), hsL = bk.querySelector('.bk-hs'), card = bk.querySelector('.bk-card'), cap = bk.querySelector('.bk-cap');
    var ext = bk.querySelector('.bk-ext'), enterB = bk.querySelector('.bk-enter'), connB = bk.querySelector('.bk-connect'), leaveB = bk.querySelector('.bk-leave');
    var inside = false, seqTok = 0;
    var showCard = function (t, k, b, facts) {
      card.querySelector('.bk-ck').textContent = k || ''; card.querySelector('h3').textContent = t; card.querySelector('p').textContent = b;
      var dl = card.querySelector('dl'); dl.innerHTML = '';
      (facts || []).forEach(function (f) { var d = document.createElement('div'), dt = document.createElement('dt'), dd = document.createElement('dd'); dt.textContent = f[0]; dd.textContent = f[1]; d.appendChild(dt); d.appendChild(dd); dl.appendChild(d); });
      dl.hidden = !(facts && facts.length); card.hidden = false;
    };
    var say = function (t, final) { cap.textContent = t; cap.classList.toggle('final', !!final); cap.classList.add('on'); };
    var hush = function () { cap.classList.remove('on'); };
    var buttons = [];
    Object.keys(D.ext).forEach(function (k) {
      var el = ext.querySelector('[data-hs="' + k + '"]'); if (!el) return;
      var b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', D.ext[k].t);
      var s = document.createElement('span'); s.textContent = D.ext[k].t; b.appendChild(s);
      b.addEventListener('click', function () { if (k === 'door') { enter(); return; } showCard(D.ext[k].t, '', D.ext[k].b); });
      hsL.appendChild(b); buttons.push([b, el, k]);
    });
    var place = function () {
      var sr = scene.getBoundingClientRect();
      buttons.forEach(function (p) {
        var r = p[1].getBoundingClientRect(), k = p[2];
        var y = k === 'steps' ? r.top + r.height * 0.5 : k === 'cols' ? r.top + r.height * 0.42 : k === 'door' ? r.top + r.height * 0.45 : r.top + r.height * 0.5;
        var x = k === 'cols' ? r.left + r.width * 0.11 : r.left + r.width / 2;
        p[0].style.left = (x - sr.left) + 'px'; p[0].style.top = (y - sr.top) + 'px';
      });
    };
    window.addEventListener('resize', place); setTimeout(place, 50); if (document.fonts) document.fonts.ready.then(place);
    var enter = function () {
      if (inside) return; inside = true; card.hidden = true; bk.classList.add('is-in-bank');
      enterB.hidden = true; connB.hidden = false; leaveB.hidden = false;
      setTimeout(function () { say(RU ? 'Выберите любой зал, чтобы узнать больше' : 'Select any room to look inside'); }, reduce ? 0 : 1700);
      setTimeout(hush, 5200);
    };
    var leave = function () {
      inside = false; seqTok++; card.hidden = true; hush(); bk.classList.remove('is-in-bank');
      enterB.hidden = false; connB.hidden = true; leaveB.hidden = true;
      each(bk.querySelectorAll('.bk-link'), function (l) { l.classList.remove('on'); }); each(bk.querySelectorAll('.bk-room'), function (r) { r.classList.remove('lit', 'on'); });
    };
    enterB.addEventListener('click', enter); leaveB.addEventListener('click', leave);
    var door = ext.querySelector('.bk-door'); door.addEventListener('click', enter); door.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); enter(); } });
    each(bk.querySelectorAll('.bk-room'), function (g) {
      var open = function () { var r = D.rooms[g.dataset.room]; if (!r) return; each(bk.querySelectorAll('.bk-room'), function (x) { x.classList.toggle('on', x === g); }); g.classList.add('seen'); showCard(r.t, r.s, r.b, r.f); };
      g.addEventListener('click', open); g.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); } });
    });
    card.querySelector('.bk-x').addEventListener('click', function () { card.hidden = true; each(bk.querySelectorAll('.bk-room'), function (x) { x.classList.remove('on'); }); });
    var order = ['vault', 'fund', 'engine', 'desks', 'oversight', 'portal'];
    connB.addEventListener('click', function () {
      var tok = ++seqTok; card.hidden = true;
      each(bk.querySelectorAll('.bk-link'), function (l) { l.classList.remove('on'); }); each(bk.querySelectorAll('.bk-room'), function (r) { r.classList.remove('lit', 'on'); });
      var links = bk.querySelectorAll('.bk-link'), i = 0;
      var step = function () {
        if (tok !== seqTok) return;
        if (i >= links.length) { say(D.final, true); return; }
        var a = bk.querySelector('.bk-room[data-room="' + order[i] + '"]'), b = bk.querySelector('.bk-room[data-room="' + order[(i + 1) % order.length] + '"]');
        if (a) a.classList.add('lit'); if (b) b.classList.add('lit');
        links[i].classList.add('on'); say(D.links[i]); i++;
        setTimeout(step, reduce ? 300 : 2300);
      };
      step();
    });
  })();

  /* ---------------------------------------------------------------- stress test, third edition
     Same example book, ten trading days stylised from each event, traded in eight intraday steps a day.
     Each approach only knows what has already happened. */
  var st = $('stress');
  if (st) (function () {
    var L10n = JSON.parse(st.dataset.i18n);
    var AS = ['eq', 'rt', 'fx', 'en', 'mt'];
    var W0 = { eq: .35, rt: -.25, fx: .15, en: .15, mt: .10 };
    var VOL = { eq: .18, rt: .07, fx: .08, en: .32, mt: .15 };
    var SC = {
      gfc: { gap: [0,0,0,0,0,0,0,0,0,0], r: { eq: [-9,-4,2,-7,-5,4,-3,-6,1,-2], rt: [1.2,.6,-.3,1,.8,-.5,.4,.9,-.2,.3], fx: [1.5,.8,-.4,1.2,.9,-.6,.5,1,-.3,.4], en: [-6,-4,3,-5,-6,2,-4,-5,1,-3], mt: [-3,2,-1,-2,1,1,-2,1,0,1] } },
      covid: { gap: [1,0,0,0,0,0,0,0,0,0], r: { eq: [-7.6,4.9,-4.9,-9.5,9.3,-5.2,-12,6,-5.2,9.4], rt: [1,-.5,.8,1.2,-1,.5,1,-.6,.4,-.8], fx: [.5,.3,1,1.5,-.5,1,2,-.8,1.2,-1], en: [-24,10,-4,-5,2,-6,-10,5,-6,3], mt: [.2,-1,-3,-3,2,-2,-2,4,-1,5] } },
      rates: { gap: [0,0,0,0,0,0,0,0,0,0], r: { eq: [-2,-3.9,1,-1.5,-2.5,1.5,-3,.8,-1.8,2], rt: [-1,-1.5,.4,-.8,-1.2,.5,-1.4,.3,-.9,.6], fx: [.8,1,-.3,.6,.9,-.4,1.1,-.2,.7,-.5], en: [2,-3,1.5,-2,-4,3,-2,1,-3,2], mt: [-1,-1.5,.5,-1,-1.2,.8,-1.3,.4,-.6,.9] } },
      gap: { gap: [1,0,0,0,0,0,0,0,0,0], r: { eq: [-1.5,-.8,.4,-.3,.6,.2,-.4,.5,.3,.2], rt: [.3,.2,-.1,.1,-.2,0,.1,-.1,0,-.1], fx: [.2,.1,0,.1,-.1,0,.1,0,0,0], en: [-18,-3,2,-2,1.5,-1,1,-1.5,.5,1], mt: [.5,.3,-.2,.1,0,.2,-.1,.1,0,.1] } }
    };
    var CAP = .045, THEME = .40, STOP = .08, LAM = .8, NS = 8;
    var rng = function (seed) { return function () { seed |= 0; seed = seed + 0x6D2B79F5 | 0; var t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
    var gauss = function (r) { var u = 1 - r(), v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
    var intraday = {};
    var paths = function (scen) {
      if (intraday[scen]) return intraday[scen];
      var S = SC[scen], out = {}, sd = 0;
      for (var c = 0; c < scen.length; c++) sd = sd * 31 + scen.charCodeAt(c);
      AS.forEach(function (a, ai) {
        out[a] = [];
        for (var d = 0; d < 10; d++) {
          var R = S.r[a][d] / 100, r = rng(sd + ai * 977 + d * 131), w = [0], k;
          for (k = 1; k <= NS; k++) w.push(w[k - 1] + gauss(r));
          var sig = Math.max(Math.abs(R) * 0.45, VOL[a] / Math.sqrt(252) * 0.9) / Math.sqrt(NS) * 1.1, x = [0];
          for (k = 1; k <= NS; k++) x.push((k / NS) * R + (w[k] - (k / NS) * w[NS]) * sig);
          if (S.gap[d]) { var g = R * 0.85; for (k = 1; k <= NS; k++) x[k] = g + (k / NS) * (R - g) + (w[k] - (k / NS) * w[NS]) * sig * 0.6; }
          var steps = []; for (k = 1; k <= NS; k++) steps.push(x[k] - x[k - 1]);
          out[a].push(steps);
        }
      });
      return (intraday[scen] = out);
    };
    var pvol = function (w, sig) { var v = 0; AS.forEach(function (a) { v += Math.pow(w[a] * sig[a], 2); }); return Math.sqrt(v); };
    var weights = function (kind) {
      var w = {}; AS.forEach(function (a) { w[a] = W0[a]; }); if (kind !== 'vector') return w;
      AS.forEach(function (a) { w[a] = W0[a] * Math.min(1, CAP / (Math.abs(W0[a]) * VOL[a])); });
      var gross = 0; AS.forEach(function (a) { gross += Math.abs(w[a]); });
      var th = w.eq + w.en; if (th > THEME * gross) { var k = THEME * gross / th; w.eq *= k; w.en *= k; }
      return w;
    };
    var run = function (kind, scen, G, L) {
      var S = SC[scen], P = paths(scen), w = weights(kind), sig = {}, sig0 = {}, posL = {}, stopped = {};
      AS.forEach(function (a) { sig[a] = sig0[a] = VOL[a] / Math.sqrt(252); posL[a] = 0; });
      var pv0 = pvol(w, sig0), eqv = 0, peak = 0, worst = 0, mdd = 0, path = [0], acts = [], gs = 0, mult = 1, flat = false, resized = false;
      for (var d = 0; d < 10; d++) {
        var s = 1;
        if (kind === 'voltgt' || kind === 'vector') s = Math.min(1, pv0 / pvol(w, sig));
        if (kind === 'vector') { if (s < .9 && !resized) { resized = true; acts.push({ d: d, k: 'resize', s: 0 }); } }
        var gross = 0; AS.forEach(function (a) { if (!(kind === 'stops' && stopped[a])) gross += Math.abs(w[a]); });
        gs += G * s * (kind === 'vector' ? mult * (flat ? 0 : 1) : 1) * gross;
        var day0 = eqv, dayLimitHit = false;
        for (var k = 0; k < NS; k++) {
          var m = kind === 'vector' ? (flat ? 0 : mult) : 1, ret = 0;
          AS.forEach(function (a) {
            if (kind === 'stops' && stopped[a]) return;
            var r = P[a][d][k], c = G * s * m * w[a] * r;
            if (kind === 'stops') {
              var nl = posL[a] + Math.sign(w[a]) * r;
              if (nl <= -STOP) { if (!(S.gap[d] && k === 0)) c = G * Math.abs(w[a]) * (-(STOP + .003) - posL[a]); stopped[a] = 1; acts.push({ d: d, k: 'stop', s: k }); }
              posL[a] = nl;
            }
            ret += c;
          });
          eqv = (1 + eqv) * (1 + ret) - 1;
          var dayRet = (1 + eqv) / (1 + day0) - 1;
          if (kind === 'vector' && !flat && !dayLimitHit && dayRet < -L) {
            dayLimitHit = true;
            var gapOpen = S.gap[d] && k === 0;
            if (!gapOpen) { eqv = (1 + day0) * (1 - (L + .0025)) - 1; }
            mult *= .5; acts.push({ d: d, k: 'limit', s: k, gap: gapOpen });
          }
          peak = Math.max(peak, eqv);
          var dd = (1 + eqv) / (1 + peak) - 1; mdd = Math.min(mdd, dd);
          if (kind === 'vector' && !flat && dd <= -3 * L) { flat = true; acts.push({ d: d, k: 'breaker', s: k }); }
          path.push(eqv);
        }
        worst = Math.min(worst, (1 + eqv) / (1 + day0) - 1);
        AS.forEach(function (a) { var r = S.r[a][d] / 100; sig[a] = Math.sqrt(LAM * sig[a] * sig[a] + (1 - LAM) * r * r); });
      }
      return { path: path, end: eqv, worst: worst, mdd: mdd, avgGross: gs / 10, acts: acts, w: w };
    };
    var scen = 'gfc', comp = 'stops', G = 1, L = 0.02, last = null;
    var pct = function (v, dg) { var s = (v * 100).toFixed(dg == null ? 1 : dg); return (v > 0.00049 ? '+' : v < -0.00049 ? '−' : '') + s.replace('-', ''); };
    var fmt = function (tpl, o) { return tpl.replace(/\{(\w)\}/g, function (_, k) { return o[k]; }); };
    var x0 = 50, x1 = 588, y0 = 16, y1 = 240, N = 10 * NS;
    var render = function () {
      var rv = run('vector', scen, G, L), rc = run(comp, scen, G, L); last = [rv, rc];
      var all = rv.path.concat(rc.path, [-3 * L]); var lo = Math.min.apply(null, all), hi = Math.max.apply(null, all.concat([0]));
      var step = (hi - lo) > 0.12 ? 0.04 : (hi - lo) > 0.06 ? 0.02 : 0.01;
      lo = Math.floor(lo / step - 0.25) * step; hi = Math.max(step, Math.ceil(hi / step + 0.15) * step);
      var X = function (i) { return x0 + (x1 - x0) * i / N; }, Y = function (v) { return y0 + (y1 - y0) * (hi - v) / (hi - lo); };
      var h = '<defs><linearGradient id="st-ga" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#20CE88" stop-opacity=".22"/><stop offset="1" stop-color="#20CE88" stop-opacity="0"/></linearGradient></defs>';
      for (var d = 1; d < 10; d++) h += '<path class="day" d="M' + X(d * NS).toFixed(1) + ' ' + y0 + 'V' + y1 + '"/>';
      for (var v = lo; v <= hi + 1e-9; v += step) { var yy = Y(v).toFixed(1); h += '<path class="' + (Math.abs(v) < 1e-9 ? 'g0' : 'g') + '" d="M' + x0 + ' ' + yy + 'H' + x1 + '"/><text x="' + (x0 - 8) + '" y="' + (+yy + 4) + '" text-anchor="end">' + pct(v, 0) + '%</text>'; }
      for (d = 0; d <= 10; d += 2) h += '<text x="' + X(d * NS).toFixed(1) + '" y="' + (y1 + 22) + '" text-anchor="middle">' + (d === 0 ? L10n.start : L10n.day + ' ' + d) + '</text>';
      var line = function (p) { return p.map(function (v, i) { return (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(v).toFixed(1); }).join(''); };
      var pk = 0, top = [], bot = [];
      rv.path.forEach(function (v, i) { pk = Math.max(pk, v); top.push(X(i).toFixed(1) + ' ' + Y(pk).toFixed(1)); bot.push(X(i).toFixed(1) + ' ' + Y(v).toFixed(1)); });
      h += '<path class="ddz" d="M' + top.join('L') + 'L' + bot.reverse().join('L') + 'Z"/>';
      var yb = Y(-3 * L).toFixed(1);
      h += '<path class="lim" d="M' + x0 + ' ' + yb + 'H' + x1 + '"/><text class="liml" x="' + (x1 - 2) + '" y="' + (yb - 6) + '" text-anchor="end">' + L10n.breaker + ' ' + pct(-3 * L) + '%</text>';
      h += '<path class="lc draw" d="' + line(rc.path) + '"/><path class="lv draw" d="' + line(rv.path) + '"/>';
      var seen = {};
      rv.acts.forEach(function (a) {
        var i = a.d * NS + a.s + 1, x = X(i), y = Y(rv.path[i]), nth = Object.keys(seen).length, up = nth % 2 ? -22 : 14; seen[a.d + '-' + a.k] = 1;
        h += '<g class="act"><circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="4.5"/><text x="' + x.toFixed(1) + '" y="' + (y - up).toFixed(1) + '" text-anchor="middle">' + L10n.acts[a.k] + '</text></g>';
      });
      h += '<line class="hx" x1="0" x2="0" y1="' + y0 + '" y2="' + y1 + '" visibility="hidden"/><circle class="hp hpv" r="4" stroke="#0F6B45" visibility="hidden"/><circle class="hp hpc" r="4" stroke="#C0574A" visibility="hidden"/>';
      h += '<rect class="hit" x="' + x0 + '" y="' + y0 + '" width="' + (x1 - x0) + '" height="' + (y1 - y0) + '" fill="transparent"/>';
      var svg = $('st-chart'); svg.innerHTML = h; svg._X = X; svg._Y = Y;
      $('st-cname').textContent = $('st-cth').textContent = L10n.cname[comp];
      $('st-cdesc').textContent = L10n.cdesc[comp];
      var R = L10n.rows, rows = [[R[0], rv.end, rc.end, 1, pct], [R[1], rv.worst, rc.worst, 1, pct], [R[2], rv.mdd, rc.mdd, 1, pct], [R[3], rv.avgGross, rc.avgGross, 0, function (v) { return Math.round(v * 100) + ''; }]];
      $('st-tab').innerHTML = rows.map(function (r) {
        var better = r[3] ? (r[1] > r[2] + 1e-6 ? 1 : r[2] > r[1] + 1e-6 ? 2 : 0) : 0;
        return '<tr><td>' + r[0] + '</td><td class="' + (better === 1 ? 'win' : '') + '">' + r[4](r[1]) + '%</td><td class="' + (better === 2 ? 'win' : '') + '">' + r[4](r[2]) + '%</td></tr>';
      }).join('') + '<tr><td>' + R[4] + '</td><td>' + rv.acts.length + '</td><td>' + (comp === 'stops' ? rc.acts.length + ' ' + (RU ? (function (n) { var a = n % 10, b = n % 100; return a === 1 && b !== 11 ? 'стоп' : a >= 2 && a <= 4 && (b < 12 || b > 14) ? 'стопа' : 'стопов'; })(rc.acts.length) : L10n.stops) : comp === 'voltgt' ? L10n.cont : '0') + '</td></tr>';
      var w = rv.w, gsum = 0; AS.forEach(function (a) { gsum += Math.abs(w[a]); });
      $('st-book').innerHTML = AS.map(function (a) { return '<li><span>' + L10n.name[a] + '</span><b>' + Math.round(Math.abs(W0[a]) * G * 100) + '% → ' + Math.round(Math.abs(w[a]) * G * 100) + '%</b></li>'; }).join('');
      var flags = [['ok', fmt(L10n.f_before, { a: Math.round(G * 100) + '%', b: Math.round(gsum * G * 100) + '%' })]];
      rv.acts.forEach(function (a) {
        if (a.k === 'resize') flags.push(['ok', fmt(L10n.f_resize, { d: a.d + 1 })]);
        if (a.k === 'limit') flags.push([a.gap ? 'bad' : 'warn', fmt(a.gap ? L10n.f_gap : L10n.f_limit, { d: a.d + 1, l: pct(-L) + '%' })]);
        if (a.k === 'breaker') flags.push(['bad', fmt(L10n.f_breaker, { d: a.d + 1, b: pct(-3 * L) + '%' })]);
      });
      if (!rv.acts.some(function (a) { return a.k === 'breaker'; })) flags.push(['idle', fmt(L10n.f_idle, { b: pct(-3 * L) + '%' })]);
      $('st-flags').innerHTML = flags.map(function (f) { return '<li class="' + f[0] + '">' + f[1] + '</li>'; }).join('');
      var ddd = rv.mdd - rc.mdd;
      $('st-explain').textContent = L10n.scen[scen] + ' ' + (ddd > 0.0005 ? fmt(L10n.e_better, { x: (ddd * 100).toFixed(1), c: L10n.cname[comp].toLowerCase() }) : L10n.e_same) + ' ' + L10n['e_' + comp];
    };
    var chartEl = $('st-chart'), tipEl = st.querySelector('.st-tip');
    chartEl.addEventListener('mousemove', function (e) {
      if (!last) return; var r = chartEl.getBoundingClientRect(), vbw = 600, x = (e.clientX - r.left) / r.width * vbw;
      var i = Math.max(0, Math.min(N, Math.round((x - x0) / (x1 - x0) * N))), X = chartEl._X, Y = chartEl._Y;
      var vx = X(i), hx = chartEl.querySelector('.hx'), pv = chartEl.querySelector('.hpv'), pc = chartEl.querySelector('.hpc');
      hx.setAttribute('x1', vx); hx.setAttribute('x2', vx); hx.setAttribute('visibility', 'visible');
      pv.setAttribute('cx', vx); pv.setAttribute('cy', Y(last[0].path[i])); pv.setAttribute('visibility', 'visible');
      pc.setAttribute('cx', vx); pc.setAttribute('cy', Y(last[1].path[i])); pc.setAttribute('visibility', 'visible');
      var day = Math.min(10, Math.floor((i - 1) / NS) + 1);
      tipEl.innerHTML = ''; var t = document.createElement('div'); t.textContent = i === 0 ? L10n.start : fmt(L10n.tip, { d: day }); tipEl.appendChild(t);
      var b = document.createElement('b'); b.textContent = 'VECTOR ' + pct(last[0].path[i]) + '%'; tipEl.appendChild(b); tipEl.appendChild(document.createTextNode('  '));
      var c = document.createElement('i'); c.textContent = L10n.cname[comp] + ' ' + pct(last[1].path[i]) + '%'; tipEl.appendChild(c);
      tipEl.hidden = false; tipEl.style.left = (vx / vbw * r.width) + 'px';
    });
    chartEl.addEventListener('mouseleave', function () { tipEl.hidden = true; each(chartEl.querySelectorAll('.hx, .hp'), function (n) { n.setAttribute('visibility', 'hidden'); }); });
    each(st.querySelectorAll('.st-scen button'), function (b) { b.addEventListener('click', function () { scen = b.dataset.s; each(st.querySelectorAll('.st-scen button'), function (x) { x.setAttribute('aria-pressed', String(x === b)); }); render(); }); });
    each(st.querySelectorAll('.st-comp button'), function (b) { b.addEventListener('click', function () { comp = b.dataset.c; each(st.querySelectorAll('.st-comp button'), function (x) { x.setAttribute('aria-pressed', String(x === b)); }); render(); }); });
    $('st-gross').addEventListener('input', function (e) { G = Number(e.target.value) / 100; $('st-gross-o').textContent = e.target.value + '%'; render(); });
    $('st-limit').addEventListener('input', function (e) { L = Number(e.target.value) / 100; $('st-limit-o').textContent = Number(e.target.value).toFixed(1) + '%'; render(); });
    render();
  })();

  /* ---- seed partners: register interest ---- */
  var sf = document.querySelector('form[data-seed]');
  if (sf) {
    var M = RU ? { cat: 'Пожалуйста, выберите подходящую вам категорию.', req: 'Пожалуйста, заполните отмеченные поля.', mail: 'Пожалуйста, укажите корректный адрес электронной почты.', conf: 'Пожалуйста, подтвердите категорию, чтобы продолжить.', sending: 'Отправка…', send: 'Оставить заявку', fail: 'Не удалось отправить. Пожалуйста, напишите на service@iecoholdings.com.' }
      : { cat: 'Please choose the category that applies to you.', req: 'Please complete the highlighted fields.', mail: 'Please enter a valid email.', conf: 'Please confirm your category to continue.', sending: 'Sending…', send: 'Register interest', fail: 'We could not send this. Please email service@iecoholdings.com.' };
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
          message: 'VECTOR seed partner registration.' + (F['note'].value.trim() ? '\n\n' + F['note'].value.trim() : ''), details: details, consent: true, website: F['website'].value, locale: RU ? 'ru' : 'en', source: location.pathname })
      }).then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.ok) throw new Error(j.error || ''); }); })
        .then(function () { sf.hidden = true; var d = sf.parentNode.querySelector('[data-done]'); if (d) d.hidden = false; })
        .catch(function (x) { err.textContent = (x && x.message) || M.fail; err.hidden = false; })
        .finally(function () { btn.disabled = false; btn.textContent = M.send; });
    });
  }
})();
