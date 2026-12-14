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

  function applyTab(tab, syncUrl, push, clearHash) {
    if (!tab) return;
    active = tab;
    window.ORBIT_ACTIVE_TAB = active.id;
    Array.prototype.forEach.call(nav.querySelectorAll('a'), function (a) {
      var href = a.getAttribute('href') || '';
      var dt = a.getAttribute('data-tab') || '';
      a.classList.toggle('active', dt === active.id || href === '?tab=' + active.id);
    });
    sections.forEach(function (sec) {
      if (!sec.id) return;
      sec.hidden = active.sections.indexOf(sec.id) < 0;
    });
    if (hero) hero.hidden = !active.hero;
    if (marquee) marquee.hidden = !active.hero;
    syncTabsHeight();
    if (syncUrl && window.history) {
      try {
        var next = new URLSearchParams(location.search);
        next.set('tab', active.id);
        var nextHash = clearHash ? '' : (location.hash || '');
        var nextUrl = (location.pathname || '') + '?' + next.toString() + nextHash;
        if (push && history.pushState) history.pushState(null, '', nextUrl);
        else if (history.replaceState) history.replaceState(null, '', nextUrl);
      } catch (_) {}
    }
    try {
      window.dispatchEvent(new CustomEvent('orbit:tabchange', { detail: { tab: active.id, sections: active.sections || [] } }));
    } catch (_) {}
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
    if (t) applyTab(t, true, false, false);
    return t;
  };

  function parseSamePageTabHref(href) {
    if (!href) return null;
    if (href.indexOf('?tab=') === 0) return href;
    // Also intercept links pointing to the current page, e.g. "remote.html?tab=homeworks"
    if (href.indexOf('?tab=') > 0 && href.indexOf('://') < 0 && href.charAt(0) !== '/') {
      var page = href.split('?')[0];
      var cur = (location.pathname || '').split('/').pop() || '';
      if (page && cur && page.toLowerCase() === cur.toLowerCase()) {
        return href.slice(href.indexOf('?'));
      }
    }
    return null;
  }

  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest('a[href]');
    if (!a || a.target) return;
    var href = a.getAttribute('href') || '';
    var tabHref = parseSamePageTabHref(href);
    if (tabHref) {
      var qPart = tabHref.split('#')[0];
      var hPart = tabHref.indexOf('#') >= 0 ? tabHref.slice(tabHref.indexOf('#') + 1) : '';
      var tabId = new URLSearchParams(qPart).get('tab');
      var t = findTab(tabId);
      if (!t) return;
      e.preventDefault();
      if (typeof window.hideView === 'function') window.hideView();
      applyTab(t, true, true, !hPart);
      if (hPart) {
        if (window.history && history.replaceState) {
          try { history.replaceState(null, '', (location.pathname || '') + qPart + '#' + hPart); } catch (_) {}
        }
        var target = document.getElementById(decodeURIComponent(hPart));
        if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      } else {
        window.scrollTo(0, 0);
      }
      return;
    }
    if (href.charAt(0) === '#' && href.length > 1) {
      var sid = decodeURIComponent(href.slice(1));
      var st = tabForSection(sid);
      if (st && st !== active) {
        if (typeof window.hideView === 'function') window.hideView();
        applyTab(st, true, false, false);
      }
    }
  });

  window.addEventListener('popstate', function () {
    var p = new URLSearchParams(location.search);
    var h = decodeURIComponent((location.hash || '').replace(/^#/, ''));
    var t = findTab(p.get('tab')) || tabForSection(h) || tabs[0];
    if (t && t !== active) applyTab(t, false);
  });

  window.addEventListener('hashchange', function () {
    var h = decodeURIComponent((location.hash || '').replace(/^#/, ''));
    if (h && (!active.sections || active.sections.indexOf(h) < 0)) {
      var t = tabForSection(h);
      if (t) applyTab(t, true, false, false);
    }
  });

  if (hash) {
    setTimeout(function () {
      var el = document.getElementById(hash);
      if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 80);
  }
})();
