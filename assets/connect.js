/* Connect page: the form stays closed until the visitor chooses how to reach us. */
(function () {
  var card = document.querySelector('.cn-card'); if (!card) return;
  var opts = document.querySelectorAll('.cn-opt[data-open]'), more = card.querySelector('.cn-more'), form = card.querySelector('.cx-form');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var each = function (l, f) { Array.prototype.forEach.call(l, f); };
  function open(mode, scroll) {
    var tab = card.querySelector('.cx-tab[data-mode="' + mode + '"]');
    card.hidden = false; card.classList.add('is-open');
    if (tab) tab.click();
    each(opts, function (o) { var on = o.dataset.open === mode; o.setAttribute('aria-expanded', String(on)); o.classList.toggle('on', on); });
    if (scroll) setTimeout(function () { card.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); }, 60);
  }
  each(opts, function (o) { o.addEventListener('click', function () { open(o.dataset.open, true); }); });
  if (more) more.addEventListener('click', function () {
    var on = more.getAttribute('aria-expanded') !== 'true';
    more.setAttribute('aria-expanded', String(on)); form.classList.toggle('show-more', on);
  });
  var fromLink = function () {
    if (location.hash === '#book') open('booking', true);
    else if (/[?&]for=/.test(location.search) || location.hash === '#form') open('message', location.hash === '#form');
  };
  fromLink(); window.addEventListener('hashchange', fromLink);
})();
