/* Orbit AI assistant (Python & zero-python) — streaming, rich Markdown/code, wide mode, model switcher. */
(function () {
  'use strict';
  var Core = window.OrbitAICore;
  var state = { messages: [], busy: false, el: {}, activeReq: null, modelsReqId: 0, wide: false };
  var CHAT_KEY = 'orbit-ai-chat';
  var lastSelection = '';

  function loadChat() {
    try { var a = JSON.parse(localStorage.getItem(CHAT_KEY) || '[]'); return Array.isArray(a) ? a : []; } catch (e) { return []; }
  }
  function saveChat() {
    try { localStorage.setItem(CHAT_KEY, JSON.stringify(state.messages.slice(-16))); } catch (e) {}
  }
  function load() {
    return Core ? Core.loadConfig() : { provider: 'deepseek', baseUrl: 'https://api.deepseek.com', model: 'deepseek-chat', key: '' };
  }
  function $(sel, root) { return (root || document).querySelector(sel); }
  function esc(s) {
    return Core ? Core.esc(s) : String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function build() {
    var fab = document.createElement('button');
    fab.className = 'ai-fab';
    fab.type = 'button';
    fab.innerHTML = '<span class="ai-spark">✦</span> 问 AI';
    fab.setAttribute('aria-label', '打开 AI 助教');

    var panel = document.createElement('div');
    panel.className = 'ai-panel';
    panel.hidden = true;
    panel.innerHTML =
      '<div class="ai-head">' +
        '<div><b>AI 助教</b> <span class="st" data-st>DeepSeek</span></div>' +
        '<div class="ai-hacts">' +
          '<button type="button" data-act="wide">宽屏</button>' +
          '<button type="button" data-act="clearChat">清空</button>' +
          '<button type="button" data-act="settings">设置</button>' +
          '<button type="button" data-act="close">关闭</button>' +
        '</div>' +
      '</div>' +
      '<div class="ai-chips">' +
        '<button type="button" data-act="hint">提示</button>' +
        '<button type="button" data-act="explain">深度讲解</button>' +
        '<button type="button" data-act="variant">变式题</button>' +
        '<button type="button" data-act="select">选中解释</button>' +
        '<button type="button" data-act="wrong">错题分析</button>' +
        '<button type="button" data-act="plan">今日计划</button>' +
      '</div>' +
      '<div class="ai-msgs" aria-live="polite"></div>' +
      '<div class="ai-input"><textarea rows="2" placeholder="问概念、问题目、贴报错，或持续追问…（Enter 发送）"></textarea><button type="button" data-act="send">发送</button></div>';

    var settings = document.createElement('div');
    settings.className = 'ai-settings';
    settings.hidden = true;
    settings.innerHTML =
      '<div class="ai-card"><h2>DeepSeek 设置</h2>' +
      '<p>全站共用一份配置。只需输入 DeepSeek API Key，系统会自动拉取官方当前全部可用模型供选择。</p>' +
      '<label>DeepSeek API Key</label><input type="password" id="aiKey" placeholder="sk-..." autocomplete="off">' +
      '<div class="ai-mrow"><label style="margin:0">选择模型</label><button type="button" class="ai-refm" data-act="fetchModels">拉取全部模型</button></div>' +
      '<select class="ai-select" id="aiModel"></select>' +
      '<details class="ai-adv"><summary>高级选项（可选：自定义接口地址）</summary><input type="url" id="aiBase" value="https://api.deepseek.com"></details>' +
      '<div class="row">' +
        '<button type="button" class="primary" data-act="save">保存</button>' +
        '<button type="button" data-act="test">测试连接</button>' +
        '<button type="button" data-act="clear">清除 Key</button>' +
        '<button type="button" data-act="closeSettings">关闭</button>' +
      '</div>' +
      '<div class="ai-status" id="aiStatus"></div>' +
      '<div class="note">Key 只存在本机 localStorage，不会上传到 Orbit 以外服务器。</div></div>';

    document.body.appendChild(fab);
    document.body.appendChild(panel);
    document.body.appendChild(settings);
    injectHero();
    state.el = {
      fab: fab, panel: panel, settings: settings,
      msgs: $('.ai-msgs', panel), input: $('textarea', panel),
      send: $('[data-act="send"]', panel), status: $('#aiStatus', settings),
      st: $('[data-st]', panel), wideBtn: $('[data-act="wide"]', panel)
    };
    syncStatus();
    state.messages = loadChat();
    state.messages.slice(-8).forEach(function (m) {
      add(m.role, m.content, m.role === 'assistant');
    });
  }

  function syncStatus() {
    if (!state.el.st) return;
    var c = load();
    state.el.st.textContent = c.model || 'deepseek-chat';
  }

  function injectHero() {
    var actions = document.querySelector('.hero-actions') || document.querySelector('.hero-links');
    if (!actions || actions.querySelector('.ai-hero-open')) return;
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'btn btn-ghost ai-hero-open';
    b.innerHTML = '<span class="ai-spark">✦</span> 问 AI';
    b.setAttribute('aria-label', '打开 AI 助教');
    b.addEventListener('click', open);
    actions.appendChild(b);
  }

  function add(role, text, isMd) {
    var d = document.createElement('div');
    d.className = 'ai-msg ' + role;
    if (isMd && Core) d.innerHTML = Core.renderAnswerHtml(text, '', false);
    else d.textContent = text;
    state.el.msgs.appendChild(d);
    state.el.msgs.scrollTop = state.el.msgs.scrollHeight;
    return d;
  }
  function sys(text) { add('sys', text, false); }

  function appendTools(msgEl, raw, finishReason) {
    var bar = document.createElement('div');
    bar.className = 'ai-mtools';
    var html = '<button type="button" data-copy="1">复制</button>';
    if (finishReason === 'length' || finishReason === 'interrupted') {
      html += '<button type="button" class="primary" data-cont="1">' + (finishReason === 'interrupted' ? '连接中断，继续生成 →' : '继续生成剩余部分 →') + '</button>';
    }
    bar.innerHTML = html;
    bar._raw = raw;
    msgEl.appendChild(bar);
  }

  function abortActive(silent) {
    if (state.activeReq) {
      state.activeReq.abort(!!silent);
      state.activeReq = null;
    }
  }
  function setBusy(on) {
    state.busy = on;
    if (state.el.send) {
      state.el.send.textContent = on ? '停止' : '发送';
      state.el.send.classList.toggle('is-stop', on);
      state.el.send.disabled = false;
    }
  }

  function open() {
    state.el.panel.hidden = false;
    state.el.settings.hidden = true;
    syncStatus();
    if (!state.el.msgs.childElementCount) {
      sys('全站共用一个 DeepSeek API Key，输入 Key 后可选择 DeepSeek 当前全部可用模型；刷题时自动带入当前题目与代码编辑器内容。');
    }
    var cfg = load();
    if (!cfg.key) openSettings();
    setTimeout(function () { state.el.input.focus(); }, 50);
  }
  function close() { abortActive(true); setBusy(false); state.el.panel.hidden = true; }

  function pullModels(silent) {
    var key = $('#aiKey', state.el.settings).value.trim();
    var baseUrl = $('#aiBase', state.el.settings).value.trim() || 'https://api.deepseek.com';
    var sel = $('#aiModel', state.el.settings);
    if (!key) {
      if (!silent) { state.el.status.textContent = '请先输入 DeepSeek API Key。'; state.el.status.className = 'ai-status bad'; }
      return;
    }
    var reqId = ++state.modelsReqId;
    if (!silent) { state.el.status.textContent = '正在拉取 DeepSeek 全部可用模型…'; state.el.status.className = 'ai-status'; }
    Core.fetchModels({ key: key, baseUrl: baseUrl }).then(function (list) {
      if (reqId !== state.modelsReqId) return;
      if (!list.length) {
        if (!silent) { state.el.status.textContent = '接口返回了空的模型列表，请检查账号权限或接口地址。'; state.el.status.className = 'ai-status bad'; }
        return;
      }
      var liveModel = (sel && sel.value) || load().model || 'deepseek-chat';
      if (sel) sel.innerHTML = Core.buildModelOptionsHtml(list, liveModel, baseUrl);
      state.el.status.textContent = '已同步全部可用模型（共 ' + list.length + ' 个）：' + list.join(' / ');
      state.el.status.className = 'ai-status ok';
    }).catch(function (err) {
      if (reqId !== state.modelsReqId) return;
      if (!silent) { state.el.status.textContent = Core.friendlyError(err); state.el.status.className = 'ai-status bad'; }
    });
  }

  function openSettings() {
    var cfg = load();
    $('#aiKey', state.el.settings).value = cfg.key || '';
    $('#aiBase', state.el.settings).value = cfg.baseUrl || 'https://api.deepseek.com';
    $('#aiModel', state.el.settings).innerHTML = Core.buildModelOptionsHtml(Core.loadCachedModels(cfg.baseUrl), cfg.model || 'deepseek-chat', cfg.baseUrl);
    state.el.status.textContent = '';
    state.el.status.className = 'ai-status';
    state.el.settings.hidden = false;
    if (cfg.key) pullModels(true);
    setTimeout(function () { $('#aiKey', state.el.settings).focus(); }, 50);
  }
  function closeSettings() { state.el.settings.hidden = true; }

  function contextText() {
    var parts = [];
    if (window.ORBIT_CONTEXT) {
      try { parts.push('【当前学习上下文】\n' + JSON.stringify(window.ORBIT_CONTEXT).slice(0, 6000)); } catch (e) {}
    }
    var area = document.getElementById('codeArea');
    if (area && area.value && area.value.trim()) {
      parts.push('【当前代码练习区】\n```python\n' + area.value.slice(0, 2500) + '\n```');
    }
    return parts.length ? '\n\n' + parts.join('\n\n') : '';
  }

  function send(overrideText) {
    if (state.busy) {
      abortActive();
      setBusy(false);
      return;
    }
    var text = (overrideText != null ? overrideText : state.el.input.value).trim();
    if (!text) return;
    var cfg = load();
    if (!cfg.key) { openSettings(); return; }
    if (overrideText == null) state.el.input.value = '';
    add('user', text, false);
    state.messages.push({ role: 'user', content: text });
    saveChat();

    var wait = add('assistant', '', false);
    wait.innerHTML = '<span class="wait"><i></i>正在深度讲解…</span>';
    setBusy(true);

    var system =
      '你是 Orbit 地信复习系统的 Python 课程资深助教，服务地理信息科学本科生。' +
      '请给准确、完整、易懂的中文讲解：\n' +
      '1. 代码/选择题先给明确结论，再逐行追踪变量变化与执行过程；\n' +
      '2. 逐项分析错误选项错在哪里，并指出常见坑点（如可变对象、切片、作用域、异常处理等）；\n' +
      '3. 必要时给出最小可运行示例代码与对照表格。不要敷衍省略，不要编造教材页码。' + contextText();
    var messages = [{ role: 'system', content: system }].concat(state.messages.slice(-14));

    state.activeReq = Core.streamChat({
      messages: messages,
      onUpdate: function (u) {
        var stick = Core.nearBottom(state.el.msgs, 90);
        wait.innerHTML = Core.renderAnswerHtml(u.content, u.reasoning, true);
        if (stick) state.el.msgs.scrollTop = state.el.msgs.scrollHeight;
      },
      onDone: function (res) {
        state.activeReq = null;
        var answer = res.content || '（没有返回内容）';
        wait.innerHTML = Core.renderAnswerHtml(answer, res.reasoning, false);
        appendTools(wait, answer, res.finishReason);
        state.messages.push({ role: 'assistant', content: answer });
        saveChat();
        setBusy(false);
      },
      onError: function (err) {
        state.activeReq = null;
        wait.textContent = Core.friendlyError(err);
        wait.className = 'ai-msg sys';
        setBusy(false);
        state.el.msgs.scrollTop = state.el.msgs.scrollHeight;
      }
    });
  }

  function ask(prompt) { open(); send(prompt); }
  function hint() { ask('请只给我一个思路提示，不要直接说出答案：指出关键语法点或帮我排除 1 个干扰项。'); }
  function explainQuestion() { ask('请深度讲解当前这道题：先给正确答案，再逐行追踪执行过程，逐项解释每个选项对错原因，最后总结同考点速判技巧。'); }
  function variant() { ask('请基于当前题目考点，新出一道难度相当的变式选择题（4 个选项），先不要公布答案，等我作答后再讲解。'); }
  function gradeShort(text) {
    if (!text || !text.trim()) { open(); sys('先在输入框写下你的答案，再点“AI 批改”。'); return; }
    ask('请批改我的解答并给详细反馈：\n' + text + '\n请给出评分（0—100）、亮点、遗漏点以及规范示范解答。');
  }
  function gradeShortFromBox() {
    var box = document.getElementById('shortBox');
    gradeShort(box ? box.value : '');
  }
  function selectText() {
    var t = String(window.getSelection ? window.getSelection() : '').trim() || lastSelection;
    if (!t) { open(); sys('先在页面上选中一段文字或代码，再点“选中解释”。'); return; }
    ask('请结合当前题目上下文，透彻解释这段内容（如有代码请逐行说明运行结果）：\n' + t.slice(0, 2000));
  }
  function homeworkBrief() { ask('请按考点系统串讲这一章内容：知识框架、高频考点、易错陷阱与考前冲刺建议。'); }
  function analyzeWrong() { ask('请深度分析我当前的错题分布：按核心语法/考点归类薄弱环节，指出根因，并给出 30 分钟可执行补漏清单。'); }
  function report() { ask('请根据当前刷题进度生成一份清晰的学习诊断报告：强项、弱项与下一步最省时的提分动作。'); }
  function plan() { ask('请根据当前进度安排一份今天 30 分钟高效复习计划：做什么、做多少、如何检验掌握。'); }

  function bind() {
    document.addEventListener('selectionchange', function () {
      var sel = window.getSelection ? window.getSelection() : null;
      var t = sel ? String(sel).trim() : '';
      if (t && t.length <= 2000) lastSelection = t;
    });
    state.el.fab.addEventListener('click', function () { state.el.panel.hidden ? open() : close(); });
    state.el.panel.addEventListener('click', function (e) {
      var cpy = e.target.closest('[data-copy]');
      if (cpy) {
        var bar = cpy.closest('.ai-mtools');
        if (bar && bar._raw && Core) Core.copyText(bar._raw, cpy);
        return;
      }
      var cont = e.target.closest('[data-cont]');
      if (cont) {
        cont.remove();
        send('请紧接着刚才未说完的地方继续完整输出，不要重复前面已写的内容。');
        return;
      }
      var btn = e.target.closest('[data-act]');
      if (!btn) return;
      var act = btn.getAttribute('data-act');
      if (act === 'close') close();
      if (act === 'wide') {
        state.wide = !state.wide;
        state.el.panel.classList.toggle('is-wide', state.wide);
        if (state.el.wideBtn) state.el.wideBtn.textContent = state.wide ? '还原' : '宽屏';
      }
      if (act === 'clearChat') {
        abortActive(true); setBusy(false);
        state.messages = []; saveChat();
        state.el.msgs.innerHTML = '';
        sys('对话已清空，可以开始新的提问。');
      }
      if (act === 'settings') openSettings();
      if (act === 'send') send();
      if (act === 'hint') hint();
      if (act === 'explain') explainQuestion();
      if (act === 'variant') variant();
      if (act === 'select') selectText();
      if (act === 'wrong') analyzeWrong();
      if (act === 'plan') plan();
    });
    state.el.input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); }
    });
    var aiKeyInput = $('#aiKey', state.el.settings);
    if (aiKeyInput) {
      var akt = null;
      aiKeyInput.addEventListener('input', function () {
        clearTimeout(akt);
        if (aiKeyInput.value.trim().length >= 16) {
          akt = setTimeout(function () { pullModels(true); }, 500);
        }
      });
    }
    state.el.settings.addEventListener('click', function (e) {
      var act = e.target.getAttribute('data-act');
      if (act === 'fetchModels') { pullModels(false); return; }
      if (act === 'closeSettings' || e.target === state.el.settings) closeSettings();
      if (act === 'save') {
        var next = Core.saveConfig({
          key: $('#aiKey', state.el.settings).value,
          model: $('#aiModel', state.el.settings).value,
          baseUrl: $('#aiBase', state.el.settings).value
        });
        syncStatus();
        state.el.status.textContent = next.key ? '已保存（模型：' + next.model + '）。全站共用此配置。' : '已保存，但 Key 为空。';
        state.el.status.className = 'ai-status ok';
      }
      if (act === 'clear') {
        Core.saveConfig({ key: '' });
        $('#aiKey', state.el.settings).value = '';
        state.el.status.textContent = '已清除本机 Key。';
        state.el.status.className = 'ai-status bad';
      }
      if (act === 'test') {
        var vals = {
          key: $('#aiKey', state.el.settings).value.trim(),
          model: $('#aiModel', state.el.settings).value.trim() || 'deepseek-chat',
          baseUrl: $('#aiBase', state.el.settings).value.trim() || 'https://api.deepseek.com'
        };
        if (!vals.key) { state.el.status.textContent = '先填 Key。'; state.el.status.className = 'ai-status bad'; return; }
        state.el.status.textContent = '测试连接中…'; state.el.status.className = 'ai-status';
        Core.testConnection(vals).then(function () {
          state.el.status.textContent = '连接成功！Key 与模型可用。';
          state.el.status.className = 'ai-status ok';
        }).catch(function (err) {
          state.el.status.textContent = Core.friendlyError(err);
          state.el.status.className = 'ai-status bad';
        });
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { build(); bind(); });
  } else {
    build(); bind();
  }

  window.ORBIT_AI = {
    open: open, close: close, ask: ask, explain: explainQuestion,
    hint: hint, variant: variant, gradeShort: gradeShort, gradeShortFromBox: gradeShortFromBox,
    homeworkBrief: homeworkBrief, selectText: selectText, analyzeWrong: analyzeWrong,
    report: report, plan: plan, openSettings: openSettings
  };
})();
