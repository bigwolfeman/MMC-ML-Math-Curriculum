"""Exact antiderivatives and integrals with step-ledger emission.

DETERMINISM RULES (per the pretraining contract — the question must fix the
trace shape, so strategy selection is a pure function of the integrand):

Strategies are tried in this fixed order; the first that applies wins and is
named on the ``route:`` line:

1. ``linearity``      — sums split term-by-term; constants pulled out;
2. ``table``          — x^n and F(ax+b) table forms (incl. arctan/arcsin
                        denominator patterns);
3. ``u_sub``          — integrand of the form c·f(g(x))·g′(x).
                        CHOICE RULE: candidate inner functions are every FUN
                        argument, every exponent of e^g, and every compound
                        power base, deduplicated, sorted by the canonical
                        structural key; the FIRST candidate g for which
                        integrand/(g′) is expressible in g alone wins;
4. ``partial_fractions`` — rational functions whose denominator (deg ≤ 3)
                        splits over ℚ with distinct roots; coefficients by
                        the cover-up rule A_i = p(r_i)/q′(r_i);
5. ``by_parts``       — CHOICE RULE (LIATE): factors are classified
                        Log < InverseTrig < Algebraic < Trig < Exponential;
                        u is the factor whose class comes FIRST in that
                        order (single L/I factors take dv = dx).  Recursion
                        depth ≤ 3 (covers x²·e^x, x²·sin x).

No search, no randomness: identical integrand → byte-identical ledger.
"""

from __future__ import annotations

from fractions import Fraction

from .expr import (
    ADD, CONST, FUN, MUL, NUM, POW, VAR,
    Expr, E, HALF, NEG_ONE, ONE, TWO, ZERO,
    add, contains_var, div, eval_at, from_fraction, fun, mul, neg, num,
    poly_coeffs, pow_, sqrt, struct_key, sub, subst,
)
from .diff import derivative, _quotient_split
from .ledger import Ledger, LedgerError
from .render import render

_MAX_DEPTH = 5  # strategy recursion budget: up to 4 by-parts rounds (x⁴·e^x)


class NotIntegrable(LedgerError):
    """No deterministic strategy in this engine integrates the input."""


# --------------------------------------------------------------------------
# Public API
# --------------------------------------------------------------------------


def antiderivative(f: Expr, name: str = "x") -> Expr:
    """Antiderivative (no +C, no ledger) — the silent fast path."""
    return _integrate(f, name, None, _MAX_DEPTH, top=True)


def antiderivative_ledger(f: Expr, name: str = "x", ledger: Ledger | None = None,
                          *, emit_route: bool = True) -> tuple[Expr, Ledger]:
    L = ledger if ledger is not None else Ledger()
    result = _integrate(f, name, L, _MAX_DEPTH, top=emit_route)
    return result, L


def definite_integral_ledger(f: Expr, a: Expr, b: Expr, name: str = "x") -> tuple[Expr, Ledger]:
    """∫_a^b f dx by FTC, with a GENUINE check line: the emitted ✓ is only
    written after re-differentiating F and comparing canonically."""
    L = Ledger().route("ftc")
    F = _integrate(f, name, None, _MAX_DEPTH)
    L.eval(f"F({name})={render(F)}")
    Fb = eval_at(F, name, b)
    Fa = eval_at(F, name, a)
    L.eval(f"F({render(b)})={render(Fb)}")
    L.eval(f"F({render(a)})={render(Fa)}")
    val = sub(Fb, Fa)
    L.rw(f"{render(Fb)}−({render(Fa)})={render(val)}" if _needs_parens(Fa)
         else f"{render(Fb)}−{render(Fa)}={render(val)}")
    from .ratfunc import equivalent
    if not equivalent(derivative(F, name), f, name):
        raise LedgerError(
            f"FTC self-check failed: d/d{name}[{render(F)}] != {render(f)}"
        )
    L.check(f"F′={render(f)} ✓")
    return val, L


def _needs_parens(e: Expr) -> bool:
    return e[0] == ADD or (e[0] == NUM and e[1] < 0) or (e[0] == MUL and e[1][0] == NUM and e[1][1] < 0)


