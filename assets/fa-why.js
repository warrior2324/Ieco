/* Financial advisory, Why I'ECO: three circles in the middle of the page. Selecting a circle (or its tab) shows
   that quality's explanation underneath. It advances by itself until the visitor chooses one. */
(function () {
  var t = document.querySelector('.tw'); if (!t) return;
  var cs = t.querySelectorAll('.tw-c'), bs = t.querySelectorAll('.tw-tab'), ds = t.querySelectorAll('.tw-d');
  var cur = 0, timer = 0, chosen = false, visible = false, DUR = 7000;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var each = function (l, f) { Array.prototype.forEach.call(l, f); };
  function set(i) {
    cur = i;
    each(cs, function (c) { c.classList.toggle('on', +c.dataset.i === i); });
    each(bs, function (b) { b.setAttribute('aria-selected', String(+b.dataset.i === i)); });
    each(ds, function (d, k) { d.classList.toggle('on', k === i); d.setAttribute('aria-hidden', String(k !== i)); });
  }
  function run() { clearTimeout(timer); if (reduce || chosen || !visible) return; timer = setTimeout(function () { set((cur + 1) % bs.length); run(); }, DUR); }
  function pick(i) { chosen = true; clearTimeout(timer); t.classList.add('is-chosen'); set(i); }
  each(bs, function (b) { b.addEventListener('click', function () { pick(+b.dataset.i); }); });
  each(cs, function (c) {
    c.addEventListener('click', function () { pick(+c.dataset.i); });
    c.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(+c.dataset.i); } });
  });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) {
    es.forEach(function (e) { visible = e.isIntersecting; if (visible) { t.classList.add('is-in'); run(); } else clearTimeout(timer); });
  }, { threshold: 0.3 }).observe(t);
  else { visible = true; t.classList.add('is-in'); }
})();
