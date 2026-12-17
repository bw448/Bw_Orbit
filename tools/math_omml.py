# -*- coding: utf-8 -*-
"""TeX math to native Word OMML (<m:oMath>) converter for Orbit handbooks & summaries.

Supports fractions, binomials, square/nth roots, sub/superscripts, primes,
n-ary operators (\\int, \\sum, \\prod with stacked sub/sup limits),
overlines/bars (\\bar, \\overline, \\underline), math accents (\\hat, \\tilde, \\vec, \\dot),
stretchy delimiters (\\left...\\right), native Word matrices
(bmatrix, pmatrix, vmatrix, Vmatrix, Bmatrix, matrix, cases, aligned, array),
\\text/\\mathrm/\\mathbf/\\mathbb, full Greek alphabet, and common math/set/arrow symbols.
"""
import re
from lxml import etree

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_NS = "http://www.w3.org/XML/1998/namespace"

SYMBOLS = {
    # Lowercase Greek
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ",
    "epsilon": "ε", "varepsilon": "ε", "zeta": "ζ", "eta": "η",
    "theta": "θ", "vartheta": "ϑ", "iota": "ι", "kappa": "κ",
    "lambda": "λ", "mu": "μ", "nu": "ν", "xi": "ξ",
    "pi": "π", "varpi": "ϖ", "rho": "ρ", "varrho": "ϱ",
    "sigma": "σ", "varsigma": "ς", "tau": "τ", "upsilon": "υ",
    "phi": "φ", "varphi": "φ", "chi": "χ", "psi": "ψ", "omega": "ω",
    # Uppercase Greek
    "Gamma": "Γ", "Delta": "Δ", "Theta": "Θ", "Lambda": "Λ",
    "Xi": "Ξ", "Pi": "Π", "Sigma": "Σ", "Upsilon": "Υ",
    "Phi": "Φ", "Psi": "Ψ", "Omega": "Ω",
    # Operators & binary symbols
    "cdot": "·", "cdotp": "·", "times": "×", "div": "÷",
    "pm": "±", "mp": "∓", "minus": "−", "ast": "∗", "star": "⋆",
    "circ": "∘", "deg": "°", "degree": "°", "bullet": "•",
    "oplus": "⊕", "otimes": "⊗",
    # Relations
    "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥",
    "ne": "≠", "neq": "≠", "approx": "≈", "sim": "∼",
    "simeq": "≃", "cong": "≅", "equiv": "≡", "propto": "∝",
    "ll": "≪", "gg": "≫", "perp": "⊥", "parallel": "∥", "mid": "∣",
    # Set & logic
    "in": "∈", "notin": "∉", "ni": "∋",
    "subset": "⊂", "subseteq": "⊆", "supset": "⊃", "supseteq": "⊇",
    "cup": "∪", "cap": "∩", "setminus": "∖",
    "emptyset": "∅", "varnothing": "∅",
    "forall": "∀", "exists": "∃", "neg": "¬", "lnot": "¬",
    "land": "∧", "wedge": "∧", "lor": "∨", "vee": "∨",
    "therefore": "∴", "because": "∵",
    # Arrows
    "to": "→", "rightarrow": "→", "longrightarrow": "⟶",
    "leftarrow": "←", "gets": "←", "longleftarrow": "⟵",
    "leftrightarrow": "↔", "longleftrightarrow": "⟷",
    "Rightarrow": "⇒", "implies": "⇒", "Longrightarrow": "⟹",
    "nRightarrow": "⇏", "Leftarrow": "⇐", "Longleftarrow": "⟸",
    "Leftrightarrow": "⇔", "iff": "⇔", "Longleftrightarrow": "⟺",
    "mapsto": "↦", "uparrow": "↑", "downarrow": "↓",
    # Calculus / misc
    "infty": "∞", "partial": "∂", "nabla": "∇", "prime": "′",
    "ell": "ℓ", "hbar": "ℏ", "Re": "ℜ", "Im": "ℑ", "aleph": "ℵ",
    "angle": "∠", "triangle": "△",
    # Dots & spacing
    "dots": "…", "ldots": "…", "cdots": "⋯", "vdots": "⋮", "ddots": "⋱",
    "quad": "\u2001", "qquad": "\u2001\u2001", "enspace": "\u2002", "thinspace": "\u2009",
    # Brackets
    "langle": "⟨", "rangle": "⟩", "lfloor": "⌊", "rfloor": "⌋",
    "lceil": "⌈", "rceil": "⌉", "lbrace": "{", "rbrace": "}",
    "vert": "|", "Vert": "‖", "lvert": "|", "rvert": "|", "lVert": "‖", "rVert": "‖",
    "lbrack": "[", "rbrack": "]",
}

