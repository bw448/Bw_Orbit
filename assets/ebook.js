/* Orbit e-books — library cards, search/filter, progress memory, and fast page-image reader. */
(function () {
  'use strict';
  var FALLBACK_BOOKS = [
    {
      id: "nature",
      title: "自然地理学",
      author: "吴成基 主编",
      subject: "自然地理",
      pages: 337,
      size: "30.7 MB",
      file: "assets/ebooks/download/nature.pdf",
      webFile: "assets/ebooks/download/nature.pdf",
      webSize: "30.7 MB",
      pagesDir: "assets/ebooks/pages/nature/",
      cover: "assets/ebooks/covers/nature.jpg",
      desc: "从气候、地貌、水文到土壤与生态，把自然地理的系统框架读成一条线。"
    },
    {
      id: "maogai",
      title: "毛泽东思想和中国特色社会主义理论体系概论",
      author: "本书编写组 · 2023 年版",
      subject: "思想政治",
      pages: 284,
      size: "11.6 MB",
      file: "assets/ebooks/download/maogai.pdf",
      webFile: "assets/ebooks/download/maogai.pdf",
      webSize: "11.6 MB",
      pagesDir: "assets/ebooks/pages/maogai/",
      cover: "assets/ebooks/covers/maogai.jpg",
      desc: "2023 年版教材；按章节阅读，适合配合课堂进度和期末复习。"
    },
    {
      id: "probability",
      title: "概率论与数理统计",
      author: "盛骤 · 谢式千 · 潘承毅 · 第五版",
      subject: "数学基础",
      pages: 443,
      size: "17.0 MB",
      file: "assets/ebooks/download/probability.pdf",
      webFile: "assets/ebooks/download/probability.pdf",
      webSize: "17.0 MB",
      pagesDir: "assets/ebooks/pages/probability/",
      cover: "assets/ebooks/covers/probability.jpg",
      desc: "概率论与数理统计的经典教材；网页版为阅读压缩版，保留公式与例题。"
    },
    {
      id: "remote",
      title: "遥感导论",
      author: "梅安新 等编著",
      subject: "遥感",
      pages: 341,
      size: "26.9 MB",
      file: "assets/ebooks/download/remote.pdf",
      webFile: "assets/ebooks/download/remote.pdf",
      webSize: "26.9 MB",
      pagesDir: "assets/ebooks/pages/remote/",
      cover: "assets/ebooks/covers/remote.jpg",
      desc: "遥感课程的教材主线；严格按原书 8 章目录，和 Orbit 的 8 次标准作业、106 道题互相配合。"
    },
    {
      id: "arcgis",
      title: "ArcGIS 地理信息系统空间分析实验教程",
      author: "汤国安 等 · 第三版",
      subject: "GIS",
      pages: 576,
      size: "23.2 MB",
      file: "assets/ebooks/download/arcgis.pdf",
      webFile: "assets/ebooks/download/arcgis.pdf",
      webSize: "23.2 MB",
      pagesDir: "assets/ebooks/pages/arcgis/",
      cover: "assets/ebooks/covers/arcgis.jpg",
      desc: "空间分析实验教程；从 ArcMap 操作到空间分析流程，适合边看边练。"
    }
  ];

  var books = (Array.isArray(window.ORBIT_EBOOKS) && window.ORBIT_EBOOKS.length)
    ? window.ORBIT_EBOOKS
    : FALLBACK_BOOKS;

  var PROG_KEY = 'orbit.ebook.progress.v1';
  var grid = document.getElementById('bookGrid');
  var searchEl = document.getElementById('bookSearch');
  var chipsEl = document.getElementById('bookChips');
  var reader = document.getElementById('reader');
  var stage = document.getElementById('readerStage');
  var pageImg = document.getElementById('pageImage');
  var coverImg = document.getElementById('readerCover');
  var titleEl = document.getElementById('readerTitle');
  var pageLabel = document.getElementById('pageLabel');
  var progress = document.getElementById('readerProgress');
  var loading = document.getElementById('readerLoading');
  var download = document.getElementById('downloadBook');
  var downloadPart = document.getElementById('downloadPart');
  var readFull = document.getElementById('readFullBook');
  var previewNote = document.getElementById('readerPreviewNote');
  var prev = document.getElementById('prevPage');
  var next = document.getElementById('nextPage');
  var zoomOut = document.getElementById('zoomOut');
  var zoomIn = document.getElementById('zoomIn');
  var fitPage = document.getElementById('fitPage');
  var closeBtn = document.getElementById('closeReader');
  var pageJump = document.getElementById('pageJump');
  var jumpPage = document.getElementById('jumpPage');

  var pageNum = 1, zoom = 1, book = null, loadToken = 0, touchX = 0;
  var filter = { q: '', subject: 'all' };
  var prefetched = Object.create(null);

  function loadProgress() {
    try { return JSON.parse(localStorage.getItem(PROG_KEY) || '{}') || {}; } catch (e) { return {}; }
  }
  function saveBookPage(id, n) {
    if (!id || !n) return;
    try {
      var m = loadProgress();
      m[id] = n;
      localStorage.setItem(PROG_KEY, JSON.stringify(m));
    } catch (e) {}
  }

  function esc(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function pad(n) { return String(n).padStart(3, '0'); }

  function renderChips() {
    if (!chipsEl) return;
    var subjects = [];
    books.forEach(function (b) {
      if (b.subject && subjects.indexOf(b.subject) < 0) subjects.push(b.subject);
    });
    var html = '<button type="button" data-subj="all" class="' + (filter.subject === 'all' ? 'on' : '') + '">全部 (' + books.length + ')</button>';
    subjects.forEach(function (s) {
      html += '<button type="button" data-subj="' + esc(s) + '" class="' + (filter.subject === s ? 'on' : '') + '">' + esc(s) + '</button>';
    });
    chipsEl.innerHTML = html;
  }

  function renderCards() {
    if (!grid) return;
    var saved = loadProgress();
    var q = filter.q.trim().toLowerCase();
    var list = books.filter(function (b) {
      if (filter.subject !== 'all' && b.subject !== filter.subject) return false;
      if (q) {
        var hay = [b.title, b.author, b.subject, b.desc, b.id].join(' ').toLowerCase();
        if (hay.indexOf(q) < 0) return false;
      }
      return true;
    });
    if (!list.length) {
      grid.innerHTML = '<p class="book-empty">没有找到匹配的电子书。清空搜索关键词或点击“全部”即可查看全部 5 本教材。</p>';
      return;
    }
    grid.innerHTML = list.map(function (b) {
      var parts = b.parts ? ' · ' + b.parts + ' 卷' : '';
      var last = saved[b.id];
      var resume = (last && last > 1 && last <= b.pages)
        ? '<span class="book-resume">上次读到第 ' + last + ' 页</span>'
        : '';
      return '<button type="button" class="book-card" data-book="' + esc(b.id) + '" aria-label="阅读 ' + esc(b.title) + '">' +
        '<span class="book-cover"><img src="' + esc(b.cover) + '" alt="' + esc(b.title) + ' 封面" loading="lazy" decoding="async"></span>' +
        '<span class="book-body"><span class="book-subject">' + esc(b.subject) + '</span>' +
        '<span class="book-title">' + esc(b.title) + '</span>' +
        '<span class="book-author">' + esc(b.author) + '</span>' +
        resume +
        '<span class="book-meta"><span>全页阅读 · ' + b.pages + ' 页' + parts + '</span><span>' + esc(b.webSize || b.size) + ' 压缩版</span></span>' +
        '<span class="book-open">' + (last && last > 1 ? '继续阅读' : '开始阅读') + ' <span>↗</span></span></span></button>';
    }).join('');
  }

  function setLoading(on, text) {
    if (!loading) return;
    loading.hidden = !on;
    if (on) {
      loading.innerHTML = '<i></i><span>' + esc(text || '正在加载…') + '</span>';
    }
  }

  function totalPages() { return book ? book.pages : 0; }

  function updateControls() {
    if (downloadPart && book && (!book.partsDir || !book.parts)) downloadPart.hidden = true;
    var total = totalPages();
    if (pageLabel) pageLabel.textContent = total ? (pageNum + ' / ' + total) : '— / —';
    if (progress) progress.style.width = total ? (pageNum / total * 100) + '%' : '0%';
    if (prev) prev.disabled = !total || pageNum <= 1;
    if (next) next.disabled = !total || pageNum >= total;
    if (pageJump) {
      pageJump.max = total || '';
      if (document.activeElement !== pageJump) pageJump.value = total ? pageNum : '';
    }
    if (downloadPart && book && book.partsDir && book.parts) {
      var per = book.partPages || 50;
      var part = Math.floor((pageNum - 1) / per) + 1;
      var start = (part - 1) * per + 1;
      var end = Math.min(total, part * per);
      downloadPart.href = book.partsDir + 'part-' + String(part).padStart(2, '0') + '.pdf';
      downloadPart.setAttribute('download', 'part-' + String(part).padStart(2, '0') + '.pdf');
      downloadPart.textContent = '下载本部分（' + start + '—' + end + ' 页）';
      downloadPart.hidden = false;
    }
  }

  function pageSrc(n) {
    return book.pagesDir + pad(n) + '.jpg';
  }

  function prefetch(n) {
    if (!book || n < 1 || n > totalPages()) return;
    var src = pageSrc(n);
    if (prefetched[src]) return;
    prefetched[src] = true;
    var im = new Image();
    im.decoding = 'async';
    im.src = src;
  }

  function fitWidth() {
    var nw = pageImg.naturalWidth || 827;
    var nh = pageImg.naturalHeight || 1200;
    var availW = Math.max(120, stage.clientWidth - 26);
    var availH = Math.max(120, stage.clientHeight - 26);
    var scale = Math.min(availW / nw, availH / nh);
    return Math.max(100, Math.round(nw * scale));
  }

  function applyZoom() {
    if (!pageImg || !book) return;
    pageImg.style.width = Math.round(fitWidth() * zoom) + 'px';
  }

  function renderPage(bust) {
    if (!book || !pageImg) return;
    var myToken = loadToken;
    var targetBookId = book.id;
    var targetPage = pageNum;
    setLoading(true, '正在加载第 ' + pageNum + ' 页…');
    pageImg.onload = function () {
      if (myToken !== loadToken) return;
      saveBookPage(targetBookId, targetPage);
      if (coverImg) coverImg.hidden = true;
      setLoading(false);
      stage.scrollTop = 0;
      applyZoom();
      updateControls();
      prefetch(pageNum + 1);
      prefetch(pageNum + 2);
      prefetch(pageNum - 1);
    };
    pageImg.onerror = function () {
      if (myToken !== loadToken) return;
      showError('这一页暂时没有加载出来，可以点重试或下载完整版 PDF。');
    };
    applyZoom();
    pageImg.decoding = 'async';
    pageImg.src = pageSrc(pageNum) + (bust ? ('?t=' + Date.now()) : '');
    pageImg.alt = (book.title || '') + ' 第 ' + pageNum + ' 页';
  }

  function showError(text) {
    if (!loading) return;
    loading.hidden = false;
    loading.innerHTML = '<span>' + esc(text) + '</span><button type="button" class="reader-retry" id="retryPage">重试</button>';
    var retry = document.getElementById('retryPage');
    if (retry) retry.addEventListener('click', function () { renderPage(true); });
  }

  function openBook(id, initPage) {
    book = books.filter(function (b) { return b.id === id; })[0];
    if (!book) return;
    loadToken++;
    var saved = loadProgress()[book.id];
    if (initPage && isFinite(initPage)) {
      pageNum = Math.max(1, Math.min(book.pages, initPage));
    } else if (saved && isFinite(saved) && saved >= 1 && saved <= book.pages) {
      pageNum = saved;
    } else {
      pageNum = 1;
    }
    zoom = 1;
    if (pageJump) { pageJump.max = book.pages; pageJump.value = pageNum; pageJump.placeholder = '1—' + book.pages; }
    reader.hidden = false;
    document.body.classList.add('reader-open');
    titleEl.textContent = book.title;
    var dl = book.webFile || book.file;
    download.href = dl;
    download.setAttribute('download', dl.split('/').pop());
    if (readFull) { readFull.hidden = false; readFull.href = book.webFile || book.file; }
    if (previewNote) {
      previewNote.hidden = false;
      previewNote.textContent = '全页阅读 · ' + book.pages + ' 页';
    }
    if (coverImg) {
      coverImg.src = book.cover;
      coverImg.hidden = false;
    }
    if (pageImg) {
      pageImg.removeAttribute('src');
      pageImg.style.width = '';
      pageImg.hidden = false;
    }
    updateControls();
    renderPage();
  }

  function closeReader(skipHistory) {
    loadToken++;
    reader.hidden = true;
    document.body.classList.remove('reader-open');
    if (pageImg) { pageImg.removeAttribute('src'); pageImg.style.width = ''; }
    if (coverImg) coverImg.hidden = true;
    book = null;
    renderCards();
    if (!skipHistory && location.hash && location.hash.indexOf('#read-') === 0) {
      try { history.replaceState(null, '', (location.pathname || '') + '#library'); } catch (e) {}
    }
  }

  function go(delta) {
    if (!book) return;
    var target = pageNum + delta;
    if (target < 1 || target > totalPages()) return;
    pageNum = target;
    renderPage();
  }

  function jumpToPage() {
    if (!book || !pageJump) return;
    var n = parseInt(pageJump.value, 10);
    if (!isFinite(n)) { pageJump.focus(); return; }
    n = Math.max(1, Math.min(totalPages(), n));
    pageNum = n;
    renderPage();
  }

  function setZoom(delta) {
    if (!book || !pageImg) return;
    zoom = Math.max(0.6, Math.min(3, zoom + delta));
    applyZoom();
  }

  function checkHash() {
    if (location.hash && location.hash.indexOf('#read-') === 0) {
      var raw = decodeURIComponent(location.hash.slice(6));
      var pm = raw.match(/^(.+)-p(\d+)$/);
      if (pm) openBook(pm[1], parseInt(pm[2], 10));
      else openBook(raw);
    } else if (reader && !reader.hidden) {
      closeReader(true);
    }
  }

  if (grid) {
    grid.addEventListener('click', function (e) {
      var card = e.target.closest('[data-book]');
      if (card) openBook(card.getAttribute('data-book'));
    });
  }
  if (chipsEl) {
    chipsEl.addEventListener('click', function (e) {
      var b = e.target.closest('[data-subj]');
      if (!b) return;
      filter.subject = b.getAttribute('data-subj');
      renderChips();
      renderCards();
    });
  }
  if (searchEl) {
    var st = null;
    searchEl.addEventListener('input', function () {
      clearTimeout(st);
      st = setTimeout(function () {
        filter.q = searchEl.value;
        if (filter.q.trim()) filter.subject = 'all';
        renderChips();
        renderCards();
      }, 90);
    });
  }
  if (closeBtn) closeBtn.addEventListener('click', function () { closeReader(false); });
  if (prev) prev.addEventListener('click', function () { go(-1); });
  if (next) next.addEventListener('click', function () { go(1); });
  if (jumpPage) jumpPage.addEventListener('click', jumpToPage);
  if (pageJump) pageJump.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') { e.preventDefault(); jumpToPage(); }
  });
  if (zoomOut) zoomOut.addEventListener('click', function () { setZoom(-0.15); });
  if (zoomIn) zoomIn.addEventListener('click', function () { setZoom(0.15); });
  if (fitPage) fitPage.addEventListener('click', function () { zoom = 1; applyZoom(); });
  if (stage) {
    stage.addEventListener('touchstart', function (e) {
      touchX = e.changedTouches[0].clientX;
    }, { passive: true });
    stage.addEventListener('touchend', function (e) {
      var dx = e.changedTouches[0].clientX - touchX;
      if (Math.abs(dx) > 55) go(dx > 0 ? -1 : 1);
    }, { passive: true });
  }
  document.addEventListener('keydown', function (e) {
    if (!reader || reader.hidden) return;
    if (e.key === 'Escape') closeReader();
    if (document.activeElement && /INPUT|TEXTAREA/.test(document.activeElement.tagName)) return;
    if (e.key === 'ArrowLeft') go(-1);
    if (e.key === 'ArrowRight') go(1);
  });
  window.addEventListener('resize', function () {
    if (book && reader && !reader.hidden && pageImg) applyZoom();
  });
  window.addEventListener('hashchange', checkHash);

  renderChips();
  renderCards();
  checkHash();
})();
