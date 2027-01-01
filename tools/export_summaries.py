# -*- coding: utf-8 -*-
"""Export one review master document per subject.

Reads the site's own data (single source of truth) and writes .docx files to
%USERPROFILE%\\Desktop\\地信大二上\\系统整理好的复习资料\\

Run after any content change:  python tools/export_summaries.py
"""
import datetime
import json
import os
import re
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from math_omml import append_math, split_math_segments  # noqa: E402


def _default_out_dir():
    env_dir = os.environ.get("ORBIT_SUMMARY_DIR")
    if env_dir:
        return env_dir
    if os.name == "nt":
        desk_root = os.path.expanduser(r"~\Desktop\地信大二上")
        if os.path.isdir(desk_root):
            return os.path.join(desk_root, "系统整理好的复习资料")
        return os.path.join(ROOT, ".work", "summaries")
    wsl_root = "/mnt/c/Users/Lenovo/Desktop/地信大二上"
    if os.path.isdir(wsl_root):
        return os.path.join(wsl_root, "系统整理好的复习资料")
    return os.path.join(ROOT, ".work", "summaries")


OUT_DIR = _default_out_dir()
TODAY = datetime.date.today().isoformat()

INK = RGBColor(0x1D, 0x1D, 0x1F)
MUTED = RGBColor(0x6E, 0x6E, 0x73)
ACCENT = RGBColor(0x00, 0x71, 0xE3)


# ---------- docx helpers ----------
_THEME_FONT_ATTRS = ("w:asciiTheme", "w:eastAsiaTheme", "w:hAnsiTheme", "w:cstheme")


def _set_rfonts(rPr, name="微软雅黑"):
    rFonts = rPr.get_or_add_rFonts()
    for attr in _THEME_FONT_ATTRS:
        key = qn(attr)
        if key in rFonts.attrib:
            del rFonts.attrib[key]
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), name)
    rFonts.set(qn("w:cs"), name)


def cjk(run, name="微软雅黑"):
    run.font.name = name
    _set_rfonts(run._element.get_or_add_rPr(), name)


def new_doc(title, subtitle):
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Cm(2.2)
    sec.bottom_margin = Cm(2.2)
    sec.left_margin = Cm(2.4)
    sec.right_margin = Cm(2.4)

    styles_el = doc.styles.element
    dd = styles_el.find(qn("w:docDefaults"))
    if dd is not None:
        rpr_def = dd.find(qn("w:rPrDefault"))
        if rpr_def is not None:
            rpr = rpr_def.find(qn("w:rPr"))
            if rpr is not None:
                _set_rfonts(rpr, "微软雅黑")
                lang = rpr.find(qn("w:lang"))
                if lang is None:
                    lang = OxmlElement("w:lang")
                    rpr.append(lang)
                lang.set(qn("w:eastAsia"), "zh-CN")
    for st_el in styles_el.findall(qn("w:style")):
        rpr = st_el.find(qn("w:rPr"))
        if rpr is not None and rpr.find(qn("w:rFonts")) is not None:
            rf = rpr.find(qn("w:rFonts"))
            if any(qn(a) in rf.attrib for a in _THEME_FONT_ATTRS):
                _set_rfonts(rpr, "微软雅黑")

    normal = doc.styles["Normal"]
    normal.font.name = "微软雅黑"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK
    _set_rfonts(normal.element.get_or_add_rPr(), "微软雅黑")
    normal.paragraph_format.line_spacing = 1.45
    normal.paragraph_format.space_after = Pt(4)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18)
    r = p.add_run(title)
    r.bold = True
    r.font.size = Pt(24 if len(title) <= 20 else 18)
    r.font.color.rgb = INK
    cjk(r)

    p = doc.add_paragraph()
    r = p.add_run(subtitle)
    r.font.size = Pt(11)
    r.font.color.rgb = MUTED

    p = doc.add_paragraph()
    r = p.add_run("Orbit · 地信复习系统 · 生成于 " + TODAY)
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(0x86, 0x86, 0x8B)
    return doc


def h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(15)
    r.font.color.rgb = INK
    # bottom border
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "3")
    bottom.set(qn("w:color"), "D2D2D7")
    pbdr.append(bottom)
    pPr.append(pbdr)


def h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = ACCENT


def rich_runs(p, text, size=10.0, color=INK, bold=False, italic=False):
    for chunk in re.split(r"(\*\*(?:(?!\*\*).)+?\*\*)", str(text or "")):
        if not chunk:
            continue
        is_b = bold or (chunk.startswith("**") and chunk.endswith("**") and len(chunk) > 4)
        body = chunk[2:-2] if (chunk.startswith("**") and chunk.endswith("**") and len(chunk) > 4) else chunk
        for is_math, seg in split_math_segments(body):
            if is_math:
                append_math(p, seg, size_pt=size, color=color)
                continue
            r = p.add_run(seg)
            r.font.size = Pt(size)
            if color is not None:
                r.font.color.rgb = color
            if is_b:
                r.bold = True
            if italic:
                r.italic = True


