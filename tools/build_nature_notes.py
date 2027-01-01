# -*- coding: utf-8 -*-
"""Build src/nature-notes.html from src/nature_notes.md.

Uses mistune when installed, or falls back to a built-in standards-compliant
Markdown renderer supporting headings, blockquotes, lists, tables, inline code,
bold/italic, and responsive figure images (![caption](src)).
"""
import html as _html
import os
import re

try:
    import mistune
except ImportError:
    mistune = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(ROOT, "src", "nature_notes.md")
OUT = os.path.join(ROOT, "src", "nature-notes.html")

SHELL = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#f5f5f7">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="assets/icon-192.png">
<title>自然地理学 · 极简清爽高分版 / Orbit</title>
<meta name="description" content="自然地理学极简清爽高分版：前置 11 道核心重点考场精讲，覆盖全 8 章考点与 21 张高清晰矢量示意图。">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='3' fill='%230071e3'/%3E%3Cellipse cx='16' cy='16' rx='14' ry='6' fill='none' stroke='%231d1d1f' stroke-width='1.2'/%3E%3C/svg%3E">
<link rel="stylesheet" href="assets/apple.css?v=4">
<link rel="stylesheet" href="assets/nature-notes.css?v=2">
</head>
<body>

<header class="global-nav">
  <div class="gn-inner">
    <a class="gn-brand" href="index.html" aria-label="Orbit 自然地理学">
      <svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="2.6" fill="currentColor"/><ellipse cx="16" cy="16" rx="13.5" ry="5.2" fill="none" stroke="currentColor" stroke-width="1.1" transform="rotate(-24 16 16)"/><ellipse cx="16" cy="16" rx="13.5" ry="5.2" fill="none" stroke="currentColor" stroke-width="1.1" opacity=".45" transform="rotate(34 16 16)"/></svg>
      Orbit
    </a>
    <nav class="gn-links" aria-label="学期模块">
      <a href="semesters.html">学习内容</a>
      <a class="active" href="sem2-1.html">大二上</a>
      <a href="sem2-2.html">大二下</a>
      <a href="sem3-1.html">大三上</a>
      <a href="sem3-2.html">大三下</a>
      <a href="ebook.html">电子书</a>
      <a href="competitions.html">竞赛</a>
      <a href="bw-talk.html">BW有话说</a>
    </nav>
    <div class="gn-right"><span>自然地理 · 清爽高分版</span></div>
  </div>
</header>

<main class="nn-page">
  <section class="nn-hero">
    <div class="nn-shell">
      <div class="nn-eyebrow">NAT · 201 / CLEAN HIGH-SCORE EDITION · v3.0</div>
      <h1>核心重点直出，<br>极简清爽高分版。</h1>
      <p class="nn-lede">全覆盖绪论、地球圈层与表层及第三至八章全部核心考点，前置 11 道【核心重点】考场得分精讲，配 21 张高清晰矢量图，零冗余废话，一页读透。</p>
      <div class="nn-actions">
        <a class="btn-primary" href="#nn-start">开始阅读</a>
        <button class="btn-secondary" type="button" onclick="window.print()">打印 / 存为 PDF</button>
        <a class="nn-back" href="nature-geo.html">返回自然地理 <span>↗</span></a>
      </div>
      <div class="nn-meta"><span><b>11</b> 道核心重点精讲</span><span><b>8</b> 大知识模块</span><span><b>21</b> 张矢量示意图</span><span><b>v3.0</b> 2027-01</span></div>
    </div>
  </section>

  <nav class="nn-toc" aria-label="目录">
    <div class="nn-shell">
      <div class="nn-toc-title">CONTENTS / 目录</div>
      <div class="nn-toc-list" id="nnToc"></div>
    </div>
  </nav>

  <article class="nn-doc" id="nn-start">
    <div class="nn-shell">
__CONTENT__
    </div>
  </article>

  <footer class="site-foot nn-foot">
    <div class="foot-inner">
      <span>Orbit · 大二上 · 自然地理学<br>极简清爽高分版 · v3.0 · 2027-01</span>
      <div class="foot-links"><a href="index.html">首页</a><a href="sem2-1.html">大二上</a><a href="nature-geo.html">自然地理</a><a href="ebook.html">电子书</a><a href="https://github.com/bw448/Bw_Orbit">GitHub</a></div>
    </div>
  </footer>
