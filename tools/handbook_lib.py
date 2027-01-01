# -*- coding: utf-8 -*-
"""Reusable DOCX layout helpers for the six exam handbooks.

The handbooks are generated from the site's own data (single source of truth)
plus the authored front matter in handbook_content.py.  Word is used for the
final PDF export so that Chinese typography, TOC page numbers and headers all
behave like a real document.
"""
import os
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from math_omml import append_math, split_math_segments

INK = RGBColor(0x00, 0x00, 0x00)
MUTED = RGBColor(0x33, 0x33, 0x33)
FAINT = RGBColor(0x66, 0x66, 0x66)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BODY_FONT = "宋体"
HEAD_FONT = "黑体"
CODE_FONT = "Consolas"


# ---------------------------------------------------------------- colour utils
def _rgb(hexcolor):
    return RGBColor(int(hexcolor[0:2], 16), int(hexcolor[2:4], 16), int(hexcolor[4:6], 16))


def tint(hexcolor, amount=0.88):
    """Mix a colour with white; amount is the white share (0..1)."""
    h = hexcolor.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    r = int(r + (255 - r) * amount)
    g = int(g + (255 - g) * amount)
    b = int(b + (255 - b) * amount)
    return "%02X%02X%02X" % (r, g, b)


def shade_cell(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor.lstrip("#"))
    tcPr.append(shd)


_PPR_ORDER = [
    qn("w:pStyle"), qn("w:keepNext"), qn("w:keepLines"), qn("w:pageBreakBefore"),
    qn("w:framePr"), qn("w:widowControl"), qn("w:numPr"), qn("w:suppressLineNumbers"),
    qn("w:pBdr"), qn("w:shd"), qn("w:tabs"), qn("w:suppressAutoHyphens"),
    qn("w:kinsoku"), qn("w:wordWrap"), qn("w:overflowPunct"), qn("w:topLinePunct"),
    qn("w:autoSpaceDE"), qn("w:autoSpaceDN"), qn("w:bidi"), qn("w:adjustRightInd"),
    qn("w:snapToGrid"), qn("w:spacing"), qn("w:ind"), qn("w:contextualSpacing"),
    qn("w:mirrorIndents"), qn("w:suppressOverlap"), qn("w:jc"), qn("w:textDirection"),
    qn("w:textAlignment"), qn("w:textboxTightWrap"), qn("w:outlineLvl"),
    qn("w:divId"), qn("w:cnfStyle"), qn("w:rPr"), qn("w:sectPr"), qn("w:pPrChange"),
]


def _insert_ppr_ordered(pPr, el):
    """Insert a child element into w:pPr in strict OOXML CT_PPr schema order."""
    rank = _PPR_ORDER.index(el.tag) if el.tag in _PPR_ORDER else len(_PPR_ORDER)
    for idx, existing in enumerate(list(pPr)):
        ex_rank = _PPR_ORDER.index(existing.tag) if existing.tag in _PPR_ORDER else len(_PPR_ORDER)
        if ex_rank > rank:
            pPr.insert(idx, el)
            return
    pPr.append(el)


def shade_paragraph(paragraph, hexcolor):
    pPr = paragraph._p.get_or_add_pPr()
    old = pPr.find(qn("w:shd"))
    if old is not None:
        pPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor.lstrip("#"))
    _insert_ppr_ordered(pPr, shd)


def cell_margins(cell, top=60, bottom=60, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for tag, val in (("top", top), ("bottom", bottom), ("start", left), ("end", right)):
        el = OxmlElement("w:" + tag)
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tcPr.append(mar)


def set_table_borders(table, color="D9D9DE", sz=4, inside=True):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    edges = ["top", "left", "bottom", "right"] + (["insideH", "insideV"] if inside else [])
    for edge in edges:
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color.lstrip("#"))
        borders.append(el)
    tblPr.append(borders)


def set_col_widths(table, widths):
    table.autofit = False
    for row in table.rows:
        for i, w in enumerate(widths):
            if i < len(row.cells):
                row.cells[i].width = Cm(w)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def keep_row_with_next(row, flag=True):
    """让整行"与下段同页"：单元格段落设 keep_with_next，Word 据此不在此行后分页。"""
    for cell in row.cells:
        for par in cell.paragraphs:
            par.paragraph_format.keep_with_next = flag


# ---------------------------------------------------------------- fonts/styles
_THEME_FONT_ATTRS = ("w:asciiTheme", "w:eastAsiaTheme", "w:hAnsiTheme", "w:cstheme")


def _set_rfonts(rPr, name):
    """Set explicit fonts and strip OOXML *Theme attributes that override w:eastAsia."""
    rFonts = rPr.get_or_add_rFonts()
    for attr in _THEME_FONT_ATTRS:
        key = qn(attr)
        if key in rFonts.attrib:
            del rFonts.attrib[key]
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), name)
    rFonts.set(qn("w:cs"), name)
    return rFonts


