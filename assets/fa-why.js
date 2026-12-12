/* Financial advisory, Why I'ECO: three circles and three qualities move together.
   One description panel cross-fades, so nothing on the page jumps. Advances every 7 s, pauses on hover or focus. */
(function () {
  var t = document.querySelector('.tri'); if (!t) return;
  var cs = t.querySelectorAll('.tri-c'), bs = t.querySelectorAll('.tri-i'), ds = t.querySelectorAll('.tri-d');
  var cur = 0, timer = 0, paused = false, visible = false, DUR = 7000;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var each = function (l, f) { Array.prototype.forEach.call(l, f); };
  function set(i) {
    cur = i;
    each(cs, function (c) { c.classList.toggle('on', +c.dataset.i === i); });
    each(bs, function (b) { var on = +b.dataset.i === i; b.setAttribute('aria-pressed', String(on)); b.classList.remove('run'); });
    each(ds, function (d, k) { d.classList.toggle('on', k === i); d.setAttribute('aria-hidden', String(k !== i)); });
    if (!reduce && visible && !paused) { void bs[i].offsetWidth; bs[i].classList.add('run'); }
  }
  function run() { clearTimeout(timer); if (reduce || paused || !visible) return; timer = setTimeout(function () { set((cur + 1) % bs.length); run(); }, DUR); }
  each(bs, function (b) { b.addEventListener('click', function () { set(+b.dataset.i); run(); }); });
  each(cs, function (c) { c.addEventListener('click', function () { set(+c.dataset.i); run(); }); });
  t.addEventListener('mouseenter', function () { paused = true; clearTimeout(timer); t.classList.add('is-paused'); });
  t.addEventListener('mouseleave', function () { paused = false; t.classList.remove('is-paused'); set(cur); run(); });
  t.addEventListener('focusin', function () { paused = true; clearTimeout(timer); t.classList.add('is-paused'); });
  t.addEventListener('focusout', function () { paused = false; t.classList.remove('is-paused'); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) {
    es.forEach(function (e) { visible = e.isIntersecting; if (visible) { t.classList.add('is-in'); set(cur); run(); } else clearTimeout(timer); });
  }, { threshold: 0.35 }).observe(t);
  else { visible = true; t.classList.add('is-in'); set(0); }
})();
