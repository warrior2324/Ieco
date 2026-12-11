/* Financial advisory, Why I'ECO: the three circles and the three qualities answer each other. */
(function () {
  var t = document.querySelector('.tri'); if (!t) return;
  var cs = t.querySelectorAll('.tri-c'), bs = t.querySelectorAll('.tri-i'), cur = 0, timer = 0;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var set = function (i) { cur = i; Array.prototype.forEach.call(cs, function (c) { c.classList.toggle('on', +c.dataset.i === i); }); Array.prototype.forEach.call(bs, function (b) { b.setAttribute('aria-pressed', String(+b.dataset.i === i)); }); };
  var run = function () { clearInterval(timer); if (!reduce) timer = setInterval(function () { set((cur + 1) % 3); }, 5200); };
  Array.prototype.forEach.call(bs, function (b) { b.addEventListener('click', function () { set(+b.dataset.i); run(); }); });
  Array.prototype.forEach.call(cs, function (c) { c.addEventListener('click', function () { set(+c.dataset.i); run(); }); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { t.classList.add('is-in'); set(cur); run(); } else clearInterval(timer); }); }, { threshold: 0.3 }).observe(t);
  else { t.classList.add('is-in'); set(0); }
})();
