"""Bands 24-27 beside siblings (proof machinery), fork SIB-BESIDE-P2.

Requirements: ``docs/specs/02-track-b-curriculum-and-rl/traces/band-24-27-proof-machinery/proof-machinery.md``
§8. The old stages are never edited (maintainer ruling R1).

- 27.16 ``incidence_on_circle`` / ``incidence_foot`` / ``incidence_midpoint``
  (beside 27.2 ``on_circle``, ``foot``, ``midpoint``; §8 B-30, B-31, B-32).
  27.2 answers one fixed label per lane on every draw (81/81, 79/79, 72/72):
  the lane is read off the point names. Each sibling lane asks one yes-or-no
  question with its own template bank and draws both verdicts half the time,
  so the verdict is computed (a distance, a cross and a dot product, a sum).
- 25.16 ``least_composite_witness`` (beside 25.5; §8 B-5). 25.5 asks for "one
  composite value" and answers n = k, while every n ≡ 0, −1 (mod k) works.
  The sibling asks for the LEAST natural n with n² + b·n + k composite, a
  unique value. b is odd and k an odd prime, so n = 0 and the parity of
  n(n + b) never decide it; the witness is drawn uniformly from 1..6 (with b even, n = 1 is always even and composite).
- 26.15 ``smallest_prime_factor`` (beside 26.14; §8 B-9). 26.14's question
  prints the factor ("composite 455 jumps to its factor 5"). The sibling
  states only N = p·q (p the least prime factor, drawn uniformly over the
  primes up to 47) and asks for the smallest prime factor; the trace does the
  trial division.
- 26.16 ``vieta_integer_roots`` (beside 26.11; §8 B-7). 26.11 prints the roots
  and asks to verify Vieta. The sibling states x² − s·x + p = 0 and asks for
  the set of its integer roots; the trace finds them from the discriminant.
- 24.16 ``triangle_area2`` (beside 24.12; §8 B-3). 24.12 never states A and
  calls three points a cyclic quadrilateral. The sibling states A, B, C and asks
  for area2 = |det(B − A, C − A)| of a nondegenerate triangle.

Answers are in the canonical sibling notation (STYLE.md §3.1).
"""

from __future__ import annotations

import math
import random

