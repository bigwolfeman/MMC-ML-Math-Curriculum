"""Deterministic equation solving with step ledgers.

Scope (everything here has a closed deterministic procedure):

* linear ``ax + b = c``;
* quadratic — discriminant shown, exact radical roots, roots ordered
  (−√D root first, i.e. ascending when a > 0);
* cubic/quartic via the rational-root theorem — candidate order is
  documented and fixed: divisor pairs p/q with |p| ascending, then q
  ascending, positive before negative; synthetic division to a quadratic;
* exponential ``a·e^(kx) = c`` and ``a·b^x = c`` (principal/real solution);
* ``sin x = v`` / ``cos x = v`` / ``tan x = v`` at special values — the
  PRINCIPAL solution plus the general-solution family line.
"""

from __future__ import annotations

from fractions import Fraction

from .expr import (
    CONST, FUN, MUL, NUM, POW, VAR,
    Expr, E, HALF, NEG_ONE, ONE, PI, TWO, ZERO,
    add, div, from_fraction, fun, mul, neg, num, pow_, sqrt, sub,
    _SIN_TABLE, _COS_TABLE,
)
from .ledger import Ledger, LedgerError
from .render import render


def linear_solve_ledger(a: Expr, b: Expr, c: Expr, name: str = "x") -> tuple[Expr, Ledger]:
    """ax + b = c, a ≠ 0."""
    if a == ZERO:
        raise LedgerError("a = 0 is not a linear equation")
    L = Ledger().route("isolate")
    rhs = sub(c, b)
    L.rw(f"{render(a)}{name}={render(c)}−({render(b)})={render(rhs)}" if _neg_like(b)
         else f"{render(a)}{name}={render(c)}−{render(b)}={render(rhs)}")
    L.gate(f"{render(a)}≠0 → ÷{render(a)}")
    x_val = div(rhs, a)
    L.eval(f"{name}={render(rhs)}/{render(a)}={render(x_val)}")
    check_val = add(mul(a, x_val), b)
    if check_val != c:
        raise LedgerError("linear solve self-check failed")
    L.check(f"{render(a)}·{render(x_val)}+{render(b)}={render(c)} ✓")
    return x_val, L


def _neg_like(e: Expr) -> bool:
    return (e[0] == NUM and e[1] < 0) or (e[0] == MUL and e[1][0] == NUM and e[1][1] < 0)


def quadratic_solve_ledger(a: Fraction, b: Fraction, c: Fraction,
                           name: str = "x") -> tuple[tuple[Expr, ...], Ledger]:
    """ax² + bx + c = 0 with exact radical roots.  Root order: the −√D root
    first (ascending order when a > 0)."""
    if a == 0:
        raise LedgerError("a = 0 is not quadratic")
    ea, eb, ec = from_fraction(a), from_fraction(b), from_fraction(c)
    D = b * b - 4 * a * c
    eD = from_fraction(D)
    L = Ledger().route("quadratic_formula")
    L.eval(f"D=b²−4ac=({_f(b)})^2−4·({_f(a)})·({_f(c)})={_f(D)}")
    if D < 0:
        L.gate(f"D={_f(D)}<0 → no real roots")
        return (), L
    rootD = sqrt(eD)
    if D > 0:
        L.eval(f"√D={render(rootD)}")
    L.rw(f"{name}=(−b±√D)/(2a)=({_f(-b)}±{render(rootD)})/{_f(2 * a)}")
    two_a = from_fraction(2 * a)
    neg_b = from_fraction(-b)
    if D == 0:
        x0 = div(neg_b, two_a)
        L.eval(f"D=0 → double root {name}={render(x0)}")
        return (x0,), L
    from .expr import expand
    x1 = expand(div(sub(neg_b, rootD), two_a))
    x2 = expand(div(add(neg_b, rootD), two_a))
    L.eval(f"{name}₁={render(x1)}, {name}₂={render(x2)}")
    # exact self-check on the root sum/product (Vieta)
    s = expand(add(x1, x2))
    p = expand(mul(x1, x2))
    if s != from_fraction(-b / a) or p != from_fraction(c / a):
        raise LedgerError("quadratic Vieta self-check failed")
    L.check(f"{name}₁+{name}₂={render(s)}=−b/a ✓")
    return (x1, x2), L


def _f(fr: Fraction) -> str:
    return str(fr).replace("-", "−")


def poly_solve_ledger(coeffs: list[Fraction] | tuple[Fraction, ...],
                      name: str = "x") -> tuple[tuple[Expr, ...], Ledger]:
    """Real roots of a degree-3/4 polynomial via rational-root theorem +
    synthetic division down to a quadratic.  CANDIDATE ORDER (documented):
    p/q over divisors of the constant/lead terms, |p| ascending, q ascending,
    positive sign first."""
    coeffs = [Fraction(c) for c in coeffs]
    while coeffs and coeffs[-1] == 0:
        coeffs.pop()
    deg = len(coeffs) - 1
    if deg < 3:
        raise LedgerError("use quadratic_solve_ledger / linear_solve_ledger")
    L = Ledger().route("rational_root")
    roots: list[Expr] = []
    work = list(coeffs)
    while len(work) - 1 > 2:
        r = _first_rational_root(work)
        if r is None:
            raise LedgerError("no rational root found — outside supported scope")
        L.eval(f"p({_f(r)})=0 → root {name}={_f(r)}")
        work = _syn_div(work, r)
        fac_txt = f"({name}−{_f(r)})" if r >= 0 else f"({name}+{_f(-r)})"
        L.rw(f"p={fac_txt}·({_poly_txt(work, name)})")
        roots.append(from_fraction(r))
    qa, qb, qc = work[2], work[1], work[0]
    q_roots, q_L = quadratic_solve_ledger(qa, qb, qc, name)
    for op, payload in q_L.steps:
        if op != "route":
            L.add(op, payload)
    roots.extend(q_roots)
    return tuple(roots), L


