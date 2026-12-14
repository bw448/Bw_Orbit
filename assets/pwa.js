if ('serviceWorker' in navigator) {
  window.addEventListener('load', function () {
    navigator.serviceWorker.register('sw.js').then(function (reg) { reg.update(); }).catch(function () {});
  });
}

/* Mobile site menu: the desktop gn-links are hidden under 900px, so expose a
   clearly labelled button instead of leaving only the brand. */
(function () {
  function buildMobileNav() {
    var header = document.querySelector('.global-nav, header.nav');
    if (!header) return;
    var links = header.querySelector('.gn-links');
    if (!links || header.querySelector('.mobile-nav')) return;
    var details = document.createElement('details');
    details.className = 'mobile-nav';
    var summary = document.createElement('summary');
    summary.textContent = '菜单';
    var panel = document.createElement('div');
    panel.className = 'mobile-nav-panel';
    Array.prototype.forEach.call(links.querySelectorAll('a'), function (a) {
      var b = document.createElement('a');
      b.href = a.getAttribute('href');
      b.textContent = a.textContent;
      if (a.classList.contains('active')) b.className = 'active';
      panel.appendChild(b);
    });
    details.appendChild(summary);
    details.appendChild(panel);
    var inner = header.querySelector('.gn-inner') || header;
    var right = inner.querySelector('.gn-right, .nav-right');
    inner.insertBefore(details, right || null);
    details.addEventListener('click', function (e) {
      if (e.target.closest('a')) details.removeAttribute('open');
    });
    document.addEventListener('click', function (e) {
      if (!e.target.closest('.mobile-nav')) details.removeAttribute('open');
    });
  }

  /* Smart hover/touch prefetcher: warms SW cache for internal HTML pages before click lands. */
  function initPrefetch() {
    if (location.protocol !== 'http:' && location.protocol !== 'https:') return;
    var conn = navigator.connection;
    if (conn && (conn.saveData || /2g/i.test(conn.effectiveType || ''))) return;
    var seen = Object.create(null);
    seen[location.origin + location.pathname] = true;

    function warm(a) {
      if (!a || a.hasAttribute('download') || a.target === '_blank') return;
      var raw = a.getAttribute('href') || '';
      if (!raw || raw.charAt(0) === '#' || raw.charAt(0) === '?') return;
      var url;
      try { url = new URL(a.href, location.href); } catch (e) { return; }
      if (url.origin !== location.origin) return;
      if (!/\.html?$/i.test(url.pathname) && !url.pathname.endsWith('/')) return;
      var key = url.origin + url.pathname;
      if (seen[key]) return;
      seen[key] = true;
      fetch(key, { credentials: 'same-origin' }).catch(function () {});
    }

    document.addEventListener('pointerenter', function (e) {
      var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
      if (a) warm(a);
    }, true);
    document.addEventListener('touchstart', function (e) {
      var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
      if (a) warm(a);
    }, { capture: true, passive: true });
  }

  function boot() {
    buildMobileNav();
    initPrefetch();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
