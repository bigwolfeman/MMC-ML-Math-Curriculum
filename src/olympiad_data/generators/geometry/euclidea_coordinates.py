"""Band-11 Euclidea-inspired coordinate siblings (GEOMETRY-VARIANTS-1 G4, G6-G9).

New material, not repairs (maintainer ruling R1: no old stage is edited). Each
question names its procedure (a centre through three points, a point of a
perpendicular bisector, a reflection, the parallelogram law, a shortest path by
reflection), so the trace shape is fixed by the question and only the numbers
vary (the pretraining contract).

| stage | lanes | family | fact |
|---|---|---|---|
| 11.20 | circumcentre_point, circumradius | G7, G7r | the circumcentre is the meet of two perpendicular bisectors |
| 11.21 | bisector_axis_point, bisector_membership | G6, G6v | P is on the perpendicular bisector of AB iff PA = PB |
| 11.22 | reflect_point_in_line | G9 | the mirror line is the perpendicular bisector of PP′ |
| 11.23 | parallelogram_other_diagonal, rhombus_side | G4, G4r | AC² + BD² = 2(AB² + BC²) |
| 11.24 | shortest_path_via_axis | G8 | PX + XQ = PX + XQ′ ≥ PQ′ (Heron) |

A trace writes every signed number in one form (`(−3)` inside an expression)
and every coefficient explicitly (`0x`, `1x`), so the line structure never
depends on a sign or a zero. Numeric checkers: ``olympiad_data.traces.
geometry_euclidea``. Tool-record lane blocks: ``docs/specs/02-track-b-
curriculum-and-rl/traces/band-09-11-geometry-siblings/euclidea-coordinates.md``.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction
from functools import lru_cache
from typing import List, Optional

from olympiad_data.generators.base import Problem
from olympiad_data.generators.geometry.euclidea_circles import _EuclideaBase
from olympiad_data.generators.geometry.euclidea_common import (
    choose,
    fmt_point,
    fmt_radical,
    line,
    math_line,
    pythagorean_triples,
    sibling_problem,
)
from olympiad_data.generators.geometry.strategy_common import fmt_frac, fmt_int, spin_question
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "CircumcentreGenerator",
    "PerpendicularBisectorGenerator",
    "ReflectionInLineGenerator",
    "ParallelogramLawGenerator",
    "HeronShortestPathGenerator",
    "BISECTOR_LABELS",
]

BISECTOR_LABELS = ("on perpendicular bisector", "not on perpendicular bisector")
_MAX_DRAWS = 1000


def par(value: int | Fraction) -> str:
    """A number as an operand: bare when a nonnegative integer, else in parentheses."""

    value = Fraction(value)
    text = fmt_frac(value)
    return text if value >= 0 and value.denominator == 1 else f"({text})"


def signed_term(coefficient: int | Fraction, name: str) -> str:
    """`+3x`, `−3x`, `+0x`: a non-leading term with its coefficient always written."""

    coefficient = Fraction(coefficient)
    sign = "−" if coefficient < 0 else "+"
    return f"{sign}{fmt_frac(abs(coefficient))}{name}"


def lead_term(coefficient: int | Fraction, name: str) -> str:
    return f"{fmt_frac(coefficient)}{name}"


def sq(value: int | Fraction) -> str:
    return f"{par(value)}^2"


def diff(a: int | Fraction, b: int | Fraction) -> str:
    """`a−b` with a negative b in parentheses: `3−(−2)`."""

    return f"{fmt_frac(a)}−{par(b)}"


def question_numbers(*values) -> set[Fraction]:
    return {Fraction(v) for v in values}


# ------------------------------------------------------------------ 11.20 circumcentre

@lru_cache(maxsize=None)
def _circle_vectors() -> dict[int, tuple[tuple[int, int], ...]]:
    """Lattice vectors of squared length m, 5 <= m <= 170, grouped by m."""

    out: dict[int, list[tuple[int, int]]] = {}
    for u in range(-13, 14):
        for v in range(-13, 14):
            m = u * u + v * v
            if 5 <= m <= 170:
                out.setdefault(m, []).append((u, v))
    return {m: tuple(vs) for m, vs in sorted(out.items())}


def _circumcentre_lines(A, B, C):
    """Two bisector equations and Cramer's rule, one transformation per line."""

    (xa, ya), (xb, yb), (xc, yc) = A, B, C
    a1, b1, c1 = 2 * (xb - xa), 2 * (yb - ya), xb * xb + yb * yb - xa * xa - ya * ya
    a2, b2, c2 = 2 * (xc - xb), 2 * (yc - yb), xc * xc + yc * yc - xb * xb - yb * yb
    det = a1 * b2 - b1 * a2
    nx, ny = c1 * b2 - b1 * c2, a1 * c2 - c1 * a2
    ox, oy = Fraction(nx, det), Fraction(ny, det)
    steps = [
        math_line(f"2({diff(xb, xa)})x+2({diff(yb, ya)})y={sq(xb)}+{sq(yb)}−{sq(xa)}−{sq(ya)}", "bisector_ab"),
        math_line(f"{lead_term(a1, 'x')}{signed_term(b1, 'y')}={fmt_int(c1)}", "simplify"),
        math_line(f"2({diff(xc, xb)})x+2({diff(yc, yb)})y={sq(xc)}+{sq(yc)}−{sq(xb)}−{sq(yb)}", "bisector_bc"),
        math_line(f"{lead_term(a2, 'x')}{signed_term(b2, 'y')}={fmt_int(c2)}", "simplify"),
        math_line(f"Δ={par(a1)}·{par(b2)}−{par(b1)}·{par(a2)}", "determinant"),
        math_line(f"Δ={fmt_int(det)}", "evaluate"),
        math_line(f"x=({par(c1)}·{par(b2)}−{par(b1)}·{par(c2)})/{par(det)}", "cramer_x"),
        math_line(f"x={fmt_int(nx)}/{par(det)}", "evaluate"),
        math_line(f"x={fmt_frac(ox)}", "divide"),
        math_line(f"y=({par(a1)}·{par(c2)}−{par(c1)}·{par(a2)})/{par(det)}", "cramer_y"),
        math_line(f"y={fmt_int(ny)}/{par(det)}", "evaluate"),
        math_line(f"y={fmt_frac(oy)}", "divide"),
    ]
    return steps, (ox, oy)


