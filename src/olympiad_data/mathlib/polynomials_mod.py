"""Polynomial arithmetic over small finite fields."""

from __future__ import annotations

import itertools
from dataclasses import dataclass


Poly = tuple[int, ...]


@dataclass(frozen=True, slots=True)
class DivisionResult:
    quotient: Poly
    remainder: Poly


@dataclass(frozen=True, slots=True)
class DivisionStep:
    """One rung of polynomial long division, recorded for trace rendering.

    ``shift`` is the degree the quotient coefficient lands on; ``lead`` is the
    coefficient of the running remainder at ``shift + deg g`` BEFORE this step;
    ``coeff`` is ``lead * inv(lead g) mod p``. ``raw_subtractor`` is
    ``coeff * g`` shifted, with UNREDUCED products so a trace can show the
    integer product before the mod, and ``subtractor`` is its reduction. Every
    tuple is padded to ``len(f)`` so the running remainder keeps a fixed width
    from the first step to the last.
    """

    shift: int
    lead: int
    coeff: int
    raw_subtractor: Poly
    subtractor: Poly
    remainder_before: Poly
    remainder_after: Poly


@dataclass(frozen=True, slots=True)
class LongDivision:
    """Full record of ``f = q g + r`` over F_p: one step per degree of ``f``
    from ``deg f`` down to ``deg g``, including the degrees whose running lead
    is already zero (those emit ``coeff == 0``). Keeping the zero steps makes
    the step count a function of ``(deg f, deg g)`` alone, which a trace needs:
    the question states both degrees, so the trace shape is fixed by the
    question and never by an intermediate value.
    """

    p: int
    f: Poly
    g: Poly
    lead_g: int
    lead_g_inv: int
    steps: tuple[DivisionStep, ...]
    quotient: Poly
    remainder: Poly

    @property
    def quotient_padded(self) -> Poly:
        """Quotient with one slot per step, lowest degree first (no trim)."""
        width = max(1, len(self.steps))
        q = [0] * width
        for step in self.steps:
            q[step.shift] = step.coeff
        return tuple(q)


def normalize(poly: tuple[int, ...] | list[int], p: int) -> Poly:
    _check_prime_modulus(p)
    coeffs = tuple(int(c) % p for c in poly)
    if not coeffs:
        return (0,)
    last = len(coeffs) - 1
    while last > 0 and coeffs[last] == 0:
        last -= 1
    return coeffs[: last + 1]


def degree(poly: Poly, p: int) -> int:
    normalized = normalize(poly, p)
    return -1 if normalized == (0,) else len(normalized) - 1


def add(left: Poly, right: Poly, p: int) -> Poly:
    size = max(len(left), len(right))
    return normalize(tuple(_coeff(left, i) + _coeff(right, i) for i in range(size)), p)


def sub(left: Poly, right: Poly, p: int) -> Poly:
    size = max(len(left), len(right))
    return normalize(tuple(_coeff(left, i) - _coeff(right, i) for i in range(size)), p)


def mul(left: Poly, right: Poly, p: int) -> Poly:
    return normalize(tuple(sum(t) for t in convolution_terms(left, right)), p)


def scalar_mul(poly: Poly, scalar: int, p: int) -> Poly:
    return normalize(tuple(scalar * coeff for coeff in poly), p)