def para(doc, text, size=10.5, color=INK):
    p = doc.add_paragraph()
    rich_runs(p, text, size=size, color=color)
    return p


def bullets(doc, items):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(1)
        rich_runs(p, it, size=10)


def numbered(doc, items):
    for it in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(1)
        rich_runs(p, it, size=10)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def table(doc, headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_row = t.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    hdr = hdr_row.cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = INK
        shade(hdr[i], "F2F2F5")
    for row in rows:
        tr = t.add_row()
        trPr = tr._tr.get_or_add_trPr()
        cantSplit = OxmlElement("w:cantSplit")
        cantSplit.set(qn("w:val"), "true")
        trPr.append(cantSplit)
        cells = tr.cells
        for i, val in enumerate(row[:len(headers)]):
            cells[i].text = ""
            cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cells[i].paragraphs[0]
            if str(val).strip() != "^":
                rich_runs(p, str(val), size=9)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    ncols = len(headers)
    for ci in range(ncols):
        idx = 1
        while idx < len(t.rows):
            start = idx
            idx += 1
            while idx < len(t.rows) and ci < len(rows[idx - 1]) and str(rows[idx - 1][ci]).strip() == "^":
                idx += 1
            if idx - start > 1:
                mc = t.cell(start, ci).merge(t.cell(idx - 1, ci))
                while len(mc.paragraphs) > 1 and not mc.paragraphs[-1].text.strip():
                    pel = mc.paragraphs[-1]._element
                    pel.getparent().remove(pel)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def note(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.3)
    rich_runs(p, text, size=9, color=MUTED, italic=True)


def sync_note(doc, sources, pages, num="六"):
    h1(doc, num + "、网站同步记录")
    para(doc, "这份文档由网站数据自动生成；网站内容变化后重新导出即可保持一致。")
    table(doc, ["项目", "内容"], [
        ["生成脚本", "tools/export_summaries.py"],
        ["数据来源", "；".join(sources)],
        ["对应页面", "；".join(pages)],
        ["生成日期", TODAY],
    ])
    note(doc, "同步方式：改网站数据 → python build.py → python tools/export_summaries.py。"
              "遥感作业按章补齐后，本文件会自动反映新的作业状态。")


def short_loc(url):
    if url.startswith("http"):
        return "GitHub Release · " + url.rstrip("/").split("/")[-1]
    if url.startswith("assets/"):
        return "站内 · " + os.path.basename(url)
    return url


def load_json(name):
    return json.load(open(os.path.join(ROOT, "src", name), encoding="utf-8"))


def formula_box(doc, text):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]
    cell.text = ""
    shade(cell, "F7F8FA")
    lines = str(text or "").replace("\r\n", "\n").split("\n")
    for idx, line in enumerate(lines):
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(2)
        stripped = line.strip()
        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4 and stripped.find("$$", 2) == len(stripped) - 2:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rich_runs(p, line, size=9.5, color=INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def code_block(doc, text, size=8.5):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.35)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.1
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F5F5F7")
    pPr.append(shd)
    lines = str(text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if len(lines) <= 22:
        p.paragraph_format.keep_together = True
    for i, line in enumerate(lines):
        if i:
            p.add_run().add_break()
        r = p.add_run(line.rstrip())
        r.font.name = "Consolas"
        r.font.size = Pt(size)
        r.font.color.rgb = INK
        r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "等线")
    return p


def matrix_table(doc, rows, caption=None):
    if not rows:
        return
    cols = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=cols)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_w = Cm(min(1.6, 14.5 / max(1, cols)))
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = t.rows[ri].cells[ci]
            cell.width = col_w
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            r.font.name = "Consolas"
            r.font.size = Pt(9)
    if caption:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(caption)
        r.font.size = Pt(8.5)
        r.font.color.rgb = MUTED
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(0)