# --------------------------------------------------------------------------
# Strategy driver
# --------------------------------------------------------------------------


def _integrate(f: Expr, name: str, L: Ledger | None, depth: int, *, top: bool = False) -> Expr:
    if depth <= 0:
        raise NotIntegrable(f"integration recursion budget exhausted at {render(f)}")
    if not contains_var(f, name):
        # constant integrand
        result = mul(f, (VAR, name))
        if L is not None:
            if top:
                L.route("table")
            L.eval(f"∫{render(f)} d{name}={render(result)}")
        return result
    if f[0] == ADD:
        if L is not None:
            if top:
                L.route("linearity")
            L.rw(f"∫({render(f)}) d{name}=Σ∫term d{name}")
        parts = []
        for t in f[1:]:
            r = _integrate_term(t, name, L, depth)
            parts.append(r)
        total = add(*parts)
        if L is not None:
            L.eval(f"∫({render(f)}) d{name}={render(total)}")
        return total
    return _integrate_term(f, name, L, depth, top=top)


def _integrate_term(f: Expr, name: str, L: Ledger | None, depth: int, *, top: bool = False) -> Expr:
    if not contains_var(f, name):
        result = mul(f, (VAR, name))
        if L is not None:
            L.eval(f"∫{render(f)} d{name}={render(result)}")
        return result
    coeff, core = _split_coeff(f)
    # 1/2. table (incl. plain powers and linear-inner forms)
    hit = _table(core, name)
    if hit is not None:
        result = mul(coeff, hit) if coeff != ONE else hit
        if L is not None:
            if top:
                L.route("table")
            L.eval(f"∫{render(f)} d{name}={render(result)}")
        return result
    # 3. u-substitution
    got = _u_sub(f, name, L, depth, top=top)
    if got is not None:
        return got
    # 4. partial fractions
    got = _partial_fractions(f, name, L, depth, top=top)
    if got is not None:
        return got
    # 5. by parts
    got = _by_parts(f, name, L, depth, top=top)
    if got is not None:
        return got
    raise NotIntegrable(f"no deterministic strategy integrates {render(f)}")


def _split_coeff(f: Expr) -> tuple[Expr, Expr]:
    if f[0] == MUL and f[1][0] == NUM:
        rest = f[2:]
        return f[1], (rest[0] if len(rest) == 1 else (MUL, *rest))
    return ONE, f


# --------------------------------------------------------------------------
# Strategy 2: table
# --------------------------------------------------------------------------

# antiderivative of F(u) for linear u (before dividing by u′): name -> builder
_TABLE = {
    "sin": lambda u: neg(fun("cos", u)),
    "cos": lambda u: fun("sin", u),
    "tan": lambda u: neg(fun("ln", fun("abs", fun("cos", u)))),
    "cot": lambda u: fun("ln", fun("abs", fun("sin", u))),
    "sec": lambda u: fun("ln", fun("abs", add(fun("sec", u), fun("tan", u)))),
    "csc": lambda u: neg(fun("ln", fun("abs", add(fun("csc", u), fun("cot", u))))),
    "sinh": lambda u: fun("cosh", u),
    "cosh": lambda u: fun("sinh", u),
}


def _linear_parts(u: Expr, name: str) -> tuple[Expr, Expr] | None:
    """u = a·name + b with a ≠ 0 → (a, b), else None."""
    if u[0] == VAR:
        return (ONE, ZERO) if u[1] == name else None
    if u[0] == MUL and len(u) == 3 and u[1][0] == NUM and u[2] == (VAR, name):
        return u[1], ZERO
    if u[0] == ADD:
        a = ZERO
        b_terms = []
        for t in u[1:]:
            lp = _linear_parts(t, name)
            if lp is not None and lp[1] == ZERO:
                a = add(a, lp[0])
            elif not contains_var(t, name):
                b_terms.append(t)
            else:
                return None
        if a == ZERO:
            return None
        return a, add(*b_terms) if b_terms else ZERO
    return None


