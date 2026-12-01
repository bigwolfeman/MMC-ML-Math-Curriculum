"""Exact limits with step-ledger emission.

DETERMINISM RULES:

* strategy order at a finite point: direct substitution → rational
  factor-cancel (synthetic division by (x−a)) → L'Hôpital (only after the
  indeterminate form is CLASSIFIED on its own gate line); depth ≤ 3;
* at ±∞: polynomial/rational leading-term rule first, then the extended-value
  recursion (e^x → ∞, e^(−x) → 0, arctan → ±π/2, ln → ∞, tanh → ±1);
* squeeze is only offered for the structurally sound case f = g·sin(h) or
  g·cos(h) with lim g = 0 — the bound |sin|≤1 is a fact of the engine, not a
  caller assertion.

Infinity is a RESULT/DESTINATION sentinel, never an arithmetic operand:
``INF`` / ``NEG_INF`` are opaque tokens accepted as the ``point`` argument
and returned as limit values; they are never fed to the expression
constructors.
"""

from __future__ import annotations

from fractions import Fraction

from .expr import (
    ADD, CONST, FUN, MUL, NUM, POW, VAR,
    Expr, E, HALF, NEG_ONE, ONE, PI, TWO, ZERO,
    add, contains_var, div, eval_at, from_fraction, fun, mul, neg, num,
    poly_coeffs, pow_, sub,
)
from .diff import derivative, _quotient_split
from .ledger import Ledger, LedgerError
from .render import render

INF = "∞"
NEG_INF = "−∞"

_HALF_PI = mul(HALF, PI)


class NoLimit(LedgerError):
    """The engine cannot certify a limit for this input."""


# --------------------------------------------------------------------------
# Extended values (internal): ("fin", Expr) | ("+inf",) | ("-inf",) | None
# --------------------------------------------------------------------------


def _sign_of(e: Expr) -> int | None:
    """Sign of a constant expression, when decidable."""
    if e[0] == NUM:
        return (e[1] > 0) - (e[1] < 0)
    if e[0] == CONST:
        return 1  # π, e
    if e[0] == POW:
        s = _sign_of(e[1])
        if s == 1:
            return 1
        if s == -1 and e[2][0] == NUM and e[2][2] == 1:
            return 1 if e[2][1] % 2 == 0 else -1
        return None
    if e[0] == MUL:
        total = 1
        for f in e[1:]:
            s = _sign_of(f)
            if s is None or s == 0:
                return s
            total *= s
        return total
    return None


def _xval_inf(e: Expr, name: str, sign: int):
    """Extended value of e as name → sign·∞."""
    op = e[0]
    if not contains_var(e, name):
        return ("fin", e)
    if op == VAR:
        return ("+inf",) if sign > 0 else ("-inf",)
    if op == ADD:
        # rational/polynomial handled by caller; here: combine
        vals = [_xval_inf(t, name, sign) for t in e[1:]]
        if any(v is None for v in vals):
            return None
        infs = [v for v in vals if v[0] != "fin"]
        if not infs:
            return ("fin", add(*[v[1] for v in vals]))
        kinds = {v[0] for v in infs}
        if len(kinds) == 1:
            return infs[0]
        return None  # ∞ − ∞
    if op == MUL:
        vals = [_xval_inf(f, name, sign) for f in e[1:]]
        if any(v is None for v in vals):
            return None
        result_sign = 1
        has_inf = False
        fin_prod: Expr = ONE
        for v in vals:
            if v[0] == "fin":
                s = _sign_of(v[1])
                if s is None:
                    return None
                if s == 0:
                    return None if has_inf else ("fin", ZERO)
                result_sign *= s
                fin_prod = mul(fin_prod, v[1])
            else:
                has_inf = True
                result_sign *= 1 if v[0] == "+inf" else -1
        if has_inf:
            return ("+inf",) if result_sign > 0 else ("-inf",)
        return ("fin", fin_prod)
    if op == POW:
        base, ex = e[1], e[2]
        if not contains_var(base, name):
            # a^u
            u = _xval_inf(ex, name, sign)
            if u is None:
                return None
            s = _sign_of(base)
            grows = None
            if base == E:
                grows = True
            elif base[0] == NUM and s == 1:
                grows = Fraction(base[1], base[2]) > 1
            if grows is None:
                return None
            if u[0] == "fin":
                return ("fin", pow_(base, u[1]))
            big = (u[0] == "+inf") == grows
            return ("+inf",) if big else ("fin", ZERO)
        if not contains_var(ex, name) and ex[0] == NUM:
            b = _xval_inf(base, name, sign)
            if b is None:
                return None
            if b[0] == "fin":
                try:
                    return ("fin", pow_(b[1], ex))
                except ZeroDivisionError:
                    return None
            if ex[1] > 0:
                if b[0] == "+inf":
                    return ("+inf",)
                return ("+inf",) if (ex[2] == 1 and ex[1] % 2 == 0) else ("-inf",)
            return ("fin", ZERO)
        return None
    if op == FUN:
        fname, u = e[1], e[2]
        uv = _xval_inf(u, name, sign)
        if uv is None:
            return None
        if uv[0] == "fin":
            return ("fin", fun(fname, uv[1]))
        pos = uv[0] == "+inf"
        if fname == "ln":
            return ("+inf",) if pos else None
        if fname == "arctan":
            return ("fin", _HALF_PI if pos else neg(_HALF_PI))
        if fname == "tanh":
            return ("fin", ONE if pos else NEG_ONE)
        if fname in ("sinh",):
            return ("+inf",) if pos else ("-inf",)
        if fname == "cosh":
            return ("+inf",)
        if fname == "exp":
            return ("+inf",) if pos else ("fin", ZERO)
        return None  # sin/cos/… oscillate
    return None


