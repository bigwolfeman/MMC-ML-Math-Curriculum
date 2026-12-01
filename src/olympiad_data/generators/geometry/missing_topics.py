"""Isolated missing-topic geometry generators for substages 9.8-10.10."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, List, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.geometry.strategy_common import (
    canonical_dsl as dsl,
    canonical_step as step,
    fmt_degree,
    fmt_frac,
    fmt_int,
    maybe_radianize_problem,
)
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "HeronExactAreaGenerator",
    "AngleBisectorTheoremGenerator",
    "ExternalSecantTangentAngleGenerator",
    "LineCircleStrategyGenerator",
    "RadianNativeBridgeGenerator",
    "TrigRadianTriangleBridgeGenerator",
]


def _problem(
    *,
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    stage: str,
    problem_type: str,
    numeric_answer: float | None = None,
    radianize: bool = True,
) -> Problem:
    problem = Problem(
        question_template=question,
        steps=steps,
        answer=answer,
        stage=stage,
        domain=Domain.GEOMETRY,
        problem_type=problem_type,
        difficulty=1.0,
        spin_slots={},
        numeric_answer=numeric_answer,
        symbolic_answer=answer,
    )
    return maybe_radianize_problem(problem) if radianize else problem


def _simplified_sqrt(value: int) -> tuple[int, int]:
    if value <= 0:
        raise ValueError(f"sqrt radicand must be positive, got {value}")
    outside = 1
    remaining = value
    factor = 2
    while factor * factor <= remaining:
        square = factor * factor
        while remaining % square == 0:
            outside *= factor
            remaining //= square
        factor += 1 if factor == 2 else 2
    return outside, remaining


def _fmt_sqrt(value: int) -> str:
    outside, inside = _simplified_sqrt(value)
    if inside == 1:
        return fmt_int(outside)
    if outside == 1:
        return f"√{fmt_int(inside)}"
    return f"{fmt_int(outside)}√{fmt_int(inside)}"


def _heron_area(a: int, b: int, c: int) -> str:
    perimeter = a + b + c
    if perimeter % 2 == 0:
        s = perimeter // 2
        return _fmt_sqrt(s * (s - a) * (s - b) * (s - c))

    # area = sqrt(p(p-2a)(p-2b)(p-2c))/4 for odd perimeter p
    radicand = perimeter * (perimeter - 2 * a) * (perimeter - 2 * b) * (perimeter - 2 * c)
    outside, inside = _simplified_sqrt(radicand)
    if outside % 4 == 0:
        return _fmt_sqrt(radicand // 16)
    root = f"√{fmt_int(inside)}" if outside == 1 else f"{fmt_int(outside)}√{fmt_int(inside)}"
    return f"{root}/4"


@dataclass(frozen=True)
class _Case:
    values: tuple[int, ...]
    theorem: Callable[..., str | Fraction | tuple[str, float | None]]

    def execute(self) -> str | Fraction | tuple[str, float | None]:
        return self.theorem(*self.values)


def _angle_bisector_segments(ab: int, ac: int, bc: int) -> str:
    bd = Fraction(ab * bc, ab + ac)
    dc = Fraction(ac * bc, ab + ac)
    return f"{fmt_frac(bd)}, {fmt_frac(dc)}"


def _external_angle(far_arc: int, near_arc: int) -> str:
    return fmt_degree((far_arc - near_arc) // 2)


def _line_circle_intersections(radius: int, y: int) -> str:
    x2 = radius * radius - y * y
    x = math.isqrt(x2)
    if x * x != x2:
        raise ValueError(f"curated line-circle case is not exact: r={radius}, y={y}")
    return f"({fmt_int(-x)}, {fmt_int(y)}), ({fmt_int(x)}, {fmt_int(y)})"


def _circle_equation(radius: int, _unused: int) -> tuple[str, float]:
    return f"x²+y²={fmt_int(radius * radius)}", float(radius * radius)


def _fmt_pi_multiple(value: Fraction | int) -> str:
    value = Fraction(value)
    if value == 0:
        return "0"

    numerator = value.numerator
    denominator = value.denominator
    if denominator == 1:
        if numerator == 1:
            return "π"
        if numerator == -1:
            return "−π"
        return f"{fmt_int(numerator)}π"

    if numerator == 1:
        return f"π/{fmt_int(denominator)}"
    if numerator == -1:
        return f"−π/{fmt_int(denominator)}"
    return f"{fmt_int(numerator)}π/{fmt_int(denominator)}"


def _radians_to_degrees(theta: Fraction) -> str:
    degrees = theta * 180
    if degrees.denominator != 1:
        raise ValueError(f"curated radian case is not degree-exact: {theta}")
    return fmt_degree(degrees.numerator)


_SIN_EXACT: dict[Fraction, str] = {
    Fraction(0): "0",
    Fraction(1, 6): "1/2",
    Fraction(1, 4): "√2/2",
    Fraction(1, 3): "√3/2",
    Fraction(1, 2): "1",
    Fraction(2, 3): "√3/2",
    Fraction(3, 4): "√2/2",
    Fraction(5, 6): "1/2",
    Fraction(1): "0",
    Fraction(7, 6): "−1/2",
    Fraction(5, 4): "−√2/2",
    Fraction(4, 3): "−√3/2",
    Fraction(3, 2): "−1",
    Fraction(5, 3): "−√3/2",
    Fraction(7, 4): "−√2/2",
    Fraction(11, 6): "−1/2",
}

_COS_EXACT: dict[Fraction, str] = {
    Fraction(0): "1",
    Fraction(1, 6): "√3/2",
    Fraction(1, 4): "√2/2",
    Fraction(1, 3): "1/2",
    Fraction(1, 2): "0",
    Fraction(2, 3): "−1/2",
    Fraction(3, 4): "−√2/2",
    Fraction(5, 6): "−√3/2",
    Fraction(1): "−1",
    Fraction(7, 6): "−√3/2",
    Fraction(5, 4): "−√2/2",
    Fraction(4, 3): "−1/2",
    Fraction(3, 2): "0",
    Fraction(5, 3): "1/2",
    Fraction(7, 4): "√2/2",
    Fraction(11, 6): "√3/2",
}


class _MissingGeometryBase(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("heron_exact_area_9_8")
class HeronExactAreaGenerator(_MissingGeometryBase):
    @property
    def stage(self) -> str:
        return "9.8"

    @property
    def problem_types(self) -> List[str]:
        return [
            "integer_area",
            "surd_area",
            "semiperimeter",
            "area_squared",
            "validate_sides",
            "reject_degenerate_sides",
            "near_boundary_surd",
            "perimeter_from_semiperimeter",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "near_boundary_surd":
            problem_type = "near_boundary_surd"
            cases = (_Case((999, 1_000, 1_001), _heron_area),)
        elif problem_type == "surd_area":
            cases = (
                _Case((4, 5, 6), _heron_area),
                _Case((5, 6, 7), _heron_area),
                _Case((999, 1_000, 1_001), _heron_area),
            )
        else:
            cases = (
                _Case((13, 14, 15), _heron_area),
                _Case((20, 21, 29), _heron_area),
                _Case((99, 100, 101), _heron_area),
            )
        case = rng.choice(cases)
        a, b, c = case.values
        s = Fraction(a + b + c, 2)
        area = case.execute()
        assert isinstance(area, str)
        if problem_type == "semiperimeter":
            steps = (
                dsl("given: triangle_sides(a,b,c)", "given"),
                dsl("goal: semiperimeter", "goal"),
                dsl("use: heron_formula_setup", "use_theorem"),
                dsl("fact: s=(a+b+c)/2", "fact"),
                step("s=(a+b+c)/2", "semiperimeter"),
                step(f"s=({fmt_int(a)}+{fmt_int(b)}+{fmt_int(c)})/2", "substitute"),
                step(f"s={fmt_frac(s)}", "result"),
            )
            question = f"Before applying Heron's formula to sides ${fmt_int(a)}$, ${fmt_int(b)}$, ${fmt_int(c)}$, {{{{GEOMETRY_FIND_QUERY}}}} the semiperimeter."
            return _problem(question=question, steps=steps, answer=fmt_frac(s), stage=self.stage, problem_type=problem_type, numeric_answer=float(s))

        if problem_type == "area_squared":
            k2 = s * (s - a) * (s - b) * (s - c)
            steps = (
                dsl("given: triangle_sides(a,b,c)", "given"),
                dsl("goal: K^2", "goal"),
                dsl("use: heron_formula", "use_theorem"),
                dsl("fact: K^2=s(s-a)(s-b)(s-c)", "fact"),
                step(f"s={fmt_frac(s)}", "semiperimeter"),
                step(f"K²={fmt_frac(s)}({fmt_frac(s-a)})({fmt_frac(s-b)})({fmt_frac(s-c)})", "substitute"),
                step(f"K²={fmt_frac(k2)}", "result"),
            )
            question = f"For a triangle with sides ${fmt_int(a)}$, ${fmt_int(b)}$, and ${fmt_int(c)}$, {{{{GEOMETRY_FIND_QUERY}}}} $K²$ from Heron's formula."
            return _problem(question=question, steps=steps, answer=fmt_frac(k2), stage=self.stage, problem_type=problem_type, numeric_answer=float(k2))

        if problem_type == "validate_sides":
            steps = (
                dsl("given: candidate_triangle_sides(a,b,c)", "given"),
                dsl("goal: triangle_inequality_check", "goal"),
                dsl("use: triangle_inequality_precondition", "use_theorem"),
                dsl("fact: largest side must be less than sum of other two", "fact"),
                step(f"largest={fmt_int(c)}", "largest_side"),
                step(f"{fmt_int(a)}+{fmt_int(b)}>{fmt_int(c)}", "inequality_check"),
                step("triangle sides valid", "result"),
            )
            question = f"Sides ${fmt_int(a)}$, ${fmt_int(b)}$, and ${fmt_int(c)}$ are proposed before Heron's formula. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether they form a triangle."
            return _problem(question=question, steps=steps, answer="valid triangle sides", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_degenerate_sides":
            a, b, c = rng.choice([(5, 7, 12), (99, 100, 199), (1, 999, 1_000)])
            steps = (
                dsl("given: candidate_triangle_sides(a,b,c)", "given"),
                dsl("goal: triangle_inequality_check", "goal"),
                dsl("use: triangle_inequality_precondition", "use_theorem"),
                dsl("fact: degenerate sides cannot enter Heron's area formula", "fact"),
                step(f"{fmt_int(a)}+{fmt_int(b)}={fmt_int(c)}", "degenerate_sum"),
                step("largest side is not less than sum", "precondition_fails"),
                step("reject triangle sides", "result"),
            )
            question = f"Sides ${fmt_int(a)}$, ${fmt_int(b)}$, and ${fmt_int(c)}$ are proposed for a Heron-area problem. {{{{GEOMETRY_DETERMINE_QUERY}}}} the precondition."
            return _problem(question=question, steps=steps, answer="reject triangle sides", stage=self.stage, problem_type=problem_type)

        if problem_type == "perimeter_from_semiperimeter":
            perimeter = a + b + c
            steps = (
                dsl("given: semiperimeter(s)", "given"),
                dsl("goal: perimeter", "goal"),
                dsl("use: heron_formula_setup", "use_theorem"),
                dsl("fact: perimeter=2s", "fact"),
                step(f"s={fmt_frac(s)}", "semiperimeter"),
                step(f"P=2×{fmt_frac(s)}", "double"),
                step(f"P={fmt_int(perimeter)}", "result"),
            )
            question = f"A Heron setup has semiperimeter ${fmt_frac(s)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the triangle perimeter."
            return _problem(question=question, steps=steps, answer=fmt_int(perimeter), stage=self.stage, problem_type=problem_type, numeric_answer=float(perimeter))

        steps = (
            dsl("given: triangle_sides(a,b,c)", "given"),
            dsl("goal: area(ABC)", "goal"),
            dsl("use: heron_formula", "use_theorem"),
            dsl(
                "fact: boundary radical case uses K^2=s(s-a)(s-b)(s-c)"
                if problem_type == "near_boundary_surd"
                else (
                    "fact: surd branch uses K^2=s(s-a)(s-b)(s-c)"
                    if problem_type == "surd_area"
                    else "fact: integer-area case uses K^2=s(s-a)(s-b)(s-c)"
                ),
                "fact",
            ),
            step("K²=s(s−a)(s−b)(s−c)", "heron_formula"),
            step(f"s=({fmt_int(a)}+{fmt_int(b)}+{fmt_int(c)})/2={fmt_frac(s)}", "semiperimeter"),
            step(f"K={area}", "result"),
        )
        if problem_type == "near_boundary_surd":
            question = f"Triangle $ABC$ has near-boundary sides ${fmt_int(a)}$, ${fmt_int(b)}$, and ${fmt_int(c)}$. {{{{GEOMETRY_FIND_QUERY}}}} its exact radical area."
        elif problem_type == "surd_area":
            question = f"Triangle $ABC$ has side lengths ${fmt_int(a)}$, ${fmt_int(b)}$, and ${fmt_int(c)}$. {{{{GEOMETRY_FIND_QUERY}}}} its exact surd area."
        else:
            question = f"Triangle $ABC$ has integer-area side lengths ${fmt_int(a)}$, ${fmt_int(b)}$, and ${fmt_int(c)}$. {{{{GEOMETRY_FIND_QUERY}}}} its exact area."
        numeric = float(area) if area.replace(",", "").isdigit() else None
        return _problem(question=question, steps=steps, answer=area, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("angle_bisector_theorem_9_9")
class AngleBisectorTheoremGenerator(_MissingGeometryBase):
    @property
    def stage(self) -> str:
        return "9.9"

    @property
    def problem_types(self) -> List[str]:
        return [
            "split_opposite_side",
            "recover_side",
            "recover_ab",
            "recover_whole_side",
            "bisector_check",
            "reject_bad_split",
            "equal_sides_midpoint",
            "fractional_split_from_ratio",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        case = rng.choice(
            (
                _Case((9, 10, 38), _angle_bisector_segments),
                _Case((99, 100, 199), _angle_bisector_segments),
                _Case((999, 1_000, 1_999), _angle_bisector_segments),
                _Case((15, 25, 64), _angle_bisector_segments),
            )
        )
        ab, ac, bc = case.values
        answer = case.execute()
        assert isinstance(answer, str)
        bd = Fraction(ab * bc, ab + ac)
        dc = Fraction(ac * bc, ab + ac)
        if problem_type == "recover_ab":
            steps = (
                dsl("given: angle_bisector(AD), BD/DC known", "given"),
                dsl("goal: AB", "goal"),
                dsl("use: angle_bisector_theorem", "use_theorem"),
                dsl("fact: AB/AC=BD/DC", "fact"),
                step(f"x/{fmt_int(ac)}={fmt_frac(bd)}/{fmt_frac(dc)}", "setup"),
                step(f"x={fmt_int(ac)}·{fmt_frac(bd)}/{fmt_frac(dc)}", "solve"),
                step(f"AB={fmt_int(ab)}", "result"),
            )
            question = f"Angle bisector $AD$ gives $BD={fmt_frac(bd)}$, $DC={fmt_frac(dc)}$, and $AC={fmt_int(ac)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $AB$."
            return _problem(question=question, steps=steps, answer=fmt_int(ab), stage=self.stage, problem_type=problem_type, numeric_answer=float(ab))

        if problem_type == "recover_whole_side":
            steps = (
                dsl("given: angle_bisector(AD), side_ratio=AB:AC", "given"),
                dsl("goal: BC", "goal"),
                dsl("use: angle_bisector_theorem", "use_theorem"),
                dsl("fact: BD:DC=AB:AC", "fact"),
                step(f"BD:DC={fmt_int(ab)}:{fmt_int(ac)}", "ratio_transfer"),
                step(f"BC=BD+DC={fmt_frac(bd)}+{fmt_frac(dc)}", "sum_segments"),
                step(f"BC={fmt_int(bc)}", "result"),
            )
            question = f"An angle bisector cuts $BC$ into ${fmt_frac(bd)}$ and ${fmt_frac(dc)}$. {{{{GEOMETRY_FIND_QUERY}}}} the whole side $BC$."
            return _problem(question=question, steps=steps, answer=fmt_int(bc), stage=self.stage, problem_type=problem_type, numeric_answer=float(bc))

        if problem_type == "equal_sides_midpoint":
            side = rng.choice([10, 100, 1_000])
            whole = 2 * side
            steps = (
                dsl("given: angle_bisector(AD), AB=AC", "given"),
                dsl("goal: BD, DC", "goal"),
                dsl("use: angle_bisector_theorem", "use_theorem"),
                dsl("fact: equal adjacent sides force equal split", "fact"),
                step("BD/DC=AB/AC=1", "equal_ratio"),
                step(f"BD=DC={fmt_int(whole)}/2", "bisect_side"),
                step(f"BD=DC={fmt_int(side)}", "result"),
            )
            question = f"If $AB=AC$ and angle bisector $AD$ meets $BC={fmt_int(whole)}$, {{{{GEOMETRY_FIND_QUERY}}}} $BD$ and $DC$."
            return _problem(question=question, steps=steps, answer=f"{fmt_int(side)}, {fmt_int(side)}", stage=self.stage, problem_type=problem_type)

        if problem_type == "fractional_split_from_ratio":
            m, n, bc2 = rng.choice([(3, 5, 99), (5, 7, 100), (99, 100, 1_000)])
            bd2 = Fraction(m * bc2, m + n)
            dc2 = Fraction(n * bc2, m + n)
            steps = (
                dsl("given: angle_bisector(AD), AB:AC=m:n", "given"),
                dsl("goal: BD, DC", "goal"),
                dsl("use: angle_bisector_theorem", "use_theorem"),
                dsl("fact: BD:DC=m:n", "fact"),
                step(f"BD={fmt_int(bc2)}·{fmt_int(m)}/({fmt_int(m)}+{fmt_int(n)})", "first_segment"),
                step(f"DC={fmt_int(bc2)}·{fmt_int(n)}/({fmt_int(m)}+{fmt_int(n)})", "second_segment"),
                step(f"BD,DC={fmt_frac(bd2)}, {fmt_frac(dc2)}", "result"),
            )
            question = f"An angle bisector has adjacent-side ratio ${fmt_int(m)}:{fmt_int(n)}$ and $BC={fmt_int(bc2)}$. {{{{GEOMETRY_FIND_QUERY}}}} the two split lengths."
            return _problem(question=question, steps=steps, answer=f"{fmt_frac(bd2)}, {fmt_frac(dc2)}", stage=self.stage, problem_type=problem_type)

        if problem_type == "recover_side":
            steps = (
                dsl("given: angle_bisector(AD), BD/DC known", "given"),
                dsl("goal: AC", "goal"),
                dsl("use: angle_bisector_theorem", "use_theorem"),
                dsl("fact: AB/AC=BD/DC", "fact"),
                step(f"{fmt_int(ab)}/x={fmt_frac(bd)}/{fmt_frac(dc)}", "setup"),
                step(f"x={fmt_int(ab)}·{fmt_frac(dc)}/{fmt_frac(bd)}", "solve"),
                step(f"AC={fmt_int(ac)}", "result"),
            )
            question = (
                f"Angle bisector $AD$ meets $BC$ with $BD={fmt_frac(bd)}$ and $DC={fmt_frac(dc)}$. "
                f"If $AB={fmt_int(ab)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $AC$."
            )
            return _problem(question=question, steps=steps, answer=fmt_int(ac), stage=self.stage, problem_type=problem_type, numeric_answer=float(ac))

        if problem_type == "bisector_check":
            steps = (
                dsl("given: candidate angle_bisector(AD)", "given"),
                dsl("goal: validate side split", "goal"),
                dsl("use: angle_bisector_precondition", "use_theorem"),
                dsl("fact: BD/DC=AB/AC is required", "fact"),
                step(f"BD/DC={fmt_frac(bd)}/{fmt_frac(dc)}={fmt_int(ab)}/{fmt_int(ac)}", "side_split"),
                step(f"AB/AC={fmt_int(ab)}/{fmt_int(ac)}", "side_ratio"),
                step("ratios equal; candidate valid", "result"),
            )
            question = (
                f"A cevian $AD$ splits $BC$ as $BD={fmt_frac(bd)}$, $DC={fmt_frac(dc)}$. "
                f"Given $AB={fmt_int(ab)}$ and $AC={fmt_int(ac)}$, {{{{GEOMETRY_DETERMINE_QUERY}}}} whether $AD$ can be an angle bisector."
            )
            return _problem(question=question, steps=steps, answer="valid angle bisector", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_bad_split":
            bad_bd = bd + 1
            steps = (
                dsl("given: claimed angle_bisector(AD)", "given"),
                dsl("goal: accept_or_reject", "goal"),
                dsl("use: angle_bisector_precondition", "use_theorem"),
                dsl("fact: BD/DC must equal AB/AC", "fact"),
                step(f"BD/DC={fmt_frac(bad_bd)}/{fmt_frac(dc)}", "claimed_split"),
                step(f"AB/AC={fmt_int(ab)}/{fmt_int(ac)}", "side_ratio"),
                step("ratios unequal; reject claim", "result"),
            )
            question = (
                f"Suppose $AD$ is claimed to bisect angle $A$, with $AB={fmt_int(ab)}$, $AC={fmt_int(ac)}$, "
                f"$BD={fmt_frac(bad_bd)}$, and $DC={fmt_frac(dc)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            )
            return _problem(question=question, steps=steps, answer="reject claim", stage=self.stage, problem_type=problem_type)

        steps = (
            dsl("given: angle_bisector(AD)", "given"),
            dsl("goal: BD, DC", "goal"),
            dsl("use: angle_bisector_theorem", "use_theorem"),
            dsl("fact: BD/DC=AB/AC", "fact"),
            step("BD/DC=AB/AC", "angle_bisector"),
            step(f"BD={fmt_int(bc)}·{fmt_int(ab)}/({fmt_int(ab)}+{fmt_int(ac)})={fmt_frac(bd)}", "solve"),
            step(f"DC={fmt_int(bc)}·{fmt_int(ac)}/({fmt_int(ab)}+{fmt_int(ac)})={fmt_frac(dc)}", "result"),
        )
        question = f"In triangle $ABC$, angle bisector $AD$ meets $BC$. If $AB={fmt_int(ab)}$, $AC={fmt_int(ac)}$, and $BC={fmt_int(bc)}$. {{{{GEOMETRY_FIND_QUERY}}}} $BD$ and $DC$."
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("external_secant_tangent_angle_10_8")
class ExternalSecantTangentAngleGenerator(_MissingGeometryBase):
    @property
    def stage(self) -> str:
        return "10.8"

    @property
    def problem_types(self) -> List[str]:
        return [
            "external_angle_from_arcs",
            "recover_far_arc",
            "recover_near_arc",
            "validate_external_angle",
            "reject_external_angle",
            "two_secants_external_angle",
            "near_equal_arcs",
            "semicircle_difference",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        case = rng.choice(
            (
                _Case((180, 60), _external_angle),
                _Case((270, 90), _external_angle),
                _Case((178, 90), _external_angle),
                _Case((180, 80), _external_angle),
                _Case((358, 356), _external_angle),
                _Case((100, 98), _external_angle),
            )
        )
        far_arc, near_arc = case.values
        answer = case.execute()
        assert isinstance(answer, str)
        angle = (far_arc - near_arc) // 2
        if problem_type == "recover_far_arc":
            steps = (
                dsl("given: exterior_angle, near_arc", "given"),
                dsl("goal: far_arc", "goal"),
                dsl("use: external_angle_arc_difference", "use_theorem"),
                dsl("fact: far_arc=near_arc+2*m_angle", "fact"),
                step("far=near+2∠P", "recover_far"),
                step(f"far={fmt_degree(near_arc)}+2×{fmt_degree(angle)}", "substitute"),
                step(f"far={fmt_degree(far_arc)}", "result"),
            )
            question = f"An exterior tangent-secant angle is ${fmt_degree(angle)}$ and the near arc is ${fmt_degree(near_arc)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the far arc."
            return _problem(question=question, steps=steps, answer=fmt_degree(far_arc), stage=self.stage, problem_type=problem_type, numeric_answer=float(far_arc))

        if problem_type == "recover_near_arc":
            steps = (
                dsl("given: exterior_angle, far_arc", "given"),
                dsl("goal: near_arc", "goal"),
                dsl("use: external_angle_arc_difference", "use_theorem"),
                dsl("fact: near_arc=far_arc-2*m_angle", "fact"),
                step("near=far−2∠P", "recover_near"),
                step(f"near={fmt_degree(far_arc)}−2×{fmt_degree(angle)}", "substitute"),
                step(f"near={fmt_degree(near_arc)}", "result"),
            )
            question = f"A tangent-secant exterior angle is ${fmt_degree(angle)}$ and the far arc is ${fmt_degree(far_arc)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the near arc."
            return _problem(question=question, steps=steps, answer=fmt_degree(near_arc), stage=self.stage, problem_type=problem_type, numeric_answer=float(near_arc))

        if problem_type == "validate_external_angle":
            steps = (
                dsl("given: exterior(secant,tangent), arcs", "given"),
                dsl("goal: accept_or_reject", "goal"),
                dsl("use: external_angle_precondition", "use_theorem"),
                dsl("fact: m_angle=(far_arc-near_arc)/2", "fact"),
                step(f"({fmt_degree(far_arc)}−{fmt_degree(near_arc)})/2", "arc_difference"),
                step(f"m∠P={fmt_degree(angle)}", "check"),
                step("external angle data valid", "result"),
            )
            question = f"Arcs ${fmt_degree(far_arc)}$ and ${fmt_degree(near_arc)}$ give exterior angle ${fmt_degree(angle)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether this fits."
            return _problem(question=question, steps=steps, answer="valid external angle", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_external_angle":
            bad = angle + 1
            steps = (
                dsl("given: claimed exterior_angle", "given"),
                dsl("goal: accept_or_reject", "goal"),
                dsl("use: external_angle_precondition", "use_theorem"),
                dsl("fact: m_angle must equal half arc difference", "fact"),
                step(f"expected=({fmt_degree(far_arc)}−{fmt_degree(near_arc)})/2", "arc_difference"),
                step(f"expected={fmt_degree(angle)}≠{fmt_degree(bad)}", "precondition_fails"),
                step("reject exterior angle", "result"),
            )
            question = f"Arcs ${fmt_degree(far_arc)}$ and ${fmt_degree(near_arc)}$ are paired with exterior angle ${fmt_degree(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            return _problem(question=question, steps=steps, answer="reject exterior angle", stage=self.stage, problem_type=problem_type)

        if problem_type == "two_secants_external_angle":
            steps = (
                dsl("given: exterior(secant,secant)", "given"),
                dsl("goal: exterior_angle", "goal"),
                dsl("use: two_secants_arc_difference", "use_theorem"),
                dsl("fact: exterior angle is half far-minus-near arc", "fact"),
                step("m∠P=(far−near)/2", "two_secants"),
                step(f"m∠P=({fmt_degree(far_arc)}−{fmt_degree(near_arc)})/2", "substitute"),
                step(f"m∠P={answer}", "result"),
            )
            question = f"Two secants from exterior point $P$ intercept arcs ${fmt_degree(far_arc)}$ and ${fmt_degree(near_arc)}$. {{{{GEOMETRY_FIND_QUERY}}}} $m\\angle P$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=float(angle))

        if problem_type == "near_equal_arcs":
            far_arc, near_arc = 358, 356
            answer = _external_angle(far_arc, near_arc)
            steps = (
                dsl("given: near_equal_arcs", "given"),
                dsl("goal: small_exterior_angle", "goal"),
                dsl("use: external_angle_arc_difference", "use_theorem"),
                dsl("fact: small arc difference halves to tiny angle", "fact"),
                step("m∠P=(far−near)/2", "external_angle"),
                step(f"m∠P=({fmt_degree(far_arc)}−{fmt_degree(near_arc)})/2", "substitute"),
                step(f"m∠P={answer}", "result"),
            )
            question = f"An exterior angle intercepts nearly equal arcs ${fmt_degree(far_arc)}$ and ${fmt_degree(near_arc)}$. {{{{GEOMETRY_FIND_QUERY}}}} the tiny angle."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=1.0)

        if problem_type == "semicircle_difference":
            far_arc, near_arc = 180, 80
            answer = _external_angle(far_arc, near_arc)
            steps = (
                dsl("given: semicircle_far_arc", "given"),
                dsl("goal: exterior_angle", "goal"),
                dsl("use: external_angle_arc_difference", "use_theorem"),
                dsl("fact: semicircle arc can be the far intercepted arc", "fact"),
                step("m∠P=(far−near)/2", "external_angle"),
                step(f"m∠P=({fmt_degree(far_arc)}−{fmt_degree(near_arc)})/2", "substitute"),
                step(f"m∠P={answer}", "result"),
            )
            question = f"A tangent-secant exterior angle uses far arc ${fmt_degree(far_arc)}$ and near arc ${fmt_degree(near_arc)}$. {{{{GEOMETRY_FIND_QUERY}}}} the angle."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=50.0)

        steps = (
            dsl("given: exterior(secant,tangent)", "given"),
            dsl("goal: exterior_angle", "goal"),
            dsl("use: external_angle_arc_difference", "use_theorem"),
            dsl("fact: m_angle=(far_arc-near_arc)/2", "fact"),
            step("m∠P=(far_arc−near_arc)/2", "external_angle"),
            step(f"m∠P=({fmt_degree(far_arc)}−{fmt_degree(near_arc)})/2", "substitute"),
            step(f"m∠P={answer}", "result"),
        )
        question = f"From exterior point $P$, a secant and tangent intercept arcs ${fmt_degree(far_arc)}$ and ${fmt_degree(near_arc)}$. {{{{GEOMETRY_FIND_QUERY}}}} $m\\angle P$."
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=float((far_arc - near_arc) // 2))


@GeneratorRegistry.register("line_circle_strategy_10_9")
class LineCircleStrategyGenerator(_MissingGeometryBase):
    @property
    def stage(self) -> str:
        return "10.9"

    @property
    def problem_types(self) -> List[str]:
        return [
            "line_circle_intersection",
            "circle_equation",
            "tangent_line_check",
            "reject_no_intersection",
            "recover_radius",
            "recover_y_coordinate",
            "diameter_endpoints",
            "validate_point_on_circle",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "tangent_line_check":
            radius = rng.choice([10, 100, 1_000])
            steps = (
                dsl("given: circle(x²+y²=r²), line(y=r)", "given"),
                dsl("goal: tangent_check", "goal"),
                dsl("use: line_circle_discriminant", "use_theorem"),
                dsl("fact: one intersection means tangent", "fact"),
                step(f"x²+{fmt_int(radius)}²={fmt_int(radius)}²", "substitute"),
                step("x²=0", "solve"),
                step("line is tangent at one point", "result"),
            )
            question = f"For $x²+y²={fmt_int(radius * radius)}$, {{{{GEOMETRY_DETERMINE_QUERY}}}} whether $y={fmt_int(radius)}$ is tangent."
            return _problem(question=question, steps=steps, answer="tangent line", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_no_intersection":
            radius = rng.choice([10, 100, 1_000])
            y = radius + 1
            steps = (
                dsl("given: circle(x²+y²=r²), line(y=c)", "given"),
                dsl("goal: intersection_check", "goal"),
                dsl("use: substitute_line_into_circle", "use_theorem"),
                dsl("fact: negative x² means no real intersections", "fact"),
                step(f"x²={fmt_int(radius * radius)}−{fmt_int(y * y)}", "substitute"),
                step("x²<0", "precondition_fails"),
                step("reject real intersection", "result"),
            )
            question = f"For circle radius ${fmt_int(radius)}$, line $y={fmt_int(y)}$ is outside. {{{{GEOMETRY_DETERMINE_QUERY}}}} real intersections."
            return _problem(question=question, steps=steps, answer="no real intersections", stage=self.stage, problem_type=problem_type)

        if problem_type == "recover_radius":
            radius = rng.choice([10, 100, 1_000])
            steps = (
                dsl("given: circle_equation(x²+y²=r²)", "given"),
                dsl("goal: radius", "goal"),
                dsl("use: circle_standard_form", "use_theorem"),
                dsl("fact: radius is sqrt constant term", "fact"),
                step(f"r²={fmt_int(radius * radius)}", "read_constant"),
                step(f"r=√{fmt_int(radius * radius)}", "square_root"),
                step(f"r={fmt_int(radius)}", "result"),
            )
            question = f"A circle has equation $x²+y²={fmt_int(radius * radius)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} its radius."
            return _problem(question=question, steps=steps, answer=fmt_int(radius), stage=self.stage, problem_type=problem_type, numeric_answer=float(radius))

        if problem_type == "recover_y_coordinate":
            radius, x, y = rng.choice([(5, 4, 3), (100, 80, 60), (1_000, 800, 600)])
            steps = (
                dsl("given: circle(x²+y²=r²), x-coordinate", "given"),
                dsl("goal: y-coordinate", "goal"),
                dsl("use: circle_equation_substitution", "use_theorem"),
                dsl("fact: y²=r²-x²", "fact"),
                step(f"y²={fmt_int(radius * radius)}−{fmt_int(x * x)}", "substitute"),
                step(f"y²={fmt_int(y * y)}", "solve"),
                step(f"y=±{fmt_int(y)}", "result"),
            )
            question = f"On $x²+y²={fmt_int(radius * radius)}$, a point has $x={fmt_int(x)}$. {{{{GEOMETRY_FIND_QUERY}}}} possible $y$ values."
            return _problem(question=question, steps=steps, answer=f"±{fmt_int(y)}", stage=self.stage, problem_type=problem_type)

        if problem_type == "diameter_endpoints":
            radius = rng.choice([10, 100, 1_000])
            steps = (
                dsl("given: circle centered at origin", "given"),
                dsl("goal: x_axis_diameter_endpoints", "goal"),
                dsl("use: circle_standard_form", "use_theorem"),
                dsl("fact: y=0 gives x=±r", "fact"),
                step("x²=r²", "set_y_zero"),
                step(f"x=±{fmt_int(radius)}", "square_root"),
                step(f"endpoints=({fmt_int(-radius)},0),({fmt_int(radius)},0)", "result"),
            )
            question = f"A circle centered at the origin has radius ${fmt_int(radius)}$. {{{{GEOMETRY_FIND_QUERY}}}} its x-axis diameter endpoints."
            return _problem(question=question, steps=steps, answer=f"({fmt_int(-radius)},0), ({fmt_int(radius)},0)", stage=self.stage, problem_type=problem_type)

        if problem_type == "validate_point_on_circle":
            radius, x, y = rng.choice([(5, 4, 3), (100, 80, 60), (1_000, 800, 600)])
            steps = (
                dsl("given: point(x,y), circle(x²+y²=r²)", "given"),
                dsl("goal: point_membership", "goal"),
                dsl("use: circle_equation_substitution", "use_theorem"),
                dsl("fact: point lies on circle iff x²+y²=r²", "fact"),
                step(f"{fmt_int(x)}²+{fmt_int(y)}²", "substitute"),
                step(f"{fmt_int(x * x + y * y)}={fmt_int(radius * radius)}", "check"),
                step("point lies on circle", "result"),
            )
            question = f"Point $({fmt_int(x)},{fmt_int(y)})$ is tested against $x²+y²={fmt_int(radius * radius)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} membership."
            return _problem(question=question, steps=steps, answer="point lies on circle", stage=self.stage, problem_type=problem_type)

        if problem_type == "circle_equation":
            case = rng.choice(
                (
                    _Case((10, 0), _circle_equation),
                    _Case((100, 0), _circle_equation),
                    _Case((1_000, 0), _circle_equation),
                )
            )
            radius, _ = case.values
            executed = case.execute()
            assert isinstance(executed, tuple)
            answer, numeric = executed
            steps = (
                dsl("given: center(O)=(0,0)", "given"),
                dsl("goal: circle_equation", "goal"),
                dsl("use: circle_standard_form", "use_theorem"),
                dsl("fact: (x-h)^2+(y-k)^2=r^2", "fact"),
                step("(x−h)²+(y−k)²=r²", "circle_equation"),
                step(f"x²+y²={fmt_int(radius)}²", "substitute"),
                step(f"{answer}", "result"),
            )
            question = f"A circle is centered at the origin with radius ${fmt_int(radius)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} its equation."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)

        case = rng.choice(
            (
                _Case((5, 3), _line_circle_intersections),
                _Case((100, 60), _line_circle_intersections),
                _Case((1_000, 600), _line_circle_intersections),
            )
        )
        radius, y = case.values
        answer = case.execute()
        assert isinstance(answer, str)
        x2 = radius * radius - y * y
        steps = (
            dsl("given: circle(x²+y²=r²), line(y=c)", "given"),
            dsl("goal: intersection_points", "goal"),
            dsl("use: substitute_line_into_circle", "use_theorem"),
            dsl("fact: x^2=r^2-c^2", "fact"),
            step(f"x²+{fmt_int(y)}²={fmt_int(radius)}²", "substitute"),
            step(f"x²={fmt_int(x2)}", "solve"),
            step(f"(x,y)={answer}", "result"),
        )
        question = f"{{{{GEOMETRY_FIND_QUERY}}}} the intersections of $x²+y²={fmt_int(radius * radius)}$ and $y={fmt_int(y)}$."
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("radian_native_bridge_10_10")
class RadianNativeBridgeGenerator(_MissingGeometryBase):
    @property
    def stage(self) -> str:
        return "10.10"

    @property
    def problem_types(self) -> List[str]:
        return [
            "degree_to_radian",
            "radian_to_degree",
            "coterminal_mod_2pi",
            "exact_sin_ratio_recovery",
            "exact_cos_ratio_recovery",
            "inverse_sin_exact_angle",
            "inverse_cos_exact_angle",
            "law_of_sines_radian",
            "law_of_cosines_radian",
            "arc_length_radian",
            "sector_area_radian",
            "angular_speed_from_revolutions",
            "revolution_to_radian",
            "reject_degree_angle_in_radian_formula",
            "mixed_degree_radian_sum",
            "reject_mixed_degree_radian_law",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "degree_to_radian":
            degrees = rng.choice([30, 45, 60, 90, 120, 180, 270, 360])
            theta = Fraction(degrees, 180)
            answer = _fmt_pi_multiple(theta)
            steps = (
                dsl("given: angle_deg(D)", "given"),
                dsl("goal: t_rad", "goal"),
                dsl("use: deg_to_rad", "use_theorem"),
                dsl("fact: t=Dπ/180", "fact"),
                step(f"t={fmt_degree(degrees)}×π/180", "convert"),
                step(f"t={fmt_int(degrees)}π/180={_fmt_pi_multiple(theta)}", "simplify"),
                step(f"t={answer}", "result"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} $t$ in rad for $D={fmt_degree(degrees)}$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "radian_to_degree":
            theta = rng.choice([Fraction(1, 6), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2), Fraction(2, 3), Fraction(1, 1), Fraction(3, 2), Fraction(2, 1)])
            answer = _radians_to_degrees(theta)
            steps = (
                dsl("given: t_rad", "given"),
                dsl("goal: D_deg", "goal"),
                dsl("use: rad_to_deg", "use_theorem"),
                dsl("fact: D=t·180/π", "fact"),
                step(f"D=({_fmt_pi_multiple(theta)})·180/π", "convert"),
                step(f"D={fmt_int((theta * 180).numerator)}", "simplify"),
                step(f"D={answer}", "result"),
            )
            question = f"{{{{GEOMETRY_RECOVER_QUERY}}}} $D$ in deg for $t={_fmt_pi_multiple(theta)}$ rad."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=float(theta * 180), radianize=False)

        if problem_type == "coterminal_mod_2pi":
            theta = rng.choice([Fraction(13, 6), Fraction(9, 4), Fraction(7, 3), Fraction(7, 2), Fraction(5, 1), Fraction(-1, 2)])
            turns = theta // 2
            normalized = theta - 2 * turns
            answer = _fmt_pi_multiple(normalized)
            steps = (
                dsl("given: t_rad", "given"),
                dsl("goal: u_mod_2π", "goal"),
                dsl("use: mod_2π", "use_theorem"),
                dsl("fact: u=t−2πk", "fact"),
                step(f"k={fmt_int(turns)}", "k_count"),
                step(f"u={_fmt_pi_multiple(theta)}−({_fmt_pi_multiple(2 * turns)})", "subtract_turns"),
                step(f"u={answer}", "result"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} $u$ with $0≤u<2π$ for $t={_fmt_pi_multiple(theta)}$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "exact_sin_ratio_recovery":
            theta = rng.choice([Fraction(1, 6), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2), Fraction(2, 3), Fraction(5, 6), Fraction(7, 6), Fraction(3, 2)])
            answer = _SIN_EXACT[theta]
            steps = (
                dsl("given: t_rad", "given"),
                dsl("goal: sin(t)", "goal"),
                dsl("use: unit_circle_exact", "use_theorem"),
                dsl("fact: sin(t)=y", "fact"),
                step(f"t={_fmt_pi_multiple(theta)}", "read_angle"),
                step(f"sin({_fmt_pi_multiple(theta)})={answer}", "exact_ratio"),
                step(f"sin(t)={answer}", "result"),
            )
            question = f"For $t={_fmt_pi_multiple(theta)}$ rad, {{{{GEOMETRY_RECOVER_QUERY}}}} exact $sin(t)$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "exact_cos_ratio_recovery":
            theta = rng.choice([Fraction(0), Fraction(1, 6), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2), Fraction(2, 3), Fraction(3, 4), Fraction(1), Fraction(5, 3)])
            answer = _COS_EXACT[theta]
            steps = (
                dsl("given: t_rad", "given"),
                dsl("goal: cos(t)", "goal"),
                dsl("use: unit_circle_exact", "use_theorem"),
                dsl("fact: cos(t)=x", "fact"),
                step(f"t={_fmt_pi_multiple(theta)}", "read_angle"),
                step(f"cos({_fmt_pi_multiple(theta)})={answer}", "exact_ratio"),
                step(f"cos(t)={answer}", "result"),
            )
            question = f"Given $t={_fmt_pi_multiple(theta)}$ rad, {{{{GEOMETRY_FIND_QUERY}}}} exact $cos(t)$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "inverse_sin_exact_angle":
            ratio, theta = rng.choice(
                [
                    ("0", Fraction(0)),
                    ("1/2", Fraction(1, 6)),
                    ("√2/2", Fraction(1, 4)),
                    ("√3/2", Fraction(1, 3)),
                    ("−1/2", Fraction(-1, 6)),
                    ("−√2/2", Fraction(-1, 4)),
                ]
            )
            answer = _fmt_pi_multiple(theta)
            steps = (
                dsl("given: sin(t)=q", "given"),
                dsl("goal: t_rad", "goal"),
                dsl("use: arcsin_exact", "use_theorem"),
                dsl("fact: domain=half_closed", "fact"),
                step(f"q={ratio}", "read_ratio"),
                step(f"sin({answer})={ratio}", "exact_angle"),
                step(f"t={answer}", "result"),
            )
            question = f"If $sin(t)={ratio}$ and $|t|≤π/2$, {{{{GEOMETRY_RECOVER_QUERY}}}} $t$ in rad."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "inverse_cos_exact_angle":
            ratio, theta = rng.choice(
                [
                    ("1", Fraction(0)),
                    ("√3/2", Fraction(1, 6)),
                    ("√2/2", Fraction(1, 4)),
                    ("1/2", Fraction(1, 3)),
                    ("0", Fraction(1, 2)),
                    ("−1/2", Fraction(2, 3)),
                ]
            )
            answer = _fmt_pi_multiple(theta)
            steps = (
                dsl("given: cos(t)=q", "given"),
                dsl("goal: t_rad", "goal"),
                dsl("use: arccos_exact", "use_theorem"),
                dsl("fact: domain=zero_to_π", "fact"),
                step(f"q={ratio}", "read_ratio"),
                step(f"cos({answer})={ratio}", "exact_angle"),
                step(f"t={answer}", "result"),
            )
            question = f"If $cos(t)={ratio}$ and $0≤t≤π$, {{{{GEOMETRY_RECOVER_QUERY}}}} $t$ in rad."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "law_of_sines_radian":
            a, angle_a, angle_b, sin_a, sin_b, answer = rng.choice(
                [
                    (10, Fraction(1, 6), Fraction(1, 3), "1/2", "√3/2", "10√3"),
                    (6, Fraction(1, 4), Fraction(1, 2), "√2/2", "1", "6√2"),
                    (12, Fraction(1, 3), Fraction(1, 6), "√3/2", "1/2", "4√3"),
                ]
            )
            steps = (
                dsl("given: a,A_rad,B_rad", "given"),
                dsl("goal: b", "goal"),
                dsl("use: law_sin", "use_theorem"),
                dsl("fact: b=a·sin(B)/sin(A)", "fact"),
                step(f"sin(A)={sin_a},sin(B)={sin_b}", "exact_ratio"),
                step(f"b={fmt_int(a)}·({sin_b})/({sin_a})", "substitute"),
                step(f"b={answer}", "result"),
            )
            question = f"In triangle $ABC$, $a={fmt_int(a)}$, $A={_fmt_pi_multiple(angle_a)}$ rad, $B={_fmt_pi_multiple(angle_b)}$ rad. {{{{GEOMETRY_FIND_QUERY}}}} $b$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "law_of_cosines_radian":
            a, b, angle_c, cos_c = rng.choice(
                [
                    (3, 5, Fraction(1, 3), "1/2"),
                    (5, 5, Fraction(2, 3), "−1/2"),
                    (7, 8, Fraction(1, 2), "0"),
                ]
            )
            c2 = a * a + b * b
            if cos_c == "1/2":
                c2 -= a * b
            elif cos_c == "−1/2":
                c2 += a * b
            answer = _fmt_sqrt(c2)
            steps = (
                dsl("given: a,b,C_rad", "given"),
                dsl("goal: c", "goal"),
                dsl("use: law_cos", "use_theorem"),
                dsl("fact: c²=a²+b²−2abcos(C)", "fact"),
                step(f"cos(C)={cos_c}", "exact_ratio"),
                step(f"c²={fmt_int(a)}²+{fmt_int(b)}²−2·{fmt_int(a)}·{fmt_int(b)}·{cos_c}={fmt_int(c2)}", "substitute"),
                step(f"c={answer}", "result"),
            )
            question = f"In triangle $ABC$, $a={fmt_int(a)}$, $b={fmt_int(b)}$, $C={_fmt_pi_multiple(angle_c)}$ rad. {{{{GEOMETRY_FIND_QUERY}}}} $c$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "arc_length_radian":
            radius, theta = rng.choice([(6, Fraction(1, 3)), (8, Fraction(1, 2)), (12, Fraction(5, 6)), (18, Fraction(2, 3))])
            answer = _fmt_pi_multiple(radius * theta)
            steps = (
                dsl("given: r,t_rad", "given"),
                dsl("goal: s", "goal"),
                dsl("use: arc_len_rad", "use_theorem"),
                dsl("fact: s=rt", "fact"),
                step("s=rt", "formula"),
                step(f"s={fmt_int(radius)}·{_fmt_pi_multiple(theta)}", "substitute"),
                step(f"s={answer}", "result"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} $s$ when $s=rt$, $r={fmt_int(radius)}$, $t={_fmt_pi_multiple(theta)}$ rad."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "sector_area_radian":
            radius, theta = rng.choice([(4, Fraction(1, 2)), (6, Fraction(1, 3)), (12, Fraction(1, 6)), (10, Fraction(2, 3))])
            answer = _fmt_pi_multiple(Fraction(radius * radius, 2) * theta)
            steps = (
                dsl("given: r,t_rad", "given"),
                dsl("goal: A", "goal"),
                dsl("use: area_rad", "use_theorem"),
                dsl("fact: A=r²t/2", "fact"),
                step("A=r²t/2", "formula"),
                step(f"A={fmt_int(radius)}²·{_fmt_pi_multiple(theta)}/2", "substitute"),
                step(f"A={answer}", "result"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} $A$ when $A=r²t/2$, $r={fmt_int(radius)}$, $t={_fmt_pi_multiple(theta)}$ rad."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "angular_speed_from_revolutions":
            revolutions, minutes = rng.choice([(3, 2), (5, 2), (7, 4), (9, 3)])
            answer = f"{_fmt_pi_multiple(Fraction(2 * revolutions, minutes))} rad/min"
            steps = (
                dsl("given: rev(n), time(t)", "given"),
                dsl("goal: w_rad_per_min", "goal"),
                dsl("use: 1_rev=2π_rad", "use_theorem"),
                dsl("fact: w=2πn/t", "fact"),
                step(f"w=2π·{fmt_int(revolutions)}/{fmt_int(minutes)}", "convert"),
                step(f"w={_fmt_pi_multiple(Fraction(2 * revolutions, minutes))}", "simplify"),
                step(f"w={answer}", "result"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} $w$ in rad/min for $n={fmt_int(revolutions)}$ rev, $t={fmt_int(minutes)}$ min."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "revolution_to_radian":
            revolutions = rng.choice([1, 2, 3, 5, 10])
            answer = f"{_fmt_pi_multiple(2 * revolutions)} rad"
            steps = (
                dsl("given: rev(n)", "given"),
                dsl("goal: x_rad", "goal"),
                dsl("use: 1_rev=2π_rad", "use_theorem"),
                dsl("fact: x=2πn", "fact"),
                step(f"x=2π·{fmt_int(revolutions)}", "convert"),
                step(f"x={_fmt_pi_multiple(2 * revolutions)}", "simplify"),
                step(f"x={answer}", "result"),
            )
            question = f"{{{{GEOMETRY_RECOVER_QUERY}}}} $x$ in rad for $n={fmt_int(revolutions)}$ rev."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "reject_degree_angle_in_radian_formula":
            radius, degrees = rng.choice([(8, 60), (10, 90), (12, 120), (18, 30)])
            steps = (
                dsl("given: r,D_deg", "given"),
                dsl("goal: formula_gate", "goal"),
                dsl("use: rad_formula_precondition", "use_theorem"),
                dsl("fact: s=rt_requires_rad", "fact"),
                step(f"r={fmt_int(radius)},t={fmt_degree(degrees)}", "read_units"),
                step("unit(t)=deg≠rad", "precondition_fails"),
                step("reject_degree_angle", "result"),
            )
            question = f"{{{{GEOMETRY_DETERMINE_QUERY}}}} unit gate for $s=rt$, $r={fmt_int(radius)}$, $t={fmt_degree(degrees)}$."
            return _problem(question=question, steps=steps, answer="reject_degree_angle", stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "mixed_degree_radian_sum":
            theta, degrees = rng.choice([(Fraction(1, 3), 60), (Fraction(1, 4), 45), (Fraction(1, 6), 150), (Fraction(2, 3), 120)])
            converted = Fraction(degrees, 180)
            answer = _fmt_pi_multiple(theta + converted)
            steps = (
                dsl("given: A_rad,D_deg", "given"),
                dsl("goal: t_rad", "goal"),
                dsl("use: deg_to_rad_before_sum", "use_theorem"),
                dsl("fact: t=A+Dπ/180", "fact"),
                step(f"D={fmt_degree(degrees)}={_fmt_pi_multiple(converted)}", "convert"),
                step(f"t={_fmt_pi_multiple(theta)}+{_fmt_pi_multiple(converted)}", "sum"),
                step(f"t={answer}", "result"),
            )
            question = f"Angle $A={_fmt_pi_multiple(theta)}$ rad and $D={fmt_degree(degrees)}$. {{{{GEOMETRY_FIND_QUERY}}}} $t=A+D$ in rad."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "reject_mixed_degree_radian_law":
            a, b, degrees = rng.choice([(3, 5, 60), (5, 5, 120), (7, 8, 90)])
            steps = (
                dsl("given: a,b,C_deg", "given"),
                dsl("goal: law_cos_gate", "goal"),
                dsl("use: rad_formula_precondition", "use_theorem"),
                dsl("fact: cosC_rad_gate", "fact"),
                step(f"a={fmt_int(a)},b={fmt_int(b)},C={fmt_degree(degrees)}", "read_units"),
                step("unit(C)=deg≠rad", "precondition_fails"),
                step("reject_mixed_units", "result"),
            )
            question = f"{{{{GEOMETRY_DETERMINE_QUERY}}}} rad gate for $c²=a²+b²−2abcos(C)$ with $a={fmt_int(a)}$, $b={fmt_int(b)}$, $C={fmt_degree(degrees)}$."
            return _problem(question=question, steps=steps, answer="reject_mixed_units", stage=self.stage, problem_type=problem_type, radianize=False)

        raise ValueError(f"unsupported problem_type {problem_type!r}; expected {self.problem_types!r}")


@GeneratorRegistry.register("trig_radian_triangle_bridge_10_11")
class TrigRadianTriangleBridgeGenerator(_MissingGeometryBase):
    @property
    def stage(self) -> str:
        return "10.11"

    @property
    def problem_types(self) -> List[str]:
        return [
            "sin_exact_ratio",
            "cos_exact_ratio",
            "inverse_sin_exact",
            "inverse_cos_exact",
            "law_sines_radian",
            "law_cosines_radian",
            "reject_deg_in_trig",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        exact = {
            Fraction(1, 6): ("1/2", "√3/2"),
            Fraction(1, 4): ("√2/2", "√2/2"),
            Fraction(1, 3): ("√3/2", "1/2"),
            Fraction(1, 2): ("1", "0"),
        }

        if problem_type == "sin_exact_ratio":
            t = rng.choice([Fraction(1, 6), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2)])
            answer = exact[t][0]
            steps = (
                dsl("given: t_rad", "given"),
                dsl("goal: sin(t)", "goal"),
                dsl("use: unit_circle", "use_theorem"),
                dsl("fact: sin(t)=y", "fact"),
                step(f"t={_fmt_pi_multiple(t)}", "read_angle"),
                step(f"y={answer}", "lookup"),
                step(f"sin(t)={answer}", "result"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} $sin(t)$ for $t={_fmt_pi_multiple(t)}$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "cos_exact_ratio":
            t = rng.choice([Fraction(0), Fraction(1, 6), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2)])
            cos_value = "1" if t == 0 else exact[t][1]
            steps = (
                dsl("given: t_rad", "given"),
                dsl("goal: cos(t)", "goal"),
                dsl("use: unit_circle", "use_theorem"),
                dsl("fact: cos(t)=x", "fact"),
                step(f"t={_fmt_pi_multiple(t)}", "read_angle"),
                step(f"x={cos_value}", "lookup"),
                step(f"cos(t)={cos_value}", "result"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} $cos(t)$ for $t={_fmt_pi_multiple(t)}$."
            return _problem(question=question, steps=steps, answer=cos_value, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "inverse_sin_exact":
            t, value = rng.choice([(Fraction(1, 6), "1/2"), (Fraction(1, 4), "√2/2"), (Fraction(1, 3), "√3/2"), (Fraction(1, 2), "1")])
            steps = (
                dsl("given: sin(t)=v", "given"),
                dsl("goal: t_zero_to_π/2", "goal"),
                dsl("use: inverse_unit_circle", "use_theorem"),
                dsl("fact: sin(t)=v", "fact"),
                step(f"v={value}", "read_value"),
                step(f"sin({_fmt_pi_multiple(t)})={value}", "unit_circle"),
                step(f"t={_fmt_pi_multiple(t)}", "result"),
            )
            question = f"{{{{GEOMETRY_RECOVER_QUERY}}}} $t$ if $0≤t≤π/2$ and $sin(t)={value}$."
            return _problem(question=question, steps=steps, answer=_fmt_pi_multiple(t), stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "inverse_cos_exact":
            t, value = rng.choice([(Fraction(0), "1"), (Fraction(1, 6), "√3/2"), (Fraction(1, 4), "√2/2"), (Fraction(1, 3), "1/2"), (Fraction(1, 2), "0")])
            steps = (
                dsl("given: cos(t)=v", "given"),
                dsl("goal: t_in_0_to_π/2", "goal"),
                dsl("use: inverse_unit_circle", "use_theorem"),
                dsl("fact: cos(t)=v", "fact"),
                step(f"v={value}", "read_value"),
                step(f"cos({_fmt_pi_multiple(t)})={value}", "unit_circle"),
                step(f"t={_fmt_pi_multiple(t)}", "result"),
            )
            question = f"{{{{GEOMETRY_RECOVER_QUERY}}}} $t$ if $0≤t≤π/2$ and $cos(t)={value}$."
            return _problem(question=question, steps=steps, answer=_fmt_pi_multiple(t), stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "law_sines_radian":
            a, A, B = rng.choice([(6, Fraction(1, 6), Fraction(1, 3)), (8, Fraction(1, 4), Fraction(1, 4)), (10, Fraction(1, 6), Fraction(1, 2))])
            sin_a, sin_b = exact[A][0], exact[B][0]
            answers = {
                (6, Fraction(1, 6), Fraction(1, 3)): "6√3",
                (8, Fraction(1, 4), Fraction(1, 4)): "8",
                (10, Fraction(1, 6), Fraction(1, 2)): "20",
            }
            answer = answers[(a, A, B)]
            # sin(B)/sin(A) evaluated as an exact ratio, so the middle line shows
            # real work (a·ratio) distinct from the folded final answer.
            ratios = {
                (6, Fraction(1, 6), Fraction(1, 3)): "√3",
                (8, Fraction(1, 4), Fraction(1, 4)): "1",
                (10, Fraction(1, 6), Fraction(1, 2)): "2",
            }
            ratio = ratios[(a, A, B)]
            steps = (
                dsl("given: a,A,B", "given"),
                dsl("goal: b", "goal"),
                dsl("use: law_sines", "use_theorem"),
                dsl("fact: b=a·sin(B)/sin(A)", "fact"),
                step(f"b={fmt_int(a)}·{sin_b}/{sin_a}", "substitute"),
                step(f"b={fmt_int(a)}·{ratio}", "ratio"),
                step(f"b={answer}", "result"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} $b$ if $a={fmt_int(a)}$, $A={_fmt_pi_multiple(A)}$, $B={_fmt_pi_multiple(B)}$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "law_cosines_radian":
            a, b, C, cos_c, answer = rng.choice(
                [
                    (5, 5, Fraction(1, 3), "1/2", "25"),
                    (7, 7, Fraction(1, 2), "0", "98"),
                    (6, 8, Fraction(1, 3), "1/2", "52"),
                ]
            )
            steps = (
                dsl("given: a,b,C", "given"),
                dsl("goal: c²", "goal"),
                dsl("use: law_cosines", "use_theorem"),
                dsl("fact: c²=a²+b²−2abcos(C)", "fact"),
                step(f"cos(C)={cos_c}", "lookup"),
                step(f"c²={fmt_int(a)}²+{fmt_int(b)}²−2·{fmt_int(a)}·{fmt_int(b)}·{cos_c}", "substitute"),
                step(f"c²={answer}", "result"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} $c²$ if $a={fmt_int(a)}$, $b={fmt_int(b)}$, $C={_fmt_pi_multiple(C)}$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, radianize=False)

        if problem_type == "reject_deg_in_trig":
            t = rng.choice([30, 45, 60, 90])
            steps = (
                dsl("given: t_deg", "given"),
                dsl("goal: rad_gate", "goal"),
                dsl("use: rad_input_precondition", "use_theorem"),
                dsl("fact: rad_gate", "fact"),
                step(f"t={fmt_degree(t)}", "read_units"),
                step("unit(t)=deg≠rad", "precondition_fails"),
                step("reject_unit", "result"),
            )
            question = f"{{{{GEOMETRY_DETERMINE_QUERY}}}} unit gate for $sin(t)$ when $t={fmt_degree(t)}$."
            return _problem(question=question, steps=steps, answer="reject_unit", stage=self.stage, problem_type=problem_type, radianize=False)

        raise ValueError(f"unsupported problem_type {problem_type!r}; expected {self.problem_types!r}")