def _first_rational_root(coeffs: list[Fraction]) -> Fraction | None:
    from math import gcd as _gcd
    scale = 1
    for c in coeffs:
        scale = scale * c.denominator // _gcd(scale, c.denominator)
    ic = [int(c * scale) for c in coeffs]
    if ic[0] == 0:
        return Fraction(0)
    a0, an = abs(ic[0]), abs(ic[-1])
    p_divs = sorted(d for d in range(1, a0 + 1) if a0 % d == 0)
    q_divs = sorted(d for d in range(1, an + 1) if an % d == 0)
    for p in p_divs:
        for q in q_divs:
            for s in (1, -1):
                cand = Fraction(s * p, q)
                if _eval_poly(coeffs, cand) == 0:
                    return cand
    return None


def _eval_poly(coeffs, x_val: Fraction) -> Fraction:
    total = Fraction(0)
    for c in reversed(tuple(coeffs)):
        total = total * x_val + c
    return total


def _syn_div(coeffs, root: Fraction):
    hi = list(reversed(tuple(coeffs)))
    out = [hi[0]]
    for c in hi[1:]:
        out.append(c + out[-1] * root)
    return list(reversed(out[:-1]))


def _poly_txt(coeffs, name: str) -> str:
    from .expr import poly_expr
    return render(poly_expr(coeffs, name))


def exp_solve_ledger(a: Expr, base: Expr, k: Expr, c: Expr,
                     name: str = "x") -> tuple[Expr, Ledger]:
    """a·base^(k·x) = c → x = ln(c/a)/(k·ln base); base=e gives ln e=1.
    Requires c/a > 0 (gated)."""
    if a == ZERO or k == ZERO:
        raise LedgerError("degenerate exponential equation")
    ratio = div(c, a)
    if ratio[0] == NUM and ratio[1] <= 0:
        raise LedgerError("c/a ≤ 0 — no real solution")
    L = Ledger().route("exp_isolate")
    L.rw(f"{render(base)}^({render(k)}{name})={render(c)}/{render(a)}={render(ratio)}")
    L.gate(f"{render(ratio)}>0 → ln legal")
    ln_ratio = fun("ln", ratio)
    L.rw(f"{render(k)}{name}=ln({render(ratio)})")
    lnb = fun("ln", base)
    denominator = k if lnb == ONE else mul(k, lnb)
    result = div(ln_ratio, denominator)
    L.eval(f"{name}={render(result)}")
    return result, L


def trig_solve_ledger(fname: str, p: int, q: int, name: str = "x") -> tuple[Expr, str, Ledger]:
    """Solve fname(x) = v where v is the exact value of the special angle
    pπ/q (the caller states v in the question).  Returns (principal, general
    family text, ledger)."""
    key_angle = Fraction(p, q) % 2
    key = (key_angle.numerator, key_angle.denominator)
    if key not in _SIN_TABLE:
        raise LedgerError("trig_solve needs a special-angle value")
    L = Ledger().route("trig_principal")
    theta = mul(num(p, q), PI)
    if fname == "sin":
        v = _SIN_TABLE[key]
        # principal branch of arcsin: [−π/2, π/2]
        principal = theta if key_angle <= Fraction(1, 2) or key_angle >= Fraction(3, 2) \
            else mul(num(*(Fraction(1) - key_angle).as_integer_ratio()), PI)
        general = f"{name}={render(principal)}+2kπ ∨ {name}=π−({render(principal)})+2kπ"
        L.rw(f"sin {name}={render(v)} → {name}=arcsin({render(v)})+…")
    elif fname == "cos":
        v = _COS_TABLE[key]
        principal = theta if key_angle <= 1 else mul(num(*(Fraction(2) - key_angle).as_integer_ratio()), PI)
        general = f"{name}=±{render(principal)}+2kπ"
        L.rw(f"cos {name}={render(v)} → {name}=arccos({render(v)})+…")
    elif fname == "tan":
        c = _COS_TABLE[key]
        if c == ZERO:
            raise ZeroDivisionError("tan undefined at this angle")
        v = div(_SIN_TABLE[key], c)
        # principal branch of arctan: (−π/2, π/2)
        pk = key_angle if key_angle < Fraction(1, 2) else key_angle - 1 \
            if Fraction(1, 2) < key_angle < Fraction(3, 2) else key_angle - 2
        principal = mul(num(*pk.as_integer_ratio()), PI)
        general = f"{name}={render(principal)}+kπ"
        L.rw(f"tan {name}={render(v)} → {name}=arctan({render(v)})+kπ")
    else:
        raise LedgerError("trig_solve supports sin, cos, tan")
    L.gate("principal branch stated → unique principal solution")
    L.eval(f"{name}={render(principal)}")
    L.rw(f"general: {general}, k∈ℤ")
    return principal, general, L
