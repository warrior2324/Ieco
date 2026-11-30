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

// Mobile menu: a "Menu" button that opens the header navigation as a full-screen panel (phones and small tablets only).
(function () {
  'use strict';
  var mq = window.matchMedia('(max-width: 900px)');
  var root = document.documentElement;
  var ru = (root.lang || '').toLowerCase().indexOf('ru') === 0;
  var label = { open: ru ? 'Меню' : 'Menu', close: ru ? 'Закрыть' : 'Close' };
  function header() { return document.querySelector('#app > div > header'); }
  if (!header()) return;

  var btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'm-menu-btn';
  btn.setAttribute('aria-expanded', 'false');
  btn.setAttribute('aria-controls', 'm-nav');
  btn.innerHTML = '<span class="m-menu-lines" aria-hidden="true"><i></i><i></i></span><span class="m-menu-label">' + label.open + '</span>';
  document.body.appendChild(btn);

  function panel() { var h = header(); return h && h.firstElementChild; }
  function setOpen(open) {
    root.classList.toggle('nav-open', open);
    btn.setAttribute('aria-expanded', String(open));
    btn.querySelector('.m-menu-label').textContent = open ? label.close : label.open;
    var p = panel();
    if (p) { p.id = 'm-nav'; if (open) { var first = p.querySelector('nav a'); if (first) first.focus({ preventScroll: true }); } }
    if (!open) btn.focus({ preventScroll: true });
  }
  btn.addEventListener('click', function () { setOpen(!root.classList.contains('nav-open')); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && root.classList.contains('nav-open')) setOpen(false);
    // keep keyboard focus inside the open menu
    if (e.key === 'Tab' && root.classList.contains('nav-open')) {
      var items = [btn].concat(Array.prototype.slice.call((panel() || document).querySelectorAll('a[href], button')));
      var i = items.indexOf(document.activeElement);
      if (e.shiftKey && i <= 0) { e.preventDefault(); items[items.length - 1].focus(); }
      else if (!e.shiftKey && i === items.length - 1) { e.preventDefault(); items[0].focus(); }
    }
  });
  document.addEventListener('click', function (e) {
    if (root.classList.contains('nav-open') && e.target.closest && e.target.closest('#app > div > header a')) setOpen(false);
  });
  (mq.addEventListener ? mq.addEventListener.bind(mq, 'change') : mq.addListener.bind(mq))(function (e) { if (!e.matches) setOpen(false); });
})();

// interest form: show the confirmation once the visitor has self-certified
document.addEventListener('submit', function (e) { var f = e.target; if (!f.matches || !f.matches('form[data-interest]')) return; e.preventDefault(); f.hidden = true; var d = f.parentNode.querySelector('[data-done]'); if (d) d.hidden = false; });