NARY_OPS = {
    "sum": "∑",
    "prod": "∏",
    "int": "∫",
    "iint": "∬",
    "iiint": "∭",
    "oint": "∮",
    "bigcup": "⋃",
    "bigcap": "⋂",
}

UPRIGHT_FUNCS = {
    "max", "min", "grad", "sin", "cos", "tan", "cot", "sec", "csc",
    "arcsin", "arccos", "arctan", "sinh", "cosh", "tanh",
    "log", "ln", "lg", "exp", "lim", "sup", "inf",
    "det", "dim", "ker", "arg", "deg", "Pr", "Cov", "Var", "Corr", "mod",
}

BB_MAP = {
    "R": "ℝ", "N": "ℕ", "Z": "ℤ", "Q": "ℚ", "C": "ℂ",
    "E": "𝔼", "P": "ℙ", "H": "ℍ", "F": "𝔽", "I": "𝕀",
}

IGNORE_CMDS = {
    "displaystyle", "textstyle", "scriptstyle", "scriptscriptstyle",
    "limits", "nolimits", "allowbreak", "cr",
}

SIZE_MODS = {
    "big", "Big", "bigg", "Bigg",
    "bigl", "bigr", "Bigl", "Bigr",
    "biggl", "biggr", "Biggl", "Biggr",
    "bigm", "Bigm", "biggm", "Biggm",
}

GREEK_LOWER = set("αβγδεζηθϑικλμνξπϖρϱσςτυφχψω")
MATH_GLYPHS = set(SYMBOLS.values()) | set(NARY_OPS.values()) | set(BB_MAP.values()) | set("′−")

# Track any unrecognized command during strict testing
UNKNOWN_CMDS = []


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


def _m_run(text, size_pt=10.0, style="i", normal=False, bold=False, color=None, cjk_font="宋体"):
    """Emit an <m:r> math run.
    style: 'i' (default math italic), 'p' (plain upright math), 'b' (bold upright), 'bi' (bold italic)
    normal: True for plain text runs (<m:nor/>) such as CJK or \\text{...}.
    """
    r = _m("r")
    if normal:
        mrPr = _m("rPr")
        mrPr.append(_m("nor"))
        if bold:
            mrPr.append(_m("sty", val="b"))
        r.append(mrPr)
    elif bold or style != "i":
        mrPr = _m("rPr")
        sty_val = "b" if (bold and style != "bi") else ("bi" if bold else style)
        mrPr.append(_m("sty", val=sty_val))
        r.append(mrPr)
    wrPr = _w("rPr")
    rFonts = _w("rFonts", ascii="Cambria Math", hAnsi="Cambria Math", eastAsia=cjk_font)
    wrPr.append(rFonts)
    if bold:
        wrPr.append(_w("b"))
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


def _find_matching_end(src, start_idx, env):
    begin_tag = "\\begin{" + env + "}"
    end_tag = "\\end{" + env + "}"
    depth = 1
    pos = start_idx
    while pos < len(src) and depth > 0:
        nb = src.find(begin_tag, pos)
        ne = src.find(end_tag, pos)
        if ne < 0:
            return -1
        if nb >= 0 and nb < ne:
            depth += 1
            pos = nb + len(begin_tag)
        else:
            depth -= 1
            if depth == 0:
                return ne
            pos = ne + len(end_tag)
    return -1