def _table(core: Expr, name: str) -> Expr | None:
    op = core[0]
    x_ = (VAR, name)
    if op == VAR and core[1] == name:
        return mul(HALF, pow_(x_, TWO))
    if op == POW:
        sec2 = _sec2_form(core, name)
        if sec2 is not None:
            return sec2
        base, ex = core[1], core[2]
        lin = _linear_parts(base, name)
        if base == E or (not contains_var(base, name) and base[0] in (NUM, CONST)):
            # a^(u), u linear
            lin_e = _linear_parts(ex, name)
            if lin_e is None:
                return None
            a, _ = lin_e
            F = core if base == E else div(core, fun("ln", base))
            return div(F, a)
        if lin is not None and ex[0] == NUM and not contains_var(ex, name):
            a, _ = lin
            if ex == NEG_ONE:
                return div(fun("ln", fun("abs", base)), a)
            n1 = add(ex, ONE)
            return div(pow_(base, n1), mul(a, n1))
        # arctan / arcsin patterns: 1/(c²+u²), 1/√(c²−u²) with u linear
        if ex == NEG_ONE or ex == (NUM, -1, 2):
            pat = _inv_trig_pattern(base, name, ex)
            if pat is not None:
                return pat
        return None
    if op == FUN and len(core) == 3:
        u = core[2]
        lin = _linear_parts(u, name)
        if lin is None:
            return None
        a, _ = lin
        builder = _TABLE.get(core[1])
        if builder is None:
            return None
        return div(builder(u), a)
    if op == MUL:
        # sec²-style paired forms with linear inner: sec·tan, csc·cot, sec^2 …
        pair = _trig_pair(core, name)
        if pair is not None:
            return pair
    return None


def _trig_pair(core: Expr, name: str) -> Expr | None:
    """sec(u)tan(u) → sec(u); csc(u)cot(u) → −csc(u) for linear u."""
    if len(core) != 3:
        return None
    names = sorted((f[1] for f in core[1:] if f[0] == FUN))
    if len(names) != 2:
        return None
    u = core[1][2]
    if core[2][0] != FUN or core[2][2] != u:
        return None
    lin = _linear_parts(u, name)
    if lin is None:
        return None
    a, _ = lin
    if names == ["sec", "tan"]:
        return div(fun("sec", u), a)
    if names == ["cot", "csc"]:
        return div(neg(fun("csc", u)), a)
    return None


def _sec2_form(core: Expr, name: str) -> Expr | None:
    if core[0] == POW and core[1][0] == FUN and core[2] == TWO:
        u = core[1][2]
        lin = _linear_parts(u, name)
        if lin is None:
            return None
        a, _ = lin
        if core[1][1] == "sec":
            return div(fun("tan", u), a)
        if core[1][1] == "csc":
            return div(neg(fun("cot", u)), a)
    return None


def _inv_trig_pattern(base: Expr, name: str, ex: Expr) -> Expr | None:
    """1/(c² + u²) → arctan(u/c)/(a·c);  1/√(c² − u²) → arcsin(u/c)/a."""
    if base[0] != ADD or len(base) != 3:
        return None
    t1, t2 = base[1], base[2]  # canonical order: degree-2 term first
    c2 = t2 if not contains_var(t2, name) else None
    if c2 is None or c2[0] != NUM:
        return None
    if ex == NEG_ONE:
        # u² + c², c² > 0
        u = _square_root_of_term(t1, name)
        if u is None or c2[1] <= 0:
            return None
        c = sqrt(c2)
        if c[0] != NUM:
            return None
        a = _linear_parts(u, name)
        if a is None:
            return None
        return div(fun("arctan", div(u, c)), mul(a[0], c))
    # ex == −1/2 : c² − u²
    neg_u2 = t1
    if neg_u2[0] == MUL and neg_u2[1] == NEG_ONE:
        inner = neg_u2[2] if len(neg_u2) == 3 else (MUL, *neg_u2[2:])
        u = _square_root_of_term(inner, name)
        if u is None or c2[1] <= 0:
            return None
        c = sqrt(c2)
        if c[0] != NUM:
            return None
        a = _linear_parts(u, name)
        if a is None:
            return None
        return div(fun("arcsin", div(u, c)), a[0])
    return None


