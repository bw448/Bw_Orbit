# -*- coding: utf-8 -*-
"""Textbook-faithful SVG diagrams (Part B: Chapters 5–8, Figures 13–21), QA-polished."""
from build_nature_diagrams import C, esc, svg_wrap


def q2c(x0, y0, qx, qy, x2, y2):
    """Exact quadratic-to-cubic Bezier path (CairoSVG Q hardcodes marker angle=0)."""
    c1x = x0 + (qx - x0) * 2 / 3
    c1y = y0 + (qy - y0) * 2 / 3
    c2x = x2 + (qx - x2) * 2 / 3
    c2y = y2 + (qy - y2) * 2 / 3
    return f"M {x0:.1f} {y0:.1f} C {c1x:.1f} {c1y:.1f}, {c2x:.1f} {c2y:.1f}, {x2:.1f} {y2:.1f}"


def fig5_8_floodplain():
    """图 5.8 河漫滩的形成与发展（A/B/C/D 四阶段，教材 P150）"""
    w, h = 780, 476
    b = []
    cards = [
        (26, 62, 356, 155, "A. 第一阶段：侧蚀展宽与边滩（雏形河漫滩）", "right"),
        (398, 62, 356, 155, "B. 第二阶段：侧向堆积 + 洪水垂向加积（二元结构）", "right"),
        (26, 227, 356, 155, "C. 第三阶段：河曲发育与宽广河漫滩形成", "right"),
        (398, 227, 356, 155, "D. 第四阶段：河床回摆、裁弯成牛轭湖与晚期叠加", "left"),
    ]

    for idx, (x, y, cw, ch, title, direction) in enumerate(cards):
        b.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
        b.append(f'<text x="{x+10}" y="{y+19}" font-size="11" font-weight="700" fill="{C["ink"]}">{esc(title)}</text>')
        gx1, gx2 = x + 14, x + cw - 14
        gy_top, gy_bot = y + 30, y + ch - 26
        b.append(f'<rect x="{gx1}" y="{gy_top}" width="{gx2-gx1}" height="{gy_bot-gy_top}" fill="#ffffff" stroke="#cbd5e1" stroke-width="0.9"/>')
        b.append(f'<rect x="{gx1}" y="{gy_bot-14}" width="{gx2-gx1}" height="14" fill="url(#hatch-rock)" stroke="#94a3b8" stroke-width="0.7"/>')

        if idx == 0:
            b.append(f'<polygon points="{gx1},{gy_top} {gx1+36},{gy_top} {gx1+62},{gy_bot-14} {gx1},{gy_bot-14}" fill="url(#hatch-rock)" stroke="#64748b" stroke-width="0.9"/>')
            b.append(f'<polygon points="{gx2},{gy_top} {gx2-104},{gy_top} {gx2-122},{gy_bot-14} {gx2},{gy_bot-14}" fill="url(#hatch-rock)" stroke="#64748b" stroke-width="0.9"/>')
            # Wider point bar so label fits comfortably
            b.append(f'<polygon points="{gx1+62},{gy_bot-14} {gx1+144},{gy_bot-14} {gx1+132},{gy_bot-34} {gx1+76},{gy_bot-36}" fill="url(#dots-gravel)" stroke="#64748b" stroke-width="0.9"/>')
            # Lowered channel water surface for clean clearance under 9 枯水位
            b.append(f'<polygon points="{gx1+132},{gy_bot-34} {gx1+144},{gy_bot-14} {gx2-122},{gy_bot-14} {gx2-112},{gy_bot-34}" fill="#bae6fd" stroke="{C["blue"]}" stroke-width="1"/>')
            # Flood level dashed (10) raised nicely
            b.append(f'<line x1="{gx1+46}" y1="{gy_bot-58}" x2="{gx2-106}" y2="{gy_bot-58}" stroke="{C["blue"]}" stroke-width="1" stroke-dasharray="4,3"/>')
            b.append(f'<text x="{gx1+52}" y="{gy_bot-62}" font-size="8.8" fill="{C["blue"]}">10 洪水位</text>')
            b.append(f'<text x="{gx1+174}" y="{gy_bot-40}" text-anchor="middle" font-size="8.8" fill="{C["blue"]}">9 枯水位</text>')
            # Helical circulation (8) with directional arrowheads (top -> concave bank right, bottom -> convex point bar left)
            b.append(f'<path d="{q2c(gx1+156, gy_bot-27, gx1+174, gy_bot-31, gx1+190, gy_bot-27)}" fill="none" stroke="{C["red"]}" stroke-width="1.3" marker-end="url(#arr-red)"/>')
            b.append(f'<path d="{q2c(gx1+190, gy_bot-19, gx1+174, gy_bot-15, gx1+156, gy_bot-19)}" fill="none" stroke="{C["red"]}" stroke-width="1.3" marker-end="url(#arr-red)"/>')
            b.append(f'<text x="{gx1+174}" y="{gy_bot-21}" text-anchor="middle" font-size="8" font-weight="700" fill="{C["red"]}">8</text>')
            b.append(f'<rect x="{gx1+76}" y="{gy_bot-31}" width="54" height="14" rx="3" fill="#ffffff" opacity="0.88"/>')
            b.append(f'<text x="{gx1+103}" y="{gy_bot-21}" text-anchor="middle" font-size="8.6" font-weight="700" fill="{C["amber"]}">边滩(1~2)</text>')
            b.append(f'<text x="{gx2-56}" y="{gy_top+24}" text-anchor="middle" font-size="9" font-weight="600" fill="{C["red"]}">凹岸侧蚀→</text>')

        elif idx == 1:
            b.append(f'<polygon points="{gx1},{gy_top} {gx1+32},{gy_top} {gx1+56},{gy_bot-14} {gx1},{gy_bot-14}" fill="url(#hatch-rock)" stroke="#64748b" stroke-width="0.9"/>')
            b.append(f'<polygon points="{gx2},{gy_top} {gx2-65},{gy_top} {gx2-82},{gy_bot-14} {gx2},{gy_bot-14}" fill="url(#hatch-rock)" stroke="#64748b" stroke-width="0.9"/>')
            b.append(f'<polygon points="{gx1+56},{gy_bot-14} {gx2-125},{gy_bot-14} {gx2-130},{gy_bot-34} {gx1+63},{gy_bot-34}" fill="url(#dots-gravel)" stroke="#64748b" stroke-width="0.9"/>')
            b.append(f'<polygon points="{gx1+63},{gy_bot-34} {gx2-130},{gy_bot-34} {gx2-136},{gy_bot-50} {gx1+58},{gy_bot-50}" fill="#fde68a" stroke="{C["amber"]}" stroke-width="0.9"/>')
            b.append(f'<polygon points="{gx2-130},{gy_bot-34} {gx2-125},{gy_bot-14} {gx2-82},{gy_bot-14} {gx2-74},{gy_bot-40}" fill="#bae6fd" stroke="{C["blue"]}" stroke-width="1"/>')
            b.append(f'<line x1="{gx1+42}" y1="{gy_bot-58}" x2="{gx2-68}" y2="{gy_bot-58}" stroke="{C["blue"]}" stroke-width="1" stroke-dasharray="4,3"/>')
            b.append(f'<text x="{gx1+132}" y="{gy_bot-39}" text-anchor="middle" font-size="8.8" font-weight="700" fill="{C["amber"]}">4 早期河漫滩细砂（上细）</text>')
            b.append(f'<rect x="{gx1+68}" y="{gy_bot-31}" width="128" height="14" rx="3" fill="#ffffff" opacity="0.86"/>')
            b.append(f'<text x="{gx1+132}" y="{gy_bot-21}" text-anchor="middle" font-size="8.6" font-weight="600" fill="{C["ink"]}">1~3 河床相砾石/砂（下粗）</text>')
            b.append(f'<text x="{gx1+48}" y="{gy_bot-62}" font-size="8.5" fill="{C["blue"]}">10 洪水位（垂向加积）</text>')

        elif idx == 2:
            b.append(f'<polygon points="{gx1},{gy_top} {gx1+24},{gy_top} {gx1+42},{gy_bot-14} {gx1},{gy_bot-14}" fill="url(#hatch-rock)" stroke="#64748b" stroke-width="0.9"/>')
            b.append(f'<polygon points="{gx2},{gy_top} {gx2-26},{gy_top} {gx2-42},{gy_bot-14} {gx2},{gy_bot-14}" fill="url(#hatch-rock)" stroke="#64748b" stroke-width="0.9"/>')
            b.append(f'<rect x="{gx1+42}" y="{gy_bot-34}" width="{gx2-gx1-124}" height="20" fill="url(#dots-gravel)" stroke="#64748b" stroke-width="0.9"/>')
            b.append(f'<rect x="{gx1+38}" y="{gy_bot-52}" width="{gx2-gx1-124}" height="18" fill="#fde68a" stroke="{C["amber"]}" stroke-width="0.9"/>')
            b.append(f'<polygon points="{gx2-84},{gy_bot-42} {gx2-82},{gy_bot-14} {gx2-42},{gy_bot-14} {gx2-36},{gy_bot-42}" fill="#bae6fd" stroke="{C["blue"]}" stroke-width="1"/>')
            b.append(f'<line x1="{gx1+30}" y1="{gy_bot-60}" x2="{gx2-30}" y2="{gy_bot-60}" stroke="{C["blue"]}" stroke-width="1" stroke-dasharray="4,3"/>')
            b.append(f'<text x="{gx1+142}" y="{gy_bot-40}" text-anchor="middle" font-size="9" font-weight="700" fill="{C["amber"]}">4 宽广早期河漫滩细砂</text>')
            b.append(f'<rect x="{gx1+66}" y="{gy_bot-31}" width="152" height="14" rx="3" fill="#ffffff" opacity="0.88"/>')
            b.append(f'<text x="{gx1+142}" y="{gy_bot-21}" text-anchor="middle" font-size="8.6" font-weight="600" fill="{C["ink"]}">1~3 河床冲积物（含淤泥夹层3）</text>')
            b.append(f'<text x="{gx2-62}" y="{gy_bot-25}" text-anchor="middle" font-size="8.5" font-weight="700" fill="{C["blue"]}">河床</text>')

        else:
            b.append(f'<polygon points="{gx1},{gy_top} {gx1+24},{gy_top} {gx1+42},{gy_bot-14} {gx1},{gy_bot-14}" fill="url(#hatch-rock)" stroke="#64748b" stroke-width="0.9"/>')
            b.append(f'<polygon points="{gx2},{gy_top} {gx2-24},{gy_top} {gx2-40},{gy_bot-14} {gx2},{gy_bot-14}" fill="url(#hatch-rock)" stroke="#64748b" stroke-width="0.9"/>')
            b.append(f'<rect x="{gx1+42}" y="{gy_bot-30}" width="{gx2-gx1-82}" height="16" fill="url(#dots-gravel)" stroke="#64748b" stroke-width="0.8"/>')
            b.append(f'<rect x="{gx1+40}" y="{gy_bot-44}" width="{gx2-gx1-80}" height="14" fill="#fde68a" stroke="{C["amber"]}" stroke-width="0.8"/>')
            b.append(f'<rect x="{gx1+96}" y="{gy_bot-58}" width="{gx2-gx1-136}" height="14" fill="#fed7aa" stroke="#ea580c" stroke-width="0.9"/>')
            b.append(f'<polygon points="{gx1+50},{gy_bot-52} {gx1+56},{gy_bot-24} {gx1+94},{gy_bot-24} {gx1+100},{gy_bot-52}" fill="#bae6fd" stroke="{C["blue"]}" stroke-width="1.1"/>')
            b.append(f'<path d="M {gx2-96} {gy_bot-58} Q {gx2-74} {gy_bot-32} {gx2-52} {gy_bot-58} Z" fill="#94a3b8" stroke="#334155" stroke-width="1"/>')
            b.append(f'<text x="{gx1+75}" y="{gy_bot-34}" text-anchor="middle" font-size="8.5" font-weight="700" fill="{C["blue"]}">新河床</text>')
            b.append(f'<text x="{gx1+165}" y="{gy_bot-48}" text-anchor="middle" font-size="8.8" font-weight="700" fill="#c2410c">5 晚期河漫滩细砂</text>')
            b.append(f'<text x="{gx1+165}" y="{gy_bot-34}" text-anchor="middle" font-size="8.2" fill="{C["amber"]}">4 早期河漫滩细砂</text>')
            # Nudged clearly upward by 8px from top of layer 5
            b.append(f'<text x="{gx2-74}" y="{gy_bot-68}" text-anchor="middle" font-size="8.8" font-weight="700" fill="#334155">6 牛轭湖淤泥</text>')

        ay = y + ch - 11
        if direction == "right":
            b.append(f'<line x1="{x+110}" y1="{ay}" x2="{x+246}" y2="{ay}" stroke="{C["red"]}" stroke-width="1.8" marker-end="url(#arr-red)"/>')
            b.append(f'<text x="{x+178}" y="{ay-4}" text-anchor="middle" font-size="9" font-weight="600" fill="{C["red"]}">7 河床移动方向（向右摆动）</text>')
        else:
            b.append(f'<line x1="{x+246}" y1="{ay}" x2="{x+110}" y2="{ay}" stroke="{C["red"]}" stroke-width="1.8" marker-end="url(#arr-red)"/>')
            b.append(f'<text x="{x+178}" y="{ay-4}" text-anchor="middle" font-size="9" font-weight="600" fill="{C["red"]}">7 河床移动方向（反向左摆）</text>')

    b.append(f'<rect x="26" y="394" width="728" height="68" rx="8" fill="{C["blue_lt"]}" stroke="{C["blue"]}" stroke-width="1"/>')
    b.append(f'<text x="40" y="413" font-size="10.5" font-weight="700" fill="{C["blue"]}">教材图 5.8 完整图例（1~10）与答题核心：</text>')
    b.append(f'<text x="40" y="431" font-size="10" fill="{C["ink"]}">1~3. 河床冲积物（1.砾石，2.砂和小砾，3.淤泥夹层）；4. 早期河漫滩沉积细砂；5. 晚期河漫滩沉积细砂；6. 牛轭湖淤泥沉积；</text>')
    b.append(f'<text x="40" y="449" font-size="10" fill="{C["ink"]}">7. 河床移动方向；8. 弯道横向环流；9. 枯水位；10. 洪水位。核心机制：侧向堆积（凸岸堆积、凹岸侵蚀）+ 洪水期垂向堆积 → “上细下粗”二元结构。</text>')
    return svg_wrap(w, h, "图 5.8 河漫滩的形成与发展四阶段示意图（重点绘图题）", "\n  ".join(b), "依据教材 P149–150 图 5.8 还原四阶段演变与二元结构")