def homework_blocks(doc, blocks):
    for b in blocks or []:
        t = b.get("type")
        if t == "part":
            h2(doc, "【" + b.get("text", "") + "】")
        elif t == "h2":
            h2(doc, b.get("text", ""))
        elif t == "q":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            rich_runs(p, b.get("text", ""), size=10, color=INK, bold=True)
        elif t == "step":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.left_indent = Cm(0.25)
            rich_runs(p, b.get("text", ""), size=9.6, color=INK, bold=True)
        elif t == "answer":
            para(doc, b.get("text", ""))
        elif t == "bullet":
            txt = b.get("text", "")
            if txt.startswith("•") or txt.startswith("·"):
                txt = txt.lstrip("•· ").strip()
                p = doc.add_paragraph(style="List Bullet")
            elif re.match(r"^[①-⑩]", txt):
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.6)
            else:
                p = doc.add_paragraph(style="List Bullet")
            rich_runs(p, txt, size=9.5)
        elif t == "subbullet":
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1.1)
            rich_runs(p, b.get("text", ""), size=9.2, color=MUTED)
        elif t == "p":
            para(doc, b.get("text", ""), size=9.5, color=MUTED)
        elif t == "note":
            note(doc, b.get("text", ""))
        elif t == "formula":
            formula_box(doc, b.get("text", ""))
        elif t == "matrix":
            matrix_table(doc, b.get("rows") or [], b.get("caption"))
        elif t == "table":
            rows = b.get("rows") or []
            if rows:
                table(doc, rows[0], rows[1:])
        elif t == "image":
            src = b.get("png") or b.get("src", "")
            path = os.path.join(ROOT, src.replace("/", os.sep))
            if os.path.exists(path):
                try:
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.add_run().add_picture(path, width=Cm(13.8))
                except Exception:
                    pass


# ---------- 1. remote sensing ----------
def doc_remote():
    from content import DATA
    homework = load_json("homework.json").get("assignments") or []
    notes = load_json("notes.json")
    glossary = open(os.path.join(ROOT, "assets", "glossary.js"), encoding="utf-8").read()
    gcount = len(re.findall(r"\{ch:\d+,", glossary))
    q_ch = sum(len(c.get("questions", [])) for c in DATA["chapters"])
    q_sup = len(DATA["supplement"].get("questions", []))
    qtotal = q_ch + q_sup

    doc = new_doc("遥感导论 · 期末复习总纲", "大二上 · 遥感 · %d 题 / 8 章课本目录 × %d 次标准作业" % (qtotal, len(homework)))
    h1(doc, "一、课程与考试总览")
    table(doc, ["项目", "内容"], [
        ["课程", "遥感导论（大二上 · 梅安新等教材）"],
        ["网站模块", "remote.html（课本章节与作业次序并存）"],
        ["题库", "%d 题：作业主干 %d 题 ＋ 教材补全 %d 题" % (qtotal, q_ch, q_sup)],
        ["章节与作业", "严格按《遥感导论》8 章目录；第 1—8 次标准作业全部上线"],
        ["中英术语", "%d 条，支持搜索、按章筛选、随机一条" % gcount],
        ["讲义补充", "%d 条，来自老师 30 页复习 PDF，按新 8 章对齐" % sum(len(x.get("points", [])) for x in notes)],
    ])
    para(doc, "复习顺序：先把《遥感导论》8 章知识脉络读成一条线，再按第 1—8 次顺序重做标准作业，最后刷题补术语。作业相当于老师的划重点；"
              "但仍有约 30% 的题不在作业里，需要过 PPT 和教材。")

    h1(doc, "二、课本章节框架（严格按《遥感导论》1—8 章目录）")
    for c in DATA["chapters"]:
        hws = c.get("homeworks") or []
        hw_str = "第 %s 次作业" % "、".join(str(x) for x in hws)
        h2(doc, "%02d %s（对应%s；本章题：%d）" % (c["id"], c["title"], hw_str, len(c.get("questions", []))))
        if c.get("sections"):
            note(doc, "课本节次：" + c["sections"])
        bullets(doc, c.get("points", [])[:5])

    h1(doc, "三、题库与作业对照")
    rows = []
    for c in DATA["chapters"]:
        hws = c.get("homeworks") or []
        hw_str = "第 %s 次" % "、".join(str(x) for x in hws)
        rows.append(["第 %d 章 %s" % (c["id"], c["title"]), hw_str, len(c.get("questions", [])), "已录入"])
    rows.append(["教材补全", "跨章补充", q_sup, "独立标签"])
    table(doc, ["《遥感导论》章节", "对应作业次序", "题量", "状态"], rows)

    h1(doc, "四、复习路线")
    numbered(doc, [
        "按《遥感导论》8 章过知识脉络：每章能用自己的话说明“研究什么—原理是什么—怎么用”。",
        "按次重做第 1—8 次标准作业：遮住答案写一遍，特别是英汉互译、名词解释、流程图、加减色法与滤波矩阵计算。",
        "刷 %d 题并整理错题：单选/多选自动判分，填空与简答按参考答案自评。" % qtotal,
        "考前背 %d 条中英术语 + 807 条教材附录（先附录 3 缩写，再附录 4 英汉词汇），重点看英中对应。" % gcount,
        "用模拟卷限时一次，检查时间分配和术语拼写。",
    ])

    h1(doc, "五、资料清单")
    table(doc, ["资料", "用途", "位置"], [
        ["遥感导论教材 PDF", "补作业之外的 30%", "assets/ebooks/download/remote.pdf"],
        ["第 1—8 次标准作业", "划重点、计算题、图示", "remote.html?tab=homeworks；本文件第六节"],
        ["老师复习讲义补充", "61 条遗漏知识点", "remote.html#notes"],
        ["中英术语表", "%d 条" % gcount, "remote.html?tab=glossary"],
        ["教材附录 3/4", "807 条英中词汇 / 缩写", "remote.html?tab=appendix"],
        ["遥感.pdf（原始）", "30 页复习笔记与 PPT", "课程资料/遥感/原始/遥感.pdf"],
    ])
    h1(doc, "六、按次收录：第 1—8 次作业标准答案（附对应章节）")
    para(doc, "严格按“第 1 次—第 8 次”顺序保存完整标准答案、示意图、矩阵计算与表格，并标明对应的《遥感导论》章节。")
    for hw in homework:
        h2(doc, "%s · %s（对应%s）" % (hw.get("title", ""), hw.get("subtitle", ""), hw.get("chapterLabel", "")))
        homework_blocks(doc, hw.get("blocks", []))

    sync_note(doc, ["src/content.py", "src/homework.json", "src/notes.json", "assets/glossary.js", "assets/rs-appendix-data.js"], ["remote.html"], num="七")
    return "遥感复习总纲.docx", doc