def long_division(f: Poly, g: Poly, p: int) -> LongDivision:
    """Long division of ``f`` by ``g`` over F_p with every step recorded.

    This is THE division algorithm of the module; :func:`divmod_poly` is its
    trimmed view, so a trace rendered from the steps can never disagree with
    the quotient and remainder the oracle certifies.
    """
    f = normalize(f, p)
    g = normalize(g, p)
    if g == (0,):
        raise ZeroDivisionError("polynomial division by zero")
    deg_f, deg_g = degree(f, p), degree(g, p)
    lead_g = g[deg_g]
    lead_g_inv = pow(lead_g, -1, p)
    width = len(f)
    remainder = list(f)
    steps: list[DivisionStep] = []
    for shift in range(deg_f - deg_g, -1, -1):
        before = tuple(remainder)
        lead = before[shift + deg_g]
        coeff = (lead * lead_g_inv) % p
        raw = [0] * width
        for i, c in enumerate(g):
            raw[shift + i] = coeff * c
        raw_t = tuple(raw)
        sub_t = tuple(v % p for v in raw)
        remainder = [(a - b) % p for a, b in zip(before, sub_t)]
        steps.append(
            DivisionStep(
                shift=shift,
                lead=lead,
                coeff=coeff,
                raw_subtractor=raw_t,
                subtractor=sub_t,
                remainder_before=before,
                remainder_after=tuple(remainder),
            )
        )
    q = [0] * max(1, deg_f - deg_g + 1)
    for step in steps:
        q[step.shift] = step.coeff
    return LongDivision(
        p=p,
        f=f,
        g=g,
        lead_g=lead_g,
        lead_g_inv=lead_g_inv,
        steps=tuple(steps),
        quotient=normalize(tuple(q), p),
        remainder=normalize(tuple(remainder), p),
    )


def divmod_poly(f: Poly, g: Poly, p: int) -> DivisionResult:
    division = long_division(f, g, p)
    return DivisionResult(quotient=division.quotient, remainder=division.remainder)


def convolution_terms(left: Poly, right: Poly) -> tuple[tuple[int, ...], ...]:
    """Per-coefficient product lists of ``left * right`` over the integers.

    Entry ``k`` holds every ``a_i * b_j`` with ``i + j == k`` in ``(i, j)``
    order, unreduced and unsummed, so a trace can print ``8+30`` before ``38``
    before ``38 mod 7``. :func:`mul` is the reduced sum of these terms.
    """
    terms: list[list[int]] = [[] for _ in range(len(left) + len(right) - 1)]
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            terms[i + j].append(a * b)
    return tuple(tuple(t) for t in terms)


def evaluate(poly: Poly, x: int, p: int) -> int:
    total = 0
    power = 1
    for coeff in normalize(poly, p):
        total = (total + coeff * power) % p
        power = (power * x) % p
    return total


def is_irreducible(poly: Poly, p: int) -> bool:
    poly = normalize(poly, p)
    d = degree(poly, p)
    if d <= 0:
        return False
    if d == 1:
        return True
    if d in {2, 3}:
        return all(evaluate(poly, x, p) != 0 for x in range(p))
    for factor_degree in range(1, d // 2 + 1):
        for coeffs in itertools.product(range(p), repeat=factor_degree):
            candidate = normalize(coeffs + (1,), p)
            if divmod_poly(poly, candidate, p).remainder == (0,):
                return False
    return True


def mod_reduce(poly: Poly, modulus: Poly, p: int) -> Poly:
    return divmod_poly(poly, modulus, p).remainder


def quotient_multiply(left: Poly, right: Poly, modulus: Poly, p: int) -> Poly:
    if not is_irreducible(modulus, p):
        raise ValueError("finite-field quotient requires an irreducible modulus")
    return mod_reduce(mul(left, right, p), modulus, p)


def format_poly(poly: Poly, p: int) -> str:
    terms: list[str] = []
    for power, coeff in enumerate(normalize(poly, p)):
        if coeff == 0:
            continue
        if power == 0:
            term = str(coeff)
        elif power == 1:
            term = "x" if coeff == 1 else f"{coeff}x"
        else:
            term = f"x^{power}" if coeff == 1 else f"{coeff}x^{power}"
        terms.append(term)
    return "0" if not terms else "+".join(reversed(terms))


def _coeff(poly: Poly, index: int) -> int:
    return poly[index] if index < len(poly) else 0


def _check_prime_modulus(p: int) -> None:
    if p < 2:
        raise ValueError("finite field modulus must be prime")
    for divisor in range(2, int(p ** 0.5) + 1):
        if p % divisor == 0:
            raise ValueError("finite field modulus must be prime")
