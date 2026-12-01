"""Stage 10 trig notation and geometry bridge generators."""

from __future__ import annotations

import random
from fractions import Fraction
from typing import List, Optional, Sequence

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_notation import MINUS

__all__ = [
    "TrigFunctionDensityGenerator",
    "TrigGeometryApplicationsGenerator",
]


def _step(content: str, operation: str = "calc") -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _choice(rng: random.Random, values: Sequence):
    return values[rng.randrange(len(values))]


def _fmt_int(value: int) -> str:
    return f"{MINUS}{abs(value)}" if value < 0 else str(value)


def _fmt_frac(value: Fraction | int) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return _fmt_int(value.numerator)
    if value.numerator < 0:
        return f"{MINUS}{abs(value.numerator)}/{value.denominator}"
    return f"{value.numerator}/{value.denominator}"


def _fmt_pi(value: Fraction | int) -> str:
    value = Fraction(value)
    if value == 0:
        return "0"

    sign = MINUS if value < 0 else ""
    magnitude = abs(value)
    if magnitude == 1:
        return f"{sign}π"
    if magnitude.denominator == 1:
        return f"{sign}{magnitude.numerator}π"
    if magnitude.numerator == 1:
        return f"{sign}π/{magnitude.denominator}"
    return f"{sign}{magnitude.numerator}π/{magnitude.denominator}"


def _normalize_turn(value: Fraction) -> Fraction:
    return Fraction(value.numerator % (2 * value.denominator), value.denominator)


def _deg(degrees: int) -> str:
    return f"{_fmt_int(degrees)}°"


def _question(rng: random.Random, templates: Sequence[str], **values: str) -> str:
    return _choice(rng, templates).format(**values)


def _problem(
    *,
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    stage: str,
    problem_type: str,
) -> Problem:
    theorem_keys = {
        "sin_zero_axis": "unit_circle_exact",
        "cos_pi_axis": "unit_circle_exact",
        "tan_defined_ratio": "unit_circle_exact",
        "tan_undefined_pi_half": "unit_circle_exact",
        "inverse_arccos_range": "arccos_exact",
        "inverse_arcsin_range": "arcsin_exact",
        "identity_unit_circle": "unit_circle",
        "identity_tan_sec": "unit_circle",
        "coterminal_full_turn": "mod_2π",
        "coterminal_negative": "mod_2π",
        "degree_radian_value": "deg_to_rad",
        "triangle_area_radian": "area_rad",
        "triangle_area_degree_convert": "area_rad",
        "chord_length": "chord_length_rad",
        "arc_length_zero": "arc_len_rad",
        "arc_length_full_turn": "arc_len_rad",
        "sector_area_radian": "sector_area_rad",
        "slope_angle_defined": "slope_tangent",
        "slope_angle_vertical": "slope_tangent",
        "angle_between_lines": "angle_between_lines",
        "law_sines_radian": "law_sines",
        "right_triangle_exact": "right_triangle_exact",
        "reject_degenerate_triangle": "nondegenerate_triangle_gate",
    }
    theorem_key = theorem_keys[problem_type]
    canonical_steps = (
        ReasoningStep(content=f"given: case={problem_type}", operation="given"),
        ReasoningStep(content=f"goal: solve({problem_type})", operation="goal"),
        ReasoningStep(content=f"use: {theorem_key}", operation="use_theorem"),
        *steps,
    )
    return Problem(
        question_template=question,
        steps=canonical_steps,
        answer=answer,
        stage=stage,
        domain=Domain.GEOMETRY,
        problem_type=problem_type,
        difficulty=1.0,
        spin_slots={},
        numeric_answer=None,
        symbolic_answer=answer,
    )