def set_run_font(run, name=BODY_FONT, size=None, bold=None, color=None, italic=None):
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    _set_rfonts(rPr, name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = color
    if italic is not None:
        run.italic = italic


def setup_styles(doc, accent):
    # Fix python-docx's English template defaults so Word never falls back to Japanese MS-Gothic
    styles_el = doc.styles.element
    dd = styles_el.find(qn("w:docDefaults"))
    if dd is not None:
        rpr_def = dd.find(qn("w:rPrDefault"))
        if rpr_def is not None:
            rpr = rpr_def.find(qn("w:rPr"))
            if rpr is not None:
                _set_rfonts(rpr, BODY_FONT)
                lang = rpr.find(qn("w:lang"))
                if lang is None:
                    lang = OxmlElement("w:lang")
                    rpr.append(lang)
                lang.set(qn("w:eastAsia"), "zh-CN")

    for st_el in styles_el.findall(qn("w:style")):
        rpr = st_el.find(qn("w:rPr"))
        if rpr is None:
            continue
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            continue
        ea_theme = rf.get(qn("w:eastAsiaTheme")) or rf.get(qn("w:asciiTheme")) or ""
        if "major" in ea_theme:
            _set_rfonts(rpr, HEAD_FONT)
        elif "minor" in ea_theme:
            _set_rfonts(rpr, BODY_FONT)

    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK
    _set_rfonts(normal.element.get_or_add_rPr(), BODY_FONT)
    pf = normal.paragraph_format
    pf.line_spacing = 1.35
    pf.space_after = Pt(2.5)
    pf.space_before = Pt(0)

    specs = {
        "Heading 1": (16, INK, 12, 5),
        "Heading 2": (13, INK, 10, 3),
        "Heading 3": (11, INK, 7, 2),
    }
    for name, (size, color, before, after) in specs.items():
        st = doc.styles[name]
        st.font.name = HEAD_FONT
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        _set_rfonts(st.element.get_or_add_rPr(), HEAD_FONT)
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.line_spacing = 1.18

    for name in ("List Bullet", "List Number"):
        st = doc.styles[name]
        st.font.name = BODY_FONT
        st.font.size = Pt(10)
        _set_rfonts(st.element.get_or_add_rPr(), BODY_FONT)
        st.paragraph_format.space_after = Pt(1.5)
        st.paragraph_format.line_spacing = 1.28


def add_bottom_border(paragraph, color, sz=8, space=4):
    pPr = paragraph._p.get_or_add_pPr()
    pbdr = pPr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        _insert_ppr_ordered(pPr, pbdr)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), str(space))
    bottom.set(qn("w:color"), color.lstrip("#"))
    pbdr.append(bottom)


def add_left_border(cell, color, sz=18):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), str(sz))
    left.set(qn("w:space"), "0")
    left.set(qn("w:color"), color.lstrip("#"))
    borders.append(left)
    tcPr.append(borders)


def add_left_p_border(paragraph, color, sz=18, space=8):
    """Add a clean left accent rail border to a paragraph (strict OOXML order)."""
    pPr = paragraph._p.get_or_add_pPr()
    pbdr = pPr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        _insert_ppr_ordered(pPr, pbdr)
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), str(sz))
    left.set(qn("w:space"), str(space))
    left.set(qn("w:color"), color.lstrip("#"))
    pbdr.append(left)


# ---------------------------------------------------------------- fields & bookmarks
_BOOKMARK_ID = 1000


def add_bookmark(paragraph, name):
    """Wrap a paragraph with an OOXML bookmark so Word PAGEREF resolves its exact page."""
    global _BOOKMARK_ID
    _BOOKMARK_ID += 1
    bm_id = str(_BOOKMARK_ID)
    safe_name = re.sub(r"[^A-Za-z0-9_]", "_", str(name))[:40]
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), bm_id)
    start.set(qn("w:name"), safe_name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), bm_id)
    p_el = paragraph._p
    insert_idx = 1 if (len(p_el) > 0 and p_el[0].tag == qn("w:pPr")) else 0
    p_el.insert(insert_idx, start)
    p_el.append(end)
    return safe_name


def add_field(paragraph, instr, placeholder="", size=None, color=None, bold=None):
    if size is None and color is None and bold is None:
        run = paragraph.add_run()
        fld_begin = OxmlElement("w:fldChar")
        fld_begin.set(qn("w:fldCharType"), "begin")
        instr_el = OxmlElement("w:instrText")
        instr_el.set(qn("xml:space"), "preserve")
        instr_el.text = instr
        fld_sep = OxmlElement("w:fldChar")
        fld_sep.set(qn("w:fldCharType"), "separate")
        text = OxmlElement("w:t")
        text.text = placeholder
        fld_end = OxmlElement("w:fldChar")
        fld_end.set(qn("w:fldCharType"), "end")
        for el in (fld_begin, instr_el, fld_sep, text, fld_end):
            run._r.append(el)
        return

    # Styled multi-run field so Word preserves font/size/color/bold on PAGEREF refresh
    r_beg = paragraph.add_run()
    set_run_font(r_beg, size=size, color=color, bold=bold)
    el_beg = OxmlElement("w:fldChar")
    el_beg.set(qn("w:fldCharType"), "begin")
    r_beg._r.append(el_beg)

    r_ins = paragraph.add_run()
    set_run_font(r_ins, size=size, color=color, bold=bold)
    el_ins = OxmlElement("w:instrText")
    el_ins.set(qn("xml:space"), "preserve")
    el_ins.text = " " + instr + " "
    r_ins._r.append(el_ins)

    r_sep = paragraph.add_run()
    set_run_font(r_sep, size=size, color=color, bold=bold)
    el_sep = OxmlElement("w:fldChar")
    el_sep.set(qn("w:fldCharType"), "separate")
    r_sep._r.append(el_sep)

    r_val = paragraph.add_run(placeholder)
    set_run_font(r_val, size=size, color=color, bold=bold)

    r_end = paragraph.add_run()
    set_run_font(r_end, size=size, color=color, bold=bold)
    el_end = OxmlElement("w:fldChar")
    el_end.set(qn("w:fldCharType"), "end")
    r_end._r.append(el_end)


