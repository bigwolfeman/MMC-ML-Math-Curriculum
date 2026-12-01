"""Canonical UTF-8 rendering for symbolic expressions.

One expression → exactly one string.  Determinism of the trace targets
depends on this, so the renderer has no options, no modes, and no
context-dependent choices beyond precedence-driven parenthesisation.

Conventions (matching the shipped corpus — see generators/CLAUDE.md and the
band-63 exact-trig traces):

* U+2212 ``−`` is the only minus glyph;
* polynomials render descending-degree: ``x^2 − 3x + 2`` (the canonical ADD
  order already guarantees this);
* products: numeric coefficient juxtaposed before a variable power (``3x``),
  ``·`` between symbolic factors (``x·e^x``);
* negative exponents render as division: ``mul(du, pow_(u, -1))`` → ``du/u``;
* ``POW(u, 1/2)`` renders ``√u`` / ``√(u+1)``; other fractional powers render
  ``u^(p/q)``;
* ``POW(e, u)`` renders ``e^u`` / ``e^(2x)``;
* functions render as ``sin(x)`` — bare operator names are the corpus
  precedent (band 63) and read as math operators, not prose; ``abs`` renders
  ``|u|``, ``log(b, u)`` renders ``log_b(u)``.
"""

from __future__ import annotations

from olympiad_data.core.text_norm import RENDER_MINUS

from .expr import ADD, CONST, FUN, MUL, NUM, POW, VAR, Expr, HALF, E, ONE

# Canonical definition lives in core/text_norm.py::RENDER_MINUS -- re-exported
# here so this module's own `MINUS` references keep working unchanged.
MINUS = RENDER_MINUS

# precedence levels: ADD=1, MUL=2, unary-minus binds like MUL, POW=3, atom=4
_P_ADD, _P_MUL, _P_POW, _P_ATOM = 1, 2, 3, 4


def render(e: Expr) -> str:
    text, _ = _render(e)
    return text


def _paren(text: str, prec: int, needed: int) -> str:
    return f"({text})" if prec < needed else text


def _render(e: Expr) -> tuple[str, int]:
    """Return (text, precedence-of-outermost-operator)."""
    op = e[0]
    if op == NUM:
        p, q = e[1], e[2]
        if q == 1:
            return (str(p) if p >= 0 else MINUS + str(-p)), (_P_ATOM if p >= 0 else _P_MUL)
        sign = "" if p >= 0 else MINUS
        return f"{sign}{abs(p)}/{q}", _P_MUL
    if op == VAR or op == CONST:
        return e[1], _P_ATOM
    if op == ADD:
        return _render_add(e)
    if op == MUL:
        return _render_mul(e)
    if op == POW:
        return _render_pow(e)
    return _render_fun(e)


def _render_add(e: Expr) -> tuple[str, int]:
    parts: list[str] = []
    for i, t in enumerate(e[1:]):
        text, sign = _term_with_sign(t)
        if i == 0:
            parts.append((MINUS if sign < 0 else "") + text)
        else:
            parts.append((f" {MINUS} " if sign < 0 else " + ") + text)
    return "".join(parts), _P_ADD


def _term_with_sign(t: Expr) -> tuple[str, int]:
    """Render a term with its leading numeric sign factored out."""
    if t[0] == NUM:
        p, q = t[1], t[2]
        body = str(abs(p)) if q == 1 else f"{abs(p)}/{q}"
        return body, (1 if p >= 0 else -1)
    if t[0] == MUL and t[1][0] == NUM and t[1][1] < 0:
        rest = _neg_coeff_stripped(t)
        text, prec = _render(rest)
        return _paren(text, prec, _P_MUL), -1
    text, prec = _render(t)
    return _paren(text, prec, _P_ADD + 1) if prec < _P_ADD else text, 1


def _neg_coeff_stripped(t: Expr) -> Expr:
    coeff = (NUM, -t[1][1], t[1][2])
    rest = t[2:]
    if coeff == ONE:
        return rest[0] if len(rest) == 1 else (MUL, *rest)
    return (MUL, coeff, *rest)


