/* Orbit — big, obvious course tabs.
   Each tab shows one group of sections; the hero only appears on the first tab.
   URL: ?tab=choice (old #choice deep links are mapped to the matching tab). */
(function () {
  'use strict';
  var cfg = window.ORBIT_TABS;
  if (!cfg || !cfg.tabs || !cfg.tabs.length) return;
  var main = document.querySelector('main');
  if (!main) return;
  var params = new URLSearchParams(location.search);
  var hash = decodeURIComponent((location.hash || '').replace(/^#/, ''));
  var tabs = cfg.tabs;

  function tabForSection(id) {
    for (var i = 0; i < tabs.length; i++) {
      if (tabs[i].sections && tabs[i].sections.indexOf(id) >= 0) return tabs[i];
    }
    return null;
  }

  var active = null;
  var wanted = params.get('tab');
  for (var i = 0; i < tabs.length; i++) {
    if (tabs[i].id === wanted) { active = tabs[i]; break; }
  }
  if (!active) active = tabForSection(hash);
  if (!active) active = tabs[0];

  var nav = document.querySelector('.course-tabs');
  if (!nav) {
    nav = document.createElement('nav');
    nav.className = 'course-tabs';
    nav.setAttribute('aria-label', '课程栏目');
    nav.innerHTML = tabs.map(function (t) {
      var count = t.count ? '<b>' + t.count + '</b>' : '';
      return '<a href="?tab=' + encodeURIComponent(t.id) + '" data-tab="' + t.id + '">' + t.label + count + '</a>';
    }).join('');
    main.insertBefore(nav, main.firstChild);
  }
  function syncTabsHeight() {
    var h = nav.offsetHeight || 52;
    document.documentElement.style.setProperty('--tabs-h', h + 'px');
  }
  window.addEventListener('resize', syncTabsHeight);

  var sections = Array.prototype.filter.call(main.children, function (el) {
    return el.tagName === 'SECTION';
  });
  var hero = document.querySelector('.course-hero, .comp-hero, .pg-hero, .hero');
  var marquee = document.querySelector('.marquee');

  function applyTab(tab, syncUrl) {
    if (!tab) return;
    active = tab;
    Array.prototype.forEach.call(nav.querySelectorAll('a'), function (a) {
      var href = a.getAttribute('href') || '';
      a.classList.toggle('active', href === '?tab=' + active.id);
    });
    sections.forEach(function (sec) {
      if (!sec.id) return;
      sec.hidden = active.sections.indexOf(sec.id) < 0;
    });
    if (hero) hero.hidden = !active.hero;
    if (marquee) marquee.hidden = !active.hero;
    syncTabsHeight();
    if (syncUrl && window.history && history.replaceState) {
      try {
        var next = new URLSearchParams(location.search);
        next.set('tab', active.id);
        history.replaceState(null, '', '?' + next.toString() + (location.hash || ''));
      } catch (_) {}
    }
  }

  function findTab(id) {
    for (var j = 0; j < tabs.length; j++) {
      if (tabs[j].id === id) return tabs[j];
    }
    return null;
  }

  applyTab(active, false);

  window.ORBIT_SHOW_TAB = function (id) {
    var t = findTab(id) || tabForSection(id);
    if (t) applyTab(t, true);
    return t;
  };

  window.addEventListener('hashchange', function () {
    var h = decodeURIComponent((location.hash || '').replace(/^#/, ''));
    if (h && (!active.sections || active.sections.indexOf(h) < 0)) {
      var t = tabForSection(h);
      if (t) applyTab(t, true);
    }
  });

  if (hash) {
    setTimeout(function () {
      var el = document.getElementById(hash);
      if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 80);
  }
})();