def _square_root_of_term(t: Expr, name: str) -> Expr | None:
    """t == u² for u linear in name → u, else None."""
    if t[0] == POW and t[2] == TWO:
        return t[1] if _linear_parts(t[1], name) else None
    if t[0] == MUL and len(t) == 3 and t[1][0] == NUM and t[2][0] == POW and t[2][2] == TWO:
        c = t[1]
        if c[1] > 0:
            root = sqrt(c)
            if root[0] == NUM:
                return mul(root, t[2][1])
    return None


# --------------------------------------------------------------------------
# Strategy 3: u-substitution
# --------------------------------------------------------------------------


def _u_candidates(f: Expr, name: str) -> list[Expr]:
    found: list[Expr] = []
    seen: set[Expr] = set()

    def walk(e: Expr) -> None:
        op = e[0]
        if op in (NUM, VAR, CONST):
            return
        if op == FUN:
            for a in e[2:]:
                if contains_var(a, name) and a[0] != VAR and a not in seen:
                    seen.add(a)
                    found.append(a)
                walk(a)
            return
        if op == POW:
            base, ex = e[1], e[2]
            if not contains_var(base, name):
                if contains_var(ex, name) and ex[0] != VAR and ex not in seen:
                    seen.add(ex)
                    found.append(ex)
                walk(ex)
            else:
                if base[0] not in (VAR, NUM) and contains_var(base, name) and base not in seen:
                    seen.add(base)
                    found.append(base)
                walk(base)
            return
        for t in e[1:]:
            walk(t)
        # FUN(x) factors themselves are candidates too (∫sin x cos x dx)
        if op == MUL:
            for t in e[1:]:
                if t[0] == FUN and contains_var(t, name) and t not in seen:
                    seen.add(t)
                    found.append(t)

    walk(f)
    found.sort(key=struct_key)
    return found


def _replace(e: Expr, target: Expr, repl: Expr) -> Expr:
    if e == target:
        return repl
    op = e[0]
    if op in (NUM, VAR, CONST):
        return e
    if op == ADD:
        return add(*[_replace(t, target, repl) for t in e[1:]])
    if op == MUL:
        return mul(*[_replace(t, target, repl) for t in e[1:]])
    if op == POW:
        return pow_(_replace(e[1], target, repl), _replace(e[2], target, repl))
    return fun(e[1], *[_replace(a, target, repl) for a in e[2:]])


def _u_sub(f: Expr, name: str, L: Ledger | None, depth: int, *, top: bool) -> Expr | None:
    u_name = "u" if name != "u" else "w"
    uvar = (VAR, u_name)
    for g in _u_candidates(f, name):
        dg = derivative(g, name)
        if dg == ZERO:
            continue
        try:
            h = mul(f, pow_(dg, NEG_ONE))
        except ZeroDivisionError:
            continue
        in_u = _replace(h, g, uvar)
        if contains_var(in_u, name) or not contains_var(in_u, u_name):
            continue
        try:
            F_u = _integrate(in_u, u_name, None, depth - 1)
        except LedgerError:
            continue
        result = subst(F_u, u_name, g)
        if L is not None:
            if top:
                L.route("u_sub")
            L.eval(f"{u_name}={render(g)}, d{u_name}={render(dg)} d{name}")
            L.rw(f"∫{render(f)} d{name}=∫{render(in_u)} d{u_name}")
            L.eval(f"∫{render(in_u)} d{u_name}={render(F_u)}")
            L.sub(f"{u_name}={render(g)} → {render(result)}")
        return result
    return None


# --------------------------------------------------------------------------
# Strategy 4: partial fractions
# --------------------------------------------------------------------------


def _as_rational_function(f: Expr, name: str) -> tuple[tuple[Fraction, ...], tuple[Fraction, ...]] | None:
    """f == p(x)/q(x) → (p coeffs, q coeffs) low-to-high, else None."""
    if f[0] == POW and f[2][0] == NUM and f[2][1] < 0 and f[2][2] == 1:
        den = pow_(f[1], num(-f[2][1]))
        numr: Expr = ONE
    elif f[0] == MUL:
        quot = _quotient_split(f, name)
        if quot is None:
            return None
        numr, den = quot
    else:
        return None
    from .expr import expand
    p = poly_coeffs(expand(numr), name)
    q = poly_coeffs(expand(den), name)
    if p is None or q is None or len(q) < 2:
        return None
    return p, q


