/* VECTOR page: reveals, the Today screen, the two guided tours (trading floor and client portal),
   the I'ECO Capital house, the comparative stress test and the seed form. */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var each = function (l, f) { Array.prototype.forEach.call(l, f); };
  var $ = function (id) { return document.getElementById(id); };
  var io = function (els, fn, opts) {
    if (!('IntersectionObserver' in window)) { each(els, function (e) { fn(e, true); }); return; }
    var o = new IntersectionObserver(function (es) { es.forEach(function (e) { fn(e.target, e.isIntersecting, o); }); }, opts || { threshold: 0.18 });
    each(els, function (e) { o.observe(e); });
  };

  /* ---- reveals ---- */
  if (!reduce) document.documentElement.classList.add('vx-anim');
  io(document.querySelectorAll('.vx-reveal, .dk, .vx-desk, .rk-grid, .vh, .rc'), function (el, on, o) { if (on) { el.classList.add('is-in'); if (o) o.unobserve(el); } }, { threshold: 0.15, rootMargin: '0px 0px -8% 0px' });

  /* ---- what VECTOR is: the three steps light up their part of the Today screen ---- */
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
     Guided tours. The recreated app is laid out at a fixed size and scaled to fit; a scripted
     cursor works through chapters. Chapters can be chosen, the tour paused, and on the trading
     floor the visitor can switch to Explore and open any highlighted point.
     --------------------------------------------------------------------------------------------- */
  function Tour(root, chapters) {
    var stage = root.querySelector('.tour-stage'), scaler = root.querySelector('.tour-scale'), app = scaler.firstElementChild;
    var cursor = app.querySelector('.vp-cursor'), chBtns = root.querySelectorAll('.tour-ch button'), cap = root.querySelector('.tour-cap');
    var caps = (cap.dataset.caps || '').split('|');
    var self = this, scale = 1, token = 0, cur = 0, userPaused = false, visible = false, running = false, explore = false, t0 = 0, raf = 0;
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
    var Cancel = function () {};
    var ctx = function (tok, fast) {
      var alive = function () { if (tok !== token) throw new Cancel(); };
      var wait = function (ms) {
        return new Promise(function (res, rej) {
          if (fast) { res(); return; }
          var left = ms, last = Date.now();
          var tick = function () {
            if (tok !== token) { rej(new Cancel()); return; }
            var now = Date.now(); if (!userPaused && visible) left -= now - last; last = now;
            if (left <= 0) res(); else setTimeout(tick, 40);
          };
          setTimeout(tick, 40);
        });
      };
      var C = {
        fast: fast, wait: wait, q: function (sel) { return app.querySelector(sel); },
        move: function (el, dx, dy, ms) {
          alive(); if (typeof el === 'string') el = app.querySelector(el);
          var p = self.pos(el), x = p.x + (dx == null ? p.w / 2 : dx), y = p.y + (dy == null ? p.h / 2 : dy);
          cursor.style.setProperty('--ct', fast ? '0s' : (ms || 900) / 1000 + 's');
          cursor.style.setProperty('--cx', x + 'px'); cursor.style.setProperty('--cy', y + 'px');
          return wait(fast ? 0 : (ms || 900) + 120);
        },
        click: function () { alive(); cursor.classList.remove('click'); void cursor.offsetWidth; cursor.classList.add('click'); return wait(260); },
        type: function (el, text, speed) {
          alive(); if (typeof el === 'string') el = app.querySelector(el);
          if (fast) { el.textContent = text; return Promise.resolve(); }
          el.classList.add('caret'); var i = 0;
          var step = function () { alive(); i += 1; el.textContent = text.slice(0, i); if (i >= text.length) { el.classList.remove('caret'); return Promise.resolve(); } return wait(speed || 38).then(step); };
          return step();
        },
        stream: function (el, text, speed) {
          alive(); if (typeof el === 'string') el = app.querySelector(el);
          if (fast) { el.textContent = text; return Promise.resolve(); }
          var words = text.split(' '), i = 0;
          var step = function () { alive(); i += 1; el.textContent = words.slice(0, i).join(' '); if (i >= words.length) return Promise.resolve(); return wait(speed || 55).then(step); };
          return step();
        }
      };
      return C;
    };
    var progress = function () {
      cancelAnimationFrame(raf);
      var ch = chapters[cur];
      var loop = function () {
        if (!userPaused && visible && running) t0 += 16;
        var p = Math.min(1, t0 / ch.dur);
        each(chBtns, function (b, k) { b.style.setProperty('--p', k < cur ? 1 : (k === cur ? p : 0)); });
        raf = requestAnimationFrame(loop);
      };
      loop();
    };
    var mark = function (i) {
      cur = i; t0 = 0;
      each(chBtns, function (b, k) { if (k === i) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current'); });
      cap.textContent = caps[i] || '';
      if (self.onChapter) self.onChapter(i);
    };
    var play = function (i, fast) {
      var tok = ++token; running = true; mark(i); progress();
      var C = ctx(tok, fast || reduce);
      chapters[i].setup(C);
      return chapters[i].run(C).then(function () {
        if (tok !== token) return;
        each(chBtns, function (b, k) { b.style.setProperty('--p', k <= i ? 1 : 0); });
        if (reduce || fast) { running = false; return; }
        return C.wait(1400).then(function () { play((i + 1) % chapters.length); });
      }).catch(function (e) { if (!(e instanceof Cancel)) throw e; });
    };
    this.play = play;
    this.stop = function () { token++; running = false; };
    this.setPaused = function (p) { userPaused = p; root.classList.toggle('is-paused', p); var b = root.querySelector('.tour-play'); if (b) b.setAttribute('aria-label', p ? 'Play the tour' : 'Pause the tour'); };
    this.setExplore = function (on) {
      explore = on; root.classList.toggle('is-explore', on);
      if (on) { self.stop(); self.setPaused(true); each(chBtns, function (b) { b.style.setProperty('--p', 0); b.removeAttribute('aria-current'); }); cap.textContent = 'Select any highlighted point on the screen to see what it does.'; if (self.onExplore) self.onExplore(); }
      else { self.setPaused(false); if (self.onTour) self.onTour(); play(0); }
    };
    each(chBtns, function (b, k) { b.addEventListener('click', function () { if (explore) self.setExplore(false); self.setPaused(false); play(k); }); });
    var pb = root.querySelector('.tour-play');
    if (pb) pb.addEventListener('click', function () { if (explore) { self.setExplore(false); return; } self.setPaused(!userPaused); });
    window.addEventListener('resize', fit); fit();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
    io([root], function (el, on) {
      visible = on;
      if (on && !running && !explore && token === 0) play(0);
    }, { threshold: 0.25 });
    if (reduce) { self.setPaused(true); }
  }

  /* ---- the trading floor ---- */
  var vpRoot = document.querySelector('.tour--vp');
  if (vpRoot) (function () {
    var A = vpRoot.querySelector('.vp-app'), qa = function (s) { return A.querySelector(s); }, qall = function (s) { return A.querySelectorAll(s); };
    var tip = qa('.vp-tip');
    var setLayer = function (name, on) { var b = qa('.vp-layers [data-l="' + name + '"]'); b.classList.toggle('on', on); if (name === 'news') A.classList.toggle('l-news', on); };
    var setNav = function (v) { each(qall('.vp-nav span'), function (s) { s.classList.toggle('on', s.dataset.v === v); }); each(qall('.vp-pane'), function (p) { p.classList.toggle('on', p.dataset.pane === v); }); };
    var setTab = function (t) { each(qall('.vp-atabs span'), function (s) { s.classList.toggle('on', s.dataset.t === t); }); each(qall('.vp-at'), function (p) { p.classList.toggle('on', p.dataset.t === t); }); };
    var showTip = function (m) {
      if (!m) { tip.classList.remove('on'); each(qall('.vp-nm'), function (n) { n.classList.remove('hot'); }); return; }
      var wrap = qa('.vp-cwrap'), r = m.getBoundingClientRect(), w = wrap.getBoundingClientRect(), sc = T.scale();
      each(qall('.vp-nm'), function (n) { n.classList.toggle('hot', n === m); });
      tip.textContent = m.dataset.tip; tip.style.left = ((r.left + r.width / 2 - w.left) / sc) + 'px'; tip.style.top = ((r.top - w.top) / sc) + 'px'; tip.classList.add('on');
    };
    var setLev = function (x) { qa('.vp-slide').style.setProperty('--lev', ((x - 1) / 2 * 100) + '%'); qa('.vp-levv').textContent = x + 'x'; };
    var reset = function () {
      A.classList.remove('ask-open', 'ans-done', 'side-long', 'toast'); setLayer('news', false); showTip(null);
      qa('.vp-q').textContent = ''; qa('.vp-a').textContent = ''; setNav('trade'); setTab('pos');
      each(qall('.vp-br span'), function (s) { s.classList.remove('on'); }); setLev(3); qa('.vp-thesis').textContent = '';
      each(qall('.vp-checks li'), function (l) { l.classList.remove('ok'); }); qa('.vp-ras').textContent = '—'; qa('.vp-go').classList.remove('press');
    };
    var chapters = [
      { dur: 9000, setup: function () { reset(); }, run: function (C) {
        var nm = qall('.vp-nm');
        return C.move('.vp-layers [data-l="news"]').then(C.click).then(function () { setLayer('news', true); return C.wait(700); })
          .then(function () { return C.move(nm[0], null, null, 1000); }).then(function () { showTip(nm[0]); return C.wait(1500); })
          .then(function () { return C.move(nm[1], null, null, 500); }).then(function () { showTip(nm[1]); return C.wait(1400); })
          .then(function () { return C.move(nm[3], null, null, 600); }).then(function () { showTip(nm[3]); return C.wait(1700); })
          .then(function () { showTip(null); });
      } },
      { dur: 16000, setup: function () { reset(); setLayer('news', true); }, run: function (C) {
        return C.move('.vp-ask').then(C.click).then(function () { A.classList.add('ask-open'); return C.wait(700); })
          .then(function () { return C.type('.vp-q', qa('.vp-q').dataset.text, 34); }).then(function () { return C.wait(600); })
          .then(function () { return C.stream('.vp-a', qa('.vp-a').dataset.text, 70); }).then(function () { A.classList.add('ans-done'); return C.wait(3200); })
          .then(function () { return C.move('.vp-x'); }).then(C.click).then(function () { A.classList.remove('ask-open'); return C.wait(500); });
      } },
      { dur: 15000, setup: function () { reset(); setLayer('news', true); }, run: function (C) {
        var br = qall('.vp-br span'), ck = qall('.vp-checks li');
        return C.move('.vp-long').then(C.click).then(function () { A.classList.add('side-long'); return C.move(br[1], null, null, 700); }).then(C.click)
          .then(function () { br[1].classList.add('on'); qa('.vp-ras').textContent = '$100 · 1 : 2'; return C.move('.vp-knob', null, null, 700); })
          .then(C.click).then(function () { setLev(2); var k = qa('.vp-knob'); return C.wait(800); })
          .then(function () { return C.move('.vp-thesis', 30, null, 700); }).then(C.click)
          .then(function () { return C.type('.vp-thesis', 'Funding reset after the flush. Small long, stop below 49,290.', 34); })
          .then(function () { return C.move('.vp-checks', null, null, 700); })
          .then(function () { var k = 0; var nx = function () { if (k >= ck.length) return Promise.resolve(); ck[k++].classList.add('ok'); return C.wait(380).then(nx); }; return nx(); })
          .then(function () { return C.move('.vp-go', null, null, 700); }).then(C.click)
          .then(function () { qa('.vp-go').classList.add('press'); A.classList.add('toast'); return C.wait(2600); })
          .then(function () { A.classList.remove('toast'); qa('.vp-go').classList.remove('press'); });
      } },
      { dur: 8500, setup: function () { reset(); setLayer('news', true); }, run: function (C) {
        return C.move('.vp-nav [data-v="portfolio"]').then(C.click).then(function () { setNav('portfolio'); return C.wait(1400); })
          .then(function () { return C.move('.vp-card--heat', null, null, 1000); }).then(function () { return C.wait(1800); })
          .then(function () { return C.move('.vp-gg', null, null, 900); }).then(function () { return C.wait(1800); });
      } },
      { dur: 9000, setup: function () { reset(); setLayer('news', true); setNav('portfolio'); }, run: function (C) {
        return C.move('.vp-nav [data-v="trade"]').then(C.click).then(function () { setNav('trade'); return C.move('.vp-atabs [data-t="team"]', null, null, 800); })
          .then(C.click).then(function () { setTab('team'); setLayer('team', true); return C.wait(2400); })
          .then(function () { return C.move('.vp-note:last-child', 60, null, 900); }).then(function () { return C.wait(2400); })
          .then(function () { setLayer('team', false); });
      } }
    ];
    var T = new Tour(vpRoot, chapters);
    /* live clock in the status bar */
    var clocks = qall('.vp-clock b');
    var tickClock = function () { var d = new Date(); each(clocks, function (c) { try { c.textContent = d.toLocaleTimeString('en-GB', { timeZone: c.dataset.tz, hour12: false }); } catch (e) {} }); };
    tickClock(); setInterval(tickClock, 1000);
    /* news markers answer the pointer too */
    each(qall('.vp-nm'), function (m) { m.addEventListener('mouseenter', function () { showTip(m); }); m.addEventListener('mouseleave', function () { showTip(null); }); });
    /* Explore: hotspots with short explanations */
    var hs = JSON.parse(vpRoot.dataset.hs || '[]'), layer = vpRoot.querySelector('.tour-hs'), pop = vpRoot.querySelector('.tour-pop'), stageEl = vpRoot.querySelector('.tour-stage'), zone = null, btns = [];
    hs.forEach(function (h, k) {
      var el = A.querySelector('[data-hs="' + h.id + '"]'); if (!el) return;
      var b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', h.t + ': what it does');
      if (k === 0) { var lab = document.createElement('span'); lab.textContent = 'Click me'; b.appendChild(lab); }
      b.addEventListener('click', function (e) { e.stopPropagation(); openHs(h, el, b); });
      layer.appendChild(b); btns.push([b, el]);
    });
    var place = function () {
      var sc = T.scale();
      btns.forEach(function (p) { var r = T.pos(p[1]); p[0].style.left = ((r.x + r.w - 4) * sc) + 'px'; p[0].style.top = ((r.y + 4) * sc) + 'px'; });
    };
    var closeHs = function () { pop.hidden = true; if (zone) zone.classList.remove('tour-zone'); zone = null; };
    var openHs = function (h, el, b) {
      closeHs(); b.classList.add('seen'); var lab = layer.querySelector('span'); if (lab) lab.remove();
      el.classList.add('tour-zone'); zone = el;
      pop.querySelector('b').textContent = h.t; pop.querySelector('p').textContent = h.d; pop.hidden = false;
      var sw = stageEl.clientWidth, sh = stageEl.clientHeight, bx = parseFloat(b.style.left), by = parseFloat(b.style.top), pw = pop.offsetWidth, ph = pop.offsetHeight;
      var x = Math.max(10, Math.min(sw - pw - 10, bx - pw / 2)), y = by + 24; if (y + ph > sh - 10) y = Math.max(10, by - ph - 24);
      pop.style.left = x + 'px'; pop.style.top = y + 'px';
      vpRoot.querySelector('.tour-cap').textContent = h.t + ': ' + h.d;
    };
    pop.querySelector('button').addEventListener('click', closeHs);
    stageEl.addEventListener('click', function (e) { if (!pop.hidden && !pop.contains(e.target)) closeHs(); });
    T.onFit = function () { place(); };
    T.onExplore = function () { reset(); setLayer('news', true); place(); };
    T.onTour = function () { closeHs(); };
    each(vpRoot.querySelectorAll('.tour-modes button'), function (b) {
      b.addEventListener('click', function () {
        var on = b.dataset.mode === 'explore'; each(vpRoot.querySelectorAll('.tour-modes button'), function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        T.setExplore(on);
      });
    });
    if (reduce) { T.play(0, true); }
  })();

  /* ---- the client portal ---- */
  var ptRoot = document.querySelector('.tour--pt');
  if (ptRoot) {
    var P = ptRoot.querySelector('.pt-app'), pq = function (s) { return P.querySelector(s); }, pall = function (s) { return P.querySelectorAll(s); };
    var feat = document.querySelector('.pt-feat');
    var view = function (v) { each(pall('.pt-nav'), function (n) { n.classList.toggle('on', n.dataset.v === v); }); each(pall('.pt-view'), function (n) { n.classList.toggle('on', n.dataset.v === v); }); };
    var preset = function (v) { P.classList.remove('pdf-open'); each(pall('.pt-docs li'), function (l) { l.classList.remove('on'); }); pq('.pt-type').textContent = ''; view(v); };
    var nav = function (C, v) { return C.move('.pt-nav[data-v="' + v + '"]').then(C.click).then(function () { view(v); return C.wait(900); }); };
    var pch = [
      { dur: 7000, setup: function () { preset('overview'); }, run: function (C) {
        return C.move('.pt-kpis div', null, null, 900).then(function () { return C.wait(1300); }).then(function () { return C.move('.pt-kpis div:nth-child(2)', null, null, 700); })
          .then(function () { return C.wait(1200); }).then(function () { return C.move('.pt-item i', null, null, 900); }).then(function () { return C.wait(1600); });
      } },
      { dur: 8000, setup: function () { preset('overview'); }, run: function (C) {
        return nav(C, 'deals').then(function () { return C.move('.pt-steps li.now', 20, 8, 900); }).then(function () { return C.wait(1800); })
          .then(function () { return C.move('.pt-feed div', 120, null, 800); }).then(function () { return C.wait(2200); });
      } },
      { dur: 7500, setup: function () { preset('deals'); }, run: function (C) {
        return nav(C, 'wealth').then(function () { return C.move('.pt-card svg', 300, 40, 1000); }).then(function () { return C.wait(1600); })
          .then(function () { return C.move('.pt-al:nth-of-type(2)', null, null, 900); }).then(function () { return C.wait(1800); });
      } },
      { dur: 8000, setup: function () { preset('wealth'); }, run: function (C) {
        return nav(C, 'docs').then(function () { return C.move('.pt-d1', 80, null, 900); }).then(C.click)
          .then(function () { pq('.pt-d1').classList.add('on'); P.classList.add('pdf-open'); return C.wait(1200); })
          .then(function () { return C.move('.pt-pl--t', null, null, 900); }).then(function () { return C.wait(2400); });
      } },
      { dur: 9500, setup: function () { preset('docs'); }, run: function (C) {
        return nav(C, 'msgs').then(function () { return C.wait(900); }).then(function () { return C.move('.pt-msg--me', 40, 40, 900); })
          .then(function () { return C.type('.pt-type', pq('.pt-type').dataset.text, 36); }).then(function () { return C.wait(2600); });
      } }
    ];
    var PT = new Tour(ptRoot, pch);
    PT.onChapter = function (i) {
      if (!feat) return; feat.classList.toggle('has-f', i > 0);
      each(feat.querySelectorAll('li'), function (l) { l.classList.toggle('on', Number(l.dataset.f) === i); });
    };
    if (reduce) PT.play(0, true);
  }

  /* ---- I'ECO Capital: stations explain themselves; the house glows as returns arrive ---- */
  var vh = document.querySelector('.vh');
  if (vh) {
    var frame = vh.querySelector('.vh-frame'), vtip = vh.querySelector('.vh-tip');
    var showSt = function (g) {
      if (!g) { vtip.hidden = true; each(vh.querySelectorAll('.vh-s'), function (x) { x.classList.remove('on'); }); return; }
      var r = g.querySelector('circle').getBoundingClientRect(), f = frame.getBoundingClientRect(), label = Array.prototype.map.call(g.querySelectorAll('text'), function (t) { return t.textContent; }).join(' ');
      each(vh.querySelectorAll('.vh-s'), function (x) { x.classList.toggle('on', x === g); });
      vtip.innerHTML = ''; var b = document.createElement('b'); b.textContent = label; vtip.appendChild(b); vtip.appendChild(document.createTextNode(g.dataset.tip));
      vtip.hidden = false;
      var x = r.left + r.width / 2 - f.left; x = Math.max(140, Math.min(f.width - 140, x));
      vtip.style.left = x + 'px'; vtip.style.top = (r.top - f.top) + 'px';
    };
    each(vh.querySelectorAll('.vh-s'), function (g) {
      g.addEventListener('mouseenter', function () { showSt(g); }); g.addEventListener('mouseleave', function () { showSt(null); });
      g.addEventListener('focus', function () { showSt(g); }); g.addEventListener('blur', function () { showSt(null); });
      g.addEventListener('click', function () { showSt(g); });
    });
    if (!reduce) setInterval(function () { if (vh.classList.contains('is-in')) { vh.classList.remove('pulse'); void vh.offsetWidth; vh.classList.add('pulse'); } }, 4200);
  }

  /* ---- reporting calendar: months light up in turn ---- */
  each(document.querySelectorAll('.rc-m'), function (m, k) { each(m.querySelectorAll('i'), function (i, j) { i.style.transitionDelay = (300 + k * 90 + j * 140) + 'ms'; }); });

  /* ---- stress test: VECTOR against a common approach ----
     The same example futures book, ten trading days stylised from each event. Each approach only
     knows what has already happened: volatility is estimated each day from the moves so far. */
  var st = $('stress');
  if (st) (function () {
var A = ['eq', 'rt', 'fx', 'en', 'mt'];
var W0 = { eq: .35, rt: -.25, fx: .15, en: .15, mt: .10 };
var VOL = { eq: .18, rt: .07, fx: .08, en: .32, mt: .15 };
var NAME = { eq: 'Long equity index futures', rt: 'Short government bond futures', fx: 'Long US dollar futures', en: 'Long energy futures', mt: 'Long gold futures' };
var SC = {
  gfc: { gap: [0,0,0,0,0,0,0,0,0,0], r: { eq: [-9,-4,2,-7,-5,4,-3,-6,1,-2], rt: [1.2,.6,-.3,1,.8,-.5,.4,.9,-.2,.3], fx: [1.5,.8,-.4,1.2,.9,-.6,.5,1,-.3,.4], en: [-6,-4,3,-5,-6,2,-4,-5,1,-3], mt: [-3,2,-1,-2,1,1,-2,1,0,1] } },
  covid: { gap: [1,0,0,0,0,0,0,0,0,0], r: { eq: [-7.6,4.9,-4.9,-9.5,9.3,-5.2,-12,6,-5.2,9.4], rt: [1,-.5,.8,1.2,-1,.5,1,-.6,.4,-.8], fx: [.5,.3,1,1.5,-.5,1,2,-.8,1.2,-1], en: [-24,10,-4,-5,2,-6,-10,5,-6,3], mt: [.2,-1,-3,-3,2,-2,-2,4,-1,5] } },
  rates: { gap: [0,0,0,0,0,0,0,0,0,0], r: { eq: [-2,-3.9,1,-1.5,-2.5,1.5,-3,.8,-1.8,2], rt: [-1,-1.5,.4,-.8,-1.2,.5,-1.4,.3,-.9,.6], fx: [.8,1,-.3,.6,.9,-.4,1.1,-.2,.7,-.5], en: [2,-3,1.5,-2,-4,3,-2,1,-3,2], mt: [-1,-1.5,.5,-1,-1.2,.8,-1.3,.4,-.6,.9] } },
  gap: { gap: [1,0,0,0,0,0,0,0,0,0], r: { eq: [-1.5,-.8,.4,-.3,.6,.2,-.4,.5,.3,.2], rt: [.3,.2,-.1,.1,-.2,0,.1,-.1,0,-.1], fx: [.2,.1,0,.1,-.1,0,.1,0,0,0], en: [-18,-3,2,-2,1.5,-1,1,-1.5,.5,1], mt: [.5,.3,-.2,.1,0,.2,-.1,.1,0,.1] } }
};
var CAP = .045, THEME = .40, STOP = .08, LAM = .8;
function pvol(w, sig) { var v = 0; A.forEach(function (a) { v += Math.pow(w[a] * sig[a], 2); }); return Math.sqrt(v); }
function weights(kind) {
  var w = {}; A.forEach(function (a) { w[a] = W0[a]; });
  if (kind !== 'vector') return w;
  A.forEach(function (a) { w[a] = W0[a] * Math.min(1, CAP / (Math.abs(W0[a]) * VOL[a])); });
  var gross = 0; A.forEach(function (a) { gross += Math.abs(w[a]); });
  var theme = w.eq + w.en; if (theme > THEME * gross) { var k = THEME * gross / theme; w.eq *= k; w.en *= k; }
  return w;
}
function run(kind, scen, G, L) {
  var S = SC[scen], w = weights(kind), sig = {}, sig0 = {}, posL = {}, stopped = {};
  A.forEach(function (a) { sig[a] = sig0[a] = VOL[a] / Math.sqrt(252); posL[a] = 0; });
  var pv0 = pvol(w, sig0), eqv = 0, peak = 0, worst = 0, mdd = 0, path = [0], acts = [], gs = 0, mult = 1, flat = false, resized = false;
  for (var d = 0; d < 10; d++) {
    var s = 1;
    if (kind === 'voltgt' || kind === 'vector') s = Math.min(1, pv0 / pvol(w, sig));
    if (kind === 'vector') { if (s < .9 && !resized) { resized = true; acts.push({ d: d, k: 'resize' }); } s *= mult; if (flat) s = 0; }
    var gross = 0; A.forEach(function (a) { if (!(kind === 'stops' && stopped[a])) gross += Math.abs(w[a]); });
    gs += G * s * gross;
    var ret = 0;
    A.forEach(function (a) {
      if (kind === 'stops' && stopped[a]) return;
      var r = S.r[a][d] / 100, c = G * s * w[a] * r;
      if (kind === 'stops') {
        var nl = posL[a] + Math.sign(w[a]) * r;
        if (nl <= -STOP) { if (!S.gap[d]) c = G * Math.abs(w[a]) * (-(STOP + .003) - posL[a]); stopped[a] = 1; acts.push({ d: d, k: 'stop', a: a }); }
        posL[a] = nl;
      }
      ret += c;
    });
    if (kind === 'vector' && !flat && ret < -L) { if (!S.gap[d]) ret = -(L + .0025); mult *= .5; acts.push({ d: d, k: 'limit', gap: !!S.gap[d] }); }
    eqv = (1 + eqv) * (1 + ret) - 1;
    worst = Math.min(worst, ret); peak = Math.max(peak, eqv);
    var dd = (1 + eqv) / (1 + peak) - 1; mdd = Math.min(mdd, dd);
    if (kind === 'vector' && !flat && dd <= -3 * L) { flat = true; acts.push({ d: d, k: 'breaker' }); }
    A.forEach(function (a) { var r = S.r[a][d] / 100; sig[a] = Math.sqrt(LAM * sig[a] * sig[a] + (1 - LAM) * r * r); });
    path.push(eqv);
  }
  return { path: path, end: eqv, worst: worst, mdd: mdd, avgGross: gs / 10, acts: acts, w: w };
}

    var TXT = {
      gfc: 'Ten days stylised from October 2008: equities and energy fall hard while government bonds rally, which hurts a short bond position.',
      covid: 'Ten days stylised from March 2020, starting with the overnight collapse in oil and the sharpest swings in equities in decades.',
      rates: 'Ten days stylised from 2022: inflation forces rates higher, equities and bonds fall together, the dollar strengthens.',
      gap: 'Oil reopens sharply lower after an overnight event, before anyone can trade, then settles.'
    };
    var CDESC = {
      static: 'Keeps the same positions whatever happens. Common in long-only portfolios that rebalance on a calendar.',
      stops: 'Closes each position after an 8% move against it. Widely used by discretionary traders. An overnight gap can jump straight past the stop.',
      voltgt: 'Scales the whole book to a fixed volatility. Widely used by systematic funds. It reacts only once volatility has risen, and has no limit on any single position.'
    };
    var CNAME = { static: 'Static allocation', stops: 'Fixed stop-losses', voltgt: 'Volatility targeting' };
    var scen = 'gfc', comp = 'stops', G = 1, L = 0.02;
    var pct = function (v, d) { var s = (v * 100).toFixed(d == null ? 1 : d); return (v > 0.00049 ? '+' : v < -0.00049 ? '−' : '') + s.replace('-', ''); };
    var NS = 'http://www.w3.org/2000/svg';
    var chart = function (rv, rc) {
      var svg = $('st-chart'), W = 560, H = 250, x0 = 44, x1 = 548, y0 = 14, y1 = 214;
      var all = rv.path.concat(rc.path, [-3 * L]); var lo = Math.min.apply(null, all), hi = Math.max.apply(null, all.concat([0]));
      var step = (hi - lo) > 0.12 ? 0.04 : (hi - lo) > 0.06 ? 0.02 : 0.01;
      lo = Math.floor(lo / step - 0.3) * step; hi = Math.max(step, Math.ceil(hi / step + 0.2) * step);
      var X = function (d) { return x0 + (x1 - x0) * d / 10; }, Y = function (v) { return y0 + (y1 - y0) * (hi - v) / (hi - lo); };
      var h = '';
      for (var v = lo; v <= hi + 1e-9; v += step) { var yy = Y(v).toFixed(1); h += '<path class="' + (Math.abs(v) < 1e-9 ? 'g0' : 'g') + '" d="M' + x0 + ' ' + yy + 'H' + x1 + '"/><text x="' + (x0 - 8) + '" y="' + (+yy + 4) + '" text-anchor="end">' + pct(v, 0) + '%</text>'; }
      for (var d = 0; d <= 10; d += 2) h += '<text x="' + X(d) + '" y="' + (y1 + 22) + '" text-anchor="middle">' + (d === 0 ? 'Start' : 'Day ' + d) + '</text>';
      var yb = Y(-3 * L).toFixed(1);
      h += '<path class="lim" d="M' + x0 + ' ' + yb + 'H' + x1 + '"/><text class="liml" x="' + (x1 - 2) + '" y="' + (yb - 6) + '" text-anchor="end">VECTOR circuit breaker ' + pct(-3 * L) + '%</text>';
      var line = function (p) { return p.map(function (v, d) { return (d ? 'L' : 'M') + X(d).toFixed(1) + ' ' + Y(v).toFixed(1); }).join(''); };
      h += '<path class="lc draw" d="' + line(rc.path) + '"/><path class="lv draw" d="' + line(rv.path) + '"/>';
      var LAB = { limit: 'Loss limit', resize: 'Resized', breaker: 'Breaker' }, seen = {};
      rv.acts.forEach(function (a) {
        var x = X(a.d + 1), y = Y(rv.path[a.d + 1]), up = seen[a.d] ? -34 : -20; seen[a.d] = 1;
        h += '<g class="act"><circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="4.5"/><text x="' + x.toFixed(1) + '" y="' + (y - up).toFixed(1) + '" text-anchor="middle">' + LAB[a.k] + '</text></g>';
      });
      svg.innerHTML = h;
    };
    var render = function () {
      var rv = run('vector', scen, G, L), rc = run(comp, scen, G, L);
      chart(rv, rc);
      $('st-cname').textContent = $('st-cth').textContent = CNAME[comp];
      $('st-cdesc').textContent = CDESC[comp];
      var rows = [
        ['Result after ten days', rv.end, rc.end, 1, pct],
        ['Worst single day', rv.worst, rc.worst, 1, pct],
        ['Largest fall from peak', rv.mdd, rc.mdd, 1, pct],
        ['Average gross exposure', rv.avgGross, rc.avgGross, 0, function (v) { return Math.round(v * 100) + ''; }]
      ];
      $('st-tab').innerHTML = rows.map(function (r) {
        var better = r[3] ? (r[1] > r[2] + 1e-6 ? 1 : r[2] > r[1] + 1e-6 ? 2 : 0) : 0;
        return '<tr><td>' + r[0] + '</td><td class="' + (better === 1 ? 'win' : '') + '">' + r[4](r[1]) + '%</td><td class="' + (better === 2 ? 'win' : '') + '">' + r[4](r[2]) + '%</td></tr>';
      }).join('') + '<tr><td>Risk actions taken</td><td>' + rv.acts.length + '</td><td>' + (comp === 'stops' ? rc.acts.length + ' stops' : comp === 'voltgt' ? 'Continuous' : '0') + '</td></tr>';
      var w = rv.w, gs = 0; Object.keys(w).forEach(function (a) { gs += Math.abs(w[a]); });
      $('st-book').innerHTML = A.map(function (a) { return '<li><span>' + NAME[a] + '</span><b>' + Math.round(Math.abs(W0[a]) * G * 100) + '% → ' + Math.round(Math.abs(w[a]) * G * 100) + '%</b></li>'; }).join('');
      var D = function (d) { return 'Day ' + (d + 1) + ': '; }, flags = [['ok', 'Before the event: positions sized to volatility and the equity and energy theme capped, gross exposure ' + Math.round(G * 100) + '% → ' + Math.round(gs * G * 100) + '%']];
      rv.acts.forEach(function (a) {
        if (a.k === 'resize') flags.push(['ok', D(a.d) + 'volatility has risen, so the book is scaled down before the next move']);
        if (a.k === 'limit') flags.push([a.gap ? 'bad' : 'warn', D(a.d) + (a.gap ? 'the market opened beyond the ' + pct(-L) + '% limit overnight; the desk de-risks by half at the open' : 'daily loss limit reached at ' + pct(-L) + '%; the desk de-risks by half')]);
        if (a.k === 'breaker') flags.push(['bad', D(a.d) + 'circuit breaker at ' + pct(-3 * L) + '% from peak; the book is closed for review']);
      });
      if (!rv.acts.some(function (a) { return a.k === 'breaker'; })) flags.push(['idle', 'Circuit breaker armed at ' + pct(-3 * L) + '% from peak, three times the daily limit, and not needed']);
      $('st-flags').innerHTML = flags.map(function (f) { return '<li class="' + f[0] + '">' + f[1] + '</li>'; }).join('');
      var diff = rv.end - rc.end, dd = rv.mdd - rc.mdd;
      $('st-explain').textContent = TXT[scen] + ' ' + (dd > 0.0005 ? 'Here VECTOR’s largest fall from peak is ' + (dd * 100).toFixed(1) + ' points smaller than ' + CNAME[comp].toLowerCase() + '.' : 'Here both approaches hold the fall to a similar size.') + (comp === 'stops' ? ' Stops act only after each position has already lost 8%.' : comp === 'voltgt' ? ' Volatility targeting cuts risk too, but only once volatility has already risen.' : ' A static book takes the whole move.');
    };
    each(st.querySelectorAll('.st-scen button'), function (b) { b.addEventListener('click', function () { scen = b.dataset.s; each(st.querySelectorAll('.st-scen button'), function (x) { x.setAttribute('aria-pressed', String(x === b)); }); render(); }); });
    each(st.querySelectorAll('.st-comp button'), function (b) { b.addEventListener('click', function () { comp = b.dataset.c; each(st.querySelectorAll('.st-comp button'), function (x) { x.setAttribute('aria-pressed', String(x === b)); }); render(); }); });
    $('st-gross').addEventListener('input', function (e) { G = Number(e.target.value) / 100; $('st-gross-o').textContent = e.target.value + '%'; render(); });
    $('st-limit').addEventListener('input', function (e) { L = Number(e.target.value) / 100; $('st-limit-o').textContent = Number(e.target.value).toFixed(1) + '%'; render(); });
    render();
  })();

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