# ---------- 2/3. courses: nature & probability ----------
def doc_course(slug, filename, title, subtitle, sources, pages, extra_rows=None, extra_section=None):
    c = load_json("courses.json")[slug]
    doc = new_doc(title, subtitle)
    h1(doc, "一、考试与复习总览")
    rows = [["网站模块", "%s.html" % slug]]
    rows += [[x[0], x[1]] for x in c.get("exam", [])]
    if extra_rows:
        rows += extra_rows
    table(doc, ["项目", "内容"], rows)
    para(doc, c.get("intro", ""))

    h1(doc, "二、章节框架")
    for i, s in enumerate(c.get("sections", []), 1):
        h2(doc, "%02d %s" % (i, s["title"]))
        bullets(doc, s.get("points", []))
    if extra_section:
        extra_section(doc)

    h1(doc, "三、复习路线")
    numbered(doc, [p[1] + "：" + p[2] for p in c.get("plan", [])])

    h1(doc, "四、资料清单")
    table(doc, ["资料", "说明", "位置"], [[r[0], r[1], short_loc(r[2])] for r in c.get("resources", [])])

    practice = c.get("practice")
    if practice:
        h1(doc, "五、自测题")
        para(doc, practice.get("desc", ""))
        para(doc, practice.get("note", ""))
        para(doc, "题库在网站 %s#practice；答错自动进错题本，可看章节分布、导出和重练。本文档只列说明，题目以网站交互为准。" % pages[0].replace(".html", ""))
        h1(doc, "六、使用说明")
    else:
        h1(doc, "五、使用说明")
    para(doc, c.get("notice", ""))
    para(doc, "网站上的模块把章节、复习路线和资料放在同一页；这份文档用于打印、离线背诵和考前快速过一遍。")
    sync_note(doc, sources, pages)
    return filename, doc