def add_pageref(paragraph, bookmark_name, size=8.6, color=None, bold=True):
    """Insert a styled Word PAGEREF field resolving to the bookmark's exact PDF page."""
    safe_name = re.sub(r"[^A-Za-z0-9_]", "_", str(bookmark_name))[:40]
    add_field(paragraph, "PAGEREF %s \\h" % safe_name, "?", size=size, color=color, bold=bold)


def add_toc(doc, levels="1-2"):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    add_field(p, 'TOC \\o "%s" \\h \\z \\u' % levels, "打开文档后按 Ctrl+A、F9 更新目录")


# ---------------------------------------------------------------- page chrome
def setup_page(doc):
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.9)
    sec.bottom_margin = Cm(1.7)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)
    sec.header_distance = Cm(0.8)
    sec.footer_distance = Cm(0.8)
    sec.different_first_page_header_footer = True
    return sec


def setup_toc_styles(doc):
    """Tune TOC 1–3 styles so detailed 1–3 level TOCs stay crisp and compact."""
    from docx.enum.style import WD_STYLE_TYPE
    toc_specs = [
        ("TOC 1", HEAD_FONT, 10.0, True, INK, 0.0, 4.0, 1.0, 1.15),
        ("TOC 2", BODY_FONT, 9.0, True, INK, 0.45, 1.5, 0.5, 1.12),
        ("TOC 3", BODY_FONT, 8.2, False, MUTED, 0.95, 0.0, 0.5, 1.08),
    ]
    for name, fname, fsize, fbold, fcol, indent_cm, sb, sa, ls in toc_specs:
        try:
            st = doc.styles[name]
        except KeyError:
            st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        st.font.name = fname
        st.font.size = Pt(fsize)
        st.font.bold = fbold
        st.font.color.rgb = fcol
        _set_rfonts(st.element.get_or_add_rPr(), fname)
        pf = st.paragraph_format
        pf.left_indent = Cm(indent_cm)
        pf.space_before = Pt(sb)
        pf.space_after = Pt(sa)
        pf.line_spacing = ls


def setup_chrome(doc, sec, running_title, accent, header_right=None):
    header = sec.header
    right_txt = header_right or "Orbit · 期末满分手册 · 2026"
    # Use a 2-column borderless table with a clean bottom rule so right text is
    # always flush-right regardless of Word's built-in Header style center tab stop.
    hp = header.paragraphs[0]
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(0)
    hp.paragraph_format.line_spacing = 0.2
    ht = header.add_table(rows=1, cols=2, width=Cm(17.0))
    ht.alignment = WD_TABLE_ALIGNMENT.CENTER
    ht.autofit = False
    tblPr = ht._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "none")
        borders.append(el)
    bot = OxmlElement("w:bottom")
    bot.set(qn("w:val"), "single")
    bot.set(qn("w:sz"), "4")
    bot.set(qn("w:space"), "0")
    bot.set(qn("w:color"), "C0C0C0")
    borders.append(bot)
    tblPr.append(borders)
    c0, c1 = ht.rows[0].cells
    c0.width = Cm(10.5)
    c1.width = Cm(6.5)
    cell_margins(c0, top=0, bottom=40, left=0, right=40)
    cell_margins(c1, top=0, bottom=40, left=40, right=0)
    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_after = Pt(0)
    r0 = p0.add_run(running_title)
    set_run_font(r0, size=8, color=FAINT)
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_after = Pt(0)
    r1 = p1.add_run(right_txt)
    set_run_font(r1, size=8, color=FAINT)
    # Remove the empty initial paragraph above the header table
    hp._element.getparent().remove(hp._element)

    footer = sec.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("— ")
    set_run_font(r, size=8.5, color=FAINT)
    add_field(fp, "PAGE", "1")
    r = fp.add_run(" / ")
    set_run_font(r, size=8.5, color=FAINT)
    add_field(fp, "NUMPAGES", "1")
    r = fp.add_run(" —")
    set_run_font(r, size=8.5, color=FAINT)