@GeneratorRegistry.register("circumcentre_lattice_11_20")
class CircumcentreGenerator(_EuclideaBase):
    """G7 / G7r: centre and radius of the circle through three lattice points."""

    family = "G7"

    @property
    def stage(self) -> str:
        return "11.20"

    @property
    def problem_types(self) -> List[str]:
        return ["circumcentre_point", "circumradius"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        lane = problem_type or choose(rng, self.problem_types)
        self._lane(lane)
        vectors = _circle_vectors()
        radii = tuple(vectors)
        for _ in range(_MAX_DRAWS):
            m = choose(rng, radii)
            ox, oy = rng.randint(-6, 6), rng.randint(-6, 6)
            picks = rng.sample(range(len(vectors[m])), 3)
            A, B, C = ((ox + vectors[m][i][0], oy + vectors[m][i][1]) for i in picks)
            k, rest = math.isqrt(m), m - math.isqrt(m) ** 2
            numbers = question_numbers(*A, *B, *C)
            # an integer radius equal to a stated coordinate would be a copyable number
            if lane == "circumradius" and rest == 0 and Fraction(k) in numbers:
                continue
            break
        else:
            raise RuntimeError("circumcentre sampler found no instance")
        pa, pb, pc = (fmt_point(*p) for p in (A, B, C))
        if lane == "circumcentre_point":
            question = spin_question(
                rng,
                f"Find the centre of the circle through $A={pa}$, $B={pb}$ and $C={pc}$.",
                f"A circle passes through $A={pa}$, $B={pb}$ and $C={pc}$. Compute its centre $O$.",
                f"Locate the circumcentre $O$ of the triangle with vertices $A={pa}$, $B={pb}$ and $C={pc}$.",
            )
            goal = "O=(x, y)"
        else:
            question = spin_question(
                rng,
                f"Find the radius of the circle through $A={pa}$, $B={pb}$ and $C={pc}$.",
                f"A circle passes through $A={pa}$, $B={pb}$ and $C={pc}$. Compute its radius $R$.",
                f"Find the circumradius $R$ of the triangle with vertices $A={pa}$, $B={pb}$ and $C={pc}$.",
            )
            goal = "R"
        derivation, (cx, cy) = _circumcentre_lines(A, B, C)
        steps = [
            line(f"given: A={pa}, B={pb}, C={pc}", "given"),
            line(f"goal: {goal}", "goal"),
            line("use: circumcenter_perpendicular_bisectors", "use_theorem"),
            line("fact: OA=OB=OC, OP^2=OQ^2⇔2(Q−P)·O=|Q|^2−|P|^2", "fact"),
            *derivation,
        ]
        if lane == "circumcentre_point":
            answer = fmt_point(cx, cy)
            steps.append(math_line(f"O={answer}", "result"))
            numeric = None
        else:
            dx, dy = A[0] - cx, A[1] - cy
            steps += [
                math_line(f"R^2=({diff(A[0], cx)})^2+({diff(A[1], cy)})^2", "distance"),
                math_line(f"R^2={fmt_frac(dx * dx)}+{fmt_frac(dy * dy)}", "square"),
                math_line(f"R^2={fmt_int(m)}", "add"),
                math_line(f"R=√{fmt_int(m)}", "root"),
                math_line(f"R={fmt_radical(m)}", "result"),
            ]
            answer = fmt_radical(m)
            numeric = math.sqrt(m)
        return sibling_problem(question=question, steps=steps, answer=answer, stage=self.stage,
                               problem_type=lane, numeric_answer=numeric)


# ------------------------------------------------------------------ 11.21 perpendicular bisector

def _expanded(a: int, b: int) -> str:
    """`(x−a)^2+b^2` expanded: `x^2−2ax+(a^2+b^2)`, every coefficient written."""

    return f"x^2{signed_term(-2 * a, 'x')}+{fmt_int(a * a + b * b)}"


@GeneratorRegistry.register("perpendicular_bisector_11_21")
class PerpendicularBisectorGenerator(_EuclideaBase):
    """G6 / G6v: the perpendicular bisector as the locus PA = PB."""

    family = "G6"

    @property
    def stage(self) -> str:
        return "11.21"

    @property
    def problem_types(self) -> List[str]:
        return ["bisector_axis_point", "bisector_membership"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        lane = problem_type or choose(rng, self.problem_types)
        self._lane(lane)
        if lane == "bisector_axis_point":
            return self._axis_point(rng, lane)
        return self._membership(rng, lane)

    def _axis_point(self, rng: random.Random, lane: str) -> Problem:
        for _ in range(_MAX_DRAWS):
            a1, a2, b1, b2 = (rng.randint(-9, 9) for _ in range(4))
            if a1 == b1:
                continue  # a vertical AB has a horizontal bisector: no single axis point
            x = Fraction(b1 * b1 + b2 * b2 - a1 * a1 - a2 * a2, 2 * (b1 - a1))
            if x in question_numbers(a1, a2, b1, b2, 0):
                continue  # the answer would be a number the question states
            break
        else:
            raise RuntimeError("bisector sampler found no instance")
        pa, pb = fmt_point(a1, a2), fmt_point(b1, b2)
        question = spin_question(
            rng,
            f"$A={pa}$ and $B={pb}$. Find $x$ such that $P=(x, 0)$ satisfies $PA=PB$.",
            f"The point $P=(x, 0)$ on the $x$-axis is equidistant from $A={pa}$ and $B={pb}$. Find $x$.",
            f"The perpendicular bisector of $AB$, where $A={pa}$ and $B={pb}$, meets the $x$-axis at $P=(x, 0)$. Compute $x$.",
        )
        k, r = 2 * (b1 - a1), (b1 * b1 + b2 * b2) - (a1 * a1 + a2 * a2)
        steps = [
            line(f"given: A={pa}, B={pb}, P=(x, 0)", "given"),
            line("goal: x", "goal"),
            line("use: perpendicular_bisector_locus", "use_theorem"),
            line("fact: P∈⊥AB⇔PA^2=PB^2", "fact"),
            math_line(f"(x−{par(a1)})^2+{sq(a2)}=(x−{par(b1)})^2+{sq(b2)}", "equal_distances"),
            math_line(f"{_expanded(a1, a2)}={_expanded(b1, b2)}", "expand"),
            math_line(f"{lead_term(-2 * a1, 'x')}+{fmt_int(a1 * a1 + a2 * a2)}={lead_term(-2 * b1, 'x')}+{fmt_int(b1 * b1 + b2 * b2)}", "cancel"),
            math_line(f"{lead_term(k, 'x')}={fmt_int(r)}", "collect"),
            math_line(f"x={fmt_frac(x)}", "result"),
        ]
        return sibling_problem(question=question, steps=steps, answer=fmt_frac(x), stage=self.stage,
                               problem_type=lane, numeric_answer=float(x))

    def _membership(self, rng: random.Random, lane: str) -> Problem:
        on = rng.randrange(2) == 0
        for _ in range(_MAX_DRAWS):
            a1, a2, b1, b2 = (rng.randint(-9, 9) for _ in range(4))
            if (a1, a2) == (b1, b2) or (a1 + b1) % 2 or (a2 + b2) % 2:
                continue
            dx, dy = b1 - a1, b2 - a2
            g = math.gcd(dx, dy)
            nx, ny = -dy // g, dx // g
            t = rng.choice([-3, -2, -1, 1, 2, 3])
            p1, p2 = (a1 + b1) // 2 + t * nx, (a2 + b2) // 2 + t * ny
            if not on:
                p1, p2 = (p1 + rng.choice([-1, 1]), p2) if rng.randrange(2) else (p1, p2 + rng.choice([-1, 1]))
            pa2 = (p1 - a1) ** 2 + (p2 - a2) ** 2
            pb2 = (p1 - b1) ** 2 + (p2 - b2) ** 2
            if (pa2 == pb2) != on or (p1, p2) in ((a1, a2), (b1, b2)) or max(abs(p1), abs(p2)) > 15:
                continue
            break
        else:
            raise RuntimeError("bisector membership sampler found no instance")
        pa, pb, pp = fmt_point(a1, a2), fmt_point(b1, b2), fmt_point(p1, p2)
        question = spin_question(
            rng,
            f"$A={pa}$, $B={pb}$ and $P={pp}$. Decide whether $P$ lies on the perpendicular bisector of $AB$.",
            f"Is $P={pp}$ on the perpendicular bisector of the segment from $A={pa}$ to $B={pb}$? Decide.",
            f"Decide whether the point $P={pp}$ lies on the perpendicular bisector of $AB$, where $A={pa}$ and $B={pb}$.",
        )
        relation = "=" if pa2 == pb2 else "≠"
        steps = [
            line(f"given: A={pa}, B={pb}, P={pp}", "given"),
            line("goal: P∈⊥AB", "goal"),
            line("use: perpendicular_bisector_locus", "use_theorem"),
            line("fact: P∈⊥AB⇔PA^2=PB^2", "fact"),
            math_line(f"PA^2=({diff(p1, a1)})^2+({diff(p2, a2)})^2", "distance"),
            math_line(f"PA^2={fmt_int((p1 - a1) ** 2)}+{fmt_int((p2 - a2) ** 2)}", "square"),
            math_line(f"PA^2={fmt_int(pa2)}", "add"),
            math_line(f"PB^2=({diff(p1, b1)})^2+({diff(p2, b2)})^2", "distance"),
            math_line(f"PB^2={fmt_int((p1 - b1) ** 2)}+{fmt_int((p2 - b2) ** 2)}", "square"),
            math_line(f"PB^2={fmt_int(pb2)}", "add"),
            line(f"check: {fmt_int(pa2)}{relation}{fmt_int(pb2)}", "compare"),
        ]
        answer = BISECTOR_LABELS[0] if pa2 == pb2 else BISECTOR_LABELS[1]
        return sibling_problem(question=question, steps=steps, answer=answer, stage=self.stage,
                               problem_type=lane, numeric_answer=None)


# ------------------------------------------------------------------ 11.22 reflection

_DIRECTIONS = ((1, 0), (0, 1), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1), (1, 3), (3, 1), (1, -3), (3, -1), (3, 4), (4, 3))


@GeneratorRegistry.register("reflection_in_line_11_22")
class ReflectionInLineGenerator(_EuclideaBase):
    """G9: reflect P in the line AB; H is the foot, P′ = 2H − P."""

    family = "G9"

    @property
    def stage(self) -> str:
        return "11.22"

    @property
    def problem_types(self) -> List[str]:
        return ["reflect_point_in_line"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        lane = self._lane(problem_type)
        for _ in range(_MAX_DRAWS):
            dx, dy = choose(rng, _DIRECTIONS)
            a1, a2 = rng.randint(-5, 5), rng.randint(-5, 5)
            k = rng.randint(1, 3)
            b1, b2 = a1 + k * dx, a2 + k * dy
            p1, p2 = rng.randint(-6, 6), rng.randint(-6, 6)
            u1, u2 = b1 - a1, b2 - a2
            v1, v2 = p1 - a1, p2 - a2
            if v1 * u2 - v2 * u1 == 0:
                continue  # P on the mirror line is its own image
            break
        else:
            raise RuntimeError("reflection sampler found no instance")
        dot, norm = v1 * u1 + v2 * u2, u1 * u1 + u2 * u2
        t = Fraction(dot, norm)
        h1, h2 = a1 + t * u1, a2 + t * u2
        q1, q2 = 2 * h1 - p1, 2 * h2 - p2
        pp, pa, pb = fmt_point(p1, p2), fmt_point(a1, a2), fmt_point(b1, b2)
        question = spin_question(
            rng,
            f"Reflect $P={pp}$ in the line through $A={pa}$ and $B={pb}$. Find the image $P'$.",
            f"Find the mirror image $P'$ of the point $P={pp}$ in the line $AB$, where $A={pa}$ and $B={pb}$.",
            f"The line through $A={pa}$ and $B={pb}$ is a mirror. Compute the reflection $P'$ of $P={pp}$.",
        )
        steps = [
            line(f"given: P={pp}, A={pa}, B={pb}", "given"),
            line("goal: P'", "goal"),
            line("use: reflection_perpendicular_bisector", "use_theorem"),
            line("fact: AB⊥PP', H=A+t(B−A), t=(P−A)·(B−A)/|B−A|^2, P'=2H−P", "fact"),
            math_line(f"B−A={fmt_point(u1, u2)}", "direction"),
            math_line(f"P−A={fmt_point(v1, v2)}", "offset"),
            math_line(f"t=({par(v1)}·{par(u1)}+{par(v2)}·{par(u2)})/({sq(u1)}+{sq(u2)})", "projection"),
            math_line(f"t={fmt_int(dot)}/{fmt_int(norm)}", "evaluate"),
            math_line(f"t={fmt_frac(t)}", "reduce"),
            math_line(f"H=({fmt_frac(a1)}+{par(t)}·{par(u1)}, {fmt_frac(a2)}+{par(t)}·{par(u2)})", "foot"),
            math_line(f"H={fmt_point(h1, h2)}", "evaluate"),
            math_line(f"P'=(2·{par(h1)}−{par(p1)}, 2·{par(h2)}−{par(p2)})", "double"),
            math_line(f"P'={fmt_point(q1, q2)}", "result"),
        ]
        return sibling_problem(question=question, steps=steps, answer=fmt_point(q1, q2), stage=self.stage,
                               problem_type=lane, numeric_answer=None)


# ------------------------------------------------------------------ 11.23 parallelogram law

@GeneratorRegistry.register("parallelogram_law_11_23")
class ParallelogramLawGenerator(_EuclideaBase):
    """G4 / G4r: the parallelogram law for the other diagonal and for a rhombus side."""

    family = "G4"

    @property
    def stage(self) -> str:
        return "11.23"

    @property
    def problem_types(self) -> List[str]:
        return ["parallelogram_other_diagonal", "rhombus_side"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        lane = problem_type or choose(rng, self.problem_types)
        self._lane(lane)
        if lane == "parallelogram_other_diagonal":
            return self._diagonal(rng, lane)
        return self._rhombus(rng, lane)

    def _diagonal(self, rng: random.Random, lane: str) -> Problem:
        for _ in range(_MAX_DRAWS):
            a, b = rng.randint(2, 15), rng.randint(2, 15)
            e = rng.randint(abs(a - b) + 1, a + b - 1)
            d_sq = 2 * a * a + 2 * b * b - e * e
            root = math.isqrt(d_sq)
            if d_sq == e * e:
                continue  # a rectangle: the other diagonal equals the given one
            if root * root == d_sq and root in (a, b, e):
                continue
            break
        else:
            raise RuntimeError("parallelogram sampler found no instance")
        question = spin_question(
            rng,
            f"Parallelogram $ABCD$ has $AB={a}$, $BC={b}$ and diagonal $AC={e}$. Find diagonal $BD$.",
            f"In parallelogram $ABCD$, $AB={a}$, $BC={b}$ and $AC={e}$. Compute the other diagonal $BD$.",
            f"The sides of parallelogram $ABCD$ are $AB={a}$ and $BC={b}$, and its diagonal $AC$ is ${e}$. How long is $BD$?",
        )
        steps = [
            line(f"given: parallelogram(ABCD), AB={a}, BC={b}, AC={e}", "given"),
            line("goal: BD", "goal"),
            line("use: parallelogram_law", "use_theorem"),
            line("fact: AC^2+BD^2=2(AB^2+BC^2)", "fact"),
            math_line(f"{e}^2+BD^2=2({a}^2+{b}^2)", "substitute"),
            math_line(f"{fmt_int(e * e)}+BD^2=2({fmt_int(a * a)}+{fmt_int(b * b)})", "square"),
            math_line(f"{fmt_int(e * e)}+BD^2={fmt_int(2 * (a * a + b * b))}", "evaluate"),
            math_line(f"BD^2={fmt_int(2 * (a * a + b * b))}−{fmt_int(e * e)}", "isolate"),
            math_line(f"BD^2={fmt_int(d_sq)}", "subtract"),
            math_line(f"BD=√{fmt_int(d_sq)}", "root"),
            math_line(f"BD={fmt_radical(d_sq)}", "result"),
        ]
        return sibling_problem(question=question, steps=steps, answer=fmt_radical(d_sq), stage=self.stage,
                               problem_type=lane, numeric_answer=math.sqrt(d_sq))

    def _rhombus(self, rng: random.Random, lane: str) -> Problem:
        p = rng.randint(1, 15)
        q = rng.choice([v for v in range(1, 16) if v != p])
        ac, bd, side_sq = 2 * p, 2 * q, p * p + q * q
        question = spin_question(
            rng,
            f"Rhombus $ABCD$ has diagonals $AC={ac}$ and $BD={bd}$. Find the side $AB$.",
            f"The diagonals of rhombus $ABCD$ are $AC={ac}$ and $BD={bd}$. Compute its side $AB$.",
            f"In rhombus $ABCD$, $AC={ac}$ and $BD={bd}$. How long is the side $AB$?",
        )
        steps = [
            line(f"given: rhombus(ABCD), AC={ac}, BD={bd}", "given"),
            line("goal: AB", "goal"),
            line("use: parallelogram_law", "use_theorem"),
            line("fact: AC^2+BD^2=2(AB^2+BC^2), AB=BC", "fact"),
            math_line(f"{ac}^2+{bd}^2=4AB^2", "substitute"),
            math_line(f"{fmt_int(ac * ac)}+{fmt_int(bd * bd)}=4AB^2", "square"),
            math_line(f"{fmt_int(ac * ac + bd * bd)}=4AB^2", "add"),
            math_line(f"AB^2={fmt_int(side_sq)}", "divide"),
            math_line(f"AB=√{fmt_int(side_sq)}", "root"),
            math_line(f"AB={fmt_radical(side_sq)}", "result"),
        ]
        return sibling_problem(question=question, steps=steps, answer=fmt_radical(side_sq), stage=self.stage,
                               problem_type=lane, numeric_answer=math.sqrt(side_sq))


# ------------------------------------------------------------------ 11.24 Heron's shortest path

@GeneratorRegistry.register("heron_shortest_path_11_24")
class HeronShortestPathGenerator(_EuclideaBase):
    """G8: the least PX + XQ over X on the x-axis, by reflecting Q."""

    family = "G8"

    @property
    def stage(self) -> str:
        return "11.24"

    @property
    def problem_types(self) -> List[str]:
        return ["shortest_path_via_axis"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        lane = self._lane(problem_type)
        pool = pythagorean_triples(100)
        for _ in range(_MAX_DRAWS):
            gap, height, hyp = choose(rng, pool)
            if rng.randrange(2):
                gap, height = height, gap
            y1 = rng.randint(1, height - 1)
            y2 = height - y1
            x1 = rng.randint(-6, 6)
            x2 = x1 + gap if rng.randrange(2) else x1 - gap
            if Fraction(hyp) in question_numbers(x1, y1, x2, y2):
                continue  # the least value would be a number the question states
            break
        else:
            raise RuntimeError("shortest-path sampler found no instance")
        xx = x1 + Fraction((x2 - x1) * y1, height)
        pp, qq = fmt_point(x1, y1), fmt_point(x2, y2)
        question = spin_question(
            rng,
            f"Point $X$ moves on the $x$-axis. For $P={pp}$ and $Q={qq}$, find the least value of $PX+XQ$.",
            f"For $P={pp}$ and $Q={qq}$, compute the minimum of $PX+XQ$ over all points $X$ of the $x$-axis.",
            f"A path runs from $P={pp}$ to a point $X$ on the $x$-axis and then to $Q={qq}$. Find the shortest possible length $PX+XQ$.",
        )
        steps = [
            line(f"given: P={pp}, Q={qq}, X∈x-axis", "given"),
            line("goal: min(PX+XQ)", "goal"),
            line("use: reflection_shortest_path", "use_theorem"),
            line(f"fact: Q'={fmt_point(x2, -y2)}, XQ=XQ', PX+XQ'≥PQ'", "fact"),
            math_line(f"PQ'^2=({diff(x2, x1)})^2+({diff(-y2, y1)})^2", "distance"),
            math_line(f"PQ'^2={fmt_int((x2 - x1) ** 2)}+{fmt_int((y1 + y2) ** 2)}", "square"),
            math_line(f"PQ'^2={fmt_int(hyp * hyp)}", "add"),
            math_line(f"PQ'=√{fmt_int(hyp * hyp)}", "root"),
            math_line(f"PQ'={fmt_int(hyp)}", "evaluate"),
            math_line(f"X=({fmt_int(x1)}+({diff(x2, x1)})·{y1}/{height}, 0)", "crossing"),
            math_line(f"X={fmt_point(xx, 0)}", "evaluate"),
            math_line(f"min=PQ'={fmt_int(hyp)}", "result"),
        ]
        return sibling_problem(question=question, steps=steps, answer=fmt_int(hyp), stage=self.stage,
                               problem_type=lane, numeric_answer=float(hyp))
