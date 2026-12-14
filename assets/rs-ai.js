/* Orbit remote sensing — upgraded reading companion with streaming, local course RAG,
   full Markdown/math rendering, wide reading drawer, model switching, and lazy glossary list. */
(function () {
  'use strict';

  var Core = window.OrbitAICore;
  var G = Array.isArray(window.RS_GLOSSARY) ? window.RS_GLOSSARY : [];
  var CH = Array.isArray(window.RS_CHAPTERS) ? window.RS_CHAPTERS : [];
  var SYSTEM =
    '你是 Orbit 遥感助教，服务地理信息科学（GIS）本科生，教材以梅安新《遥感导论》为主线。' +
    '请给出准确、透彻、可直接用于理解和考试作答的中文讲解（术语首次出现附英文）：\n' +
    '1. 先用 1—2 句直击本质定义或核心结论；\n' +
    '2. 再讲清物理机理 / 数学公式 / 处理流程（公式用标准 $...$ 或 $$...$$ 表示，有对比时优先用 Markdown 表格）；\n' +
    '3. 结合 1 个具体遥感实例（如 Landsat TM/OLI、NDVI、植被/水体光谱、目视解译场景等）帮助建立直觉；\n' +
    '4. 最后给出易混点辨析与期末考试常见问法/踩分关键词。\n' +
    '回答要详实完整，不要敷衍截断；若给出了【站内课程参考资料】，优先严格与课程/作业口径对齐；不要编造教材页码，不确定时如实说明。';

  var state = {
    mode: 'term', title: '', selection: '', currentTerm: null,
    activeContext: '', thread: [], busy: false, pending: null, token: 0,
    activeReq: null, modelsReqId: 0, gCh: 'all', gQ: '', last: null,
    wide: false, glossaryRendered: false
  };
  var el = {};
  var selTimer = null;

  function $(s, r) { return (r || document).querySelector(s); }
  function esc(s) {
    return Core ? Core.esc(s) : String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function short(s, n) {
    s = String(s == null ? '' : s).replace(/\s+/g, ' ').trim();
    return s.length > (n || 80) ? s.slice(0, n || 80) + '…' : s;
  }
  function cfg() {
    return Core ? Core.loadConfig() : { key: '', model: 'deepseek-chat', baseUrl: 'https://api.deepseek.com' };
  }
  function hasKey() { return !!cfg().key; }
  function chapterLabel(ch) {
    for (var i = 0; i < CH.length; i++) {
      if (String(CH[i].id) === String(ch)) return CH[i].num + ' · ' + CH[i].title;
    }
    return 'CH ' + String(ch);
  }

  /* ---------- local course knowledge retriever (lightweight RAG) ---------- */
  var rsDocs = null;
  function buildDocs() {
    if (rsDocs) return rsDocs;
    rsDocs = [];
    G.forEach(function (g) {
      rsDocs.push({
        title: '术语：' + g.zh + ' (' + g.en + ')',
        text: g.zh + ' ' + g.en + '：' + (g.zhDef || '') + ' ' + (g.def || '')
      });
    });
    var K = window.ORBIT_RS_KNOWLEDGE;
    if (K && K.chapters) {
      K.chapters.forEach(function (c) {
        (c.points || []).forEach(function (pt) {
          rsDocs.push({ title: '第' + c.id + '章 ' + c.title, text: pt });
        });
      });
    }
    if (K && K.assignments) {
      K.assignments.forEach(function (a) {
        var curQ = '';
        var buf = [];
        function flush() {
          if (curQ && buf.length) {
            rsDocs.push({ title: a.title + ' · ' + curQ, text: curQ + '\n' + buf.join('\n').slice(0, 900) });
          }
          buf = [];
        }
        (a.blocks || []).forEach(function (b) {
          if (b.type === 'q') { flush(); curQ = b.text || ''; }
          else if (b.text && curQ) buf.push(b.text);
        });
        flush();
      });
    }
    if (K && K.notes) {
      K.notes.forEach(function (n) {
        (n.points || []).forEach(function (pt) {
          rsDocs.push({ title: '讲义补充 第' + n.id + '章', text: pt });
        });
      });
    }
    return rsDocs;
  }

  function retrieveCourseRefs(query) {
    var q = String(query || '').trim();
    if (!q || q.length < 2) return '';
    var docs = buildDocs();
    if (!docs.length) return '';
    var tokens = [];
    var enWords = q.toLowerCase().match(/[a-z0-9\-+]{2,}/g) || [];
    enWords.forEach(function (w) { if (tokens.indexOf(w) < 0) tokens.push(w); });
    var zhRuns = q.match(/[\u4e00-\u9fa5]{2,}/g) || [];
    zhRuns.forEach(function (run) {
      if (run.length <= 4) {
        if (tokens.indexOf(run) < 0) tokens.push(run);
      } else {
        for (var i = 0; i <= run.length - 2; i += 2) {
          var bg = run.slice(i, i + 2);
          if (tokens.indexOf(bg) < 0 && !/^(什么|怎么|为什么|哪些|区别|原理|概念|解释|一下|请问|如何|特点|方法)$/.test(bg)) {
            tokens.push(bg);
          }
        }
      }
    });
    if (!tokens.length) return '';
    var scored = [];
    docs.forEach(function (d) {
      var hay = (d.title + ' ' + d.text).toLowerCase();
      var score = 0;
      for (var i = 0; i < tokens.length; i++) {
        var t = tokens[i];
        if (hay.indexOf(t) >= 0) score += (d.title.toLowerCase().indexOf(t) >= 0 ? 4 : 1.5);
      }
      if (score >= 2) scored.push({ score: score, doc: d });
    });
    scored.sort(function (a, b) { return b.score - a.score; });
    var top = scored.slice(0, 4);
    if (!top.length) return '';
    return '\n\n【站内课程参考资料（优先对齐此口径）】\n' +
      top.map(function (x, idx) { return (idx + 1) + '. [' + x.doc.title + '] ' + x.doc.text.slice(0, 500); }).join('\n');
  }

  function contextText(queryForRag) {
    var parts = [];
    if (state.currentTerm) {
      var g = state.currentTerm;
      parts.push('【当前正在查看的术语卡片】\n中文：' + g.zh + '\n英文：' + g.en + '\n中文释义：' + (g.zhDef || '') + '\n英文释义：' + (g.def || '') + '\n章节：' + chapterLabel(g.ch));
    }
    if (state.activeContext) {
      parts.push('【当前聚焦学习内容】\n' + state.activeContext.slice(0, 4500));
    }
    var c = window.ORBIT_CONTEXT;
    if (c) {
      try { parts.push('【当前页面上下文】\n' + JSON.stringify(c).slice(0, 4500)); } catch (e) {}
    }
    var refs = retrieveCourseRefs((queryForRag || '') + ' ' + (state.currentTerm ? state.currentTerm.zh : ''));
    if (refs) parts.push(refs.trim());
    return parts.length ? '\n\n' + parts.join('\n\n') : '';
  }

  /* ---------- DOM ---------- */
  function build() {
    var sel = document.createElement('div');
    sel.className = 'rs-sel';
    sel.hidden = true;
    sel.setAttribute('role', 'toolbar');
    sel.setAttribute('aria-label', '选中文字操作');
    sel.innerHTML =
      '<button type="button" data-act="translate" aria-label="翻译并解释英文"><b>译</b><span>英文 / 释义</span></button>' +
      '<button type="button" data-act="ask" aria-label="就选中内容深入提问"><b>问</b><span>深入讲解</span></button>' +
      '<button type="button" class="rs-sel-x" data-act="x" aria-label="关闭">×</button>';

    var card = document.createElement('div');
    card.className = 'rs-card';
    card.hidden = true;
    card.setAttribute('role', 'dialog');
    card.setAttribute('aria-label', 'AI 遥感深度讲解');
    card.innerHTML =
      '<div class="rs-head">' +
        '<div class="rs-head-info"><div class="rs-kicker" data-kicker>READING NOTE</div><div class="rs-title" data-title></div></div>' +
        '<div class="rs-head-btns">' +
          '<button type="button" class="rs-icon-btn" data-act="wide" title="展开宽屏阅读">宽屏</button>' +
          '<button type="button" class="rs-icon-btn" data-act="clear" title="清空当前对话">清空</button>' +
          '<button type="button" class="rs-close" data-act="close">关闭</button>' +
        '</div>' +
      '</div>' +
      '<div class="rs-scroll" data-body></div>' +
      '<div class="rs-followups" data-followups hidden>' +
        '<button type="button" data-q="请举一个具体的遥感应用实例来帮助理解。">举个实例</button>' +
        '<button type="button" data-q="它最容易和哪些概念混淆？请用对比表格讲清楚。">对比易混点</button>' +
        '<button type="button" data-q="如果期末简答题考到这个知识点，请按得分点整理标准背诵版答案。">简答得分点</button>' +
        '<button type="button" data-q="请针对这个知识点出 1 道期末风格选择题测测我，先别直接给答案。">出一题测我</button>' +
      '</div>' +
      '<div class="rs-compose">' +
        '<textarea data-input rows="2" placeholder="继续追问…（Enter 发送，Shift+Enter 换行）"></textarea>' +
        '<button type="button" data-act="send">发送</button>' +
      '</div>' +
      '<div class="rs-foot"><span data-model-tag>DeepSeek · Key 只存本机</span><button type="button" data-act="settings">模型与 Key 设置</button></div>';

    document.body.appendChild(sel);
    document.body.appendChild(card);
    el = {
      sel: sel, card: card,
      kicker: $('[data-kicker]', card), title: $('[data-title]', card),
      body: $('[data-body]', card), input: $('[data-input]', card),
      send: $('[data-act="send"]', card), wideBtn: $('[data-act="wide"]', card),
      followups: $('[data-followups]', card), modelTag: $('[data-model-tag]', card)
    };
    el.body.setAttribute('aria-live', 'polite');
    syncModelTag();
  }

  function syncModelTag() {
    if (!el.modelTag) return;
    var c = cfg();
    el.modelTag.textContent = (c.model || 'deepseek-chat') + ' · Key 只存本机';
  }

  function abortActive(silent) {
    if (state.activeReq) {
      state.activeReq.abort(!!silent);
      state.activeReq = null;
    }
  }

  function setBusy(on) {
    state.busy = on;
    if (el.send) {
      el.send.textContent = on ? '停止' : '发送';
      el.send.classList.toggle('is-stop', on);
      el.send.disabled = false;
    }
  }

  function openCard(kicker, title, placeholder) {
    abortActive(true);
    state.token++;
    setBusy(false);
    state.thread = [];
    state.currentTerm = null;
    state.activeContext = '';
    el.card.hidden = false;
    el.kicker.textContent = kicker || 'READING NOTE';
    el.title.textContent = title || '';
    el.body.innerHTML = '';
    el.input.value = '';
    el.input.placeholder = placeholder || '继续追问…（Enter 发送，Shift+Enter 换行）';
    el.input.disabled = false;
    if (el.followups) el.followups.hidden = true;
    syncModelTag();
    var s = window.getSelection ? window.getSelection() : null;
    if (s) s.removeAllRanges();
    hideSel();
  }

  function closeCard() {
    abortActive(true);
    state.token++;
    setBusy(false);
    state.pending = null;
    el.card.hidden = true;
    el.body.innerHTML = '';
  }

  function toggleWide() {
    state.wide = !state.wide;
    el.card.classList.toggle('is-wide', state.wide);
    if (el.wideBtn) el.wideBtn.textContent = state.wide ? '还原' : '宽屏';
  }

  function scrollBottom(force) {
    if (force || (Core && Core.nearBottom(el.body, 90))) {
      el.body.scrollTop = el.body.scrollHeight;
    }
  }

  function addMsg(role, html, isText) {
    var d = document.createElement('div');
    d.className = 'rs-msg ' + role;
    if (isText) d.textContent = html;
    else d.innerHTML = html;
    el.body.appendChild(d);
    scrollBottom(true);
    return d;
  }

  function showQuote(text) {
    var q = document.createElement('div');
    q.className = 'rs-quote';
    q.textContent = text.length > 900 ? text.slice(0, 900) + '…' : text;
    el.body.appendChild(q);
    scrollBottom(true);
  }

  function showKeyPanel(note) {
    var old = $('[data-keypanel]', el.body);
    if (old) old.parentNode.removeChild(old);
    var c = cfg();
    var cached = Core ? Core.loadCachedModels(c.baseUrl) : ['deepseek-chat', 'deepseek-reasoner'];
    var wrap = document.createElement('div');
    wrap.className = 'rs-keypanel';
    wrap.setAttribute('data-keypanel', '1');
    wrap.innerHTML =
      '<div class="rs-kicker">DEEPSEEK 设置（全站共用）</div>' +
      '<p>只需输入 DeepSeek API Key，即可自动拉取账号可用的全部 DeepSeek 模型。Key 只保存在本机浏览器。</p>' +
      '<label class="rs-klbl">DeepSeek API Key</label>' +
      '<input type="password" data-key autocomplete="off" placeholder="sk-..." value="' + esc(c.key) + '">' +
      '<div class="rs-model-row"><label class="rs-klbl" style="margin:0">选择模型（自动同步官方可用列表）</label>' +
      '<button type="button" class="rs-refresh-models" data-act="fetchModels">拉取全部模型</button></div>' +
      '<select class="rs-select" data-model>' + (Core ? Core.buildModelOptionsHtml(cached, c.model) : '<option value="deepseek-chat">deepseek-chat</option>') + '</select>' +
      '<details class="rs-adv"><summary>高级选项（可选：自定义接口地址）</summary>' +
      '<input type="url" data-base placeholder="https://api.deepseek.com" value="' + esc(c.baseUrl) + '"></details>' +
      '<div class="row">' +
        '<button type="button" class="primary" data-act="saveKey">保存并生效</button>' +
        '<button type="button" data-act="testKey">测试连接</button>' +
        '<button type="button" data-act="cancelKey">取消</button>' +
      '</div>' +
      '<div class="st" data-key-st>' + esc(note || '') + '</div>';
    el.body.insertBefore(wrap, el.body.firstChild);
    el.body.scrollTop = 0;
    var input = $('[data-key]', wrap);
    if (input && !c.key) setTimeout(function () { input.focus(); }, 40);
    if (c.key) refreshModelsInPanel(true);
    if (input) {
      var kt = null;
      input.addEventListener('input', function () {
        clearTimeout(kt);
        if (input.value.trim().length >= 16) {
          kt = setTimeout(function () { refreshModelsInPanel(true); }, 500);
        }
      });
    }
  }

  function refreshModelsInPanel(silent) {
    var st = $('[data-key-st]', el.body);
    var mSel = $('[data-model]', el.body);
    var vals = readKeyPanel();
    if (!vals.key) {
      if (!silent && st) { st.textContent = '请先输入 DeepSeek API Key，再拉取可用模型。'; st.className = 'st bad'; }
      return;
    }
    var reqId = ++state.modelsReqId;
    if (!silent && st) { st.textContent = '正在从 DeepSeek 拉取全部可用模型…'; st.className = 'st'; }
    Core.fetchModels(vals).then(function (list) {
      if (reqId !== state.modelsReqId) return;
      var liveSel = $('[data-model]', el.body);
      var liveSt = $('[data-key-st]', el.body);
      if (!liveSel) return;
      var currentChoice = liveSel.value || vals.model;
      if (!list.length) {
        if (!silent && liveSt) { liveSt.textContent = '接口返回了空的模型列表，请检查账号权限或接口地址。'; liveSt.className = 'st bad'; }
        return;
      }
      liveSel.innerHTML = Core.buildModelOptionsHtml(list, currentChoice, vals.baseUrl);
      if (liveSt) { liveSt.textContent = '已同步全部可用模型（共 ' + list.length + ' 个）：' + list.join(' / '); liveSt.className = 'st ok'; }
    }).catch(function (err) {
      if (reqId !== state.modelsReqId) return;
      var liveSt = $('[data-key-st]', el.body);
      if (!silent && liveSt) { liveSt.textContent = Core.friendlyError(err); liveSt.className = 'st bad'; }
    });
  }

  function readKeyPanel() {
    var kEl = $('[data-key]', el.body);
    var mEl = $('[data-model]', el.body);
    var bEl = $('[data-base]', el.body);
    return {
      key: kEl ? kEl.value.trim() : '',
      model: (mEl ? mEl.value.trim() : '') || 'deepseek-chat',
      baseUrl: (bEl ? bEl.value.trim() : '') || 'https://api.deepseek.com'
    };
  }

  function saveKeyFromPanel() {
    var st = $('[data-key-st]', el.body);
    var vals = readKeyPanel();
    if (!vals.key) {
      if (st) { st.textContent = 'Key 不能为空。'; st.className = 'st bad'; }
      return;
    }
    if (Core) Core.saveConfig(vals);
    syncModelTag();
    if (st) { st.textContent = '已保存（模型：' + vals.model + '）。正在继续…'; st.className = 'st ok'; }
    var pending = state.pending;
    state.pending = null;
    setTimeout(function () {
      var panel = $('[data-keypanel]', el.body);
      if (panel) panel.parentNode.removeChild(panel);
      if (pending) pending();
    }, 200);
  }

  function testKeyFromPanel() {
    var st = $('[data-key-st]', el.body);
    var vals = readKeyPanel();
    if (!vals.key) { if (st) { st.textContent = '请先输入 Key。'; st.className = 'st bad'; } return; }
    if (st) { st.textContent = '正在测试连接…'; st.className = 'st'; }
    Core.testConnection(vals).then(function () {
      if (st) { st.textContent = '连接成功！Key 与模型可用。'; st.className = 'st ok'; }
    }).catch(function (err) {
      if (st) { st.textContent = Core.friendlyError(err); st.className = 'st bad'; }
    });
  }

  /* ---------- selection ---------- */
  function readable(node) {
    var e = node && node.nodeType === 3 ? node.parentElement : node;
    if (!e || !e.closest) return false;
    if (e.closest('input,textarea,select,button,[contenteditable="true"],.rs-card,.rs-sel,.study-overlay,.ai-panel,.CodeMirror,.gn-links,.nav')) return false;
    return !!e.closest('main, #view, .view, .lesson-body');
  }
  function hideSel() { if (el.sel) el.sel.hidden = true; }
  function insideUI(target) { return !!(target && target.closest && target.closest('.rs-sel,.rs-card')); }
  function showSel(rect) {
    if (!rect) return;
    el.sel.hidden = false;
    var mobile = window.innerWidth <= 640;
    el.sel.classList.toggle('mobile', mobile);
    if (mobile) { el.sel.style.top = ''; el.sel.style.left = '50%'; return; }
    var top = rect.top - 46;
    if (top < 54) top = rect.bottom + 10;
    var left = rect.left + rect.width / 2;
    left = Math.max(96, Math.min(window.innerWidth - 96, left));
    el.sel.style.top = top + 'px';
    el.sel.style.left = left + 'px';
  }
  function checkSelection() {
    var s = window.getSelection ? window.getSelection() : null;
    if (!s || !s.rangeCount || s.isCollapsed) return;
    var text = s.toString().replace(/\u00a0/g, ' ').trim();
    if (text.length < 2 || text.length > 2000) { hideSel(); return; }
    var range = s.getRangeAt(0);
    if (!readable(s.anchorNode) || !readable(s.focusNode)) { hideSel(); return; }
    var rects = range.getClientRects();
    var rect = rects.length ? rects[0] : range.getBoundingClientRect();
    if (!rect || (!rect.width && !rect.height)) { hideSel(); return; }
    state.selection = text;
    showSel(rect);
  }

  /* ---------- glossary lookup ---------- */
  function norm(s) {
    return String(s == null ? '' : s).toLowerCase()
      .replace(/[“”"'’‘（）()\[\]【】,，。；;：:、\-_/]/g, ' ')
      .replace(/\s+/g, ' ').trim();
  }
  function enCore(en) { return norm(String(en).replace(/\([^)]*\)/g, '')); }
  function enAliases(en) {
    var out = [];
    String(en).replace(/\(([^)]*)\)/g, function (_, inner) {
      inner.split(/[,;]/).forEach(function (x) { if (x.trim()) out.push(norm(x)); });
      return '';
    });
    return out;
  }

  /* ---------- term card ---------- */
  function termHTML(g) {
    return '<div class="rs-term"><div class="zh">' + esc(g.zh) + '</div><div class="en">' + esc(g.en) + '</div>' +
      '<div class="def">' + esc(g.def) + '</div><div class="zhdef">' + esc(g.zhDef) + '</div>' +
      '<div class="meta"><span>' + esc(chapterLabel(g.ch)) + '</span><span>GLOSSARY · 中英对照</span></div></div>' +
      '<div class="rs-term-actions"><button type="button" class="primary" data-act="deepen">AI 深入讲解</button>' +
      '<button type="button" data-act="askTerm">继续追问</button></div>';
  }
  function showTerm(g, withQuote, quoteText) {
    openCard('译 / TERM', g.zh, '追问「' + g.zh + '」的机理、公式、区别或考法…');
    state.currentTerm = g;
    if (withQuote) showQuote(quoteText || g.zh);
    el.body.insertAdjacentHTML('beforeend', termHTML(g));
    if (el.followups) el.followups.hidden = false;
    scrollBottom(true);
  }
  function exactTerm(text) {
    var t = norm(text);
    var best = null;
    G.forEach(function (g) {
      var zh = norm(g.zh), en = enCore(g.en);
      if (t === zh || t === en || enAliases(g.en).indexOf(t) >= 0) { best = g; return; }
      if (!best && zh.length >= 2 && t.indexOf(zh) === 0 && t.length <= zh.length + 10) best = g;
    });
    return best;
  }
  function translate(text) {
    text = String(text || state.selection || '').trim();
    if (!text) return;
    var hit = exactTerm(text);
    if (hit) { showTerm(hit, true, text); return; }
    openCard('译 / EXPLAIN', '选中内容 · 翻译与注解', '继续问这句话的意思、术语或背景…');
    state.activeContext = text;
    showQuote(text);
    var prompt = '请把下面这段遥感内容做成详细的双语阅读注解：\n' +
      '- 若是术语：给出中文标准名、英文全称/缩写、英文释义、深入中文机理讲解、具体例子与易混概念对比；\n' +
      '- 若是句子/段落：先给自然准确的英文翻译，再拆解其中的关键专业术语与核心考点。\n\n选中内容：\n' + text.slice(0, 3000);
    if (!hasKey()) {
      state.pending = function () { callAI(prompt, { pushUser: true, ragQuery: text }); };
      addMsg('sys', '术语表里没有这条。填入 API Key 后可实时流式翻译并深度讲解。');
      showKeyPanel('填 Key 后自动继续翻译。');
      return;
    }
    callAI(prompt, { pushUser: true, ragQuery: text });
  }

  /* ---------- conversation ---------- */
  function discuss(text, opts) {
    opts = opts || {};
    text = String(text || '').trim();
    openCard(opts.kicker || '问 / EXPLAIN', opts.title || short(text, 44), '继续追问这个知识点…');
    state.activeContext = text;
    if (text) showQuote(text);
    var prompt = opts.prompt || '请把这段内容当作一个核心遥感知识点透彻讲清楚：本质定义 → 物理机理/公式推导 → 具体遥感实例 → 易混概念对比与期末考法。';
    var full = prompt + (text ? '\n\n学习内容：\n' + text.slice(0, 12000) : '');
    if (!hasKey()) {
      state.pending = function () { callAI(full, { pushUser: true, ragQuery: text || prompt }); };
      showKeyPanel('输入 DeepSeek API Key 后自动拉取可用模型并开始讲解。');
      return;
    }
    callAI(full, { pushUser: true, ragQuery: text || prompt });
  }

  function appendMsgTools(msgEl, rawText, finishReason) {
    var bar = document.createElement('div');
    bar.className = 'rs-msg-tools';
    var html = '<button type="button" data-copy="1">复制回答</button>';
    if (finishReason === 'length' || finishReason === 'interrupted') {
      html += '<button type="button" class="primary" data-continue="1">' + (finishReason === 'interrupted' ? '连接中断，继续生成剩余部分 →' : '回答较长，继续生成剩余部分 →') + '</button>';
    }
    bar.innerHTML = html;
    bar._raw = rawText;
    msgEl.appendChild(bar);
  }

  function callAI(prompt, opts) {
    opts = opts || {};
    if (!hasKey()) {
      state.pending = function () { callAI(prompt, opts); };
      showKeyPanel('填 Key 后自动继续。');
      return;
    }
    if (state.busy) return;
    var myToken = state.token;
    setBusy(true);
    state.last = { prompt: prompt, opts: opts };
    if (opts.pushUser) state.thread.push({ role: 'user', content: prompt });

    var wait = addMsg('assistant', '<span class="wait"><i></i>正在组织深度讲解…</span>');
    var sysPrompt = SYSTEM + contextText(opts.ragQuery || prompt);
    var messages = [{ role: 'system', content: sysPrompt }].concat(state.thread.slice(-14));

    state.activeReq = Core.streamChat({
      messages: messages,
      onUpdate: function (u) {
        if (myToken !== state.token) return;
        var stick = Core.nearBottom(el.body, 90);
        wait.innerHTML = Core.renderAnswerHtml(u.content, u.reasoning, true);
        if (stick) el.body.scrollTop = el.body.scrollHeight;
      },
      onDone: function (res) {
        if (myToken !== state.token) return;
        state.activeReq = null;
        var answer = res.content || '（没有返回内容）';
        wait.innerHTML = Core.renderAnswerHtml(answer, res.reasoning, false);
        appendMsgTools(wait, answer, res.finishReason);
        state.thread.push({ role: 'assistant', content: answer });
        state.thread = state.thread.slice(-16);
        setBusy(false);
        if (el.followups) el.followups.hidden = false;
      },
      onError: function (err) {
        if (myToken !== state.token) return;
        state.activeReq = null;
        wait.className = 'rs-msg err';
        wait.innerHTML = esc(Core.friendlyError(err)) +
          ' <button type="button" class="rs-retry-btn" data-act="retry">重试</button>';
        setBusy(false);
        scrollBottom(true);
      }
    });
  }

  function send(overrideText) {
    if (state.busy) {
      abortActive();
      setBusy(false);
      return;
    }
    var text = (overrideText != null ? overrideText : el.input.value).trim();
    if (!text) return;
    if (!hasKey()) {
      state.pending = function () { el.input.value = text; send(text); };
      showKeyPanel('填 Key 后自动发送。');
      return;
    }
    if (overrideText == null) el.input.value = '';
    addMsg('user', text, true);
    state.thread.push({ role: 'user', content: text });
    callAI(text, { pushUser: false, ragQuery: text });
  }

  function deepen() {
    var g = state.currentTerm;
    if (!g) return;
    addMsg('sys', '围绕「' + g.zh + '」深度展开讲解');
    var prompt = '请把遥感术语「' + g.zh + '」（' + g.en + '）彻底讲透：\n' +
      '1. 它解决什么核心问题？\n2. 背后的物理机理或数学公式是什么？\n' +
      '3. 举 1—2 个具体的遥感影像/卫星应用实例；\n4. 最容易与哪些概念混淆（用表格对比）；\n' +
      '5. 期末考试常见的名词解释/选择/简答问法与踩分点。不要只重复已有定义。';
    callAI(prompt, { pushUser: true, ragQuery: g.zh + ' ' + g.en });
  }

  /* ---------- page entry points ---------- */
  function discussPoint(btn) {
    var li = btn && btn.closest ? btn.closest('li') : null;
    var span = li ? $('span', li) : null;
    var text = span ? span.textContent.trim() : '';
    if (!text) return;
    discuss(text, { kicker: 'KNOWLEDGE POINT', title: '知识点 · 深度拆解' });
  }
  function discussHomework(n) {
    var hw = document.querySelector('#view .hw') || document.querySelector('.hw');
    var text = hw ? (hw.innerText || hw.textContent) : '';
    if (!text) {
      var c = window.ORBIT_CONTEXT || {};
      text = c.text || c.title || '';
    }
    discuss(text, {
      kicker: 'HOMEWORK / 串讲',
      title: '第 ' + n + ' 次作业 · 考点深度串讲',
      prompt: '请系统串讲这份遥感作业：\n1. 先画出本章知识主干框架；\n2. 挑出最核心的高频考点、计算题/图示题解题套路和易错陷阱；\n3. 给出简答题背诵口诀或对比表；\n4. 给 3 条考前冲刺建议。'
    });
  }
  function discussQuestion() {
    var c = window.ORBIT_CONTEXT || {};
    var text = '题目：' + (c.question || '') +
      (c.options && c.options.length ? '\n选项：\n' + c.options.map(function (o, i) { return String.fromCharCode(65 + i) + '. ' + o; }).join('\n') : '') +
      '\n参考答案：' + (c.answer || '') +
      (c.explain ? '\n原解析：' + c.explain : '');
    discuss(text, {
      kicker: 'QUESTION / 深聊',
      title: '这道题背后的核心原理',
      prompt: '请深度剖析这道遥感题：\n1. 正确答案为什么成立（讲清物理或算法根源）；\n2. 逐项分析每个干扰项错在哪里、分别对应什么概念；\n3. 延伸总结同类型考题的秒杀判断法。'
    });
  }
  function ask(prompt) {
    openCard('ASK / 提问', short(prompt, 46), '继续追问…');
    if (!hasKey()) {
      state.pending = function () { callAI(prompt, { pushUser: true, ragQuery: prompt }); };
      showKeyPanel('填 Key 后自动继续。');
      return;
    }
    callAI(prompt, { pushUser: true, ragQuery: prompt });
  }
  function openAsk() {
    openCard('ASK / 提问', '遥感 AI 助教（已关联全书 8 章 + 8 次作业）', '输入任何遥感问题，如：大气窗口与散射关系？K-L 和 K-T 变换怎么区别？');
    addMsg('sys', '已接入《遥感导论》8 章脉络、8 次标准作业与 98 条术语作为参考。可直接提问，或在右上角点“宽屏”获得更大阅读视野。');
    el.input.focus();
  }
  function injectAskTrigger() {
    var actions = document.querySelector('.hero-actions') || document.querySelector('.kg-actions') || document.querySelector('.hero-links');
    if (!actions || actions.querySelector('.rs-ai-open')) return;
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'btn btn-ghost rs-ai-open';
    b.innerHTML = '<span class="rs-ai-spark">✦</span> 问 AI';
    b.setAttribute('aria-label', '打开 AI 问答');
    b.addEventListener('click', openAsk);
    actions.insertBefore(b, actions.children[1] || null);
  }
  function settings() {
    if (el.card.hidden) openCard('SETTINGS / 设置', 'AI 模型与 Key 设置', '继续追问…');
    showKeyPanel('');
  }

  /* ---------- glossary section (lazy rendered on tab visible) ---------- */
  function isGlossaryVisible() {
    var sec = document.getElementById('glossary');
    return !!(sec && !sec.hidden);
  }
  function ensureGlossaryRendered() {
    if (state.glossaryRendered) return;
    state.glossaryRendered = true;
    renderGList();
  }
  function renderGlossary() {
    var list = document.getElementById('glossaryList');
    if (!list) return;
    var chips = document.getElementById('glossaryChips');
    var search = document.getElementById('glossarySearch');
    var count = document.getElementById('glossaryCount');
    if (chips) {
      var html = '<button type="button" data-gch="all" class="on">全部</button>';
      CH.forEach(function (c) {
        html += '<button type="button" data-gch="' + c.id + '">' + c.num + '</button>';
      });
      chips.innerHTML = html;
      chips.addEventListener('click', function (e) {
        var b = e.target.closest('[data-gch]');
        if (!b) return;
        state.gCh = b.getAttribute('data-gch');
        filterGlossary(state.gCh);
      });
    }
    if (search) {
      var timer = null;
      search.addEventListener('input', function () {
        clearTimeout(timer);
        timer = setTimeout(function () {
          state.gQ = search.value.trim();
          if (state.gQ) state.gCh = 'all';
          state.glossaryRendered = true;
          renderGList();
        }, 100);
      });
    }
    var random = document.getElementById('glossaryRandom');
    if (random) random.addEventListener('click', function () {
      if (!G.length) return;
      var g = G[Math.floor(Math.random() * G.length)];
      openTerm(g);
    });
    list.addEventListener('click', function (e) {
      var b = e.target.closest('[data-gi]');
      if (!b) return;
      var g = G[Number(b.getAttribute('data-gi'))];
      if (g) openTerm(g);
    });
    if (window.URLSearchParams) {
      var initCh = new URLSearchParams(location.search).get('gch');
      if (initCh) state.gCh = String(initCh);
    }
    if (count && state.gCh === 'all') count.textContent = G.length + ' 条 · 中英对照';
    if (isGlossaryVisible()) {
      ensureGlossaryRendered();
    } else {
      window.addEventListener('orbit:tabchange', function (e) {
        if (e.detail && e.detail.tab === 'glossary') ensureGlossaryRendered();
      });
    }
  }
  function renderGList() {
    var list = document.getElementById('glossaryList');
    if (!list) return;
    var q = state.gQ.toLowerCase();
    var items = [];
    G.forEach(function (g, i) {
      if (state.gCh !== 'all' && String(g.ch) !== String(state.gCh)) return;
      if (q && (g.zh + ' ' + g.en + ' ' + g.def + ' ' + g.zhDef).toLowerCase().indexOf(q) < 0) return;
      items.push({ g: g, i: i });
    });
    if (!items.length) {
      list.innerHTML = '<div class="rs-gempty">没有匹配的术语。换一个中文或英文关键词试试。</div>';
    } else {
      list.innerHTML = items.map(function (x) {
        return '<button type="button" class="rs-gterm" data-gi="' + x.i + '">' +
          '<span class="zh">' + esc(x.g.zh) + '</span>' +
          '<span class="en">' + esc(x.g.en) + '</span>' +
          '<span class="defs"><span class="zhdef">' + esc(x.g.zhDef || '') + '</span>' +
          '<span class="def">' + esc(x.g.def || '') + '</span></span>' +
          '<span class="ch">' + esc(String(x.g.ch).padStart(2, '0')) + '</span></button>';
      }).join('');
    }
    var count = document.getElementById('glossaryCount');
    if (count) count.textContent = items.length + ' / ' + G.length + ' 条';
    var chips = document.getElementById('glossaryChips');
    if (chips) {
      chips.querySelectorAll('[data-gch]').forEach(function (b) {
        b.classList.toggle('on', b.getAttribute('data-gch') === String(state.gCh));
      });
    }
  }
  function filterGlossary(ch) {
    state.gCh = ch == null ? 'all' : String(ch);
    state.glossaryRendered = true;
    renderGList();
  }
  function glossaryFor(ch) {
    if (!document.getElementById('glossary')) return;
    state.gQ = '';
    var search = document.getElementById('glossarySearch');
    if (search) search.value = '';
    if (typeof window.hideView === 'function') window.hideView();
    if (location.hash !== '#glossary') location.hash = '#glossary';
    if (window.ORBIT_SHOW_TAB) window.ORBIT_SHOW_TAB('glossary');
    filterGlossary(ch);
    setTimeout(function () {
      if (window.ORBIT_SHOW_TAB) window.ORBIT_SHOW_TAB('glossary');
      filterGlossary(ch);
      var s = document.getElementById('glossary');
      if (s) s.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 60);
  }
  function openTerm(g) {
    if (!g) return;
    showTerm(g, false);
  }

  /* ---------- bind ---------- */
  function bind() {
    el.sel.addEventListener('mousedown', function (e) { e.preventDefault(); });
    el.sel.addEventListener('click', function (e) {
      var b = e.target.closest('[data-act]');
      if (!b) return;
      var act = b.getAttribute('data-act');
      var text = state.selection;
      if (act === 'x') { hideSel(); return; }
      if (act === 'translate') { hideSel(); translate(text); }
      if (act === 'ask') { hideSel(); discuss(text, { kicker: 'SELECTION / 问', title: '选中内容 · 深度讲解' }); }
    });
    el.card.addEventListener('click', function (e) {
      var pick = e.target.closest('[data-pick-model]');
      if (pick) {
        var m = pick.getAttribute('data-pick-model');
        var mInput = $('[data-model]', el.body);
        if (mInput) mInput.value = m;
        el.body.querySelectorAll('[data-pick-model]').forEach(function (x) {
          x.classList.toggle('on', x === pick);
        });
        return;
      }
      var fq = e.target.closest('[data-q]');
      if (fq) {
        send(fq.getAttribute('data-q'));
        return;
      }
      var cpy = e.target.closest('[data-copy]');
      if (cpy) {
        var bar = cpy.closest('.rs-msg-tools');
        if (bar && bar._raw && Core) Core.copyText(bar._raw, cpy);
        return;
      }
      var cont = e.target.closest('[data-continue]');
      if (cont) {
        cont.remove();
        send('请紧接着刚才未说完的地方继续完整输出，不要重复前面已写的内容。');
        return;
      }
      var b = e.target.closest('[data-act]');
      if (!b || !el.card.contains(b)) return;
      var act = b.getAttribute('data-act');
      if (act === 'close') closeCard();
      if (act === 'wide') toggleWide();
      if (act === 'clear') {
        abortActive(true);
        state.token++;
        setBusy(false);
        state.thread = [];
        el.body.innerHTML = '';
        if (state.currentTerm) el.body.insertAdjacentHTML('beforeend', termHTML(state.currentTerm));
        else addMsg('sys', '对话已清空，可以开始新的提问。');
      }
      if (act === 'send') send();
      if (act === 'settings') settings();
      if (act === 'saveKey') saveKeyFromPanel();
      if (act === 'testKey') testKeyFromPanel();
      if (act === 'fetchModels') refreshModelsInPanel(false);
      if (act === 'cancelKey') {
        state.pending = null;
        var p = $('[data-keypanel]', el.body);
        if (p) p.parentNode.removeChild(p);
      }
      if (act === 'deepen') deepen();
      if (act === 'askTerm') el.input.focus();
      if (act === 'retry' && state.last) {
        var errMsg = b.closest('.rs-msg');
        if (errMsg) errMsg.remove();
        callAI(state.last.prompt, { pushUser: false, ragQuery: state.last.opts && state.last.opts.ragQuery });
      }
    });
    el.input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); }
    });
    document.addEventListener('mouseup', function (e) {
      if (insideUI(e.target)) return;
      setTimeout(checkSelection, 20);
    });
    document.addEventListener('touchend', function (e) {
      if (insideUI(e.target)) return;
      setTimeout(checkSelection, 180);
    }, { passive: true });
    document.addEventListener('selectionchange', function () {
      clearTimeout(selTimer);
      selTimer = setTimeout(function () {
        var s = window.getSelection ? window.getSelection() : null;
        if (s && !s.isCollapsed) checkSelection();
      }, 300);
    });
    document.addEventListener('mousedown', function (e) {
      if (!insideUI(e.target)) hideSel();
    });
    window.addEventListener('scroll', hideSel, { passive: true });
    window.addEventListener('resize', hideSel);
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { hideSel(); if (!el.card.hidden) closeCard(); }
    });
  }

  function init() {
    build();
    bind();
    injectAskTrigger();
    renderGlossary();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();

  window.RSAI = {
    ask: ask,
    discuss: discuss,
    discussPoint: discussPoint,
    discussHomework: discussHomework,
    discussQuestion: discussQuestion,
    settings: settings,
    openAsk: openAsk,
    glossaryFor: glossaryFor,
    filterGlossary: filterGlossary,
    openTerm: openTerm,
    translate: translate
  };
})();