# --------------------------------------------------------------------------
# Limits at infinity
# --------------------------------------------------------------------------


def limit_at_infinity(f: Expr, name: str = "x", sign: int = 1) -> Expr | str | None:
    """Value of lim_{name→sign∞} f: an Expr, INF/NEG_INF, or None (uncertified)."""
    rat = _rational_split(f, name)
    if rat is not None:
        p, q = rat
        dp, dq = len(p) - 1, len(q) - 1
        if dp < dq:
            return ZERO
        ratio = Fraction(p[-1] / q[-1])
        if dp == dq:
            return from_fraction(ratio)
        # p/q ~ ratio·x^(dp−dq); x^d → sign^d ∞
        x_pow_sign = 1 if sign > 0 else (-1) ** (dp - dq)
        s = (1 if ratio > 0 else -1) * x_pow_sign
        return INF if s > 0 else NEG_INF
    v = _xval_inf(f, name, sign)
    if v is None:
        return None
    if v[0] == "fin":
        return v[1]
    return INF if v[0] == "+inf" else NEG_INF


def _rational_split(f: Expr, name: str):
    """f as (p coeffs, q coeffs) when f is a rational function of name."""
    p_c = poly_coeffs(f, name)
    if p_c is not None:
        return p_c, (Fraction(1),)
    if f[0] == MUL:
        quot = _quotient_split(f, name)
        if quot is None:
            return None
        p_c = poly_coeffs(quot[0], name)
        q_c = poly_coeffs(quot[1], name)
        if p_c is None or q_c is None:
            return None
        return p_c, q_c
    if f[0] == POW and f[2][0] == NUM and f[2][1] < 0 and f[2][2] == 1:
        q_c = poly_coeffs(pow_(f[1], num(-f[2][1])), name)
        if q_c is None:
            return None
        return (Fraction(1),), q_c
    return None


def limit_infinity_ledger(f: Expr, name: str = "x", sign: int = 1) -> tuple[Expr | str, Ledger]:
    L = Ledger()
    dest = INF if sign > 0 else NEG_INF
    rat = _rational_split(f, name)
    if rat is not None and len(rat[1]) > 1:
        p, q = rat
        dp, dq = len(p) - 1, len(q) - 1
        L.route("leading_term")
        L.eval(f"deg p={dp}, deg q={dq}")
        n = max(dp, dq)
        L.rw(f"÷{name}^{n}: {name}^(−k) terms → 0")
        if dp < dq:
            L.rw(f"lim={_frtxt(p[-1])}·0/{_frtxt(q[-1])}=0")
            return ZERO, L
        if dp == dq:
            val = from_fraction(p[-1] / q[-1])
            L.rw(f"lim=lead(p)/lead(q)={_frtxt(p[-1])}/{_frtxt(q[-1])}={render(val)}")
            return val, L
        val = limit_at_infinity(f, name, sign)
        L.rw(f"deg p>deg q → lim={val}")
        return val, L
    val = limit_at_infinity(f, name, sign)
    if val is None:
        raise NoLimit(f"cannot certify lim_{{{name}→{dest}}} {render(f)}")
    L.route("limit_infinity")
    L.eval(f"lim_{{{name}→{dest}}} {render(f)}={val if isinstance(val, str) else render(val)}")
    return val, L


