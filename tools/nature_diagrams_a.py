# -*- coding: utf-8 -*-
"""Textbook-faithful SVG diagrams (Part A: Chapters 2–4, Figures 1–12), QA-polished."""
from build_nature_diagrams import C, esc, svg_wrap


def q2c(x0, y0, qx, qy, x2, y2):
    """Exact quadratic-to-cubic Bezier path (CairoSVG Q hardcodes marker angle=0)."""
    c1x = x0 + (qx - x0) * 2 / 3
    c1y = y0 + (qy - y0) * 2 / 3
    c2x = x2 + (qx - x2) * 2 / 3
    c2y = y2 + (qy - y2) * 2 / 3
    return f"M {x0:.1f} {y0:.1f} C {c1x:.1f} {c1y:.1f}, {c2x:.1f} {c2y:.1f}, {x2:.1f} {y2:.1f}"


def fig2_33_earth_layers():
    """图 2.33 地球内部圈层结构与地震波速变化（教材 P35）"""
    w, h = 760, 412
    b = []
    layers = [
        (66, 86, "#e5e7eb", "A 地壳（大陆平均 33 km）", ""),
        (86, 124, "#dbeafe", "B 上地幔顶部 + 软流圈（60~250 km）", "岩石圈=地壳+软流圈以上"),
        (124, 174, "#bfdbfe", "C 上地幔下部（至 1000 km 雷波蒂面）", ""),
        (174, 240, "#fde68a", "D 下地幔（1000~2900 km）", "纵波/横波均可通过"),
        (240, 306, "#fca5a5", "E 外核（2900~4640 km）", "横波消失，呈液态/熔融"),
        (306, 328, "#f87171", "F 过渡层（4640~5155 km）", ""),
        (328, 364, "#ef4444", "G 内核（5155~6371 km）", "固态"),
    ]
    for y1, y2, fill, lbl, sub in layers:
        b.append(f'<rect x="48" y="{y1}" width="292" height="{y2-y1}" fill="{fill}" stroke="#64748b" stroke-width="0.9"/>')
        cy = (y1 + y2) / 2
        txt_col = "#ffffff" if fill in ("#f87171", "#ef4444") else C["ink"]
        if sub and (y2 - y1) >= 30:
            b.append(f'<text x="60" y="{cy-3:.1f}" font-size="11" font-weight="600" fill="{txt_col}">{esc(lbl)}</text>')
            b.append(f'<text x="60" y="{cy+12:.1f}" font-size="9.8" fill="{txt_col}" opacity="0.92">{esc(sub)}</text>')
        else:
            b.append(f'<text x="60" y="{cy+4:.1f}" font-size="10.8" font-weight="600" fill="{txt_col}">{esc(lbl)}</text>')

    b.append(f'<line x1="42" y1="86" x2="720" y2="86" stroke="{C["blue"]}" stroke-width="2" stroke-dasharray="6,3"/>')
    b.append(f'<line x1="42" y1="240" x2="720" y2="240" stroke="{C["red"]}" stroke-width="2" stroke-dasharray="6,3"/>')
    b.append(f'<rect x="348" y="73" width="144" height="22" rx="4" fill="{C["blue_lt"]}" stroke="{C["blue"]}" stroke-width="1"/>')
    b.append(f'<text x="420" y="88" text-anchor="middle" font-size="11" font-weight="700" fill="{C["blue"]}">莫霍面（33 km）</text>')
    b.append(f'<rect x="348" y="227" width="152" height="22" rx="4" fill="{C["red_lt"]}" stroke="{C["red"]}" stroke-width="1"/>')
    b.append(f'<text x="424" y="242" text-anchor="middle" font-size="11" font-weight="700" fill="{C["red"]}">古登堡面（2900 km）</text>')

    b.append(f'<rect x="515" y="66" width="205" height="298" fill="{C["panel"]}" stroke="{C["line"]}" stroke-width="1"/>')
    for v in (0, 5, 10, 15):
        vx = 520 + v * 12.6
        b.append(f'<line x1="{vx:.1f}" y1="66" x2="{vx:.1f}" y2="364" stroke="{C["line"]}" stroke-width="0.7" stroke-dasharray="2,3"/>')
        b.append(f'<text x="{vx:.1f}" y="61" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">{v}</text>')
    b.append(f'<text x="618" y="50" text-anchor="middle" font-size="10.5" font-weight="600" fill="{C["ink"]}">地震波速度（km/s）</text>')

    p_pts = [
        (520 + 6.5 * 12.6, 66),
        (520 + 7.6 * 12.6, 85),
        (520 + 8.0 * 12.6, 87),
        (520 + 7.8 * 12.6, 104),
        (520 + 11.4 * 12.6, 174),
        (520 + 13.32 * 12.6, 239),
        (520 + 8.1 * 12.6, 241),
        (520 + 10.3 * 12.6, 306),
        (520 + 11.2 * 12.6, 364),
    ]
    b.append('<path d="M ' + " L ".join(f"{x:.1f},{y:.1f}" for x, y in p_pts) + f'" fill="none" stroke="{C["blue"]}" stroke-width="2.4"/>')
    b.append(f'<text x="664" y="156" font-size="10.5" font-weight="700" fill="{C["blue"]}">纵波 P</text>')
    # Placed clearly to the right of the P-wave curve (curve x≈620 at y=98)
    b.append(f'<text x="628" y="102" font-size="9.2" font-weight="600" fill="{C["blue"]}">7.6→8.0</text>')
    b.append(f'<text x="632" y="258" font-size="9.2" font-weight="600" fill="{C["blue"]}">13.32→8.1</text>')

    s_pts = [
        (520 + 3.7 * 12.6, 66),
        (520 + 4.2 * 12.6, 85),
        (520 + 4.4 * 12.6, 87),
        (520 + 4.3 * 12.6, 104),
        (520 + 6.4 * 12.6, 174),
        (520 + 7.11 * 12.6, 239),
        (520, 241),
    ]
    b.append('<path d="M ' + " L ".join(f"{x:.1f},{y:.1f}" for x, y in s_pts) + f'" fill="none" stroke="{C["red"]}" stroke-width="2.2"/>')
    b.append(f'<text x="536" y="156" font-size="10.5" font-weight="700" fill="{C["red"]}">横波 S</text>')
    b.append(f'<text x="524" y="266" font-size="9.5" font-weight="600" fill="{C["red"]}">横波在古登堡面</text>')
    b.append(f'<text x="524" y="280" font-size="9.5" font-weight="600" fill="{C["red"]}">完全消失（0 km/s）</text>')

    b.append(f'<text x="380" y="390" text-anchor="middle" font-size="10" fill="{C["muted"]}">注：据吴成基《自然地理学》P34–38 及表 2.3/图 2.33 绘制；莫霍面划分地壳与地幔，古登堡面划分地幔与地核。</text>')
    return svg_wrap(w, h, "图 2.33 地球内部圈层结构与地震波速变化示意图", "\n  ".join(b), "依据教材 P34–38；莫霍面（33 km）与古登堡面（2900 km）波速突变特征")


def fig3_3_weathering_crust():
    """图 3.3 风化壳剖面（教材 P51）"""
    w, h = 760, 355
    b = []
    bands = [
        (68, 108, "#d9f99d", "5. 土壤（土壤层）", "腐殖质、矿物质、水、空气（风化最终产物）", ""),
        (108, 166, "#fca5a5", "4. 砖红土残积层", "Al、Fe 残留富集（铝土矿、赤铁矿）", "Si 淋失 →"),
        (166, 224, "#fde68a", "3. 高岭土残积层", "Si、Al、Fe 残留（高岭石、蒙脱石等黏土矿物）", "K、Na、Ca、Mg 淋失 →"),
        (224, 272, "url(#dots-gravel)", "2. 碎石角砾层", "物理风化机械破碎形成的碎屑产物", ""),
        (272, 316, "url(#hatch-rock)", "1. 未风化的基岩", "原岩未受风化破坏", ""),
    ]
    for y1, y2, fill, name, desc, leach in bands:
        b.append(f'<rect x="70" y="{y1}" width="370" height="{y2-y1}" fill="{fill}" stroke="#475569" stroke-width="1.1"/>')
        cy = (y1 + y2) / 2
        if fill.startswith("url("):
            b.append(f'<rect x="78" y="{y1+6}" width="265" height="{y2-y1-12}" rx="4" fill="#ffffff" opacity="0.82"/>')
        b.append(f'<text x="86" y="{cy-2:.1f}" font-size="12" font-weight="700" fill="{C["ink"]}">{esc(name)}</text>')
        b.append(f'<text x="86" y="{cy+14:.1f}" font-size="10.2" fill="{C["muted"]}">{esc(desc)}</text>')
        if leach:
            b.append(f'<line x1="448" y1="{cy:.1f}" x2="528" y2="{cy:.1f}" stroke="{C["blue"]}" stroke-width="2" marker-end="url(#arr-blue)"/>')
            b.append(f'<text x="536" y="{cy+4:.1f}" font-size="11" font-weight="600" fill="{C["blue"]}">{esc(leach)}</text>')

    b.append(f'<line x1="44" y1="312" x2="44" y2="74" stroke="{C["green"]}" stroke-width="2.2" marker-end="url(#arr-green)"/>')
    b.append(f'<text x="26" y="196" text-anchor="middle" font-size="11" font-weight="700" fill="{C["green"]}" transform="rotate(-90 26 196)">自下而上风化增强（1 → 5）</text>')
    b.append(f'<text x="424" y="142" text-anchor="end" font-size="10.5" font-weight="700" fill="{C["red"]}">Al·Fe ↓</text>')
    b.append(f'<text x="424" y="200" text-anchor="end" font-size="10.5" font-weight="700" fill="{C["amber"]}">Si·Al·Fe ↓</text>')

    b.append(f'<text x="380" y="340" text-anchor="middle" font-size="10" fill="{C["muted"]}">勘误说明：教材 P51 图 3.3 标明第 4 层 Si 淋失、Al·Fe 残留（正确）；同页正文误将“硅”写为砖红土残积层难溶残留元素。</text>')
    return svg_wrap(w, h, "图 3.3 风化壳剖面示意图（自下而上五层）", "\n  ".join(b), "依据教材 P51 图 3.3 完整还原")