from olympiad_data.core.types import Domain
from olympiad_data.generators.beside_siblings._common import (
    Draw,
    SiblingGenerator,
    fmt_int,
    fmt_pt,
    fmt_vec,
    par,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace


def _nz(rng: random.Random, lo: int, hi: int) -> int:
    while True:
        v = rng.randint(lo, hi)
        if v != 0:
            return v


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    return all(n % d for d in range(2, math.isqrt(n) + 1))


PRIMES_TO_47 = tuple(p for p in range(2, 48) if is_prime(p))


# =========================================================================
# 27.16 incidence verdicts
# =========================================================================

_CIRCLE_Q = (
    "Decide whether P={p} lies on the circle with center O={o} and r²={r2}.",
    "Is the point P={p} on the circle with center O={o} and squared radius r²={r2}?",
    "For O={o}, r²={r2} and P={p}, decide whether P is on the circle (O, r²).",
    "Does P={p} satisfy |PO|²=r² for the circle with center O={o}, r²={r2}?",
)
_FOOT_Q = (
    "For A={a}, B={b}, Q={q}, F={f}, decide whether F is the foot of the perpendicular from Q to line AB.",
    "Is F={f} the foot of the perpendicular from Q={q} to the line through A={a} and B={b}?",
    "Given A={a}, B={b}, Q={q} and F={f}, is F on line AB with QF perpendicular to AB?",
    "Decide whether F={f} is the foot of the perpendicular dropped from Q={q} onto line AB, where A={a}, B={b}.",
)
_MID_Q = (
    "For A={a}, B={b}, M={m}, decide whether M is the midpoint of AB.",
    "Is M={m} the midpoint of the segment from A={a} to B={b}?",
    "Given A={a}, B={b} and M={m}, decide whether M is the midpoint of AB.",
    "Does M={m} bisect the segment AB with A={a}, B={b}?",
)


def _pt(v) -> str:
    return fmt_vec(v)


@GeneratorRegistry.register("incidence_verdicts_27_16")
class IncidenceVerdictsGenerator(SiblingGenerator):
    STAGE = "27.16"
    BESIDE_OF = "27.2"
    DOMAIN = Domain.GEOMETRY
    FAMILY = "incidence_verdicts"
    LANES = (
        ("incidence_on_circle", "_on_circle"),
        ("incidence_foot", "_foot"),
        ("incidence_midpoint", "_midpoint"),
    )

    # ---------------------------------------------------------------- circle
    def _on_circle(self, rng: random.Random) -> Draw:
        on = rng.random() < 0.5
        o = [rng.randint(-9, 9), rng.randint(-9, 9)]
        while True:
            dx, dy = rng.randint(-9, 9), rng.randint(-9, 9)
            if (dx, dy) != (0, 0):
                break
        p = [o[0] + dx, o[1] + dy]
        d2 = dx * dx + dy * dy
        if on:
            r2 = d2
        elif rng.random() < 0.5:
            # a nearby squared radius
            while True:
                r2 = d2 + rng.choice([v for v in range(-6, 7) if v != 0])
                if r2 > 0:
                    break
        else:
            # another sum of two squares, so "r² is a sum of two squares" decides nothing
            while True:
                ex, ey = rng.randint(0, 9), rng.randint(0, 9)
                r2 = ex * ex + ey * ey
                if r2 > 0 and r2 != d2:
                    break
        label = "on_circle(P, O)" if r2 == d2 else "¬on_circle(P, O)"
        question = rng.choice(_CIRCLE_Q).format(p=_pt(p), o=_pt(o), r2=fmt_int(r2))
        t = (
            Trace(question, max_lines=8, strict_grounding=True)
            .given(f"O={_pt(o)}, r²={fmt_int(r2)}, P={_pt(p)}")
            .goal("|PO|²=r²?")
            .route("distance_formula")
            .eval(f"P−O=[{fmt_int(p[0])}−{par(o[0])}, {fmt_int(p[1])}−{par(o[1])}]=[{fmt_int(dx)}, {fmt_int(dy)}]")
            .eval(f"|PO|²={par(dx)}²+{par(dy)}²={fmt_int(dx * dx)}+{fmt_int(dy * dy)}={fmt_int(d2)}")
        )
        if r2 == d2:
            t = t.check(f"{fmt_int(d2)}={fmt_int(r2)} → on ✓")
        else:
            t = t.check(f"{fmt_int(d2)}≠{fmt_int(r2)} → off ✓")
        steps = t.answer(label).build()
        return Draw(question=question, steps=steps, answer=label, instance=[o, p, r2],
                    branch="on" if r2 == d2 else "off",
                    data={"o": o, "p": p, "r2": r2})

    # ---------------------------------------------------------------- foot
    def _foot(self, rng: random.Random) -> Draw:
        a = [rng.randint(-8, 8), rng.randint(-8, 8)]
        d = [_nz(rng, -4, 4), _nz(rng, -4, 4)]
        b = [a[0] + d[0], a[1] + d[1]]
        rot = [-d[1], d[0]]
        k = rng.randint(-3, 3)
        n = _nz(rng, -3, 3)
        f = [a[0] + k * d[0], a[1] + k * d[1]]
        roll = rng.random()
        if roll < 0.5:
            case = "foot"
            q = [f[0] + n * rot[0], f[1] + n * rot[1]]
        elif roll < 0.75:
            # F on AB, QF not perpendicular to AB
            case = "not_perp"
            e = _nz(rng, -2, 2)
            q = [f[0] + n * rot[0] + e * d[0], f[1] + n * rot[1] + e * d[1]]
        else:
            # QF perpendicular to AB, F off the line
            case = "off_line"
            j = _nz(rng, -2, 2)
            f = [f[0] + j * rot[0], f[1] + j * rot[1]]
            q = [f[0] + n * rot[0], f[1] + n * rot[1]]
        ab = [b[0] - a[0], b[1] - a[1]]
        af = [f[0] - a[0], f[1] - a[1]]
        qf = [q[0] - f[0], q[1] - f[1]]
        cross = af[0] * ab[1] - af[1] * ab[0]
        dot = qf[0] * ab[0] + qf[1] * ab[1]
        is_foot = cross == 0 and dot == 0
        label = "foot(F, Q, AB)" if is_foot else "¬foot(F, Q, AB)"
        question = rng.choice(_FOOT_Q).format(a=_pt(a), b=_pt(b), q=_pt(q), f=_pt(f))
        t = (
            Trace(question, max_lines=10, strict_grounding=True)
            .given(f"A={_pt(a)}, B={_pt(b)}, Q={_pt(q)}, F={_pt(f)}")
            .goal("F∈AB ∧ QF⊥AB?")
            .route("cross_dot")
            .eval(f"B−A=[{fmt_int(b[0])}−{par(a[0])}, {fmt_int(b[1])}−{par(a[1])}]=[{fmt_int(ab[0])}, {fmt_int(ab[1])}]")
            .eval(f"F−A=[{fmt_int(f[0])}−{par(a[0])}, {fmt_int(f[1])}−{par(a[1])}]=[{fmt_int(af[0])}, {fmt_int(af[1])}]")
            .eval(f"(F−A)×(B−A)={par(af[0])}·{par(ab[1])}−{par(af[1])}·{par(ab[0])}={fmt_int(cross)}")
            .eval(f"Q−F=[{fmt_int(q[0])}−{par(f[0])}, {fmt_int(q[1])}−{par(f[1])}]=[{fmt_int(qf[0])}, {fmt_int(qf[1])}]")
            .eval(f"(Q−F)·(B−A)={par(qf[0])}·{par(ab[0])}+{par(qf[1])}·{par(ab[1])}={fmt_int(dot)}")
        )
        rel1 = "=" if cross == 0 else "≠"
        rel2 = "=" if dot == 0 else "≠"
        t = t.check(f"{fmt_int(cross)}{rel1}0, {fmt_int(dot)}{rel2}0 → {'foot' if is_foot else 'not foot'} ✓")
        steps = t.answer(label).build()
        return Draw(question=question, steps=steps, answer=label, instance=[a, b, q, f],
                    branch=case, data={"a": a, "b": b, "q": q, "f": f})

    # ---------------------------------------------------------------- midpoint
    def _midpoint(self, rng: random.Random) -> Draw:
        parity = [rng.randint(0, 1), rng.randint(0, 1)]
        while True:
            a = [rng.randint(-9, 9) * 2 + parity[0], rng.randint(-9, 9) * 2 + parity[1]]
            b = [rng.randint(-9, 9) * 2 + parity[0], rng.randint(-9, 9) * 2 + parity[1]]
            if a != b:
                break
        m = [(a[0] + b[0]) // 2, (a[1] + b[1]) // 2]
        if rng.random() >= 0.5:
            while True:
                shift = [rng.randint(-3, 3), rng.randint(-3, 3)]
                if shift != [0, 0]:
                    break
            m = [m[0] + shift[0], m[1] + shift[1]]
        s = [a[0] + b[0], a[1] + b[1]]
        twom = [2 * m[0], 2 * m[1]]
        is_mid = s == twom
        label = "midpoint(M, A, B)" if is_mid else "¬midpoint(M, A, B)"
        question = rng.choice(_MID_Q).format(a=_pt(a), b=_pt(b), m=_pt(m))
        t = (
            Trace(question, max_lines=8, strict_grounding=True)
            .given(f"A={_pt(a)}, B={_pt(b)}, M={_pt(m)}")
            .goal("2M=A+B?")
            .route("midpoint_coordinates")
            .eval(f"A+B=[{fmt_int(a[0])}+{par(b[0])}, {fmt_int(a[1])}+{par(b[1])}]=[{fmt_int(s[0])}, {fmt_int(s[1])}]")
            .eval(f"2M=[2·{par(m[0])}, 2·{par(m[1])}]=[{fmt_int(twom[0])}, {fmt_int(twom[1])}]")
        )
        rel = "=" if is_mid else "≠"
        t = t.check(f"[{fmt_int(twom[0])}, {fmt_int(twom[1])}]{rel}[{fmt_int(s[0])}, {fmt_int(s[1])}] → "
                    f"{'midpoint' if is_mid else 'not midpoint'} ✓")
        steps = t.answer(label).build()
        return Draw(question=question, steps=steps, answer=label, instance=[a, b, m],
                    branch="mid" if is_mid else "off", data={"a": a, "b": b, "m": m})


# =========================================================================
# 25.16 least composite witness
# =========================================================================

_WITNESS_Q = (
    "Find the least natural number n for which {poly} is composite.",
    "The claim \"{poly} is prime for every natural n\" is false. Give the least natural n that refutes it.",
    "What is the smallest natural n such that {poly} is not prime?",
    "Refute \"{poly} is prime for all natural n\" by the least counterexample n.",
)
# The least witness is drawn uniformly from 1..WITNESS_MAX, then the instance
# uniformly among the (b, k) with that witness. Prime-rich quadratics are rare
# (b odd < 50, k an odd prime < 5000: witness 1 for 12,339 pairs, 6 for 63), so
# drawing (b, k) uniformly would answer 1 on three draws of four.
WITNESS_MAX = 6
_B_VALUES = tuple(range(1, 50, 2))
_K_PRIMES = tuple(p for p in range(3, 5000) if is_prime(p))
_POOL: dict[int, list[tuple[int, int]]] = {}


def witness_pool() -> dict[int, list[tuple[int, int]]]:
    if not _POOL:
        for b in _B_VALUES:
            for k in _K_PRIMES:
                w = least_witness(b, k)
                if 1 <= w <= WITNESS_MAX:
                    _POOL.setdefault(w, []).append((b, k))
    return _POOL


def poly_text(b: int, k: int) -> str:
    return f"n^2+{'' if b == 1 else b}n+{fmt_int(k)}"


def least_witness(b: int, k: int) -> int:
    n = 0
    while is_prime(n * n + b * n + k):
        n += 1
    return n


def _factor(v: int) -> tuple[int, int]:
    p = next(d for d in range(2, math.isqrt(v) + 1) if v % d == 0)
    return p, v // p


@GeneratorRegistry.register("least_composite_witness_25_16")
class LeastCompositeWitnessGenerator(SiblingGenerator):
    STAGE = "25.16"
    BESIDE_OF = "25.5"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "least_composite_witness"
    LANES = (("least_composite_witness", "_witness"),)

    def _witness(self, rng: random.Random) -> Draw:
        pool = witness_pool()
        w = rng.randint(1, WITNESS_MAX)
        b, k = rng.choice(pool[w])
        poly = poly_text(b, k)
        question = rng.choice(_WITNESS_Q).format(poly=f"${poly}$")
        bterm = "n" if b == 1 else f"{b}·n"
        t = (
            Trace(question, max_lines=WITNESS_MAX + 7, strict_grounding=False, extra_literals=(b, k))
            .given(f"f(n)=n²+{bterm}+{fmt_int(k)}, n∈ℕ")
            .goal("min{n : f(n)∉ℙ}")
            .route("least_counterexample")
        )
        for n in range(w):
            v = n * n + b * n + k
            t = t.eval(f"f({n})={n}²+{'' if b == 1 else f'{b}·'}{n}+{fmt_int(k)}={fmt_int(v)} ∈ ℙ")
        v = w * w + b * w + k
        p, q = _factor(v)
        t = t.eval(f"f({w})={w}²+{'' if b == 1 else f'{b}·'}{w}+{fmt_int(k)}={fmt_int(v)}={p}·{fmt_int(q)}")
        steps = t.check(f"f({w})={p}·{fmt_int(q)} ∉ ℙ, f(n)∈ℙ ∀n<{w} → n={w} ✓").answer(str(w)).build()
        return Draw(question=question, steps=steps, answer=str(w), instance=[b, k],
                    branch=f"w={w}", data={"b": b, "k": k})


# =========================================================================
# 26.15 smallest prime factor
# =========================================================================

_SPF_Q = (
    "Find the smallest prime factor of the composite number {n}.",
    "What is the least prime dividing {n}?",
    "The number {n} is composite. Give its smallest prime factor.",
    "Descend from the composite {n} to its smallest prime factor: which prime is it?",
)


@GeneratorRegistry.register("smallest_prime_factor_26_15")
class SmallestPrimeFactorGenerator(SiblingGenerator):
    STAGE = "26.15"
    BESIDE_OF = "26.14"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "smallest_prime_factor"
    LANES = (("smallest_prime_factor", "_spf"),)

    def _spf(self, rng: random.Random) -> Draw:
        p = rng.choice(PRIMES_TO_47)
        while True:
            q = rng.randint(p, 211)
            if all(q % r for r in PRIMES_TO_47 if r < p):
                break
        n = p * q
        question = rng.choice(_SPF_Q).format(n=fmt_int(n))
        t = (
            Trace(question, max_lines=len(PRIMES_TO_47) + 6, strict_grounding=False)
            .given(f"N={fmt_int(n)}")
            .goal("min{p∈ℙ : p∣N}")
            .route("trial_division")
        )
        for r in PRIMES_TO_47:
            if r == p:
                break
            t = t.eval(f"{fmt_int(n)} \\bmod {r}={n % r}≠0")
        t = t.eval(f"{fmt_int(n)}={p}·{fmt_int(q)} → {p}∣{fmt_int(n)}")
        steps = t.check(f"{p}∣{fmt_int(n)}, no prime <{p} divides → {p} ✓").answer(str(p)).build()
        return Draw(question=question, steps=steps, answer=str(p), instance=n, branch=f"p={p}",
                    data={"n": n})


# =========================================================================
# 26.16 integer roots by Vieta
# =========================================================================

_VIETA_Q = (
    "Use Vieta's formulas to find the set of integer roots of ${eq}$.",
    "Find all integer roots of ${eq}$.",
    "The monic quadratic ${eq}$ has integer roots. Give the set of its roots.",
    "Which integers x satisfy ${eq}$?",
)


def quad_text(s: int, p: int) -> str:
    return f"x^2-{s}x+{fmt_int(p)}=0"


@GeneratorRegistry.register("vieta_integer_roots_26_16")
class VietaIntegerRootsGenerator(SiblingGenerator):
    STAGE = "26.16"
    BESIDE_OF = "26.11"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "vieta_integer_roots"
    LANES = (("vieta_integer_roots", "_roots"),)

    def _roots(self, rng: random.Random) -> Draw:
        while True:
            r1, r2 = sorted((rng.randint(2, 60), rng.randint(2, 60)))
            if r1 != r2:
                break
        s, p = r1 + r2, r1 * r2
        disc = s * s - 4 * p
        d = math.isqrt(disc)
        eq = quad_text(s, p)
        question = rng.choice(_VIETA_Q).format(eq=eq)
        answer = "{" + f"{r1}, {r2}" + "}"
        steps = (
            Trace(question, max_lines=9, strict_grounding=True, extra_literals=(s, p, 4))
            .given(f"x²−{s}x+{fmt_int(p)}=0")
            .goal("{x∈ℤ : x²−" + f"{s}x+{fmt_int(p)}=0" + "}")
            .route("vieta")
            .eval(f"r₁+r₂={s}, r₁·r₂={fmt_int(p)}")
            .eval(f"Δ={s}²−4·{fmt_int(p)}={fmt_int(s * s)}−{fmt_int(4 * p)}={fmt_int(disc)}")
            .eval(f"√{fmt_int(disc)}={d}")
            .eval(f"r=({s}±{d})÷2 → r₁=({s}−{d})÷2={r1}, r₂=({s}+{d})÷2={r2}")
            .check(f"{r1}+{r2}={s}, {r1}·{r2}={fmt_int(p)} ✓")
            .answer(answer)
            .build()
        )
        return Draw(question=question, steps=steps, answer=answer, instance=[r1, r2], branch="distinct",
                    data={"s": s, "p": p})


# =========================================================================
# 24.16 triangle area2
# =========================================================================

_AREA_Q = (
    "For A={a}, B={b}, C={c}, compute area2=|det(B−A, C−A)|, twice the area of triangle ABC.",
    "Triangle ABC has A={a}, B={b}, C={c}. Give area2=|det(B−A, C−A)|.",
    "Given A={a}, B={b}, C={c}, find twice the area of triangle ABC as |det(B−A, C−A)|.",
    "Compute the nondegeneracy value area2=|det(B−A, C−A)| of the triangle with A={a}, B={b}, C={c}.",
)


@GeneratorRegistry.register("triangle_area2_24_16")
class TriangleArea2Generator(SiblingGenerator):
    STAGE = "24.16"
    BESIDE_OF = "24.12"
    DOMAIN = Domain.COMPETITION
    FAMILY = "triangle_area2"
    LANES = (("triangle_area2", "_area2"),)

    def _area2(self, rng: random.Random) -> Draw:
        while True:
            a, b, c = ([rng.randint(-9, 9), rng.randint(-9, 9)] for _ in range(3))
            u = [b[0] - a[0], b[1] - a[1]]
            v = [c[0] - a[0], c[1] - a[1]]
            det = u[0] * v[1] - u[1] * v[0]
            if det != 0:
                break
        area2 = abs(det)
        question = rng.choice(_AREA_Q).format(a=fmt_pt(a), b=fmt_pt(b), c=fmt_pt(c))
        steps = (
            Trace(question, max_lines=9, strict_grounding=True)
            .given(f"A={fmt_pt(a)}, B={fmt_pt(b)}, C={fmt_pt(c)}")
            .goal("area2=|det(B−A,C−A)|")
            .route("shoelace_det")
            .eval(f"B−A=({fmt_int(b[0])}−{par(a[0])}, {fmt_int(b[1])}−{par(a[1])})=({fmt_int(u[0])}, {fmt_int(u[1])})")
            .eval(f"C−A=({fmt_int(c[0])}−{par(a[0])}, {fmt_int(c[1])}−{par(a[1])})=({fmt_int(v[0])}, {fmt_int(v[1])})")
            .eval(f"det={par(u[0])}·{par(v[1])}−{par(u[1])}·{par(v[0])}={fmt_int(det)}")
            .eval(f"|{fmt_int(det)}|={area2}")
            .check(f"{area2}≠0 → nondegenerate ✓")
            .answer(str(area2))
            .build()
        )
        return Draw(question=question, steps=steps, answer=str(area2), instance=[a, b, c],
                    branch="det>0" if det > 0 else "det<0", data={"a": a, "b": b, "c": c})


# =========================================================================
# 26.18 Vieta root flip
# =========================================================================

_FLIP_Q = (
    "The pair (a, b)=({a}, {b}) satisfies $a^2+b^2-{k}ab={c}$. Flip a to the other root a' of this quadratic in a. "
    "Give the new pair (b, a').",
    "For $a^2+b^2-{k}ab={c}$ with the solution (a, b)=({a}, {b}), replace a by the second root a' of the quadratic in a "
    "and write the new pair as (b, a').",
    "Vieta-jump the solution (a, b)=({a}, {b}) of $a^2+b^2-{k}ab={c}$ in a: find a', and give the pair (b, a').",
    "(a, b)=({a}, {b}) solves $a^2+b^2-{k}ab={c}$. The quadratic in a has a second root a'. What is the pair (b, a')?",
)


@GeneratorRegistry.register("vieta_root_flip_26_18")
class VietaRootFlipGenerator(SiblingGenerator):
    """26.18 (beside 26.12; §8 B-8). 26.12 flips a root of (a²+b²)/(ab+1)=k,
    whose solutions lie on a few chains (about 50 pairs with moderate values),
    and its question names neither the new pair's order nor the measure. The
    sibling uses the same root-flip step on a² + b² − k·a·b = c (26.12's family
    is c = k), draws (b, a') with 0 ≤ a' < b and 2 ≤ k ≤ 9, sets a := k·b − a'
    and c := a'² + b² − k·a'·b, names the order (b, a'), and the trace shows the
    measure a + b dropping."""

    STAGE = "26.18"
    BESIDE_OF = "26.12"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "vieta_root_flip"
    LANES = (("vieta_root_flip", "_flip"),)

    def _flip(self, rng: random.Random) -> Draw:
        k = rng.randint(2, 9)
        b = rng.randint(2, 30)
        a2 = rng.randint(0, b - 1)
        a = k * b - a2
        c = a2 * a2 + b * b - k * a2 * b
        question = rng.choice(_FLIP_Q).format(a=a, b=b, k=k, c=fmt_int(c).replace("−", "-"))
        answer = fmt_pt((b, a2))
        steps = (
            Trace(question, max_lines=10, strict_grounding=True, extra_literals=(k, c))
            .given(f"a²+b²−{k}·a·b={fmt_int(c)}; (a,b)=({a},{b})")
            .goal(f"(b,a'): a'≠{a}, a'²+b²−{k}·a'·b={fmt_int(c)}")
            .route("vieta_jump")
            .rw(f"a²−{k}·{b}·a+({b}²−{par(c)})=0")
            .eval(f"a+a'={k}·{b}={k * b}")
            .eval(f"a'={k * b}−{a}={a2}")
            .check(f"{a}·{a2}={fmt_int(a * a2)}={b}²−{par(c)}={fmt_int(b * b - c)} ✓")
            .eval(f"a+b={a}+{b}={a + b} → b+a'={b}+{a2}={b + a2}")
            .answer(answer)
            .build()
        )
        return Draw(question=question, steps=steps, answer=answer, instance=[k, b, a2],
                    branch="a'=0" if a2 == 0 else "a'>0", data={"a": a, "b": b, "k": k, "c": c})
