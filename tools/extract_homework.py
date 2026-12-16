# -*- coding: utf-8 -*-
"""Extract the completed homework docx files into a web-readable JSON."""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _default_base():
    env_dir = os.environ.get("ORBIT_MATERIALS_DIR")
    if env_dir:
        return os.path.join(env_dir, "遥感", "作业分章")
    if os.name == "nt":
        return os.path.expanduser(r"~\Desktop\地信大二上\课程资料\遥感\作业分章")
    wsl_dir = "/mnt/c/Users/Lenovo/Desktop/地信大二上/课程资料/遥感/作业分章"
    if os.path.isdir(wsl_dir):
        return wsl_dir
    return os.path.expanduser("~/Desktop/地信大二上/课程资料/遥感/作业分章")


BASE = _default_base()
OUT = os.path.join(ROOT, "src", "homework.json")
IMG_DIR = os.path.join(ROOT, "assets", "homework")

CN = {1: "一", 2: "二", 3: "三", 4: "四", 5: "五", 6: "六", 7: "七", 8: "八"}
SUBTITLES = {
    1: "绪论",
    2: "电磁辐射与地物光谱特征",
    3: "遥感平台",
    4: "遥感传感器",
    5: "遥感图像处理",
    6: "遥感图像解译",
    7: "遥感应用",
    8: "3S综合应用",
}

SECTION_RE = re.compile(r"^[一二三四五六七八九十]+、")
Q_RE = re.compile(r"^\d+[.、]")
SUB_RE = re.compile(r"^（\d+）|^\d+）")
BULLET_RE = re.compile(r"^[•·①②③④⑤⑥⑦⑧⑨⑩]")


def classify(text):
    t = text.strip()
    if not t:
        return None
    if SECTION_RE.match(t):
        return "h2"
    if t.startswith("答：") or t.startswith("解："):
        return "answer"
    if Q_RE.match(t):
        return "q"
    if t.startswith("注："):
        return "note"
    if SUB_RE.match(t) or BULLET_RE.match(t):
        return "bullet"
    return "p"


def extract_images(paragraph, doc, ch, counter):
    from docx.oxml.ns import qn

    blips = paragraph._p.xpath(".//a:blip")
    blocks = []
    for blip in blips:
        rid = blip.get(qn("r:embed"))
        if not rid:
            continue
        part = doc.part.related_parts.get(rid)
        if not part:
            continue
        ext = "png" if "png" in (part.content_type or "") else "jpg"
        name = f"ch{ch}-{counter[0]}.{ext}"
        path = os.path.join(IMG_DIR, name)
        with open(path, "wb") as f:
            f.write(part.blob)
        blocks.append({"type": "image", "src": f"assets/homework/{name}"})
        counter[0] += 1
    return blocks


def extract(ch, fname, title, subtitle):
    from docx import Document
    from docx.oxml.ns import qn

    doc = Document(os.path.join(BASE, fname))
    blocks = []
    counter = [1]
    body = doc.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            from docx.text.paragraph import Paragraph
            p = Paragraph(child, doc)
            text = p.text.strip()
            if not text:
                # still could contain an image
                for b in extract_images(p, doc, ch, counter):
                    blocks.append(b)
                continue
            if text == title or text == subtitle:
                continue
            # tables can't occur inside a paragraph; images can
            imgs = extract_images(p, doc, ch, counter)
            for b in imgs:
                blocks.append(b)
            kind = classify(text)
            if kind:
                blocks.append({"type": kind, "text": text})
        elif child.tag == qn("w:tbl"):
            from docx.table import Table
            table = Table(child, doc)
            rows = []
            for row in table.rows:
                cells = []
                seen = set()
                for cell in row.cells:
                    if id(cell._tc) in seen:
                        continue
                    seen.add(id(cell._tc))
                    cells.append(cell.text.replace("\n", "\n").strip())
                if any(cells):
                    rows.append(cells)
            if not rows:
                continue
            if len(rows) == 1 and len(rows[0]) == 1:
                blocks.append({"type": "formula", "text": rows[0][0]})
            else:
                blocks.append({"type": "table", "rows": rows})
    # drop leading preamble paragraphs (title/subtitle variants)
    while blocks and blocks[0].get("type") == "p":
        blocks.pop(0)
    return {"chapter": ch, "title": title, "subtitle": subtitle, "blocks": blocks}


def main():
    if not os.path.isdir(BASE):
        print("跳过作业抽取：未找到本机桌面遥感作业源目录：", BASE)
        print("说明：该脚本仅用于从本机 Word 原稿同步作业，协作者无需运行，原有 src/homework.json 未改动。")
        sys.exit(2)

    found_any = any(os.path.exists(os.path.join(BASE, "第%s章作业.docx" % CN[ch])) for ch in range(1, 9))
    if not found_any:
        print("错误：目录存在但未找到任何“第X章作业.docx”，拒绝覆盖已有 src/homework.json：", BASE)
        sys.exit(2)

    os.makedirs(IMG_DIR, exist_ok=True)
    existing = {}
    if os.path.isfile(OUT):
        try:
            prev = json.load(open(OUT, encoding="utf-8"))
            existing = {c.get("chapter"): c for c in prev.get("chapters", []) if c.get("chapter")}
        except Exception:
            existing = {}

    chapters = []
    for ch in range(1, 9):
        fname = "第%s章作业.docx" % CN[ch]
        title = "第%s章作业" % CN[ch]
        path = os.path.join(BASE, fname)
        if not os.path.exists(path):
            if ch in existing and existing[ch].get("blocks"):
                chapters.append(existing[ch])
                print(ch, title, "missing docx -> preserved existing", len(existing[ch]["blocks"]), "blocks")
            else:
                chapters.append({"chapter": ch, "title": title, "subtitle": SUBTITLES[ch],
                                 "status": "soon", "blocks": []})
                print(ch, title, "missing -> soon")
            continue
        data = extract(ch, fname, title, SUBTITLES[ch])
        chapters.append(data)
        print(ch, title, len(data["blocks"]), "blocks")
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"chapters": chapters}, f, ensure_ascii=False, indent=1)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
