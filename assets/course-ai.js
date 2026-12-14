/* Orbit course AI — streaming, wide-mode, deep context-aware tutor for course modules. */
(function () {
  'use strict';
  var Core = window.OrbitAICore;
  var subjectEl = document.querySelector('[data-ai-subject]');
  var subject = subjectEl ? subjectEl.getAttribute('data-ai-subject') : (document.title.split('·')[0] || '课程');
  var state = { messages: [], busy: false, context: '', activeReq: null, modelsReqId: 0, wide: false, lastCardText: '' };

  function esc(s) {
    return Core ? Core.esc(s) : String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }
  function loadConfig() {
    return Core ? Core.loadConfig() : { key: '', model: 'deepseek-chat', baseUrl: 'https://api.deepseek.com' };
  }

  function injectTriggers() {
    var actions = document.querySelector('.course-actions') || document.querySelector('.pg-actions');
    if (actions && !actions.querySelector('.cai-hero')) {
      var hero = document.createElement('button');
      hero.type = 'button';
      hero.className = 'cai-hero';
      hero.innerHTML = '<span class="cai-spark">✦</span> 问 AI';
      hero.setAttribute('aria-label', '打开 AI 问答');
      hero.addEventListener('click', function () { open(captureVisibleContext()); });
      actions.insertBefore(hero, actions.children[1] || null);
    }
    var nav = document.querySelector('.course-subnav') || document.querySelector('.pg-nav');
    if (nav && !nav.querySelector('.cai-nav')) {
      var navBtn = document.createElement('button');
      navBtn.type = 'button';
      navBtn.className = 'cai-nav';
      navBtn.innerHTML = '<span class="cai-spark">✦</span> 问 AI';
      navBtn.addEventListener('click', function () { open(captureVisibleContext()); });
      nav.appendChild(navBtn);
    }
  }

  function extractSectionContext(sec) {
    if (!sec) return '';
    var text = (sec.innerText || sec.textContent || '').replace(/\n{3,}/g, '\n\n').trim();
    return text.slice(0, 3600);
  }

  function captureVisibleContext() {
    if (state.lastCardText) return state.lastCardText;
    var secs = document.querySelectorAll('main > section:not([hidden])');
    for (var i = 0; i < secs.length; i++) {
      var r = secs[i].getBoundingClientRect();
      if (r.height > 40 && r.bottom > 80 && r.top < window.innerHeight) {
        return extractSectionContext(secs[i]);
      }
    }
    return secs.length ? extractSectionContext(secs[0]) : '';
  }

  // Remember the most recently interacted quiz / case / reading / essay card
  document.addEventListener('click', function (e) {
    var card = e.target && e.target.closest ? e.target.closest('.qcard, .q-card, .mg-case, .mg-lit-card, .mg-lit, .mg-essay, .qa-card, .course-note') : null;
    if (card) {
      var txt = (card.innerText || card.textContent || '').replace(/\n{3,}/g, '\n\n').trim();
      if (txt) state.lastCardText = txt.slice(0, 2600);
    }
  }, true);

  var fab = document.createElement('button');
  fab.type = 'button';
  fab.className = 'cai-fab';
  fab.innerHTML = '<span class="cai-spark">✦</span> 问 AI';
  fab.setAttribute('aria-label', '打开 AI 问答');

  var panel = document.createElement('aside');
  panel.className = 'cai-panel';
  panel.hidden = true;
  panel.innerHTML =
    '<div class="cai-head">' +
      '<div><b>问 AI</b><span data-cai-sub>' + esc(subject) + '</span></div>' +
      '<div class="cai-head-acts">' +
        '<button type="button" class="cai-hbtn" data-cai-wide title="宽屏展开">宽屏</button>' +
        '<button type="button" class="cai-close" aria-label="关闭">×</button>' +
      '</div>' +
    '</div>' +
    '<div class="cai-context" hidden></div>' +
    '<div class="cai-log" aria-live="polite"></div>' +
    '<div class="cai-followups" hidden>' +
      '<button type="button" data-q="请举 1—2 个贴近考试或实际的例子帮我彻底理解。">举个例子</button>' +
      '<button type="button" data-q="最容易混淆的点是什么？请用表格对比辨析。">对比易混</button>' +
      '<button type="button" data-q="请按期末考试踩分点整理一份可直接背诵的答案框架。">踩分点总结</button>' +
      '<button type="button" data-q="基于这个知识点出 1 道考题测测我，先不要直接公布答案。">出一题测我</button>' +
    '</div>' +
    '<form class="cai-form"><textarea rows="2" placeholder="输入不懂的概念、题目或追问…（Enter 发送）"></textarea><button type="submit">发送</button></form>' +
    '<div class="cai-foot"><button type="button" class="cai-key">模型与 Key</button><button type="button" class="cai-clear">清空</button><span data-cai-model>DeepSeek</span></div>' +
    '<div class="cai-keybox" hidden>' +
      '<label>DeepSeek API Key（只需输入 Key，自动拉取全部可用模型）</label><input type="password" data-k placeholder="sk-..." autocomplete="off">' +
      '<div class="cai-mrow"><label style="margin:0">选择模型</label><button type="button" class="cai-refm" data-fetchm>拉取全部模型</button></div>' +
      '<select class="cai-select" data-m></select>' +
      '<details class="cai-adv"><summary>高级选项（可选：自定义接口地址）</summary><input type="url" data-b placeholder="https://api.deepseek.com"></details>' +
      '<div class="cai-krow"><button type="button" class="primary" data-save>保存</button><button type="button" data-test>测试连接</button></div>' +
      '<p class="cai-kst">只存本机 localStorage，全站共用，输入 Key 后自动拉取 DeepSeek 官方最新全部可用模型。</p>' +
    '</div>';

  var hasNav = !!document.querySelector('.course-subnav, .pg-nav');
  if (!hasNav) document.body.appendChild(fab);
  document.body.appendChild(panel);
  injectTriggers();

  var log = panel.querySelector('.cai-log');
  var form = panel.querySelector('.cai-form');
  var submitBtn = form.querySelector('button[type="submit"]');
  var input = panel.querySelector('textarea');
  var contextEl = panel.querySelector('.cai-context');
  var followupsEl = panel.querySelector('.cai-followups');
  var keybox = panel.querySelector('.cai-keybox');
  var keyInput = keybox.querySelector('[data-k]');
  var modelInput = keybox.querySelector('[data-m]');
  var baseInput = keybox.querySelector('[data-b]');
  var kstEl = keybox.querySelector('.cai-kst');
  var modelBadge = panel.querySelector('[data-cai-model]');
  var wideBtn = panel.querySelector('[data-cai-wide]');

  function syncModelBadge() {
    var c = loadConfig();
    if (modelBadge) modelBadge.textContent = c.model || 'deepseek-chat';
  }

  function setBusy(on) {
    state.busy = on;
    panel.classList.toggle('busy', on);
    if (submitBtn) {
      submitBtn.textContent = on ? '停止' : '发送';
      submitBtn.classList.toggle('is-stop', on);
    }
  }

  function abortActive(silent) {
    if (state.activeReq) {
      state.activeReq.abort(!!silent);
      state.activeReq = null;
    }
  }

  function renderEmpty() {
    log.innerHTML = '<p class="cai-empty">已关联《' + esc(subject) + '》当前页面与最近点开的题目/卡片。不懂的概念、选项、材料题都可以直接问或持续追问；点右上角“宽屏”可完整展开阅读。</p>';
  }

  function appendMsgEl(role, html, isText) {
    var empty = log.querySelector('.cai-empty');
    if (empty) empty.remove();
    var box = document.createElement('div');
    box.className = 'cai-msg ' + role;
    box.innerHTML = '<div class="cai-role">' + (role === 'user' ? '你' : 'AI 助教') + '</div><div class="cai-text"></div>';
    var t = box.querySelector('.cai-text');
    if (isText) t.textContent = html;
    else t.innerHTML = html;
    log.appendChild(box);
    log.scrollTop = log.scrollHeight;
    return t;
  }

  function appendTools(textEl, raw, finishReason) {
    var bar = document.createElement('div');
    bar.className = 'cai-mtools';
    var html = '<button type="button" data-copy="1">复制</button>';
    if (finishReason === 'length' || finishReason === 'interrupted') {
      html += '<button type="button" class="primary" data-cont="1">' + (finishReason === 'interrupted' ? '连接中断，继续生成 →' : '继续生成剩余内容 →') + '</button>';
    }
    bar.innerHTML = html;
    bar._raw = raw;
    textEl.parentNode.appendChild(bar);
  }

  function setContext(text) {
    state.context = text || '';
    if (text) {
      var preview = text.replace(/\s+/g, ' ').trim();
      contextEl.hidden = false;
      contextEl.innerHTML = '<b>已关联上下文（' + preview.length + ' 字）</b><span>' + esc(preview.slice(0, 140)) + (preview.length > 140 ? '…' : '') + '</span><button type="button" class="cai-ctx-x" title="清除上下文">×</button>';
    } else {
      contextEl.hidden = true;
      contextEl.innerHTML = '';
    }
  }

  function open(text) {
    panel.hidden = false;
    fab.hidden = true;
    syncModelBadge();
    if (text) setContext(text);
    else if (!state.context) setContext(captureVisibleContext());
    if (!log.children.length) renderEmpty();
    input.focus();
  }
  function close() {
    abortActive(true);
    setBusy(false);
    panel.hidden = true;
    fab.hidden = false;
  }

  function syncKeyInputs() {
    var c = loadConfig();
    keyInput.value = c.key || '';
    baseInput.value = c.baseUrl || 'https://api.deepseek.com';
    modelInput.innerHTML = Core.buildModelOptionsHtml(Core.loadCachedModels(c.baseUrl), c.model || 'deepseek-chat', c.baseUrl);
    if (c.key) pullModels(true);
  }

  function pullModels(silent) {
    var key = keyInput.value.trim();
    var baseUrl = baseInput.value.trim() || 'https://api.deepseek.com';
    if (!key) {
      if (!silent) { kstEl.textContent = '请先输入 DeepSeek API Key。'; kstEl.className = 'cai-kst bad'; }
      return;
    }
    var reqId = ++state.modelsReqId;
    if (!silent) { kstEl.textContent = '正在拉取 DeepSeek 全部可用模型…'; kstEl.className = 'cai-kst'; }
    Core.fetchModels({ key: key, baseUrl: baseUrl }).then(function (list) {
      if (reqId !== state.modelsReqId) return;
      if (!list.length) {
        if (!silent) { kstEl.textContent = '接口返回了空的模型列表，请检查账号权限或接口地址。'; kstEl.className = 'cai-kst bad'; }
        return;
      }
      var liveModel = modelInput.value || loadConfig().model || 'deepseek-chat';
      modelInput.innerHTML = Core.buildModelOptionsHtml(list, liveModel, baseUrl);
      kstEl.textContent = '已同步全部可用模型（共 ' + list.length + ' 个）：' + list.join(' / ');
      kstEl.className = 'cai-kst ok';
    }).catch(function (err) {
      if (reqId !== state.modelsReqId) return;
      if (!silent) { kstEl.textContent = Core.friendlyError(err); kstEl.className = 'cai-kst bad'; }
    });
  }

  var caiKeyTimer = null;
  keyInput.addEventListener('input', function () {
    clearTimeout(caiKeyTimer);
    if (keyInput.value.trim().length >= 16) {
      caiKeyTimer = setTimeout(function () { pullModels(true); }, 500);
    }
  });

  function sendQuestion(overrideQ) {
    if (state.busy) {
      abortActive();
      setBusy(false);
      return;
    }
    var q = (overrideQ != null ? overrideQ : input.value).trim();
    if (!q) return;
    var cfg = loadConfig();
    if (!cfg.key) {
      syncKeyInputs();
      keybox.hidden = false;
      keyInput.focus();
      return;
    }
    if (overrideQ == null) input.value = '';
    state.messages.push({ role: 'user', content: q });
    appendMsgEl('user', q, true);
    var ansEl = appendMsgEl('assistant', '<span class="wait"><i></i>正在深度整理讲解…</span>', false);
    setBusy(true);

    var sys =
      '你是《' + subject + '》大学课程资深助教，服务地理信息科学本科生。' +
      '请用清晰、深入、完整的中文作答：\n' +
      '1. 先给明确结论或核心定义；\n' +
      '2. 再分层次把原理解释透彻（涉及公式用 $...$，涉及概念辨析用 Markdown 表格，涉及大题给踩分关键词与答题骨架）；\n' +
      '3. 若提供了【当前页面/题目上下文】，请紧密结合其中具体题干、选项或原文材料作答，不要泛泛而谈；不确定之处如实说明。';
    if (state.context) sys += '\n\n【当前页面/题目上下文】\n' + state.context.slice(0, 4500);
    if (window.ORBIT_CONTEXT) {
      try { sys += '\n\n【课程元信息】\n' + JSON.stringify(window.ORBIT_CONTEXT).slice(0, 1800); } catch (e) {}
    }

    var msgs = [{ role: 'system', content: sys }].concat(state.messages.slice(-14));
    state.activeReq = Core.streamChat({
      messages: msgs,
      onUpdate: function (u) {
        var stick = Core.nearBottom(log, 90);
        ansEl.innerHTML = Core.renderAnswerHtml(u.content, u.reasoning, true);
        if (stick) log.scrollTop = log.scrollHeight;
      },
      onDone: function (res) {
        state.activeReq = null;
        var text = res.content || '（没有返回内容）';
        ansEl.innerHTML = Core.renderAnswerHtml(text, res.reasoning, false);
        appendTools(ansEl, text, res.finishReason);
        state.messages.push({ role: 'assistant', content: text });
        state.messages = state.messages.slice(-16);
        setBusy(false);
        if (followupsEl) followupsEl.hidden = false;
      },
      onError: function (err) {
        state.activeReq = null;
        ansEl.innerHTML = '<span class="cai-err">' + esc(Core.friendlyError(err)) + '</span>';
        setBusy(false);
        log.scrollTop = log.scrollHeight;
      }
    });
  }

  fab.addEventListener('click', function () { open(captureVisibleContext()); });
  panel.querySelector('.cai-close').addEventListener('click', close);
  if (wideBtn) {
    wideBtn.addEventListener('click', function () {
      state.wide = !state.wide;
      panel.classList.toggle('is-wide', state.wide);
      wideBtn.textContent = state.wide ? '还原' : '宽屏';
    });
  }
  contextEl.addEventListener('click', function (e) {
    if (e.target.closest('.cai-ctx-x')) { state.lastCardText = ''; setContext(''); }
  });
  panel.querySelector('.cai-clear').addEventListener('click', function () {
    abortActive(true);
    setBusy(false);
    state.messages = [];
    if (followupsEl) followupsEl.hidden = true;
    renderEmpty();
  });
  panel.querySelector('.cai-key').addEventListener('click', function () {
    if (keybox.hidden) syncKeyInputs();
    keybox.hidden = !keybox.hidden;
    if (!keybox.hidden) keyInput.focus();
  });
  keybox.addEventListener('click', function (e) {
    if (e.target.closest('[data-fetchm]')) {
      pullModels(false);
      return;
    }
    if (e.target.closest('[data-save]')) {
      Core.saveConfig({ key: keyInput.value, model: modelInput.value, baseUrl: baseInput.value });
      syncModelBadge();
      kstEl.textContent = '已保存（模型：' + (modelInput.value.trim() || 'deepseek-chat') + '）。';
      kstEl.className = 'cai-kst ok';
      setTimeout(function () { keybox.hidden = true; input.focus(); }, 260);
      return;
    }
    if (e.target.closest('[data-test]')) {
      kstEl.textContent = '正在测试连接…';
      kstEl.className = 'cai-kst';
      Core.testConnection({ key: keyInput.value, model: modelInput.value, baseUrl: baseInput.value }).then(function () {
        kstEl.textContent = '连接成功！Key 与模型可用。';
        kstEl.className = 'cai-kst ok';
      }).catch(function (err) {
        kstEl.textContent = Core.friendlyError(err);
        kstEl.className = 'cai-kst bad';
      });
    }
  });
  log.addEventListener('click', function (e) {
    var cpy = e.target.closest('[data-copy]');
    if (cpy) {
      var bar = cpy.closest('.cai-mtools');
      if (bar && bar._raw && Core) Core.copyText(bar._raw, cpy);
      return;
    }
    var cont = e.target.closest('[data-cont]');
    if (cont) {
      cont.remove();
      sendQuestion('请紧接着刚才未说完的地方继续完整输出，不要重复前面已写的内容。');
    }
  });
  if (followupsEl) {
    followupsEl.addEventListener('click', function (e) {
      var b = e.target.closest('[data-q]');
      if (b) sendQuestion(b.getAttribute('data-q'));
    });
  }
  input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendQuestion();
    }
  });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    sendQuestion();
  });

  // section-level "问 AI" buttons: pass the full section text, not just h2!
  document.querySelectorAll('.course-section h2').forEach(function (h2) {
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'cai-inline';
    btn.innerHTML = '<span class="cai-spark">✦</span> 问 AI';
    btn.addEventListener('click', function () {
      var sec = h2.closest('section');
      open(extractSectionContext(sec) || h2.textContent.trim().replace(/\s+/g, ' '));
    });
    h2.insertAdjacentElement('afterend', btn);
  });

  // select text -> "问 AI" bubble (supports up to 2000 chars!)
  var bubble = document.createElement('button');
  bubble.type = 'button';
  bubble.className = 'cai-sel';
  bubble.textContent = '✦ 问 AI 详解';
  bubble.hidden = true;
  document.body.appendChild(bubble);
  var selected = '';
  document.addEventListener('mouseup', function (e) {
    if (e.target.closest('.cai-panel') || e.target.closest('.cai-fab')) return;
    setTimeout(function () {
      var sel = window.getSelection();
      var text = sel ? sel.toString().trim() : '';
      if (!text || text.length < 2 || text.length > 2000) { bubble.hidden = true; return; }
      selected = text;
      var rect = sel.getRangeAt(0).getBoundingClientRect();
      bubble.style.left = Math.min(window.innerWidth - 110, Math.max(8, rect.left + rect.width / 2 - 44)) + 'px';
      bubble.style.top = Math.min(window.innerHeight - 44, rect.bottom + 8) + 'px';
      bubble.hidden = false;
    }, 15);
  });
  document.addEventListener('mousedown', function (e) {
    if (!e.target.closest('.cai-sel')) bubble.hidden = true;
  });
  bubble.addEventListener('click', function () {
    bubble.hidden = true;
    open(selected);
    var cfg = loadConfig();
    var q = '请结合本课程考点，深入透彻地讲解这段内容：\n' + selected;
    if (cfg.key) sendQuestion(q);
    else { input.value = q; input.focus(); }
  });

  renderEmpty();
  syncModelBadge();
})();
