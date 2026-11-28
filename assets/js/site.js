// AI Stack: small progressive enhancements. The site works without this file.
(function () {
  // Mobile nav
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // Theme toggle: follows the device by default; a click picks light/dark and remembers it.
  var root = document.documentElement;
  var themeBtn = document.querySelector('.theme-toggle');
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      var current = root.getAttribute('data-theme') ||
        (window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
      var next = current === 'light' ? 'dark' : 'light';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('theme', next); } catch (e) {}
    });
  }

  // Layer filter on the briefs index
  var grid = document.querySelector('[data-filterable]');
  var buttons = document.querySelectorAll('.filters button');
  var empty = document.querySelector('[data-empty]');
  function applyFilter(f) {
    if (!grid) return;
    var shown = 0;
    grid.querySelectorAll('.card').forEach(function (c) {
      var layers = (c.getAttribute('data-layers') || '').split(' ');
      var ok = f === 'all' || layers.indexOf(f) !== -1;
      c.hidden = !ok;
      if (ok) shown++;
    });
    if (empty) empty.hidden = shown > 0;
  }
  buttons.forEach(function (b) {
    b.addEventListener('click', function () {
      buttons.forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
      b.setAttribute('aria-pressed', 'true');
      applyFilter(b.getAttribute('data-filter'));
    });
  });
  applyFilter('all');

  // Home map: pick a stage or an interest to open its detail panel.
  // Without JS, stage links simply go to the layer page.
  var detail = document.getElementById('map-detail');
  if (detail) {
    var panels = detail.querySelectorAll('[data-panel]');
    var stageLinks = document.querySelectorAll('#pipe a[data-select]');
    var interestBtns = document.querySelectorAll('#pipe .interest');
    var select = function (slug, fromInterest) {
      panels.forEach(function (p) { p.hidden = p.getAttribute('data-panel') !== slug; });
      stageLinks.forEach(function (a) {
        if (a.getAttribute('data-select') === slug) a.setAttribute('aria-current', 'true');
        else a.removeAttribute('aria-current');
      });
      interestBtns.forEach(function (b) {
        b.setAttribute('aria-pressed', fromInterest && b.getAttribute('data-select') === slug ? 'true' : 'false');
      });
      var r = detail.getBoundingClientRect();
      if (r.top < 64 || r.top > window.innerHeight - 160) {
        detail.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    };
    stageLinks.forEach(function (a) {
      a.addEventListener('click', function (e) { e.preventDefault(); select(a.getAttribute('data-select'), false); });
    });
    interestBtns.forEach(function (b) {
      b.addEventListener('click', function () { select(b.getAttribute('data-select'), true); });
    });
    if (stageLinks.length) stageLinks[0].setAttribute('aria-current', 'true');
  }

  // Reading progress on articles
  var bar = document.querySelector('.progress');
  var article = document.querySelector('article');
  if (bar && article) {
    var onScroll = function () {
      var r = article.getBoundingClientRect();
      var total = r.height - window.innerHeight;
      var pct = total > 0 ? Math.min(100, Math.max(0, (-r.top / total) * 100)) : 100;
      bar.style.width = pct + '%';
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }
})();
