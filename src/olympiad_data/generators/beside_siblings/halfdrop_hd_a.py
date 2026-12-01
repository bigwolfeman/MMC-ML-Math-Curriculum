"""Half-drop siblings, agent HD-A (maintainer ruling 2026-09-27).

A *half drop* is a tool lane whose admission predicate (`exclude:` or
`degenerate:`) rejects more than half of the old stage's draws (lint L66,
REVIEW-2 M-14). The maintainer: "seed better shaped problems that are not just copying
but convey the same information. This is just bad data." Each generator below
is a NEW substage next to one such lane (the old stage is never edited, ruling
R1). It teaches the same mathematics, and every draw is good data by
construction: no template hides the trace shape, no answer is printed in the
question, and no wording differs by outcome.

| stage | beside | old lane | why the old draws were bad | what this sibling changes |
|---|---|---|---|---|
| 15.20 | 15.2 | `regular_graph_edges` | 77/149 draws had degree 0 or 2, so the answer was 0 or the printed vertex count (a copy); 31 (v, d) pairs in all | d >= 3 on 4-30 vertices; the handshake lemma asked in three directions (edges, vertices, degree) |
| 16.25 | 16.15 | `zero_construct` | 3 of 4 templates did not say which term is zero (85/126 draws): two traces per question; n was one of 5 squares | every template names the zero term and the domain; square and non-square n, answer (r, 0), (0, r) or no solution |
| 32.14 | 32.8 | `stage32_inverse(_edge)` | the invertible and the singular lanes used different wordings (352/400 draws): the question told the verdict | one bank of templates for both outcomes, drawn 50/50 |
| 25.21 | 25.12 | `second_root_descent` | 4 of 8 templates did not state the equation (a^2+b^2)/(ab+1)=k (210/400 draws); 8 instances in all | every template states the equation and names the flipped variable; flip in a or in b; chains to a < 10^9 |
| 25.22 | 25.14 | `core` | 3 of 4 templates printed N, the answer (303/400 draws) | no template prints N; 15 primes below 50, lists of 2-4 in the order drawn |

Every DSL answer is in the canonical sibling notation (STYLE.md §3.1). The
payload carries the drawn data; ``certification/oracles/beside_families_hd_a.py``
recomputes each answer with its own code.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction

from olympiad_data.core.types import Domain
from olympiad_data.generators.beside_siblings._common import (
    Draw,
    SiblingGenerator,
    fmt_int,
    fmt_q,
    par,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace

NO_SOLUTION = "no solution"
SINGULAR = "singular"


def _mat(m: list[list[Fraction | int]]) -> str:
    """STYLE §3.1 matrix `[[a, b], [c, d]]`."""
    return "[" + ", ".join("[" + ", ".join(fmt_q(v) for v in row) + "]" for row in m) + "]"


# ===================================================================== 15.20


def regular_pairs(v_min: int = 4, v_max: int = 30, d_min: int = 3) -> tuple[tuple[int, int], ...]:
    """Every (v, d) with a d-regular simple graph on v vertices, d >= d_min.

    A d-regular simple graph on v vertices exists iff d <= v - 1 and v·d is
    even (the circulant of strategy.md §9 F-6 builds one). d = 0 (answer 0)
    and d = 2 (answer v, a copy) are what made the old lane half-drop; d = 1
    (answer v/2) is left out for the same reason: the three lanes below then
    never answer a number the question prints."""
    return tuple((v, d) for v in range(v_min, v_max + 1) for d in range(d_min, v) if (v * d) % 2 == 0)


REGULAR_PAIRS = regular_pairs()

_EDGE_QUESTIONS = (
    ("vd", "A simple graph has {v} vertices, and every vertex has degree {d}. How many edges does it have?"),
    ("vd", "Find the number of edges of a simple graph on {v} vertices in which each vertex has degree {d}."),
    ("dv", "Every vertex of a simple graph has degree {d}, and the graph has {v} vertices. How many edges are there?"),
    ("vd", "Count the edges of a simple graph with {v} vertices that is {d}-regular."),
)
_VERTEX_QUESTIONS = (
    ("ed", "A simple graph has {e} edges, and every vertex has degree {d}. How many vertices does it have?"),
    ("de", "Every vertex of a simple graph has degree {d}, and the graph has {e} edges. Find the number of vertices."),
    ("de", "A simple graph is {d}-regular and has {e} edges. How many vertices does it have?"),
    ("ed", "How many vertices does a simple graph with {e} edges have if each vertex has degree {d}?"),
)
_DEGREE_QUESTIONS = (
    ("ve", "A simple graph has {v} vertices and {e} edges, and all its vertices have the same degree. What is that degree?"),
    ("ve", "In a simple graph with {v} vertices and {e} edges, every vertex has the same degree. Find it."),
    ("ev", "A regular simple graph has {e} edges on {v} vertices. What is the degree of each vertex?"),
    ("ev", "Find the common degree of the vertices of a regular simple graph with {e} edges and {v} vertices."),
)


@GeneratorRegistry.register("regular_graph_handshake_15_20")
class RegularGraphHandshakeGenerator(SiblingGenerator):
    STAGE = "15.20"
    BESIDE_OF = "15.2"
    DOMAIN = Domain.COMBINATORICS
    FAMILY = "regular_graph_handshake_15_20"
    LANES = (
        ("regular_edges", "_edges"),
        ("regular_vertices", "_vertices"),
        ("regular_degree", "_degree"),
    )

    @staticmethod
    def _draw_pair(rng: random.Random) -> tuple[int, int, int]:
        v, d = rng.choice(REGULAR_PAIRS)
        return v, d, v * d // 2

    def _edges(self, rng: random.Random) -> Draw:
        v, d, e = self._draw_pair(rng)
        order, template = rng.choice(_EDGE_QUESTIONS)
        q = template.format(v=v, d=d)
        s = v * d
        steps = (
            Trace(q, max_lines=8, strict_grounding=True)
            .given(f"simple graph, {v} vertices, each degree {d}")
            .goal("E")
            .route("handshake")
            .gate(f"{d}≤{v}−1 ✓; {v}·{d}={fmt_int(s)} even ✓")
            .use("handshake", f"Σdeg=2E → {fmt_int(s)}=2E")
            .eval(f"E={fmt_int(s)}÷2={fmt_int(e)}")
            .check(f"2·{fmt_int(e)}={fmt_int(s)}={v}·{d} ✓")
            .answer(fmt_int(e))
            .build()
        )
        return Draw(q, steps, fmt_int(e), ["edges", v, d], "edges", {"v": v, "d": d, "e": e, "order": order})

    def _vertices(self, rng: random.Random) -> Draw:
        v, d, e = self._draw_pair(rng)
        order, template = rng.choice(_VERTEX_QUESTIONS)
        q = template.format(e=e, d=d)
        s = 2 * e
        steps = (
            Trace(q, max_lines=8, strict_grounding=True)
            .given(f"simple graph, {fmt_int(e)} edges, each degree {d}")
            .goal("v")
            .route("handshake")
            .use("handshake", f"Σdeg=2E=2·{fmt_int(e)}={fmt_int(s)}")
            .eval(f"v·{d}={fmt_int(s)} → v={fmt_int(s)}÷{d}={v}")
            .check(f"{d}≤{v}−1 ✓; {v}·{d}={fmt_int(s)}=2·{fmt_int(e)} ✓")
            .answer(fmt_int(v))
            .build()
        )
        return Draw(q, steps, fmt_int(v), ["vertices", d, e], "vertices", {"v": v, "d": d, "e": e, "order": order})

    def _degree(self, rng: random.Random) -> Draw:
        v, d, e = self._draw_pair(rng)
        order, template = rng.choice(_DEGREE_QUESTIONS)
        q = template.format(v=v, e=e)
        s = 2 * e
        steps = (
            Trace(q, max_lines=8, strict_grounding=True)
            .given(f"simple graph, {v} vertices, {fmt_int(e)} edges, degrees equal")
            .goal("deg")
            .route("handshake")
            .use("handshake", f"Σdeg=2E=2·{fmt_int(e)}={fmt_int(s)}")
            .eval(f"{v}·deg={fmt_int(s)} → deg={fmt_int(s)}÷{v}={d}")
            .check(f"{d}≤{v}−1 ✓; {v}·{d}={fmt_int(s)}=2·{fmt_int(e)} ✓")
            .answer(fmt_int(d))
            .build()
        )
        return Draw(q, steps, fmt_int(d), ["degree", v, e], "degree", {"v": v, "d": d, "e": e, "order": order})


# ===================================================================== 16.25

ZERO_TERM_ROOT_MAX = 300

_ZERO_QUESTIONS = (
    "Find natural numbers x and y with x^2+y^2={n} and {z}=0. Answer (x, y), or no solution if there are none.",
    "Solve x^2+y^2={n} in natural numbers x, y with {z}=0; give (x, y) or no solution.",
    "In x^2+y^2={n}, set {z}=0. Which natural number {w} solves it? Answer (x, y), or no solution.",
    "Is x^2+y^2={n} solvable in natural numbers with {z}=0? Answer (x, y), or no solution.",
)


def zero_term_answer(n: int, zero: str) -> str:
    """(r, 0) or (0, r) when n = r^2, else no solution."""
    r = math.isqrt(n)
    if r * r != n:
        return NO_SOLUTION
    return f"({fmt_int(r)}, 0)" if zero == "y" else f"(0, {fmt_int(r)})"


@GeneratorRegistry.register("zero_term_square_16_25")
class ZeroTermSquareGenerator(SiblingGenerator):
    """n = r^2 or a non-square strictly between r^2 and (r+1)^2, r uniform in
    1..300, so square and non-square n have the same size distribution and the
    size of n tells nothing about the verdict."""

    STAGE = "16.25"
    BESIDE_OF = "16.15"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "zero_term_square_16_25"
    LANES = (("zero_term_square", "_zero_term_square"),)

    def _zero_term_square(self, rng: random.Random) -> Draw:
        square = rng.random() < 0.5
        zero = rng.choice(("y", "x"))
        other = "x" if zero == "y" else "y"
        r = rng.randint(1, ZERO_TERM_ROOT_MAX)
        n = r * r if square else r * r + rng.randint(1, 2 * r)
        q = rng.choice(_ZERO_QUESTIONS).format(n=fmt_int(n), z=zero, w=other)
        root = math.isqrt(n)
        eq = f"{other}²+0²" if zero == "y" else f"0²+{other}²"
        t = (
            Trace(q, max_lines=8, strict_grounding=True)
            .given(f"x²+y²={fmt_int(n)}, {zero}=0, x,y∈ℕ")
            .goal(f"{other}∈ℕ: {eq}={fmt_int(n)}")
            .route("two_squares")
            .sub(f"{zero}=0 → {other}²={fmt_int(n)}−0²={fmt_int(n)}")
            .eval(f"⌊√{fmt_int(n)}⌋={fmt_int(root)}")
        )
        answer = zero_term_answer(n, zero)
        if root * root == n:
            t = t.check(f"{fmt_int(root)}²={fmt_int(n)} ✓ → {other}={fmt_int(root)}")
        else:
            t = t.check(f"{fmt_int(root)}²={fmt_int(root * root)}<{fmt_int(n)}<{fmt_int((root + 1) ** 2)}=({fmt_int(root)}+1)² → no square ✓")
        steps = t.answer(answer).build()
        return Draw(q, steps, answer, [n, zero], "square" if square else "non_square",
                    {"n": n, "zero": zero})


# ===================================================================== 32.14

_INVERSE_QUESTIONS = (
    "Find the inverse of A = {A} over the rationals, or answer singular if A has no inverse.",
    "Let A = {A}. Give A⁻¹, or singular if A is not invertible.",
    "Compute A⁻¹ for the matrix A = {A}; answer singular when no inverse exists.",
    "Is A = {A} invertible? Give its inverse, or singular if it has none.",
    "Invert A = {A} over ℚ. If A has no inverse, the answer is singular.",
)

ENTRY_MAX = 9


def inverse_answer(a: list[list[int]]) -> str:
    """A⁻¹ in §3.1 matrix notation, or `singular`."""
    (p, q), (r, s) = a
    det = p * s - q * r
    if det == 0:
        return SINGULAR
    inv = [[Fraction(s, det), Fraction(-q, det)], [Fraction(-r, det), Fraction(p, det)]]
    return _mat(inv)


def _ri(rng: random.Random, lo: int, hi: int) -> int:
    return rng.randint(lo, hi)


@GeneratorRegistry.register("inverse_or_singular_32_14")
class InverseOrSingularGenerator(SiblingGenerator):
    """Half the draws are invertible (entries uniform in [−9, 9], det ≠ 0),
    half singular (rows s·(p, q) and t·(p, q), entries in [−9, 9], not the
    zero matrix). Both halves draw from one template bank."""

    STAGE = "32.14"
    BESIDE_OF = "32.8"
    DOMAIN = Domain.ALGEBRA
    FAMILY = "inverse_or_singular_32_14"
    LANES = (("inverse_or_singular", "_inverse_or_singular"),)

    @staticmethod
    def _singular(rng: random.Random) -> list[list[int]]:
        while True:
            p, q = _ri(rng, -ENTRY_MAX, ENTRY_MAX), _ri(rng, -ENTRY_MAX, ENTRY_MAX)
            if (p, q) == (0, 0):
                continue
            top = ENTRY_MAX // max(abs(p), abs(q))
            s, t = _ri(rng, -top, top), _ri(rng, -top, top)
            if (s, t) != (0, 0):
                return [[s * p, s * q], [t * p, t * q]]

    @staticmethod
    def _invertible(rng: random.Random) -> list[list[int]]:
        while True:
            a = [[_ri(rng, -ENTRY_MAX, ENTRY_MAX) for _ in range(2)] for _ in range(2)]
            if a[0][0] * a[1][1] - a[0][1] * a[1][0] != 0:
                return a

    def _inverse_or_singular(self, rng: random.Random) -> Draw:
        singular = rng.random() < 0.5
        a = self._singular(rng) if singular else self._invertible(rng)
        q = rng.choice(_INVERSE_QUESTIONS).format(A=_mat(a))
        (p, b), (c, d) = a
        det = p * d - b * c
        answer = inverse_answer(a)
        t = (
            Trace(q, max_lines=10, strict_grounding=True)
            .given(f"A={_mat(a)}")
            .goal("A⁻¹ or singular")
            .route("inverse")
            .eval(f"det={par(p)}·{par(d)}−{par(b)}·{par(c)}={fmt_int(p * d)}−{par(b * c)}={fmt_int(det)}")
        )
        if det == 0:
            t = t.gate("det=0 → singular")
            if (p, b) != (0, 0):
                j = 0 if p != 0 else 1
                k = Fraction(a[1][j], a[0][j])
                t = t.eval(f"k={par(a[1][j])}÷{par(a[0][j])}={fmt_q(k)}")
                t = t.check(f"R2={_grp(k)}·R1=[{fmt_q(k * p)}, {fmt_q(k * b)}]=[{fmt_int(c)}, {fmt_int(d)}] ✓")
            else:
                t = t.check("R1=[0, 0] → rows dependent ✓")
            steps = t.answer(answer).build()
            return Draw(q, steps, answer, a, "det=0" if (p, b) != (0, 0) else "det=0,R1=0", {"a": a})
        inv = [[Fraction(d, det), Fraction(-b, det)], [Fraction(-c, det), Fraction(p, det)]]
        t = (
            t.gate(f"det={fmt_int(det)}≠0 → invertible")
            .rw(f"adj(A)=[[{fmt_int(d)}, −{par(b)}], [−{par(c)}, {fmt_int(p)}]]=[[{fmt_int(d)}, {fmt_int(-b)}], [{fmt_int(-c)}, {fmt_int(p)}]]")
            .eval(f"A⁻¹ row 1=[{fmt_int(d)}÷{par(det)}, {fmt_int(-b)}÷{par(det)}]=[{fmt_q(inv[0][0])}, {fmt_q(inv[0][1])}]")
            .eval(f"A⁻¹ row 2=[{fmt_int(-c)}÷{par(det)}, {fmt_int(p)}÷{par(det)}]=[{fmt_q(inv[1][0])}, {fmt_q(inv[1][1])}]")
            .check(f"A·A⁻¹ diag=[{par(p)}·{_grp(inv[0][0])}+{par(b)}·{_grp(inv[1][0])}, "
                   f"{par(c)}·{_grp(inv[0][1])}+{par(d)}·{_grp(inv[1][1])}]=[1, 1] ✓")
        )
        steps = t.answer(answer).build()
        return Draw(q, steps, answer, a, "det≠0", {"a": a})


def _grp(x: Fraction) -> str:
    text = fmt_q(x)
    return text if text.isdigit() else f"({text})"


# ===================================================================== 25.21


def vieta_chain_pairs(a_max: int = 10**9, r_max: int = 40, depth_min: int = 4) -> tuple[tuple[int, int, int, int], ...]:
    """(r, a, b, a') with (a, b) = (s_i, s_{i-1}) consecutive on the chain
    s_0 = 0, s_1 = r, s_{n+1} = r^2 s_n - s_{n-1}, i >= depth_min, a < a_max.

    These are all the positive solutions of (a^2+b^2)/(ab+1) = k with a > b
    (IMO 1988/6: k = r^2 and the solutions are consecutive chain terms), so the
    instance space is small by nature: 46 pairs below 10^9. i >= 4 keeps the
    other root a' = s_{i-2} away from s_1 = r = √k, which the question's k
    would give away without the flip (the parent's rule, 25.12 docstring)."""
    out = []
    for r in range(2, r_max + 1):
        k = r * r
        seq = [0, r]
        while seq[-1] < a_max:
            seq.append(k * seq[-1] - seq[-2])
        for i in range(depth_min, len(seq)):
            if seq[i] < a_max:
                out.append((r, seq[i], seq[i - 1], seq[i - 2]))
    return tuple(out)


VIETA_PAIRS = vieta_chain_pairs()

# "{p}" is the (a, b) pair text; every template states the equation and names
# the variable whose root is flipped ("root in a" / "root in b").
_VIETA_QUESTIONS = (
    "(a, b) = ({a}, {b}) solves (a^2+b^2)/(ab+1)={k}. Fix {w} and find the other root in {v} of the quadratic in {v}.",
    "Assume (a, b) = ({a}, {b}) is the least-sum solution of (a^2+b^2)/(ab+1)={k}. Flip the root in {v}: which smaller {v} gives another solution?",
    "Vieta jumping on (a^2+b^2)/(ab+1)={k}: from the solution a={a}, b={b}, replace {v} by the other root in {v}. What is it?",
    "For (a^2+b^2)/(ab+1)={k} and its solution a={a}, b={b}, the quadratic in {v} has a second root in {v}. Find it.",
)


def vieta_other_root(a: int, b: int, k: int, var: str) -> int:
    """The other root of the quadratic in `var` through (a, b)."""
    return k * b - a if var == "a" else k * a - b


@GeneratorRegistry.register("vieta_root_flip_25_21")
class VietaRootFlipGenerator(SiblingGenerator):
    STAGE = "25.21"
    BESIDE_OF = "25.12"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "vieta_root_flip_25_21"
    LANES = (("vieta_root_flip", "_vieta_root_flip"),)

    def _vieta_root_flip(self, rng: random.Random) -> Draw:
        r, big, small, flipped = rng.choice(VIETA_PAIRS)
        k = r * r
        var = rng.choice(("a", "b"))
        fixed = "b" if var == "a" else "a"
        a, b = (big, small) if var == "a" else (small, big)
        q = rng.choice(_VIETA_QUESTIONS).format(a=fmt_int(a), b=fmt_int(b), k=fmt_int(k), v=var, w=fixed)
        other = vieta_other_root(a, b, k, var)
        assert other == flipped
        fx = small  # the fixed coordinate
        s = k * fx
        p = fx * fx - k
        steps = (
            Trace(q, max_lines=9, strict_grounding=True)
            .given(f"(a²+b²)/(ab+1)={fmt_int(k)}, a={fmt_int(a)}, b={fmt_int(b)}")
            .goal(f"other root {var}'≠{fmt_int(big)} in {var}")
            .route("vieta_jumping")
            .rw(f"{var}²−({fmt_int(k)}·{fixed}){var}+({fixed}²−{fmt_int(k)})=0")
            .eval(f"{fmt_int(k)}·{fmt_int(fx)}={fmt_int(s)}; {fmt_int(fx)}²−{fmt_int(k)}={fmt_int(fx * fx)}−{fmt_int(k)}={fmt_int(p)}")
            .use("vieta", f"{var}+{var}'={fmt_int(s)} → {var}'={fmt_int(s)}−{fmt_int(big)}={fmt_int(other)}")
            .check(f"{fmt_int(big)}·{fmt_int(other)}={fmt_int(p)}={fmt_int(fx)}²−{fmt_int(k)} ✓")
            .check(f"{var}'={fmt_int(other)}<{fmt_int(big)}={var} ✓")
            .answer(fmt_int(other))
            .build()
        )
        return Draw(q, steps, fmt_int(other), [r, big, var], f"flip_{var}",
                    {"a": a, "b": b, "k": k, "var": var})


# ===================================================================== 25.22

EUCLID_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)

_EUCLID_QUESTIONS = (
    "Suppose the primes {P} were all the primes. Find Euclid's number N, their product plus 1, and check that each of them leaves remainder 1 when dividing N.",
    "Euclid's argument for the prime list {P}: compute N = (their product) + 1 and show that N mod p = 1 for every p in the list.",
    "For the primes {P}, give the Euclid witness N = product + 1, and certify that N leaves remainder 1 modulo each listed prime.",
    "Assume the only primes are {P}. What is N = (product of the list) + 1? Show that each listed prime leaves remainder 1 on N.",
)


def euclid_number(primes: list[int]) -> int:
    return math.prod(primes) + 1


@GeneratorRegistry.register("euclid_witness_25_22")
class EuclidWitnessGenerator(SiblingGenerator):
    STAGE = "25.22"
    BESIDE_OF = "25.14"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "euclid_witness_25_22"
    LANES = (("euclid_witness", "_euclid_witness"),)

    def _euclid_witness(self, rng: random.Random) -> Draw:
        count = rng.choice((2, 3, 4))
        primes = rng.sample(EUCLID_PRIMES, count)
        product = math.prod(primes)
        n = product + 1
        plist = "[" + ", ".join(str(p) for p in primes) + "]"
        q = rng.choice(_EUCLID_QUESTIONS).format(P=plist)
        dots = "·".join(str(p) for p in primes)
        t = (
            Trace(q, max_lines=4 + 2 * count, strict_grounding=True)
            .given(f"primes={plist}; assume complete")
            .goal(f"N={dots}+1; N \\bmod p=1")
            .route("euclid")
        )
        running = primes[0]
        for p in primes[1:]:
            t = t.eval(f"{fmt_int(running)}·{p}={fmt_int(running * p)}")
            running *= p
        t = t.eval(f"N={fmt_int(product)}+1={fmt_int(n)}")
        for p in primes:
            t = t.check(f"{p}∣{fmt_int(product)} → {fmt_int(n)} \\bmod {p}=1 ✓")
        steps = t.answer(fmt_int(n)).build()
        return Draw(q, steps, fmt_int(n), list(primes), f"len{count}", {"primes": list(primes)})


__all__ = [
    "RegularGraphHandshakeGenerator",
    "ZeroTermSquareGenerator",
    "InverseOrSingularGenerator",
    "VietaRootFlipGenerator",
    "EuclidWitnessGenerator",
    "REGULAR_PAIRS",
    "VIETA_PAIRS",
    "EUCLID_PRIMES",
    "zero_term_answer",
    "inverse_answer",
    "vieta_other_root",
    "euclid_number",
]