def fig3_6_rock_cycle():
    """图 3.6 三大类岩石循环图（教材 P58，全部 9 条箭头完整还原）"""
    w, h = 760, 455
    b = []
    # Left vertical T axis (低温 ↔ 高温)
    b.append(f'<line x1="58" y1="128" x2="58" y2="384" stroke="{C["ink"]}" stroke-width="1.8" marker-start="url(#arr)" marker-end="url(#arr)"/>')
    b.append(f'<text x="58" y="114" text-anchor="middle" font-size="12" font-weight="700" fill="{C["blue"]}">低温</text>')
    b.append(f'<text x="58" y="402" text-anchor="middle" font-size="12" font-weight="700" fill="{C["red"]}">高温</text>')

    # Horizontal 地表 dashed line across both sides
    b.append(f'<line x1="58" y1="128" x2="306" y2="128" stroke="{C["ink"]}" stroke-width="1.3" stroke-dasharray="7,5"/>')
    b.append(f'<line x1="454" y1="128" x2="680" y2="128" stroke="{C["ink"]}" stroke-width="1.3" stroke-dasharray="7,5"/>')
    b.append(f'<text x="692" y="132" font-size="12" font-weight="700" fill="{C["ink"]}">地表</text>')

    # Three rock boxes
    b.append(f'<rect x="310" y="106" width="140" height="46" rx="8" fill="url(#hatch-sed)" stroke="{C["amber"]}" stroke-width="2"/>')
    b.append(f'<text x="380" y="134" text-anchor="middle" font-size="14" font-weight="700" fill="{C["ink"]}">沉积岩</text>')

    b.append(f'<rect x="145" y="300" width="140" height="46" rx="8" fill="url(#hatch-ign)" stroke="{C["red"]}" stroke-width="2"/>')
    b.append(f'<text x="215" y="328" text-anchor="middle" font-size="14" font-weight="700" fill="{C["ink"]}">岩浆岩</text>')

    b.append(f'<rect x="475" y="300" width="140" height="46" rx="8" fill="url(#hatch-meta)" stroke="{C["purple"]}" stroke-width="2"/>')
    b.append(f'<text x="545" y="328" text-anchor="middle" font-size="14" font-weight="700" fill="{C["ink"]}">变质岩</text>')

    # --- 3 SELF-LOOPS ---
    b.append(f'<path d="M 332 103 C 315 58, 445 58, 428 103" fill="none" stroke="{C["amber"]}" stroke-width="1.8" marker-end="url(#arr-amber)"/>')
    b.append(f'<text x="380" y="64" text-anchor="middle" font-size="11" font-weight="600" fill="{C["amber"]}">风化、沉积</text>')

    b.append(f'<path d="M 170 349 C 148 386, 282 386, 260 349" fill="none" stroke="{C["red"]}" stroke-width="1.8" marker-end="url(#arr-red)"/>')
    b.append(f'<text x="215" y="402" text-anchor="middle" font-size="11" font-weight="600" fill="{C["red"]}">熔融（→岩浆→冷凝）</text>')

    b.append(f'<path d="M 500 349 C 478 386, 612 386, 590 349" fill="none" stroke="{C["purple"]}" stroke-width="1.8" marker-end="url(#arr-purple)"/>')
    b.append(f'<text x="545" y="402" text-anchor="middle" font-size="10.5" font-weight="600" fill="{C["purple"]}">温度、压力变形、重结晶</text>')

    # --- 6 INTER-ROCK ARROWS (cubic Beziers so CairoSVG rotates arrowheads along exact tangents) ---
    # 岩浆岩 → 沉积岩
    b.append(f'<path d="{q2c(175, 297, 164, 182, 304, 136)}" fill="none" stroke="{C["amber"]}" stroke-width="2" marker-end="url(#arr-amber)"/>')
    b.append(f'<text x="150" y="205" text-anchor="middle" font-size="11" font-weight="600" fill="{C["amber"]}">风化、沉积</text>')
    b.append(f'<text x="150" y="219" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">（含搬运、成岩）</text>')

    # 沉积岩 → 岩浆岩
    b.append(f'<path d="{q2c(334, 155, 280, 225, 236, 296)}" fill="none" stroke="{C["red"]}" stroke-width="2" marker-end="url(#arr-red)"/>')
    b.append(f'<text x="310" y="236" text-anchor="middle" font-size="11" font-weight="700" fill="{C["red"]}">熔融</text>')

    # 变质岩 → 沉积岩
    b.append(f'<path d="{q2c(585, 297, 596, 182, 458, 136)}" fill="none" stroke="{C["amber"]}" stroke-width="2" marker-end="url(#arr-amber)"/>')
    b.append(f'<text x="618" y="205" text-anchor="middle" font-size="11" font-weight="600" fill="{C["amber"]}">风化、沉积</text>')
    b.append(f'<text x="618" y="219" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">（含搬运、成岩）</text>')

    # 沉积岩 → 变质岩 (label placed cleanly left of curve at x=428)
    b.append(f'<path d="{q2c(426, 155, 480, 225, 524, 296)}" fill="none" stroke="{C["purple"]}" stroke-width="2" marker-end="url(#arr-purple)"/>')
    b.append(f'<text x="424" y="220" text-anchor="middle" font-size="10.2" font-weight="600" fill="{C["purple"]}">温度、压力变形、</text>')
    b.append(f'<text x="424" y="234" text-anchor="middle" font-size="10.2" font-weight="600" fill="{C["purple"]}">重结晶</text>')

    # 岩浆岩 → 变质岩
    b.append(f'<path d="{q2c(289, 313, 380, 288, 471, 313)}" fill="none" stroke="{C["purple"]}" stroke-width="2" marker-end="url(#arr-purple)"/>')
    b.append(f'<text x="380" y="286" text-anchor="middle" font-size="10.5" font-weight="600" fill="{C["purple"]}">温度、压力变形、重结晶</text>')

    # 变质岩 → 岩浆岩
    b.append(f'<path d="{q2c(471, 335, 380, 358, 291, 335)}" fill="none" stroke="{C["red"]}" stroke-width="2" marker-end="url(#arr-red)"/>')
    b.append(f'<text x="380" y="362" text-anchor="middle" font-size="11" font-weight="700" fill="{C["red"]}">熔融</text>')

    b.append(f'<text x="380" y="434" text-anchor="middle" font-size="10" fill="{C["muted"]}">注：完整还原教材 P58 图 3.6 全部 9 条箭头（6 互转 + 3 自循环）；勘误补注：沉积岩形成还经搬运与成岩，熔融须生成岩浆再冷凝成岩浆岩。</text>')
    return svg_wrap(w, h, "图 3.6 三大类岩石循环图（全部 9 条转化路径）", "\n  ".join(b), "依据教材 P58 图 3.6；纵轴低温→高温，横虚线示地表")


