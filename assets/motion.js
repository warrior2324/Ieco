/* Atmosphere: header state on scroll and a slow reveal of each block as it enters the view. */
(function () {
  'use strict';
  var header = document.querySelector('#app > div > header');
  function onScroll() { if (header) header.classList.toggle('scrolled', window.scrollY > 24); }
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
  if (!('IntersectionObserver' in window) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var blocks = document.querySelectorAll('#app section > div');
  var seen = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
  Array.prototype.forEach.call(blocks, function (el, i) {
    if (el.closest('.hero-art') || el.closest('.hero-photo') || el.closest('form')) return;
    el.classList.add('rv'); seen.observe(el);
  });
})();

// interest form: show the confirmation once the visitor has self-certified
document.addEventListener('submit', function (e) { var f = e.target; if (!f.matches || !f.matches('form[data-interest]')) return; e.preventDefault(); f.hidden = true; var d = f.parentNode.querySelector('[data-done]'); if (d) d.hidden = false; });