def fig5_9_12_river_terraces():
    """图 5.9 阶地形态要素 + 图 5.11–5.12 按形成物质分类三大阶地（教材 P151–153）"""
    w, h = 780, 425
    b = []
    b.append(f'<rect x="28" y="58" width="724" height="132" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    b.append(f'<text x="42" y="77" font-size="11.5" font-weight="700" fill="{C["ink"]}">图 5.9 河流阶地形态要素（级数自下而上：一级→二级…；阶地愈高年代愈老）</text>')
    pts = "56,156 76,170 132,170 144,156 222,154 252,126 408,122 442,96 592,92 632,74 736,74 736,180 56,180"
    b.append(f'<polygon points="{pts}" fill="#f1f5f9" stroke="{C["ink"]}" stroke-width="1.5"/>')
    b.append(f'<polygon points="70,162 76,170 132,170 138,162" fill="#7dd3fc" stroke="{C["blue"]}" stroke-width="1"/>')
    b.append(f'<text x="104" y="157" text-anchor="middle" font-size="10" font-weight="700" fill="{C["blue"]}">R 河床</text>')
    b.append(f'<text x="184" y="148" text-anchor="middle" font-size="10" font-weight="700" fill="{C["green"]}">P 河漫滩</text>')
    b.append(f'<circle cx="252" cy="126" r="3" fill="{C["red"]}"/><text x="246" y="114" text-anchor="end" font-size="9.8" font-weight="700" fill="{C["red"]}">A 阶地前缘</text>')
    # Plain ASCII T1/T2 & h1/h3 (avoids CairoSVG tspan displacement with text-anchor="middle" & zero tofu boxes!)
    b.append(f'<text x="330" y="114" text-anchor="middle" font-size="10.2" font-weight="700" fill="{C["ink"]}">ABD 一级阶地面（T1）</text>')
    b.append(f'<circle cx="408" cy="122" r="3" fill="{C["red"]}"/><text x="404" y="138" text-anchor="end" font-size="9.5" fill="{C["red"]}">D 阶地后缘</text>')
    b.append(f'<text x="220" y="136" text-anchor="end" font-size="9" font-weight="600" fill="{C["amber"]}">AF陡坎</text>')
    b.append(f'<text x="518" y="88" text-anchor="middle" font-size="10.2" font-weight="700" fill="{C["ink"]}">二级阶地面（T2，年代更老）</text>')
    b.append(f'<text x="424" y="106" text-anchor="end" font-size="9" font-weight="600" fill="{C["amber"]}">ED陡坎</text>')
    b.append(f'<line x1="138" y1="162" x2="670" y2="162" stroke="{C["blue"]}" stroke-width="0.9" stroke-dasharray="4,3"/>')
    b.append(f'<line x1="286" y1="126" x2="286" y2="162" stroke="{C["blue"]}" stroke-width="1.4" marker-start="url(#arr-blue)" marker-end="url(#arr-blue)"/>')
    b.append(f'<text x="292" y="148" font-size="9.5" font-weight="700" fill="{C["blue"]}">h1</text>')
    b.append(f'<line x1="512" y1="95" x2="512" y2="162" stroke="{C["blue"]}" stroke-width="1.4" marker-start="url(#arr-blue)" marker-end="url(#arr-blue)"/>')
    b.append(f'<text x="518" y="134" font-size="9.5" font-weight="700" fill="{C["blue"]}">h3</text>')
    b.append(f'<text x="668" y="156" text-anchor="end" font-size="9" fill="{C["blue"]}">平水期水面基准</text>')

    # Bottom 3 panels (already QA PASS!)
    b.append(f'<rect x="28" y="204" width="208" height="190" rx="8" fill="{C["panel"]}" stroke="{C["amber"]}" stroke-width="1.2"/>')
    b.append(f'<text x="132" y="224" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["amber"]}">1. 侵蚀阶地（基岩构成）</text>')
    b.append(f'<polygon points="40,256 88,256 102,292 162,292 174,256 224,256 224,334 40,334" fill="url(#hatch-rock)" stroke="#475569" stroke-width="1.2"/>')
    b.append(f'<polygon points="114,292 120,304 144,304 150,292" fill="#7dd3fc" stroke="{C["blue"]}" stroke-width="1"/>')
    b.append(f'<rect x="64" y="312" width="136" height="16" rx="3" fill="#ffffff" opacity="0.86"/>')
    b.append(f'<text x="132" y="324" text-anchor="middle" font-size="10" font-weight="600" fill="{C["ink"]}">纯基岩（极少冲积物）</text>')
    b.append(f'<text x="132" y="352" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">发育于构造抬升山区河谷</text>')
    b.append(f'<text x="132" y="368" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">阶面仅有少量坡积/残积物</text>')

    b.append(f'<rect x="248" y="204" width="284" height="190" rx="8" fill="{C["panel"]}" stroke="{C["blue"]}" stroke-width="1.2"/>')
    b.append(f'<text x="390" y="224" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["blue"]}">2. 堆积阶地（全由冲积物构成，图 5.11）</text>')
    b.append(f'<text x="321" y="242" text-anchor="middle" font-size="10" font-weight="700" fill="{C["ink"]}">A. 上叠阶地（新覆老上）</text>')
    b.append(f'<rect x="260" y="298" width="122" height="34" fill="#fde68a" stroke="#92400e" stroke-width="1"/>')
    b.append(f'<text x="321" y="320" text-anchor="middle" font-size="9.5" fill="{C["amber"]}">老冲积层</text>')
    b.append(f'<polygon points="260,256 304,256 312,276 334,276 342,256 382,256 382,298 260,298" fill="#dbeafe" stroke="{C["blue"]}" stroke-width="1"/>')
    b.append(f'<polygon points="310,268 314,276 332,276 336,268" fill="#38bdf8"/>')
    b.append(f'<text x="282" y="282" text-anchor="middle" font-size="9" font-weight="600" fill="{C["blue"]}">新冲积层</text>')

    b.append(f'<text x="459" y="242" text-anchor="middle" font-size="10" font-weight="700" fill="{C["ink"]}">B. 内叠阶地（新嵌老内）</text>')
    b.append(f'<polygon points="398,256 426,256 436,332 482,332 492,256 520,256 520,332 398,332" fill="#fde68a" stroke="#92400e" stroke-width="1"/>')
    b.append(f'<polygon points="428,282 446,282 452,300 468,300 474,282 490,282 482,332 436,332" fill="#dbeafe" stroke="{C["blue"]}" stroke-width="1"/>')
    b.append(f'<polygon points="450,292 454,300 466,300 470,292" fill="#38bdf8"/>')
    b.append(f'<text x="412" y="294" text-anchor="middle" font-size="8.8" fill="{C["amber"]}">老</text>')
    b.append(f'<text x="506" y="294" text-anchor="middle" font-size="8.8" fill="{C["amber"]}">老</text>')
    b.append(f'<text x="459" y="320" text-anchor="middle" font-size="9" font-weight="600" fill="{C["blue"]}">新冲积层</text>')
    b.append(f'<text x="390" y="352" text-anchor="middle" font-size="9.3" fill="{C["muted"]}">下切深度未超过冲积层厚度（中下游常见）</text>')
    b.append(f'<text x="390" y="368" text-anchor="middle" font-size="9" fill="{C["red"]}">勘误：内叠按新老应为“由外向内”叠生（原书 P152 写反）</text>')

    b.append(f'<rect x="544" y="204" width="208" height="190" rx="8" fill="{C["panel"]}" stroke="{C["green"]}" stroke-width="1.2"/>')
    b.append(f'<text x="648" y="224" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["green"]}">3. 基座阶地（图 5.12）</text>')
    b.append(f'<rect x="556" y="250" width="54" height="24" fill="#fde68a" stroke="#92400e" stroke-width="1"/>')
    b.append(f'<rect x="686" y="250" width="54" height="24" fill="#fde68a" stroke="#92400e" stroke-width="1"/>')
    b.append(f'<polygon points="556,274 610,274 624,310 672,310 686,274 740,274 740,334 556,334" fill="url(#hatch-rock)" stroke="#475569" stroke-width="1.2"/>')
    b.append(f'<polygon points="628,300 634,310 662,310 668,300" fill="#7dd3fc" stroke="{C["blue"]}" stroke-width="1"/>')
    b.append(f'<text x="583" y="266" text-anchor="middle" font-size="8.8" font-weight="600" fill="{C["amber"]}">冲积物</text>')
    b.append(f'<text x="713" y="266" text-anchor="middle" font-size="8.8" font-weight="600" fill="{C["amber"]}">冲积物</text>')
    b.append(f'<rect x="606" y="314" width="84" height="16" rx="3" fill="#ffffff" opacity="0.86"/>')
    b.append(f'<text x="648" y="326" text-anchor="middle" font-size="9.8" font-weight="700" fill="{C["ink"]}">下部出露基岩</text>')
    b.append(f'<text x="648" y="352" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">下切超过原冲积层厚度、切入基岩</text>')
    b.append(f'<text x="648" y="368" text-anchor="middle" font-size="9.5" fill="{C["muted"]}">上覆冲积物，陡坎下部露基岩</text>')

    b.append(f'<text x="390" y="412" text-anchor="middle" font-size="9.8" fill="{C["muted"]}">注：依据吴成基教材 P151–153 绘制；按形成物质及结构仅分上述 3 类（本教材未单列埋藏阶地）。</text>')
    return svg_wrap(w, h, "图 5.9–5.12 河流阶地形态要素与按形成物质分类", "\n  ".join(b), "依据教材 P151–153（真题高频考点：按形成物质分类）")


def fig5_27_aeolian_transport():
    """图 5.27 风沙运动的三种基本形式（教材 P171）"""
    w, h = 760, 305
    b = []
    b.append(f'<line x1="60" y1="80" x2="210" y2="80" stroke="{C["blue"]}" stroke-width="2.4" marker-end="url(#arr-blue)"/>')
    b.append(f'<text x="135" y="71" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["blue"]}">风向 →（起沙风速 &gt;4 m/s）</text>')

    # Ground surface (sand bed) at y=230
    b.append(f'<rect x="36" y="230" width="688" height="28" fill="url(#dots-loess)" stroke="{C["amber"]}" stroke-width="1.3"/>')
    b.append(f'<text x="380" y="249" text-anchor="middle" font-size="10.5" font-weight="600" fill="{C["amber"]}">沙床地表（风沙流主要集中在近地面 10 cm 薄层内；90%以上在 30 cm 以内）</text>')

    # 1) 悬移 box placed cleanly ABOVE the dashed curve (box y=62..88, curve y=116..124)
    b.append(f'<rect x="488" y="60" width="228" height="28" rx="6" fill="{C["blue_lt"]}" stroke="{C["blue"]}" stroke-width="1"/>')
    b.append(f'<text x="602" y="78" text-anchor="middle" font-size="11" font-weight="700" fill="{C["blue"]}">① 悬移（粒径 &lt; 0.2 mm，长距离搬运）</text>')
    b.append(f'<path d="M 64 116 Q 160 100 260 118 T 460 112 T 680 114" fill="none" stroke="{C["blue"]}" stroke-width="1.8" stroke-dasharray="6,4" marker-end="url(#arr-blue)"/>')
    for cx, cy in [(130, 111), (255, 117), (390, 109), (540, 114), (630, 112)]:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="2.2" fill="{C["blue"]}"/>')

    # 2) 跃移 (shortened left to x=70..476 so 3rd arc ends cleanly left of ③ 蠕移 box & above creep line!)
    b.append(f'<path d="M 74 222 Q 100 144 206 218 Q 232 146 340 218 Q 366 150 472 214" fill="none" stroke="{C["amber"]}" stroke-width="2.2" marker-end="url(#arr-amber)"/>')
    for cx, cy in [(112, 178), (170, 200), (246, 178), (305, 200), (382, 180)]:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="3.2" fill="{C["amber"]}"/>')
    b.append(f'<rect x="236" y="132" width="212" height="28" rx="6" fill="{C["amber_lt"]}" stroke="{C["amber"]}" stroke-width="1"/>')
    b.append(f'<text x="342" y="150" text-anchor="middle" font-size="11" font-weight="700" fill="{C["amber"]}">② 跃移（粒径 2～0.2 mm，主要方式）</text>')

    # 3) 蠕移 grains sit FLUSH on top of sand bed (y=230 -> grain r=5 at cy=225!)
    b.append(f'<line x1="120" y1="225" x2="672" y2="225" stroke="{C["red"]}" stroke-width="2" marker-end="url(#arr-red)"/>')
    for cx in (165, 285, 415, 555, 625):
        b.append(f'<circle cx="{cx}" cy="225" r="5" fill="#fed7aa" stroke="{C["red"]}" stroke-width="1.3"/>')
    b.append(f'<rect x="504" y="164" width="212" height="28" rx="6" fill="{C["red_lt"]}" stroke="{C["red"]}" stroke-width="1"/>')
    b.append(f'<text x="610" y="182" text-anchor="middle" font-size="11" font-weight="700" fill="{C["red"]}">③ 蠕移（粗粒贴地滚动/蠕动）</text>')

    b.append(f'<text x="380" y="286" text-anchor="middle" font-size="9.8" fill="{C["muted"]}">区分注意（教材 P171）：风沙运动三种基本形式为悬移、跃移、蠕移（图 5.27）；风蚀作用五种形式为吹扬、跳跃、溜动、磨蚀、擦蚀（口诀：吹跳溜摩擦）。</text>')
    return svg_wrap(w, h, "图 5.27 风沙运动的三种基本形式", "\n  ".join(b), "依据教材 P171 图 5.27；注意与风蚀五种形式区分")


def fig5_33_34_loess_landforms():
    """图 5.33 黄土沟间地貌（塬/梁/峁）+ 黄土沟谷横剖面与尺度对比（教材 P176–177）"""
    w, h = 780, 418
    b = []
    # Left half: 图 5.33
    b.append(f'<rect x="26" y="60" width="334" height="320" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    b.append(f'<text x="193" y="80" text-anchor="middle" font-size="12" font-weight="700" fill="{C["ink"]}">图 5.33 黄土沟间地貌类型（P176）</text>')

    b.append(f'<text x="40" y="102" font-size="11" font-weight="700" fill="{C["amber"]}">A. 黄土塬（顶面平坦宽阔，边缘 3°~5°）</text>')
    b.append(f'<polygon points="46,150 70,114 272,114 298,150" fill="url(#dots-loess)" stroke="{C["amber"]}" stroke-width="1.3"/>')
    b.append(f'<rect x="46" y="150" width="252" height="14" fill="url(#hatch-rock)" stroke="#64748b" stroke-width="0.9"/>')
    b.append(f'<text x="172" y="136" text-anchor="middle" font-size="10" font-weight="600" fill="{C["ink"]}">黄土（最高堆积面，如董志塬、洛川塬）</text>')
    b.append(f'<text x="310" y="160" font-size="9" fill="{C["muted"]}">基岩</text>')

    b.append(f'<text x="40" y="190" font-size="11" font-weight="700" fill="{C["amber"]}">B. 黄土梁（长条状黄土丘陵：斜梁/平梁/峁梁）</text>')
    b.append(f'<path d="M 46 250 L 94 206 L 234 202 L 298 250 Z" fill="url(#dots-loess)" stroke="{C["amber"]}" stroke-width="1.3"/>')
    b.append(f'<line x1="94" y1="206" x2="104" y2="250" stroke="{C["amber"]}" stroke-width="0.7" stroke-dasharray="3,2" opacity="0.5"/>')
    b.append(f'<line x1="234" y1="202" x2="224" y2="250" stroke="{C["amber"]}" stroke-width="0.7" stroke-dasharray="3,2" opacity="0.5"/>')
    b.append(f'<rect x="46" y="250" width="252" height="12" fill="url(#hatch-rock)" stroke="#64748b" stroke-width="0.8"/>')
    b.append(f'<rect x="86" y="222" width="172" height="17" rx="3" fill="#f8ecd1" opacity="0.92"/>')
    b.append(f'<text x="172" y="234" text-anchor="middle" font-size="9.5" font-weight="600" fill="{C["ink"]}">长条状分水岭脊（平梁又称破碎塬）</text>')

    b.append(f'<text x="40" y="286" font-size="11" font-weight="700" fill="{C["amber"]}">C. 黄土峁（浑圆状黄土丘，峁坡 15°~35°）</text>')
    b.append(f'<path d="M 46 348 Q 90 292 140 344 Q 184 296 230 344 Q 266 302 298 348 Z" fill="url(#dots-loess)" stroke="{C["amber"]}" stroke-width="1.3"/>')
    b.append(f'<rect x="46" y="348" width="252" height="12" fill="url(#hatch-rock)" stroke="#64748b" stroke-width="0.8"/>')
    b.append(f'<text x="172" y="372" text-anchor="middle" font-size="9.2" fill="{C["muted"]}">另含：墹地（老沟谷堆积平坦谷地）、破墹、坪地（黄土坪）</text>')

    # Right half: widened to x=372..756 so ALL descriptions have generous right margin!
    b.append(f'<rect x="372" y="60" width="384" height="320" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    b.append(f'<text x="564" y="80" text-anchor="middle" font-size="12" font-weight="700" fill="{C["ink"]}">黄土沟谷横剖面形态与发育尺度（P176–177）</text>')

    gullies = [
        ("1. 细沟", "深几cm~10~20cm；宽十几~几十cm；农耕坡地密如蛛网", "rill", 98),
        ("2. 浅沟", "深 0.5~1.0m；宽 2~3m；横剖面倒“人”字形", "shallow", 152),
        ("3. 切沟（含悬沟）", "深1~2m至十多m，宽2~3m至数十m；V形，沟头1~3m陡崖", "cut", 206),
        ("4. 冲沟", "深 10多m至40~50m；长数百m至数km；“U”字形", "gully", 260),
        ("5. 坳沟（干沟）/河沟", "古代侵蚀沟现代发展；箱形横剖面 + 谷底“V”形沟槽", "box", 314),
    ]
    for name, desc, kind, gy in gullies:
        b.append(f'<rect x="384" y="{gy}" width="102" height="44" rx="5" fill="#ffffff" stroke="#cbd5e1"/>')
        if kind == "rill":
            b.append(f'<path d="M 390 {gy+16} L 412 {gy+16} L 416 {gy+22} L 420 {gy+16} L 436 {gy+16} L 440 {gy+22} L 444 {gy+16} L 480 {gy+16}" fill="none" stroke="{C["amber"]}" stroke-width="1.8"/>')
        elif kind == "shallow":
            b.append(f'<path d="M 390 {gy+14} L 418 {gy+28} L 435 {gy+32} L 452 {gy+28} L 480 {gy+14}" fill="none" stroke="{C["amber"]}" stroke-width="2"/>')
            b.append(f'<text x="435" y="{gy+22}" text-anchor="middle" font-size="8.4" fill="{C["blue"]}">倒“人”字</text>')
        elif kind == "cut":
            b.append(f'<path d="M 390 {gy+12} L 414 {gy+12} L 435 {gy+38} L 456 {gy+12} L 480 {gy+12}" fill="none" stroke="{C["red"]}" stroke-width="2"/>')
            b.append(f'<text x="435" y="{gy+24}" text-anchor="middle" font-size="9" font-weight="700" fill="{C["red"]}">V</text>')
        elif kind == "gully":
            b.append(f'<path d="M 390 {gy+10} L 410 {gy+10} Q 414 {gy+38} 435 {gy+38} Q 456 {gy+38} 460 {gy+10} L 480 {gy+10}" fill="none" stroke="{C["blue"]}" stroke-width="2"/>')
            b.append(f'<text x="435" y="{gy+26}" text-anchor="middle" font-size="9.5" font-weight="700" fill="{C["blue"]}">U</text>')
        else:
            b.append(f'<path d="M 388 {gy+9} L 398 {gy+9} L 403 {gy+31} L 424 {gy+31} L 435 {gy+41} L 446 {gy+31} L 467 {gy+31} L 472 {gy+9} L 482 {gy+9}" fill="none" stroke="{C["green"]}" stroke-width="2"/>')
            b.append(f'<text x="435" y="{gy+23}" text-anchor="middle" font-size="8" font-weight="700" fill="{C["green"]}">箱形+V槽</text>')

        b.append(f'<text x="495" y="{gy+17}" font-size="11" font-weight="700" fill="{C["ink"]}">{esc(name)}</text>')
        b.append(f'<text x="495" y="{gy+34}" font-size="9" fill="{C["muted"]}">{esc(desc)}</text>')

    b.append(f'<text x="390" y="401" text-anchor="middle" font-size="9.8" fill="{C["muted"]}">注：依据教材 P175–177 精准校准（含手写稿 p10 右下对比表校准）；坳沟仅暴雨有洪水、无沟阶地，河沟切入地下水面、有沟阶地。</text>')
    return svg_wrap(w, h, "图 5.33–5.34 黄土沟间地貌与黄土沟谷地貌对比图（真题核心）", "\n  ".join(b), "依据教材 P175–177；墹地（音 jiàn）为教材正字")


def fig5_37_coastal_zones():
    """图 5.37 海岸带的划分（教材 P181）"""
    w, h = 760, 325
    b = []
    # Vertical dashed boundaries shifted slightly left (x=140, 282, 438, 636) to leave a clean right margin (636..740) for water level labels!
    b.append(f'<polygon points="282,162 728,162 728,256 636,244 438,194" fill="#dbeafe" opacity="0.75"/>')
    b.append(f'<polygon points="44,126 140,126 282,162 438,194 636,244 728,254 728,270 44,270" fill="url(#dots-loess)" stroke="{C["amber"]}" stroke-width="1.6"/>')

    for bx in (140, 282, 438, 636):
        b.append(f'<line x1="{bx}" y1="74" x2="{bx}" y2="270" stroke="#64748b" stroke-width="1.1" stroke-dasharray="4,3"/>')

    b.append(f'<line x1="282" y1="162" x2="732" y2="162" stroke="{C["blue"]}" stroke-width="1.6"/>')
    b.append(f'<text x="646" y="156" font-size="10.2" font-weight="700" fill="{C["blue"]}">平均高潮位</text>')
    b.append(f'<line x1="438" y1="194" x2="732" y2="194" stroke="{C["blue"]}" stroke-width="1.4" stroke-dasharray="6,3"/>')
    b.append(f'<text x="646" y="189" font-size="10.2" font-weight="600" fill="{C["blue"]}">平均低潮位</text>')

    # Red 1/2 wavelength double-arrow clamped cleanly INSIDE seaward boundary (x=622), from y=195 (below 低潮位) to y=240!
    b.append(f'<line x1="620" y1="196" x2="620" y2="239" stroke="{C["red"]}" stroke-width="1.8" marker-start="url(#arr-red)" marker-end="url(#arr-red)"/>')
    b.append(f'<text x="612" y="221" text-anchor="end" font-size="9.6" font-weight="700" fill="{C["red"]}">1/2 波长水深</text>')

    b.append(f'<text x="92" y="88" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["muted"]}">古海岸带</text>')
    b.append(f'<line x1="145" y1="84" x2="631" y2="84" stroke="{C["ink"]}" stroke-width="1.6" marker-start="url(#arr)" marker-end="url(#arr)"/>')
    b.append(f'<rect x="336" y="72" width="104" height="22" rx="4" fill="#ffffff"/>')
    b.append(f'<text x="388" y="87" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["ink"]}">现代海岸带</text>')

    for x1, x2, lbl, col in [
        (143, 279, "潮上带", C["amber"]),
        (285, 435, "潮间带（海水养殖）", C["blue"]),
        (441, 633, "潮下带（沉积物粗）", C["green"]),
    ]:
        b.append(f'<line x1="{x1}" y1="114" x2="{x2}" y2="114" stroke="{col}" stroke-width="1.6" marker-start="url(#arr)" marker-end="url(#arr)"/>')
        b.append(f'<text x="{(x1+x2)/2:.1f}" y="109" text-anchor="middle" font-size="10.8" font-weight="700" fill="{col}">{esc(lbl)}</text>')

    for x1, x2, lbl in [(143, 279, "滨海陆地"), (285, 435, "海滩"), (441, 633, "水下岸坡")]:
        b.append(f'<line x1="{x1}" y1="286" x2="{x2}" y2="286" stroke="{C["ink"]}" stroke-width="1.4" marker-start="url(#arr)" marker-end="url(#arr)"/>')
        b.append(f'<rect x="{(x1+x2)/2-34:.1f}" y="276" width="68" height="19" fill="#ffffff"/>')
        b.append(f'<text x="{(x1+x2)/2:.1f}" y="289" text-anchor="middle" font-size="10.8" font-weight="700" fill="{C["ink"]}">{lbl}</text>')

    b.append(f'<text x="380" y="311" text-anchor="middle" font-size="9.6" fill="{C["muted"]}">注：依据教材 P181 图 5.37 绘制；正文以“平均大潮高/低潮线”与“特大潮汛或风暴潮作用上界”界定潮上/潮间/潮下三带。</text>')
    return svg_wrap(w, h, "图 5.37 海岸带的划分示意图", "\n  ".join(b), "依据教材 P181 图 5.37")


def fig5_42_47_cuesta_fault_scarp():
    """图 5.42 单面山与猪背脊（P188）+ 图 5.47 断层崖的演化（P190）"""
    w, h = 780, 420
    b = []
    b.append(f'<defs>'
             f'<clipPath id="cuesta-a"><polygon points="82,176 118,114 260,176"/></clipPath>'
             f'<clipPath id="hog-b"><polygon points="318,176 394,108 470,176"/></clipPath>'
             f'<clipPath id="hog-c"><polygon points="582,176 629,104 676,176"/></clipPath>'
             f'</defs>')
    b.append(f'<rect x="26" y="58" width="728" height="150" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    b.append(f'<text x="40" y="77" font-size="11.5" font-weight="700" fill="{C["ink"]}">图 5.42 单斜构造地貌：单面山与猪背脊（教材 P188）</text>')

    # A. 单面山: strictly parallel dip lines clipped to triangle! Slope of right face: dy/dx = 62/142 = 0.4366
    b.append(f'<text x="160" y="96" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["blue"]}">A. 单面山（两坡不对称）</text>')
    b.append(f'<polygon points="82,176 118,114 260,176" fill="#fde68a" stroke="{C["amber"]}" stroke-width="1.4"/>')
    b.append(f'<g clip-path="url(#cuesta-a)">')
    for off in (15, 30, 45):
        b.append(f'<line x1="72" y1="{114+off-20:.1f}" x2="270" y2="{114+off+66.4:.1f}" stroke="#b45309" stroke-width="1.1" stroke-dasharray="4,2"/>')
    b.append('</g>')
    b.append(f'<polygon points="82,176 118,114 260,176" fill="none" stroke="{C["amber"]}" stroke-width="1.4"/>')
    b.append(f'<text x="64" y="138" text-anchor="middle" font-size="9" font-weight="600" fill="{C["red"]}">短而陡</text>')
    b.append(f'<text x="64" y="151" text-anchor="middle" font-size="8.4" fill="{C["muted"]}">(近垂层面)</text>')
    b.append(f'<text x="206" y="134" text-anchor="middle" font-size="9" font-weight="600" fill="{C["blue"]}">长而缓（顺层面）</text>')
    b.append(f'<text x="160" y="196" text-anchor="middle" font-size="9.2" fill="{C["muted"]}">岩层倾角较缓，坡度≈岩层倾角</text>')

    # B. 猪背脊(缓): strictly parallel ~52° bedding lines clipped inside triangle!
    b.append(f'<text x="394" y="96" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["green"]}">B. 猪背脊（缓，倾角 &gt;45°）</text>')
    b.append(f'<polygon points="318,176 394,108 470,176" fill="#e2e8f0" stroke="#475569" stroke-width="1.4"/>')
    b.append(f'<g clip-path="url(#hog-b)">')
    for dx in (-34, -14, 6, 26):
        b.append(f'<line x1="{374+dx}" y1="104" x2="{428+dx}" y2="180" stroke="#475569" stroke-width="1.15"/>')
    b.append('</g>')
    b.append(f'<polygon points="318,176 394,108 470,176" fill="none" stroke="#475569" stroke-width="1.4"/>')
    b.append(f'<text x="394" y="196" text-anchor="middle" font-size="9.2" fill="{C["muted"]}">两坡较陡且近似等长、对称</text>')

    # C. 猪背脊(陡): strictly parallel ~78° bedding lines clipped inside triangle!
    b.append(f'<text x="629" y="96" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["green"]}">C. 猪背脊（陡，近直立）</text>')
    b.append(f'<polygon points="582,176 629,104 676,176" fill="#e2e8f0" stroke="#475569" stroke-width="1.4"/>')
    b.append(f'<g clip-path="url(#hog-c)">')
    for dx in (-22, -8, 6, 20):
        b.append(f'<line x1="{622+dx}" y1="102" x2="{636+dx}" y2="180" stroke="#475569" stroke-width="1.15"/>')
    b.append('</g>')
    b.append(f'<polygon points="582,176 629,104 676,176" fill="none" stroke="#475569" stroke-width="1.4"/>')
    b.append(f'<text x="629" y="196" text-anchor="middle" font-size="9.2" fill="{C["muted"]}">多见于背斜或穹隆陡斜翼上</text>')

    # Bottom row: 图 5.47 (already QA PASS!)
    b.append(f'<rect x="26" y="220" width="728" height="174" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    b.append(f'<text x="40" y="240" font-size="11.5" font-weight="700" fill="{C["ink"]}">图 5.47 断层崖的演化四阶段（教材 P190，杨景春，2005）</text>')

    stages = [
        (40, "1. 断层形成断层崖", "崖面陡峭平直，急转直下"),
        (218, "2. 断层三角面形成", "横向 V 形沟谷切割残余崖面"),
        (396, "3. 退化形成浑圆山嘴", "持续剥蚀后退，坡麓堆坡裙"),
        (574, "4. 断块山地被夷平", "长期夷平为缓起伏面"),
    ]
    for i, (sx, st, sd) in enumerate(stages):
        b.append(f'<rect x="{sx}" y="252" width="164" height="106" rx="6" fill="#ffffff" stroke="#cbd5e1"/>')
        if i == 0:
            b.append(f'<polygon points="{sx+10},344 {sx+154},344 {sx+154},314 {sx+116},314 {sx+96},268 {sx+10},268" fill="#fde68a" stroke="{C["amber"]}" stroke-width="1.3"/>')
            b.append(f'<line x1="{sx+92}" y1="262" x2="{sx+124}" y2="344" stroke="{C["red"]}" stroke-width="2" stroke-dasharray="4,2"/>')
            b.append(f'<line x1="{sx+42}" y1="304" x2="{sx+42}" y2="278" stroke="{C["red"]}" stroke-width="2" marker-end="url(#arr-red)"/>')
            b.append(f'<text x="{sx+54}" y="294" font-size="9" font-weight="700" fill="{C["red"]}">上升</text>')
        elif i == 1:
            b.append(f'<polygon points="{sx+10},344 {sx+154},344 {sx+154},320 {sx+10},320" fill="#f1f5f9" stroke="#94a3b8"/>')
            b.append(f'<polygon points="{sx+14},320 {sx+38},276 {sx+62},320" fill="#fde68a" stroke="{C["amber"]}" stroke-width="1.4"/>')
            b.append(f'<polygon points="{sx+58},320 {sx+82},276 {sx+106},320" fill="#fde68a" stroke="{C["amber"]}" stroke-width="1.4"/>')
            b.append(f'<polygon points="{sx+102},320 {sx+126},276 {sx+150},320" fill="#fde68a" stroke="{C["amber"]}" stroke-width="1.4"/>')
            b.append(f'<text x="{sx+82}" y="269" text-anchor="middle" font-size="8.8" font-weight="700" fill="{C["blue"]}">V形谷切割成线状三角面</text>')
        elif i == 2:
            b.append(f'<path d="M {sx+10} 326 Q {sx+38} 288 {sx+62} 326 Q {sx+86} 290 {sx+110} 326 Q {sx+132} 294 {sx+154} 326 L {sx+154} 344 L {sx+10} 344 Z" fill="#fed7aa" stroke="{C["amber"]}" stroke-width="1.3"/>')
            b.append(f'<text x="{sx+82}" y="282" text-anchor="middle" font-size="8.8" fill="{C["amber"]}">棱角磨圆、崖面后退</text>')
        else:
            b.append(f'<path d="M {sx+10} 326 Q {sx+52} 316 {sx+96} 324 T {sx+154} 322 L {sx+154} 344 L {sx+10} 344 Z" fill="#e2e8f0" stroke="#64748b" stroke-width="1.3"/>')
            b.append(f'<line x1="{sx+14}" y1="274" x2="{sx+148}" y2="274" stroke="{C["faint"]}" stroke-width="1" stroke-dasharray="4,3"/>')
            b.append(f'<text x="{sx+82}" y="294" text-anchor="middle" font-size="8.8" fill="{C["muted"]}">原断块高度夷平</text>')

        if i < 3:
            b.append(f'<line x1="{sx+166}" y1="305" x2="{sx+176}" y2="305" stroke="{C["ink"]}" stroke-width="1.8" marker-end="url(#arr)"/>')
        b.append(f'<text x="{sx+82}" y="372" text-anchor="middle" font-size="10" font-weight="700" fill="{C["ink"]}">{esc(st)}</text>')
        b.append(f'<text x="{sx+82}" y="386" text-anchor="middle" font-size="8.8" fill="{C["muted"]}">{esc(sd)}</text>')

    b.append(f'<text x="390" y="410" text-anchor="middle" font-size="9.6" fill="{C["muted"]}">注：依据教材 P188 图 5.42 与 P190 图 5.47 绘制；若断层再活动，老断层崖下部会出现坡度更陡的新断层崖。</text>')
    return svg_wrap(w, h, "图 5.42 单面山/猪背脊 & 图 5.47 断层崖的演化", "\n  ".join(b), "依据教材第五章第七节构造地貌（P188、P190）")


def fig6_25_groundwater():
    """图 6.25 地下水按埋藏条件分类示意图（教材 P234 — 必考绘图核心！）"""
    w, h = 780, 456
    b = []
    # Top zone brackets: g (52..176), h (176..608)
    b.append(f'<line x1="52" y1="62" x2="52" y2="366" stroke="#94a3b8" stroke-width="1" stroke-dasharray="4,3"/>')
    b.append(f'<line x1="176" y1="62" x2="176" y2="128" stroke="#94a3b8" stroke-width="1" stroke-dasharray="4,3"/>')
    b.append(f'<line x1="608" y1="62" x2="608" y2="288" stroke="#94a3b8" stroke-width="1" stroke-dasharray="4,3"/>')

    b.append(f'<line x1="56" y1="74" x2="172" y2="74" stroke="{C["blue"]}" stroke-width="1.6" marker-start="url(#arr-blue)" marker-end="url(#arr-blue)"/>')
    b.append(f'<text x="114" y="68" text-anchor="middle" font-size="10.8" font-weight="700" fill="{C["blue"]}">g 承压水补给区</text>')
    b.append(f'<line x1="180" y1="74" x2="604" y2="74" stroke="{C["purple"]}" stroke-width="1.6" marker-start="url(#arr)" marker-end="url(#arr)"/>')
    b.append(f'<text x="392" y="68" text-anchor="middle" font-size="10.8" font-weight="700" fill="{C["purple"]}">h 承压区</text>')

    # Carefully engineered non-overlapping strata geometry (surface -> vadose -> a -> c -> b -> bottom aquiclude):
    # Surface terrain: (52,108) -> (176,128) -> (380,152) -> (518,224) -> (608,288) -> (728,242)
    # Bottom aquiclude top: (52,208) -> (176,262) -> (380,318) -> (608,334) -> (728,308)
    # Confined aquifer b top (= c bottom): (52,108) [exposed] -> (176,128) -> (176,204) [no! dips cleanly from surface at 176!]
    # Let c start at (176,196) dipping from surface at (176,128)? Wait: at g/h boundary x=176, c emerges to surface!
    # So water table e starts INSIDE c's top surface right of 176 (at x=196, y=158) so c NEVER rises above a!
    # Let's define exact continuous surfaces:
    #   Surface S(x):  (52,108) -- (176,128) -- (380,152) -- (518,224) -- (608,288) -- (728,242)
    #   WaterTable e:  (198,176) -- (380,198) -- (518,224) [exits slope at f=(518,224)]
    #   Aquiclude c top:    (176,128) -- (210,186) -- (380,234) -- (560,256) -- (598,282)
    #   Aquiclude c bottom: (176,158) -- (210,214) -- (380,264) -- (560,282) -- (598,288)
    #   Bottom aquiclude top: (52,202) -- (176,256) -- (380,318) -- (608,336) -- (728,308)

    # 1) Bottom aquiclude
    b.append(f'<polygon points="52,202 176,256 380,318 608,336 728,308 728,366 52,366" fill="url(#hatch-clay)" stroke="#475569" stroke-width="1.2"/>')

    # 2) Confined aquifer b
    b.append(f'<polygon points="52,108 176,128 176,158 210,214 380,264 560,282 608,288 728,256 728,308 608,336 380,318 176,256 52,202" fill="url(#dots-sand)" stroke="{C["blue"]}" stroke-width="1.2"/>')
    b.append(f'<text x="112" y="182" text-anchor="middle" font-size="10.8" font-weight="700" fill="{C["blue"]}">b 承压水含水层</text>')
    b.append(f'<text x="380" y="294" text-anchor="middle" font-size="10.8" font-weight="700" fill="{C["blue"]}">b 承压水含水层（承）</text>')

    # 3) Middle stable aquiclude c (smooth tapered wedge terminating cleanly at valley floor (608,288))
    b.append(f'<polygon points="176,128 210,186 380,234 560,256 608,288 560,282 380,264 210,214 176,158" fill="url(#hatch-clay)" stroke="#475569" stroke-width="1.2"/>')
    b.append(f'<rect x="336" y="242" width="88" height="16" rx="3" fill="#e2e8f0" opacity="0.92"/>')
    b.append(f'<text x="380" y="254" text-anchor="middle" font-size="10.2" font-weight="700" fill="#334155">c 稳定隔水层</text>')

    # 4) Vadose zone fill above c
    b.append(f'<polygon points="176,128 380,152 518,224 560,256 380,234 210,186" fill="#fffdf7" stroke="none"/>')

    # 5) Phreatic aquifer a (upper boundary matches curved water table e identically — ZERO sliver gap!)
    b.append(f'<path d="M 204 176 Q 320 189 518 224 L 560 256 L 380 234 L 210 186 Z" fill="#bae6fd" stroke="{C["blue"]}" stroke-width="1.1"/>')
    b.append(f'<text x="380" y="213" text-anchor="middle" font-size="10.2" font-weight="700" fill="{C["blue"]}">a 潜水含水层（潜）</text>')

    # 6) Water table e (label placed cleanly ABOVE line in vadose zone!)
    b.append(f'<path d="M 204 176 Q 320 189 518 224" fill="none" stroke="{C["blue"]}" stroke-width="2.4"/>')
    b.append(f'<text x="274" y="172" text-anchor="middle" font-size="10" font-weight="700" fill="{C["blue"]}">e 潜水面</text>')

    # 7) Perched water lens d COMPLETELY UNDERGROUND inside vadose zone!
    b.append(f'<path d="M 318 164 Q 352 180 386 167 Q 352 188 318 170 Z" fill="#64748b" stroke="#334155" stroke-width="1"/>')
    b.append(f'<path d="M 326 167 L 378 167 Q 352 178 326 167 Z" fill="#38bdf8" stroke="{C["blue"]}" stroke-width="0.9"/>')
    b.append(f'<line x1="356" y1="165" x2="404" y2="122" stroke="{C["amber"]}" stroke-width="1.5" marker-end="url(#arr-amber)"/>')
    b.append(f'<rect x="406" y="106" width="110" height="22" rx="4" fill="{C["amber_lt"]}" stroke="{C["amber"]}"/>')
    b.append(f'<text x="461" y="121" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C["amber"]}">d 上层滞水</text>')

    # 8) Terrain outline on top
    b.append(f'<path d="M 52 108 L 176 128 L 380 152 L 518 224 L 608 288 L 728 242" fill="none" stroke="{C["ink"]}" stroke-width="2.2"/>')
    b.append(f'<text x="242" y="152" font-size="9.5" fill="{C["muted"]}">包气带</text>')
    for rx in (88, 128, 286):
        b.append(f'<line x1="{rx}" y1="88" x2="{rx}" y2="108" stroke="{C["blue"]}" stroke-width="1.4" marker-end="url(#arr-blue)"/>')
    b.append(f'<text x="114" y="86" text-anchor="middle" font-size="9" fill="{C["blue"]}">降水直接补给</text>')

    # 9) Springs f (下降泉: clean cubic seep arrow slightly ABOVE slope so zero clipping!) & i (上升泉)
    b.append(f'<circle cx="518" cy="224" r="4.8" fill="{C["blue"]}" stroke="#ffffff" stroke-width="1.5"/>')
    b.append(f'<path d="{q2c(524, 223, 540, 230, 554, 241)}" fill="none" stroke="{C["blue"]}" stroke-width="1.8" marker-end="url(#arr-blue)"/>')
    b.append(f'<line x1="521" y1="220" x2="548" y2="196" stroke="{C["blue"]}" stroke-width="1.1" stroke-dasharray="3,2"/>')
    b.append(f'<text x="552" y="196" font-size="10.2" font-weight="700" fill="{C["blue"]}">f 潜水排泄区（下降泉）</text>')

    b.append(f'<circle cx="608" cy="288" r="5.2" fill="{C["red"]}" stroke="#ffffff" stroke-width="1.5"/>')
    b.append(f'<line x1="608" y1="283" x2="608" y2="246" stroke="{C["red"]}" stroke-width="2.1" marker-end="url(#arr-red)"/>')
    b.append(f'<text x="616" y="236" font-size="10.2" font-weight="700" fill="{C["red"]}">i 承压水排泄区</text>')
    b.append(f'<text x="616" y="250" font-size="10" font-weight="700" fill="{C["red"]}">（上升泉）</text>')

    b.append(f'<rect x="28" y="380" width="724" height="62" rx="8" fill="{C["blue_lt"]}" stroke="{C["blue"]}" stroke-width="1"/>')
    b.append(f'<text x="42" y="399" font-size="10.2" font-weight="700" fill="{C["ink"]}">教材图 6.25 完整图例（a–i）：</text>')
    b.append(f'<text x="42" y="416" font-size="9.8" fill="{C["ink"]}">a. 潜水含水层；b. 承压水含水层；c. 隔水层；d. 上层滞水；e. 潜水面；</text>')
    b.append(f'<text x="42" y="432" font-size="9.8" fill="{C["ink"]}">f. 潜水排泄区（下降泉）；g. 承压水补给区；h. 承压区；i. 承压水排泄区（上升泉）。</text>')
    return svg_wrap(w, h, "图 6.25 地下水按埋藏条件分类示意图（重点绘图题）", "\n  ".join(b), "依据教材 P234 图 6.25 完整还原（上层滞水、潜水、承压水）")


def fig7_3_soil_zonation():
    """图 7.3 土壤垂直带和水平带相关性示意图（教材 P264）"""
    w, h = 760, 390
    b = []
    b.append(f'<defs><clipPath id="soil-clip"><rect x="78" y="76" width="612" height="250"/></clipPath></defs>')
    b.append(f'<g clip-path="url(#soil-clip)">')
    b.append(f'<rect x="78" y="76" width="612" height="250" fill="#eff6ff"/>')
    # 6 curves separating 7 bands (top->bottom: 终年积雪, 寒冻, 高山草甸, 寒温带, 温带, 亚热带, 热带)
    # Using clean quadratic paths y(t) = (1-t)^2*y0 + 2(1-t)t*cy + t^2*326
    curves = [
        (110, 672, "#cbd5e1"),  # Band 6 top: 寒冻土壤
        (148, 578, "#bbf7d0"),  # Band 5 top: 高山草甸土壤
        (186, 488, "#d9f99d"),  # Band 4 top: 寒温带土壤
        (224, 402, "#fef08a"),  # Band 3 top: 温带土壤
        (262, 316, "#fed7aa"),  # Band 2 top: 亚热带土壤
        (296, 224, "#fca5a5"),  # Band 1 top: 热带土壤
    ]
    for y0, xend, fill in curves:
        cx = (78 + xend) / 2
        cy = y0 + (326 - y0) * 0.36
        b.append(f'<path d="M 78 {y0} Q {cx:.1f} {cy:.1f} {xend} 326 L 78 326 Z" fill="{fill}" stroke="#64748b" stroke-width="1"/>')

    # Three dashed triangular mountains strictly spanning 7 / 5 / 2 bands!
    # 寒带山地 moved right to mx=618 (left foot 582 > Band 5 xend 578 -> strictly 2 bands: 寒冻 + 终年积雪!)
    for mx, mtop, mhalf in [(152, 86, 56), (362, 134, 48), (618, 214, 36)]:
        b.append(f'<polygon points="{mx-mhalf},326 {mx},{mtop} {mx+mhalf},326" fill="none" stroke="{C["ink"]}" stroke-width="2" stroke-dasharray="6,4"/>')
    b.append('</g>')

    b.append(f'<line x1="78" y1="326" x2="78" y2="66" stroke="{C["ink"]}" stroke-width="2" marker-end="url(#arr)"/>')
    b.append(f'<line x1="78" y1="326" x2="716" y2="326" stroke="{C["ink"]}" stroke-width="2" marker-end="url(#arr)"/>')
    # Removed rotated ↑ (axis already has upward arrow!)
    b.append(f'<text x="44" y="196" text-anchor="middle" font-size="12" font-weight="700" fill="{C["ink"]}" transform="rotate(-90 44 196)">海拔高度</text>')

    for lx, lbl in [(88, "赤道"), (168, "热带"), (362, "温带"), (606, "寒带"), (684, "极地")]:
        b.append(f'<line x1="{lx}" y1="326" x2="{lx}" y2="332" stroke="{C["ink"]}" stroke-width="1.2"/>')
        b.append(f'<text x="{lx}" y="348" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C["ink"]}">{lbl}</text>')

    # Exact analytical midpoint of each diagonal band (curves linear in t = (x-78)/(xend-78))!
    def curve_y(y0, xend, x):
        if x >= xend:
            return 326.0
        t = (x - 78.0) / (xend - 78.0)
        cy = y0 + (326.0 - y0) * 0.36
        return (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t ** 2 * 326.0

    # curves[0]=B6 top(110,672), [1]=B5 top(148,578), [2]=B4 top(186,488), [3]=B3 top(224,402), [4]=B2 top(262,316), [5]=B1 top(296,224)
    def mid_y(top_idx, bot_idx, x):
        yt = curve_y(curves[top_idx][0], curves[top_idx][1], x)
        yb = 326.0 if bot_idx is None else curve_y(curves[bot_idx][0], curves[bot_idx][1], x)
        return (yt + yb) / 2.0 + 3.8

    labels = [
        (540, 140.0, "终年积雪", C["blue"]),                 # Band 7 (pale blue, above curve 0)
        (512, mid_y(0, 1, 512), "寒冻土壤", "#334155"),       # Band 6 (grey-blue, strictly between 0 and 1)
        (466, mid_y(1, 2, 466), "高山草甸土壤", C["green"]),  # Band 5 (mint, strictly between 1 and 2, clear of 温带山地 x=410)
        (264, mid_y(2, 3, 264), "寒温带土壤", C["green"]),    # Band 4 (lime, strictly between 2 and 3, between 热带 & 温带 mountains)
        (264, mid_y(3, 4, 264), "温带土壤", C["amber"]),      # Band 3 (yellow, strictly between 3 and 4)
        (248, mid_y(4, 5, 248), "亚热带土壤", C["amber"]),    # Band 2 (peach, strictly between 4 and 5/base, clear of 热带山地 x=208)
        (146, mid_y(5, None, 146), "热带土壤", C["red"]),     # Band 1 (pink, strictly below curve 5)
    ]
    for lx, ly, txt, col in labels:
        b.append(f'<text x="{lx}" y="{ly:.1f}" text-anchor="middle" font-size="10.2" font-weight="700" fill="{col}">{txt}</text>')

    b.append(f'<text x="152" y="81" text-anchor="middle" font-size="10" font-weight="700" fill="{C["ink"]}">热带山地（基带→雪线 7 带）</text>')
    b.append(f'<text x="362" y="128" text-anchor="middle" font-size="10" font-weight="700" fill="{C["ink"]}">温带山地（5 带）</text>')
    b.append(f'<text x="618" y="206" text-anchor="middle" font-size="10" font-weight="700" fill="{C["ink"]}">寒带山地（2 带）</text>')

    b.append(f'<text x="380" y="372" text-anchor="middle" font-size="9.8" fill="{C["muted"]}">注：依据教材 P264 图 7.3 绘制；垂直带谱由基带决定且受山体高度与坡向影响，垂直带不能简单视为水平带的立体化。</text>')
    return svg_wrap(w, h, "图 7.3 土壤垂直带和水平带相关性示意图", "\n  ".join(b), "依据教材 P264 图 7.3；纬度愈低、山体愈高，带谱愈完整")


def fig8_7_8_vegetation_zonation():
    """欧亚大陆植物水平地带性更替（P299–300）& 热带安第斯山脉垂直带谱（P301）"""
    w, h = 780, 444
    b = []
    # Left panel (already QA PASS!)
    b.append(f'<rect x="24" y="58" width="404" height="344" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    b.append(f'<text x="226" y="79" text-anchor="middle" font-size="12" font-weight="700" fill="{C["ink"]}">北半球欧亚大陆植物水平地带性分布（P299–300）</text>')

    cols = [
        (36, 118, "大陆西岸（大西洋）", [
            ("苔原", "#e0f2fe"),
            ("北方针叶林", "#bbf7d0"),
            ("针阔混交林", "#a7f3d0"),
            ("温带落叶阔叶林", "#86efac"),
            ("亚热带常绿硬叶林", "#fde68a"),
            ("热带及亚热带荒漠", "#fed7aa"),
            ("热带稀树草原", "#fcd34d"),
            ("热带雨林", "#4ade80"),
        ]),
        (162, 126, "大陆内部（北极↔印度洋）", [
            ("苔原", "#e0f2fe"),
            ("北方针叶林", "#bbf7d0"),
            ("温带草原", "#fef08a"),
            ("温带内陆荒漠", "#fed7aa"),
            ("亚热带荒漠", "#fdba74"),
            ("热带雨林或季雨林", "#4ade80"),
        ]),
        (296, 120, "大陆东岸（太平洋）", [
            ("苔原", "#e0f2fe"),
            ("北方针叶林", "#bbf7d0"),
            ("针阔混交林", "#a7f3d0"),
            ("温带落叶阔叶林", "#86efac"),
            ("亚热带常绿阔叶林", "#34d399"),
            ("热带雨林或季雨林", "#4ade80"),
        ]),
    ]
    for cx, cw, heading, items in cols:
        b.append(f'<text x="{cx+cw/2:.1f}" y="98" text-anchor="middle" font-size="10.2" font-weight="700" fill="{C["blue"]}">{esc(heading)}</text>')
        bh = 224.0 / len(items)
        for j, (name, fill) in enumerate(items):
            yy = 106 + j * bh
            b.append(f'<rect x="{cx}" y="{yy:.1f}" width="{cw}" height="{bh-2:.1f}" rx="4" fill="{fill}" stroke="#64748b" stroke-width="0.7"/>')
            b.append(f'<text x="{cx+cw/2:.1f}" y="{yy+bh/2+3:.1f}" text-anchor="middle" font-size="9.4" font-weight="600" fill="{C["ink"]}">{esc(name)}</text>')

    b.append(f'<rect x="36" y="340" width="380" height="52" rx="6" fill="{C["blue_lt"]}" stroke="{C["blue"]}" stroke-width="0.9"/>')
    b.append(f'<text x="226" y="357" text-anchor="middle" font-size="10" font-weight="700" fill="{C["blue"]}">经向地带性（欧亚大陆自西向东水分减少）</text>')
    b.append(f'<text x="226" y="373" text-anchor="middle" font-size="9.3" fill="{C["ink"]}">东欧→乌拉尔→西/东西伯利亚：夏绿阔叶林→针阔混交林→松林→落叶松林</text>')
    b.append(f'<text x="226" y="387" text-anchor="middle" font-size="8.6" fill="{C["red"]}">勘误：原书 P300 误作“自东向西逐渐减少”，大西洋水汽实为自西向东减少。</text>')

    # Right panel: Pyramid shifted LEFT (cx=554, max half-width=102 -> right edge <=656), altitude column cleanly at x=664..750!
    b.append(f'<rect x="440" y="58" width="316" height="344" rx="8" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    b.append(f'<text x="598" y="79" text-anchor="middle" font-size="12" font-weight="700" fill="{C["ink"]}">热带安第斯山脉完整垂直带谱（P301）</text>')

    belts = [
        ("高山冰雪带", ">4800 m", "#eff6ff", C["blue"]),
        ("高山草甸", "4400~4800 m", "#dcfce7", C["green"]),
        ("亚高山灌丛草甸", "3700~4100 m*", "#bbf7d0", C["green"]),
        ("针叶林", "3100~3700 m", "#86efac", C["green"]),
        ("落叶阔叶林", "2500~3100 m*", "#bef264", C["ink"]),
        ("常绿与落叶阔叶混交林", "1500~2400 m", "#fde68a", C["amber"]),
        ("常绿阔叶林", "600~1500 m", "#6ee7b7", C["ink"]),
        ("热带雨林", "≤600 m", "#34d399", C["ink"]),
    ]
    top_y, total_h = 94, 256
    bh = total_h / len(belts)
    cx = 554
    for j, (name, alt, fill, col) in enumerate(belts):
        y1 = top_y + j * bh
        y2 = y1 + bh
        hw1 = 36 + j * 8.2
        hw2 = 36 + (j + 1) * 8.2
        b.append(f'<polygon points="{cx-hw1:.1f},{y1:.1f} {cx+hw1:.1f},{y1:.1f} {cx+hw2:.1f},{y2:.1f} {cx-hw2:.1f},{y2:.1f}" fill="{fill}" stroke="#475569" stroke-width="0.9"/>')
        ymid = (y1 + y2) / 2
        fsize = 8.4 if len(name) > 8 else 9.3
        b.append(f'<text x="{cx}" y="{ymid+3:.1f}" text-anchor="middle" font-size="{fsize}" font-weight="700" fill="{col}">{esc(name)}</text>')
        # Clean right leader tick & non-overlapping right altitude column (x=668..750)
        b.append(f'<line x1="{cx+(hw1+hw2)/2+2:.1f}" y1="{ymid:.1f}" x2="664" y2="{ymid:.1f}" stroke="#cbd5e1" stroke-width="0.8" stroke-dasharray="2,2"/>')
        b.append(f'<text x="668" y="{ymid+3:.1f}" font-size="8.7" font-weight="600" fill="{C["muted"]}">{esc(alt)}</text>')

    b.append(f'<text x="598" y="368" text-anchor="middle" font-size="9" fill="{C["red"]}">* 教材勘误提示（P301 正文两处海拔断层）：</text>')
    b.append(f'<text x="598" y="382" text-anchor="middle" font-size="8.8" fill="{C["muted"]}">原文 2400~2500m 与 4100~4400m 间存在断档；</text>')
    b.append(f'<text x="598" y="395" text-anchor="middle" font-size="8.8" fill="{C["muted"]}">图 8.8 另标热带雨林→山地林→云雾林(Ceja)→帕拉莫→雪线。</text>')

    b.append(f'<text x="390" y="426" text-anchor="middle" font-size="9.8" fill="{C["muted"]}">注：依据教材 P299–301 图 8.7、图 8.8 与正文绘制；热带山地因基带为热带雨林且高差巨大，垂直带谱最为完整。</text>')
    return svg_wrap(w, h, "图 8.7–8.8 欧亚大陆植物水平地带性与热带安第斯山脉垂直带谱", "\n  ".join(b), "依据教材第八章第四节（P299–301）")


DIAGRAMS = [
    ("fig5_8_floodplain", fig5_8_floodplain),
    ("fig5_9_12_river_terraces", fig5_9_12_river_terraces),
    ("fig5_27_aeolian_transport", fig5_27_aeolian_transport),
    ("fig5_33_34_loess_landforms", fig5_33_34_loess_landforms),
    ("fig5_37_coastal_zones", fig5_37_coastal_zones),
    ("fig5_42_47_cuesta_fault_scarp", fig5_42_47_cuesta_fault_scarp),
    ("fig6_25_groundwater", fig6_25_groundwater),
    ("fig7_3_soil_zonation", fig7_3_soil_zonation),
    ("fig8_7_8_vegetation_zonation", fig8_7_8_vegetation_zonation),
]
