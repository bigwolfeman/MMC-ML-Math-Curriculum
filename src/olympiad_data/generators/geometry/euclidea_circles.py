"""Band-10 Euclidea-inspired circle siblings (GEOMETRY-VARIANTS-1 G1, G2, G3, G10, G11, G12).

New material, not repairs: no old stage is edited (maintainer ruling R1). Each
substage is one family with one lane and one trace shape, so the question
fixes the trace (the pretraining contract): the question names the theorem's
configuration, the trace applies it, and only the numbers vary.

| stage | family | fact | beside_of |
|---|---|---|---|
| 10.14 | G1 | tangent ⟂ radius: PT² = OP² − r² | None (placed after 10.5) |
| 10.15 | G2 | the centre-to-midpoint segment is ⟂ to the chord | None (placed after 10.13) |
| 10.16 | G3 | Thales: the angle in a semicircle is right | None (placed after 10.1) |
| 10.17 | G10 | equal tangents from a vertex: AF = s − BC | None (placed after 10.6) |
| 10.18 | G12 | ∠ACB is right iff CA·CB = 0 (verdict) | None (placed after 10.1) |
| 10.19 | G11 | intersecting chords, PA·PB = PC·PD | None (the faithful tool record 10.4 lacks; 10.4 itself is not defective in the DSL) |

The trace checkers that recompute each answer from the ``given:`` line live in
``olympiad_data.traces.geometry_euclidea`` (the stage 9-11 certification
path). Tool-record lane blocks: ``docs/specs/02-track-b-curriculum-and-rl/
traces/band-09-11-geometry-siblings/euclidea-circles.md``.
"""

from __future__ import annotations

import random
from functools import lru_cache
from typing import List, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.geometry.euclidea_common import (
    choose,
    fmt_point,
    heronian_triangles,
    line,
    math_line,
    pythagorean_triples,
    sibling_problem,
)
from olympiad_data.generators.geometry.strategy_common import fmt_int, spin_question
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "TangentLengthPowerGenerator",
    "ChordMidpointDistanceGenerator",
    "ThalesDiameterGenerator",
    "IncircleTangentLengthGenerator",
    "RightAngleDotProductGenerator",
    "IntersectingChordsGenerator",
    "RIGHT_ANGLE_LABELS",
    "RIGHT_TRIANGLE_MAX_HYPOTENUSE",
    "HERONIAN_MAX_SIDE",
]

# Hypotenuse bound of the Pythagorean pool of G1-G3: 165 triples, 330 ordered
# instances per family (measured distinct instances over seeds 1-400 are in the
# family trace file). The largest trace number is 250² = 62,500.
RIGHT_TRIANGLE_MAX_HYPOTENUSE = 250
# Side bound of the Heronian pool of G10: 93 triangles before orderings.
HERONIAN_MAX_SIDE = 50


class _EuclideaBase(ProblemGenerator):
    """One lane per substage; ``beside_of`` names the old stage a repair would replace."""

    beside_of: Optional[str] = None
    family: str = ""

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    def generate_reasoning(self, problem_data):
        raise NotImplementedError(f"{type(self).__name__} builds its trace inside generate()")

    def _lane(self, problem_type: Optional[str]) -> str:
        lanes = self.problem_types
        if problem_type is not None and problem_type not in lanes:
            raise ValueError(f"{type(self).__name__} has no lane {problem_type!r}; lanes are {lanes}")
        return problem_type or lanes[0]


def _right_triangle(rng: random.Random) -> tuple[int, int, int]:
    """(leg_given, leg_asked, hypotenuse) from the pool, legs in either order."""

    a, b, c = choose(rng, pythagorean_triples(RIGHT_TRIANGLE_MAX_HYPOTENUSE))
    if rng.randrange(2):
        a, b = b, a
    return a, b, c