# ---------- 4. maogai ----------
def doc_maogai():
    c = load_json("courses.json")["maogai"]
    bank = load_json("maogai_bank.json")
    special = load_json("maogai_special.json")
    meta = bank["meta"]
    doc = new_doc("毛概 · 期末复习总纲", "大二上 · 毛泽东思想和中国特色社会主义理论体系概论")
    h1(doc, "一、考试与复习总览")
    table(doc, ["项目", "内容"], [["网站模块", "maogai.html"]] + [[x[0], x[1]] for x in c.get("exam", [])])
    para(doc, c.get("intro", ""))

    h1(doc, "二、选择题纳入情况（本次核对）")
    para(doc, "结论：选择题已经纳入汇总资料，但原汇总只覆盖了 710 题；本次把《毛概期末考试题库》里未纳入的 355 题也解析进来，"
              "网站现在可以刷 %d 题。" % meta["total"])
    table(doc, ["来源", "题量", "状态", "说明"], [
        ["新教材章节题库", meta["new"], "已纳入", "《毛概选择题题库（去重汇总）》第一部分"],
        ["旧教材综合题库", meta["old"], "已纳入", "同上，第二部分；第 1—8 章优先"],
        ["期末补充题库", meta["supplement"], "本次补齐", "《毛概期末考试题库 1.pdf》，按题干去重后新增"],
        ["2024/2025 真题选择题", 100, "已上线", "maogai.html#real；2024、2025 各 50 题，带考点解析"],
        ["合计可刷", meta["total"] + 100, "网站已上线", "系统题库 1065 ＋ 真题 100；单选自动判分，多选少选/错选不得分"],
    ])
    note(doc, "原资料个别题目有错字或答案争议；遇到与教材、课后题不一致的，以教材和课后题为准。")
    para(doc, "2026 期末最新结构：20 单选（20 分，无多选）+ 5 简答（50 分）+ 1 材料分析（预计 30 分）；第五章不作为考点，老师建议读教材课后阅读文献备战材料分析题，作答要求“工整、关键词、清晰、多写点”。")
    para(doc, "网站另提供《大题背诵版》118 题（maogai.html?tab=essay，默认隐藏不考的第五章）以及《课后阅读文献（31+5 篇）与材料分析题实战（2 道真题 + 8 道 30 分仿真题）》（maogai.html?tab=materials）。")

    h1(doc, "三、高频考点（★ 优先）")
    para(doc, "从《毛概选择题专项》整理出 %d 条考点，其中 ★ 高频 %d 条。背法：先记冒号前的关键词，再记冒号后的关键术语。" %
         (len(special["points"]), sum(1 for p in special["points"] if p["star"])))
    current = ""
    for p in special["points"]:
        if not p["star"]:
            continue
        if p["chapter"] != current:
            current = p["chapter"]
            h2(doc, current)
        bullets(doc, ["%s：%s" % (p["keyword"], p["text"])])
    para(doc, "完整 %d 条考点在 maogai.html#points，可按章节、关键词、★ 筛选。" % len(special["points"]))

    h1(doc, "四、易混对比")
    para(doc, "考前最后一遍：把成对概念放在一起，用一句话说清区别。")
    table(doc, ["概念 A", "概念 B", "一句话区别"],
          [[x["a"], x["b"], x["diff"]] for x in special["confusions"]], widths=[4.0, 4.0, 8.0])

    h1(doc, "五、章节框架")
    for i, s in enumerate(c.get("sections", []), 1):
        h2(doc, "%02d %s" % (i, s["title"]))
        bullets(doc, s.get("points", []))

    h1(doc, "六、复习路线")
    numbered(doc, [p[1] + "：" + p[2] for p in c.get("plan", [])])
    para(doc, "选择题建议每天 1—2 章：新教材题库优先，旧教材第 1—8 章次之，期末补充题库用于查漏；真题 100 道放在考前一周限时做。")

    h1(doc, "七、资料清单")
    table(doc, ["资料", "说明", "位置"], [[r[0], r[1], short_loc(r[2])] for r in c.get("resources", [])])
    para(doc, "网站内提供系统题库 1065 道、真题 100 道、高频考点 256 条和易混对比 39 组；PDF 资料用于看解析和打印。")
    sync_note(doc, ["src/courses.json", "src/maogai_bank.json", "src/maogai_special.json", "src/maogai_materials.json"], ["maogai.html"], num="八")
    return "毛概复习总纲.docx", doc