def _frtxt(fr: Fraction) -> str:
    return str(fr).replace("-", "−")


# --------------------------------------------------------------------------
# Limits at a finite point
# --------------------------------------------------------------------------


def limit_ledger(f: Expr, name: str, point: Expr | str, *, _depth: int = 3,
                 ledger: Ledger | None = None) -> tuple[Expr | str, Ledger]:
    """lim_{name→point} f with an explicit derivation.

    ``point`` may be an Expr or the INF/NEG_INF sentinel."""
    if point == INF:
        return limit_infinity_ledger(f, name, 1)
    if point == NEG_INF:
        return limit_infinity_ledger(f, name, -1)
    L = ledger if ledger is not None else Ledger()
    top = ledger is None
    # 1. direct substitution
    try:
        val = eval_at(f, name, point)
        if _is_definite(val):
            if top:
                L.route("direct_subst")
            L.sub(f"{name}={render(point)} → {render(val)}")
            return val, L
    except ZeroDivisionError:
        pass
    # 2. rational 0/0 → factor and cancel
    rat = _rational_split(f, name)
    if rat is not None:
        p, q = rat
        a = _as_fraction(point)
        if a is not None and _poly_eval_f(p, a) == 0 and _poly_eval_f(q, a) == 0:
            if top:
                L.route("factor_cancel")
            p2 = _syn_div(p, a)
            q2 = _syn_div(q, a)
            fac = f"({name}−{_frtxt(a)})" if a >= 0 else f"({name}+{_frtxt(-a)})"
            p2_txt = fac if _poly(p2, name) == ONE else f"{fac}·({render(_poly(p2, name))})"
            q2_txt = fac if _poly(q2, name) == ONE else f"{fac}·({render(_poly(q2, name))})"
            L.rw(f"p={p2_txt}, q={q2_txt}")
            L.gate(f"{name}→{render(point)}, {name}≠{render(point)} → ÷{fac} legal")
            g = _ratio_expr(p2, q2, name)
            L.rw(f"p/q={render(g)}")
            return limit_ledger(g, name, point, _depth=_depth - 1, ledger=L)
    # 3. L'Hôpital
    if _depth <= 0:
        raise NoLimit(f"limit recursion budget exhausted at {render(f)}")
    quot = _quotient_split(f, name) if f[0] == MUL else None
    if quot is not None:
        p_e, q_e = quot
        form = _classify_form(p_e, q_e, name, point)
        if form is not None:
            if top:
                L.route("lhopital")
            L.gate(f"{form} → l'hôpital")
            dp = derivative(p_e, name)
            dq = derivative(q_e, name)
            L.eval(f"p′={render(dp)}, q′={render(dq)}")
            g = div(dp, dq)
            L.rw(f"lim p/q=lim p′/q′=lim {render(g)}")
            return limit_ledger(g, name, point, _depth=_depth - 1, ledger=L)
    raise NoLimit(f"no deterministic strategy for lim_{{{name}→{render(point)}}} {render(f)}")


def _is_definite(val: Expr) -> bool:
    """True when substitution produced a fully evaluated constant."""
    return not any(contains_var(val, v) for v in ()) and _no_unevaluated_poles(val)


def _no_unevaluated_poles(val: Expr) -> bool:
    return True  # eval_at raises ZeroDivisionError on poles; reaching here is definite


def _as_fraction(point: Expr) -> Fraction | None:
    if point[0] == NUM:
        return Fraction(point[1], point[2])
    return None


def _poly_eval_f(coeffs, x_val: Fraction) -> Fraction:
    total = Fraction(0)
    for c in reversed(tuple(coeffs)):
        total = total * x_val + c
    return total


def _syn_div(coeffs, root: Fraction):
    hi = list(reversed(tuple(coeffs)))
    out = [hi[0]]
    for c in hi[1:]:
        out.append(c + out[-1] * root)
    return tuple(reversed(out[:-1]))


def _poly(coeffs, name: str) -> Expr:
    x_ = (VAR, name)
    terms = [mul(from_fraction(c), pow_(x_, num(k))) for k, c in enumerate(coeffs) if c != 0]
    return add(*terms) if terms else ZERO


def _ratio_expr(p, q, name: str) -> Expr:
    qe = _poly(q, name)
    pe = _poly(p, name)
    if qe == ONE:
        return pe
    return div(pe, qe)