def _square_root_lines(name: str, big: int, small: int, result_sq: int, result: int, first: str) -> list:
    """`name² = big² − small²`, its substitution, the subtraction, the root."""

    return [
        math_line(first, "relation"),
        math_line(f"{name}^2={fmt_int(big)}^2−{fmt_int(small)}^2", "substitute"),
        math_line(f"{name}^2={fmt_int(big * big)}−{fmt_int(small * small)}", "square"),
        math_line(f"{name}^2={fmt_int(result_sq)}", "subtract"),
        math_line(f"{name}=√{fmt_int(result_sq)}", "root"),
        math_line(f"{name}={fmt_int(result)}", "result"),
    ]


@GeneratorRegistry.register("tangent_length_power_10_14")
class TangentLengthPowerGenerator(_EuclideaBase):
    """G1: the tangent length from an external point, PT² = OP² − r²."""

    family = "G1"

    @property
    def stage(self) -> str:
        return "10.14"

    @property
    def problem_types(self) -> List[str]:
        return ["tangent_length_from_point"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        lane = self._lane(problem_type)
        radius, tangent, distance = _right_triangle(rng)
        r, d = fmt_int(radius), fmt_int(distance)
        question = spin_question(
            rng,
            f"From a point $P$ outside a circle with centre $O$ and radius ${r}$, $OP={d}$. The tangent from $P$ touches the circle at $T$. Find $PT$.",
            f"A circle has centre $O$ and radius ${r}$. Point $P$ satisfies $OP={d}$, and $PT$ is tangent to the circle at $T$. Compute the tangent length $PT$.",
            f"$PT$ is tangent at $T$ to the circle with centre $O$ and radius ${r}$. If $OP={d}$, how long is $PT$?",
            f"Point $P$ is at distance ${d}$ from the centre $O$ of a circle of radius ${r}$. The line $PT$ touches the circle at $T$. Find $PT$.",
        )
        steps = [
            line(f"given: circle(O,r={r}), OP={d}, tangent(PT,T)", "given"),
            line("goal: PT", "goal"),
            line("use: tangent_radius_power", "use_theorem"),
            line("fact: OT⊥PT, OT=r", "fact"),
            *_square_root_lines("PT", distance, radius, tangent * tangent, tangent, "PT^2=OP^2−OT^2"),
        ]
        return sibling_problem(question=question, steps=steps, answer=fmt_int(tangent), stage=self.stage,
                               problem_type=lane, numeric_answer=float(tangent))


@GeneratorRegistry.register("chord_midpoint_distance_10_15")
class ChordMidpointDistanceGenerator(_EuclideaBase):
    """G2: a chord from its distance to the centre, AB = 2√(r² − OM²)."""

    family = "G2"

    @property
    def stage(self) -> str:
        return "10.15"

    @property
    def problem_types(self) -> List[str]:
        return ["chord_from_center_distance"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        lane = self._lane(problem_type)
        offset, half, radius = _right_triangle(rng)
        r, m = fmt_int(radius), fmt_int(offset)
        question = spin_question(
            rng,
            f"Chord $AB$ of a circle with centre $O$ and radius ${r}$ has midpoint $M$, and $OM={m}$. Find $AB$.",
            f"A circle has centre $O$ and radius ${r}$. The midpoint $M$ of its chord $AB$ satisfies $OM={m}$. Compute the chord length $AB$.",
            f"In a circle of radius ${r}$ centred at $O$, the chord $AB$ has midpoint $M$ with $OM={m}$. How long is $AB$?",
            f"The midpoint $M$ of chord $AB$ lies at distance ${m}$ from the centre $O$ of a circle of radius ${r}$. Find $AB$.",
        )
        steps = [
            line(f"given: circle(O,r={r}), chord(AB), midpoint(M,AB), OM={m}", "given"),
            line("goal: AB", "goal"),
            line("use: chord_midpoint_perpendicular", "use_theorem"),
            line("fact: OM⊥AB, OA=r, AB=2AM", "fact"),
            *_square_root_lines("AM", radius, offset, half * half, half, "AM^2=OA^2−OM^2"),
            math_line(f"AB=2×{fmt_int(half)}", "double"),
            math_line(f"AB={fmt_int(2 * half)}", "result"),
        ]
        return sibling_problem(question=question, steps=steps, answer=fmt_int(2 * half), stage=self.stage,
                               problem_type=lane, numeric_answer=float(2 * half))


@GeneratorRegistry.register("thales_diameter_10_16")
class ThalesDiameterGenerator(_EuclideaBase):
    """G3: Thales, CB² = AB² − CA² for C on the circle with diameter AB."""

    family = "G3"

    @property
    def stage(self) -> str:
        return "10.16"

    @property
    def problem_types(self) -> List[str]:
        return ["thales_third_side"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        lane = self._lane(problem_type)
        leg, other, diameter = _right_triangle(rng)
        ab, ca = fmt_int(diameter), fmt_int(leg)
        question = spin_question(
            rng,
            f"$AB={ab}$ is a diameter of a circle, and $C$ is a point of the circle with $CA={ca}$. Find $CB$.",
            f"Point $C$ lies on the circle with diameter $AB$, where $AB={ab}$ and $CA={ca}$. Compute $CB$.",
            f"A circle has diameter $AB={ab}$. A point $C$ on the circle satisfies $CA={ca}$. How long is $CB$?",
            f"$C$ is on the circle whose diameter is $AB$. If $AB={ab}$ and $CA={ca}$, find $CB$.",
        )
        steps = [
            line(f"given: diameter(AB)={ab}, C∈circle(AB), CA={ca}", "given"),
            line("goal: CB", "goal"),
            line("use: thales_right_angle", "use_theorem"),
            line("fact: ∠ACB=90°", "fact"),
            *_square_root_lines("CB", diameter, leg, other * other, other, "CB^2=AB^2−CA^2"),
        ]
        return sibling_problem(question=question, steps=steps, answer=fmt_int(other), stage=self.stage,
                               problem_type=lane, numeric_answer=float(other))


def incircle_instances() -> tuple[tuple[int, int, int], ...]:
    """Ordered (BC, CA, AB) over the Heronian pool whose answer s − BC is no given.

    The answer equals a given on some orderings (BC = 5, CA = 7, AB = 8 gives
    AF = 5 = BC). Such an instance would let the model copy a number, so the
    pool drops it (GEOMETRY-VARIANTS-1 §4.1: design the coincidence out).
    """

    out = []
    for a, b, c in heronian_triangles(HERONIAN_MAX_SIDE):
        for bc, ca, ab in {(a, b, c), (a, c, b), (b, a, c), (b, c, a), (c, a, b), (c, b, a)}:
            answer = (bc + ca + ab) // 2 - bc
            if answer not in (bc, ca, ab):
                out.append((bc, ca, ab))
    return tuple(sorted(out))


@GeneratorRegistry.register("incircle_tangent_length_10_17")
class IncircleTangentLengthGenerator(_EuclideaBase):
    """G10: equal tangents from the three vertices give AF = s − BC."""

    family = "G10"

    @property
    def stage(self) -> str:
        return "10.17"

    @property
    def problem_types(self) -> List[str]:
        return ["incircle_vertex_tangent"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        lane = self._lane(problem_type)
        bc, ca, ab = choose(rng, incircle_instances())
        semi = (bc + ca + ab) // 2
        answer = semi - bc
        a, b, c = fmt_int(bc), fmt_int(ca), fmt_int(ab)
        question = spin_question(
            rng,
            f"The incircle of $△ABC$ touches $BC$, $CA$ and $AB$ at $D$, $E$ and $F$. If $BC={a}$, $CA={b}$ and $AB={c}$, find $AF$.",
            f"In $△ABC$, $BC={a}$, $CA={b}$ and $AB={c}$. Its incircle touches $BC$, $CA$ and $AB$ at $D$, $E$ and $F$. Compute $AF$.",
            f"$△ABC$ has sides $BC={a}$, $CA={b}$ and $AB={c}$. The inscribed circle touches $BC$ at $D$, $CA$ at $E$ and $AB$ at $F$. How long is $AF$?",
        )
        steps = [
            line(f"given: incircle(△ABC), touch(D∈BC,E∈CA,F∈AB), BC={a}, CA={b}, AB={c}", "given"),
            line("goal: AF", "goal"),
            line("use: incircle_equal_tangents", "use_theorem"),
            line("fact: AF=AE=x, BF=BD=y, CD=CE=z", "fact"),
            math_line(f"y+z={a}", "side_bc"),
            math_line(f"z+x={b}", "side_ca"),
            math_line(f"x+y={c}", "side_ab"),
            math_line(f"2(x+y+z)={a}+{b}+{c}", "add"),
            math_line(f"2(x+y+z)={fmt_int(2 * semi)}", "sum"),
            math_line(f"x+y+z={fmt_int(semi)}", "halve"),
            math_line(f"AF=x={fmt_int(semi)}−{a}", "isolate"),
            math_line(f"AF={fmt_int(answer)}", "result"),
        ]
        return sibling_problem(question=question, steps=steps, answer=fmt_int(answer), stage=self.stage,
                               problem_type=lane, numeric_answer=float(answer))


RIGHT_ANGLE_LABELS = ("right angle", "not a right angle")


def _vector_text(p, q) -> str:
    """`(q−p)` componentwise, each signed operand in parentheses: `(0−1, 0−(−3))`."""

    def diff(a: int, b: int) -> str:
        return f"{fmt_int(a)}−{fmt_int(b) if b >= 0 else '(' + fmt_int(b) + ')'}"

    return f"({diff(q[0], p[0])}, {diff(q[1], p[1])})"


def _operand(value: int) -> str:
    return fmt_int(value) if value >= 0 else f"({fmt_int(value)})"


@GeneratorRegistry.register("right_angle_dot_product_10_18")
class RightAngleDotProductGenerator(_EuclideaBase):
    """G12: ∠ACB is right iff CA·CB = 0 (C on the circle with diameter AB)."""

    family = "G12"

    @property
    def stage(self) -> str:
        return "10.18"

    @property
    def problem_types(self) -> List[str]:
        return ["right_angle_at_c"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        lane = self._lane(problem_type)
        right = rng.randrange(2) == 0
        for _ in range(1000):
            a = (rng.randint(-8, 8), rng.randint(-8, 8))
            b = (rng.randint(-8, 8), rng.randint(-8, 8))
            if a == b:
                continue
            if right:
                cands = [(x, y) for x in range(-10, 11) for y in range(-10, 11)
                         if (x, y) not in (a, b) and (a[0] - x) * (b[0] - x) + (a[1] - y) * (b[1] - y) == 0]
                if not cands:
                    continue
                c = choose(rng, cands)
            else:
                c = (rng.randint(-10, 10), rng.randint(-10, 10))
                if c in (a, b) or (a[0] - c[0]) * (b[0] - c[0]) + (a[1] - c[1]) * (b[1] - c[1]) == 0:
                    continue
            break
        else:
            raise RuntimeError("right-angle sampler found no instance")
        ca = (a[0] - c[0], a[1] - c[1])
        cb = (b[0] - c[0], b[1] - c[1])
        dot = ca[0] * cb[0] + ca[1] * cb[1]
        pa, pb, pc = fmt_point(*a), fmt_point(*b), fmt_point(*c)
        question = spin_question(
            rng,
            f"$A={pa}$, $B={pb}$ and $C={pc}$. Decide whether $∠ACB$ is a right angle.",
            f"Is $∠ACB$ a right angle for $A={pa}$, $B={pb}$ and $C={pc}$? Decide.",
            f"Decide whether $C={pc}$ lies on the circle with diameter $AB$, where $A={pa}$ and $B={pb}$, that is, whether $∠ACB$ is right.",
        )
        steps = [
            line(f"given: A={pa}, B={pb}, C={pc}", "given"),
            line("goal: ∠ACB=90°", "goal"),
            line("use: right_angle_dot_product", "use_theorem"),
            line("fact: ∠ACB=90°⇔CA·CB=0", "fact"),
            math_line(f"CA={_vector_text(c, a)}", "vector"),
            math_line(f"CA={fmt_point(*ca)}", "evaluate"),
            math_line(f"CB={_vector_text(c, b)}", "vector"),
            math_line(f"CB={fmt_point(*cb)}", "evaluate"),
            math_line(f"CA·CB={_operand(ca[0])}·{_operand(cb[0])}+{_operand(ca[1])}·{_operand(cb[1])}", "dot"),
            math_line(f"CA·CB={fmt_int(ca[0] * cb[0])}+{_operand(ca[1] * cb[1])}", "multiply"),
            math_line(f"CA·CB={fmt_int(dot)}", "add"),
            line(f"check: {fmt_int(dot)}{'=' if dot == 0 else '≠'}0", "compare"),
        ]
        answer = RIGHT_ANGLE_LABELS[0] if dot == 0 else RIGHT_ANGLE_LABELS[1]
        return sibling_problem(question=question, steps=steps, answer=answer, stage=self.stage,
                               problem_type=lane, numeric_answer=None)


@lru_cache(maxsize=1)
def chord_instances() -> tuple[tuple[int, int, int], ...]:
    """(PA, PB, PC) in 1..20 with PC | PA·PB, PD = PA·PB/PC not a given number."""

    out = []
    for a in range(1, 21):
        for b in range(1, 21):
            for c in range(1, 21):
                if (a * b) % c == 0 and a * b // c not in (a, b, c):
                    out.append((a, b, c))
    return tuple(out)


@lru_cache(maxsize=1)
def chord_instances_by_answer() -> tuple[tuple[int, tuple[tuple[int, int, int], ...]], ...]:
    """``chord_instances`` grouped by PD. Small PD has many more (PA, PB, PC)
    triples than large PD (PD = 2 has 50), so a uniform draw over triples puts
    5% of the mass on one answer; the sampler draws PD first, then a triple."""

    groups: dict[int, list[tuple[int, int, int]]] = {}
    for a, b, c in chord_instances():
        groups.setdefault(a * b // c, []).append((a, b, c))
    return tuple((pd, tuple(v)) for pd, v in sorted(groups.items()))


@GeneratorRegistry.register("intersecting_chords_faithful_10_19")
class IntersectingChordsGenerator(_EuclideaBase):
    """G11: intersecting chords, PA·PB = PC·PD (the faithful sibling of 10.4's question)."""

    family = "G11"

    @property
    def stage(self) -> str:
        return "10.19"

    @property
    def problem_types(self) -> List[str]:
        return ["chord_segment_product"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        lane = self._lane(problem_type)
        _pd, triples = choose(rng, chord_instances_by_answer())
        pa, pb, pc = choose(rng, triples)
        product = pa * pb
        pd = product // pc
        question = spin_question(
            rng,
            f"Chords $AB$ and $CD$ of a circle meet at $P$. If $PA={pa}$, $PB={pb}$ and $PC={pc}$, find $PD$.",
            f"Two chords $AB$ and $CD$ of a circle cross at $P$, with $PA={pa}$, $PB={pb}$ and $PC={pc}$. Compute $PD$.",
            f"In a circle the chords $AB$ and $CD$ intersect at $P$. Given $PA={pa}$, $PB={pb}$ and $PC={pc}$, how long is $PD$?",
        )
        steps = [
            line(f"given: chords_intersect(AB,CD,P), PA={pa}, PB={pb}, PC={pc}", "given"),
            line("goal: PD", "goal"),
            line("use: intersecting_chords_product", "use_theorem"),
            line("fact: PA·PB=PC·PD", "fact"),
            math_line(f"{pa}·{pb}={pc}·PD", "substitute"),
            math_line(f"{fmt_int(product)}={pc}·PD", "multiply"),
            math_line(f"PD={fmt_int(product)}/{pc}", "isolate"),
            math_line(f"PD={fmt_int(pd)}", "result"),
        ]
        return sibling_problem(question=question, steps=steps, answer=fmt_int(pd), stage=self.stage,
                               problem_type=lane, numeric_answer=float(pd))