def _rational_roots(q: tuple[Fraction, ...]) -> list[Fraction] | None:
    """ALL roots of q as distinct rationals, or None.  Deterministic
    candidate order: divisors ascending, positive before negative."""
    from math import gcd as _gcd
    coeffs = list(q)
    roots: list[Fraction] = []
    # strip roots at 0
    while coeffs[0] == 0:
        roots.append(Fraction(0))
        coeffs = coeffs[1:]
        if len(coeffs) == 1:
            break
    while len(coeffs) > 1:
        scale = 1
        for c in coeffs:
            scale = scale * c.denominator // _gcd(scale, c.denominator)
        ic = [int(c * scale) for c in coeffs]
        a0, an = abs(ic[0]), abs(ic[-1])
        if a0 == 0:
            return None  # repeated root at 0 — outside supported scope
        found = None
        for p_div in _divisors(a0):
            for q_div in _divisors(an):
                for s in (1, -1):
                    cand = Fraction(s * p_div, q_div)
                    if _poly_eval(coeffs, cand) == 0:
                        found = cand
                        break
                if found is not None:
                    break
            if found is not None:
                break
        if found is None:
            return None
        roots.append(found)
        coeffs = _synthetic_div(coeffs, found)
    if len(set(roots)) != len(roots):
        return None  # repeated roots — outside supported scope
    return sorted(roots)


def _divisors(n: int) -> list[int]:
    out = [d for d in range(1, n + 1) if n % d == 0]
    return out


def _poly_eval(coeffs, x_val: Fraction) -> Fraction:
    total = Fraction(0)
    for c in reversed(coeffs):
        total = total * x_val + c
    return total


def _synthetic_div(coeffs, root: Fraction):
    """coeffs low-to-high; divide by (x − root); remainder must be 0."""
    hi = list(reversed(coeffs))
    out = [hi[0]]
    for c in hi[1:]:
        out.append(c + out[-1] * root)
    assert out[-1] == 0
    return list(reversed(out[:-1]))


def _poly_long_div(p, q):
    """p / q → (quotient, remainder) low-to-high coefficient lists."""
    p = list(p)
    q = list(q)
    quo = [Fraction(0)] * max(1, len(p) - len(q) + 1)
    while len(p) >= len(q) and any(c != 0 for c in p):
        shift = len(p) - len(q)
        factor = p[-1] / q[-1]
        quo[shift] = factor
        for i, c in enumerate(q):
            p[shift + i] -= factor * c
        while p and p[-1] == 0:
            p.pop()
    return quo, (p or [Fraction(0)])


def _poly_to_expr(coeffs, name: str) -> Expr:
    x_ = (VAR, name)
    terms = [mul(from_fraction(c), pow_(x_, num(k))) for k, c in enumerate(coeffs) if c != 0]
    return add(*terms) if terms else ZERO


