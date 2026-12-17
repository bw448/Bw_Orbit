const CACHE = 'orbit-shell-v52';
const PAGE_CACHE = 'orbit-ebook-pages-v1';
const MAX_EBOOK_PAGES = 80;
const CORE_SHELL = [
  './index.html',
  './sem2-1.html',
  './remote.html',
  './ebook.html',
  './assets/apple.css?v=4',
  './assets/orbit.css?v=2',
  './assets/pwa.js?v=2',
  './assets/course-tabs.js?v=4',
  './assets/math-render.js?v=3',
  './assets/ai-core.js?v=2',
  './assets/study.js?v=4',
  './assets/ebooks/books.js?v=6'
];

self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(
    caches.open(CACHE).then(c =>
      Promise.allSettled(CORE_SHELL.map(url => c.add(url)))
    ).catch(() => {})
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(
        keys.filter(k => k !== CACHE && k !== PAGE_CACHE).map(k => caches.delete(k))
      ))
      .then(() => self.clients.claim())
  );
});

function trimCache(cacheName, maxItems) {
  caches.open(cacheName).then(cache => {
    cache.keys().then(keys => {
      if (keys.length <= maxItems) return;
      const drop = keys.slice(0, keys.length - maxItems);
      drop.forEach(k => cache.delete(k));
    });
  }).catch(() => {});
}

function offlineResponse(pathname) {
  const html = '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">' +
    '<meta name="viewport" content="width=device-width,initial-scale=1">' +
    '<title>Orbit · 暂时离线</title>' +
    '<style>body{font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;background:#fff;color:#1d1d1f;display:grid;place-items:center;min-height:100vh;margin:0;padding:24px;text-align:center}.box{max-width:420px}h1{font-size:22px;margin:0 0 10px}p{font-size:14px;color:#6e6e73;line-height:1.7;margin:0 0 20px}button,a{display:inline-block;padding:10px 18px;border-radius:999px;font-size:13px;text-decoration:none;margin:4px}button{background:#0071e3;color:#fff;border:0;cursor:pointer}a{border:1px solid #d2d2d7;color:#1d1d1f}</style>' +
    '</head><body><div class="box"><h1>网络连接暂时中断</h1>' +
    '<p>当前页面（' + pathname.replace(/[<>&"]/g, '') + '）尚未缓存在本机。请检查网络后重试，不会强行跳回首页。</p>' +
    '<button onclick="location.reload()">重新加载</button><a href="sem2-1.html">返回大二上</a></div></body></html>';
  return new Response(html, { status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8' } });
}

self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;
  if (e.request.method !== 'GET') return;

  const p = url.pathname;
  // Pass large binary downloads straight through to network.
  if (/\.(pdf|docx|zip|mp4|mov|webm)$/i.test(p) ||
      p.includes('/assets/ebooks/download/') ||
      p.includes('/assets/papers/') ||
      p.includes('/assets/resources/') ||
      p.includes('/assets/handbooks/')) {
    return;
  }

  // E-book rendered page images: Cache-First with bounded LRU cache (instant page flips!).
  if (p.includes('/assets/ebooks/pages/')) {
    e.respondWith(
      caches.open(PAGE_CACHE).then(cache =>
        cache.match(e.request).then(cached => {
          if (cached) return cached;
          return fetch(e.request).then(resp => {
            if (resp && resp.ok) {
              cache.put(e.request, resp.clone());
              trimCache(PAGE_CACHE, MAX_EBOOK_PAGES);
            }
            return resp;
          });
        })
      )
    );
    return;
  }

  // HTML page navigations & HTML prefetches: Stale-While-Revalidate keyed by pathname.
  const isNav = e.request.mode === 'navigate' || /\.html?$/i.test(p) || p.endsWith('/');
  if (isNav) {
    const pageKey = url.origin + (p.endsWith('/') ? p + 'index.html' : p);
    e.respondWith(
      caches.open(CACHE).then(cache =>
        cache.match(pageKey).then(cached => {
          const networkFetch = fetch(e.request).then(resp => {
            if (resp && resp.ok && (resp.headers.get('content-type') || '').includes('text/html')) {
              cache.put(pageKey, resp.clone());
            }
            return resp;
          }).catch(() => null);

          if (cached) {
            e.waitUntil(networkFetch);
            return cached;
          }
          return networkFetch.then(resp => resp || offlineResponse(p));
        })
      )
    );
    return;
  }

  // Versioned & static site assets (CSS, JS, SVG, covers, books.js): Stale-While-Revalidate.
  e.respondWith(
    caches.open(CACHE).then(cache =>
      cache.match(e.request).then(cached => {
        const networkFetch = fetch(e.request).then(resp => {
          if (resp && resp.ok) cache.put(e.request, resp.clone());
          return resp;
        }).catch(() => null);

        if (cached) {
          e.waitUntil(networkFetch);
          return cached;
        }
        return networkFetch.then(resp => resp || cache.match(e.request, { ignoreSearch: true }) || Response.error());
      })
    )
  );
});
