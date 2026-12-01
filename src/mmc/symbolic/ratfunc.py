"""Rational-function normalisation: one expression → p(x)/q(x) in lowest terms.

Used where a structural rewrite leaves a compound quotient (Weierstrass
substitution, u-substitution residues).  Deterministic: polynomial arithmetic
over exact Fractions, Euclidean GCD with monic normalisation, denominator
normalised to positive leading coefficient.
"""

from __future__ import annotations

from fractions import Fraction

from .expr import (
    ADD, CONST, FUN, MUL, NUM, POW, VAR,
    Expr, ONE, ZERO, add, div, from_fraction, mul, num, pow_, var,
)

Poly = tuple  # low-to-high Fraction coefficients


def _trim(p: list[Fraction]) -> Poly:
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return tuple(p)


def _padd(a: Poly, b: Poly) -> Poly:
    n = max(len(a), len(b))
    return _trim([
        (a[i] if i < len(a) else Fraction(0)) + (b[i] if i < len(b) else Fraction(0))
        for i in range(n)
    ])


def _pmul(a: Poly, b: Poly) -> Poly:
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return _trim(out)


def _pdivmod(a: Poly, b: Poly) -> tuple[Poly, Poly]:
    a_l = list(a)
    quo = [Fraction(0)] * max(1, len(a_l) - len(b) + 1)
    while len(a_l) >= len(b) and any(c != 0 for c in a_l):
        shift = len(a_l) - len(b)
        f = a_l[-1] / b[-1]
        quo[shift] = f
        for i, c in enumerate(b):
            a_l[shift + i] -= f * c
        while len(a_l) > 1 and a_l[-1] == 0:
            a_l.pop()
        if all(c == 0 for c in a_l):
            a_l = [Fraction(0)]
            break
    return _trim(quo), _trim(a_l)


def _pgcd(a: Poly, b: Poly) -> Poly:
    while b != (Fraction(0),):
        _, r = _pdivmod(a, b)
        a, b = b, r
    # monic
    if a[-1] != 0 and a[-1] != 1:
        a = tuple(c / a[-1] for c in a)
    return a


_ZERO_P: Poly = (Fraction(0),)
_ONE_P: Poly = (Fraction(1),)


def _rat(e: Expr, name: str) -> tuple[Poly, Poly] | None:
    """(p, q) with e == p/q, or None when e is not rational in `name`."""
    op = e[0]
    if op == NUM:
        return (Fraction(e[1], e[2]),), _ONE_P
    if op == VAR:
        if e[1] == name:
            return (Fraction(0), Fraction(1)), _ONE_P
        return None
    if op == CONST or op == FUN:
        return None
    if op == ADD:
        p, q = _ZERO_P, _ONE_P
        for t in e[1:]:
            r = _rat(t, name)
            if r is None:
                return None
            tp, tq = r
            p = _padd(_pmul(p, tq), _pmul(tp, q))
            q = _pmul(q, tq)
        return p, q
    if op == MUL:
        p, q = _ONE_P, _ONE_P
        for f in e[1:]:
            r = _rat(f, name)
            if r is None:
                return None
            fp, fq = r
            p = _pmul(p, fp)
            q = _pmul(q, fq)
        return p, q
    if op == POW:
        ex = e[2]
        if ex[0] != NUM or ex[2] != 1:
            return None
        r = _rat(e[1], name)
        if r is None:
            return None
        p, q = r
        n = ex[1]
        if n < 0:
            p, q = q, p
            n = -n
        rp, rq = _ONE_P, _ONE_P
        for _ in range(n):
            rp = _pmul(rp, p)
            rq = _pmul(rq, q)
        return rp, rq
    return None


def _poly_to_expr(coeffs: Poly, name: str) -> Expr:
    x_ = (VAR, name)
    terms = [mul(from_fraction(c), pow_(x_, num(k))) for k, c in enumerate(coeffs) if c != 0]
    return add(*terms) if terms else ZERO


def equivalent(a: Expr, b: Expr, name: str) -> bool:
    """Semantic equality: canonical-form identity, or (for rational
    functions) a − b normalising to 0.  Used by the FTC self-checks, where
    d/dx Σ Aᵢ·ln|x−rᵢ| is a SUM of simple fractions while the integrand is
    their combined quotient."""
    if a == b:
        return True
    from .expr import sub as _sub
    diff = _sub(a, b)
    return ratsimp(diff, name) == ZERO


def ratsimp(e: Expr, name: str) -> Expr | None:
    """Normalise a rational expression to p/q in lowest terms (positive
    leading denominator coefficient).  None when e is not rational in name."""
    r = _rat(e, name)
    if r is None:
        return None
    p, q = r
    if p == _ZERO_P:
        return ZERO
    g = _pgcd(p, q)
    if len(g) > 1 or g[0] != 1:
        p, _ = _pdivmod(p, g)
        q, _ = _pdivmod(q, g)
    if q[-1] < 0:
        p = tuple(-c for c in p)
        q = tuple(-c for c in q)
    pe = _poly_to_expr(p, name)
    if q == _ONE_P:
        return pe
    return div(pe, _poly_to_expr(q, name))
