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

  // Theme toggle: light by default; a click switches light/dark and remembers it.
  var root = document.documentElement;
  var themeBtn = document.querySelector('.theme-toggle');
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      var current = root.getAttribute('data-theme') || 'light';
      var next = current === 'light' ? 'dark' : 'light';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('theme', next); } catch (e) {}
    });
  }

  // Layer filter on the briefs index
  var grid = document.querySelector('[data-filterable]');
  var buttons = document.querySelectorAll('.filters button');
  var empty = document.querySelector('[data-empty]');
  // ?topic=slug (from the "Trending now" chips) narrows the list to one topic.
  // ?area=technology|space|energy (home page buttons) narrows it to a group of topics.
  var AREAS = {
    technology: { label: 'Technology: AI, chips & data centers', topics: ['chips', 'pc-chips', 'memory', 'optics', 'ai-cloud', 'robots'] },
    space: { label: 'Space: SpaceX & satellites', topics: ['spacex', 'starlink', 'satellite-phones', 'space-data-centers'] },
    energy: { label: 'Energy: power, grids & turbines', topics: ['ai-power', 'gas-turbines', 'transformers'] }
  };
  var topicMatch = /[?&]topic=([a-z0-9-]+)/.exec(location.search);
  var areaMatch = /[?&]area=([a-z]+)/.exec(location.search);
  var area = areaMatch && AREAS[areaMatch[1]] ? AREAS[areaMatch[1]] : null;
  var topic = topicMatch ? topicMatch[1] : '';
  var wanted = area ? area.topics : (topic ? [topic] : null);
  var topicNote = document.querySelector('.topic-active');
  if (wanted && grid) {
    var chip = topic && !area ? document.querySelector('.trend[data-topic="' + topic + '"]') : null;
    if (chip) chip.setAttribute('aria-current', 'true');
    if (topicNote) {
      var label = area ? area.label : (chip ? chip.firstChild.textContent : topic.replace(/-/g, ' '));
      topicNote.querySelector('strong').textContent = label;
      topicNote.hidden = false;
    }
  }
  function applyFilter(f) {
    if (!grid) return;
    var shown = 0;
    grid.querySelectorAll('.card').forEach(function (c) {
      var layers = (c.getAttribute('data-layers') || '').split(' ');
      var topics = (c.getAttribute('data-topics') || '').split(' ');
      var ok = (f === 'all' || layers.indexOf(f) !== -1) && (!wanted || wanted.some(function (t) { return topics.indexOf(t) !== -1; }));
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

// Contact form (Web3Forms): send without leaving the page; plain POST still works without JS.
(function () {
  var form = document.getElementById('contact-form');
  if (!form) return;
  var status = form.querySelector('.form-status');
  var btn = form.querySelector('button[type="submit"]');
  if (/[?&]sent=1/.test(location.search)) { status.textContent = 'Thanks, your message was sent.'; status.className = 'form-status ok'; }
  var key = form.querySelector('[name="access_key"]').value;
  if (!key || key.indexOf('WEB3FORMS') === 0) {
    btn.disabled = true;
    status.textContent = 'The contact form is being set up and will be available shortly.';
    return;
  }
  // Work-email check: valid format, no free/personal providers, no throwaway inboxes.
  var emailInput = form.querySelector('#cf-email');
  var emailError = form.querySelector('#cf-email-error');
  var BLOCKED = ('gmail.com googlemail.com yahoo.com yahoo.co.uk ymail.com rocketmail.com hotmail.com hotmail.co.uk ' +
    'outlook.com live.com msn.com icloud.com me.com mac.com aol.com proton.me protonmail.com pm.me gmx.com gmx.net ' +
    'gmx.de mail.com email.com yandex.com yandex.ru zoho.com zohomail.com tutanota.com tuta.io fastmail.com hey.com ' +
    'qq.com 163.com 126.com sina.com naver.com daum.net web.de t-online.de orange.fr free.fr laposte.net libero.it ' +
    'rediffmail.com comcast.net verizon.net att.net sbcglobal.net cox.net charter.net bellsouth.net earthlink.net ' +
    'mailinator.com guerrillamail.com guerrillamail.net sharklasers.com 10minutemail.com tempmail.com temp-mail.org ' +
    'yopmail.com trashmail.com getnada.com dispostable.com maildrop.cc throwawaymail.com fakeinbox.com mintemail.com ' +
    'moakt.com emailondeck.com mailnesia.com spamgourmet.com burnermail.io').split(' ');
  function emailProblem(v) {
    v = (v || '').trim().toLowerCase();
    var m = /^[a-z0-9._%+-]+@([a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,})$/.exec(v);
    if (!m) return 'Please enter a valid email address.';
    var domain = m[1];
    for (var i = 0; i < BLOCKED.length; i++) {
      if (domain === BLOCKED[i] || domain.slice(-(BLOCKED[i].length + 1)) === '.' + BLOCKED[i])
        return 'Please use your work or organization email. Personal and temporary addresses (like Gmail or Outlook) aren\'t accepted.';
    }
    return '';
  }
  function showEmailProblem() {
    var p = emailProblem(emailInput.value);
    emailError.textContent = p;
    emailInput.setCustomValidity(p);
    emailInput.setAttribute('aria-invalid', p ? 'true' : 'false');
    return !p;
  }
  emailInput.addEventListener('blur', function () { if (emailInput.value) showEmailProblem(); });
  emailInput.addEventListener('input', function () { if (emailError.textContent) showEmailProblem(); });

  form.addEventListener('submit', function (e) {
    if (!showEmailProblem()) { e.preventDefault(); emailInput.focus(); return; }
    if (!window.fetch) return;
    e.preventDefault();
    btn.disabled = true; status.className = 'form-status'; status.textContent = 'Sending…';
    fetch(form.action, { method: 'POST', headers: { 'Accept': 'application/json' }, body: new FormData(form) })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (d && d.success) { form.reset(); status.textContent = 'Thanks, your message was sent.'; status.className = 'form-status ok'; }
        else { status.textContent = 'Sorry, that didn\'t go through. Please try again in a minute.'; status.className = 'form-status err'; }
      })
      .catch(function () { status.textContent = 'Sorry, that didn\'t go through. Please try again in a minute.'; status.className = 'form-status err'; })
      .then(function () { btn.disabled = false; });
  });
})();
