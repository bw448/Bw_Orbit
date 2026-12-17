/* Orbit shared AI core — streaming SSE, rich Markdown + math rendering, model/endpoint config. */
(function (global) {
  'use strict';

  var CONFIG_KEY = 'orbit-ai-config';
  var MODELS_CACHE_KEY = 'orbit-ai-models-cache';
  var DEFAULT_BASE = 'https://api.deepseek.com';
  var DEFAULT_MODEL = 'deepseek-chat';
  var FALLBACK_MODELS = ['deepseek-chat', 'deepseek-reasoner'];

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function loadCachedModels(baseUrl) {
    try {
      var key = modelsUrl(baseUrl || loadConfig().baseUrl);
      var raw = JSON.parse(localStorage.getItem(MODELS_CACHE_KEY) || '{}');
      var arr = Array.isArray(raw) ? raw : (raw && Array.isArray(raw[key]) ? raw[key] : null);
      return arr && arr.length ? arr.slice() : FALLBACK_MODELS.slice();
    } catch (e) { return FALLBACK_MODELS.slice(); }
  }
  function saveCachedModels(list, baseUrl) {
    if (!Array.isArray(list)) return;
    try {
      var key = modelsUrl(baseUrl || loadConfig().baseUrl);
      var raw = JSON.parse(localStorage.getItem(MODELS_CACHE_KEY) || '{}');
      var map = (raw && !Array.isArray(raw) && typeof raw === 'object') ? raw : {};
      map[key] = list.slice();
      localStorage.setItem(MODELS_CACHE_KEY, JSON.stringify(map));
    } catch (e) {}
  }

  function modelsUrl(baseUrl) {
    var b = (baseUrl || DEFAULT_BASE).replace(/\/+$/, '');
    if (/\/chat\/completions$/i.test(b)) return b.replace(/\/chat\/completions$/i, '/models');
    if (/\/models$/i.test(b)) return b;
    return b + '/models';
  }

  function fetchModels(cfg) {
    var cur = loadConfig();
    var key = ((cfg && cfg.key != null ? cfg.key : cur.key) || '').trim();
    var baseUrl = ((cfg && cfg.baseUrl != null ? cfg.baseUrl : cur.baseUrl) || DEFAULT_BASE).trim();
    if (!key) return Promise.reject(new Error('NO_KEY'));
    return fetch(modelsUrl(baseUrl), {
      method: 'GET',
      headers: { 'Authorization': 'Bearer ' + key }
    }).then(function (res) {
      if (!res.ok) {
        return res.text().then(function (body) {
          var detail = '';
          try { var j = JSON.parse(body); detail = (j.error && j.error.message) || ''; } catch (e) {}
          var e = new Error('HTTP_' + res.status);
          e.status = res.status;
          e.detail = detail || body.slice(0, 160);
          throw e;
        });
      }
      return res.json();
    }).then(function (j) {
      var raw = (j && Array.isArray(j.data)) ? j.data : [];
      var ids = raw.map(function (m) { return m && m.id ? String(m.id) : ''; }).filter(Boolean);
      ids = ids.filter(function (id, idx) { return ids.indexOf(id) === idx; });
      if (ids.length) saveCachedModels(ids, baseUrl);
      return ids;
    });
  }

  function buildModelOptionsHtml(models, selected, baseUrl) {
    var list = (Array.isArray(models) && models.length) ? models.slice() : loadCachedModels(baseUrl);
    if (selected && list.indexOf(selected) < 0) list.unshift(selected);
    return list.map(function (id) {
      return '<option value="' + esc(id) + '"' + (id === selected ? ' selected' : '') + '>' + esc(id) + '</option>';
    }).join('');
  }

  function loadConfig() {
    try {
      var raw = localStorage.getItem(CONFIG_KEY);
      if (!raw) return { provider: 'deepseek', baseUrl: DEFAULT_BASE, model: DEFAULT_MODEL, key: '' };
      var c = JSON.parse(raw) || {};
      return {
        provider: c.provider || 'deepseek',
        baseUrl: (c.baseUrl || DEFAULT_BASE).replace(/\/+$/, ''),
        model: c.model || DEFAULT_MODEL,
        key: c.key || ''
      };
    } catch (e) {
      return { provider: 'deepseek', baseUrl: DEFAULT_BASE, model: DEFAULT_MODEL, key: '' };
    }
  }

  function saveConfig(patch) {
    var cur = loadConfig();
    var next = {
      provider: (patch && patch.provider) || cur.provider || 'deepseek',
      baseUrl: ((patch && patch.baseUrl != null ? patch.baseUrl : cur.baseUrl) || DEFAULT_BASE).trim().replace(/\/+$/, '') || DEFAULT_BASE,
      model: ((patch && patch.model != null ? patch.model : cur.model) || DEFAULT_MODEL).trim() || DEFAULT_MODEL,
      key: (patch && patch.key != null ? patch.key : cur.key).trim()
    };
    try { localStorage.setItem(CONFIG_KEY, JSON.stringify(next)); } catch (e) {}
    return next;
  }

  function endpointUrl(baseUrl) {
    var b = (baseUrl || DEFAULT_BASE).replace(/\/+$/, '');
    if (/\/chat\/completions$/i.test(b)) return b;
    if (/\/v1$/i.test(b)) return b + '/chat/completions';
    return b + '/chat/completions';
  }

  function isReasoner(model) {
    return /reasoner|thinking/i.test(String(model || ''));
  }

  function friendlyError(err) {
    if (!err) return '请求失败，请稍后重试。';
    if (err.name === 'AbortError') return '已停止生成。';
    if (err.message === 'NO_KEY') return '还没有填写 API Key，请先在设置中填入 DeepSeek Key。';
    if (err.status === 401) return 'API Key 无效或已过期（401），请打开设置核对 Key。';
    if (err.status === 402) return '账户余额不足（402），请检查 DeepSeek 控制台余额。';
    if (err.status === 429) return '请求频率过高或并发超限（429），请稍等几秒再试。';
    if (err.status === 400) return '请求参数有误（400）：' + (err.detail || err.message);
    if (err.status) return '接口返回错误（HTTP ' + err.status + '）：' + (err.detail || err.message);
    return '连接接口失败，请检查网络、代理或自定义接口地址；本地文件访问建议使用 start.bat 启动本地服务。';
  }

  /* ---------- rich markdown + math renderer ---------- */
  function renderMathTex(tex, display) {
    if (global.OrbitMath && typeof global.OrbitMath.renderTex === 'function') {
      try {
        return global.OrbitMath.renderTex(tex, display);
      } catch (e) {}
    }
    return '<span class="ai-math' + (display ? ' display' : '') + '">' + esc(tex) + '</span>';
  }

  function renderInline(src) {
    var s = String(src == null ? '' : src);
    var slots = [];
    function hold(html) {
      slots.push(html);
      return '\u0000S' + (slots.length - 1) + '\u0000';
    }
    // inline code first
    s = s.replace(/`([^`\n]+)`/g, function (_, code) {
      return hold('<code>' + esc(code) + '</code>');
    });
    // display math $$...$$ or \[...\]
    s = s.replace(/\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\]/g, function (_, a, b) {
      return hold(renderMathTex((a != null ? a : b).trim(), true));
    });
    // inline math $...$ or \(...\)
    s = s.replace(/\$([^\n$]+?)\$|\\\(([^\n]+?)\\\)/g, function (_, a, b) {
      var tex = (a != null ? a : b).trim();
      if (!tex) return '';
      return hold(renderMathTex(tex, false));
    });
    s = esc(s);
    s = s.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>');
    s = s.replace(/(^|[^*])\*([^*\n]+)\*(?!\*)/g, '$1<em>$2</em>');
    s = s.replace(/\u0000S(\d+)\u0000/g, function (_, idx) {
      return slots[Number(idx)] || '';
    });
    return s;
  }

  function isTableSep(line) {
    return /^\s*\|?(\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?\s*$/.test(line);
  }
  function splitTableRow(line) {
    return line.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map(function (c) { return c.trim(); });
  }

  function renderMd(src) {
    var text = String(src == null ? '' : src).replace(/\r\n?/g, '\n').trim();
    if (!text) return '';

    // Extract fenced code blocks using a private control-char sentinel so model text cannot collide
    var codeBlocks = [];
    var codeRe = /^\u0001CODE_(\d+)\u0001$/;
    text = text.replace(/\u0001/g, '');
    text = text.replace(/```([a-zA-Z0-9_+-]*)[ \t]*\n([\s\S]*?)(?:```|$)/g, function (_, lang, body) {
      codeBlocks.push({ lang: lang || '', body: body.replace(/\n$/, '') });
      return '\n\u0001CODE_' + (codeBlocks.length - 1) + '\u0001\n';
    });

    var lines = text.split('\n');
    var out = [];
    var i = 0;

    while (i < lines.length) {
      var line = lines[i];
      var trim = line.trim();
      if (!trim) { i++; continue; }

      var cm = trim.match(codeRe);
      if (cm && codeBlocks[Number(cm[1])]) {
        var cb = codeBlocks[Number(cm[1])];
        out.push('<pre class="ai-code">' + (cb.lang ? '<span class="ai-code-lang">' + esc(cb.lang) + '</span>' : '') + '<code>' + esc(cb.body) + '</code></pre>');
        i++; continue;
      }

      // Display math block spanning multiple lines (only if a closing delimiter exists before any code block)
      if (trim === '$$' || trim === '\\[' ||
          (trim.slice(0, 2) === '$$' && trim.indexOf('$$', 2) === -1) ||
          (trim.slice(0, 2) === '\\[' && trim.indexOf('\\]', 2) === -1)) {
        var isBracket = trim.slice(0, 2) === '\\[';
        var endTok = isBracket ? '\\]' : '$$';
        var closeIdx = -1;
        for (var scan = i + 1; scan < lines.length; scan++) {
          var scanT = lines[scan].trim();
          if (codeRe.test(scanT)) break;
          if (scanT.indexOf(endTok) >= 0) { closeIdx = scan; break; }
        }
        if (closeIdx >= 0) {
          var mb = [];
          var firstRest = trim.slice(2).trim();
          if (firstRest) mb.push(firstRest);
          for (var mi = i + 1; mi < closeIdx; mi++) mb.push(lines[mi]);
          var closeLine = lines[closeIdx];
          var endPos = closeLine.indexOf(endTok);
          var beforeEnd = closeLine.slice(0, endPos).trim();
          var afterEnd = closeLine.slice(endPos + endTok.length).trim();
          if (beforeEnd) mb.push(beforeEnd);
          i = closeIdx + 1;
          out.push('<div class="ai-math-block">' + renderMathTex(mb.join('\n').trim(), true) + '</div>');
          if (afterEnd) out.push('<p>' + renderInline(afterEnd) + '</p>');
          continue;
        }
      }

      // Horizontal rule
      if (/^([-*_]){3,}$/.test(trim)) {
        out.push('<hr class="ai-hr">');
        i++; continue;
      }

      // Headings
      var hm = trim.match(/^(#{1,4})\s+(.+)$/);
      if (hm) {
        var lvl = Math.min(4, Math.max(3, hm[1].length + 1));
        out.push('<h' + lvl + ' class="ai-h">' + renderInline(hm[2]) + '</h' + lvl + '>');
        i++; continue;
      }

      // Markdown table
      if (line.indexOf('|') >= 0 && i + 1 < lines.length && isTableSep(lines[i + 1])) {
        var headCells = splitTableRow(line);
        i += 2;
        var bodyRows = [];
        while (i < lines.length && lines[i].trim() && lines[i].indexOf('|') >= 0 && !codeRe.test(lines[i].trim())) {
          bodyRows.push(splitTableRow(lines[i]));
          i++;
        }
        var th = '<thead><tr>' + headCells.map(function (c) { return '<th>' + renderInline(c) + '</th>'; }).join('') + '</tr></thead>';
        var tb = '<tbody>' + bodyRows.map(function (r) {
          return '<tr>' + headCells.map(function (_, ci) { return '<td>' + renderInline(r[ci] || '') + '</td>'; }).join('') + '</tr>';
        }).join('') + '</tbody>';
        out.push('<div class="ai-table-wrap"><table class="ai-table">' + th + tb + '</table></div>');
        continue;
      }

      // Blockquote
      if (/^>\s?/.test(trim)) {
        var bq = [];
        while (i < lines.length && /^>\s?/.test(lines[i].trim())) {
          bq.push(lines[i].trim().replace(/^>\s?/, ''));
          i++;
        }
        out.push('<blockquote class="ai-bq">' + bq.map(renderInline).join('<br>') + '</blockquote>');
        continue;
      }

      // Unordered list
      if (/^\s*[-*•]\s+/.test(line)) {
        var ul = [];
        while (i < lines.length && /^\s*[-*•]\s+/.test(lines[i])) {
          ul.push('<li>' + renderInline(lines[i].replace(/^\s*[-*•]\s+/, '')) + '</li>');
          i++;
        }
        out.push('<ul>' + ul.join('') + '</ul>');
        continue;
      }

      // Ordered list
      if (/^\s*\d+[.、)]\s+/.test(line)) {
        var ol = [];
        while (i < lines.length && /^\s*\d+[.、)]\s+/.test(lines[i])) {
          ol.push('<li>' + renderInline(lines[i].replace(/^\s*\d+[.、)]\s+/, '')) + '</li>');
          i++;
        }
        out.push('<ol>' + ol.join('') + '</ol>');
        continue;
      }

      // Paragraph (accumulate contiguous plain lines)
      var para = [];
      var startI = i;
      while (
        i < lines.length &&
        lines[i].trim() &&
        !codeRe.test(lines[i].trim()) &&
        !/^(#{1,4})\s+/.test(lines[i].trim()) &&
        !/^\s*[-*•]\s+/.test(lines[i]) &&
        !/^\s*\d+[.、)]\s+/.test(lines[i]) &&
        !/^>\s?/.test(lines[i].trim()) &&
        !/^([-*_]){3,}$/.test(lines[i].trim()) &&
        lines[i].trim() !== '$$' &&
        lines[i].trim() !== '\\[' &&
        !(lines[i].trim().slice(0, 2) === '$$' && lines[i].trim().indexOf('$$', 2) === -1) &&
        !(lines[i].trim().slice(0, 2) === '\\[' && lines[i].trim().indexOf('\\]', 2) === -1) &&
        !(lines[i].indexOf('|') >= 0 && i + 1 < lines.length && isTableSep(lines[i + 1]))
      ) {
        para.push(lines[i]);
        i++;
      }
      if (para.length) {
        out.push('<p>' + para.map(renderInline).join('<br>') + '</p>');
      } else if (i === startI) {
        out.push('<p>' + renderInline(lines[i]) + '</p>');
        i++;
      }
    }

    return out.join('');
  }

  function renderAnswerHtml(content, reasoning, streaming) {
    var html = '';
    if (reasoning) {
      html += '<details class="ai-think"' + (streaming && !content ? ' open' : '') + '>' +
        '<summary>' + (streaming && !content ? '正在深度思考…' : '已深度思考（点击展开思路）') + '</summary>' +
        '<div class="ai-think-body">' + renderMd(reasoning) + '</div></details>';
    }
    if (content) {
      html += '<div class="ai-ans-body">' + renderMd(content) + '</div>';
    } else if (streaming && !reasoning) {
      html += '<span class="wait"><i></i>正在组织深度讲解…</span>';
    }
    return html;
  }

  /* ---------- streaming chat API ---------- */
  function streamChat(opts) {
    var cfg = loadConfig();
    var key = (opts && opts.key) || cfg.key;
    var model = (opts && opts.model) || cfg.model || DEFAULT_MODEL;
    var baseUrl = (opts && opts.baseUrl) || cfg.baseUrl || DEFAULT_BASE;
    if (!key) {
      var err = new Error('NO_KEY');
      if (opts && opts.onError) opts.onError(err);
      return { abort: function () {} };
    }

    var controller = typeof AbortController === 'function' ? new AbortController() : null;
    var reasoner = isReasoner(model);
    var maxTokens = (opts && opts.maxTokens) || (reasoner ? 8192 : 4096);
    var payload = {
      model: model,
      messages: opts.messages || [],
      max_tokens: maxTokens,
      stream: true
    };
    if (!reasoner) {
      payload.temperature = (opts && opts.temperature != null) ? opts.temperature : 0.35;
    }

    var content = '';
    var reasoning = '';
    var finishReason = '';
    var rafId = 0;
    var settled = false;
    var silentAbort = false;
    var sawDone = false;

    function flushUpdate() {
      rafId = 0;
      if (!settled && !silentAbort && opts && opts.onUpdate) {
        opts.onUpdate({ content: content, reasoning: reasoning });
      }
    }
    function scheduleUpdate() {
      if (!rafId && !settled && !silentAbort && opts && opts.onUpdate) {
        rafId = requestAnimationFrame(flushUpdate);
      }
    }
    function finishDone(reason) {
      if (settled || silentAbort) return;
      settled = true;
      if (rafId) { cancelAnimationFrame(rafId); rafId = 0; }
      if (opts && opts.onDone) {
        opts.onDone({ content: content.trim(), reasoning: reasoning.trim(), finishReason: reason });
      }
    }
    function finishError(err) {
      if (settled || silentAbort) return;
      settled = true;
      if (rafId) { cancelAnimationFrame(rafId); rafId = 0; }
      if (opts && opts.onError) opts.onError(err);
    }

    fetch(endpointUrl(baseUrl), {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer ' + key
      },
      body: JSON.stringify(payload),
      signal: controller ? controller.signal : undefined
    }).then(function (res) {
      if (!res.ok) {
        return res.text().then(function (body) {
          var detail = '';
          try { var j = JSON.parse(body); detail = (j.error && j.error.message) || ''; } catch (e) {}
          var e = new Error('HTTP_' + res.status);
          e.status = res.status;
          e.detail = detail || body.slice(0, 200);
          throw e;
        });
      }

      var ctype = (res.headers.get('content-type') || '').toLowerCase();
      if (!res.body || !res.body.getReader || ctype.indexOf('application/json') >= 0) {
        return res.json().then(function (j) {
          if (j && j.error) {
            var se = new Error(j.error.message || 'API_ERROR');
            se.detail = j.error.message || '';
            throw se;
          }
          var ch = j && j.choices && j.choices[0];
          var msg = ch && ch.message;
          content = (msg && msg.content) || '';
          reasoning = (msg && msg.reasoning_content) || '';
          finishReason = (ch && ch.finish_reason) || 'stop';
          finishDone(finishReason);
        });
      }

      var reader = res.body.getReader();
      var decoder = new TextDecoder('utf-8');
      var buf = '';

      function handleLine(line) {
        var trimmed = line.trim();
        if (!trimmed || trimmed.charAt(0) === ':') return;
        if (trimmed.indexOf('data:') !== 0) return;
        var data = trimmed.slice(5).trim();
        if (data === '[DONE]') {
          sawDone = true;
          try { reader.cancel(); } catch (e) {}
          finishDone(finishReason || 'stop');
          return;
        }
        var parsed;
        try { parsed = JSON.parse(data); } catch (e) { return; }
        if (parsed && parsed.error) {
          var se = new Error((parsed.error && parsed.error.message) || 'STREAM_ERROR');
          se.status = parsed.error.status || 500;
          se.detail = (parsed.error && parsed.error.message) || '流式输出中断';
          try { reader.cancel(); } catch (e) {}
          throw se;
        }
        var choice = parsed.choices && parsed.choices[0];
        if (!choice) return;
        if (choice.finish_reason) finishReason = choice.finish_reason;
        var delta = choice.delta || {};
        if (delta.reasoning_content) {
          reasoning += delta.reasoning_content;
          scheduleUpdate();
        }
        if (delta.content) {
          content += delta.content;
          scheduleUpdate();
        }
      }

      function pump() {
        return reader.read().then(function (chunk) {
          if (settled || silentAbort) return;
          if (chunk.done) {
            if (buf) buf.split('\n').forEach(handleLine);
            if (!settled) {
              var reason = finishReason || (sawDone ? 'stop' : 'interrupted');
              if (!sawDone && !finishReason && !content.trim()) {
                var eofErr = new Error('STREAM_EOF');
                eofErr.detail = '连接提前断开，未收到完整回复。';
                finishError(eofErr);
              } else {
                finishDone(reason);
              }
            }
            return;
          }
          buf += decoder.decode(chunk.value, { stream: true });
          var parts = buf.split('\n');
          buf = parts.pop() || '';
          for (var pi = 0; pi < parts.length; pi++) {
            handleLine(parts[pi]);
            if (settled || silentAbort) return;
          }
          return pump();
        });
      }
      return pump();
    }).catch(function (err) {
      if (silentAbort || settled) return;
      if (err && err.name === 'AbortError' && content.trim()) {
        finishDone('aborted');
        return;
      }
      finishError(err);
    });

    return {
      abort: function (silent) {
        if (silent) {
          silentAbort = true;
          settled = true;
          if (rafId) { cancelAnimationFrame(rafId); rafId = 0; }
        }
        if (controller) {
          try { controller.abort(); } catch (e) {}
        }
      }
    };
  }

  function testConnection(cfg) {
    var key = (cfg && cfg.key || '').trim();
    var model = (cfg && cfg.model || DEFAULT_MODEL).trim();
    var baseUrl = (cfg && cfg.baseUrl || DEFAULT_BASE).trim();
    if (!key) return Promise.reject(new Error('NO_KEY'));
    return fetch(endpointUrl(baseUrl), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key },
      body: JSON.stringify({ model: model, messages: [{ role: 'user', content: '回复 OK' }], max_tokens: 16 })
    }).then(function (res) {
      if (!res.ok) {
        return res.text().then(function (body) {
          var detail = '';
          try { var j = JSON.parse(body); detail = (j.error && j.error.message) || ''; } catch (e) {}
          var e = new Error('HTTP_' + res.status);
          e.status = res.status;
          e.detail = detail || body.slice(0, 160);
          throw e;
        });
      }
      return true;
    });
  }

  function nearBottom(el, threshold) {
    if (!el) return true;
    return (el.scrollHeight - el.scrollTop - el.clientHeight) <= (threshold || 80);
  }

  function copyText(text, btn) {
    if (!text) return;
    var done = function () {
      if (!btn) return;
      var old = btn.textContent;
      btn.textContent = '已复制';
      setTimeout(function () { btn.textContent = old; }, 1400);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(function () {});
    }
  }

  global.OrbitAICore = {
    DEFAULT_BASE: DEFAULT_BASE,
    DEFAULT_MODEL: DEFAULT_MODEL,
    esc: esc,
    loadConfig: loadConfig,
    saveConfig: saveConfig,
    loadCachedModels: loadCachedModels,
    fetchModels: fetchModels,
    buildModelOptionsHtml: buildModelOptionsHtml,
    endpointUrl: endpointUrl,
    isReasoner: isReasoner,
    friendlyError: friendlyError,
    renderMd: renderMd,
    renderAnswerHtml: renderAnswerHtml,
    streamChat: streamChat,
    testConnection: testConnection,
    nearBottom: nearBottom,
    copyText: copyText
  };
})(window);