</main>

<script src="assets/math-render.js?v=3"></script>
<script src="assets/nature-notes.js?v=2"></script>
<script src="assets/pwa.js" defer></script>
</body>
</html>
"""


def _render_inline(text):
    """Render inline markdown (code, bold, italic, links) with HTML escaping."""
    tokens = []

    def _stash(html_frag):
        key = "\x00TOK%d\x00" % len(tokens)
        tokens.append(html_frag)
        return key

    # Inline code first so contents are protected
    def _code_sub(m):
        return _stash("<code>%s</code>" % _html.escape(m.group(1)))

    s = re.sub(r"`([^`]+)`", _code_sub, text)
    # Protect LaTeX math $...$ from emphasis mangling
    def _math_sub(m):
        return _stash(_html.escape(m.group(0)))

    s = re.sub(r"\$\$[^$]+\$\$|\$[^$\n]+\$", _math_sub, s)
    s = _html.escape(s)
    # Bold **...**
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    # Italic *...* (not adjacent to spaces)
    s = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", s)
    # Restore stashed tokens
    for i, frag in enumerate(tokens):
        s = s.replace("\x00TOK%d\x00" % i, frag)
    return s


def _fallback_md_to_html(md_text):
    """Clean, deterministic Markdown->HTML converter for nature_notes.md."""
    lines = md_text.replace("\r\n", "\n").split("\n")
    out = []
    i = 0
    n = len(lines)

    def _flush_list(start_idx):
        """Parse nested ul/ol list blocks starting at start_idx."""
        idx = start_idx
        html_parts = []
        stack = []  # list of (indent, tag)

        def _close_to(target_indent):
            while stack and stack[-1][0] > target_indent:
                _, t = stack.pop()
                html_parts.append("</li></%s>" % t)

        while idx < n:
            raw = lines[idx]
            stripped = raw.strip()
            if not stripped:
                # Check if next non-empty line continues the list at >= base indent
                nxt = idx + 1
                while nxt < n and not lines[nxt].strip():
                    nxt += 1
                if nxt < n and re.match(r"^\s*(?:[-*]\s+|\d+\.\s+)", lines[nxt]):
                    idx += 1
                    continue
                break
            m_ul = re.match(r"^(\s*)[-*]\s+(.*)$", raw)
            m_ol = re.match(r"^(\s*)(\d+)\.\s+(.*)$", raw)
            if not m_ul and not m_ol:
                # Continuation line for previous item?
                if stack and raw.startswith("  "):
                    html_parts.append("<br>" + _render_inline(stripped))
                    idx += 1
                    continue
                break
            if m_ul:
                indent, body, tag = len(m_ul.group(1)), m_ul.group(2), "ul"
            else:
                indent, body, tag = len(m_ol.group(1)), m_ol.group(3), "ol"

            if not stack:
                stack.append((indent, tag))
                html_parts.append("<%s><li>%s" % (tag, _render_inline(body)))
            elif indent > stack[-1][0]:
                stack.append((indent, tag))
                html_parts.append("<%s><li>%s" % (tag, _render_inline(body)))
            else:
                _close_to(indent)
                if stack and stack[-1][1] != tag:
                    _, old_t = stack.pop()
                    html_parts.append("</li></%s>" % old_t)
                    stack.append((indent, tag))
                    html_parts.append("<%s><li>%s" % (tag, _render_inline(body)))
                elif stack:
                    html_parts.append("</li>\n<li>%s" % _render_inline(body))
                else:
                    stack.append((indent, tag))
                    html_parts.append("<%s><li>%s" % (tag, _render_inline(body)))
            idx += 1

        while stack:
            _, t = stack.pop()
            html_parts.append("</li></%s>" % t)
        return "\n".join(html_parts), idx

    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        # Horizontal rule
        if re.match(r"^---+$", s):
            out.append("<hr>")
            i += 1
            continue
        # Heading
        m_h = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m_h:
            lvl = len(m_h.group(1))
            out.append("<h%d>%s</h%d>" % (lvl, _render_inline(m_h.group(2).strip()), lvl))
            i += 1
            continue
        # Standalone figure image: ![caption](path)
        m_img = re.match(r"^!\[(.*?)\]\(([^)]+)\)$", s)
        if m_img:
            alt, src = m_img.group(1).strip(), m_img.group(2).strip()
            out.append(
                '<figure class="nn-fig"><img src="%s" alt="%s" loading="lazy">'
                '<figcaption>%s</figcaption></figure>'
                % (_html.escape(src), _html.escape(alt), _render_inline(alt))
            )
            i += 1
            continue
        # Blockquote
        if s.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append("<blockquote><p>%s</p></blockquote>" % "<br>".join(_render_inline(x) for x in bq_lines if x))
            continue
        # Markdown table
        if s.startswith("|") and i + 1 < n and re.match(r"^\|?\s*:?-{3,}", lines[i + 1].strip()):
            hdr = [c.strip() for c in s.strip("|").split("|")]
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            th = "".join("<th>%s</th>" % _render_inline(c) for c in hdr)
            tb = "\n".join(
                "<tr>%s</tr>" % "".join("<td>%s</td>" % _render_inline(c) for c in r)
                for r in rows
            )
            out.append("<table><thead><tr>%s</tr></thead><tbody>\n%s\n</tbody></table>" % (th, tb))
            continue
        # List
        if re.match(r"^\s*(?:[-*]\s+|\d+\.\s+)", line):
            list_html, i = _flush_list(i)
            out.append(list_html)
            continue
        # Paragraph
        p_lines = [s]
        i += 1
        while i < n:
            ns = lines[i].strip()
            if (
                not ns
                or ns.startswith("#")
                or ns.startswith(">")
                or ns.startswith("![")
                or ns.startswith("|")
                or re.match(r"^---+$", ns)
                or re.match(r"^\s*(?:[-*]\s+|\d+\.\s+)", lines[i])
            ):
                break
            p_lines.append(ns)
            i += 1
        out.append("<p>%s</p>" % " ".join(_render_inline(x) for x in p_lines))

    return "\n".join(out)


def add_ids_and_wrap(html_text):
    counter = [0]

    def h(match):
        counter[0] += 1
        tag, inner = match.group(1), match.group(2)
        return '<h%s id="nn-sec-%d">%s</h%s>' % (tag, counter[0], inner, tag)

    html_text = re.sub(r"<h([12])>(.*?)</h\1>", h, html_text, flags=re.S)
    # Upgrade bare <p><img ...></p> (if produced by mistune) to <figure class="nn-fig">
    def _fig(m):
        src, alt = m.group(1), m.group(2)
        return '<figure class="nn-fig"><img src="%s" alt="%s" loading="lazy"><figcaption>%s</figcaption></figure>' % (
            src, alt, alt
        )

    html_text = re.sub(
        r'<p>\s*<img\s+src="([^"]+)"\s+alt="([^"]*)"[^>]*/?>\s*</p>',
        _fig,
        html_text,
    )
    html_text = html_text.replace("<table>", '<div class="nn-table"><table>')
    html_text = html_text.replace("</table>", "</table></div>")
    return html_text


def main():
    md = open(MD, encoding="utf-8").read()
    # Strip internal HTML bookmark/section marker comments before rendering
    md = re.sub(r"<!--[^>]*-->\s*", "", md)
    if mistune is not None:
        body = mistune.html(md)
    else:
        body = _fallback_md_to_html(md)
    # drop the global h1; the hero already carries the page title
    body = re.sub(r"^\s*<h1>.*?</h1>\s*", "", body, count=1, flags=re.S)
    body = add_ids_and_wrap(body)
    page = SHELL.replace("__CONTENT__", body.strip())
    open(OUT, "w", encoding="utf-8", newline="\n").write(page)
    print("wrote", OUT, len(page), "chars", "(mistune)" if mistune else "(builtin)")


if __name__ == "__main__":
    main()