def _split_top_level(s, mode):
    parts = []
    depth = 0
    env_depth = 0
    last = 0
    i = 0
    n = len(s)
    while i < n:
        if s[i] == "\\":
            if s[i:i + 6] == "\\begin":
                env_depth += 1
                i += 6
                continue
            if s[i:i + 4] == "\\end":
                if env_depth > 0:
                    env_depth -= 1
                i += 4
                continue
            if depth == 0 and env_depth == 0 and mode == "row" and i + 1 < n and s[i + 1] == "\\":
                parts.append(s[last:i])
                i += 2
                m = re.match(r"\s*\[[^\]]*\]", s[i:])
                if m:
                    i += len(m.group(0))
                last = i
                continue
            i += 2
            continue
        if s[i] == "{":
            depth += 1
        elif s[i] == "}" and depth > 0:
            depth -= 1
        elif depth == 0 and env_depth == 0 and mode == "col" and s[i] == "&":
            parts.append(s[last:i])
            last = i + 1
        i += 1
    parts.append(s[last:])
    return parts


MAX_DEPTH = 48


class _Parser:
    def __init__(self, src, depth=0):
        self.s = src
        self.i = 0
        self.n = len(src)
        self.depth = depth

    def _skip_ws(self):
        while self.i < self.n and self.s[self.i] in " \t\r\n":
            self.i += 1

    def _read_braced_raw(self):
        self._skip_ws()
        if self.i >= self.n or self.s[self.i] != "{":
            return ""
        self.i += 1
        depth = 1
        start = self.i
        while self.i < self.n and depth > 0:
            if self.s[self.i] == "\\" and self.i + 1 < self.n:
                self.i += 2
                continue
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

    def _read_optional_bracket(self):
        self._skip_ws()
        if self.i >= self.n or self.s[self.i] != "[":
            return None
        self.i += 1
        depth = 1
        start = self.i
        while self.i < self.n and depth > 0:
            if self.s[self.i] == "[":
                depth += 1
            elif self.s[self.i] == "]":
                depth -= 1
                if depth == 0:
                    out = self.s[start:self.i]
                    self.i += 1
                    return out
            self.i += 1
        return self.s[start:]

    def _read_delim(self):
        self._skip_ws()
        if self.i >= self.n:
            return ""
        ch = self.s[self.i]
        if ch == "\\":
            self.i += 1
            if self.i < self.n and self.s[self.i] in "{}|":
                sym = self.s[self.i]
                self.i += 1
                return "‖" if sym == "|" else sym
            m = re.match(r"[A-Za-z]+", self.s[self.i:])
            cmd = m.group(0) if m else ""
            self.i += len(cmd)
            sym = SYMBOLS.get(cmd, "")
            if sym:
                return sym[:1]
            return cmd if len(cmd) == 1 else ""
        self.i += 1
        return "" if ch == "." else ch

    def parse_seq(self, stop_token=None):
        if self.depth >= MAX_DEPTH:
            rest = self.s[self.i:]
            self.i = self.n
            return ("seq", [("text", rest, "p", True, False)] if rest else [])
        items = []
        while self.i < self.n:
            if (stop_token == "\\right"
                    and self.s[self.i:self.i + 6] == "\\right"
                    and not (self.i + 6 < self.n and self.s[self.i + 6].isalpha())):
                break
            ch = self.s[self.i]
            if stop_token and len(stop_token) == 1 and ch == stop_token:
                self.i += 1
                break
            if ch in " \t\r\n":
                self.i += 1
                continue
            node = self.parse_atom()
            if node is None:
                continue
            sub_node = None
            sup_node = None
            lim_loc = "subSup"
            while self.i < self.n:
                self._skip_ws()
                if self.s[self.i:self.i + 7] == "\\limits" and not (self.i + 7 < self.n and self.s[self.i + 7].isalpha()):
                    self.i += 7
                    lim_loc = "undOvr"
                    continue
                if self.s[self.i:self.i + 9] == "\\nolimits" and not (self.i + 9 < self.n and self.s[self.i + 9].isalpha()):
                    self.i += 9
                    lim_loc = "subSup"
                    continue
                if self.i < self.n and self.s[self.i] == "_" and sub_node is None:
                    self.i += 1
                    sub_node = self.parse_group_or_single()
                elif self.i < self.n and self.s[self.i] == "^" and sup_node is None:
                    self.i += 1
                    sup_node = self.parse_group_or_single()
                else:
                    break
            if node[0] == "nary" and (sub_node is not None or sup_node is not None):
                node = ("nary_lim", node[1], sub_node, sup_node, lim_loc)
            elif sub_node is not None and sup_node is not None:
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
            if self.depth >= MAX_DEPTH:
                return ("text", self._read_braced_raw(), "p", True, False)
            self.i += 1
            self.depth += 1
            try:
                return self.parse_seq(stop_token="}")
            finally:
                self.depth -= 1
        atom = self.parse_atom()
        return atom if atom is not None else ("text", "", "p", False, False)

    def parse_atom(self):
        self._skip_ws()
        if self.i >= self.n:
            return None
        ch = self.s[self.i]
        if ch == "{":
            if self.s[self.i:self.i + 3] == "{,}":
                self.i += 3
                return ("text", ",", "p", False, False)
            if self.depth >= MAX_DEPTH:
                return ("text", self._read_braced_raw(), "p", True, False)
            self.i += 1
            self.depth += 1
            try:
                return self.parse_seq(stop_token="}")
            finally:
                self.depth -= 1
        if ch == "\\":
            self.i += 1
            if self.i >= self.n:
                return None
            nx = self.s[self.i]
            if nx == "\\":
                self.i += 1
                return ("text", " ", "p", False, False)
            if nx in " ,;:!|{}%_$&#":
                self.i += 1
                if nx == "!":
                    return None
                if nx in " ,;:":
                    return ("text", "\u2009", "p", False, False)
                if nx == "|":
                    return ("text", "‖", "p", False, False)
                return ("text", nx, "p", False, False)
            m = re.match(r"[A-Za-z]+", self.s[self.i:])
            cmd = m.group(0) if m else ""
            self.i += len(cmd)
            if not cmd or cmd in IGNORE_CMDS:
                return None
            if cmd in ("phantom", "hspace", "vspace"):
                self._read_braced_raw()
                return ("text", "\u2009", "p", False, False)
            if cmd in SIZE_MODS:
                d = self._read_delim()
                return ("text", d, "p", False, False) if d else None
            if cmd == "left":
                beg = self._read_delim()
                self.depth += 1
                try:
                    body = self.parse_seq(stop_token="\\right")
                finally:
                    self.depth -= 1
                end = ""
                if (self.s[self.i:self.i + 6] == "\\right"
                        and not (self.i + 6 < self.n and self.s[self.i + 6].isalpha())):
                    self.i += 6
                    end = self._read_delim()
                return ("delim", beg, end, body)
            if cmd == "begin":
                env = self._read_braced_raw()
                end_idx = _find_matching_end(self.s, self.i, env)
                if end_idx >= 0:
                    inner = self.s[self.i:end_idx]
                    self.i = end_idx + len("\\end{" + env + "}")
                    if env == "array":
                        ap = _Parser(inner, self.depth + 1)
                        ap._skip_ws()
                        if ap.i < ap.n and ap.s[ap.i] == "{":
                            ap._read_braced_raw()
                            inner = ap.s[ap.i:]
                    if env in ("bmatrix", "pmatrix", "vmatrix", "Vmatrix", "Bmatrix",
                               "matrix", "smallmatrix", "cases", "array",
                               "aligned", "align", "align*", "gather", "gather*"):
                        raw_rows = [r.strip() for r in _split_top_level(inner.strip(), "row") if r.strip()]
                        parsed_rows = []
                        cols = 1
                        for rr in raw_rows:
                            cells = [_Parser(c.strip(), self.depth + 1).parse_seq() for c in _split_top_level(rr, "col")]
                            if len(cells) > cols:
                                cols = len(cells)
                            parsed_rows.append(cells)
                        delim_map = {
                            "bmatrix": ("[", "]"),
                            "pmatrix": ("(", ")"),
                            "vmatrix": ("|", "|"),
                            "Vmatrix": ("‖", "‖"),
                            "Bmatrix": ("{", "}"),
                            "cases": ("{", ""),
                        }
                        beg, end = delim_map.get(env, ("", ""))
                        jc = "left" if env in ("cases", "aligned", "align", "align*") else "center"
                        return ("matrix", beg, end, min(cols, 64), jc, parsed_rows)
                    return _Parser(inner, self.depth + 1).parse_seq()
                return None
            if cmd in ("frac", "dfrac", "tfrac"):
                num = self.parse_group_or_single()
                den = self.parse_group_or_single()
                return ("frac", num, den, True)
            if cmd in ("binom", "dbinom", "tbinom"):
                num = self.parse_group_or_single()
                den = self.parse_group_or_single()
                return ("delim", "(", ")", ("frac", num, den, False))
            if cmd == "sqrt":
                deg = self._read_optional_bracket()
                body = self.parse_group_or_single()
                deg_node = _Parser(deg).parse_seq() if deg else None
                return ("sqrt", deg_node, body)
            if cmd in ("bar", "overline"):
                return ("bar", "top", self.parse_group_or_single())
            if cmd == "underline":
                return ("bar", "bot", self.parse_group_or_single())
            if cmd in ("hat", "widehat"):
                return ("acc", "\u0302", self.parse_group_or_single())
            if cmd in ("tilde", "widetilde"):
                return ("acc", "\u0303", self.parse_group_or_single())
            if cmd == "vec":
                return ("acc", "\u20d7", self.parse_group_or_single())
            if cmd == "dot":
                return ("acc", "\u0307", self.parse_group_or_single())
            if cmd == "ddot":
                return ("acc", "\u0308", self.parse_group_or_single())
            if cmd in ("text", "textrm", "mbox"):
                raw = re.sub(r"\\([%_$&#{}])", r"\1", self._read_braced_raw())
                return ("text", raw, "p", True, False)
            if cmd in ("mathrm", "rm", "operatorname"):
                raw = re.sub(r"\\([%_$&#{}])", r"\1", self._read_braced_raw())
                return ("text", raw, "p", False, False)
            if cmd in ("mathbf", "bf", "boldsymbol", "bm"):
                raw = self._read_braced_raw()
                is_bi = cmd in ("boldsymbol", "bm")
                if any(ch in raw for ch in "\\_^'{"):
                    return ("bold_wrap", _Parser(raw, self.depth + 1).parse_seq(), is_bi)
                return ("text", raw, "bi" if is_bi else "b", False, True)
            if cmd == "mathit":
                raw = self._read_braced_raw()
                if any(ch in raw for ch in "\\_^'{"):
                    return _Parser(raw, self.depth + 1).parse_seq()
                return ("text", raw, "i", False, False)
            if cmd == "mathbb":
                raw = self._read_braced_raw()
                mapped = "".join(BB_MAP.get(c, c) for c in raw)
                return ("text", mapped, "p", False, False)
            if cmd in ("mathcal", "mathscr"):
                raw = self._read_braced_raw()
                if any(ch in raw for ch in "\\_^'{"):
                    return _Parser(raw, self.depth + 1).parse_seq()
                return ("text", raw, "i", False, False)
            if cmd in NARY_OPS:
                return ("nary", NARY_OPS[cmd])
            if cmd in SYMBOLS:
                sym = SYMBOLS[cmd]
                sty = "i" if sym in GREEK_LOWER else "p"
                return ("text", sym, sty, False, False)
            if cmd == "bmod":
                return ("text", " mod ", "p", False, False)
            if cmd == "pmod":
                arg = self.parse_group_or_single()
                return ("seq", [("text", "\u2002(mod ", "p", False, False), arg, ("text", ")", "p", False, False)])
            if cmd in UPRIGHT_FUNCS:
                return ("text", cmd, "p", False, False)
            UNKNOWN_CMDS.append(cmd)
            return ("text", cmd, "p", True, False)

        self.i += 1
        if ch == "-":
            return ("text", "−", "p", False, False)
        if ch == "'":
            return ("text", "′", "p", False, False)
        if ch == "~":
            return ("text", "∼", "p", False, False)
        if ch.isalpha() and ord(ch) < 128:
            return ("text", ch, "i", False, False)
        if ch in GREEK_LOWER:
            return ("text", ch, "i", False, False)
        if ord(ch) > 127 and ch not in MATH_GLYPHS:
            return ("text", ch, "p", True, False)
        return ("text", ch, "p", False, False)


