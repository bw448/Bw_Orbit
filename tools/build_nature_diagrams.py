# -*- coding: utf-8 -*-
"""Generate textbook-faithful SVG diagrams for Orbit Physical Geography
and render high-DPI PNG copies for DOCX/PDF handbook embedding.

Usage:
    python3 tools/build_nature_diagrams.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_DIR = os.path.join(ROOT, "assets", "diagrams", "nature")
PNG_DIR = os.path.join(ROOT, ".work", "handbooks", "diagrams")

FONT = '"Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif'

# Apple-inspired clean scientific palette (light background, high contrast)
C = {
    "bg": "#ffffff",
    "panel": "#f8f9fb",
    "ink": "#1d1d1f",
    "muted": "#5c5c63",
    "faint": "#86868b",
    "line": "#d2d2d7",
    "blue": "#0071e3",
    "blue_lt": "#e8f2fc",
    "blue_mid": "#93c5fd",
    "green": "#2f7d5a",
    "green_lt": "#e6f4ed",
    "amber": "#b45309",
    "amber_lt": "#fef3c7",
    "loess": "#f5e6c4",
    "sand": "#fde68a",
    "red": "#c83e32",
    "red_lt": "#fee2e2",
    "purple": "#6d28d9",
    "purple_lt": "#ede9fe",
    "rock": "#e5e7eb",
    "rock_dk": "#9ca3af",
    "clay": "#cbd5e1",
    "water": "#38bdf8",
    "water_lt": "#dbeafe",
}


def esc(s):
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def svg_wrap(w, h, title, body, subtitle=""):
    """Wrap inner SVG elements in a responsive, crisp scientific SVG shell."""
    sub_el = (
        f'<text x="{w/2:.1f}" y="44" text-anchor="middle" font-size="11.5" '
        f'fill="{C["muted"]}">{esc(subtitle)}</text>'
        if subtitle
        else ""
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">
  <defs>
    <style>
      text {{ font-family: {FONT}; }}
    </style>
    <marker id="arr" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.8 5 L 1 8.5 z" fill="{C["ink"]}"/>
    </marker>
    <marker id="arr-blue" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.8 5 L 1 8.5 z" fill="{C["blue"]}"/>
    </marker>
    <marker id="arr-red" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.8 5 L 1 8.5 z" fill="{C["red"]}"/>
    </marker>
    <marker id="arr-green" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.8 5 L 1 8.5 z" fill="{C["green"]}"/>
    </marker>
    <marker id="arr-amber" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.8 5 L 1 8.5 z" fill="{C["amber"]}"/>
    </marker>
    <marker id="arr-purple" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.8 5 L 1 8.5 z" fill="{C["purple"]}"/>
    </marker>
    <pattern id="hatch-clay" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="8" height="8" fill="#e2e8f0"/>
      <line x1="0" y1="0" x2="0" y2="8" stroke="#64748b" stroke-width="1.3" opacity="0.65"/>
    </pattern>
    <pattern id="hatch-rock" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(-35)">
      <rect width="10" height="10" fill="#eceef1"/>
      <line x1="0" y1="0" x2="0" y2="10" stroke="#9ca3af" stroke-width="1.0" opacity="0.55"/>
      <line x1="0" y1="5" x2="10" y2="5" stroke="#cbd5e1" stroke-width="0.6" opacity="0.55"/>
    </pattern>
    <pattern id="dots-sand" width="8" height="8" patternUnits="userSpaceOnUse">
      <rect width="8" height="8" fill="#e0f2fe"/>
      <circle cx="2" cy="2" r="0.85" fill="#0284c7" opacity="0.4"/>
      <circle cx="6" cy="6" r="0.85" fill="#0284c7" opacity="0.4"/>
    </pattern>
    <pattern id="dots-gravel" width="12" height="10" patternUnits="userSpaceOnUse">
      <rect width="12" height="10" fill="#f3f4f6"/>
      <ellipse cx="3.5" cy="4" rx="2.2" ry="1.4" fill="none" stroke="#6b7280" stroke-width="0.85" opacity="0.34"/>
      <circle cx="9.2" cy="7.2" r="1.3" fill="none" stroke="#6b7280" stroke-width="0.85" opacity="0.34"/>
    </pattern>
    <pattern id="dots-loess" width="9" height="9" patternUnits="userSpaceOnUse">
      <rect width="9" height="9" fill="#f8ecd1"/>
      <circle cx="2.5" cy="3" r="0.7" fill="#b45309" opacity="0.45"/>
      <circle cx="7" cy="7" r="0.7" fill="#b45309" opacity="0.45"/>
    </pattern>
    <pattern id="hatch-sed" width="14" height="7" patternUnits="userSpaceOnUse">
      <rect width="14" height="7" fill="#f5efe6"/>
      <line x1="0" y1="3.5" x2="14" y2="3.5" stroke="#a88b6a" stroke-width="0.8"/>
      <line x1="7" y1="0" x2="7" y2="3.5" stroke="#a88b6a" stroke-width="0.7"/>
      <line x1="2" y1="3.5" x2="2" y2="7" stroke="#a88b6a" stroke-width="0.7"/>
    </pattern>
    <pattern id="hatch-ign" width="10" height="10" patternUnits="userSpaceOnUse">
      <rect width="10" height="10" fill="#fde8e8"/>
      <path d="M2 5h4M4 3v4M7 8l2-2M7 6l2 2" stroke="#b91c1c" stroke-width="0.8" opacity="0.55"/>
    </pattern>
    <pattern id="hatch-meta" width="12" height="8" patternUnits="userSpaceOnUse">
      <rect width="12" height="8" fill="#ede9fe"/>
      <path d="M0 4 Q3 1 6 4 T12 4" fill="none" stroke="#6d28d9" stroke-width="0.9" opacity="0.55"/>
    </pattern>
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{C["bg"]}" stroke="{C["line"]}" stroke-width="1"/>
  <text x="{w/2:.1f}" y="26" text-anchor="middle" font-size="14.5" font-weight="700" fill="{C["ink"]}">{esc(title)}</text>
  {sub_el}
  {body}
</svg>
'''


def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import nature_diagrams_a as A
    import nature_diagrams_b as B

    os.makedirs(SVG_DIR, exist_ok=True)
    os.makedirs(PNG_DIR, exist_ok=True)

    try:
        import cairosvg
    except ImportError:
        cairosvg = None

    specs = list(A.DIAGRAMS) + list(B.DIAGRAMS)
    for name, fn in specs:
        svg_text = fn()
        svg_path = os.path.join(SVG_DIR, name + ".svg")
        with open(svg_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(svg_text)
        png_info = ""
        if cairosvg is not None:
            png_path = os.path.join(PNG_DIR, name + ".png")
            cairosvg.svg2png(bytestring=svg_text.encode("utf-8"), write_to=png_path, scale=2.2)
            png_info = f" -> PNG {os.path.getsize(png_path)//1024}KB"
        print(f"built {name}.svg ({len(svg_text)} chars){png_info}")
    print(f"total {len(specs)} diagrams generated.")


if __name__ == "__main__":
    main()
