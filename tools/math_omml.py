# -*- coding: utf-8 -*-
"""Lightweight TeX-subset to Word OMML (m:oMath) converter for Orbit handbooks & summaries.

Supports the exact math subset used in Orbit remote sensing content:
  \\frac{num}{den}, \\sqrt{body}, ^{sup}, _{sub}, \\text{...}, \\mathbf{...},
  and common Greek/math symbols (\\lambda, \\sigma, \\Sigma, \\alpha, \\gamma,
  \\varepsilon, \\pi, \\mu, \\nabla, \\cdot, \\times, \\approx, \\to, \\le, \\ge, \\pm).
"""
import re
from lxml import etree

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_NS = "http://www.w3.org/XML/1998/namespace"

SYMBOLS = {
    "lambda": "λ",
    "sigma": "σ",
    "Sigma": "Σ",
    "alpha": "α",
    "gamma": "γ",
    "varepsilon": "ε",
    "epsilon": "ε",
    "pi": "π",
    "mu": "μ",
    "nabla": "∇",
    "Delta": "Δ",
    "delta": "δ",
    "theta": "θ",
    "varphi": "φ",
    "phi": "φ",
    "rho": "ρ",
    "tau": "τ",
    "circ": "°",
    "cdot": "·",
    "times": "×",
    "approx": "≈",
    "to": "→",
    "le": "≤",
    "ge": "≥",
    "pm": "±",
    "div": "÷",
    "minus": "−",
    "infty": "∞",
}

UPRIGHT_FUNCS = {"max", "min", "grad", "sin", "cos", "tan", "log", "ln", "exp"}


def _m(tag, **attrib):
    el = etree.Element("{%s}%s" % (M_NS, tag))
    for k, v in attrib.items():
        el.set("{%s}%s" % (M_NS, k), str(v))
    return el


def _w(tag, **attrib):
    el = etree.Element("{%s}%s" % (W_NS, tag))
    for k, v in attrib.items():
        el.set("{%s}%s" % (W_NS, k), str(v))
    return el


def _m_run(text, size_pt=10.0, normal=False, bold=False, color=None):
    r = _m("r")
    if normal or bold:
        mrPr = _m("rPr")
        if normal:
            mrPr.append(_m("nor"))
        if bold and normal:
            mrPr.append(_m("sty", val="b"))
        elif bold:
            mrPr.append(_m("sty", val="bi"))
        r.append(mrPr)
    wrPr = _w("rPr")
    rFonts = _w("rFonts", ascii="Cambria Math", hAnsi="Cambria Math", eastAsia="微软雅黑")
    wrPr.append(rFonts)
    sz_val = str(int(round(size_pt * 2)))
    wrPr.append(_w("sz", val=sz_val))
    wrPr.append(_w("szCs", val=sz_val))
    if color:
        wrPr.append(_w("color", val=str(color).lstrip("#")))
    r.append(wrPr)
    t = _m("t")
    t.set("{%s}space" % XML_NS, "preserve")
    t.text = text
    r.append(t)
    return r


# ---------- Recursive descent parser ----------
# AST nodes:
#   ("seq", [nodes])
#   ("text", str, normal:bool, bold:bool)
#   ("frac", num_node, den_node)
#   ("sqrt", body_node)
#   ("sup", base_node, sup_node)
#   ("sub", base_node, sub_node)
#   ("subsup", base_node, sub_node, sup_node)

class _Parser:
    def __init__(self, src):
        self.s = src
        self.i = 0
        self.n = len(src)

    def _skip_ws(self):
        while self.i < self.n and self.s[self.i] in " \t\r\n":
            self.i += 1

    def parse_seq(self, stop_char=None):
        items = []
        while self.i < self.n:
            ch = self.s[self.i]
            if stop_char and ch == stop_char:
                self.i += 1
                break
            if ch in " \t\r\n":
                self.i += 1
                continue
            node = self.parse_atom()
            # Check for _ and ^ modifiers (in either order)
            sub_node = None
            sup_node = None
            while self.i < self.n:
                if self.s[self.i] == "_" and sub_node is None:
                    self.i += 1
                    sub_node = self.parse_group_or_single()
                elif self.s[self.i] == "^" and sup_node is None:
                    self.i += 1
                    sup_node = self.parse_group_or_single()
                else:
                    break
            if sub_node is not None and sup_node is not None:
                node = ("subsup", node, sub_node, sup_node)
            elif sub_node is not None:
                node = ("sub", node, sub_node)
            elif sup_node is not None:
                node = ("sup", node, sup_node)
            items.append(node)
        return ("seq", items)

    def parse_group_or_single(self):
        self._skip_ws()
        if self.i < self.n and self.s[self.i] == "{":
            self.i += 1
            return self.parse_seq(stop_char="}")
        return self.parse_atom()

    def _read_braced_raw(self):
        self._skip_ws()
        if self.i >= self.n or self.s[self.i] != "{":
            return ""
        self.i += 1
        depth = 1
        start = self.i
        while self.i < self.n and depth > 0:
            if self.s[self.i] == "{":
                depth += 1
            elif self.s[self.i] == "}":
                depth -= 1
                if depth == 0:
                    out = self.s[start:self.i]
                    self.i += 1
                    return out
            self.i += 1
        return self.s[start:]

    def parse_atom(self):
        self._skip_ws()
        if self.i >= self.n:
            return ("text", "", False, False)
        ch = self.s[self.i]
        if ch == "{":
            self.i += 1
            return self.parse_seq(stop_char="}")
        if ch == "\\":
            self.i += 1
            if self.i < self.n and self.s[self.i] in " ,;:!|{}":
                sym = self.s[self.i]
                self.i += 1
                if sym in " ,;:":
                    return ("text", "\u2009", True, False)
                return ("text", sym, True, False)
            m = re.match(r"[A-Za-z]+", self.s[self.i:])
            cmd = m.group(0) if m else ""
            self.i += len(cmd)
            if cmd == "frac":
                num = self.parse_group_or_single()
                den = self.parse_group_or_single()
                return ("frac", num, den)
            if cmd == "sqrt":
                body = self.parse_group_or_single()
                return ("sqrt", body)
            if cmd in ("text", "mathrm", "rm"):
                raw = self._read_braced_raw()
                return ("text", raw, True, False)
            if cmd in ("mathbf", "bf"):
                raw = self._read_braced_raw()
                return ("text", raw, True, True)
            if cmd in SYMBOLS:
                return ("text", SYMBOLS[cmd], False, False)
            if cmd in UPRIGHT_FUNCS:
                return ("text", cmd, True, False)
            return ("text", cmd, True, False)
        # Normal character(s): read single char so x^2 attaches only to x,
        # except contiguous digits or ASCII operators with spaces
        self.i += 1
        if ch == "-":
            return ("text", "−", False, False)
        if ch in "+=<>≈≠≤≥":
            return ("text", " " + ch + " ", False, False)
        # CJK characters must be marked normal so Cambria Math doesn't italicize or drop them
        if ord(ch) > 127 and ch not in "λσαγεπμ∇Δθ·×≈→≤≥÷−±":
            return ("text", ch, True, False)
        return ("text", ch, False, False)


