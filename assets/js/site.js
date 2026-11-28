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