# ---------------------------------------------------------------- block API
def h1(doc, text, page_break=True):
    p = doc.add_heading(text, level=1)
    p.paragraph_format.page_break_before = page_break
    add_bottom_border(p, "D2D2D7", sz=6, space=3)
    return p


def h2(doc, text, page_break=False):
    p = doc.add_heading(text, level=2)
    if page_break:
        p.paragraph_format.page_break_before = True
    return p


def h3(doc, text):
    return doc.add_heading(text, level=3)


def p_plain(doc, text="", size=10.2, color=INK, bold=False, italic=False, align=None,
            space_after=None, indent=None, keep=False):
    """Paragraph without markdown parsing — required for Python code/options."""
    par = doc.add_paragraph()
    if align == "center":
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "right":
        par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if space_after is not None:
        par.paragraph_format.space_after = Pt(space_after)
    if indent is not None:
        par.paragraph_format.left_indent = Cm(indent)
    if keep:
        par.paragraph_format.keep_with_next = True
    elif str(text).rstrip().endswith("："):
        par.paragraph_format.keep_with_next = True  # 中文引导冒号，正文跟着走
    lines = ("" if text is None else str(text)).replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if len(lines) > 1 and len(lines) <= 22:
        par.paragraph_format.keep_together = True  # 短多行块不跨页；长代码允许自然分页
    for i, line in enumerate(lines):
        if i:
            par.add_run().add_break()
        r = par.add_run(line)
        set_run_font(r, size=size, bold=bold, color=color, italic=italic)
    return par


def p(doc, text="", size=10.2, color=INK, bold=False, italic=False, align=None,
      space_after=None, indent=None, keep=False):
    par = doc.add_paragraph()
    if align == "center":
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "right":
        par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if space_after is not None:
        par.paragraph_format.space_after = Pt(space_after)
    if indent is not None:
        par.paragraph_format.left_indent = Cm(indent)
    if keep:
        par.paragraph_format.keep_with_next = True
    elif str(text).rstrip().endswith(("：", ":")):
        par.paragraph_format.keep_with_next = True  # “……如下：”别单独落在页脚
    _lines = ("" if text is None else str(text)).replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if len(_lines) > 1 and len(_lines) <= 22:
        par.paragraph_format.keep_together = True  # 短多行块不跨页；长代码允许自然分页
    add_rich(par, text, size=size, color=color, bold=bold, italic=italic)
    return par


def add_rich(par, text, size=10, color=INK, bold=False, italic=False):
    """Add text with **bold** (including bold wrapping $math$), $math$, `code`, [[accent]], ^{sup}, _{sub}."""
    if text is None:
        text = ""
    # Split **...** first so bold spans containing inline $...$ (e.g. **干绝热直减率 $\gamma_d$**) stay paired
    bold_chunks = re.split(r"(\*\*(?:(?!\*\*).)+?\*\*)", str(text))
    for chunk in bold_chunks:
        if not chunk:
            continue
        if chunk.startswith("**") and chunk.endswith("**") and len(chunk) > 4:
            chunk_bold = True
            chunk_body = chunk[2:-2]
        else:
            chunk_bold = bold
            chunk_body = chunk
        for is_math, seg in split_math_segments(chunk_body):
            if is_math:
                append_math(par, seg, size_pt=size, color=color)
                continue
            tokens = re.split(r"(`.+?`|\[\[.+?\]\]|\^\{[^}]*\}|_\{[^}]*\})", seg)
            for tok in tokens:
                if not tok:
                    continue
                if tok.startswith("`") and tok.endswith("`") and len(tok) > 2:
                    r = par.add_run(tok[1:-1])
                    set_run_font(r, name=CODE_FONT, size=max(size - 1, 7.5), color=color)
                elif tok.startswith("[[") and tok.endswith("]]"):
                    r = par.add_run(tok[2:-2])
                    set_run_font(r, size=size, bold=True, color=color, italic=italic)
                elif tok.startswith("^{") and tok.endswith("}"):
                    r = par.add_run(tok[2:-1])
                    set_run_font(r, size=max(size - 1, 7.5), bold=chunk_bold, color=color, italic=italic)
                    r.font.superscript = True
                elif tok.startswith("_{") and tok.endswith("}"):
                    r = par.add_run(tok[2:-1])
                    set_run_font(r, size=max(size - 1, 7.5), bold=chunk_bold, color=color, italic=italic)
                    r.font.subscript = True
                else:
                    r = par.add_run(tok)
                    set_run_font(r, size=size, bold=chunk_bold, color=color, italic=italic)


def bullets(doc, items, size=10.0, level=0):
    for it in items:
        par = doc.add_paragraph(style="List Bullet")
        if level:
            par.paragraph_format.left_indent = Cm(0.63 + 0.55 * level)
        add_rich(par, it, size=size)


def numbered(doc, items, size=10.0):
    """Manual numbering so every list restarts at 1 (Word's List Number does not)."""
    for i, it in enumerate(items, 1):
        par = doc.add_paragraph()
        par.paragraph_format.left_indent = Cm(0.78)
        par.paragraph_format.first_line_indent = Cm(-0.38)
        par.paragraph_format.space_after = Pt(1.5)
        par.paragraph_format.line_spacing = 1.28
        add_rich(par, "%d. %s" % (i, it), size=size)


