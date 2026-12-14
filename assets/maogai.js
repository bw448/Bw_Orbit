/* Orbit Maoism module — 2026 exam map, literature readings, material analysis, banks, points & essays. */
(function () {
  'use strict';
  var B = window.MAOGAI_BANK;
  var S = window.MAOGAI_SPECIAL || { points: [], real: [], confusions: [] };
  var M = window.MAOGAI_MATERIALS || { meta: {}, readings: [], cases: [] };
  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function byId(id) { return document.getElementById(id); }
  function debounce(fn, ms) {
    var t = null;
    return function () {
      var ctx = this, args = arguments;
      clearTimeout(t);
      t = setTimeout(function () { fn.apply(ctx, args); }, ms || 110);
    };
  }
  function onSectionVisible(secId, initFn) {
    var done = false;
    function run() {
      if (done) return;
      var sec = byId(secId);
      if (sec && sec.hidden) return;
      done = true;
      initFn();
    }
    window.addEventListener('orbit:tabchange', run);
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
    else setTimeout(run, 0);
  }
  function isCh5New(ch) {
    return /第五章\s*中国特色社会主义理论体系的形成发展/.test(ch || '');
  }

  /* 2026 score bar + tips */
  var ef = (M.meta && M.meta.examFormat) || null;
  var scoreEl = byId('mgScoreBar');
  if (scoreEl && ef && ef.score) {
    var totalScore = ef.score.reduce(function (s, x) { return s + (x.total || 0); }, 0) || 100;
    scoreEl.innerHTML =
      '<div class="mg-score-track">' + ef.score.map(function (x, i) {
        var pct = (x.total || 0) / totalScore * 100;
        return '<span class="mg-score-seg s' + i + '" style="width:' + pct + '%">' +
          '<i>' + esc(x.name) + '</i><b>' + (x.approx ? '≈ ' : '') + esc(x.total) + ' 分</b>' +
          '<small>' + esc(x.detail || '') + '</small></span>';
      }).join('') + '</div>' +
      '<p class="mg-score-note">说明：20 单选（20 分，今年无多选）+ 5 简答（50 分）已由通知明确；1 道材料分析题按总分 100 推算约 30 分，具体以卷面为准。</p>';
  }
  var tipsEl = byId('mgExamTips');
  if (tipsEl && ef && ef.tips) {
    tipsEl.innerHTML =
      '<div class="mg-latest-k">2026-12 最新考情与备考策略</div>' +
      '<ul class="mg-latest-list">' + ef.tips.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul>' +
      '<div class="mg-latest-links">' +
        '<a href="?tab=materials">去读 31 篇考纲课后文献 + 练 10 道材料分析题 ›</a>' +
        '<a href="?tab=essay">去背 118 道大题（主攻 50 分简答） ›</a>' +
        '<a href="?tab=choice">去刷 20 分单选（跳过多选） ›</a>' +
      '</div>';
  }

  /* mark Ch 5 inside courseSections rendered by course.js */
  var secWrap = byId('courseSections');
  if (secWrap) {
    Array.prototype.forEach.call(secWrap.querySelectorAll('.course-note'), function (el) {
      if (el.textContent.indexOf('第五章') >= 0 && el.textContent.indexOf('不作为考点') >= 0) {
        el.classList.add('mg-skip');
        var badge = el.querySelector('.badge');
        if (badge) badge.textContent = '今年不考';
      }
    });
  }

  /* material analysis cases (lazy mounted when tab visible) */
  var caseBox = byId('mgCases');
  if (caseBox && M.cases && M.cases.length) {
    var ct = byId('mgCaseTotal');
    if (ct) ct.textContent = M.cases.length;
    onSectionVisible('cases', function () {
    var cases = M.cases;
    var cchSel = byId('mgCaseChapter');
    var cchaps = [];
    cases.forEach(function (c) { if (c.chapter && cchaps.indexOf(c.chapter) < 0) cchaps.push(c.chapter); });
    if (cchSel) cchaps.forEach(function (ch) {
      var o = document.createElement('option'); o.value = ch; o.textContent = ch; cchSel.appendChild(o);
    });
    var cMastery = {};
    try { cMastery = JSON.parse(localStorage.getItem('orbit.maogai.cases') || '{}') || {}; } catch (e) { cMastery = {}; }
    function saveCMastery() {
      try { localStorage.setItem('orbit.maogai.cases', JSON.stringify(cMastery)); } catch (e) {}
      var done = cases.filter(function (c) { return cMastery[c.id] === 1; }).length;
      var prog = byId('mgCaseProg');
      if (prog) prog.textContent = '已掌握 ' + done + ' / ' + cases.length;
    }
    var cState = { q: '', chapter: '', kind: '', hideOk: false };
    function renderCases() {
      var list = cases.filter(function (c) {
        if (cState.chapter && c.chapter !== cState.chapter) return false;
        if (cState.kind && c.kind !== cState.kind) return false;
        if (cState.hideOk && cMastery[c.id] === 1) return false;
        if (cState.q) {
          var hay = [
            c.title, c.chapter, c.year, (c.relatedLit || []).join(' '),
            (c.materials || []).map(function (m) { return m.text; }).join(' '),
            (c.questions || []).map(function (q) { return q.q + ' ' + (q.points || []).join(' '); }).join(' '),
            (c.keywords || []).join(' ')
          ].join(' ').toLowerCase();
          if (hay.indexOf(cState.q.toLowerCase()) < 0) return false;
        }
        return true;
      });
      caseBox.innerHTML = list.length ? list.map(function (c) {
        var st = cMastery[c.id];
        var isReal = c.kind === '真题';
        var mats = (c.materials || []).map(function (m) {
          return '<div class="mg-mat"><b>' + esc(m.label) + '</b><p>' + esc(m.text) + '</p></div>';
        }).join('');
        var qs = (c.questions || []).map(function (q) {
          return '<div class="mg-cq"><div class="mg-cq-q">' + esc(q.q) + '</div>' +
            '<div class="mg-cq-ans"><ol>' +
            (q.points || []).map(function (pt) { return '<li>' + esc(pt.replace(/^[①-⑩]/, '')) + '</li>'; }).join('') +
            '</ol></div></div>';
        }).join('');
        var kws = (c.keywords || []).map(function (k) { return '<span class="mg-kw">' + esc(k) + '</span>'; }).join('');
        return '<article class="mg-case' + (isReal ? ' is-real' : '') + '" data-cid="' + esc(c.id) + '">' +
          '<div class="mg-case-head"><div>' +
            '<div class="mg-case-meta">' +
              '<span class="mg-case-kind' + (isReal ? '' : ' sim') + '">' + esc(c.year) + '</span>' +
              '<span class="mg-case-chip">' + esc(c.score) + '</span>' +
              '<span class="mg-case-chip">' + esc(c.chapter) + '</span>' +
            '</div>' +
            '<h3>' + esc(c.title) + '</h3>' +
            (c.relatedLit && c.relatedLit.length ? '<div class="mg-case-lit">对应课后文献：' + esc(c.relatedLit.join('；')) + '</div>' : '') +
          '</div>' +
          '<div class="mg-case-mastery">' +
            '<button type="button" class="mg-mark' + (st === 1 ? ' on ok' : '') + '" data-cm="' + esc(c.id) + '" data-v="1">会</button>' +
            '<button type="button" class="mg-mark' + (st === 0 ? ' on bad' : '') + '" data-cm="' + esc(c.id) + '" data-v="0">再练</button>' +
          '</div></div>' +
          '<div class="mg-case-body">' +
            '<div class="mg-mat-list">' + mats + '</div>' +
            '<div class="mg-case-qs">' + qs + '</div>' +
            '<button type="button" class="mg-case-reveal" data-reveal="' + esc(c.id) + '">展开本题参考答案</button>' +
            (kws ? '<div class="mg-case-kws">' + kws + '</div>' : '') +
            (c.tip ? '<div class="mg-case-tip"><b>审题与踩分提示</b>' + esc(c.tip) + '</div>' : '') +
          '</div></article>';
      }).join('') : '<p class="mg-count">没有匹配的材料分析题。</p>';
      var cc = byId('mgCaseCount');
      if (cc) cc.textContent = '显示 ' + list.length + ' / ' + cases.length + ' 道材料分析题';
      saveCMastery();
    }
    var cSearch = byId('mgCaseSearch');
    if (cSearch) cSearch.addEventListener('input', debounce(function () { cState.q = this.value.trim(); renderCases(); }, 110));
    if (cchSel) cchSel.addEventListener('change', function () { cState.chapter = this.value; renderCases(); });
    var cKind = byId('mgCaseKind');
    if (cKind) cKind.addEventListener('change', function () { cState.kind = this.value; renderCases(); });
    var cHideAns = byId('mgCaseHideAns');
    if (cHideAns) cHideAns.addEventListener('click', function () {
      var on = caseBox.classList.toggle('hide-ans');
      cHideAns.classList.toggle('on', on);
      cHideAns.setAttribute('aria-pressed', String(on));
      cHideAns.textContent = on ? '显示全部答案' : '先遮住答案自测';
    });
    var cHideOk = byId('mgCaseHideOk');
    if (cHideOk) cHideOk.addEventListener('click', function () {
      cState.hideOk = !cState.hideOk;
      cHideOk.classList.toggle('on', cState.hideOk);
      cHideOk.setAttribute('aria-pressed', String(cState.hideOk));
      renderCases();
    });
    caseBox.addEventListener('click', function (e) {
      var mbtn = e.target.closest('[data-cm]');
      if (mbtn) {
        var cid = mbtn.dataset.cm;
        var val = Number(mbtn.dataset.v);
        if (cMastery[cid] === val) delete cMastery[cid];
        else cMastery[cid] = val;
        renderCases();
        return;
      }
      var rbtn = e.target.closest('[data-reveal]');
      if (rbtn) {
        var card = rbtn.closest('.mg-case');
        if (card) {
          var shown = card.classList.toggle('revealed');
          rbtn.textContent = shown ? '收起本题参考答案' : '展开本题参考答案';
        }
      }
    });
    renderCases();
    });
  }

  /* textbook reading literature (lazy mounted when tab visible) */
  var readBox = byId('mgReadings');
  if (readBox && M.readings && M.readings.length) {
    var rChapters = M.readings;
    var activeLitCount = rChapters.reduce(function (s, ch) { return s + (ch.skip ? 0 : (ch.items || []).length); }, 0);
    var lt = byId('mgLitTotal');
    if (lt) lt.textContent = activeLitCount;
    onSectionVisible('readings', function () {
    var rChSel = byId('mgLitChapter');
    if (rChSel) rChapters.forEach(function (ch) {
      var o = document.createElement('option');
      o.value = ch.chapterId;
      o.textContent = ch.chapter + (ch.skip ? '（今年不考）' : '');
      rChSel.appendChild(o);
    });
    var rState = { q: '', chapterId: '', hideCh5: true };
    function renderReadings() {
      var shownCh = 0, shownLit = 0;
      var html = rChapters.map(function (ch) {
        if (rState.hideCh5 && ch.skip) return '';
        if (rState.chapterId && ch.chapterId !== rState.chapterId) return '';
        var items = (ch.items || []).filter(function (it) {
          if (!rState.q) return true;
          var hay = [
            ch.chapter, it.title, it.source, it.time, it.core,
            (it.excerpts || []).map(function (x) { return x.text; }).join(' '),
            (it.examAngles || []).join(' '), (it.keywords || []).join(' ')
          ].join(' ').toLowerCase();
          return hay.indexOf(rState.q.toLowerCase()) >= 0;
        });
        if (!items.length) return '';
        shownCh++;
        shownLit += items.length;
        var thinkHTML = (ch.thinkingQuestions && ch.thinkingQuestions.length)
          ? '<div class="mg-rch-think"><b>本章思考题（大题源头）：</b>' + esc(ch.thinkingQuestions.map(function (q, idx) { return (idx + 1) + '. ' + q; }).join('　')) + '</div>'
          : '';
        var itemsHTML = items.map(function (it, idx) {
          var exHTML = (it.excerpts || []).map(function (ex) {
            return '<div class="mg-lit-quote"><span>' + esc(ex.label) + '</span><p>' + esc(ex.text) + '</p></div>';
          }).join('');
          var angHTML = (it.examAngles && it.examAngles.length)
            ? '<div class="mg-lit-angles"><b>材料题常考切入点：</b><ul>' + it.examAngles.map(function (a) { return '<li>' + esc(a) + '</li>'; }).join('') + '</ul></div>'
            : '';
          var kwHTML = (it.keywords && it.keywords.length)
            ? '<div class="mg-case-kws">' + it.keywords.map(function (k) { return '<span class="mg-kw">' + esc(k) + '</span>'; }).join('') + '</div>'
            : '';
          return '<details class="mg-lit"' + (ch.skip ? '' : (idx === 0 && !rState.q ? ' open' : (rState.q ? ' open' : ''))) + '>' +
            '<summary><span class="mg-lit-n">' + String(idx + 1).padStart(2, '0') + '</span>' +
            '<span class="mg-lit-t">' + esc(it.title) + '<small>' + esc(it.source) + '</small></span>' +
            '<span class="mg-lit-time">' + esc(it.time || '') + '</span></summary>' +
            '<div class="mg-lit-body">' +
              '<p class="mg-lit-core">' + esc(it.core) + '</p>' +
              exHTML + angHTML + kwHTML +
            '</div></details>';
        }).join('');
        return '<section class="mg-rch' + (ch.skip ? ' is-skip' : '') + '">' +
          '<div class="mg-rch-head"><h3>' + esc(ch.chapter) + (ch.skip ? '<span class="mg-skip-tag">今年不考</span>' : '') + '</h3>' +
          '<div class="mg-rch-meta"><span>教材 P.' + esc(ch.bookPage) + ' · ' + items.length + ' 篇文献</span>' +
          (ch.ebookPage ? '<a class="mg-rch-book" href="ebook.html#read-maogai-p' + esc(ch.ebookPage) + '" target="_blank" rel="noopener">翻看电子书第 ' + esc(ch.ebookPage) + ' 页 ↗</a>' : '') +
          '</div></div>' + thinkHTML + '<div class="mg-lit-list">' + itemsHTML + '</div></section>';
      }).join('');
      readBox.innerHTML = html || '<p class="mg-count">没有匹配的课后文献。</p>';
      var lc = byId('mgLitCount');
      if (lc) lc.textContent = '显示 ' + shownCh + ' 章共 ' + shownLit + ' 篇课后文献（全书考纲内 31 篇，第五章 5 篇' + (rState.hideCh5 ? '已隐藏' : '已显示') + '）';
    }
    var rSearch = byId('mgLitSearch');
    if (rSearch) rSearch.addEventListener('input', debounce(function () { rState.q = this.value.trim(); renderReadings(); }, 110));
    if (rChSel) rChSel.addEventListener('change', function () {
      rState.chapterId = this.value;
      if (this.value === 'ch5' && rState.hideCh5) {
        rState.hideCh5 = false;
        var hb = byId('mgLitHideCh5');
        if (hb) { hb.classList.remove('on'); hb.setAttribute('aria-pressed', 'false'); hb.textContent = '隐藏第五章（不考）'; }
      }
      renderReadings();
    });
    var rHide5 = byId('mgLitHideCh5');
    if (rHide5) rHide5.addEventListener('click', function () {
      rState.hideCh5 = !rState.hideCh5;
      rHide5.classList.toggle('on', rState.hideCh5);
      rHide5.setAttribute('aria-pressed', String(rState.hideCh5));
      rHide5.textContent = rState.hideCh5 ? '已隐藏第五章（不考）' : '隐藏第五章（不考）';
      if (rState.hideCh5 && rState.chapterId === 'ch5') { rState.chapterId = ''; if (rChSel) rChSel.value = ''; }
      renderReadings();
    });
    renderReadings();
    });
  }

  /* systematic bank (lazy mounted on choice tab) */
  if (B && B.items && window.OrbitQuiz) {
    var mount = byId('mgQuiz');
    if (mount) {
      var total = byId('mgTotal');
      if (total) total.textContent = B.items.length;
      var primary = byId('mgPrimary');
      if (primary) primary.textContent = B.items.length;
      onSectionVisible('choice', function () {
        var items = B.items.map(function (x) {
          var y = {};
          for (var k in x) if (Object.prototype.hasOwnProperty.call(x, k)) y[k] = x[k];
          y.chapter = (x.source ? x.source + ' · ' : '') + (x.chapter || '未分章');
          return y;
        });
        window.OrbitQuiz.mount(mount, { id: 'maogai', items: items, perPage: 8 });
        var singleBtn = byId('mgChoiceSingleBtn');
        if (singleBtn) {
          singleBtn.addEventListener('click', function () {
            var singleTab = mount.querySelector('[data-type="single"]');
            var allTab = mount.querySelector('[data-type="all"]');
            var on = !singleBtn.classList.contains('on');
            singleBtn.classList.toggle('on', on);
            singleBtn.textContent = on ? '已切到单选（点此看全部）' : '一键只刷单选（667 题）';
            if (on && singleTab) singleTab.click();
            else if (!on && allTab) allTab.click();
          });
        }
      });
    }
  }

  /* real exam bank (lazy mounted on real tab) */
  if (S.real && S.real.length && window.OrbitQuiz) {
    var realMount = byId('mgRealQuiz');
    if (realMount) {
      onSectionVisible('real', function () {
        window.OrbitQuiz.mount(realMount, { id: 'maogai-real', items: S.real, perPage: 8 });
      });
    }
  }

  /* high-frequency points (lazy mounted on points tab) */
  var points = S.points || [];
  var pointTotal = byId('mgPointTotal');
  if (pointTotal) pointTotal.textContent = points.length;
  var pointsBox = byId('mgPoints');
  if (pointsBox) {
    onSectionVisible('points', function () {
    var chapters = [];
    points.forEach(function (p) {
      if (p.chapter && chapters.indexOf(p.chapter) < 0) chapters.push(p.chapter);
    });
    var chSel = byId('mgPointChapter');
    if (chSel) {
      chapters.forEach(function (c) {
        var o = document.createElement('option');
        o.value = c;
        o.textContent = c + (isCh5New(c) ? '（今年不考）' : '');
        chSel.appendChild(o);
      });
    }
    var state = { q: '', chapter: '', star: false, hideCh5: true };
    var shown = 12;
    var more = byId('mgPointMore');
    function renderPoints() {
      var list = points.filter(function (p) {
        if (state.hideCh5 && isCh5New(p.chapter)) return false;
        if (state.star && !p.star) return false;
        if (state.chapter && p.chapter !== state.chapter) return false;
        if (state.q) {
          var hay = (p.keyword + ' ' + p.text + ' ' + p.chapter).toLowerCase();
          if (hay.indexOf(state.q.toLowerCase()) < 0) return false;
        }
        return true;
      });
      var slice = list.slice(0, shown);
      pointsBox.innerHTML = list.length ? slice.map(function (p) {
        var skip = isCh5New(p.chapter);
        return '<article class="mg-point' + (p.star ? ' star' : '') + (skip ? ' mg-skip' : '') + '">' +
          '<span class="kw">' + esc(p.keyword || '考点') + '</span>' +
          '<div class="txt">' + esc(p.text) + '<small>' + esc(p.chapter) + (p.star ? ' · ★ 高频' : '') + (skip ? ' · 今年不考' : '') + '</small></div>' +
          '</article>';
      }).join('') : '<p class="mg-count">没有匹配的考点。</p>';
      if (more) more.hidden = slice.length >= list.length;
      var count = byId('mgPointCount');
      if (count) count.textContent = '显示 ' + slice.length + ' / ' + list.length + ' 条（全库 ' + points.length + ' 条' + (state.hideCh5 ? '，已隐藏第五章' : '') + '）';
    }
    var search = byId('mgPointSearch');
    if (search) search.addEventListener('input', debounce(function () { state.q = this.value.trim(); shown = 12; renderPoints(); }, 110));
    if (chSel) chSel.addEventListener('change', function () {
      state.chapter = this.value;
      if (isCh5New(this.value) && state.hideCh5) {
        state.hideCh5 = false;
        var ph = byId('mgPointHideCh5');
        if (ph) { ph.classList.remove('on'); ph.setAttribute('aria-pressed', 'false'); ph.textContent = '隐藏第五章（不考）'; }
      }
      shown = 12; renderPoints();
    });
    if (more) more.addEventListener('click', function () { shown += 12; renderPoints(); });
    var star = byId('mgPointStar');
    if (star) star.addEventListener('click', function () {
      state.star = !state.star;
      star.classList.toggle('on', state.star);
      star.setAttribute('aria-pressed', String(state.star));
      shown = 12;
      renderPoints();
    });
    var pHide5 = byId('mgPointHideCh5');
    if (pHide5) pHide5.addEventListener('click', function () {
      state.hideCh5 = !state.hideCh5;
      pHide5.classList.toggle('on', state.hideCh5);
      pHide5.setAttribute('aria-pressed', String(state.hideCh5));
      pHide5.textContent = state.hideCh5 ? '已隐藏第五章（不考）' : '隐藏第五章（不考）';
      if (state.hideCh5 && isCh5New(state.chapter)) { state.chapter = ''; if (chSel) chSel.value = ''; }
      shown = 12;
      renderPoints();
    });
    renderPoints();
    });
  }

  /* essay bank (lazy mounted on essay tab) */
  var E = window.MAOGAI_ESSAY || { items: [] };
  var essayBox = byId('mgEssay');
  if (essayBox) {
    var essays = E.items || [];
    var et = byId('mgEssayTotal');
    if (et) et.textContent = essays.length;
    onSectionVisible('essay', function () {
    var ech = byId('mgEssayChapter');
    var echapters = [];
    essays.forEach(function (x) { if (x.chapter && echapters.indexOf(x.chapter) < 0) echapters.push(x.chapter); });
    if (ech) echapters.forEach(function (c) {
      var o = document.createElement('option');
      o.value = c;
      o.textContent = c + (isCh5New(c) ? '（今年不考）' : '');
      ech.appendChild(o);
    });
    var etype = byId('mgEssayType');
    var etag = byId('mgEssayTag');
    var eHide5 = byId('mgEssayHideCh5');
    var estate = { q: '', chapter: '', type: '', tag: false, hideCh5: true };
    var eshown = 10;
    var emore = byId('mgEssayMore');
    function renderEssay() {
      var list = essays.filter(function (x) {
        if (estate.hideCh5 && isCh5New(x.chapter)) return false;
        if (estate.chapter && x.chapter !== estate.chapter) return false;
        if (estate.type && x.type !== estate.type) return false;
        if (estate.tag && !(x.tags || []).some(function (t) { return t.indexOf('课后题') >= 0; })) return false;
        if (estate.q) {
          var hay = (x.q + ' ' + (x.points || []).join(' ') + ' ' + (x.tip || '')).toLowerCase();
          if (hay.indexOf(estate.q.toLowerCase()) < 0) return false;
        }
        return true;
      });
      var slice = list.slice(0, eshown);
      essayBox.innerHTML = slice.length ? slice.map(function (x, i) {
        var skip = isCh5New(x.chapter);
        var tags = (x.tags || []).map(function (t) { return '<span class="mg-etag">' + esc(t) + '</span>'; }).join('');
        return '<details class="mg-essay' + (skip ? ' mg-skip' : '') + '">' +
          '<summary><span class="mg-enum">' + String(i + 1).padStart(2, '0') + '</span>' +
          '<span class="mg-eq">' + esc(x.q) + (skip ? '<span class="mg-skip-tag">今年不考</span>' : '') + '</span>' +
          '<span class="mg-etype">' + esc(x.type) + '</span></summary>' +
          '<div class="mg-ebody">' + (tags ? '<div class="mg-etags">' + tags + '</div>' : '') +
          '<ol class="mg-points">' + (x.points || []).map(function (p) { return '<li>' + esc(p.replace(/^[①-⑩]/, '')) + '</li>'; }).join('') + '</ol>' +
          (x.tip ? '<div class="mg-etip"><b>提示</b>' + esc(x.tip) + '</div>' : '') +
          '<div class="mg-ech">' + esc(x.chapter) + '</div></div></details>';
      }).join('') : '<p class="mg-count">没有匹配的大题。</p>';
      if (emore) emore.hidden = slice.length >= list.length;
      var count = byId('mgEssayCount');
      if (count) count.textContent = '显示 ' + slice.length + ' / ' + list.length + ' 题（全库 ' + essays.length + ' 题' + (estate.hideCh5 ? '，已隐藏第五章' : '') + '）';
    }
    var es = byId('mgEssaySearch');
    if (es) es.addEventListener('input', debounce(function () { estate.q = this.value.trim(); eshown = 10; renderEssay(); }, 110));
    if (ech) ech.addEventListener('change', function () {
      estate.chapter = this.value;
      if (isCh5New(this.value) && estate.hideCh5) {
        estate.hideCh5 = false;
        if (eHide5) { eHide5.classList.remove('on'); eHide5.setAttribute('aria-pressed', 'false'); eHide5.textContent = '隐藏第五章（不考）'; }
      }
      eshown = 10; renderEssay();
    });
    if (etype) etype.addEventListener('change', function () { estate.type = this.value; eshown = 10; renderEssay(); });
    if (etag) etag.addEventListener('click', function () {
      estate.tag = !estate.tag;
      etag.classList.toggle('on', estate.tag);
      etag.setAttribute('aria-pressed', String(estate.tag));
      eshown = 10;
      renderEssay();
    });
    if (eHide5) eHide5.addEventListener('click', function () {
      estate.hideCh5 = !estate.hideCh5;
      eHide5.classList.toggle('on', estate.hideCh5);
      eHide5.setAttribute('aria-pressed', String(estate.hideCh5));
      eHide5.textContent = estate.hideCh5 ? '已隐藏第五章（不考）' : '隐藏第五章（不考）';
      if (estate.hideCh5 && isCh5New(estate.chapter)) { estate.chapter = ''; if (ech) ech.value = ''; }
      eshown = 10;
      renderEssay();
    });
    if (emore) emore.addEventListener('click', function () { eshown += 10; renderEssay(); });
    renderEssay();
    });
  }

  /* confusion pairs (lazy mounted on confusions section) */
  var confBox = byId('mgConfusions');
  if (confBox) {
    var conf = S.confusions || [];
    var confTotal = byId('mgConfTotal');
    if (confTotal) confTotal.textContent = conf.length;
    onSectionVisible('confusions', function () {
    var confShown = 8;
    var confMore = byId('mgConfMore');
    var confCount = byId('mgConfCount');
    function renderConf() {
      var slice = conf.slice(0, confShown);
      confBox.innerHTML = slice.map(function (c) {
        return '<article class="mg-conf"><div class="mg-conf-head">' +
          '<span class="a">' + esc(c.a) + '</span><span class="vs">VS</span><span class="b">' + esc(c.b) + '</span></div>' +
          '<p>' + esc(c.diff) + '</p></article>';
      }).join('');
      if (confMore) confMore.hidden = slice.length >= conf.length;
      if (confCount) confCount.textContent = '显示 ' + slice.length + ' / ' + conf.length + ' 组';
    }
    if (confMore) confMore.addEventListener('click', function () { confShown += 8; renderConf(); });
    renderConf();
    });
  }
})();