def _partial_fractions(f: Expr, name: str, L: Ledger | None, depth: int, *, top: bool) -> Expr | None:
    rf = _as_rational_function(f, name)
    if rf is None:
        return None
    p, q = rf
    if len(q) > 4:
        return None  # deg > 3 — outside supported scope
    x_ = (VAR, name)
    whole = ZERO
    if len(p) >= len(q):
        quo, rem = _poly_long_div(p, q)
        whole_expr = _poly_to_expr(quo, name)
        whole = _integrate(whole_expr, name, None, depth - 1)
        if L is not None and top:
            L.route("partial_fractions")
            L.rw(f"{render(f)}={render(whole_expr)}+({render(_poly_to_expr(rem, name))})/({render(_poly_to_expr(q, name))})")
        p = tuple(rem)
        top_emitted = True
    else:
        top_emitted = False
    roots = _rational_roots(q)
    if roots is None or len(roots) != len(q) - 1:
        return None
    if L is not None and top and not top_emitted:
        L.route("partial_fractions")
    qprime = [Fraction(k) * c for k, c in enumerate(q)][1:]
    residues = [(_poly_eval(p, r) / _poly_eval(qprime, r), r) for r in roots]
    if L is not None:
        lead = q[-1]
        factors = "".join(f"({name}−{_fr(r)})" if r >= 0 else f"({name}+{_fr(-r)})" for r in roots)
        lead_txt = "" if lead == 1 else f"{_fr(lead)}·"
        L.rw(f"{render(_poly_to_expr(q, name))}={lead_txt}{factors}")
        L.eval(", ".join(
            f"A{i + 1}=p({_fr(r)})/q′({_fr(r)})={_fr(A)}" for i, (A, r) in enumerate(residues)
        ))
        decomposition = " + ".join(
            f"{_coef_txt(A)}/({name}−{_fr(r)})" if r >= 0 else f"{_coef_txt(A)}/({name}+{_fr(-r)})"
            for A, r in residues
        )
        L.rw(f"{render(f)}={decomposition}" if not top_emitted else f"remainder={decomposition}")
    parts = [whole] if whole != ZERO else []
    for A, r in residues:
        term = mul(from_fraction(A), fun("ln", fun("abs", sub(x_, from_fraction(r)))))
        parts.append(term)
    result = add(*parts)
    if L is not None:
        L.eval(f"∫{render(f)} d{name}={render(result)}")
    return result


def _fr(f: Fraction) -> str:
    s = str(f)
    return s.replace("-", "−")


def _coef_txt(f: Fraction) -> str:
    """Residue as a fraction-slash-safe numerator: (−1/2)/(x+1), 3/(x−2)."""
    s = _fr(f)
    return f"({s})" if (f < 0 or f.denominator != 1) else s


# --------------------------------------------------------------------------
# Strategy 5: integration by parts (LIATE)
# --------------------------------------------------------------------------

_LIATE = {"L": 0, "I": 1, "A": 2, "T": 3, "E": 4}


def _classify(g: Expr, name: str) -> str | None:
    op = g[0]
    if op == FUN:
        if g[1] in ("ln", "log"):
            return "L"
        if g[1] in ("arcsin", "arccos", "arctan"):
            return "I"
        if g[1] in ("sin", "cos"):
            return "T"
        return None
    if op == POW:
        base, ex = g[1], g[2]
        if not contains_var(base, name) and contains_var(ex, name):
            return "E"
        if base[0] == VAR and ex[0] == NUM and ex[2] == 1 and ex[1] > 0:
            return "A"
        if base[0] == FUN and base[1] in ("ln",) and ex[0] == NUM:
            return "L"
        return None
    if op == VAR:
        return "A"
    if op == ADD:
        from .expr import poly_coeffs as _pc
        return "A" if _pc(g, name) is not None else None
    return None


def _by_parts(f: Expr, name: str, L: Ledger | None, depth: int, *, top: bool) -> Expr | None:
    coeff, core = _split_coeff(f)
    if core[0] == MUL:
        factors = list(core[1:])
    else:
        factors = [core]
    if len(factors) == 1:
        cls = _classify(factors[0], name)
        if cls not in ("L", "I"):
            return None
        u_f, dv_f = factors[0], ONE
    elif len(factors) == 2:
        c1, c2 = _classify(factors[0], name), _classify(factors[1], name)
        if c1 is None or c2 is None:
            return None
        if _LIATE[c1] <= _LIATE[c2]:
            u_f, dv_f = factors[0], factors[1]
        else:
            u_f, dv_f = factors[1], factors[0]
    else:
        return None
    try:
        v = _integrate(dv_f, name, None, depth - 1) if dv_f != ONE else (VAR, name)
    except LedgerError:
        return None
    du = derivative(u_f, name)
    v_du = mul(v, du)
    x_txt = name
    uv = mul(u_f, v)
    uv_txt = render(uv) if L is not None else ""
    if L is not None:
        if top:
            L.route("by_parts")
        L.eval(f"u={render(u_f)}, dv={render(dv_f)} d{x_txt}" if dv_f != ONE
               else f"u={render(u_f)}, dv=d{x_txt}")
        du_txt = f"d{x_txt}" if du == ONE else f"{render(du)} d{x_txt}"
        L.eval(f"du={du_txt}, v={render(v)}")
        L.rw("∫u dv=uv − ∫v du")
        L.rw(f"∫{render(core)} d{x_txt}={uv_txt} − ∫{render(v_du)} d{x_txt}")
    try:
        rest = _integrate(v_du, name, L, depth - 1)
    except LedgerError:
        return None
    combined = sub(uv, rest)
    from .expr import expand
    expanded = expand(combined)
    result = expand(mul(coeff, expanded)) if coeff != ONE else expanded
    if L is not None:
        rest_txt = f"({render(rest)})" if _needs_parens(rest) else render(rest)
        shown = f"{uv_txt} − {rest_txt}"
        expanded_txt = render(expanded)
        if shown != expanded_txt:
            L.eval(f"{shown}={expanded_txt}")
        if coeff != ONE and render(result) != f"{render(coeff)}·({expanded_txt})":
            L.eval(f"{render(coeff)}·({expanded_txt})={render(result)}")
    return result


