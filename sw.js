const CACHE = 'orbit-shell-v48';
const ASSETS = [
  './', './index.html', './guide.html', './semesters.html', './sem2-1.html', './sem2-2.html', './sem3-1.html', './sem3-2.html',
  './remote.html', './python.html', './python-guide.html', './kaoyan-remote.html', './zero-remote.html',
  './zero-python.html', './ebook.html', './bw-talk.html', './opensource.html', './nature-geo.html', './nature-notes.html', './maogai.html', './probability.html', './arcgis.html', './competitions.html', './manifest.webmanifest',
  './assets/orbit.css', './assets/apple.css', './assets/apple.css?v=2', './assets/landing.css', './assets/landing.css?v=7', './assets/landing.js', './assets/landing.js?v=2', './assets/guide.css?v=3', './assets/guide.js?v=3', './assets/onboarding.js?v=1', './assets/ebook.css?v=7', './assets/ebook.js?v=9', './assets/python-papers.css', './assets/course.css', './assets/course.css?v=4', './assets/course.js', './assets/quiz.css?v=5', './assets/quiz.js?v=13', './assets/course-ai.css?v=2', './assets/course-ai.js?v=3', './assets/arcgis.css?v=3', './assets/arcgis.js?v=4', './assets/maogai.js?v=5', './assets/maogai.css?v=4', './assets/python-guide.css?v=2', './assets/python-guide.js?v=5', './assets/competitions.css', './assets/competitions.css?v=2', './assets/competitions.js', './assets/bw.css', './assets/bw.css?v=4', './assets/bw.js', './assets/bw.js?v=2', './assets/cloudbase-config.js', './assets/cloudbase-config.js?v=2', './assets/competitions-data.js', './assets/notes.css', './assets/nature-notes.css?v=1', './assets/nature-notes.js?v=1', './assets/ai.css', './assets/ai.css?v=3', './assets/study.css', './assets/course-tabs.js?v=3', './assets/opensource.css?v=2', './assets/opensource.js?v=1', './assets/opensource-data.js?v=20261110', './assets/rs-ai.css?v=6', './assets/rs-ai.css?v=7', './assets/rs-appendix.css?v=3', './assets/rs-appendix.js?v=6', './assets/rs-appendix-data.js?v=2',
  './assets/math-render.js?v=1', './assets/ai.js', './assets/ai.js?v=6', './assets/study.js?v=2', './assets/study.js?v=3',
  './assets/rs-ai.js?v=8', './assets/rs-ai.js?v=10', './assets/glossary.js?v=4', './assets/glossary.js?v=6',
  './assets/pwa.js',
  './assets/ebooks/books.js?v=5',
  './assets/ebooks/covers/nature.jpg', './assets/ebooks/covers/maogai.jpg', './assets/ebooks/covers/probability.jpg', './assets/ebooks/covers/remote.jpg', './assets/ebooks/covers/arcgis.jpg',
  './assets/pdfjs/pdf.min.js', './assets/pdfjs/pdf.worker.min.js',
  './assets/codemirror/codemirror.min.css', './assets/codemirror/codemirror.min.js',
  './assets/codemirror/mode/python/python.min.js',
  './assets/codemirror/addon/edit/closebrackets.min.js', './assets/codemirror/addon/edit/matchbrackets.min.js',
  './assets/vendor/anime.min.js',
  './assets/icon-192.png', './assets/icon-512.png',
  './assets/homework/ch2-1.png', './assets/homework/ch2-2.png',
  './assets/homework/hw4-ir-scanner.svg', './assets/homework/hw5-color-mixing.svg', './assets/homework/hw5-mean-kernel.svg'
];
self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).catch(() => {}));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;
  if (e.request.method !== 'GET') return;
  // Never cache large downloads or handle them in the SW.
  if (/\.(pdf|docx|zip|mp4|mov|webm)$/i.test(url.pathname) || url.pathname.includes('/assets/ebooks/') || url.pathname.includes('/assets/papers/')) return;

  function networkFirst(request) {
    const cacheKey = request.mode === 'navigate' ? (url.origin + url.pathname) : request;
    return fetch(request, { cache: 'no-store' }).then(function (resp) {
      if (resp && resp.ok) {
        const copy = resp.clone();
        caches.open(CACHE).then(function (c) { c.put(cacheKey, copy); });
      }
      return resp;
    }).catch(function () {
      return caches.match(request).then(function (r) {
        return r || caches.match(request, { ignoreSearch: true });
      }).then(function (r) {
        return r || (request.mode === 'navigate' ? caches.match('./index.html') : Response.error());
      });
    });
  }
  e.respondWith(networkFirst(e.request));
});