def fig3_7_8_transgression_contact():
    """图 3.7 海侵/海退层位 & 图 3.8 平行不整合/角度不整合（教材 P61–62）"""
    w, h = 760, 355
    b = []
    # Left half: Fig 3.7
    b.append(f'<rect x="28" y="60" width="328" height="256" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    b.append(f'<text x="192" y="82" text-anchor="middle" font-size="12.5" font-weight="700" fill="{C["ink"]}">图 3.7 海侵层位（A）与海退层位（B）</text>')

    b.append(f'<text x="112" y="104" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["blue"]}">A. 海侵（地壳↓）</text>')
    for y1, y2, fill, lbl in [
        (114, 162, "#dbeafe", "页岩（细）"),
        (162, 210, "url(#dots-sand)", "砂岩（中）"),
        (210, 258, "url(#dots-gravel)", "砾岩（粗）"),
    ]:
        b.append(f'<rect x="56" y="{y1}" width="112" height="{y2-y1}" fill="{fill}" stroke="#475569" stroke-width="1"/>')
        if "gravel" in fill:
            b.append(f'<rect x="74" y="{y1+12}" width="76" height="22" rx="4" fill="#ffffff" opacity="0.85"/>')
        b.append(f'<text x="112" y="{(y1+y2)/2+4:.1f}" text-anchor="middle" font-size="11" font-weight="600" fill="{C["ink"]}">{lbl}</text>')
    b.append(f'<text x="112" y="278" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["blue"]}">下粗上细</text>')
    b.append(f'<text x="112" y="296" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">海水浸漫陆地</text>')

    b.append(f'<text x="272" y="104" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["amber"]}">B. 海退（地壳↑）</text>')
    for y1, y2, fill, lbl in [
        (114, 162, "url(#dots-gravel)", "砾岩（粗）"),
        (162, 210, "url(#dots-sand)", "砂岩（中）"),
        (210, 258, "#dbeafe", "页岩（细）"),
    ]:
        b.append(f'<rect x="216" y="{y1}" width="112" height="{y2-y1}" fill="{fill}" stroke="#475569" stroke-width="1"/>')
        if "gravel" in fill:
            b.append(f'<rect x="234" y="{y1+12}" width="76" height="22" rx="4" fill="#ffffff" opacity="0.85"/>')
        b.append(f'<text x="272" y="{(y1+y2)/2+4:.1f}" text-anchor="middle" font-size="11" font-weight="600" fill="{C["ink"]}">{lbl}</text>')
    b.append(f'<text x="272" y="278" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["amber"]}">下细上粗</text>')
    b.append(f'<text x="272" y="296" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">海水让位于大陆</text>')

    # Right half: Fig 3.8
    b.append(f'<rect x="374" y="60" width="358" height="256" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    b.append(f'<text x="553" y="82" text-anchor="middle" font-size="12.5" font-weight="700" fill="{C["ink"]}">图 3.8 地层接触关系（整合 / 不整合）</text>')

    # 1) 整合
    b.append(f'<text x="438" y="104" text-anchor="middle" font-size="11" font-weight="700" fill="{C["green"]}">整合接触</text>')
    for i, (col, lbl) in enumerate([("#e0f2fe", "新地层 4"), ("#fef3c7", "3"), ("#e5e7eb", "2"), ("#cbd5e1", "老地层 1")]):
        y = 116 + i * 34
        b.append(f'<rect x="392" y="{y}" width="92" height="34" fill="{col}" stroke="#475569" stroke-width="1"/>')
        b.append(f'<text x="438" y="{y+21}" text-anchor="middle" font-size="10" fill="{C["ink"]}">{lbl}</text>')
    b.append(f'<text x="438" y="274" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">产状一致</text>')
    b.append(f'<text x="438" y="290" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">连续无缺失</text>')

    # 2) 平行不整合 (seamless erosion surface without stray horizontal rect borders behind wave)
    b.append(f'<text x="553" y="104" text-anchor="middle" font-size="11" font-weight="700" fill="{C["blue"]}">a. 平行不整合</text>')
    b.append(f'<rect x="507" y="116" width="92" height="36" fill="#e0f2fe" stroke="#475569" stroke-width="1"/>')
    b.append(f'<text x="553" y="138" text-anchor="middle" font-size="10" fill="{C["ink"]}">新地层 4</text>')
    b.append(f'<path d="M 507 152 L 599 152 L 599 184 Q 588 189 576 184 T 553 184 T 530 184 T 507 184 Z" fill="#fef3c7" stroke="#475569" stroke-width="1"/>')
    b.append(f'<text x="553" y="171" text-anchor="middle" font-size="10" fill="{C["ink"]}">3</text>')
    b.append(f'<path d="M 507 184 Q 519 179 530 184 T 553 184 T 576 184 T 599 184 L 599 252 L 507 252 Z" fill="#cbd5e1" stroke="#475569" stroke-width="1"/>')
    b.append(f'<path d="M 507 184 Q 519 179 530 184 T 553 184 T 576 184 T 599 184" fill="none" stroke="{C["red"]}" stroke-width="2.2"/>')
    b.append(f'<text x="553" y="222" text-anchor="middle" font-size="10" fill="{C["ink"]}">老地层 1（缺 2）</text>')
    b.append(f'<text x="553" y="274" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">产状平行、有缺失</text>')
    b.append(f'<text x="553" y="290" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">（传统称假整合）</text>')

    # 3) 角度不整合 (clip strictly to wavy unconformity surface; no straight line across red wave!)
    wave_ang = "M 622 184 Q 634 179 645 184 T 668 184 T 691 184 T 714 184"
    b.append(f'<defs><clipPath id="fold-clip"><path d="{wave_ang} L 714 252 L 622 252 Z"/></clipPath></defs>')
    b.append(f'<text x="668" y="104" text-anchor="middle" font-size="11" font-weight="700" fill="{C["red"]}">b. 角度不整合</text>')
    b.append(f'<rect x="622" y="116" width="92" height="34" fill="#e0f2fe" stroke="#475569" stroke-width="1"/>')
    b.append(f'<text x="668" y="137" text-anchor="middle" font-size="10" fill="{C["ink"]}">新水平地层</text>')
    b.append(f'<path d="M 622 150 L 714 150 L 714 184 Q 703 189 691 184 T 668 184 T 645 184 T 622 184 Z" fill="#fef3c7" stroke="#475569" stroke-width="1"/>')
    b.append(f'<g clip-path="url(#fold-clip)">')
    b.append(f'<rect x="622" y="176" width="92" height="76" fill="#e5e7eb"/>')
    b.append(f'<path d="M 618 206 Q 645 174 672 206 T 720 198" fill="none" stroke="#475569" stroke-width="1.3"/>')
    b.append(f'<path d="M 618 222 Q 645 190 672 222 T 720 214" fill="none" stroke="#475569" stroke-width="1.3"/>')
    b.append(f'<path d="M 618 238 Q 645 206 672 238 T 720 230" fill="none" stroke="#475569" stroke-width="1.3"/>')
    b.append(f'</g>')
    b.append(f'<path d="M 622 184 L 622 252 L 714 252 L 714 184" fill="none" stroke="#475569" stroke-width="1"/>')
    b.append(f'<path d="{wave_ang}" fill="none" stroke="{C["red"]}" stroke-width="2.2"/>')
    b.append(f'<rect x="632" y="232" width="72" height="16" rx="3" fill="#e5e7eb" opacity="0.93"/>')
    b.append(f'<text x="668" y="244" text-anchor="middle" font-size="9.5" font-weight="600" fill="{C["ink"]}">褶皱老地层</text>')
    b.append(f'<text x="668" y="274" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">上下产状斜交</text>')
    b.append(f'<text x="668" y="290" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">升降+褶皱运动</text>')

    b.append(f'<text x="380" y="338" text-anchor="middle" font-size="10" fill="{C["muted"]}">注：红波浪线为剥蚀面（沉积间断）；依据教材 P61–62 图 3.7、图 3.8 绘制。</text>')
    return svg_wrap(w, h, "图 3.7 & 图 3.8 海侵海退层位与地层接触关系", "\n  ".join(b), "依据教材 P61–62；教材将不整合分为平行不整合与角度不整合两类")


def fig3_19_nappe_window_klippe():
    """图 3.19 推覆构造、构造窗(W)与飞来峰(K)（教材 P69）"""
    w, h = 760, 345
    b = []
    # Panel A: exact shared curved path for thrust fault + nappe bottom + basement top
    b.append(f'<rect x="32" y="60" width="334" height="240" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    b.append(f'<text x="199" y="82" text-anchor="middle" font-size="12.2" font-weight="700" fill="{C["ink"]}">A. 推覆构造（上盘外来系统覆于下盘之上）</text>')
    fault_d = "M 48 194 Q 140 174 230 190 Q 290 198 350 180"
    b.append(f'<path d="{fault_d} L 350 272 L 48 272 Z" fill="#e2e8f0" stroke="#475569" stroke-width="1"/>')
    b.append(f'<path d="M 48 120 Q 140 126 250 114 L 350 122 L 350 180 Q 290 198 230 190 Q 140 174 48 194 Z" fill="#fde68a" stroke="#92400e" stroke-width="1.2"/>')
    b.append(f'<path d="M 48 158 Q 140 162 250 154 T 350 160" fill="none" stroke="#b45309" stroke-width="0.9" stroke-dasharray="4,3"/>')
    b.append(f'<path d="M 48 175 Q 140 170 250 174 T 350 172" fill="none" stroke="#b45309" stroke-width="0.9" stroke-dasharray="4,3"/>')
    b.append(f'<rect x="94" y="128" width="210" height="20" rx="4" fill="#fde68a" opacity="0.9"/>')
    b.append(f'<text x="199" y="142" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["amber"]}">上盘：外来系统（老岩层 1~5）</text>')
    b.append(f'<path d="{fault_d}" fill="none" stroke="{C["red"]}" stroke-width="2.6"/>')
    b.append(f'<line x1="108" y1="175" x2="152" y2="168" stroke="{C["red"]}" stroke-width="2" marker-end="url(#arr-red)"/>')
    b.append(f'<line x1="252" y1="184" x2="294" y2="177" stroke="{C["red"]}" stroke-width="2" marker-end="url(#arr-red)"/>')
    b.append(f'<text x="199" y="216" text-anchor="middle" font-size="10.2" font-weight="600" fill="{C["red"]}">波状起伏的逆冲断层面（推移数km~数万m）</text>')
    b.append(f'<text x="199" y="252" text-anchor="middle" font-size="11" font-weight="600" fill="{C["muted"]}">下盘：原地系统（新岩层 6~8）</text>')

    # Panel B: 构造窗(W) & 飞来峰(K) (clear non-overlapping labels!)
    b.append(f'<rect x="394" y="60" width="334" height="240" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    b.append(f'<text x="561" y="82" text-anchor="middle" font-size="12.2" font-weight="700" fill="{C["ink"]}">B. 侵蚀后形成构造窗（W）与飞来峰（K）</text>')
    b.append(f'<path d="M 410 120 Q 500 112 600 118 T 712 122" fill="none" stroke="{C["faint"]}" stroke-width="1.2" stroke-dasharray="5,4"/>')
    b.append(f'<text x="456" y="109" text-anchor="middle" font-size="9.5" fill="{C["faint"]}">原推覆体顶面</text>')
    b.append(f'<polygon points="410,272 712,272 712,188 696,188 632,186 604,192 548,190 516,176 485,190 410,192" fill="#e2e8f0" stroke="#475569" stroke-width="1"/>')
    b.append(f'<polygon points="410,192 488,188 476,144 410,136" fill="#fde68a" stroke="#92400e" stroke-width="1.2"/>')
    b.append(f'<polygon points="544,190 605,192 595,150 554,148" fill="#fde68a" stroke="#92400e" stroke-width="1.2"/>')
    b.append(f'<polygon points="632,186 696,188 680,144 648,144" fill="#fde68a" stroke="#92400e" stroke-width="1.5"/>')
    b.append(f'<line x1="410" y1="192" x2="488" y2="188" stroke="{C["red"]}" stroke-width="2.4"/>')
    b.append(f'<line x1="544" y1="190" x2="605" y2="192" stroke="{C["red"]}" stroke-width="2.4"/>')
    b.append(f'<line x1="632" y1="186" x2="696" y2="188" stroke="{C["red"]}" stroke-width="2.4"/>')

    b.append(f'<line x1="516" y1="142" x2="516" y2="173" stroke="{C["blue"]}" stroke-width="1.8" marker-end="url(#arr-blue)"/>')
    b.append(f'<text x="516" y="135" text-anchor="middle" font-size="11.2" font-weight="700" fill="{C["blue"]}">W 构造窗</text>')
    b.append(f'<text x="516" y="216" text-anchor="middle" font-size="9.5" fill="{C["blue"]}">局部露出下盘</text>')

    b.append(f'<line x1="664" y1="122" x2="664" y2="141" stroke="{C["amber"]}" stroke-width="1.8" marker-end="url(#arr-amber)"/>')
    b.append(f'<text x="664" y="114" text-anchor="middle" font-size="11.2" font-weight="700" fill="{C["amber"]}">K 飞来峰</text>')
    b.append(f'<text x="664" y="173" text-anchor="middle" font-size="9" font-weight="600" fill="{C["amber"]}">上盘残留</text>')
    b.append(f'<text x="561" y="252" text-anchor="middle" font-size="10.5" fill="{C["muted"]}">原地系统（下盘新岩层）</text>')

    b.append(f'<text x="380" y="326" text-anchor="middle" font-size="10" fill="{C["muted"]}">注：依据教材 P69 图 3.19 绘制；老岩层覆于新岩层之上，差异侵蚀露下盘为构造窗（W），强烈侵蚀残上盘为飞来峰（K）。</text>')
    return svg_wrap(w, h, "图 3.19 推覆构造、构造窗与飞来峰示意图", "\n  ".join(b), "依据教材 P69 图 3.19；岩层 1~8 由老到新")


def fig3_38_transform_fault():
    """图 3.38 转换断层与平移断层对比（教材 P82）"""
    w, h = 760, 345
    b = []
    b.append(f'<rect x="36" y="64" width="442" height="236" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    b.append(f'<text x="257" y="86" text-anchor="middle" font-size="12.5" font-weight="700" fill="{C["ink"]}">图 3.38 转换断层（教材 P82 原图还原）</text>')

    b.append(f'<rect x="92" y="106" width="330" height="156" fill="#e2e8f0" stroke="#475569" stroke-width="1.2"/>')
    for dx in (-26, -14, 14, 26):
        b.append(f'<line x1="{196+dx}" y1="106" x2="{196+dx}" y2="184" stroke="#94a3b8" stroke-width="2" opacity="0.5"/>')
        b.append(f'<line x1="{316+dx}" y1="184" x2="{316+dx}" y2="262" stroke="#94a3b8" stroke-width="2" opacity="0.5"/>')

    b.append(f'<rect x="190" y="106" width="12" height="78" fill="{C["red_lt"]}" stroke="{C["red"]}" stroke-width="1.8"/>')
    b.append(f'<rect x="310" y="184" width="12" height="78" fill="{C["red_lt"]}" stroke="{C["red"]}" stroke-width="1.8"/>')
    b.append(f'<text x="196" y="100" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["red"]}">中脊</text>')
    b.append(f'<text x="316" y="278" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["red"]}">中脊</text>')

    b.append(f'<line x1="92" y1="184" x2="196" y2="184" stroke="#64748b" stroke-width="1.5" stroke-dasharray="5,3"/>')
    b.append(f'<line x1="316" y1="184" x2="422" y2="184" stroke="#64748b" stroke-width="1.5" stroke-dasharray="5,3"/>')
    b.append(f'<line x1="196" y1="184" x2="316" y2="184" stroke="{C["blue"]}" stroke-width="3.2"/>')
    b.append(f'<text x="256" y="205" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["blue"]}">转换断层</text>')

    b.append(f'<line x1="224" y1="172" x2="288" y2="172" stroke="{C["blue"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>')
    b.append(f'<line x1="288" y1="192" x2="224" y2="192" stroke="{C["blue"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>')

    b.append(f'<line x1="168" y1="172" x2="120" y2="172" stroke="#475569" stroke-width="1.8" marker-end="url(#arr)"/>')
    b.append(f'<line x1="168" y1="196" x2="120" y2="196" stroke="#475569" stroke-width="1.8" marker-end="url(#arr)"/>')
    b.append(f'<line x1="344" y1="172" x2="392" y2="172" stroke="#475569" stroke-width="1.8" marker-end="url(#arr)"/>')
    b.append(f'<line x1="344" y1="196" x2="392" y2="196" stroke="#475569" stroke-width="1.8" marker-end="url(#arr)"/>')

    b.append(f'<line x1="84" y1="184" x2="48" y2="184" stroke="{C["ink"]}" stroke-width="2.5" marker-end="url(#arr)"/>')
    b.append(f'<line x1="430" y1="184" x2="466" y2="184" stroke="{C["ink"]}" stroke-width="2.5" marker-end="url(#arr)"/>')
    b.append(f'<text x="142" y="218" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">外侧同向运动</text>')
    b.append(f'<text x="372" y="156" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">外侧同向运动</text>')

    b.append(f'<rect x="496" y="64" width="232" height="236" rx="8" fill="{C["blue_lt"]}" stroke="{C["blue"]}" stroke-width="1.2"/>')
    b.append(f'<text x="612" y="90" text-anchor="middle" font-size="12.5" font-weight="700" fill="{C["blue"]}">判别关键（必考区分）</text>')
    notes = [
        ("1. 两段中脊间距：", C["ink"], True),
        ("• 平移断层：随时间越离越远", C["muted"], False),
        ("• 转换断层：中脊扩张但间距不变", C["blue"], True),
        ("2. 错动与地震分布：", C["ink"], True),
        ("• 错动仅发生在两中脊之间", C["muted"], False),
        ("• 外侧地段两侧运动方向一致", C["muted"], False),
        ("• 地震多沿两中脊间错动段发生", C["muted"], False),
        ("3. 典型实例：", C["ink"], True),
        ("• 美国西部圣·安德列斯断裂带", C["muted"], False),
    ]
    yy = 114
    for txt, col, bold in notes:
        wt = "700" if bold else "400"
        b.append(f'<text x="510" y="{yy}" font-size="10.5" font-weight="{wt}" fill="{col}">{esc(txt)}</text>')
        yy += 20

    b.append(f'<text x="380" y="325" text-anchor="middle" font-size="10" fill="{C["muted"]}">注：依据教材 P82 图 3.38 完整还原（手写稿 p03 仅裁贴上半截）；转换断层错开的是正在扩张的洋中脊。</text>')
    return svg_wrap(w, h, "图 3.38 转换断层结构与平移断层区分示意图", "\n  ".join(b), "依据教材 P82；剪切性板块边缘与海底扩张机制")


def fig4_5_atmosphere_layers():
    """图 4.5 大气垂直分层（教材 P106）"""
    w, h = 760, 424
    b = []
    y_ticks = [(0, 356), (20, 306), (40, 256), (60, 206), (80, 156), (100, 116), (800, 82)]
    bands = [
        (312, 356, "#e0f2fe", "对流层", "0~12(17~18) km", "气温递减 0.65℃/100m；可有逆温层"),
        (218, 312, "#fef3c7", "平流层", "对流层顶~55 km", "臭氧吸紫外线，30 km 上显著增温"),
        (144, 218, "#e0e7ff", "中间层", "55~85 km", "无臭氧，气温急降；含 D 层"),
        (82, 144, "#fee2e2", "热层（图称暖层）", "85~500 km（图至800）", "原子氧吸紫外急增温；E/F 层"),
        (64, 82, "#f3e8ff", "散逸层（外层）", ">500 km（图>800）", "粒子散逸至星际空间"),
    ]
    for y1, y2, fill, name, alt, desc in bands:
        b.append(f'<rect x="95" y="{y1}" width="405" height="{y2-y1}" fill="{fill}" opacity="0.65"/>')
        b.append(f'<line x1="95" y1="{y1}" x2="725" y2="{y1}" stroke="#94a3b8" stroke-width="0.9" stroke-dasharray="4,3"/>')
        b.append(f'<rect x="500" y="{y1}" width="225" height="{y2-y1}" fill="{fill}" stroke="#cbd5e1" stroke-width="0.8"/>')
        cy = (y1 + y2) / 2
        if (y2 - y1) >= 40:
            b.append(f'<text x="510" y="{cy-9:.1f}" font-size="11.2" font-weight="700" fill="{C["ink"]}">{esc(name)}</text>')
            b.append(f'<text x="510" y="{cy+4:.1f}" font-size="9.4" font-weight="600" fill="{C["blue"]}">{esc(alt)}</text>')
            b.append(f'<text x="510" y="{cy+16.5:.1f}" font-size="8.9" fill="{C["muted"]}">{esc(desc)}</text>')
        else:
            b.append(f'<text x="510" y="{cy+4:.1f}" font-size="10.2" font-weight="700" fill="{C["ink"]}">{esc(name)}：{esc(alt)}</text>')

    b.append(f'<rect x="95" y="64" width="405" height="292" fill="none" stroke="{C["ink"]}" stroke-width="1.2"/>')
    for km, yy in y_ticks:
        b.append(f'<line x1="89" y1="{yy}" x2="95" y2="{yy}" stroke="{C["ink"]}" stroke-width="1.1"/>')
        b.append(f'<text x="84" y="{yy+4}" text-anchor="end" font-size="10" fill="{C["ink"]}">{km}</text>')
    # Axis-break symbol (//) between 100 km and 800 km to indicate compressed upper scale
    b.append(f'<rect x="91" y="94" width="8" height="10" fill="#ffffff"/>')
    b.append(f'<line x1="89" y1="98" x2="101" y2="93" stroke="{C["ink"]}" stroke-width="1.3"/>')
    b.append(f'<line x1="89" y1="104" x2="101" y2="99" stroke="{C["ink"]}" stroke-width="1.3"/>')
    b.append(f'<text x="36" y="210" text-anchor="middle" font-size="11" font-weight="700" fill="{C["ink"]}" transform="rotate(-90 36 210)">海拔高度（km）</text>')

    def tx(k):
        return 115 + (k - 150) * 1.8

    for k in (160, 200, 240, 280, 320):
        xx = tx(k)
        b.append(f'<line x1="{xx:.1f}" y1="356" x2="{xx:.1f}" y2="362" stroke="{C["ink"]}" stroke-width="1"/>')
        b.append(f'<text x="{xx:.1f}" y="375" text-anchor="middle" font-size="10" fill="{C["ink"]}">{k}K</text>')
    b.append(f'<text x="298" y="392" text-anchor="middle" font-size="10.5" font-weight="600" fill="{C["ink"]}">气温（K）</text>')

    low_pts = [(tx(300), 356), (tx(190), 311), (tx(205), 282), (tx(290), 220), (tx(190), 144), (tx(330), 86)]
    b.append('<path d="M ' + " L ".join(f"{x:.1f},{y:.1f}" for x, y in low_pts) + f'" fill="none" stroke="{C["red"]}" stroke-width="2.4"/>')

    hi_pts = [(tx(290), 356), (tx(220), 334), (tx(220), 296), (tx(270), 220), (tx(160), 144), (tx(310), 86)]
    b.append('<path d="M ' + " L ".join(f"{x:.1f},{y:.1f}" for x, y in hi_pts) + f'" fill="none" stroke="{C["blue"]}" stroke-width="2.1" stroke-dasharray="6,4"/>')

    # Non-overlapping labels strictly inside x=95..495
    b.append(f'<text x="{tx(190)-4:.1f}" y="305" text-anchor="end" font-size="9.2" font-weight="600" fill="{C["red"]}">低纬顶 190K</text>')
    b.append(f'<text x="{tx(220)-6:.1f}" y="340" text-anchor="end" font-size="9.2" font-weight="600" fill="{C["blue"]}">高纬顶 220K</text>')
    b.append(f'<text x="492" y="282" text-anchor="end" font-size="10" font-weight="600" fill="{C["amber"]}">臭氧层（约20~35 km）</text>')
    b.append(f'<text x="492" y="182" text-anchor="end" font-size="9.8" font-weight="600" fill="{C["purple"]}">电离层：D层（60~90 km）</text>')
    b.append(f'<text x="492" y="132" text-anchor="end" font-size="9.8" font-weight="600" fill="{C["purple"]}">电离层：E层、F层 / 极光</text>')
    b.append(f'<text x="492" y="348" text-anchor="end" font-size="9.5" fill="{C["ink"]}">积雨云 / 逆温层</text>')

    b.append(f'<rect x="104" y="70" width="176" height="34" rx="5" fill="#ffffff" stroke="{C["line"]}" opacity="0.95"/>')
    b.append(f'<line x1="112" y1="81" x2="136" y2="81" stroke="{C["red"]}" stroke-width="2.2"/>')
    b.append(f'<text x="142" y="85" font-size="9.5" fill="{C["ink"]}">低纬气温随高度变化线</text>')
    b.append(f'<line x1="112" y1="95" x2="136" y2="95" stroke="{C["blue"]}" stroke-width="2" stroke-dasharray="5,3"/>')
    b.append(f'<text x="142" y="99" font-size="9.5" fill="{C["ink"]}">高纬气温随高度变化线</text>')

    b.append(f'<text x="380" y="410" text-anchor="middle" font-size="9.8" fill="{C["muted"]}">图文差异注：教材 P106–107 正文写热层至 500 km、散逸层 &gt;500 km，而图 4.5 标“暖层”至 800 km；逆温层见 P105 对流层正文。</text>')
    return svg_wrap(w, h, "图 4.5 大气垂直分层与气温随高度变化示意图", "\n  ".join(b), "依据教材 P105–107 与图 4.5（自下而上五层）")


def fig4_6_precipitation():
    """图 4.6 从云滴的增长到降水发生的过程（教材 P110）"""
    w, h = 760, 315
    b = []
    b.append(f'<rect x="28" y="96" width="72" height="40" rx="8" fill="{C["blue_lt"]}" stroke="{C["blue"]}" stroke-width="1.6"/>')
    b.append(f'<text x="64" y="121" text-anchor="middle" font-size="13" font-weight="700" fill="{C["blue"]}">水汽</text>')

    b.append(f'<line x1="100" y1="116" x2="196" y2="116" stroke="{C["ink"]}" stroke-width="1.8" marker-end="url(#arr)"/>')
    b.append(f'<text x="148" y="106" text-anchor="middle" font-size="10.2" font-weight="600" fill="{C["ink"]}">上升冷却</text>')
    b.append(f'<text x="148" y="132" text-anchor="middle" font-size="9.8" fill="{C["muted"]}">或水汽进入云体</text>')

    b.append(f'<rect x="198" y="68" width="246" height="108" rx="8" fill="{C["panel"]}" stroke="{C["ink"]}" stroke-width="1.4"/>')
    b.append(f'<text x="208" y="88" font-size="10.5" fill="{C["ink"]}">① 达冻结高度以上 → 形成冰晶</text>')
    b.append(f'<text x="208" y="112" font-size="10.5" fill="{C["ink"]}">② 0℃高度与冻结高度间 → 过冷却</text>')
    b.append(f'<text x="220" y="127" font-size="10.2" fill="{C["blue"]}">水滴（冰水共存、大小云滴共存等）</text>')
    b.append(f'<text x="208" y="150" font-size="10.5" fill="{C["ink"]}">③ 凝结高度与0℃高度间 → 形成水滴</text>')
    b.append(f'<text x="220" y="165" font-size="10.2" fill="{C["muted"]}">（大小云滴共存等）</text>')

    b.append(f'<line x1="444" y1="122" x2="514" y2="122" stroke="{C["ink"]}" stroke-width="1.8" marker-end="url(#arr)"/>')
    b.append(f'<text x="479" y="112" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["blue"]}">水汽</text>')
    b.append(f'<text x="479" y="137" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["blue"]}">转移</text>')

    b.append(f'<rect x="516" y="68" width="216" height="108" rx="8" fill="{C["blue_lt"]}" stroke="{C["blue"]}" stroke-width="1.5"/>')
    b.append(f'<text x="526" y="92" font-size="10.8" font-weight="600" fill="{C["ink"]}">① 冰晶增大，过冷却水滴变小</text>')
    b.append(f'<text x="538" y="108" font-size="9.5" fill="{C["blue"]}">（冰晶效应：-10~-12℃最显著）</text>')
    b.append(f'<text x="526" y="132" font-size="10.8" fill="{C["ink"]}">② 大云滴增大、小云滴变小</text>')
    b.append(f'<text x="526" y="158" font-size="10.8" fill="{C["ink"]}">③ 冷云滴增大、暖云滴变小</text>')

    b.append(f'<line x1="624" y1="176" x2="624" y2="226" stroke="{C["ink"]}" stroke-width="2" marker-end="url(#arr)"/>')
    b.append(f'<text x="636" y="205" font-size="11" font-weight="700" fill="{C["green"]}">冲并增长（重力冲并）</text>')

    b.append(f'<rect x="516" y="228" width="216" height="46" rx="8" fill="{C["green_lt"]}" stroke="{C["green"]}" stroke-width="1.5"/>')
    b.append(f'<text x="624" y="255" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["ink"]}">大云滴吞并小云滴很快增大</text>')

    b.append(f'<line x1="516" y1="251" x2="438" y2="251" stroke="{C["ink"]}" stroke-width="1.8" marker-end="url(#arr)"/>')
    b.append(f'<text x="477" y="242" text-anchor="middle" font-size="10.5" font-weight="600" fill="{C["ink"]}">下降</text>')

    b.append(f'<rect x="226" y="228" width="210" height="46" rx="8" fill="{C["panel"]}" stroke="{C["ink"]}" stroke-width="1.4"/>')
    b.append(f'<text x="331" y="255" text-anchor="middle" font-size="11.5" font-weight="600" fill="{C["ink"]}">在掉到地面前不被蒸发掉</text>')

    b.append(f'<line x1="226" y1="251" x2="124" y2="251" stroke="{C["blue"]}" stroke-width="2" marker-end="url(#arr-blue)"/>')

    b.append(f'<rect x="28" y="228" width="94" height="46" rx="8" fill="{C["blue"]}" stroke="{C["blue"]}" stroke-width="1.5"/>')
    b.append(f'<text x="75" y="256" text-anchor="middle" font-size="13.5" font-weight="700" fill="#ffffff">雨、雪</text>')

    b.append(f'<text x="380" y="298" text-anchor="middle" font-size="10" fill="{C["muted"]}">注：依据教材 P110 图 4.6 逐字还原；云滴增长两大机制为“凝结（或凝华）增长”与“相互冲并增长”。</text>')
    return svg_wrap(w, h, "图 4.6 从云滴的增长到降水发生的过程", "\n  ".join(b), "依据教材 P109–110；注意原文为“大小云滴共存等”")


def fig4_10_geostrophic_wind():
    """图 4.10 地转风形成（北半球）与风压律示意图（教材 P115）"""
    w, h = 760, 325
    b = []
    b.append(f'<rect x="36" y="64" width="460" height="222" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    for yy, val in [(104, "1009.0 hPa"), (174, "1009.5 hPa"), (244, "1010.0 hPa")]:
        b.append(f'<line x1="56" y1="{yy}" x2="420" y2="{yy}" stroke="#64748b" stroke-width="1.4"/>')
        b.append(f'<text x="426" y="{yy+4}" font-size="10.5" font-weight="600" fill="{C["ink"]}">{val}</text>')
    b.append(f'<text x="76" y="88" font-size="12" font-weight="700" fill="{C["blue"]}">低气压（L）</text>')
    b.append(f'<text x="76" y="272" font-size="12" font-weight="700" fill="{C["red"]}">高气压（H）</text>')

    # Trajectory: P0=(132,244), C1=(132,175), C2=(182,110), P3=(286,104) -> at t=0.5: x=170.0, y=150.4, tangent=(114,-99.5) -> normal 90deg CW=(+31,+35)
    b.append(f'<path d="M 132 244 C 132 175, 182 110, 286 104 L 398 104" fill="none" stroke="{C["green"]}" stroke-width="2.6" marker-end="url(#arr-green)"/>')
    # Step 1 at (132,244): G upward (40px), label cleanly to the left
    b.append(f'<circle cx="132" cy="244" r="4.5" fill="{C["ink"]}"/>')
    b.append(f'<line x1="132" y1="244" x2="132" y2="200" stroke="{C["blue"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>')
    b.append(f'<text x="124" y="220" text-anchor="end" font-size="10.2" font-weight="700" fill="{C["blue"]}">气压梯度力 G</text>')

    # Step 2 snapped directly onto curve at (170,150.4): G upward (40px) + A perpendicular 90° CW (+28,+32)
    b.append(f'<circle cx="170" cy="150.4" r="4.2" fill="{C["ink"]}"/>')
    b.append(f'<line x1="170" y1="150.4" x2="170" y2="110.4" stroke="{C["blue"]}" stroke-width="1.9" marker-end="url(#arr-blue)"/>')
    b.append(f'<line x1="170" y1="150.4" x2="198" y2="182.4" stroke="{C["red"]}" stroke-width="1.9" marker-end="url(#arr-red)"/>')
    b.append(f'<text x="204" y="196" font-size="10" font-weight="600" fill="{C["red"]}">地转偏向力 A</text>')

    # Step 3 equilibrium at (318,104): strictly equal G=36px up, A=36px down
    b.append(f'<circle cx="318" cy="104" r="4.8" fill="{C["green"]}"/>')
    b.append(f'<line x1="318" y1="104" x2="318" y2="68" stroke="{C["blue"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>')
    b.append(f'<line x1="318" y1="104" x2="318" y2="140" stroke="{C["red"]}" stroke-width="2.2" marker-end="url(#arr-red)"/>')
    b.append(f'<text x="328" y="80" font-size="10.5" font-weight="700" fill="{C["blue"]}">G（向上）</text>')
    b.append(f'<text x="328" y="138" font-size="10.5" font-weight="700" fill="{C["red"]}">A（向下）</text>')
    b.append(f'<text x="355" y="96" font-size="11.5" font-weight="700" fill="{C["green"]}">地转风 Vg →</text>')

    b.append(f'<rect x="514" y="64" width="210" height="222" rx="8" fill="{C["blue_lt"]}" stroke="{C["blue"]}" stroke-width="1.2"/>')
    b.append(f'<text x="619" y="90" text-anchor="middle" font-size="12.5" font-weight="700" fill="{C["blue"]}">风压律（背风而立）</text>')
    lines = [
        "平衡条件：G = A",
        "方向：平行于等压线",
        "（垂直于气压梯度力）",
        "",
        "• 北半球：高压在右方",
        "• 南半球：高压在左方",
        "",
        "适用范围：",
        "低纬度地转偏向力很小，",
        "地转风概念已不适用。",
    ]
    yy = 114
    for ln in lines:
        if ln:
            bold = "700" if ("北半球" in ln or "南半球" in ln or "G = A" in ln) else "400"
            col = C["red"] if "北半球" in ln else (C["blue"] if "南半球" in ln else C["ink"])
            b.append(f'<text x="528" y="{yy}" font-size="10.8" font-weight="{bold}" fill="{col}">{esc(ln)}</text>')
        yy += 17

    b.append(f'<text x="380" y="308" text-anchor="middle" font-size="10" fill="{C["muted"]}">注：依据教材 P114–115 图 4.10 绘制；公式 G = -(1/ρ)(ΔP/ΔN)，单位质量地转偏向力 2Vgωsinφ。</text>')
    return svg_wrap(w, h, "图 4.10 地转风形成（北半球）与风压律示意图", "\n  ".join(b), "依据教材 P114–115 图 4.10")


def fig4_16_three_cells():
    """图 4.16 大气基本环流模式（北半球三圈环流，教材 P118）"""
    w, h = 760, 390
    b = []
    lat_y = [
        ("90°N 极地高压", 74, C["blue"]),
        ("60°N 副极地低压带", 163, C["red"]),
        ("30°N 副热带高压带", 252, C["amber"]),
        ("0° 赤道低压带", 342, C["red"]),
    ]

    b.append(f'<rect x="290" y="74" width="405" height="268" rx="8" fill="{C["panel"]}" stroke="{C["ink"]}" stroke-width="1.3"/>')
    b.append(f'<rect x="291" y="75" width="403" height="88" fill="#e0f2fe" opacity="0.65"/>')
    b.append(f'<rect x="291" y="163" width="403" height="89" fill="#dcfce7" opacity="0.65"/>')
    b.append(f'<rect x="291" y="252" width="403" height="89" fill="#fef3c7" opacity="0.65"/>')

    for lbl, yy, col in lat_y:
        if yy not in (74, 342):
            b.append(f'<line x1="292" y1="{yy}" x2="693" y2="{yy}" stroke="{col}" stroke-width="1.6" stroke-dasharray="6,4"/>')
        b.append(f'<rect x="530" y="{yy-11}" width="155" height="21" rx="4" fill="#ffffff" stroke="{col}" stroke-width="1"/>')
        b.append(f'<text x="607" y="{yy+4}" text-anchor="middle" font-size="10.8" font-weight="700" fill="{col}">{esc(lbl)}</text>')

    # Labels cleanly stacked ABOVE wind arrows in each 89px belt (zero collision!)
    b.append(f'<text x="415" y="100" text-anchor="middle" font-size="12" font-weight="700" fill="{C["blue"]}">极地东风（带）</text>')
    for xx in (348, 418, 488):
        b.append(f'<line x1="{xx+20}" y1="114" x2="{xx-18}" y2="144" stroke="{C["blue"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>')

    b.append(f'<text x="415" y="189" text-anchor="middle" font-size="12" font-weight="700" fill="{C["green"]}">中纬西风（带）</text>')
    for xx in (348, 418, 488):
        b.append(f'<line x1="{xx-18}" y1="234" x2="{xx+20}" y2="204" stroke="{C["green"]}" stroke-width="2.2" marker-end="url(#arr-green)"/>')

    b.append(f'<text x="415" y="278" text-anchor="middle" font-size="12" font-weight="700" fill="{C["amber"]}">低纬信风（东北信风带）</text>')
    for xx in (348, 418, 488):
        b.append(f'<line x1="{xx+20}" y1="292" x2="{xx-18}" y2="322" stroke="{C["amber"]}" stroke-width="2.2" marker-end="url(#arr-amber)"/>')

    # Left meridional 3-cell loops
    cells = [
        (78, 159, "极地环流", "高纬下沉/60°N爬升", C["blue"], False),
        (167, 248, "费雷尔环流", "动力间接环流", C["green"], True),
        (256, 338, "哈德莱环流", "赤道辐合上升", C["red"], False),
    ]
    for y1, y2, name, note, col, reverse in cells:
        b.append(f'<rect x="132" y="{y1}" width="138" height="{y2-y1}" rx="18" fill="none" stroke="{col}" stroke-width="2.2"/>')
        cy = (y1 + y2) / 2
        b.append(f'<text x="201" y="{cy-3:.1f}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{col}">{esc(name)}</text>')
        b.append(f'<text x="201" y="{cy+12:.1f}" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">{esc(note)}</text>')
        if not reverse:
            b.append(f'<line x1="132" y1="{cy+12:.1f}" x2="132" y2="{cy-12:.1f}" stroke="{col}" stroke-width="2.2" marker-end="url(#arr)"/>')
            b.append(f'<line x1="270" y1="{cy-12:.1f}" x2="270" y2="{cy+12:.1f}" stroke="{col}" stroke-width="2.2" marker-end="url(#arr)"/>')
            b.append(f'<line x1="186" y1="{y1}" x2="216" y2="{y1}" stroke="{col}" stroke-width="2.0" marker-end="url(#arr)"/>')
            b.append(f'<line x1="216" y1="{y2}" x2="186" y2="{y2}" stroke="{col}" stroke-width="2.0" marker-end="url(#arr)"/>')
        else:
            b.append(f'<line x1="132" y1="{cy-12:.1f}" x2="132" y2="{cy+12:.1f}" stroke="{col}" stroke-width="2.2" marker-end="url(#arr)"/>')
            b.append(f'<line x1="270" y1="{cy+12:.1f}" x2="270" y2="{cy-12:.1f}" stroke="{col}" stroke-width="2.2" marker-end="url(#arr)"/>')
            b.append(f'<line x1="216" y1="{y1}" x2="186" y2="{y1}" stroke="{col}" stroke-width="2.0" marker-end="url(#arr)"/>')
            b.append(f'<line x1="186" y1="{y2}" x2="216" y2="{y2}" stroke="{col}" stroke-width="2.0" marker-end="url(#arr)"/>')

    b.append(f'<text x="72" y="84" text-anchor="middle" font-size="10" font-weight="600" fill="{C["blue"]}">冷却下沉</text>')
    b.append(f'<text x="72" y="167" text-anchor="middle" font-size="10" font-weight="600" fill="{C["red"]}">锋面爬升</text>')
    b.append(f'<text x="72" y="256" text-anchor="middle" font-size="10" font-weight="600" fill="{C["amber"]}">辐合下沉</text>')
    b.append(f'<text x="72" y="344" text-anchor="middle" font-size="10" font-weight="700" fill="{C["red"]}">辐合上升</text>')
    b.append(f'<text x="201" y="64" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["ink"]}">高空 ←  经向三圈剖面  → 地面</text>')

    b.append(f'<text x="380" y="374" text-anchor="middle" font-size="10" fill="{C["muted"]}">注：依据教材 P118–119 图 4.16 绘制（北半球示意，南半球对称）；原手写稿 p04 在赤道低压带旁注“辐合上”。</text>')
    return svg_wrap(w, h, "图 4.16 大气基本环流模式（三圈环流与气压带风带）", "\n  ".join(b), "依据教材 P118–119 图 4.16")


def fig4_17_walker_circulation():
    """图 4.17 赤道附近地区的沃克环流 + 太平洋机制简图（教材 P119 & 手写稿 p05）"""
    w, h = 760, 382
    b = []
    # Upper panel: 4 physically consistent Walker loops matching Fig 4.17 (Atlantic, Africa-W.Indian, Indian, Pacific)
    b.append(f'<rect x="34" y="58" width="692" height="178" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    b.append(f'<line x1="56" y1="206" x2="704" y2="206" stroke="{C["ink"]}" stroke-width="1.8"/>')
    for lx, lbl in [(76, "90°W"), (232, "0°"), (388, "90°E"), (544, "180°"), (690, "90°W")]:
        b.append(f'<line x1="{lx}" y1="206" x2="{lx}" y2="212" stroke="{C["ink"]}" stroke-width="1.2"/>')
        b.append(f'<text x="{lx}" y="226" text-anchor="middle" font-size="10.5" font-weight="600" fill="{C["ink"]}">{lbl}</text>')

    b.append(f'<text x="155" y="199" text-anchor="middle" font-size="11" font-weight="700" fill="{C["blue"]}">大西洋</text>')
    b.append(f'<text x="262" y="199" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">非洲</text>')
    b.append(f'<text x="358" y="199" text-anchor="middle" font-size="11" font-weight="700" fill="{C["blue"]}">印度洋</text>')
    b.append(f'<text x="562" y="199" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["blue"]}">太 平 洋</text>')

    # Clouds strictly above the 3 ascending convective limbs: 102 (W.Atlantic/Amazon), 262 (Eq. Africa), 438 (Indonesia/W.Pacific)
    for cx in (102, 262, 438):
        b.append(f'<ellipse cx="{cx}" cy="86" rx="22" ry="10.5" fill="#dbeafe" stroke="{C["blue"]}" stroke-width="1.2"/>')
        b.append(f'<text x="{cx}" y="90" text-anchor="middle" font-size="9.5" font-weight="600" fill="{C["blue"]}">积雨云</text>')

    # 1) Atlantic cell (102..220): Rise at 102, East aloft, Sink at 220 (0°), West low
    b.append(f'<rect x="102" y="106" width="118" height="66" rx="12" fill="none" stroke="{C["amber"]}" stroke-width="1.8"/>')
    b.append(f'<line x1="102" y1="154" x2="102" y2="122" stroke="{C["amber"]}" stroke-width="1.8" marker-end="url(#arr-amber)"/>')
    b.append(f'<line x1="220" y1="122" x2="220" y2="154" stroke="{C["amber"]}" stroke-width="1.8" marker-end="url(#arr-amber)"/>')
    b.append(f'<line x1="142" y1="106" x2="180" y2="106" stroke="{C["amber"]}" stroke-width="1.8" marker-end="url(#arr-amber)"/>')
    b.append(f'<line x1="180" y1="172" x2="142" y2="172" stroke="{C["amber"]}" stroke-width="1.8" marker-end="url(#arr-amber)"/>')

    # 2) Africa -> E.Atlantic (230..268): wider gap from Atlantic (220) + staggered y so arrowheads never kiss!
    b.append(f'<rect x="230" y="106" width="38" height="66" rx="9" fill="none" stroke="{C["green"]}" stroke-width="1.6"/>')
    b.append(f'<line x1="268" y1="154" x2="268" y2="122" stroke="{C["green"]}" stroke-width="1.6" marker-end="url(#arr-green)"/>')
    b.append(f'<line x1="230" y1="118" x2="230" y2="146" stroke="{C["green"]}" stroke-width="1.6" marker-end="url(#arr-green)"/>')
    b.append(f'<line x1="256" y1="106" x2="240" y2="106" stroke="{C["green"]}" stroke-width="1.6" marker-end="url(#arr-green)"/>')
    b.append(f'<line x1="240" y1="172" x2="256" y2="172" stroke="{C["green"]}" stroke-width="1.6" marker-end="url(#arr-green)"/>')

    # 3) Indian Ocean (272..430): Rise at 430 (Indonesia), West aloft, Sink at 296 (W.Indian), East low
    b.append(f'<rect x="296" y="106" width="134" height="66" rx="12" fill="none" stroke="{C["green"]}" stroke-width="1.8"/>')
    b.append(f'<line x1="430" y1="154" x2="430" y2="122" stroke="{C["green"]}" stroke-width="1.8" marker-end="url(#arr-green)"/>')
    b.append(f'<line x1="296" y1="122" x2="296" y2="154" stroke="{C["green"]}" stroke-width="1.8" marker-end="url(#arr-green)"/>')
    b.append(f'<line x1="380" y1="106" x2="342" y2="106" stroke="{C["green"]}" stroke-width="1.8" marker-end="url(#arr-green)"/>')
    b.append(f'<line x1="342" y1="172" x2="380" y2="172" stroke="{C["green"]}" stroke-width="1.8" marker-end="url(#arr-green)"/>')

    # 4) Pacific main Walker cell (444..682): Rise at 444 (W.Pacific), East aloft, Sink at 682 (E.Pacific), West low
    b.append(f'<rect x="444" y="104" width="238" height="68" rx="14" fill="none" stroke="{C["red"]}" stroke-width="2.2"/>')
    b.append(f'<line x1="444" y1="154" x2="444" y2="120" stroke="{C["red"]}" stroke-width="2.2" marker-end="url(#arr-red)"/>')
    b.append(f'<line x1="532" y1="104" x2="594" y2="104" stroke="{C["red"]}" stroke-width="2.2" marker-end="url(#arr-red)"/>')
    b.append(f'<line x1="682" y1="120" x2="682" y2="154" stroke="{C["blue"]}" stroke-width="2.2" marker-end="url(#arr-blue)"/>')
    b.append(f'<line x1="594" y1="172" x2="532" y2="172" stroke="{C["red"]}" stroke-width="2.2" marker-end="url(#arr-red)"/>')
    b.append(f'<text x="563" y="143" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["red"]}">太平洋沃克环流（最显著）</text>')

    # Bottom mechanism card (generous vertical spacing, zero text overlap!)
    b.append(f'<rect x="34" y="246" width="692" height="96" rx="8" fill="{C["blue_lt"]}" stroke="{C["blue"]}" stroke-width="1.2"/>')
    b.append(f'<text x="52" y="268" font-size="11.2" font-weight="700" fill="{C["red"]}">西太平洋：暖水堆积 → 高 T 低 P → 上升多雨</text>')
    b.append(f'<text x="415" y="268" font-size="11.2" font-weight="700" fill="{C["blue"]}">东太平洋：冷水上翻 → 低 T 高 P → 下沉少雨</text>')
    b.append(f'<line x1="420" y1="286" x2="292" y2="286" stroke="{C["amber"]}" stroke-width="2.4" marker-end="url(#arr-amber)"/>')
    b.append(f'<text x="356" y="306" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["amber"]}">偏东信风（东北与东南信风）驱动表层暖水西流</text>')
    b.append(f'<text x="52" y="328" font-size="10" fill="{C["muted"]}">环流显著异常 → 引发厄尔尼诺（El Niño）或拉尼娜（La Niña）现象。</text>')

    b.append(f'<text x="380" y="364" text-anchor="middle" font-size="9.8" fill="{C["muted"]}">注：上图依据教材 P119 图 4.17；下图保留手写稿 p05 机制简图并按确认口径将“东北信风”订正为“偏东信风（东北与东南信风）”。</text>')
    return svg_wrap(w, h, "图 4.17 沃克环流与赤道太平洋海气机制示意图", "\n  ".join(b), "依据教材 P119 图 4.17 及手写稿机制简图")


def fig4_21_fronts():
    """锋面系统四种类型对比（冷锋、暖锋、准静止锋 + 补充锢囚锋，教材 P124–125）"""
    w, h = 760, 330
    b = []
    panels = [
        (28, 62, 170, 224, "冷锋（教材 P124）", C["blue"], "cold"),
        (206, 62, 170, 224, "暖锋（教材 P124）", C["red"], "warm"),
        (384, 62, 170, 224, "准静止锋（教材 P124）", C["green"], "stat"),
        (562, 62, 170, 224, "锢囚锋【通识补充】", C["purple"], "occl"),
    ]
    for x, y, pw, ph, title, col, kind in panels:
        b.append(f'<rect x="{x}" y="{y}" width="{pw}" height="{ph}" rx="8" fill="{C["panel"]}" stroke="{col}" stroke-width="1.3"/>')
        b.append(f'<text x="{x+pw/2:.1f}" y="{y+22}" text-anchor="middle" font-size="11.2" font-weight="700" fill="{col}">{esc(title)}</text>')
        gy = y + 160
        b.append(f'<line x1="{x+10}" y1="{gy}" x2="{x+pw-10}" y2="{gy}" stroke="{C["ink"]}" stroke-width="1.4"/>')
        if kind == "cold":
            b.append(f'<path d="M {x+10} {gy} L {x+105} {gy} Q {x+86} {gy-45} {x+52} {gy-92} L {x+10} {gy-92} Z" fill="#dbeafe" opacity="0.8"/>')
            b.append(f'<path d="M {x+105} {gy} Q {x+86} {gy-45} {x+52} {gy-92}" fill="none" stroke="{C["blue"]}" stroke-width="2.4"/>')
            b.append(f'<line x1="{x+26}" y1="{gy-18}" x2="{x+74}" y2="{gy-18}" stroke="{C["blue"]}" stroke-width="2" marker-end="url(#arr-blue)"/>')
            b.append(f'<path d="{q2c(x+126, gy-18, x+110, gy-58, x+80, gy-96)}" fill="none" stroke="{C["red"]}" stroke-width="1.8" marker-end="url(#arr-red)"/>')
            b.append(f'<text x="{x+46}" y="{gy-38}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["blue"]}">冷气团</text>')
            b.append(f'<text x="{x+134}" y="{gy-50}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["red"]}">暖气团</text>')
            b.append(f'<text x="{x+pw/2:.1f}" y="{gy+20}" text-anchor="middle" font-size="9.5" fill="{C["ink"]}">冷气团主动推进</text>')
            b.append(f'<text x="{x+pw/2:.1f}" y="{gy+36}" text-anchor="middle" font-size="9.2" fill="{C["muted"]}">坡度大；大风降温雨雪</text>')
            b.append(f'<text x="{x+pw/2:.1f}" y="{gy+50}" text-anchor="middle" font-size="9.2" fill="{C["muted"]}">分缓行/急行两型</text>')
        elif kind == "warm":
            b.append(f'<polygon points="{x+56},{gy} {x+pw-10},{gy} {x+pw-10},{gy-74}" fill="#dbeafe" opacity="0.82"/>')
            b.append(f'<line x1="{x+56}" y1="{gy}" x2="{x+pw-10}" y2="{gy-74}" stroke="{C["red"]}" stroke-width="2.4"/>')
            b.append(f'<line x1="{x+24}" y1="{gy-28}" x2="{x+112}" y2="{gy-88}" stroke="{C["red"]}" stroke-width="2" marker-end="url(#arr-red)"/>')
            b.append(f'<line x1="{x+112}" y1="{gy-12}" x2="{x+148}" y2="{gy-12}" stroke="{C["blue"]}" stroke-width="1.6" marker-end="url(#arr-blue)"/>')
            b.append(f'<text x="{x+44}" y="{gy-62}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["red"]}">暖气团</text>')
            b.append(f'<text x="{x+136}" y="{gy-26}" text-anchor="middle" font-size="10.2" font-weight="700" fill="{C["blue"]}">冷气团</text>')
            b.append(f'<text x="{x+pw/2:.1f}" y="{gy+20}" text-anchor="middle" font-size="9.5" fill="{C["ink"]}">暖气团主动爬升</text>')
            b.append(f'<text x="{x+pw/2:.1f}" y="{gy+36}" text-anchor="middle" font-size="9.2" fill="{C["muted"]}">坡度小（约1/150）</text>')
            b.append(f'<text x="{x+pw/2:.1f}" y="{gy+50}" text-anchor="middle" font-size="9.2" fill="{C["muted"]}">锋前连续性降水</text>')
        elif kind == "stat":
            b.append(f'<polygon points="{x+10},{gy} {x+112},{gy} {x+10},{gy-66}" fill="#dbeafe" opacity="0.82"/>')
            b.append(f'<line x1="{x+10}" y1="{gy-66}" x2="{x+112}" y2="{gy}" stroke="{C["green"]}" stroke-width="2.4"/>')
            b.append(f'<line x1="{x+20}" y1="{gy-10}" x2="{x+64}" y2="{gy-10}" stroke="{C["blue"]}" stroke-width="1.8" marker-end="url(#arr-blue)"/>')
            b.append(f'<line x1="{x+148}" y1="{gy-10}" x2="{x+116}" y2="{gy-10}" stroke="{C["red"]}" stroke-width="1.8" marker-end="url(#arr-red)"/>')
            b.append(f'<text x="{x+29}" y="{gy-24}" text-anchor="middle" font-size="9.6" font-weight="700" fill="{C["blue"]}">冷气团</text>')
            b.append(f'<text x="{x+122}" y="{gy-54}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["red"]}">暖气团</text>')
            b.append(f'<text x="{x+pw/2:.1f}" y="{gy+20}" text-anchor="middle" font-size="9.5" fill="{C["ink"]}">冷暖势力相当/摆动</text>')
            b.append(f'<text x="{x+pw/2:.1f}" y="{gy+36}" text-anchor="middle" font-size="9.2" fill="{C["muted"]}">坡度更小、云雨区宽</text>')
            b.append(f'<text x="{x+pw/2:.1f}" y="{gy+50}" text-anchor="middle" font-size="9.2" fill="{C["muted"]}">阴雨连绵（如梅雨）</text>')
        else:
            # Exact triple point on purple line (90,gy)->(64,gy-66): at t=0.55 -> (75.7, gy-36.3)
            tx, ty = x + 75.7, gy - 36.3
            b.append(f'<polygon points="{x+10},{gy} {x+90},{gy} {x+64},{gy-66} {x+10},{gy-66}" fill="#bfdbfe" opacity="0.88"/>')
            b.append(f'<polygon points="{x+90},{gy} {x+pw-10},{gy} {x+pw-10},{gy-66} {tx:.1f},{ty:.1f}" fill="#dbeafe" opacity="0.82"/>')
            b.append(f'<line x1="{x+90}" y1="{gy}" x2="{x+64}" y2="{gy-66}" stroke="{C["purple"]}" stroke-width="2.4"/>')
            b.append(f'<line x1="{tx:.1f}" y1="{ty:.1f}" x2="{x+pw-10}" y2="{gy-66}" stroke="{C["red"]}" stroke-width="2.1"/>')
            b.append(f'<text x="{x+38}" y="{gy-24}" text-anchor="middle" font-size="10" font-weight="700" fill="{C["blue"]}">更冷</text>')
            b.append(f'<text x="{x+132}" y="{gy-20}" text-anchor="middle" font-size="10" font-weight="700" fill="{C["blue"]}">冷气团</text>')
            b.append(f'<text x="{x+104}" y="{gy-74}" text-anchor="middle" font-size="10" font-weight="700" fill="{C["red"]}">暖气团被抬离地面</text>')
            b.append(f'<text x="{x+pw/2:.1f}" y="{gy+20}" text-anchor="middle" font-size="9.5" fill="{C["ink"]}">冷锋追上暖锋合并</text>')
            b.append(f'<text x="{x+pw/2:.1f}" y="{gy+36}" text-anchor="middle" font-size="9.2" fill="{C["muted"]}">暖气团完全抬至高空</text>')
            b.append(f'<text x="{x+pw/2:.1f}" y="{gy+50}" text-anchor="middle" font-size="9.2" fill="{C["muted"]}">冷锋型/暖锋型/中性</text>')

    b.append(f'<text x="380" y="310" text-anchor="middle" font-size="10" fill="{C["muted"]}">注：吴成基教材 P124 只列冷锋、暖锋、准静止锋 3 类；“锢囚锋”按考纲关键词以气象学通识补充并单独标注。</text>')
    return svg_wrap(w, h, "锋面系统剖面与类型对比示意图", "\n  ".join(b), "依据教材 P123–125（冷/暖/准静止锋）+ 锢囚锋补充")


DIAGRAMS = [
    ("fig2_33_earth_layers", fig2_33_earth_layers),
    ("fig3_3_weathering_crust", fig3_3_weathering_crust),
    ("fig3_6_rock_cycle", fig3_6_rock_cycle),
    ("fig3_7_8_transgression_contact", fig3_7_8_transgression_contact),
    ("fig3_19_nappe_window_klippe", fig3_19_nappe_window_klippe),
    ("fig3_38_transform_fault", fig3_38_transform_fault),
    ("fig4_5_atmosphere_layers", fig4_5_atmosphere_layers),
    ("fig4_6_precipitation", fig4_6_precipitation),
    ("fig4_10_geostrophic_wind", fig4_10_geostrophic_wind),
    ("fig4_16_three_cells", fig4_16_three_cells),
    ("fig4_17_walker_circulation", fig4_17_walker_circulation),
    ("fig4_21_fronts", fig4_21_fronts),
]