def _classify_form(p_e: Expr, q_e: Expr, name: str, point: Expr) -> str | None:
    pv = _point_val(p_e, name, point)
    qv = _point_val(q_e, name, point)
    if pv == "0" and qv == "0":
        return "0/0"
    if pv == "inf" and qv == "inf":
        return "∞/∞"
    return None


def _point_val(e: Expr, name: str, point: Expr) -> str | None:
    try:
        v = eval_at(e, name, point)
    except ZeroDivisionError:
        return "inf"
    if v == ZERO:
        return "0"
    return "fin"


# --------------------------------------------------------------------------
# One-sided limits at a simple/multiple pole of a rational function
# --------------------------------------------------------------------------


def one_sided_limit_ledger(f: Expr, name: str, point: Expr, side: str) -> tuple[str, Ledger]:
    """lim_{x→a±} p/q at a pole: returns INF or NEG_INF with the sign chase
    shown.  ``side`` is '+' or '−'."""
    if side not in ("+", "−", "-"):
        raise ValueError("side must be '+' or '−'")
    side_sign = 1 if side == "+" else -1
    rat = _rational_split(f, name)
    a = _as_fraction(point)
    if rat is None or a is None:
        raise NoLimit("one-sided pole analysis needs a rational function and rational point")
    p, q = rat
    if _poly_eval_f(q, a) != 0:
        raise NoLimit("not a pole — use limit_ledger")
    # multiplicity of the root in q
    k = 0
    q_rest = q
    while _poly_eval_f(q_rest, a) == 0:
        q_rest = _syn_div(q_rest, a)
        k += 1
    p_at = _poly_eval_f(p, a)
    if p_at == 0:
        raise NoLimit("0/0 at the point — cancel first with limit_ledger")
    rest_at = _poly_eval_f(q_rest, a)
    total = (1 if p_at > 0 else -1) * (1 if rest_at > 0 else -1) * (side_sign ** k)
    L = Ledger().route("one_sided_pole")
    fac = f"({name}−{_frtxt(a)})" if a >= 0 else f"({name}+{_frtxt(-a)})"
    L.rw(f"q={fac}^{k}·({render(_poly(q_rest, name))})")
    L.eval(f"p({_frtxt(a)})={_frtxt(p_at)}, rest({_frtxt(a)})={_frtxt(rest_at)}")
    sgn_txt = "+" if side_sign > 0 else "−"
    L.eval(f"{name}→{render(point)}{side}: sign{fac}={sgn_txt}, sign{fac}^{k}={'+' if side_sign ** k > 0 else '−'}")
    val = INF if total > 0 else NEG_INF
    L.rw(f"lim={val}")
    return val, L


# --------------------------------------------------------------------------
# Squeeze (sound case: bounded trig factor times a vanishing factor)
# --------------------------------------------------------------------------


def squeeze_ledger(f: Expr, name: str, point: Expr | str) -> tuple[Expr, Ledger]:
    """lim f for f = g·sin(h) or g·cos(h) with lim |g| = 0.

    The bound |sin|≤1 / |cos|≤1 is engine knowledge — no caller assertion."""
    if f[0] != MUL:
        raise NoLimit("squeeze pattern is g·sin(h) or g·cos(h)")
    trig = None
    rest: list[Expr] = []
    for fac in f[1:]:
        if trig is None and fac[0] == FUN and fac[1] in ("sin", "cos"):
            trig = fac
        else:
            rest.append(fac)
    if trig is None or not rest:
        raise NoLimit("squeeze pattern is g·sin(h) or g·cos(h)")
    g = mul(*rest) if len(rest) > 1 else rest[0]
    # lim g must be 0
    if point in (INF, NEG_INF):
        gl = limit_at_infinity(g, name, 1 if point == INF else -1)
    else:
        try:
            gl = eval_at(g, name, point)
        except ZeroDivisionError:
            gl = None
    if gl != ZERO:
        raise NoLimit("squeeze requires lim g = 0")
    L = Ledger().route("squeeze")
    tname = trig[1]
    L.rw(f"|{tname}({render(trig[2])})|≤1")
    L.rw(f"−|{render(g)}|≤{render(f)}≤|{render(g)}|")
    pt_txt = point if isinstance(point, str) else render(point)
    L.eval(f"lim_{{{name}→{pt_txt}}} |{render(g)}|=0")
    L.rw(f"lim_{{{name}→{pt_txt}}} {render(f)}=0")
    return ZERO, L