# ---------- 5. python ----------
def doc_python():
    guide = load_json("python_guide.json")
    topics = load_json("python_topics.json")
    qs = load_json("python_questions.json")
    from collections import Counter
    types = Counter(q["type"] for q in qs)
    papers = Counter(q["paper"] for q in qs)

    doc = new_doc("Python 地理数据处理与分析 · 期末复习总纲", "大二上 · 599 题题库 ＋ 前一年回忆 22 题 ＋ 知识地图")
    h1(doc, "一、考试说明")
    table(doc, ["题型", "题量", "分值", "说明"],
          [[x["name"], "%d 题" % x["n"], "%d 分" % x["total"], x["note"]] for x in guide["exam"]["items"]])
    para(doc, "总分 %d 分。老师原话：考试题比复习题简单得多；程序设计题会给出逐行提示，基本几行代码。"
              "复习重点是 Matplotlib、Pandas、GeoPandas、类、GDAL 的基本用法。" % guide["exam"]["total"])
    bullets(doc, guide["exam"].get("notes", [])[:4])

    h1(doc, "二、知识框架")
    for layer in guide["layers"]:
        h2(doc, layer["name"] + "（" + layer["en"] + "）")
        mods = [m for m in guide["modules"] if m["layer"] == layer["id"]]
        for m in mods:
            n = topics["counts"].get(m["id"], 0)
            para(doc, "· %s：%s（题库匹配约 %d 题）" % (m["title"], m["why"], n))
            bullets(doc, m["points"][:4])

    h1(doc, "三、题库结构与覆盖")
    table(doc, ["题型", "题量"], [
        ["单项选择题", types.get("single", 0)],
        ["不定项选择题", types.get("multiple", 0)],
        ["填空题", sum(1 for q in qs if q["section"] == "三、填空题")],
        ["程序代码阅读题", sum(1 for q in qs if q["section"] == "四、程序代码阅读题")],
        ["程序设计题", sum(1 for q in qs if q["section"] == "五、程序设计题")],
        ["合计", len(qs)],
    ])
    para(doc, "十套卷每套约 60 题；第 3 套 59 题。题库保持原样，本文件与网站知识地图只做导航，不改题、不删题。")
    rows = []
    for m in guide["modules"]:
        rows.append([m["title"], topics["counts"].get(m["id"], 0),
                     "不足，需补课件" if topics["counts"].get(m["id"], 0) < 5 else "可刷题巩固"])
    table(doc, ["主题", "题库匹配题量", "建议"], rows)
    para(doc, "注意：Matplotlib 仅约 2 题，GeoPandas、GDAL 基本为 0；这不是题库遗漏，而是十套卷按语言与 OOP 组织。"
              "这三块必须回到课件和 notebook 亲手跑代码。")

    para(doc, "网站新增两个入口：知识地图每个模块的“做这一块”直接进入该主题题集；模拟卷新增“真实结构 100 分卷”（20 单选 + 10 不定项 + 10 填空 + 3 代码阅读 + 3 程序设计）。")

    recall = guide.get("recall")
    if recall:
        h1(doc, "四、前一年期末真题回忆版（22 题）")
        note(doc, recall.get("summary", ""))
        for grp in recall.get("groups", []):
            h2(doc, grp["name"])
            r_rows = []
            for it in grp.get("items", []):
                tag = "[盲区·必看] " if it.get("gap") else ""
                stem = tag + it["q"]
                if it.get("options"):
                    stem += " ／ " + "；".join(it["options"])
                r_rows.append([it["num"], stem, it["answer"], "%s（%s）" % (it.get("explain", ""), it.get("bankRef", ""))])
            table(doc, ["#", "题目", "答案", "解析与题库比对"], r_rows, widths=[0.9, 7.6, 2.0, 5.0])

    h1(doc, "五、复习路线")
    numbered(doc, [p[1] + "：" + p[2] for p in guide["plan"]])

    h1(doc, "六、原始资料")
    table(doc, ["资料", "用途"], [[s[0], s[1]] for s in guide["sources"]])
    para(doc, "原始文件位置：课程资料/Python/原始/（Python地理处理、python(面向对象开发)-BW）。"
              "题库与十套卷仍在 python.html；知识地图与回忆版在 python-guide.html。")
    sync_note(doc, ["src/python_questions.json", "src/python_guide.json", "src/python_topics.json"],
              ["python.html", "python-guide.html"], num="七")
    return "Python地理处理复习总纲.docx", doc