def _render_mul(e: Expr) -> tuple[str, int]:
    # split into numerator/denominator by exponent sign
    num_parts: list[Expr] = []
    den_parts: list[Expr] = []
    coeff = None
    for f in e[1:]:
        if f[0] == NUM:
            coeff = f
        elif f[0] == POW and f[2][0] == NUM and f[2][1] < 0:
            inv_exp = (NUM, -f[2][1], f[2][2])
            den_parts.append(f[1] if inv_exp == ONE else (POW, f[1], inv_exp))
        else:
            num_parts.append(f)
    neg = False
    coeff_num_txt = coeff_den_txt = ""
    if coeff is not None:
        p, q = coeff[1], coeff[2]
        if p < 0:
            neg, p = True, -p
        if p != 1 or not num_parts:
            coeff_num_txt = str(p)
        if q != 1:
            coeff_den_txt = str(q)
    num_txt = _join_factors(coeff_num_txt, num_parts)
    den_txt = _join_factors(coeff_den_txt, den_parts)
    if not num_txt:
        num_txt = "1"  # pure reciprocal: 1/(x·(x − 1))
    if neg and not den_txt and not coeff_num_txt and len(num_parts) == 1 \
            and _render(num_parts[0])[1] <= _P_ADD:
        num_txt = f"({num_txt})"  # −(x + 1), not −x + 1
    if den_txt:
        if _num_needs_parens(num_parts):
            num_txt = f"({num_txt})"
        if _den_needs_parens(coeff_den_txt, den_parts):
            den_txt = f"({den_txt})"
        text = f"{num_txt}/{den_txt}"
    else:
        text = num_txt
    if neg:
        return MINUS + text, _P_MUL
    return text, _P_MUL


def _num_needs_parens(parts: list[Expr]) -> bool:
    # a/b·c reads fine without parens; only a sum numerator is ambiguous
    return any(_render(p)[1] <= _P_ADD for p in parts)


def _den_needs_parens(coeff_txt: str, parts: list[Expr]) -> bool:
    n = (1 if coeff_txt else 0) + len(parts)
    if n > 1:
        return True
    if len(parts) == 1:
        _, prec = _render(parts[0])
        return prec <= _P_ADD
    return False


def _join_factors(coeff_txt: str, parts: list[Expr]) -> str:
    multi = (1 if coeff_txt else 0) + len(parts) > 1
    rendered: list[str] = []
    for f in parts:
        text, prec = _render(f)
        # ADD-prec factors need parens only when they sit NEXT TO something;
        # a lone sum gets its grouping (if any) from the fraction level.
        rendered.append(f"({text})" if (prec <= _P_ADD and multi) else text)
    if not rendered:
        return coeff_txt
    out = coeff_txt
    prev_txt = coeff_txt
    for text in rendered:
        if not out:
            out = text
        elif _juxtaposable(prev_txt, text):
            out += text
        else:
            out += "·" + text
        prev_txt = text
    return out


def _juxtaposable(prev: str, nxt: str) -> bool:
    """`3x`, `2√2`, `2sin(x)` juxtapose; digit-digit and paren boundaries
    keep an explicit `·`."""
    if not prev:
        return False
    if prev[-1].isdigit():
        return not nxt[0].isdigit() and nxt[0] not in "(|"
    return False


def _render_pow(e: Expr) -> tuple[str, int]:
    base, ex = e[1], e[2]
    if base == E:
        return f"e^{_exp_text(ex)}", _P_POW
    if ex == HALF:
        btext, bprec = _render(base)
        if bprec == _P_ATOM and base[0] != NUM or (base[0] == NUM and base[2] == 1 and base[1] >= 0):
            return f"√{btext}", _P_POW
        return f"√({btext})", _P_POW
    if ex[0] == NUM and ex[1] < 0:
        # standalone negative power: 1/u^n
        inv = (POW, base, (NUM, -ex[1], ex[2])) if (NUM, -ex[1], ex[2]) != ONE else base
        text, prec = _render(inv)
        return f"1/{_paren(text, prec, _P_POW)}", _P_MUL
    btext, bprec = _render(base)
    btext = _paren(btext, bprec, _P_POW + 1)  # any compound base gets parens
    return f"{btext}^{_exp_text(ex)}", _P_POW


def _exp_text(ex: Expr) -> str:
    text, prec = _render(ex)
    if ex[0] == NUM and ex[2] == 1 and ex[1] >= 0:
        return text
    if ex[0] == VAR or ex[0] == CONST:
        return text
    return f"({text})"


_FUN_NAMES = {
    "sin": "sin", "cos": "cos", "tan": "tan",
    "sec": "sec", "csc": "csc", "cot": "cot",
    "arcsin": "arcsin", "arccos": "arccos", "arctan": "arctan",
    "sinh": "sinh", "cosh": "cosh", "tanh": "tanh",
    "ln": "ln", "floor": "⌊⌋", "ceil": "⌈⌉",
}


def _render_fun(e: Expr) -> tuple[str, int]:
    name = e[1]
    if name == "abs":
        return f"|{render(e[2])}|", _P_ATOM
    if name == "floor":
        return f"⌊{render(e[2])}⌋", _P_ATOM
    if name == "ceil":
        return f"⌈{render(e[2])}⌉", _P_ATOM
    if name == "log":
        return f"log_{render(e[2])}({render(e[3])})", _P_ATOM
    if name == "fact":
        arg_txt, prec = _render(e[2])
        return (f"{arg_txt}!" if prec == _P_ATOM else f"({arg_txt})!"), _P_ATOM
    return f"{name}({render(e[2])})", _P_ATOM
