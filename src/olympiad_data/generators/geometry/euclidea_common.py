"""Shared instance pools and notation for the Euclidea-inspired geometry siblings.

Design: ``docs/specs/02-track-b-curriculum-and-rl/traces/GEOMETRY-VARIANTS-1.md``.
The families G1-G12 of that file are sibling stages in bands 9-11. This module
holds what more than one family needs, so the generators, the trace checkers
(``olympiad_data.traces.geometry_euclidea``) and the tests read one copy:

- integer pools (Pythagorean triples, 60-degree Eisenstein triples, Heronian
  triangles), built once and cached;
- exact helpers (simplest radical form of an integer square root);
- the canonical sibling answer notation (STYLE.md §3.1): U+2212 minus, `p/q`
  in lowest terms, `(a, b)` tuples, `k√m` radicals;
- the ``Problem`` builder every family uses.

Every draw takes the caller's ``random.Random``; nothing here reads the global
``random`` module.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction
from functools import lru_cache
from typing import Sequence

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ReasoningStep
from olympiad_data.generators.geometry.strategy_common import fmt_frac, fmt_int

from olympiad_data.core.text_norm import RENDER_MINUS as MINUS  # noqa: E402

__all__ = [
    "MINUS",
    "eisenstein_triples",
    "fmt_point",
    "fmt_radical",
    "fmt_signed_square",
    "heronian_triangles",
    "line",
    "math_line",
    "pythagorean_triples",
    "simplest_radical",
    "sibling_problem",
]


@lru_cache(maxsize=None)
def pythagorean_triples(max_c: int) -> tuple[tuple[int, int, int], ...]:
    """Every integer right triangle (a, b, c) with a < b < c <= max_c."""

    triples = []
    for c in range(5, max_c + 1):
        for a in range(3, c):
            b_sq = c * c - a * a
            b = math.isqrt(b_sq)
            if b * b == b_sq and a < b:
                triples.append((a, b, c))
    return tuple(triples)


@lru_cache(maxsize=None)
def eisenstein_triples(max_c: int) -> tuple[tuple[int, int, int], ...]:
    """Ordered (b, c, a) with b != c and a*a = b*b - b*c + c*c, all <= max_c.

    These are the integer triangles with a 60-degree angle between the sides b
    and c; a is the side opposite the angle. Both orders of (b, c) are listed.
    """

    triples = []
    for b in range(1, max_c + 1):
        for c in range(1, max_c + 1):
            if b == c:
                continue
            a_sq = b * b - b * c + c * c
            a = math.isqrt(a_sq)
            if a * a == a_sq and a <= max_c:
                triples.append((b, c, a))
    return tuple(triples)


@lru_cache(maxsize=None)
def heronian_triangles(max_side: int) -> tuple[tuple[int, int, int], ...]:
    """Every triangle a <= b <= c <= max_side with integer sides and integer area."""

    triangles = []
    for a in range(1, max_side + 1):
        for b in range(a, max_side + 1):
            for c in range(b, min(a + b, max_side + 1)):
                perimeter = a + b + c
                if perimeter % 2:
                    continue
                s = perimeter // 2
                area_sq = s * (s - a) * (s - b) * (s - c)
                area = math.isqrt(area_sq)
                if area > 0 and area * area == area_sq:
                    triangles.append((a, b, c))
    return tuple(triangles)


def simplest_radical(n: int) -> tuple[int, int]:
    """Return (k, m) with n = k*k*m and m square-free (n >= 1)."""

    if n < 1:
        raise ValueError(f"simplest_radical needs a positive integer, got {n}")
    k = 1
    for d in range(math.isqrt(n), 1, -1):
        if n % (d * d) == 0:
            k = d
            break
    return k, n // (k * k)


def fmt_radical(n: int) -> str:
    """√n in canonical sibling notation: `12`, `√21`, `2√21` (n >= 1)."""

    k, m = simplest_radical(n)
    if m == 1:
        return fmt_int(k)
    if k == 1:
        return f"√{fmt_int(m)}"
    return f"{fmt_int(k)}√{fmt_int(m)}"


def fmt_point(x: int | Fraction, y: int | Fraction) -> str:
    """A point or an ordered pair in sibling notation: `(3, −2)`, `(19/8, 0)`."""

    return f"({fmt_frac(x)}, {fmt_frac(y)})"


def fmt_signed_square(value: int | Fraction) -> str:
    """`v^2` for v >= 0 and `(−v)^2` for v < 0, as a trace term."""

    text = fmt_frac(value)
    return f"({text})^2" if Fraction(value) < 0 else f"{text}^2"


def line(content: str, operation: str) -> ReasoningStep:
    """A prefixed DSL line (`given:`, `goal:`, `use:`, `fact:`, `check:`, ...)."""

    return ReasoningStep(content=content, operation=operation)


def math_line(content: str, operation: str) -> ReasoningStep:
    """One equation line of the trace, wrapped in `$...$` as the stage 9-11 grammar requires."""

    return ReasoningStep(content=f"${content}$", operation=operation)


def sibling_problem(
    *,
    question: str,
    steps: Sequence[ReasoningStep],
    answer: str,
    stage: str,
    problem_type: str,
    numeric_answer: float | None,
) -> Problem:
    """The one ``Problem`` shape of every Euclidea sibling stage.

    ``symbolic_answer`` equals the answer text, as in the other band 9-11
    generators, so the certifier's symbolic check reads the same string the
    grader reads.
    """

    return Problem(
        question_template=question,
        steps=tuple(steps),
        answer=answer,
        stage=stage,
        domain=Domain.GEOMETRY,
        problem_type=problem_type,
        difficulty=1.0,
        spin_slots={},
        numeric_answer=numeric_answer,
        symbolic_answer=answer,
    )


def choose(rng: random.Random, pool: Sequence):
    """One element of a non-empty pool, drawn from the caller's generator."""

    if not pool:
        raise ValueError("cannot draw from an empty instance pool")
    return pool[rng.randrange(len(pool))]