def _emit_omml(node, parent, size_pt=10.0, color=None):
    kind = node[0]
    if kind == "seq":
        for child in node[1]:
            _emit_omml(child, parent, size_pt=size_pt, color=color)
    elif kind == "text":
        _, txt, normal, bold = node
        if txt:
            parent.append(_m_run(txt, size_pt=size_pt, normal=normal, bold=bold, color=color))
    elif kind == "frac":
        f = _m("f")
        fPr = _m("fPr")
        fPr.append(_m("type", val="bar"))
        f.append(fPr)
        num = _m("num")
        _emit_omml(node[1], num, size_pt=size_pt, color=color)
        den = _m("den")
        _emit_omml(node[2], den, size_pt=size_pt, color=color)
        f.append(num)
        f.append(den)
        parent.append(f)
    elif kind == "sqrt":
        rad = _m("rad")
        radPr = _m("radPr")
        radPr.append(_m("degHide", val="1"))
        rad.append(radPr)
        rad.append(_m("deg"))
        e = _m("e")
        _emit_omml(node[1], e, size_pt=size_pt, color=color)
        rad.append(e)
        parent.append(rad)
    elif kind == "sup":
        s = _m("sSup")
        e = _m("e")
        _emit_omml(node[1], e, size_pt=size_pt, color=color)
        sup = _m("sup")
        _emit_omml(node[2], sup, size_pt=size_pt, color=color)
        s.append(e)
        s.append(sup)
        parent.append(s)
    elif kind == "sub":
        s = _m("sSub")
        e = _m("e")
        _emit_omml(node[1], e, size_pt=size_pt, color=color)
        sub = _m("sub")
        _emit_omml(node[2], sub, size_pt=size_pt, color=color)
        s.append(e)
        s.append(sub)
        parent.append(s)
    elif kind == "subsup":
        s = _m("sSubSup")
        e = _m("e")
        _emit_omml(node[1], e, size_pt=size_pt, color=color)
        sub = _m("sub")
        _emit_omml(node[2], sub, size_pt=size_pt, color=color)
        sup = _m("sup")
        _emit_omml(node[3], sup, size_pt=size_pt, color=color)
        s.append(e)
        s.append(sub)
        s.append(sup)
        parent.append(s)


def tex_to_omml(tex, size_pt=10.0, color=None):
    """Build an <m:oMath> lxml element from our TeX math subset."""
    ast = _Parser(tex.strip()).parse_seq()
    omath = _m("oMath")
    _emit_omml(ast, omath, size_pt=size_pt, color=color)
    return omath


def append_math(paragraph, tex, size_pt=10.0, color=None):
    """Append an inline <m:oMath> equation into a python-docx Paragraph."""
    paragraph._p.append(tex_to_omml(tex, size_pt=size_pt, color=color))


def split_math_segments(text):
    """Split text into [(is_math, segment), ...] for inline $...$ spans."""
    if not text or "$" not in text:
        return [(False, text or "")]
    parts = re.split(r"(\$\$[^$]+?\$\$|\$[^$\n]+?\$)", str(text))
    out = []
    for part in parts:
        if not part:
            continue
        if part.startswith("$$") and part.endswith("$$") and len(part) > 4:
            out.append((True, part[2:-2]))
        elif part.startswith("$") and part.endswith("$") and len(part) > 2:
            out.append((True, part[1:-1]))
        else:
            out.append((False, part))
    return out


if __name__ == "__main__":
    for sample in (
        r"N_{\min} = \frac{(n + 1)(n + 2)}{2}",
        r"T = e^{-(\alpha + \gamma)x}",
        r"e = \frac{c}{a} = \sqrt{1 - \frac{b^2}{a^2}}",
        r"T = \frac{2\pi a^{3/2}}{(GM)^{1/2}}",
        r"|\nabla f| \approx |f(i, j) - f(i+1, j+1)| + |f(i+1, j) - f(i, j+1)|",
        r"\text{NDVI} = \frac{\text{近红外} - \text{红}}{\text{近红外} + \text{红}}",
    ):
        el = tex_to_omml(sample)
        print("OK:", sample[:40], "len=", len(etree.tostring(el)))
