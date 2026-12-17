/* Lightweight zero-dependency TeX math renderer for Orbit.
 * Supports: \frac, \dfrac, \tfrac, \binom, \sqrt[n]{}, ^{}, _{}, primes ('),
 * \left...\right delimiters, \bar/\overline/\underline/\hat/\tilde/\vec/\dot,
 * \sum/\prod/\int/\iint/\oint with limits, \text/\mathrm/\mathbf/\mathbb/\mathcal,
 * matrices (bmatrix/pmatrix/vmatrix/Vmatrix/Bmatrix/matrix/cases/aligned/array),
 * full Greek alphabet & math/logic/set/arrow symbols, inline $...$ and display $$...$$.
 */
(function (global) {
  'use strict';

  var SYMBOLS = {
    // Lowercase Greek
    alpha: '\u03b1', beta: '\u03b2', gamma: '\u03b3', delta: '\u03b4',
    epsilon: '\u03b5', varepsilon: '\u03b5', zeta: '\u03b6', eta: '\u03b7',
    theta: '\u03b8', vartheta: '\u03d1', iota: '\u03b9', kappa: '\u03ba',
    lambda: '\u03bb', mu: '\u03bc', nu: '\u03bd', xi: '\u03be',
    pi: '\u03c0', varpi: '\u03d6', rho: '\u03c1', varrho: '\u03f1',
    sigma: '\u03c3', varsigma: '\u03c2', tau: '\u03c4', upsilon: '\u03c5',
    phi: '\u03c6', varphi: '\u03c6', chi: '\u03c7', psi: '\u03c8', omega: '\u03c9',
    // Uppercase Greek
    Gamma: '\u0393', Delta: '\u0394', Theta: '\u0398', Lambda: '\u039b',
    Xi: '\u039e', Pi: '\u03a0', Sigma: '\u03a3', Upsilon: '\u03a5',
    Phi: '\u03a6', Psi: '\u03a8', Omega: '\u03a9',
    // Operators & binary symbols
    cdot: '\u00b7', cdotp: '\u00b7', times: '\u00d7', div: '\u00f7',
    pm: '\u00b1', mp: '\u2213', minus: '\u2212', ast: '\u2217', star: '\u22c6',
    circ: '\u2218', deg: '\u00b0', degree: '\u00b0', bullet: '\u2022',
    oplus: '\u2295', otimes: '\u2297',
    // Relations
    le: '\u2264', leq: '\u2264', ge: '\u2265', geq: '\u2265',
    ne: '\u2260', neq: '\u2260', approx: '\u2248', sim: '\u223c',
    simeq: '\u2243', cong: '\u2245', equiv: '\u2261', propto: '\u221d',
    ll: '\u226a', gg: '\u226b', perp: '\u22a5', parallel: '\u2225', mid: '\u2223',
    // Set & logic
    in: '\u2208', notin: '\u2209', ni: '\u220b',
    subset: '\u2282', subseteq: '\u2286', supset: '\u2283', supseteq: '\u2287',
    cup: '\u222a', cap: '\u2229', setminus: '\u2216',
    emptyset: '\u2205', varnothing: '\u2205',
    forall: '\u2200', exists: '\u2203', neg: '\u00ac', lnot: '\u00ac',
    land: '\u2227', wedge: '\u2227', lor: '\u2228', vee: '\u2228',
    therefore: '\u2234', because: '\u2235',
    // Arrows
    to: '\u2192', rightarrow: '\u2192', longrightarrow: '\u27f6',
    leftarrow: '\u2190', gets: '\u2190', longleftarrow: '\u27f5',
    leftrightarrow: '\u2194', longleftrightarrow: '\u27f7',
    Rightarrow: '\u21d2', implies: '\u21d2', Longrightarrow: '\u27f9',
    nRightarrow: '\u21cf', Leftarrow: '\u21d0', Longleftarrow: '\u27f8',
    Leftrightarrow: '\u21d4', iff: '\u21d4', Longleftrightarrow: '\u27fa',
    mapsto: '\u21a6', uparrow: '\u2191', downarrow: '\u2193',
    // Calculus / misc
    infty: '\u221e', partial: '\u2202', nabla: '\u2207', prime: '\u2032',
    ell: '\u2113', hbar: '\u210f', Re: '\u211c', Im: '\u2111', aleph: '\u2135',
    angle: '\u2220', triangle: '\u25b3',
    // Dots & spacing
    dots: '\u2026', ldots: '\u2026', cdots: '\u22ef', vdots: '\u22ee', ddots: '\u22f1',
    quad: '\u2001', qquad: '\u2001\u2001', enspace: '\u2002', thinspace: '\u2009',
    // Brackets
    langle: '\u27e8', rangle: '\u27e9', lfloor: '\u230a', rfloor: '\u230b',
    lceil: '\u2308', rceil: '\u2309', lbrace: '{', rbrace: '}',
    vert: '|', Vert: '\u2016', lvert: '|', rvert: '|', lVert: '\u2016', rVert: '\u2016',
    lbrack: '[', rbrack: ']'
  };

  var OP_CMDS = {
    times: 1, div: 1, pm: 1, mp: 1, minus: 1, oplus: 1, otimes: 1,
    le: 1, leq: 1, ge: 1, geq: 1, ne: 1, neq: 1, approx: 1, sim: 1,
    simeq: 1, cong: 1, equiv: 1, propto: 1, ll: 1, gg: 1, perp: 1, parallel: 1, mid: 1,
    in: 1, notin: 1, ni: 1, subset: 1, subseteq: 1, supset: 1, supseteq: 1,
    cup: 1, cap: 1, setminus: 1, land: 1, wedge: 1, lor: 1, vee: 1,
    to: 1, rightarrow: 1, longrightarrow: 1, leftarrow: 1, gets: 1, longleftarrow: 1,
    leftrightarrow: 1, longleftrightarrow: 1, Rightarrow: 1, implies: 1, Longrightarrow: 1,
    nRightarrow: 1, Leftarrow: 1, Longleftarrow: 1, Leftrightarrow: 1, iff: 1, Longleftrightarrow: 1,
    mapsto: 1
  };

  var NARY_OPS = {
    sum: '\u2211',
    prod: '\u220f',
    int: '\u222b',
    iint: '\u222c',
    iiint: '\u222d',
    oint: '\u222e',
    bigcup: '\u22c3',
    bigcap: '\u22c2'
  };

  var UPRIGHT_FUNCS = {
    max: 1, min: 1, grad: 1, sin: 1, cos: 1, tan: 1, cot: 1, sec: 1, csc: 1,
    arcsin: 1, arccos: 1, arctan: 1, sinh: 1, cosh: 1, tanh: 1,
    log: 1, ln: 1, lg: 1, exp: 1, lim: 1, sup: 1, inf: 1,
    det: 1, dim: 1, ker: 1, arg: 1, deg: 1, Pr: 1, Cov: 1, Var: 1, Corr: 1, mod: 1
  };

  var BB_MAP = {
    R: '\u211d', N: '\u2115', Z: '\u2124', Q: '\u211a', C: '\u2102',
    E: '\ud835\udd3c', P: '\u2119', H: '\u210d', F: '\ud835\udd3d', I: '\ud835\udd40'
  };

  var IGNORE_CMDS = {
    displaystyle: 1, textstyle: 1, scriptstyle: 1, scriptscriptstyle: 1,
    limits: 1, nolimits: 1, allowbreak: 1, cr: 1
  };

  var SIZE_MODS = {
    big: 1, Big: 1, bigg: 1, Bigg: 1,
    bigl: 1, bigr: 1, Bigl: 1, Bigr: 1,
    biggl: 1, biggr: 1, Biggl: 1, Biggr: 1,
    bigm: 1, Bigm: 1, biggm: 1, Biggm: 1
  };

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function findMatchingEnd(src, startIdx, env) {
    var beginTag = '\\begin{' + env + '}';
    var endTag = '\\end{' + env + '}';
    var depth = 1;
    var pos = startIdx;
    while (pos < src.length && depth > 0) {
      var nb = src.indexOf(beginTag, pos);
      var ne = src.indexOf(endTag, pos);
      if (ne < 0) return -1;
      if (nb >= 0 && nb < ne) {
        depth++;
        pos = nb + beginTag.length;
      } else {
        depth--;
        if (depth === 0) return ne;
        pos = ne + endTag.length;
      }
    }
    return -1;
  }

  function splitTopLevel(str, delimRe) {
    var parts = [];
    var depth = 0;
    var envDepth = 0;
    var last = 0;
    var i = 0;
    while (i < str.length) {
      if (str[i] === '\\') {
        if (str.slice(i, i + 6) === '\\begin') { envDepth++; i += 6; continue; }
        if (str.slice(i, i + 4) === '\\end') { if (envDepth > 0) envDepth--; i += 4; continue; }
        if (depth === 0 && envDepth === 0 && delimRe === 'row' && str[i + 1] === '\\') {
          parts.push(str.slice(last, i));
          i += 2;
          // skip optional [4pt] row spacing
          var m = str.slice(i).match(/^\s*\[[^\]]*\]/);
          if (m) i += m[0].length;
          last = i;
          continue;
        }
        i += 2;
        continue;
      }
      if (str[i] === '{') depth++;
      else if (str[i] === '}' && depth > 0) depth--;
      else if (depth === 0 && envDepth === 0 && delimRe === 'col' && str[i] === '&') {
        parts.push(str.slice(last, i));
        last = i + 1;
      }
      i++;
    }
    parts.push(str.slice(last));
    return parts;
  }

  var MAX_DEPTH = 48;

  function parseTex(src, initDepth) {
    var i = 0;
    var n = src.length;
    var depth = initDepth || 0;

    function skipWs() {
      while (i < n && /\s/.test(src[i])) i++;
    }

    function readBracedRaw() {
      skipWs();
      if (i >= n || src[i] !== '{') return '';
      i++;
      var depth = 1, start = i;
      while (i < n && depth > 0) {
        if (src[i] === '\\' && i + 1 < n) { i += 2; continue; }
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

    function readOptionalBracket() {
      skipWs();
      if (i >= n || src[i] !== '[') return null;
      i++;
      var depth = 1, start = i;
      while (i < n && depth > 0) {
        if (src[i] === '[') depth++;
        else if (src[i] === ']') {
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

    function readDelimiter() {
      skipWs();
      if (i >= n) return '';
      var ch = src[i];
      if (ch === '\\') {
        i++;
        if (i < n && '{}|'.indexOf(src[i]) >= 0) {
          var s = src[i++];
          return s === '|' ? '\u2016' : s;
        }
        var m = src.slice(i).match(/^[A-Za-z]+/);
        var c = m ? m[0] : '';
        i += c.length;
        return SYMBOLS[c] || c;
      }
      i++;
      return ch === '.' ? '' : ch;
    }

    function parseGroupOrSingle() {
      skipWs();
      if (i < n && src[i] === '{') {
        if (depth >= MAX_DEPTH) return esc(readBracedRaw());
        i++;
        depth++;
        var gOut = parseSeq('}');
        depth--;
        return gOut;
      }
      return parseAtom(true).html;
    }

    function renderTextRaw(raw) {
      return esc(raw.replace(/\\([%_$&#{}])/g, '$1'));
    }

    function parseAtom(expectAtom) {
      skipWs();
      if (i >= n) return { html: '', nextExpect: expectAtom };
      var ch = src[i];

      if (ch === '{') {
        // Special case: {,} decimal/thousands separator without extra space
        if (src.slice(i, i + 3) === '{,}') {
          i += 3;
          return { html: ',', nextExpect: false };
        }
        if (depth >= MAX_DEPTH) {
          return { html: esc(readBracedRaw()), nextExpect: false };
        }
        i++;
        depth++;
        var bOut = parseSeq('}');
        depth--;
        return { html: bOut, nextExpect: false };
      }

      if (ch === '\\') {
        i++;
        if (i >= n) return { html: '', nextExpect: expectAtom };
        var nextCh = src[i];
        if (nextCh === '\\') {
          i++;
          return { html: '<br>', nextExpect: true };
        }
        if (' ,;:!|{}%_$&#'.indexOf(nextCh) >= 0) {
          i++;
          if (nextCh === '!') return { html: '', nextExpect: expectAtom };
          if (' ,;:'.indexOf(nextCh) >= 0) return { html: '<span class="m-sp"></span>', nextExpect: expectAtom };
          if (nextCh === '|') return { html: '\u2016', nextExpect: false };
          return { html: esc(nextCh), nextExpect: nextCh === '{' };
        }
        var m = src.slice(i).match(/^[A-Za-z]+/);
        var cmd = m ? m[0] : '';
        i += cmd.length;

        if (!cmd) return { html: '', nextExpect: expectAtom };
        if (IGNORE_CMDS[cmd]) return { html: '', nextExpect: expectAtom };
        if (cmd === 'phantom' || cmd === 'hspace' || cmd === 'vspace') {
          readBracedRaw();
          return { html: '<span class="m-sp"></span>', nextExpect: expectAtom };
        }
        if (SIZE_MODS[cmd]) {
          var sd = readDelimiter();
          return { html: sd ? '<span class="m-bigdelim">' + esc(sd) + '</span>' : '', nextExpect: '([{\u27e8'.indexOf(sd) >= 0 };
        }

        if (cmd === 'left') {
          var ldelim = readDelimiter();
          depth++;
          var body = parseSeq('\\right');
          depth--;
          var rdelim = '';
          if (src.slice(i, i + 6) === '\\right' && !/[A-Za-z]/.test(src[i + 6] || '')) {
            i += 6;
            rdelim = readDelimiter();
          }
          var out = '<span class="m-delim">' +
            (ldelim ? '<span class="m-delim-ch">' + esc(ldelim) + '</span>' : '') +
            '<span class="m-delim-body">' + body + '</span>' +
            (rdelim ? '<span class="m-delim-ch">' + esc(rdelim) + '</span>' : '') +
            '</span>';
          return { html: out, nextExpect: false };
        }

        if (cmd === 'begin') {
          var env = readBracedRaw();
          var endIdx = findMatchingEnd(src, i, env);
          if (endIdx >= 0) {
            var inner = src.slice(i, endIdx);
            i = endIdx + ('\\end{' + env + '}').length;
            if (env === 'array') {
              // strip balanced leading column alignment spec like {r@{=}l}
              var trimmedA = inner.replace(/^\s+/, '');
              if (trimmedA[0] === '{') {
                var aDepth = 1, aPos = 1;
                while (aPos < trimmedA.length && aDepth > 0) {
                  if (trimmedA[aPos] === '\\' && aPos + 1 < trimmedA.length) { aPos += 2; continue; }
                  if (trimmedA[aPos] === '{') aDepth++;
                  else if (trimmedA[aPos] === '}') aDepth--;
                  aPos++;
                }
                inner = trimmedA.slice(aPos);
              }
            }
            if (env === 'bmatrix' || env === 'pmatrix' || env === 'vmatrix' || env === 'Vmatrix' ||
                env === 'Bmatrix' || env === 'matrix' || env === 'smallmatrix' ||
                env === 'cases' || env === 'array' || env === 'aligned' || env === 'align' ||
                env === 'align*' || env === 'gather' || env === 'gather*') {
              var rows = splitTopLevel(inner.trim(), 'row')
                .map(function (r) { return r.trim(); })
                .filter(Boolean);
              var cols = 1;
              var parsedRows = rows.map(function (r) {
                var cells = splitTopLevel(r, 'col').map(function (c) { return parseTex(c.trim(), depth + 1); });
                if (cells.length > cols) cols = cells.length;
                return cells;
              });
              var clsMap = {
                bmatrix: 'm-mat m-mat-b',
                pmatrix: 'm-mat m-mat-p',
                vmatrix: 'm-mat m-mat-v',
                Vmatrix: 'm-mat m-mat-V',
                Bmatrix: 'm-mat m-mat-B',
                cases: 'm-mat m-mat-cases',
                matrix: 'm-mat m-mat-plain',
                smallmatrix: 'm-mat m-mat-plain',
                array: 'm-mat m-mat-plain',
                aligned: 'm-mat m-mat-align',
                align: 'm-mat m-mat-align',
                'align*': 'm-mat m-mat-align',
                gather: 'm-mat m-mat-plain',
                'gather*': 'm-mat m-mat-plain'
              };
              var cls = clsMap[env] || 'm-mat m-mat-b';
              var html = '<span class="' + cls + '"><span class="m-mat-grid" style="grid-template-columns:repeat(' + cols + ',auto)">';
              parsedRows.forEach(function (r) {
                for (var c = 0; c < cols; c++) {
                  html += '<span class="m-mat-cell">' + (r[c] || '') + '</span>';
                }
              });
              return { html: html + '</span></span>', nextExpect: false };
            }
            return { html: parseTex(inner), nextExpect: false };
          }
          return { html: '', nextExpect: expectAtom };
        }

        if (cmd === 'frac' || cmd === 'dfrac' || cmd === 'tfrac') {
          var num = parseGroupOrSingle();
          var den = parseGroupOrSingle();
          return {
            html: '<span class="m-frac"><span class="m-num">' + num + '</span><span class="m-den">' + den + '</span></span>',
            nextExpect: false
          };
        }

        if (cmd === 'binom' || cmd === 'dbinom' || cmd === 'tbinom') {
          var bnum = parseGroupOrSingle();
          var bden = parseGroupOrSingle();
          return {
            html: '<span class="m-mat m-mat-p m-binom"><span class="m-binom-col"><span class="m-binom-top">' + bnum + '</span><span class="m-binom-bot">' + bden + '</span></span></span>',
            nextExpect: false
          };
        }

        if (cmd === 'sqrt') {
          var deg = readOptionalBracket();
          var sbody = parseGroupOrSingle();
          var degHtml = deg ? '<sup class="m-root-deg">' + parseTex(deg) + '</sup>' : '';
          return {
            html: '<span class="m-sqrt">' + degHtml + '<span class="m-rad" aria-hidden="true">\u221a</span><span class="m-sqrt-bar">' + sbody + '</span></span>',
            nextExpect: false
          };
        }

        if (cmd === 'bar' || cmd === 'overline') {
          return { html: '<span class="m-bar">' + parseGroupOrSingle() + '</span>', nextExpect: false };
        }
        if (cmd === 'underline') {
          return { html: '<span class="m-uline">' + parseGroupOrSingle() + '</span>', nextExpect: false };
        }
        if (cmd === 'hat' || cmd === 'widehat') {
          return { html: '<span class="m-acc"><span class="m-acc-mark">\u02c6</span><span class="m-acc-base">' + parseGroupOrSingle() + '</span></span>', nextExpect: false };
        }
        if (cmd === 'tilde' || cmd === 'widetilde') {
          return { html: '<span class="m-acc"><span class="m-acc-mark">\u02dc</span><span class="m-acc-base">' + parseGroupOrSingle() + '</span></span>', nextExpect: false };
        }
        if (cmd === 'vec') {
          return { html: '<span class="m-acc"><span class="m-acc-mark m-acc-vec">\u2192</span><span class="m-acc-base">' + parseGroupOrSingle() + '</span></span>', nextExpect: false };
        }
        if (cmd === 'dot' || cmd === 'ddot') {
          var mk = cmd === 'ddot' ? '\u00a8' : '\u02d9';
          return { html: '<span class="m-acc"><span class="m-acc-mark">' + mk + '</span><span class="m-acc-base">' + parseGroupOrSingle() + '</span></span>', nextExpect: false };
        }

        if (cmd === 'text' || cmd === 'textrm' || cmd === 'mbox') {
          return { html: '<span class="m-up">' + renderTextRaw(readBracedRaw()) + '</span>', nextExpect: false };
        }
        if (cmd === 'mathrm' || cmd === 'rm' || cmd === 'operatorname') {
          return { html: '<span class="m-up">' + renderTextRaw(readBracedRaw()) + '</span>', nextExpect: false };
        }
        if (cmd === 'mathbf' || cmd === 'bf' || cmd === 'boldsymbol' || cmd === 'bm') {
          var rawBf = readBracedRaw();
          var innerBf = /[\\_^'{]/.test(rawBf) ? parseTex(rawBf, depth + 1) : esc(rawBf);
          var bfCls = (cmd === 'boldsymbol' || cmd === 'bm') ? 'm-bf m-bi' : 'm-bf';
          return { html: '<span class="' + bfCls + '">' + innerBf + '</span>', nextExpect: false };
        }
        if (cmd === 'mathit') {
          var rawIt = readBracedRaw();
          var innerIt = /[\\_^'{]/.test(rawIt) ? parseTex(rawIt, depth + 1) : esc(rawIt);
          return { html: '<var class="m-var">' + innerIt + '</var>', nextExpect: false };
        }
        if (cmd === 'mathbb') {
          var rawBb = readBracedRaw();
          var mapped = rawBb.split('').map(function (c) { return BB_MAP[c] || c; }).join('');
          return { html: '<span class="m-sym">' + esc(mapped) + '</span>', nextExpect: false };
        }
        if (cmd === 'mathcal' || cmd === 'mathscr') {
          var rawCal = readBracedRaw();
          var innerCal = /[\\_^'{]/.test(rawCal) ? parseTex(rawCal, depth + 1) : esc(rawCal);
          return { html: '<span class="m-cal">' + innerCal + '</span>', nextExpect: false };
        }

        if (NARY_OPS[cmd]) {
          return {
            html: '<span class="m-nary-op">' + NARY_OPS[cmd] + '</span>',
            isNary: true,
            nextExpect: true
          };
        }

        if (SYMBOLS[cmd]) {
          if (cmd === 'cdot' || cmd === 'cdotp') return { html: '<span class="m-cdot">\u00b7</span>', nextExpect: true };
          if (cmd === 'quad' || cmd === 'qquad' || cmd === 'enspace' || cmd === 'thinspace') {
            return { html: '<span class="m-quad">' + SYMBOLS[cmd] + '</span>', nextExpect: expectAtom };
          }
          if (OP_CMDS[cmd]) return { html: '<span class="m-op">' + SYMBOLS[cmd] + '</span>', nextExpect: true };
          return { html: '<span class="m-sym">' + SYMBOLS[cmd] + '</span>', nextExpect: false };
        }

        if (cmd === 'bmod') {
          return { html: '<span class="m-op m-fn">mod</span>', nextExpect: true };
        }
        if (cmd === 'pmod') {
          return { html: '<span class="m-quad">\u2002</span>(<span class="m-fn">mod</span> ' + parseGroupOrSingle() + ')', nextExpect: false };
        }
        if (UPRIGHT_FUNCS[cmd]) {
          return { html: '<span class="m-fn">' + cmd + '</span>', nextExpect: true };
        }

        return { html: '<span class="m-up">' + esc(cmd) + '</span>', nextExpect: false };
      }

      i++;
      if (/[A-Za-z]/.test(ch)) {
        return { html: '<var class="m-var">' + ch + '</var>', nextExpect: false };
      }
      if (ch === '\'') {
        return { html: '\u2032', nextExpect: false };
      }
      if (ch === '-') {
        return {
          html: expectAtom ? '<span class="m-unary">\u2212</span>' : '<span class="m-op">\u2212</span>',
          nextExpect: true
        };
      }
      if (ch === '+') {
        return {
          html: expectAtom ? '<span class="m-unary">+</span>' : '<span class="m-op">+</span>',
          nextExpect: true
        };
      }
      if ('=<>~'.indexOf(ch) >= 0) {
        var disp = ch === '~' ? '\u223c' : esc(ch);
        return { html: '<span class="m-op">' + disp + '</span>', nextExpect: true };
      }
      if (ch === ',') return { html: ',<span class="m-sp"></span>', nextExpect: true };
      if (ch === ';' || ch === ':') return { html: esc(ch) + '<span class="m-sp"></span>', nextExpect: true };
      if (ch === '(' || ch === '[') return { html: esc(ch), nextExpect: true };
      if (ch === '|' || ch === '\u2223') return { html: '|', nextExpect: expectAtom };
      return { html: esc(ch), nextExpect: false };
    }

    function parseSeq(stopToken) {
      if (depth >= MAX_DEPTH) {
        var rem = src.slice(i);
        i = n;
        return esc(rem);
      }
      var out = '';
      var expectAtom = true;
      while (i < n) {
        if (stopToken === '\\right' && src.slice(i, i + 6) === '\\right' && !/[A-Za-z]/.test(src[i + 6] || '')) {
          break;
        }
        var ch = src[i];
        if (stopToken && stopToken.length === 1 && ch === stopToken) {
          i++;
          break;
        }
        if (/\s/.test(ch)) {
          i++;
          continue;
        }
        var res = parseAtom(expectAtom);
        var atom = res.html;
        expectAtom = res.nextExpect;

        // Consume optional \limits / \nolimits and any primes / _ / ^ modifiers
        var sub = null, sup = null;
        while (i < n) {
          skipWs();
          if (src.slice(i, i + 7) === '\\limits' && !/[A-Za-z]/.test(src[i + 7] || '')) {
            i += 7;
            continue;
          }
          if (src.slice(i, i + 9) === '\\nolimits' && !/[A-Za-z]/.test(src[i + 9] || '')) {
            i += 9;
            continue;
          }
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

        if (res.isNary) {
          if (sub !== null && sup !== null) {
            atom = '<span class="m-nary">' + atom + '<span class="m-subsup"><sup>' + sup + '</sup><sub>' + sub + '</sub></span></span>';
          } else if (sub !== null) {
            atom = '<span class="m-nary">' + atom + '<sub class="m-sub">' + sub + '</sub></span>';
          } else if (sup !== null) {
            atom = '<span class="m-nary">' + atom + '<sup class="m-sup">' + sup + '</sup></span>';
          }
        } else {
          if (sub !== null && sup !== null) {
            atom += '<span class="m-subsup"><sup>' + sup + '</sup><sub>' + sub + '</sub></span>';
          } else if (sub !== null) {
            atom += '<sub class="m-sub">' + sub + '</sub>';
          } else if (sup !== null) {
            atom += '<sup class="m-sup">' + sup + '</sup>';
          }
        }
        out += atom;
      }
      return out;
    }

    return parseSeq(null);
  }

  function renderTex(tex, display) {
    return '<span class="m-eq' + (display ? ' m-display' : '') + '">' + parseTex(String(tex == null ? '' : tex).trim()) + '</span>';
  }

  function splitMathSpans(s) {
    // Split string into [{math, display, text}, ...] respecting escaped \$
    var out = [];
    var n = s.length;
    var i = 0;
    var plainStart = 0;
    function flushPlain(end) {
      if (end > plainStart) out.push({ math: false, display: false, text: s.slice(plainStart, end) });
    }
    while (i < n) {
      if (s[i] === '$' && (i === 0 || s[i - 1] !== '\\')) {
        var isDisplay = (i + 1 < n && s[i + 1] === '$');
        var openLen = isDisplay ? 2 : 1;
        var j = i + openLen;
        var found = -1;
        while (j < n) {
          if (s[j] === '\\' && j + 1 < n) { j += 2; continue; }
          if (!isDisplay && s[j] === '\n') break;
          if (isDisplay) {
            if (s[j] === '$' && j + 1 < n && s[j + 1] === '$') { found = j; break; }
          } else {
            if (s[j] === '$') { found = j; break; }
          }
          j++;
        }
        if (found > i + openLen) {
          flushPlain(i);
          out.push({ math: true, display: isDisplay, text: s.slice(i + openLen, found) });
          i = found + openLen;
          plainStart = i;
          continue;
        }
      }
      i++;
    }
    flushPlain(n);
    return out;
  }

  function formatMathOnly(text) {
    var s = String(text == null ? '' : text);
    if (s.indexOf('$') === -1) return esc(s);
    return splitMathSpans(s).map(function (seg) {
      return seg.math ? renderTex(seg.text, seg.display) : esc(seg.text);
    }).join('');
  }

  function formatInline(text) {
    var s = String(text == null ? '' : text);
    if (s.indexOf('$') === -1 && s.indexOf('**') === -1) return esc(s);
    // Split **...** first so bold wrapping inline $...$ works cleanly
    var chunks = s.split(/(\*\*(?:(?!\*\*).)+?\*\*)/g);
    var out = '';
    for (var c = 0; c < chunks.length; c++) {
      var chunk = chunks[c];
      if (!chunk) continue;
      if (chunk.slice(0, 2) === '**' && chunk.slice(-2) === '**' && chunk.length > 4) {
        out += '<strong>' + formatMathOnly(chunk.slice(2, -2)) + '</strong>';
      } else {
        out += formatMathOnly(chunk);
      }
    }
    return out;
  }

  function toPlain(text) {
    var s = String(text == null ? '' : text);
    if (s.indexOf('$') === -1) return s;
    return splitMathSpans(s).map(function (seg) {
      if (!seg.math) return seg.text;
      return renderTex(seg.text, false)
        .replace(/<[^>]+>/g, '')
        .replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"');
    }).join('');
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
    formatMathOnly: formatMathOnly,
    formatBlock: formatBlock,
    toPlain: toPlain,
    splitMathSpans: splitMathSpans
  };
})(window);