# ---------- 6. arcgis ----------
def doc_arcgis():
    c = load_json("courses.json")["arcgis"]
    a = load_json("arcgis_bank.json")
    from collections import Counter
    bank_types = Counter(x["type"] for x in a["bank"])
    doc = new_doc("ArcGIS 空间分析 · 期末复习总纲", "大二上 · GIS 空间分析 · %d 道客观题（含不定项）＋ 考前重点 ＋ 模板" % len(a["bank"]))
    h1(doc, "一、考试与复习总览")
    table(doc, ["项目", "内容"], [["网站模块", "arcgis.html"]] + [[x[0], x[1]] for x in a["exam"]])
    para(doc, c.get("intro", ""))

    h1(doc, "二、题库与模板")
    table(doc, ["内容", "数量", "说明"], [
        ["填空题", bank_types.get("fill", 0), "扫描件 25 页，自评"],
        ["单项选择题", bank_types.get("single", 0), "原扫描件单选，自动判分"],
        ["不定项专项", bank_types.get("multi", 0), "2026 考前重点（ArcScene/ArcGlobe 等）"],
        ["判断题", bank_types.get("judge", 0), "判断＋改正理由"],
        ["简答题", len(a["short"]), "按点自评"],
        ["分析题", len(a["analysis"]), "含气温随海拔变化插值"],
        ["名词解释", len(a["terms"]), "含英文与记忆骨架"],
        ["中英词汇", len(a["vocab"]), "必背 12 条"],
        ["底层算法", len(a["algorithms"]), "文字原理＋注释代码"],
        ["实操流程", len(a["workflows"]), "六个综合实验"],
        ["论述模板", len(a["essay"]["types"]), "三类实验＋五条金句"],
    ])
    note(doc, "题库主体来自课程扫描件《一填空题》25 页；2026-12 据老师最新通知更新选择题为“不定项选择题”，并补入表面创建与管理、ArcScene vs ArcGlobe 对比及气温随海拔变化插值。")

    hi = a.get("highlights")
    if hi:
        h1(doc, "三、最新考前重点（2026-12 老师划重点）")
        note(doc, hi.get("alert", ""))
        surf = hi.get("surface", {})
        if surf:
            h2(doc, surf.get("title", "一、表面创建与管理"))
            bullets(doc, surf.get("points", []))
        cmp_d = hi.get("compare", {})
        if cmp_d:
            h2(doc, cmp_d.get("title", "二、ArcScene 与 ArcGlobe 功能比较"))
            bullets(doc, cmp_d.get("summary", []))
            table(doc, ["功能 / 工具条", "ArcScene", "ArcGlobe"], cmp_d.get("rows", []), widths=[6.8, 3.8, 4.9])
        a08 = next((x for x in a.get("analysis", []) if x.get("id") == "ag-a08"), None)
        if a08:
            h2(doc, "三、" + a08["q"])
            bullets(doc, a08["answer"])
            if a08.get("tip"):
                note(doc, "思路：" + a08["tip"])

    h1(doc, "四、章节框架")
    for i, s in enumerate(c.get("sections", []), 1):
        h2(doc, "%02d %s" % (i, s["title"]))
        bullets(doc, s.get("points", []))

    h1(doc, "五、复习路线")
    numbered(doc, [p[1] + "：" + p[2] for p in a["plan"]])

    h1(doc, "六、资料清单")
    table(doc, ["资料", "说明", "位置"], [[r[0], r[1], short_loc(r[2])] for r in a["resources"]])
    para(doc, "题库已在 arcgis.html#quiz；本文件用于打印客观题答案、考前对比表、算法和模板。")

    fills = [i for i in a["bank"] if i["type"] == "fill"]
    singles = [i for i in a["bank"] if i["type"] == "single"]
    multis = [i for i in a["bank"] if i["type"] == "multi"]
    judges = [i for i in a["bank"] if i["type"] == "judge"]
    h1(doc, "七、客观题 %d 道（附答案）" % len(a["bank"]))
    para(doc, "填空 %d 道：先遮住右列自己写，再对照答案；不定项 %d 道为 2026 新题型专项；判断题的“改正”列就是考场要写的理由。" % (len(fills), len(multis)))
    h2(doc, "填空题 %d 道" % len(fills))
    rows = []
    for x in fills:
        rows.append([x["id"].replace("ag-f", ""), x["q"].replace("____", "______"), " / ".join(x["answers"])])
    table(doc, ["#", "题干", "答案"], rows, widths=[1.0, 10.5, 4.0])
    h2(doc, "单项选择题 %d 道" % len(singles))
    rows = []
    for x in singles:
        opts = "；".join("ABCD"[j] + " " + o for j, o in enumerate(x["options"]))
        rows.append([x["id"].replace("ag-s", ""), x["q"] + " ／ " + opts,
                     "ABCD"[x["answer"][0]] if isinstance(x["answer"], list) else "ABCD"[x["answer"]]])
    table(doc, ["#", "题干", "答案"], rows, widths=[1.0, 11.5, 2.0])
    if multis:
        h2(doc, "不定项选择题专项 %d 道（2026 新题型重点）" % len(multis))
        rows = []
        for x in multis:
            opts = "；".join("ABCD"[j] + " " + o for j, o in enumerate(x["options"]))
            ans_str = "".join("ABCD"[k] for k in x["answer"])
            rows.append([x["id"].replace("ag-m", ""), x["q"] + " ／ " + opts, ans_str, x.get("explain", "")])
        table(doc, ["#", "题干与选项", "答案", "解析"], rows, widths=[0.9, 8.2, 1.4, 5.0])
    h2(doc, "判断题 %d 道" % len(judges))
    rows = []
    for x in judges:
        rows.append([x["id"].replace("ag-j", ""), "对" if x["answer"] else "错", x["q"], x["explain"]])
    table(doc, ["#", "判断", "题干", "改正/解析"], rows, widths=[1.0, 1.2, 7.0, 6.3])

    h1(doc, "八、算法与实操速记")
    for algo in a["algorithms"]:
        h2(doc, "算法 · " + algo["title"])
        para(doc, algo["principle"])
        if algo.get("steps"):
            numbered(doc, algo["steps"])
        if algo.get("example"):
            bullets(doc, algo["example"])
        if algo.get("code"):
            para(doc, "C 语言注释代码：", size=9.5, color=MUTED)
            code_block(doc, algo["code"])
        if algo.get("pyCode"):
            para(doc, "Python 参考代码：", size=9.5, color=MUTED)
            code_block(doc, algo["pyCode"])
        para(doc, "答题：" + algo["exam"])
    for wf in a["workflows"]:
        h2(doc, "实操 · " + wf["title"])
        para(doc, wf["goal"])
        numbered(doc, wf["steps"])
        para(doc, "考场写法： " + wf["exam"])

    sync_note(doc, ["src/courses.json", "src/arcgis_bank.json"], ["arcgis.html"], num="九")
    return "ArcGIS空间分析复习总纲.docx", doc