def _emit_omml(node, parent, size_pt=10.0, color=None, bold_override=False, bold_italic=False, cjk_font="宋体"):
    kind = node[0]
    if kind == "seq":
        items = node[1]
        idx = 0
        while idx < len(items):
            child = items[idx]
            if child[0] == "nary_lim":
                # Consume only one additive term so (sum X_i) - n*mu keeps -n*mu outside the sum
                _, sym, sub_n, sup_n, lim_loc = child
                e_items = []
                j = idx + 1
                pdepth = 0
                while j < len(items):
                    nxt = items[j]
                    if nxt[0] == "text":
                        ch_t = nxt[1]
                        if ch_t in ("(", "["):
                            pdepth += 1
                        elif ch_t in (")", "]"):
                            if pdepth == 0:
                                break
                            pdepth -= 1
                        elif pdepth == 0 and ch_t in ("=", "<", ">", "≤", "≥", "≠", "≈", "∼", "→", "⇒", "⇔", ",", "，", ";", "；", "。", "、"):
                            break
                        elif pdepth == 0 and e_items and ch_t in ("+", "−", "±", "∓"):
                            break
                    e_items.append(nxt)
                    j += 1
                nary = _m("nary")
                naryPr = _m("naryPr")
                naryPr.append(_m("chr", val=sym))
                naryPr.append(_m("limLoc", val=lim_loc))
                naryPr.append(_m("grow", val="0"))
                if sub_n is None:
                    naryPr.append(_m("subHide", val="1"))
                if sup_n is None:
                    naryPr.append(_m("supHide", val="1"))
                nary.append(naryPr)
                sub_el = _m("sub")
                if sub_n is not None:
                    _emit_omml(sub_n, sub_el, size_pt=size_pt, color=color, bold_override=bold_override, bold_italic=bold_italic, cjk_font=cjk_font)
                nary.append(sub_el)
                sup_el = _m("sup")
                if sup_n is not None:
                    _emit_omml(sup_n, sup_el, size_pt=size_pt, color=color, bold_override=bold_override, bold_italic=bold_italic, cjk_font=cjk_font)
                nary.append(sup_el)
                e_el = _m("e")
                if e_items:
                    _emit_omml(("seq", e_items), e_el, size_pt=size_pt, color=color, bold_override=bold_override, bold_italic=bold_italic, cjk_font=cjk_font)
                    idx = j
                else:
                    e_el.append(_m_run("\u200b", size_pt=size_pt, style="p", color=color, cjk_font=cjk_font))
                    idx += 1
                nary.append(e_el)
                parent.append(nary)
                continue
            _emit_omml(child, parent, size_pt=size_pt, color=color, bold_override=bold_override, bold_italic=bold_italic, cjk_font=cjk_font)
            idx += 1
    elif kind == "nary":
        parent.append(_m_run(node[1], size_pt=size_pt, style="p", bold=bold_override, color=color, cjk_font=cjk_font))
    elif kind == "nary_lim":
        _emit_omml(("seq", [node]), parent, size_pt=size_pt, color=color, bold_override=bold_override, bold_italic=bold_italic, cjk_font=cjk_font)
    elif kind == "bold_wrap":
        is_bi = node[2] if len(node) > 2 else False
        _emit_omml(node[1], parent, size_pt=size_pt, color=color, bold_override=True, bold_italic=is_bi, cjk_font=cjk_font)
    elif kind == "text":
        _, txt, sty, normal, bold = node
        if txt:
            is_bold = bold or bold_override
            if is_bold:
                out_sty = "bi" if (bold_italic and sty == "i") else ("bi" if sty == "bi" else "b")
            else:
                out_sty = sty
            parent.append(_m_run(txt, size_pt=size_pt, style=out_sty, normal=normal, bold=is_bold, color=color, cjk_font=cjk_font))
    elif kind == "frac":
        _, num_n, den_n, has_bar = node
        f = _m("f")
        fPr = _m("fPr")
        fPr.append(_m("type", val="bar" if has_bar else "noBar"))
        f.append(fPr)
        num = _m("num")
        _emit_omml(num_n, num, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        den = _m("den")
        _emit_omml(den_n, den, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        f.append(num)
        f.append(den)
        parent.append(f)
    elif kind == "sqrt":
        _, deg_n, body_n = node
        rad = _m("rad")
        radPr = _m("radPr")
        if deg_n is None:
            radPr.append(_m("degHide", val="1"))
        rad.append(radPr)
        deg = _m("deg")
        if deg_n is not None:
            _emit_omml(deg_n, deg, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        rad.append(deg)
        e = _m("e")
        _emit_omml(body_n, e, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        rad.append(e)
        parent.append(rad)
    elif kind == "bar":
        _, pos, body_n = node
        bar = _m("bar")
        barPr = _m("barPr")
        barPr.append(_m("pos", val=pos))
        bar.append(barPr)
        e = _m("e")
        _emit_omml(body_n, e, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        bar.append(e)
        parent.append(bar)
    elif kind == "acc":
        _, chr_val, body_n = node
        acc = _m("acc")
        accPr = _m("accPr")
        accPr.append(_m("chr", val=chr_val))
        acc.append(accPr)
        e = _m("e")
        _emit_omml(body_n, e, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        acc.append(e)
        parent.append(acc)
    elif kind == "delim":
        _, beg, end, body_n = node
        d = _m("d")
        dPr = _m("dPr")
        dPr.append(_m("begChr", val=beg))
        dPr.append(_m("endChr", val=end))
        dPr.append(_m("grow", val="1"))
        d.append(dPr)
        e = _m("e")
        _emit_omml(body_n, e, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        d.append(e)
        parent.append(d)
    elif kind == "matrix":
        _, beg, end, cols, jc, rows = node
        if not rows:
            return
        cols = max(1, min(cols, 64))
        mat = _m("m")
        mPr = _m("mPr")
        mcs = _m("mcs")
        mc = _m("mc")
        mcPr = _m("mcPr")
        mcPr.append(_m("count", val=str(cols)))
        mcPr.append(_m("mcJc", val=jc))
        mc.append(mcPr)
        mcs.append(mc)
        mPr.append(mcs)
        mat.append(mPr)
        for row in rows:
            mr = _m("mr")
            for ci in range(cols):
                cell_el = _m("e")
                if ci < len(row) and row[ci][1]:
                    _emit_omml(row[ci], cell_el, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
                else:
                    cell_el.append(_m_run("\u200b", size_pt=size_pt, style="p", color=color, cjk_font=cjk_font))
                mr.append(cell_el)
            mat.append(mr)
        if beg or end:
            d = _m("d")
            dPr = _m("dPr")
            dPr.append(_m("begChr", val=beg))
            dPr.append(_m("endChr", val=end))
            dPr.append(_m("grow", val="1"))
            d.append(dPr)
            e = _m("e")
            e.append(mat)
            d.append(e)
            parent.append(d)
        else:
            parent.append(mat)
    elif kind == "sup":
        s = _m("sSup")
        e = _m("e")
        _emit_omml(node[1], e, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        sup = _m("sup")
        _emit_omml(node[2], sup, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        s.append(e)
        s.append(sup)
        parent.append(s)
    elif kind == "sub":
        s = _m("sSub")
        e = _m("e")
        _emit_omml(node[1], e, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        sub = _m("sub")
        _emit_omml(node[2], sub, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        s.append(e)
        s.append(sub)
        parent.append(s)
    elif kind == "subsup":
        s = _m("sSubSup")
        e = _m("e")
        _emit_omml(node[1], e, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        sub = _m("sub")
        _emit_omml(node[2], sub, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        sup = _m("sup")
        _emit_omml(node[3], sup, size_pt=size_pt, color=color, bold_override=bold_override, cjk_font=cjk_font)
        s.append(e)
        s.append(sub)
        s.append(sup)
        parent.append(s)


def tex_to_omml(tex, size_pt=10.0, color=None, cjk_font="宋体"):
    """Build an <m:oMath> lxml element from TeX math."""
    ast = _Parser(tex.strip()).parse_seq()
    omath = _m("oMath")
    _emit_omml(ast, omath, size_pt=size_pt, color=color, cjk_font=cjk_font)
    return omath


def append_math(paragraph, tex, size_pt=10.0, color=None, cjk_font="宋体"):
    """Append an inline <m:oMath> equation into a python-docx Paragraph."""
    paragraph._p.append(tex_to_omml(tex, size_pt=size_pt, color=color, cjk_font=cjk_font))


def split_math_segments(text):
    """Split text into [(is_math, segment), ...] for inline $...$ and $$...$$ spans."""
    if not text or "$" not in text:
        return [(False, text or "")]
    parts = re.split(r"((?<!\\)\$\$[\s\S]+?(?<!\\)\$\$|(?<!\\)\$(?:\\.|[^$\\\n])+?(?<!\\)\$)", str(text))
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
    samples = (
        r"N_{\min} = \frac{(n + 1)(n + 2)}{2}",
        r"T = e^{-(\alpha + \gamma)x}",
        r"e = \frac{c}{a} = \sqrt{1 - \frac{b^2}{a^2}}",
        r"G_x = \begin{bmatrix} 1 & 0 \\ 0 & -1 \end{bmatrix}, \quad G_y = \begin{bmatrix} 0 & 1 \\ -1 & 0 \end{bmatrix}",
        r"\frac{41}{9} \approx 4.6 \rightarrow 5",
        r"\begin{bmatrix} 2 & 10 \\ 2 & 10 \end{bmatrix} \Rightarrow G_x = 2 - 10 = -8,\ G_y = 10 - 2 = 8 \Rightarrow |G_x| + |G_y| = 16",
        r"\bar{X} \pm t_{\alpha/2}(n-1) \cdot \frac{S}{\sqrt{n}}",
        r"\hat{\theta} = \frac{\bar{X}}{\bar{X} - c}",
        r"f_X(x) = \int_{0}^{1-x} 2\,dy = 2(1-x)",
        r"A = \frac{1}{2}\left|\sum_{i=1}^{n}(y_i + y_{i+1})(x_{i+1} - x_i)\right|",
    )
    UNKNOWN_CMDS.clear()
    for sample in samples:
        el = tex_to_omml(sample)
        print("OK:", sample[:48], "xml_len=", len(etree.tostring(el)))
    assert not UNKNOWN_CMDS, f"Unknown commands: {UNKNOWN_CMDS}"
    print("ALL SAMPLES PASSED (0 unknown commands)")