def table(doc, headers, rows, widths=None, size=8.6, header_fill=None,
          zebra=True, first_col_bold=False, align_center=None, merge_first_col=False,
          keep_together=None, keep_auto_max=12):
    ncols = len(headers)
    t = doc.add_table(rows=1, cols=ncols)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_table_borders(t, "D9D9DE", 4)
    hdr = t.rows[0]
    repeat_header(hdr)
    fill = header_fill or "F2F2F5"
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.text = ""
        shade_cell(cell, fill)
        cell_margins(cell)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        par = cell.paragraphs[0]
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.line_spacing = 1.1
        r = par.add_run(str(h))
        set_run_font(r, size=size, bold=True, color=INK)
    # 表头永远跟着第一条数据走，避免"只剩表头"落在页脚
    keep_row_with_next(hdr, True)
    if keep_together is None:
        keep_together = len(rows) <= keep_auto_max
    for ridx, row in enumerate(rows):
        tr = t.add_row()
        cant_split(tr)
        for i in range(ncols):
            val = row[i] if i < len(row) else ""
            cell = tr.cells[i]
            cell.text = ""
            cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if zebra and ridx % 2 == 1:
                shade_cell(cell, "FAFAFC")
            par = cell.paragraphs[0]
            par.paragraph_format.space_after = Pt(0)
            par.paragraph_format.line_spacing = 1.18
            if align_center and i in align_center:
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if str(val).strip() != "^":
                add_rich(par, val, size=size, bold=(first_col_bold and i == 0))
        if keep_together and ridx < len(rows) - 1:
            keep_row_with_next(tr, True)
    if widths:
        set_col_widths(t, widths)
    for ci in range(ncols):
        idx = 1
        while idx < len(t.rows):
            start = idx
            idx += 1
            while idx < len(t.rows):
                rv = rows[idx - 1][ci] if ci < len(rows[idx - 1]) else ""
                s_rv = str(rv).strip()
                if s_rv == "^" or (merge_first_col and ci == 0 and s_rv == ""):
                    idx += 1
                else:
                    break
            if idx - start > 1:
                mc = t.cell(start, ci).merge(t.cell(idx - 1, ci))
                while len(mc.paragraphs) > 1 and not mc.paragraphs[-1].text.strip():
                    pel = mc.paragraphs[-1]._element
                    pel.getparent().remove(pel)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 0.6
    return t


def code(doc, text, size=7.8):
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Cm(0.25)
    par.paragraph_format.right_indent = Cm(0.15)
    par.paragraph_format.space_before = Pt(2)
    par.paragraph_format.space_after = Pt(4)
    par.paragraph_format.line_spacing = 1.05
    lines = str(text).replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if len(lines) <= 22:
        par.paragraph_format.keep_together = True  # 短代码块不跨页拆开（长块强制整块换页会留大片空白）
    shade_paragraph(par, "F5F5F7")
    for i, line in enumerate(lines):
        if i:
            par.add_run().add_break()
        r = par.add_run(line.rstrip())
        set_run_font(r, name=CODE_FONT, size=size, color=RGBColor(0x2C, 0x2C, 0x30))
        r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "等线")
    return par