# --------------------------------------------------------------------------
# Trig substitution (scope: ∫√(c² − u²) dx, u linear) and improper integrals
# --------------------------------------------------------------------------


def trig_sub_ledger(f: Expr, name: str = "x") -> tuple[Expr, Ledger]:
    """∫√(c² − x²) dx = (x/2)√(c² − x²) + (c²/2)·arcsin(x/c).

    The substitution x = c·sinθ is emitted explicitly; the pattern is fixed,
    so the trace shape is a pure function of the integrand."""
    if not (f[0] == POW and f[2] == HALF):
        raise NotIntegrable("trig_sub supports √(c² − x²) integrands only")
    base = f[1]
    if base[0] != ADD or len(base) != 3:
        raise NotIntegrable("trig_sub supports √(c² − x²) integrands only")
    t1, t2 = base[1], base[2]
    if t2[0] != NUM or t2[1] <= 0:
        raise NotIntegrable("trig_sub needs a positive constant c²")
    if not (t1[0] == MUL and t1[1] == NEG_ONE and t1[2] == (POW, (VAR, name), TWO)):
        raise NotIntegrable("trig_sub supports √(c² − x²) integrands only")
    c2 = t2
    c = sqrt(c2)
    if c[0] != NUM:
        raise NotIntegrable("c² must be a perfect square")
    x_ = (VAR, name)
    L = Ledger().route("trig_sub")
    ct, xt = render(c), name
    L.eval(f"{xt}={ct}sin(θ), d{xt}={ct}cos(θ) dθ")
    L.rw(f"√({render(base)})={ct}cos(θ)")
    L.rw(f"∫{render(f)} d{xt}={render(c2)}∫cos(θ)^2 dθ")
    L.rw("cos(θ)^2=(1 + cos(2θ))/2")
    L.eval(f"{render(c2)}(θ/2 + sin(2θ)/4)")
    L.sub(f"θ=arcsin({xt}/{ct}), sin(2θ)=2({xt}/{ct})√({render(base)})/{ct}")
    result = add(mul(HALF, x_, f), mul(HALF, c2, fun("arcsin", div(x_, c))))
    L.eval(f"∫{render(f)} d{xt}={render(result)}")
    return result, L


def improper_integral_ledger(f: Expr, a: Expr, name: str = "x") -> tuple[Expr, Ledger]:
    """∫_a^∞ f dx = lim_{t→∞} F(t) − F(a); the limit is computed by the
    limits module and must be finite."""
    from .limits import limit_at_infinity
    L = Ledger().route("improper_integral")
    F = _integrate(f, name, None, _MAX_DEPTH)
    L.eval(f"F({name})={render(F)}")
    lim = limit_at_infinity(F, name)
    if lim is None:
        raise NotIntegrable("F has no finite limit at ∞ this engine can certify")
    L.eval(f"lim_{{{name}→∞}} F({name})={render(lim)}")
    Fa = eval_at(F, name, a)
    L.eval(f"F({render(a)})={render(Fa)}")
    val = sub(lim, Fa)
    L.rw(f"{render(lim)}−({render(Fa)})={render(val)}" if _needs_parens(Fa)
         else f"{render(lim)}−{render(Fa)}={render(val)}")
    return val, L