class _TrigBridgeBase(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("trig_function_density_10_12")
class TrigFunctionDensityGenerator(_TrigBridgeBase):
    @property
    def stage(self) -> str:
        return "10.12"

    @property
    def problem_types(self) -> List[str]:
        return [
            "sin_zero_axis",
            "cos_pi_axis",
            "tan_defined_ratio",
            "tan_undefined_pi_half",
            "inverse_arccos_range",
            "inverse_arcsin_range",
            "identity_unit_circle",
            "identity_tan_sec",
            "coterminal_full_turn",
            "coterminal_negative",
            "degree_radian_value",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "sin_zero_axis":
            angle = _choice(rng, (Fraction(0), Fraction(2)))
            answer = "0"
            angle_text = _fmt_pi(angle)
            question = _question(
                rng,
                (
                    "Compute $sin({t})$.",
                    "Evaluate $sin(t)$ for $t={t}$.",
                    "$t={t}$. Find $sin(t)$.",
                ),
                t=angle_text,
            )
            steps = (
                _step(f"t={angle_text}"),
                _step("Q0" if angle == 0 else "Q2π"),
                _step("sin(t)=0", "out"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "cos_pi_axis":
            angle, answer, quadrant = _choice(rng, ((Fraction(1), f"{MINUS}1", "Qπ"), (Fraction(2), "1", "Q2π")))
            angle_text = _fmt_pi(angle)
            question = _question(
                rng,
                (
                    "Find $cos({t})$.",
                    "$x={t}$. Compute $cos(x)$.",
                    "What is $cos(t)$ when $t={t}$?",
                ),
                t=angle_text,
            )
            steps = (
                _step(f"t={angle_text}"),
                _step(quadrant),
                _step(f"cos(t)={answer}", "out"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "tan_defined_ratio":
            angle, sin_value, cos_value, tan_value = _choice(
                rng,
                (
                    (Fraction(0), "0", "1", "0"),
                    (Fraction(1, 4), "√2/2", "√2/2", "1"),
                    (Fraction(7, 6), f"{MINUS}1/2", f"{MINUS}√3/2", "√3/3"),
                ),
            )
            angle_text = _fmt_pi(angle)
            question = _question(
                rng,
                (
                    "Compute $tan({t})$.",
                    "$t={t}$. Evaluate $tan(t)$.",
                    "Find the tangent value at ${t}$.",
                ),
                t=angle_text,
            )
            steps = (
                _step(f"sin({angle_text})={sin_value}"),
                _step(f"cos({angle_text})={cos_value}"),
                _step("tan(t)=sin(t)/cos(t)"),
                _step("gate: cos(t)≠0 = true", "gate"),
                _step(f"tan({angle_text})={tan_value}", "out"),
            )
            return _problem(question=question, steps=steps, answer=tan_value, stage=self.stage, problem_type=problem_type)

        if problem_type == "tan_undefined_pi_half":
            angle = _choice(rng, (Fraction(1, 2), Fraction(3, 2)))
            sin_value = "1" if angle == Fraction(1, 2) else f"{MINUS}1"
            angle_text = _fmt_pi(angle)
            question = _question(
                rng,
                (
                    "Find $tan({t})$.",
                    "Determine whether $tan(t)$ is defined for $t={t}$.",
                    "$t={t}$. Give $tan(t)$.",
                ),
                t=angle_text,
            )
            steps = (
                _step(f"sin({angle_text})={sin_value}"),
                _step(f"cos({angle_text})=0"),
                _step("tan(t)=sin(t)/cos(t)"),
                _step("gate: cos(t)≠0 = false", "gate"),
                _step(f"tan({angle_text})=undefined", "out"),
            )
            return _problem(question=question, steps=steps, answer="undefined", stage=self.stage, problem_type=problem_type)

        if problem_type == "inverse_arccos_range":
            value, angle = _choice(rng, ((f"{MINUS}1/2", Fraction(2, 3)), ("0", Fraction(1, 2)), ("1", Fraction(0))))
            angle_text = _fmt_pi(angle)
            question = _question(
                rng,
                (
                    "Which value is $arccos({v})$?",
                    "Recover $t$ from $arccos({v})=t$.",
                    "$cos(t)={v}$ and $0≤t≤π$. Find $t$.",
                ),
                v=value,
            )
            steps = (
                _step(f"cos({angle_text})={value}"),
                _step("range(arccos)=[0,π]"),
                _step(f"{angle_text}∈[0,π]"),
                _step(f"arccos({value})={angle_text}", "out"),
            )
            return _problem(question=question, steps=steps, answer=angle_text, stage=self.stage, problem_type=problem_type)

        if problem_type == "inverse_arcsin_range":
            value, angle = _choice(rng, ((f"{MINUS}1/2", Fraction(-1, 6)), ("0", Fraction(0)), ("1", Fraction(1, 2))))
            angle_text = _fmt_pi(angle)
            question = _question(
                rng,
                (
                    "Which value is $sin^{{-1}}({v})$?",
                    "$sin(t)={v}$ and $−π/2≤t≤π/2$. Find $t$.",
                    "Recover $t$ for $sin^{{-1}}({v})=t$.",
                ),
                v=value,
            )
            steps = (
                _step(f"sin({angle_text})={value}"),
                _step("range(sin^{-1})=[−π/2,π/2]"),
                _step(f"{angle_text}∈[−π/2,π/2]"),
                _step(f"sin^{{-1}}({value})={angle_text}", "out"),
            )
            return _problem(question=question, steps=steps, answer=angle_text, stage=self.stage, problem_type=problem_type)

        if problem_type == "identity_unit_circle":
            angle, sin_value, cos_value, sin_sq, cos_sq = _choice(
                rng,
                (
                    (Fraction(1, 6), "1/2", "√3/2", "1/4", "3/4"),
                    (Fraction(1, 4), "√2/2", "√2/2", "1/2", "1/2"),
                    (Fraction(1, 2), "1", "0", "1", "0"),
                ),
            )
            angle_text = _fmt_pi(angle)
            question = _question(
                rng,
                (
                    "Check $sin^2(t)+cos^2(t)$ for $t={t}$.",
                    "$t={t}$. Evaluate $sin^2(t)+cos^2(t)$.",
                    "Find the unit-circle identity value at ${t}$.",
                ),
                t=angle_text,
            )
            steps = (
                _step(f"sin(t)={sin_value}"),
                _step(f"cos(t)={cos_value}"),
                _step(f"sin²(t)={sin_sq}"),
                _step(f"cos²(t)={cos_sq}"),
                _step("sin²(t)+cos²(t)=1", "out"),
            )
            return _problem(question=question, steps=steps, answer="1", stage=self.stage, problem_type=problem_type)

        if problem_type == "identity_tan_sec":
            angle, tan_value, sec_value, tan_sq, sec_sq = _choice(
                rng,
                (
                    (Fraction(0), "0", "1", "0", "1"),
                    (Fraction(1, 4), "1", "√2", "1", "2"),
                    (Fraction(1, 3), "√3", "2", "3", "4"),
                ),
            )
            angle_text = _fmt_pi(angle)
            question = _question(
                rng,
                (
                    "Check $1+tan^2(t)=sec^2(t)$ for $t={t}$.",
                    "$t={t}$. Is $1+tan^2(t)=sec^2(t)$ true?",
                    "Evaluate the tan-sec identity at ${t}$.",
                ),
                t=angle_text,
            )
            steps = (
                _step(f"tan(t)={tan_value}"),
                _step(f"sec(t)={sec_value}"),
                _step(f"1+tan²(t)=1+{tan_sq}"),
                _step(f"sec²(t)={sec_sq}"),
                _step("1+tan²(t)=sec²(t)=true", "out"),
            )
            return _problem(question=question, steps=steps, answer="true", stage=self.stage, problem_type=problem_type)

        if problem_type == "coterminal_full_turn":
            raw = _choice(rng, (Fraction(2), Fraction(4), Fraction(-2)))
            normalized = _normalize_turn(raw)
            raw_text = _fmt_pi(raw)
            answer = _fmt_pi(normalized)
            question = _question(
                rng,
                (
                    "Reduce ${t}$ to $[0,2π)$.",
                    "Find $u∈[0,2π)$ for $t={t}$.",
                    "$t={t}$. Give $u$ modulo $2π$.",
                ),
                t=raw_text,
            )
            steps = (
                _step(f"t={raw_text}"),
                _step("u=t+2kπ"),
                _step(f"u={answer}"),
                _step("0≤u<2π=true", "out"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "coterminal_negative":
            raw = _choice(rng, (Fraction(-1, 2), Fraction(-1, 6), Fraction(-7, 4)))
            normalized = _normalize_turn(raw)
            raw_text = _fmt_pi(raw)
            answer = _fmt_pi(normalized)
            question = _question(
                rng,
                (
                    "Reduce ${t}$ to $[0,2π)$.",
                    "Find positive $u$ for $t={t}$.",
                    "$t={t}$. Compute $t$ mod $2π$.",
                ),
                t=raw_text,
            )
            steps = (
                _step(f"t={raw_text}"),
                _step("u=t+2π"),
                _step(f"u={answer}"),
                _step("0≤u<2π=true", "out"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "degree_radian_value":
            fn, degrees, radians, answer = _choice(
                rng,
                (
                    ("sin", 30, Fraction(1, 6), "1/2"),
                    ("cos", 180, Fraction(1), f"{MINUS}1"),
                    ("tan", 45, Fraction(1, 4), "1"),
                    ("sin", 0, Fraction(0), "0"),
                    ("cos", 360, Fraction(2), "1"),
                ),
            )
            degree_text = _deg(degrees)
            radian_text = _fmt_pi(radians)
            question = _question(
                rng,
                (
                    "Compute ${fn}({d})$.",
                    "Convert then evaluate ${fn}({d})$.",
                    "$x={d}$. Find ${fn}(x)$.",
                ),
                fn=fn,
                d=degree_text,
            )
            steps = (
                _step(f"{degree_text}={radian_text}"),
                _step(f"{fn}({radian_text})={answer}", "out"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")


@GeneratorRegistry.register("trig_geometry_applications_10_13")
class TrigGeometryApplicationsGenerator(_TrigBridgeBase):
    @property
    def stage(self) -> str:
        return "10.13"

    @property
    def problem_types(self) -> List[str]:
        return [
            "triangle_area_radian",
            "triangle_area_degree_convert",
            "chord_length",
            "arc_length_zero",
            "arc_length_full_turn",
            "sector_area_radian",
            "slope_angle_defined",
            "slope_angle_vertical",
            "angle_between_lines",
            "law_sines_radian",
            "right_triangle_exact",
            "reject_degenerate_triangle",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "triangle_area_radian":
            a, b, angle, sin_value, answer, mid = _choice(
                rng,
                ((6, 5, Fraction(1, 6), "1/2", "15/2", "30/4"), (8, 3, Fraction(1, 2), "1", "12", "24/2")),
            )
            angle_text = _fmt_pi(angle)
            question = _question(
                rng,
                (
                    "In a triangle, $a={a}$, $b={b}$, $C={c}$. Find area.",
                    "$a={a}$, $b={b}$, included angle ${c}$. Compute $A$.",
                    "Find triangle area from sides ${a},{b}$ and angle ${c}$.",
                ),
                a=str(a),
                b=str(b),
                c=angle_text,
            )
            steps = (
                _step("A=ab·sin(C)/2"),
                _step(f"sin({angle_text})={sin_value}"),
                _step(f"A=(1/2)({a})({b})({sin_value})"),
                _step(f"A={mid}"),
                _step(f"A={answer}", "out"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "triangle_area_degree_convert":
            a, b, degrees, radians, sin_value, answer = _choice(
                rng,
                ((4, 7, 30, Fraction(1, 6), "1/2", "7"), (6, 6, 90, Fraction(1, 2), "1", "18")),
            )
            degree_text = _deg(degrees)
            radian_text = _fmt_pi(radians)
            question = _question(
                rng,
                (
                    "Triangle sides $a={a}$, $b={b}$, angle $C={d}$. Find $A$.",
                    "Compute area for $a={a}$, $b={b}$, $C={d}$.",
                    "$C={d}$ between sides ${a}$ and ${b}$. Find area.",
                ),
                a=str(a),
                b=str(b),
                d=degree_text,
            )
            steps = (
                _step(f"{degree_text}={radian_text}"),
                _step("A=ab·sin(C)/2"),
                _step(f"sin({radian_text})={sin_value}"),
                _step(f"A=(1/2)({a})({b})({sin_value})"),
                _step(f"A={answer}", "out"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "chord_length":
            radius, angle, half_angle, sin_value, answer = _choice(
                rng,
                ((8, Fraction(1, 3), Fraction(1, 6), "1/2", "8"), (6, Fraction(1), Fraction(1, 2), "1", "12")),
            )
            angle_text = _fmt_pi(angle)
            half_text = _fmt_pi(half_angle)
            question = _question(
                rng,
                (
                    "Given $r={r}$ and central angle $t={t}$, find chord.",
                    "$r={r}$ and $t={t}$. Compute chord length $c$.",
                    "Find $c$ for chord formula with $r={r}$, $t={t}$.",
                ),
                r=str(radius),
                t=angle_text,
            )
            steps = (
                _step("c=2r·sin(t/2)"),
                _step(f"t/2={half_text}"),
                _step(f"sin({half_text})={sin_value}"),
                _step(f"c=2({radius})({sin_value})"),
                _step(f"c={answer}", "out"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "arc_length_zero":
            radius = _choice(rng, (5, 12, 99))
            question = _question(
                rng,
                (
                    "Given $r={r}$ and angle $t=0$, find arc length.",
                    "$s=rt$, $r={r}$, $t=0$. Find $s$.",
                    "Find arc length for $r={r}$ and zero angle.",
                ),
                r=str(radius),
            )
            steps = (
                _step("s=rt"),
                _step(f"s=({radius})(0)"),
                _step("s=0", "out"),
            )
            return _problem(question=question, steps=steps, answer="0", stage=self.stage, problem_type=problem_type)

        if problem_type == "arc_length_full_turn":
            radius = _choice(rng, (3, 6, 10))
            answer = f"{2 * radius}π"
            question = _question(
                rng,
                (
                    "Given $r={r}$ and angle $t=2π$, find arc length.",
                    "$s=rt$, $r={r}$, $t=2π$. Find $s$.",
                    "Find arc length for $t=2π$ and $r={r}$.",
                ),
                r=str(radius),
            )
            steps = (
                _step("s=rt"),
                _step(f"s=({radius})(2π)"),
                _step(f"s={answer}", "out"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "sector_area_radian":
            radius, angle, answer = _choice(rng, ((4, Fraction(1, 2), "4π"), (6, Fraction(1, 3), "6π"), (5, Fraction(2), "25π")))
            angle_text = _fmt_pi(angle)
            question = _question(
                rng,
                (
                    "Given $r={r}$ and $t={t}$, find area.",
                    "$A=(1/2)r^2t$, $r={r}$, $t={t}$. Compute $A$.",
                    "Find area for radius ${r}$ and angle ${t}$.",
                ),
                r=str(radius),
                t=angle_text,
            )
            steps = (
                _step("A=(1/2)r²t"),
                _step(f"A=(1/2)({radius})²({angle_text})"),
                _step(f"A={answer}", "out"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "slope_angle_defined":
            angle, sin_value, cos_value, answer = _choice(
                rng,
                ((Fraction(0), "0", "1", "0"), (Fraction(1, 4), "√2/2", "√2/2", "1"), (Fraction(7, 6), f"{MINUS}1/2", f"{MINUS}√3/2", "√3/3")),
            )
            angle_text = _fmt_pi(angle)
            question = _question(
                rng,
                (
                    "A line makes angle ${t}$ with the positive x-axis. Find slope.",
                    "$t={t}$ for a line. Compute slope $m$.",
                    "Find $m=tan(t)$ for line angle ${t}$.",
                ),
                t=angle_text,
            )
            steps = (
                _step("m=tan(t)"),
                _step(f"sin({angle_text})={sin_value}"),
                _step(f"cos({angle_text})={cos_value}"),
                _step("gate: cos(t)≠0 = true", "gate"),
                _step(f"m={answer}", "out"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "slope_angle_vertical":
            angle = _fmt_pi(Fraction(1, 2))
            question = _question(
                rng,
                (
                    "A line makes angle ${t}$ with the positive x-axis. What is slope?",
                    "$t={t}$ for a line. Determine $m$.",
                    "Find the slope of the vertical-angle line $t={t}$.",
                ),
                t=angle,
            )
            steps = (
                _step("m=tan(t)"),
                _step(f"sin({angle})=1"),
                _step(f"cos({angle})=0"),
                _step("gate: cos(t)≠0 = false", "gate"),
                _step("m=undefined", "out"),
            )
            return _problem(question=question, steps=steps, answer="undefined", stage=self.stage, problem_type=problem_type)

        if problem_type == "angle_between_lines":
            m1, m2, answer = _choice(rng, ((0, 1, "π/4"), (1, 0, "π/4"), (1, -1, "π/2")))
            question = _question(
                rng,
                (
                    "Lines have slopes $m_1={m1}$ and $m_2={m2}$. Find angle.",
                    "Find the angle between slopes ${m1}$ and ${m2}$.",
                    "$m_1={m1}$, $m_2={m2}$. Compute acute line angle.",
                ),
                m1=_fmt_int(m1),
                m2=_fmt_int(m2),
            )
            if (m1, m2) == (1, -1):
                steps = (
                    _step("tan(φ)=|(m2−m1)/(1+m1m2)|"),
                    _step("1+m1m2=0"),
                    _step("gate: denom≠0 = false", "gate"),
                    _step("φ=π/2", "out"),
                )
            else:
                steps = (
                    _step("tan(φ)=|(m2−m1)/(1+m1m2)|"),
                    _step(f"tan(φ)=|({_fmt_int(m2)}−{_fmt_int(m1)})/(1+{_fmt_int(m1)}·{_fmt_int(m2)})|"),
                    _step("tan(φ)=1"),
                    _step("φ=π/4", "out"),
                )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "law_sines_radian":
            a, angle_a, angle_b, sin_a, sin_b, answer = _choice(
                rng,
                ((5, Fraction(1, 6), Fraction(1, 2), "1/2", "1", "10"), (6, Fraction(1, 6), Fraction(1, 6), "1/2", "1/2", "6")),
            )
            angle_a_text = _fmt_pi(angle_a)
            angle_b_text = _fmt_pi(angle_b)
            question = _question(
                rng,
                (
                    "In triangle, $a={a}$, $A={A}$, $B={B}$. Find $b$.",
                    "$a={a}$, angles $A={A}$ and $B={B}$. Compute side $b$.",
                    "Find side $b$ from law of sines with $a={a}$, $A={A}$, $B={B}$.",
                ),
                a=str(a),
                A=angle_a_text,
                B=angle_b_text,
            )
            steps = (
                _step("a/sin(A)=b/sin(B)"),
                _step(f"sin(A)={sin_a}"),
                _step(f"sin(B)={sin_b}"),
                _step(f"{a}/{sin_a}=b/{sin_b}"),
                _step(f"b={answer}", "out"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "right_triangle_exact":
            hyp, angle, sin_value, answer = _choice(
                rng,
                ((10, Fraction(1, 6), "1/2", "5"), (6, Fraction(1, 3), "√3/2", "3√3")),
            )
            angle_text = _fmt_pi(angle)
            question = _question(
                rng,
                (
                    "Right triangle has hypotenuse ${h}$ and angle ${t}$. Find opposite side.",
                    "$h={h}$, $t={t}$. Compute $opp$.",
                    "Find opposite length from $opp=h sin(t)$ with $h={h}$, $t={t}$.",
                ),
                h=str(hyp),
                t=angle_text,
            )
            steps = (
                _step("opp=h sin(t)"),
                _step(f"sin({angle_text})={sin_value}"),
                _step(f"opp=({hyp})({sin_value})"),
                _step(f"opp={answer}", "out"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_degenerate_triangle":
            a, b, angle = _choice(rng, ((4, 7, Fraction(0)), (5, 9, Fraction(1))))
            angle_text = _fmt_pi(angle)
            question = _question(
                rng,
                (
                    "Triangle data $a={a}$, $b={b}$, $C={c}$. Is area valid?",
                    "$a={a}$, $b={b}$, included angle ${c}$. Accept or reject?",
                    "Check triangle area gate for sides ${a},{b}$ and angle ${c}$.",
                ),
                a=str(a),
                b=str(b),
                c=angle_text,
            )
            steps = (
                _step("A=ab·sin(C)/2"),
                _step(f"sin({angle_text})=0"),
                _step("A=0"),
                _step("gate: A>0 = false", "gate"),
                _step("valid=false", "out"),
            )
            return _problem(question=question, steps=steps, answer="reject", stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")