def math_box(doc, text, size=9.2):
    """Shaded textbook formula box supporting native Word OMML equations."""
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_table_borders(t, "D2D2D7", 4)
    cell = t.rows[0].cells[0]
    cell.text = ""
    cell.width = Cm(16.6)
    cell_margins(cell, 90, 90, 140, 130)
    shade_cell(cell, "F7F8FA")
    add_left_border(cell, "0B6E99", sz=18)
    lines = str(text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    for idx, line in enumerate(lines):
        par = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        par.paragraph_format.space_before = Pt(1.5)
        par.paragraph_format.space_after = Pt(2)
        par.paragraph_format.line_spacing = 1.32
        stripped = line.strip()
        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4 and stripped.find("$$", 2) == len(stripped) - 2:
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_rich(par, line, size=size, color=INK)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 0.6


def callout(doc, title, lines, accent, fill=None, size=9.4):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_table_borders(t, "B0B0B0", 4)
    cell = t.rows[0].cells[0]
    cell.text = ""
    cell_margins(cell, 90, 90, 140, 120)
    shade_cell(cell, "F7F7F7")
    add_left_border(cell, "555555", sz=16)
    par = cell.paragraphs[0]
    par.paragraph_format.space_after = Pt(2)
    if title:
        r = par.add_run(title)
        set_run_font(r, size=size + 0.4, bold=True, color=INK)
    first = not bool(title)
    for line in lines:
        if not first:
            par = cell.add_paragraph()
        first = False
        par.paragraph_format.space_after = Pt(1)
        par.paragraph_format.line_spacing = 1.28
        add_rich(par, line, size=size, color=INK)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 0.6


def note(doc, text, size=8.4):
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Cm(0.2)
    par.paragraph_format.space_after = Pt(3)
    add_rich(par, text, size=size, color=MUTED, italic=False)


def quote(doc, text, accent):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_table_borders(t, "C0C0C0", 4)
    cell = t.rows[0].cells[0]
    cell.text = ""
    cell_margins(cell, 80, 80, 120, 100)
    shade_cell(cell, "FAFAFA")
    add_left_border(cell, "555555", sz=12)
    par = cell.paragraphs[0]
    add_rich(par, text, size=9.4, color=INK, italic=True)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 0.6


_CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫"


def qa_card(doc, q_title, points, accent="2F7D5A", badge=None, locator_refs=None,
            draw_tip=None, heading_level=None, sub_prompt=None, size=9.4):
    """Render an airy, publication-grade Q&A block (tinted header bar + numbered bold-keyword points)."""
    acc_rgb = _rgb(accent)
    bar_fill = tint(accent, 0.92)

    if heading_level == 2:
        hp = doc.add_heading(q_title, level=2)
        hp.paragraph_format.space_before = Pt(10)
        hp.paragraph_format.space_after = Pt(2.5)
        hp.paragraph_format.keep_with_next = True
        hp.paragraph_format.left_indent = Cm(0.08)
        shade_paragraph(hp, bar_fill)
        add_left_p_border(hp, accent, sz=20, space=8)
    else:
        hp = doc.add_paragraph()
        hp.paragraph_format.space_before = Pt(8)
        hp.paragraph_format.space_after = Pt(2.5)
        hp.paragraph_format.line_spacing = 1.25
        hp.paragraph_format.left_indent = Cm(0.08)
        hp.paragraph_format.keep_with_next = True
        shade_paragraph(hp, bar_fill)
        add_left_p_border(hp, accent, sz=18, space=8)
        if badge:
            rb = hp.add_run(badge + "　")
            set_run_font(rb, name=HEAD_FONT, size=size + 0.3, bold=True, color=acc_rgb)
        add_rich(hp, q_title, size=size + 0.4, color=INK, bold=True)

    if sub_prompt:
        sp = doc.add_paragraph()
        sp.paragraph_format.left_indent = Cm(0.22)
        sp.paragraph_format.space_before = Pt(1.0)
        sp.paragraph_format.space_after = Pt(2.5)
        sp.paragraph_format.line_spacing = 1.25
        sp.paragraph_format.keep_with_next = True
        r_sp = sp.add_run("设问：")
        set_run_font(r_sp, name=HEAD_FONT, size=size, bold=True, color=acc_rgb)
        add_rich(sp, sub_prompt, size=size, color=INK, bold=True)

    if locator_refs:
        lp = doc.add_paragraph()
        lp.paragraph_format.left_indent = Cm(0.22)
        lp.paragraph_format.space_before = Pt(0.5)
        lp.paragraph_format.space_after = Pt(3)
        lp.paragraph_format.line_spacing = 1.18
        lp.paragraph_format.keep_with_next = True
        for idx, (prefix, bm_name, suffix) in enumerate(locator_refs):
            if idx:
                rsep = lp.add_run("　｜　")
                set_run_font(rsep, size=8.4, color=FAINT)
            r1 = lp.add_run(prefix)
            set_run_font(r1, size=8.5, color=MUTED)
            add_pageref(lp, bm_name, size=8.6, color=acc_rgb, bold=True)
            if suffix:
                r2 = lp.add_run(suffix)
                set_run_font(r2, size=8.5, color=MUTED)

    for idx, pt in enumerate(points):
        par = doc.add_paragraph()
        par.paragraph_format.left_indent = Cm(0.76)
        par.paragraph_format.first_line_indent = Cm(-0.42)
        par.paragraph_format.space_before = Pt(0.5)
        is_last_pt = idx == len(points) - 1
        is_last = is_last_pt and not draw_tip
        par.paragraph_format.space_after = Pt(5.5 if is_last else 1.8)
        par.paragraph_format.line_spacing = 1.30
        if is_last_pt and draw_tip:
            par.paragraph_format.keep_with_next = True
        stripped = str(pt).strip()
        if re.match(r"^[①-⑫]", stripped):
            add_rich(par, stripped, size=size, color=INK)
        else:
            marker = (_CIRCLED[idx] + " ") if idx < len(_CIRCLED) else ("%d. " % (idx + 1))
            rm = par.add_run(marker)
            set_run_font(rm, size=size, bold=True, color=acc_rgb)
            add_rich(par, stripped, size=size, color=INK)

    if draw_tip:
        dp = doc.add_paragraph()
        dp.paragraph_format.left_indent = Cm(0.36)
        dp.paragraph_format.space_before = Pt(1.5)
        dp.paragraph_format.space_after = Pt(6)
        dp.paragraph_format.line_spacing = 1.26
        dp.paragraph_format.keep_together = True
        shade_paragraph(dp, tint(accent, 0.95))
        add_left_p_border(dp, accent, sz=10, space=7)
        rt = dp.add_run("【绘图必标】")
        set_run_font(rt, size=size - 0.3, bold=True, color=acc_rgb)
        add_rich(dp, draw_tip, size=size - 0.3, color=INK)


def term_item(doc, idx, term, definition, accent="2F7D5A", size=9.3):
    """Render one glossary term cleanly without cramped narrow table cells."""
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Cm(0.62)
    par.paragraph_format.first_line_indent = Cm(-0.62)
    par.paragraph_format.space_before = Pt(1.0)
    par.paragraph_format.space_after = Pt(3.5)
    par.paragraph_format.line_spacing = 1.30
    rn = par.add_run("%02d. " % idx)
    set_run_font(rn, size=size, bold=True, color=_rgb(accent))
    rt = par.add_run(term + "：")
    set_run_font(rt, name=HEAD_FONT, size=size + 0.1, bold=True, color=INK)
    add_rich(par, definition, size=size, color=INK)


# ---------------------------------------------------------------- cover
def make_document(title, en, subtitle, accent, meta_rows, running_title,
                  toc_levels="1-2", cover_term=None, header_right=None, compact_toc=False,
                  cover_footer=None):
    doc = Document()
    setup_styles(doc, accent)
    if compact_toc:
        setup_toc_styles(doc)
    sec = setup_page(doc)
    setup_chrome(doc, sec, running_title, accent, header_right=header_right)
    doc.core_properties.title = title
    doc.core_properties.subject = subtitle
    doc.core_properties.author = "Orbit · 个人复习资料"
    doc.core_properties.keywords = "期末复习, 大二上, " + title
    doc.core_properties.comments = "由 Orbit 地信复习系统数据生成；仅供个人学习使用。"

    p(doc, "ORBIT · 期末复习手册", size=8.5, bold=True, color=MUTED, space_after=4)
    p(doc, cover_term or "2026 秋季学期 · 大二上 · 个人复习资料", size=9, color=MUTED, space_after=18)
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(4)
    r = par.add_run(title)
    set_run_font(r, name=HEAD_FONT, size=26 if len(title) <= 14 else 22, bold=True, color=INK)
    p(doc, en, size=9.5, color=MUTED, space_after=8)
    rule = doc.add_paragraph()
    rule.paragraph_format.space_after = Pt(10)
    add_bottom_border(rule, "000000", sz=10, space=2)
    p(doc, subtitle, size=12, bold=True, space_after=14)

    meta = doc.add_table(rows=0, cols=2)
    meta.autofit = False
    set_table_borders(meta, "C8C8C8", 4)
    for k, v in [(a, b) for a, b in meta_rows if a != "数据"]:
        row = meta.add_row()
        c0, c1 = row.cells
        c0.text = ""
        c1.text = ""
        shade_cell(c0, "F2F2F2")
        cell_margins(c0, 70, 70, 110, 90)
        cell_margins(c1, 70, 70, 110, 90)
        r = c0.paragraphs[0].add_run(k)
        set_run_font(r, size=9, bold=True, color=INK)
        c0.paragraphs[0].paragraph_format.space_after = Pt(0)
        add_rich(c1.paragraphs[0], v, size=9, color=INK)
        c1.paragraphs[0].paragraph_format.space_after = Pt(0)
    set_col_widths(meta, [4.6, 12.4])

    p(doc, "", size=6, space_after=0)
    p(doc, cover_footer or "资料来源：课程 PPT、教材、手写稿、作业与真题参考答案；仅供个人复习，请勿商业传播。",
      size=8, color=MUTED, space_after=3)

    # TOC page
    doc.add_page_break()
    p(doc, "目  录", size=20, bold=True, space_after=2)
    p(doc, "CONTENTS", size=8.5, color=FAINT, space_after=10)
    add_bottom_border(doc.paragraphs[-1], "000000", sz=8, space=2)
    add_toc(doc, levels=toc_levels)
    return doc


# ---------------------------------------------------------------- markdown
def _clean_hd(t):
    t = re.sub(r"`([^`]+)`", r"\1", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1", t)
    return t.strip()


def md_to_doc(doc, text, accent, skip_title=True, no_break=(),
              heading_shift=0, skip_quick_focus=False):
    """Render the site's nature-notes markdown into the handbook.

    Supports:
    - skip_quick_focus=True: omits content between <!-- QUICK_FOCUS_START/END -->
    - <!-- BM:name --> comments: attaches a Word bookmark to the next heading
    - heading_shift=1: maps # -> H2, ## -> H3, ### -> bold subheading (for 1-3 TOC)
    - Auto-bookmarks every embedded figure as fig_<stem> for PAGEREF links
    """
    src_text = text.replace("\r\n", "\n")
    if skip_quick_focus:
        src_text = re.sub(
            r"<!--\s*QUICK_FOCUS_START\s*-->[\s\S]*?<!--\s*QUICK_FOCUS_END\s*-->",
            "",
            src_text,
        )
    lines = src_text.split("\n")
    i = 0
    first_h1 = True
    first_shifted_h2 = True
    pending_bm = None
    while i < len(lines):
        line = lines[i].rstrip()
        s = line.strip()
        if not s or re.match(r"^[-_*]{3,}$", s):
            i += 1
            continue
        m_bm = re.match(r"^<!--\s*BM:([A-Za-z0-9_]+)\s*-->$", s)
        if m_bm:
            pending_bm = m_bm.group(1)
            i += 1
            continue
        if s.startswith("<!--") and s.endswith("-->"):
            i += 1
            continue
        if s.startswith("```"):
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            code(doc, "\n".join(buf))
            i += 1
            continue
        if s.startswith("$$") and s.endswith("$$") and len(s) > 4:
            math_box(doc, s, size=9.2)
            i += 1
            continue
        if s.startswith("# "):
            if first_h1 and skip_title:
                first_h1 = False
                i += 1
                continue
            heading = _clean_hd(s[2:])
            if heading_shift >= 1:
                hp = h2(doc, heading, page_break=(not first_shifted_h2 and heading not in no_break))
                add_bottom_border(hp, tint(accent, 0.55), sz=6, space=3)
                first_shifted_h2 = False
            else:
                if heading.startswith("第") and "部分" in heading:
                    heading = "手写稿 · " + heading
                hp = h1(doc, heading, page_break=heading not in no_break)
            if pending_bm:
                add_bookmark(hp, pending_bm)
                pending_bm = None
        elif s.startswith("## "):
            heading = _clean_hd(s[3:])
            hp = h3(doc, heading) if heading_shift >= 1 else h2(doc, heading)
            if pending_bm:
                add_bookmark(hp, pending_bm)
                pending_bm = None
        elif s.startswith("### "):
            heading = _clean_hd(s[4:])
            if heading_shift >= 1:
                hp = p(doc, heading, size=10.0, bold=True, color=_rgb(accent), space_after=2, keep=True)
            else:
                hp = h3(doc, heading)
            if pending_bm:
                add_bookmark(hp, pending_bm)
                pending_bm = None
        elif s.startswith("#### "):
            hp = p(doc, _clean_hd(s[5:]), size=9.8, bold=True, color=INK, space_after=2, keep=True) if heading_shift >= 1 else h3(doc, _clean_hd(s[5:]))
            if pending_bm:
                add_bookmark(hp, pending_bm)
                pending_bm = None
        elif s.startswith("##### "):
            p(doc, _clean_hd(s[6:]), size=10, bold=True, color=_rgb(accent))
        elif s.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{3,}", lines[i + 1].strip()):
            rows = []
            header = [c.strip() for c in s.strip("|").split("|")]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            table(doc, header, rows, size=8.4)
            continue
        elif s.startswith(">"):
            # Skip top meta blockquote when heading_shift >= 1 (clean handbook has its own exam info)
            if heading_shift >= 1 and first_shifted_h2:
                i += 1
                continue
            quote(doc, s.lstrip("> ").strip(), accent)
        elif re.match(r"^!\[(.*?)\]\(([^)]+)\)$", s):
            m_img = re.match(r"^!\[(.*?)\]\(([^)]+)\)$", s)
            cap, src = m_img.group(1).strip(), m_img.group(2).strip()
            root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            stem = os.path.splitext(os.path.basename(src))[0]
            png_dir = os.path.join(root_dir, ".work", "handbooks", "diagrams")
            png_path = os.path.join(png_dir, stem + ".png")
            if not os.path.exists(png_path):
                cand = os.path.join(root_dir, src.replace("/", os.sep))
                if os.path.exists(cand) and cand.lower().endswith((".png", ".jpg", ".jpeg")):
                    png_path = cand
                elif os.path.exists(cand) and cand.lower().endswith(".svg"):
                    import cairosvg
                    os.makedirs(png_dir, exist_ok=True)
                    cairosvg.svg2png(url=cand, write_to=png_path, scale=2.2)
            if not os.path.exists(png_path):
                raise FileNotFoundError("Missing handbook diagram image for %s (expected %s)" % (src, png_path))
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.space_before = Pt(3)
            par.paragraph_format.space_after = Pt(1.5)
            par.paragraph_format.keep_with_next = True
            par.add_run().add_picture(png_path, width=Cm(14.2))
            add_bookmark(par, "fig_" + stem)
            cpar = doc.add_paragraph()
            cpar.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cpar.paragraph_format.space_before = Pt(0)
            cpar.paragraph_format.space_after = Pt(4)
            add_rich(cpar, cap, size=8.4, color=MUTED)
        elif re.match(r"^[-*]\s+", s):
            indent = len(line) - len(line.lstrip())
            level = 1 if indent >= 2 else 0
            bullets(doc, [re.sub(r"^[-*]\s+", "", s)], size=9.8, level=level)
        elif re.match(r"^\d+\.\s+", s):
            num, body = re.match(r"^(\d+)\.\s+(.*)$", s).groups()
            par = doc.add_paragraph()
            par.paragraph_format.left_indent = Cm(0.78)
            par.paragraph_format.first_line_indent = Cm(-0.38)
            par.paragraph_format.space_after = Pt(1.5)
            par.paragraph_format.line_spacing = 1.28
            add_rich(par, "%s. %s" % (num, body), size=9.8)
        else:
            p(doc, s, size=9.9)
        i += 1
