"""Directed trigonometric rewriting with step ledgers.

Every function here is a DIRECTED transformation — a formula applied left to
right, never a search.  The trace shape is a pure function of which function
the builder calls and of the canonical form of its arguments (per the
pretraining contract, the builder must disclose the technique in the
question).

Contents:

* exact special-angle evaluation with the reference-angle derivation shown
  (quadrant, reference angle, sign — the band-63 style);
* Pythagorean identity (sin ↔ cos given a quadrant);
* angle addition/subtraction, double / half / triple angle;
* product→sum and sum→product;
* Weierstrass substitution t = tan(x/2) (structural replacement).
"""

from __future__ import annotations

from fractions import Fraction

from .expr import (
    ADD, CONST, FUN, MUL, NUM, POW, VAR,
    Expr, HALF, NEG_ONE, ONE, PI, TWO, ZERO,
    add, div, from_fraction, fun, mul, neg, num, pow_, sqrt, sub, subst,
    _SIN_TABLE, _COS_TABLE,
)
from .ledger import Ledger, LedgerError
from .render import render


def _angle(p: int, q: int) -> Expr:
    return mul(num(p, q), PI)


def _angle_txt(p: int, q: int) -> str:
    r = Fraction(p, q)
    p, q = r.numerator, r.denominator
    if p == 0:
        return "0"
    if q == 1:
        return "π" if p == 1 else f"{p}π"
    return f"π/{q}" if p == 1 else f"{p}π/{q}"


# --------------------------------------------------------------------------
# Exact values at special angles, with the reference-angle chase shown
# --------------------------------------------------------------------------


