"""Coordinate and set notation bridge generator for Stage 11.17."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from fractions import Fraction
from typing import List, Optional, Sequence

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = ["CoordinateSetNotationBridgeGenerator"]


@dataclass(frozen=True)
class _AngleCase:
    theta: str
    cos: str
    sin: str


ANGLE_CASES: tuple[_AngleCase, ...] = (
    _AngleCase("0", "1", "0"),
    _AngleCase("π/6", "√3/2", "1/2"),
    _AngleCase("π/4", "√2/2", "√2/2"),
    _AngleCase("π/3", "1/2", "√3/2"),
    _AngleCase("π/2", "0", "1"),
    _AngleCase("π", "-1", "0"),
    _AngleCase("3π/2", "0", "-1"),
)


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _fmt_int(value: int) -> str:
    return str(value)


def _fmt_frac(value: Fraction | int) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return _fmt_int(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def _pair(a: int | Fraction | str, b: int | Fraction | str) -> str:
    return f"({_fmt_frac(a) if not isinstance(a, str) else a},{_fmt_frac(b) if not isinstance(b, str) else b})"


def _vec(a: int, b: int) -> str:
    return _pair(a, b)


def _space(dim: int) -> str:
    return "R" if dim == 1 else f"R^{dim}"


# problem_type -> (goal quantity, rule key). The rule key is the `use:`
# payload the geometry trace contract validates
# (`traces/geometry.py::SUPPORTED_GEOMETRY_THEOREM_KEYS`); it names the rule
# the body applies, the way `use: ptolemy` does on 11.1. Before 2026-09-04
# the header was `given: coordinate_set_notation_bridge` / `goal:
# <problem_type>` / `use: coordinate_set_notation_bridge`: the generator's
# registry name twice, and no quantity.
_HEADERS: dict[str, tuple[str, str]] = {
    "point_plus_vector": ("Q", "vector_translation"),
    "vector_from_points": ("AB", "vector_difference"),
    "zero_vector_gate": ("zero(v)", "zero_vector_test"),
    "real_membership": ("x∈R", "set_membership"),
    "rn_membership_gate": ("x∈R^n", "set_membership"),
    "interval_endpoint": ("x∈I", "interval_membership"),
    "interval_empty": ("I", "interval_emptiness"),
    "set_builder_roster": ("S", "set_builder"),
    "set_builder_empty": ("S", "set_builder"),
    "distance": ("d(A,B)", "distance_formula"),
    "midpoint": ("M", "midpoint_formula"),
    "locus_line": ("locus", "locus_equation"),
    "locus_circle": ("locus", "circle_equation"),
    "polar_to_cartesian": ("(x,y)", "polar_conversion"),
    "cartesian_to_polar": ("(r,t)", "polar_conversion"),
}


def _problem(*, question: str, steps: Sequence[ReasoningStep], answer: str, problem_type: str) -> Problem:
    goal, rule = _HEADERS[problem_type]
    # `given:` carries no data (the question does); stating the instance here
    # means threading the values through all 15 builders, recorded as open in
    # the metadata-sweep note.
    header = (
        ReasoningStep(content="given: P0", operation="given"),
        ReasoningStep(content=f"goal: {goal}", operation="goal"),
        ReasoningStep(content=f"use: {rule}", operation="use_theorem"),
    )
    return Problem(
        question_template=question,
        steps=header + tuple(steps),
        answer=answer,
        stage="11.17",
        domain=Domain.GEOMETRY,
        problem_type=problem_type,
        difficulty=1.0,
        spin_slots={},
        numeric_answer=None,
        symbolic_answer=answer,
    )


def _choice(rng: random.Random, values: Sequence):
    return values[rng.randrange(len(values))]


def _ask(rng: random.Random, templates: Sequence[str], **values: str) -> str:
    return _choice(rng, templates).format(**values)


def _sqrt_text(value: int) -> str:
    root = math.isqrt(value)
    if root * root == value:
        return _fmt_int(root)
    factor = 1
    for candidate in range(root, 1, -1):
        square = candidate * candidate
        if value % square == 0:
            factor = candidate
            value //= square
            break
    return f"√{value}" if factor == 1 else f"{factor}√{value}"


def _square_shift(var: str, center: int) -> str:
    if center == 0:
        return f"{var}^2"
    if center > 0:
        return f"({var}-{center})^2"
    return f"({var}+{abs(center)})^2"


def _mul_trig(radius: int, value: str) -> str:
    if radius == 0 or value == "0":
        return "0"
    if value == "1":
        return _fmt_int(radius)
    if value == "-1":
        return _fmt_int(-radius)
    sign = "-" if value.startswith("-") else ""
    atom = value[1:] if sign else value
    if atom == "1/2":
        return _fmt_frac(Fraction(-radius if sign else radius, 2))
    if atom in {"√2/2", "√3/2"}:
        radical = atom[1]
        coefficient = Fraction(-radius if sign else radius, 2)
        if coefficient == 1:
            return f"√{radical}"
        if coefficient == -1:
            return f"-√{radical}"
        if coefficient.denominator == 1:
            return f"{coefficient.numerator}√{radical}"
        return f"{coefficient.numerator}√{radical}/{coefficient.denominator}"
    return f"{radius}({value})"


class _CoordinateBridgeBase(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("coordinate_set_notation_bridge_11_17")
class CoordinateSetNotationBridgeGenerator(_CoordinateBridgeBase):
    @property
    def stage(self) -> str:
        return "11.17"

    @property
    def problem_types(self) -> List[str]:
        return [
            "point_plus_vector",
            "vector_from_points",
            "zero_vector_gate",
            "real_membership",
            "rn_membership_gate",
            "interval_endpoint",
            "interval_empty",
            "set_builder_roster",
            "set_builder_empty",
            "distance",
            "midpoint",
            "locus_line",
            "locus_circle",
            "polar_to_cartesian",
            "cartesian_to_polar",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or _choice(rng, self.problem_types)
        if problem_type not in self.problem_types:
            raise ValueError(f"unsupported problem_type: {problem_type}")
        method = getattr(self, f"_generate_{problem_type}")
        return method(rng)

    def _generate_point_plus_vector(self, rng: random.Random) -> Problem:
        px, py, vx, vy = _choice(rng, ((0, 0, 0, 0), (2, -1, 3, 4), (-3, 5, 3, -5), (7, 0, -2, 6)))
        answer = _pair(px + vx, py + vy)
        question = _ask(
            rng,
            (
                "Let $P={p}$ and $v={v}$. Find $P+v$.",
                "Move $P={p}$ by $v={v}$.",
                "$P={p}$, $v={v}$. What coordinate is $Q=P+v$?",
            ),
            p=_pair(px, py),
            v=_vec(vx, vy),
        )
        steps = (
            _step(f"P={_pair(px, py)}", "given"),
            _step(f"v={_vec(vx, vy)}", "given"),
            _step("Q=P+v", "formula"),
            _step(f"Q={answer}", "calc"),
        )
        return _problem(question=question, steps=steps, answer=answer, problem_type="point_plus_vector")

    def _generate_vector_from_points(self, rng: random.Random) -> Problem:
        ax, ay, bx, by = _choice(rng, ((0, 0, 0, 0), (1, 2, 5, -1), (-4, 3, 2, 3), (6, -2, -1, 4)))
        answer = _vec(bx - ax, by - ay)
        question = _ask(
            rng,
            (
                "Find vector $AB$ for $A={a}$ and $B={b}$.",
                "$A={a}$, $B={b}$. Write vector $AB$.",
                "From ${a}$ to ${b}$, what is the vector?",
            ),
            a=_pair(ax, ay),
            b=_pair(bx, by),
        )
        steps = (
            _step(f"A={_pair(ax, ay)}", "given"),
            _step(f"B={_pair(bx, by)}", "given"),
            _step("AB=(x_B-x_A,y_B-y_A)", "formula"),
            _step(f"AB={answer}", "calc"),
        )
        return _problem(question=question, steps=steps, answer=answer, problem_type="vector_from_points")

    def _generate_zero_vector_gate(self, rng: random.Random) -> Problem:
        vx, vy = _choice(rng, ((0, 0), (0, 5), (-3, 0), (4, -4)))
        answer = "true" if (vx, vy) == (0, 0) else "false"
        question = _ask(
            rng,
            (
                "Is $v={v}$ the zero vector?",
                "Check whether ${v}$ equals the zero vector.",
                "$v={v}$. Is $v=0$?",
            ),
            v=_vec(vx, vy),
        )
        steps = (
            _step(f"v={_vec(vx, vy)}", "given"),
            _step(f"v=(0,0)={answer}", "gate"),
            _step(f"zero(v)={answer}", "result"),
        )
        return _problem(question=question, steps=steps, answer=answer, problem_type="zero_vector_gate")

    def _generate_real_membership(self, rng: random.Random) -> Problem:
        obj, dim, target_dim = _choice(
            rng,
            (
                ("5", 1, 1),
                (_pair(0, 0), 2, 1),
                ("-3", 1, 1),
                ("(1,0,-1)", 3, 1),
            ),
        )
        answer = "true" if dim == target_dim else "false"
        question = _ask(
            rng,
            (
                "Is ${obj}$ an element of $R$?",
                "Decide membership: ${obj} in R$.",
                "For object ${obj}$, is it in $R$?",
            ),
            obj=obj,
        )
        steps = (
            _step(f"x={obj}", "given"),
            _step(f"dim(x)={dim}", "calc"),
            _step("R_dim=1", "fact"),
            _step(f"gate:dim(x)=1={answer}", "gate"),
            _step(f"x∈R={answer}", "result"),
        )
        return _problem(question=question, steps=steps, answer=answer, problem_type="real_membership")

    def _generate_rn_membership_gate(self, rng: random.Random) -> Problem:
        obj, dim, target_dim = _choice(
            rng,
            (
                (_pair(0, 0), 2, 2),
                ("(2,-1,0)", 3, 2),
                ("(1,0,-1)", 3, 3),
                (_pair(7, -4), 2, 4),
                ("(0,0,0,0)", 4, 4),
            ),
        )
        answer = "true" if dim == target_dim else "false"
        space = _space(target_dim)
        question = _ask(
            rng,
            (
                "Is ${obj}$ an element of ${space}$?",
                "Check whether ${obj} in {space}$.",
                "$x={obj}$. Check $x in {space}$.",
            ),
            obj=obj,
            space=space,
        )
        steps = (
            _step(f"x={obj}", "given"),
            _step(f"dim(x)={dim}", "calc"),
            _step(f"{space}_dim={target_dim}", "fact"),
            _step(f"gate:dim(x)={target_dim}={answer}", "gate"),
            _step(f"x∈{space}={answer}", "result"),
        )
        return _problem(question=question, steps=steps, answer=answer, problem_type="rn_membership_gate")

    def _generate_interval_endpoint(self, rng: random.Random) -> Problem:
        label, x, gate, answer = _choice(
            rng,
            (
                ("[-2,3)", -2, "-2<=x<3", "true"),
                ("[-2,3)", 3, "-2<=x<3", "false"),
                ("(0,5]", 0, "0<x<=5", "false"),
                ("(0,5]", 5, "0<x<=5", "true"),
                ("[1,1]", 1, "1<=x<=1", "true"),
            ),
        )
        question = _ask(
            rng,
            (
                "For interval ${i}$, is $x={x}$ included?",
                "Check endpoint membership: ${x} in {i}$.",
                "$I={i}$. Determine whether ${x} in I$.",
            ),
            i=label,
            x=_fmt_int(x),
        )
        steps = (
            _step(f"I={label}", "given"),
            _step(f"x={_fmt_int(x)}", "given"),
            _step(f"valid({gate})={answer}", "gate"),
            _step(f"x∈I={answer}", "result"),
        )
        return _problem(question=question, steps=steps, answer=answer, problem_type="interval_endpoint")

    def _generate_interval_empty(self, rng: random.Random) -> Problem:
        label, gate = _choice(rng, (("(2,2)", "2<x<2"), ("[4,3]", "4<=x<=3"), ("(0,0]", "0<x<=0")))
        question = _ask(
            rng,
            (
                "Convert interval ${i}$ to a set status.",
                "Is interval ${i}$ empty?",
                "$I={i}$. Give the set.",
            ),
            i=label,
        )
        steps = (
            _step(f"I={label}", "given"),
            _step(f"gate:{gate}=false", "gate"),
            _step("I=∅", "result"),
        )
        return _problem(question=question, steps=steps, answer="∅", problem_type="interval_empty")

    def _generate_set_builder_roster(self, rng: random.Random) -> Problem:
        cond, values = _choice(
            rng,
            (
                ("-2<=x<3", (-2, -1, 0, 1, 2)),
                ("0<=x<=4", (0, 1, 2, 3, 4)),
                ("-1<x<=2", (0, 1, 2)),
                ("x^2<=4", (-2, -1, 0, 1, 2)),
            ),
        )
        roster = "{" + ",".join(_fmt_int(value) for value in values) + "}"
        question = _ask(
            rng,
            (
                "Convert $S={{x in Z; {cond}}}$ to a list.",
                "Write the list for $S={{x in Z | {cond}}}$.",
                "List integer set $S={{x in Z; {cond}}}$.",
            ),
            cond=cond,
        )
        steps = (
            _step("x∈Z", "given"),
            _step(cond, "gate"),
            _step("x=" + ",".join(_fmt_int(value) for value in values), "calc"),
            _step(f"S={roster}", "result"),
        )
        return _problem(question=question, steps=steps, answer=roster, problem_type="set_builder_roster")

    def _generate_set_builder_empty(self, rng: random.Random) -> Problem:
        cond = _choice(rng, ("1<x<2", "x^2=-1", "3<=x<3"))
        question = _ask(
            rng,
            (
                "Convert $S={{x in Z; {cond}}}$ to a list.",
                "Write the list for $S={{x in Z | {cond}}}$.",
                "List integer set $S={{x in Z; {cond}}}$.",
            ),
            cond=cond,
        )
        steps = (
            _step("x∈Z", "given"),
            _step(cond, "gate"),
            _step("x=∅", "calc"),
            _step("S=∅", "result"),
        )
        return _problem(question=question, steps=steps, answer="∅", problem_type="set_builder_empty")

    def _generate_distance(self, rng: random.Random) -> Problem:
        ax, ay, bx, by = _choice(rng, ((0, 0, 3, 4), (-1, 2, -1, 2), (1, 1, 3, 3), (-2, -3, 4, 5)))
        dx = bx - ax
        dy = by - ay
        d2 = dx * dx + dy * dy
        answer = _sqrt_text(d2)
        question = _ask(
            rng,
            (
                "Find the distance from ${a}$ to ${b}$.",
                "$A={a}$, $B={b}$. Compute $AB$.",
                "What is the coordinate distance between ${a}$ and ${b}$?",
            ),
            a=_pair(ax, ay),
            b=_pair(bx, by),
        )
        steps = (
            _step(f"A={_pair(ax, ay)}", "given"),
            _step(f"B={_pair(bx, by)}", "given"),
            _step(f"dx={_fmt_int(dx)},dy={_fmt_int(dy)}", "calc"),
            _step(f"d^2={dx * dx}+{dy * dy}={d2}", "calc"),
            _step(f"d={answer}", "result"),
        )
        return _problem(question=question, steps=steps, answer=answer, problem_type="distance")

    def _generate_midpoint(self, rng: random.Random) -> Problem:
        ax, ay, bx, by = _choice(rng, ((0, 0, 4, 6), (-1, 2, 3, -4), (1, 1, 2, 2), (-5, 7, 5, -7)))
        mx = Fraction(ax + bx, 2)
        my = Fraction(ay + by, 2)
        answer = _pair(mx, my)
        question = _ask(
            rng,
            (
                "Find the midpoint of ${a}$ and ${b}$.",
                "$A={a}$, $B={b}$. Compute midpoint $M$.",
                "What coordinate is halfway from ${a}$ to ${b}$?",
            ),
            a=_pair(ax, ay),
            b=_pair(bx, by),
        )
        steps = (
            _step(f"A={_pair(ax, ay)}", "given"),
            _step(f"B={_pair(bx, by)}", "given"),
            _step("M_x=(x_A+x_B)/2", "formula"),
            _step("M_y=(y_A+y_B)/2", "formula"),
            _step(f"M={answer}", "result"),
        )
        return _problem(question=question, steps=steps, answer=answer, problem_type="midpoint")

    def _generate_locus_line(self, rng: random.Random) -> Problem:
        axis, value = _choice(rng, (("x", 0), ("x", 3), ("y", -2), ("y", 5)))
        answer = f"{axis}={_fmt_int(value)}"
        question = _ask(
            rng,
            (
                "Give the line equation for all points with ${axis}={value}$.",
                "Which locus has fixed coordinate ${axis}={value}$?",
                "Write the coordinate locus: ${axis}={value}$.",
            ),
            axis=axis,
            value=_fmt_int(value),
        )
        # The given states the free-coordinate point form (x free when axis=y, and
        # vice versa) so it stays distinct from the bare line-equation answer.
        point = f"({_fmt_int(value)},y)" if axis == "x" else f"(x,{_fmt_int(value)})"
        steps = (
            _step(f"P={point}", "given"),
            _step(f"L_eq:{axis}={_fmt_int(value)}", "set"),
            _step(answer, "result"),
        )
        return _problem(question=question, steps=steps, answer=answer, problem_type="locus_line")

    def _generate_locus_circle(self, rng: random.Random) -> Problem:
        h, k, radius = _choice(rng, ((0, 0, 5), (2, -1, 3), (-3, 4, 2), (0, 0, 0)))
        answer = f"{_square_shift('x', h)}+{_square_shift('y', k)}={radius * radius}"
        question = _ask(
            rng,
            (
                "Find the circle equation with center ${c}$ and radius ${r}$.",
                "$C={c}$, $r={r}$. Write the locus equation.",
                "All points at distance ${r}$ from ${c}$ form what equation?",
            ),
            c=_pair(h, k),
            r=_fmt_int(radius),
        )
        steps = (
            _step(f"C={_pair(h, k)}", "given"),
            _step(f"r={_fmt_int(radius)}", "given"),
            _step("(x-h)^2+(y-k)^2=r^2", "formula"),
            _step(answer, "result"),
        )
        return _problem(question=question, steps=steps, answer=answer, problem_type="locus_circle")

    def _generate_polar_to_cartesian(self, rng: random.Random) -> Problem:
        radius = _choice(rng, (0, 2, 4, 6))
        angle = _choice(rng, ANGLE_CASES)
        x = _mul_trig(radius, angle.cos)
        y = _mul_trig(radius, angle.sin)
        answer = _pair(x, y)
        question = _ask(
            rng,
            (
                "Convert $r={r}$, $t={t}$ to $(x,y)$.",
                "For $r={r}$ and $t={t}$, find $(x,y)$.",
                "$r={r}$, $t={t}$. Give cartesian form.",
            ),
            r=_fmt_int(radius),
            t=angle.theta,
        )
        steps = (
            _step("x=r*cos(t)", "formula"),
            _step("y=r*sin(t)", "formula"),
            _step(f"cos({angle.theta})={angle.cos}", "fact"),
            _step(f"sin({angle.theta})={angle.sin}", "fact"),
            _step(f"x={_fmt_int(radius)}({angle.cos})={x}", "calc"),
            _step(f"y={_fmt_int(radius)}({angle.sin})={y}", "calc"),
            _step(f"(x,y)={answer}", "result"),
        )
        return _problem(question=question, steps=steps, answer=answer, problem_type="polar_to_cartesian")

    def _generate_cartesian_to_polar(self, rng: random.Random) -> Problem:
        x, y, radius, theta = _choice(rng, ((0, 0, 0, "0"), (4, 0, 4, "0"), (0, 5, 5, "π/2"), (-3, 0, 3, "π"), (0, -2, 2, "3π/2")))
        answer = f"({_fmt_int(radius)},{theta})"
        question = _ask(
            rng,
            (
                "Convert $P={p}$ to $(r,t)$ form.",
                "For $P={p}$, find $(r,t)$.",
                "$P={p}$. Give exact $(r,t)$.",
            ),
            p=_pair(x, y),
        )
        if radius == 0:
            steps = (
                _step(f"P={_pair(x, y)}", "given"),
                _step("r^2=x^2+y^2=0", "calc"),
                _step("r=0", "result"),
                _step("t=0", "canon"),
                _step(f"rt={answer}", "result"),
            )
        else:
            steps = (
                _step(f"P={_pair(x, y)}", "given"),
                _step(f"r^2={x * x}+{y * y}={radius * radius}", "calc"),
                _step(f"r={radius}", "result"),
                _step(f"cos(t)={_fmt_frac(Fraction(x, radius))}", "calc"),
                _step(f"sin(t)={_fmt_frac(Fraction(y, radius))}", "calc"),
                _step(f"t={theta}", "result"),
                _step(f"rt={answer}", "result"),
            )
        return _problem(question=question, steps=steps, answer=answer, problem_type="cartesian_to_polar")
