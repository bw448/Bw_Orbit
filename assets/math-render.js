/* Lightweight zero-dependency TeX-subset math renderer for Orbit.
 * Supports: \frac{}{}, \sqrt{}, ^{}, _{}, \text{}, \mathbf{}, Greek & math symbols,
 * inline $...$ and display $$...$$.
 */
(function (global) {
  'use strict';

  var SYMBOLS = {
    lambda: '\u03bb',
    sigma: '\u03c3',
    Sigma: '\u03a3',
    alpha: '\u03b1',
    gamma: '\u03b3',
    varepsilon: '\u03b5',
    epsilon: '\u03b5',
    pi: '\u03c0',
    mu: '\u03bc',
    nabla: '\u2207',
    Delta: '\u0394',
    delta: '\u03b4',
    theta: '\u03b8',
    varphi: '\u03c6',
    phi: '\u03c6',
    rho: '\u03c1',
    tau: '\u03c4',
    circ: '\u00b0',
    cdot: '\u00b7',
    times: '\u00d7',
    approx: '\u2248',
    to: '\u2192',
    le: '\u2264',
    ge: '\u2265',
    pm: '\u00b1',
    div: '\u00f7',
    minus: '\u2212',
    infty: '\u221e',
    Rightarrow: '\u21d2',
    therefore: '\u2234',
    quad: '\u2001'
  };

  var UPRIGHT_FUNCS = {
    max: 1, min: 1, grad: 1, sin: 1, cos: 1, tan: 1, log: 1, ln: 1, exp: 1
  };

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function parseTex(src) {
    var i = 0;
    var n = src.length;

    function skipWs() {
      while (i < n && /\s/.test(src[i])) i++;
    }

    function readBracedRaw() {
      skipWs();
      if (i >= n || src[i] !== '{') return '';
      i++;
      var depth = 1, start = i;
      while (i < n && depth > 0) {
        if (src[i] === '{') depth++;
        else if (src[i] === '}') {
          depth--;
          if (depth === 0) {
            var out = src.slice(start, i);
            i++;
            return out;
          }
        }
        i++;
      }
      return src.slice(start);
    }

    function parseGroupOrSingle() {
      skipWs();
      if (i < n && src[i] === '{') {
        i++;
        return parseSeq('}');
      }
      return parseAtom();
    }

    function parseAtom() {
      skipWs();
      if (i >= n) return '';
      var ch = src[i];
      if (ch === '{') {
        i++;
        return parseSeq('}');
      }
      if (ch === '\\') {
        i++;
        if (i < n && ' ,;:!|{}'.indexOf(src[i]) >= 0) {
          var sym = src[i++];
          if (' ,;:'.indexOf(sym) >= 0) return '<span class="m-sp"></span>';
          return esc(sym);
        }
        var m = src.slice(i).match(/^[A-Za-z]+/);
        var cmd = m ? m[0] : '';
        i += cmd.length;
        if (cmd === 'begin') {
          var env = readBracedRaw();
          var endTag = '\\end{' + env + '}';
          var endIdx = src.indexOf(endTag, i);
          if (endIdx >= 0) {
            var inner = src.slice(i, endIdx);
            i = endIdx + endTag.length;
            if (env === 'bmatrix' || env === 'pmatrix' || env === 'matrix') {
              var rows = inner.split(/\\\\/).map(function (r) { return r.trim(); }).filter(Boolean);
              var cols = 1;
              var parsedRows = rows.map(function (r) {
                var cells = r.split('&').map(function (c) { return parseTex(c.trim()); });
                if (cells.length > cols) cols = cells.length;
                return cells;
              });
              var html = '<span class="m-mat"><span class="m-mat-grid" style="grid-template-columns:repeat(' + cols + ',auto)">';
              parsedRows.forEach(function (r) {
                for (var c = 0; c < cols; c++) {
                  html += '<span class="m-mat-cell">' + (r[c] || '') + '</span>';
                }
              });
              return html + '</span></span>';
            }
            return parseTex(inner);
          }
        }
        if (cmd === 'frac') {
          var num = parseGroupOrSingle();
          var den = parseGroupOrSingle();
          return '<span class="m-frac"><span class="m-num">' + num + '</span><span class="m-den">' + den + '</span></span>';
        }
        if (cmd === 'sqrt') {
          var body = parseGroupOrSingle();
          return '<span class="m-sqrt"><span class="m-rad" aria-hidden="true">\u221a</span><span class="m-sqrt-bar">' + body + '</span></span>';
        }
        if (cmd === 'text' || cmd === 'mathrm' || cmd === 'rm') {
          return '<span class="m-up">' + esc(readBracedRaw()) + '</span>';
        }
        if (cmd === 'mathbf' || cmd === 'bf') {
          return '<span class="m-bf">' + esc(readBracedRaw()) + '</span>';
        }
        if (SYMBOLS[cmd]) {
          var isOp = (cmd === 'times' || cmd === 'approx' || cmd === 'to' || cmd === 'le' || cmd === 'ge' || cmd === 'pm' || cmd === 'div' || cmd === 'minus');
          if (cmd === 'cdot') return '<span class="m-cdot">\u00b7</span>';
          if (isOp) return '<span class="m-op">' + SYMBOLS[cmd] + '</span>';
          return '<span class="m-sym">' + SYMBOLS[cmd] + '</span>';
        }
        if (UPRIGHT_FUNCS[cmd]) {
          return '<span class="m-up">' + cmd + '</span>';
        }
        return '<span class="m-up">' + esc(cmd) + '</span>';
      }
      i++;
      if (/[A-Za-z]/.test(ch)) {
        return '<var class="m-var">' + ch + '</var>';
      }
      if (ch === '-') return '<span class="m-op">\u2212</span>';
      if ('+=<>'.indexOf(ch) >= 0) return '<span class="m-op">' + esc(ch) + '</span>';
      if (ch === ',') return ',<span class="m-sp"></span>';
      return esc(ch);
    }

    function parseSeq(stopChar) {
      var out = '';
      while (i < n) {
        var ch = src[i];
        if (stopChar && ch === stopChar) {
          i++;
          break;
        }
        if (/\s/.test(ch)) {
          i++;
          continue;
        }
        var atom = parseAtom();
        var sub = null, sup = null;
        while (i < n) {
          if (src[i] === '_' && sub === null) {
            i++;
            sub = parseGroupOrSingle();
          } else if (src[i] === '^' && sup === null) {
            i++;
            sup = parseGroupOrSingle();
          } else {
            break;
          }
        }
        if (sub !== null && sup !== null) {
          atom += '<span class="m-subsup"><sup>' + sup + '</sup><sub>' + sub + '</sub></span>';
        } else if (sub !== null) {
          atom += '<sub class="m-sub">' + sub + '</sub>';
        } else if (sup !== null) {
          atom += '<sup class="m-sup">' + sup + '</sup>';
        }
        out += atom;
      }
      return out;
    }

    return parseSeq(null);
  }

  function renderTex(tex, display) {
    return '<span class="m-eq' + (display ? ' m-display' : '') + '">' + parseTex(tex) + '</span>';
  }

  function formatInline(text) {
    var s = String(text == null ? '' : text);
    if (s.indexOf('$') === -1 && s.indexOf('**') === -1) return esc(s);
    var parts = s.split(/(\$\$[^$]+?\$\$|\$[^$\n]+?\$)/g);
    var out = '';
    for (var k = 0; k < parts.length; k++) {
      var part = parts[k];
      if (!part) continue;
      if (part.slice(0, 2) === '$$' && part.slice(-2) === '$$' && part.length > 4) {
        out += renderTex(part.slice(2, -2), true);
      } else if (part[0] === '$' && part[part.length - 1] === '$' && part.length > 2) {
        out += renderTex(part.slice(1, -1), false);
      } else {
        out += esc(part).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
      }
    }
    return out;
  }

  function formatBlock(text) {
    var lines = String(text == null ? '' : text).replace(/\r\n/g, '\n').split('\n');
    return lines.map(function (line) {
      var trimmed = line.trim();
      var isDisplay = trimmed.slice(0, 2) === '$$' && trimmed.slice(-2) === '$$' && trimmed.length > 4 && trimmed.indexOf('$$', 2) === trimmed.length - 2;
      return '<div class="hw-math-line' + (isDisplay ? ' is-display' : '') + '">' + formatInline(line) + '</div>';
    }).join('');
  }

  global.OrbitMath = {
    renderTex: renderTex,
    format: formatInline,
    formatBlock: formatBlock
  };
})(window);