def exact_value_ledger(fname: str, p: int, q: int) -> tuple[Expr, Ledger]:
    """sin/cos/tan of pπ/q for the special families q ∈ {1,2,3,4,6},
    derived via quadrant + reference angle + sign, band-63 style."""
    if fname not in ("sin", "cos", "tan"):
        raise LedgerError("exact_value supports sin, cos, tan")
    r = Fraction(p, q) % 2
    key = (r.numerator, r.denominator)
    if key not in _SIN_TABLE:
        raise LedgerError(f"{_angle_txt(p, q)} is not a special angle")
    L = Ledger().route("special_angle")
    t_txt = _angle_txt(p, q)
    if Fraction(p, q) % 2 != Fraction(p, q):
        L.rw(f"t={t_txt} ≡ {_angle_txt(r.numerator, r.denominator)} (mod 2π)")
    # quadrant + reference angle
    quadrant = min(int(r // Fraction(1, 2)), 3)  # 0..3 (boundary angles → axis)
    if r in (Fraction(0), Fraction(1, 2), Fraction(1), Fraction(3, 2)):
        val = _lookup(fname, key)
        L.eval(f"t={_angle_txt(r.numerator, r.denominator)} on axis → {fname}(t)={render(val)}")
        return val, L
    ref = (r, Fraction(1) - r, r - 1, Fraction(2) - r)[quadrant]
    sin_sign = "+" if quadrant in (0, 1) else "−"
    cos_sign = "+" if quadrant in (0, 3) else "−"
    L.eval(f"Q{'ⅠⅡⅢⅣ'[quadrant]}: α={_angle_txt(ref.numerator, ref.denominator)}, sign(sin)={sin_sign}, sign(cos)={cos_sign}")
    ref_key = (ref.numerator, ref.denominator)
    if fname == "tan":
        s, c = _SIN_TABLE[ref_key], _COS_TABLE[ref_key]
        if c == ZERO:
            raise ZeroDivisionError("tan undefined")
        ref_val = div(s, c)
        sign = 1 if sin_sign == cos_sign else -1
        L.rw(f"tan α=sin α/cos α=({render(s)})/({render(c)})={render(ref_val)}")
    else:
        ref_val = _lookup(fname, ref_key)
        sign = 1 if (sin_sign if fname == "sin" else cos_sign) == "+" else -1
        L.eval(f"{fname} α={render(ref_val)}")
    val = ref_val if sign > 0 else neg(ref_val)
    L.rw(f"{fname}(t)={'+' if sign > 0 else '−'}{fname}(α)={render(val)}")
    return val, L


def _lookup(fname: str, key: tuple[int, int]) -> Expr:
    if fname == "sin":
        return _SIN_TABLE[key]
    if fname == "cos":
        return _COS_TABLE[key]
    s, c = _SIN_TABLE[key], _COS_TABLE[key]
    if c == ZERO:
        raise ZeroDivisionError("tan undefined")
    return div(s, c)


# --------------------------------------------------------------------------
# Pythagorean identity
# --------------------------------------------------------------------------


def pythagorean_ledger(known: str, value: Expr, quadrant: int) -> tuple[Expr, Ledger]:
    """Given sin θ (or cos θ) and the quadrant (1–4), derive the other one.
    The quadrant fixes the sign — no hidden choice."""
    if known not in ("sin", "cos") or quadrant not in (1, 2, 3, 4):
        raise ValueError("known must be sin/cos, quadrant 1..4")
    other = "cos" if known == "sin" else "sin"
    other_sq = sub(ONE, pow_(value, TWO))
    if other == "cos":
        positive = quadrant in (1, 4)
    else:
        positive = quadrant in (1, 2)
    root = sqrt(other_sq)
    result = root if positive else neg(root)
    L = Ledger().route("pythagorean")
    L.rw(f"sin²θ+cos²θ=1 → {other}²θ=1−({render(value)})^2={render(other_sq)}")
    L.gate(f"Q{'ⅠⅡⅢⅣ'[quadrant - 1]}: {other} θ {'>' if positive else '<'} 0")
    L.eval(f"{other} θ={'+' if positive else '−'}√({render(other_sq)})={render(result)}")
    return result, L


# --------------------------------------------------------------------------
# Angle addition / double / half / triple
# --------------------------------------------------------------------------

_ADDITION = {
    ("sin", "+"): "sin a·cos b+cos a·sin b",
    ("sin", "−"): "sin a·cos b−cos a·sin b",
    ("cos", "+"): "cos a·cos b−sin a·sin b",
    ("cos", "−"): "cos a·cos b+sin a·sin b",
}


def angle_addition_ledger(fname: str, a: tuple[int, int], b: tuple[int, int],
                          op: str = "+") -> tuple[Expr, Ledger]:
    """sin/cos/tan of (aπ ± bπ) via the addition formula, all four component
    values evaluated exactly."""
    if op not in ("+", "−", "-"):
        raise ValueError("op is '+' or '−'")
    op = "−" if op in ("−", "-") else "+"
    ea, eb = _angle(*a), _angle(*b)
    sa, ca = fun("sin", ea), fun("cos", ea)
    sb, cb = fun("sin", eb), fun("cos", eb)
    if sa[0] == FUN or ca[0] == FUN or sb[0] == FUN or cb[0] == FUN:
        raise LedgerError("angle addition needs special angles on both sides")
    a_txt, b_txt = _angle_txt(*a), _angle_txt(*b)
    L = Ledger().route("angle_addition")
    if fname == "tan":
        ta = div(sa, ca)
        tb = div(sb, cb)
        sign = ONE if op == "+" else NEG_ONE
        L.rw(f"tan(a{op}b)=(tan a{op}tan b)/(1{'−' if op == '+' else '+'}tan a·tan b)")
        L.eval(f"tan {a_txt}={render(ta)}, tan {b_txt}={render(tb)}")
        numerator = add(ta, mul(sign, tb))
        denominator = sub(ONE, mul(sign, ta, tb))
        if denominator == ZERO:
            raise ZeroDivisionError("tangent addition undefined here")
        result = div(numerator, denominator)
        L.eval(f"=({render(numerator)})/({render(denominator)})={render(result)}")
        return result, L
    if fname not in ("sin", "cos"):
        raise LedgerError("angle_addition supports sin, cos, tan")
    L.rw(f"{fname}(a{op}b)={_ADDITION[(fname, op)]}")
    L.eval(f"sin {a_txt}={render(sa)}, cos {a_txt}={render(ca)}, sin {b_txt}={render(sb)}, cos {b_txt}={render(cb)}")
    sign = ONE if op == "+" else NEG_ONE
    if fname == "sin":
        result = add(mul(sa, cb), mul(sign, ca, sb))
        shown = f"({render(sa)})({render(cb)}){op}({render(ca)})({render(sb)})"
    else:
        result = sub(mul(ca, cb), mul(sign, sa, sb))
        inner_op = "−" if op == "+" else "+"
        shown = f"({render(ca)})({render(cb)}){inner_op}({render(sa)})({render(sb)})"
    L.eval(f"{shown}={render(result)}")
    return result, L


def double_angle_ledger(fname: str, u: Expr, *, cos_form: str = "cos2") -> tuple[Expr, Ledger]:
    """Rewrite sin(2u) / cos(2u) / tan(2u) in terms of functions of u.

    ``cos_form`` picks the canonical cos target: 'cos2' → 2cos²u−1,
    'sin2' → 1−2sin²u, 'both' → cos²u−sin²u.  The CALLER's question must
    state the target form — that is what makes the shape deterministic."""
    L = Ledger().route("double_angle")
    u_txt = render(u)
    if fname == "sin":
        L.rw(f"sin(2u)=2·sin u·cos u, u={u_txt}")
        result = mul(TWO, fun("sin", u), fun("cos", u))
    elif fname == "cos":
        if cos_form == "cos2":
            L.rw(f"cos(2u)=2cos²u−1, u={u_txt}")
            result = sub(mul(TWO, pow_(fun("cos", u), TWO)), ONE)
        elif cos_form == "sin2":
            L.rw(f"cos(2u)=1−2sin²u, u={u_txt}")
            result = sub(ONE, mul(TWO, pow_(fun("sin", u), TWO)))
        else:
            L.rw(f"cos(2u)=cos²u−sin²u, u={u_txt}")
            result = sub(pow_(fun("cos", u), TWO), pow_(fun("sin", u), TWO))
    elif fname == "tan":
        L.rw(f"tan(2u)=2tan u/(1−tan²u), u={u_txt}")
        t = fun("tan", u)
        result = div(mul(TWO, t), sub(ONE, pow_(t, TWO)))
    else:
        raise LedgerError("double_angle supports sin, cos, tan")
    L.eval(f"{fname}(2·{u_txt})={render(result)}")
    return result, L


def half_angle_ledger(fname: str, cos_u: Expr, quadrant_half: int) -> tuple[Expr, Ledger]:
    """sin(u/2) or cos(u/2) from cos u; the half-angle's quadrant fixes the
    sign and must be given (state it in the question)."""
    if fname not in ("sin", "cos"):
        raise LedgerError("half_angle supports sin, cos")
    L = Ledger().route("half_angle")
    if fname == "sin":
        sq = div(sub(ONE, cos_u), TWO)
        L.rw(f"sin²(u/2)=(1−cos u)/2=(1−({render(cos_u)}))/2={render(sq)}")
        positive = quadrant_half in (1, 2)
    else:
        sq = div(add(ONE, cos_u), TWO)
        L.rw(f"cos²(u/2)=(1+cos u)/2=(1+({render(cos_u)}))/2={render(sq)}")
        positive = quadrant_half in (1, 4)
    root = sqrt(sq)
    result = root if positive else neg(root)
    L.gate(f"u/2 in Q{'ⅠⅡⅢⅣ'[quadrant_half - 1]} → {fname}(u/2) {'>' if positive else '<'} 0")
    L.eval(f"{fname}(u/2)={'+' if positive else '−'}√({render(sq)})={render(result)}")
    return result, L


def triple_angle_ledger(fname: str, u: Expr) -> tuple[Expr, Ledger]:
    """sin(3u) = 3sin u − 4sin³u;  cos(3u) = 4cos³u − 3cos u."""
    L = Ledger().route("triple_angle")
    u_txt = render(u)
    if fname == "sin":
        L.rw(f"sin(3u)=3sin u−4sin³u, u={u_txt}")
        s = fun("sin", u)
        result = sub(mul(num(3), s), mul(num(4), pow_(s, num(3))))
    elif fname == "cos":
        L.rw(f"cos(3u)=4cos³u−3cos u, u={u_txt}")
        c = fun("cos", u)
        result = sub(mul(num(4), pow_(c, num(3))), mul(num(3), c))
    else:
        raise LedgerError("triple_angle supports sin, cos")
    L.eval(f"{fname}(3·{u_txt})={render(result)}")
    return result, L


# --------------------------------------------------------------------------
# Product ↔ sum
# --------------------------------------------------------------------------

_P2S = {
    ("sin", "cos"): ("sin a·cos b=[sin(a+b)+sin(a−b)]/2", "sin", "sin", 1),
    ("cos", "sin"): ("cos a·sin b=[sin(a+b)−sin(a−b)]/2", "sin", "sin", -1),
    ("cos", "cos"): ("cos a·cos b=[cos(a+b)+cos(a−b)]/2", "cos", "cos", 1),
    ("sin", "sin"): ("sin a·sin b=[cos(a−b)−cos(a+b)]/2", "cos", "cos", -1),
}


def product_to_sum_ledger(fa: str, fb: str, a: Expr, b: Expr) -> tuple[Expr, Ledger]:
    key = (fa, fb)
    if key not in _P2S:
        raise LedgerError("product_to_sum supports sin/cos pairs")
    formula, f1, f2, sign = _P2S[key]
    L = Ledger().route("product_to_sum")
    L.rw(f"{formula}, a={render(a)}, b={render(b)}")
    apb, amb = add(a, b), sub(a, b)
    L.eval(f"a+b={render(apb)}, a−b={render(amb)}")
    if key == ("sin", "sin"):
        result = mul(HALF, sub(fun("cos", amb), fun("cos", apb)))
    elif key == ("cos", "sin"):
        result = mul(HALF, sub(fun("sin", apb), fun("sin", amb)))
    elif key == ("cos", "cos"):
        result = mul(HALF, add(fun("cos", apb), fun("cos", amb)))
    else:
        result = mul(HALF, add(fun("sin", apb), fun("sin", amb)))
    L.eval(f"{fa}({render(a)})·{fb}({render(b)})={render(result)}")
    return result, L


_S2P = {
    ("sin", "+"): "sin a+sin b=2·sin((a+b)/2)·cos((a−b)/2)",
    ("sin", "−"): "sin a−sin b=2·cos((a+b)/2)·sin((a−b)/2)",
    ("cos", "+"): "cos a+cos b=2·cos((a+b)/2)·cos((a−b)/2)",
    ("cos", "−"): "cos a−cos b=−2·sin((a+b)/2)·sin((a−b)/2)",
}


def sum_to_product_ledger(fname: str, op: str, a: Expr, b: Expr) -> tuple[Expr, Ledger]:
    op = "−" if op in ("−", "-") else "+"
    key = (fname, op)
    if key not in _S2P:
        raise LedgerError("sum_to_product supports sin/cos with +/−")
    L = Ledger().route("sum_to_product")
    L.rw(f"{_S2P[key]}, a={render(a)}, b={render(b)}")
    half_sum = mul(HALF, add(a, b))
    half_diff = mul(HALF, sub(a, b))
    L.eval(f"(a+b)/2={render(half_sum)}, (a−b)/2={render(half_diff)}")
    if key == ("sin", "+"):
        result = mul(TWO, fun("sin", half_sum), fun("cos", half_diff))
    elif key == ("sin", "−"):
        result = mul(TWO, fun("cos", half_sum), fun("sin", half_diff))
    elif key == ("cos", "+"):
        result = mul(TWO, fun("cos", half_sum), fun("cos", half_diff))
    else:
        result = mul(num(-2), fun("sin", half_sum), fun("sin", half_diff))
    L.eval(f"{fname}({render(a)}){op}{fname}({render(b)})={render(result)}")
    return result, L


# --------------------------------------------------------------------------
# Weierstrass substitution
# --------------------------------------------------------------------------


def weierstrass_ledger(e: Expr, name: str = "x", t_name: str = "t") -> tuple[Expr, Ledger]:
    """Structural rewrite of an expression in sin(x)/cos(x)/tan(x) into a
    rational expression in t = tan(x/2)."""
    t = (VAR, t_name)
    one_plus = add(ONE, pow_(t, TWO))
    sin_t = div(mul(TWO, t), one_plus)
    cos_t = div(sub(ONE, pow_(t, TWO)), one_plus)
    x_ = (VAR, name)
    replaced = _replace_trig(e, x_, sin_t, cos_t)
    if replaced is None:
        raise LedgerError("weierstrass: expression contains non-sin/cos/tan parts")
    L = Ledger().route("weierstrass")
    L.eval(f"{t_name}=tan({name}/2)")
    L.rw(f"sin {name}=2{t_name}/(1+{t_name}^2), cos {name}=(1−{t_name}^2)/(1+{t_name}^2)")
    L.eval(f"{render(e)}={render(replaced)}")
    from .ratfunc import ratsimp
    simplified = ratsimp(replaced, t_name)
    if simplified is not None and simplified != replaced:
        L.rw(f"{render(replaced)}={render(simplified)}")
        replaced = simplified
    return replaced, L


def _replace_trig(e: Expr, x_: Expr, sin_t: Expr, cos_t: Expr) -> Expr | None:
    op = e[0]
    if op in (NUM, CONST):
        return e
    if op == VAR:
        return None if e == x_ else e
    if op == FUN and len(e) == 3 and e[2] == x_:
        if e[1] == "sin":
            return sin_t
        if e[1] == "cos":
            return cos_t
        if e[1] == "tan":
            return div(sin_t, cos_t)
        return None
    if op == ADD:
        parts = [_replace_trig(t_, x_, sin_t, cos_t) for t_ in e[1:]]
        return None if any(p is None for p in parts) else add(*parts)
    if op == MUL:
        parts = [_replace_trig(t_, x_, sin_t, cos_t) for t_ in e[1:]]
        return None if any(p is None for p in parts) else mul(*parts)
    if op == POW:
        b = _replace_trig(e[1], x_, sin_t, cos_t)
        ex = _replace_trig(e[2], x_, sin_t, cos_t)
        return None if b is None or ex is None else pow_(b, ex)
    return None