# ---------- index ----------
def write_index(names):
    path = os.path.join(OUT_DIR, "00_目录与同步说明.md")
    lines = [
        "# 系统整理好的复习资料",
        "",
        "一个科目一份总纲，均由网站数据自动生成，不是手写稿。",
        "",
        "| 科目 | 文档 | 对应网站 |",
        "|---|---|---|",
        "| 遥感 | 遥感复习总纲.docx（含“六、分章作业原文”） | remote.html |",
        "| 自然地理学 | 自然地理学复习总纲.docx | nature-geo.html |",
        "| 概率论 | 概率论复习总纲.docx | probability.html |",
        "| 毛概 | 毛概复习总纲.docx（含高频考点/易混/章节框架） | maogai.html |",
        "| Python | Python地理处理复习总纲.docx | python.html / python-guide.html |",
        "| ArcGIS | ArcGIS空间分析复习总纲.docx | arcgis.html |",
        "",
        "## 同步方式",
        "",
        "内容以网站数据为准。改完网站后运行：",
        "",
        "```powershell",
        "cd E:\\地信复习系统",
        "python tools/check_site.py",
        "python build.py",
        "python tools/export_summaries.py",
        "```",
        "",
        "如果补了新的遥感作业（例如第五章）：",
        "",
        "1. 把 `第五章作业.docx` 放进 `课程资料/遥感/作业分章/`；",
        "2. 运行 `python tools/sync_content.py`；",
        "3. 它会依次执行作业抽取、建站和本文件夹的总纲导出。",
        "",
        "生成日期：" + TODAY,
    ]
    open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("written", path)


def doc_nature():
    return doc_course(
        "nature-geo", "自然地理学复习总纲.docx",
        "自然地理学 · 期末复习总纲（极简清爽版 v3.0）",
        "大二上 · 11 道核心重点精讲 + 全 8 章知识体系 + 21 张高清晰矢量图 + 150 题交互自测",
        ["src/courses.json", "src/nature_notes.md", "src/nature_bank.json"],
        ["nature-geo.html", "nature-notes.html"],
        extra_rows=[
            ["版本", "v3.0 · 2027-01（极简清爽高分版）"],
            ["手册同步", "02_自然地理学_期末满分手册_2027-01.pdf（已移出选择题，按考卷顺序编排）"],
        ],
    )


def main():
    out_dir = OUT_DIR
    args = sys.argv[1:]
    if "--out" in args:
        idx = args.index("--out")
        out_dir = args[idx + 1]
        args = args[:idx] + args[idx + 2:]
    os.makedirs(out_dir, exist_ok=True)
    if args:
        single_map = {
            "remote": doc_remote,
            "nature": doc_nature,
            "python": doc_python,
            "arcgis": doc_arcgis,
            "maogai": doc_maogai,
        }
        for key in args:
            fn = single_map.get(key)
            if not fn:
                print("unknown target:", key)
                continue
            fname, doc = fn()
            path = os.path.join(out_dir, fname)
            doc.save(path)
            print("written", path)
        return
    jobs = [doc_remote(), doc_python(), doc_arcgis(), doc_maogai()]
    jobs.append(doc_nature())
    jobs.append(doc_course(
        "probability", "概率论复习总纲.docx",
        "概率论与数理统计 · 期末复习总纲", "大二上 · 2026 最新题型：填空 / 判断 / 计算 · PPT 原题优先",
        ["src/courses.json", "src/probability_bank.json"], ["probability.html"],
        extra_rows=[["原题优先级", "老师 PPT 上的题 > 2022—2023 期末卷 > 教材习题"]]))
    names = []
    for fname, doc in jobs:
        path = os.path.join(out_dir, fname)
        doc.save(path)
        names.append(fname)
        print("written", path)
    write_index(names)


if __name__ == "__main__":
    main()
