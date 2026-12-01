"""Complex-plane notation bridge for Stage 11.18."""

from __future__ import annotations

import math
import random
from fractions import Fraction
from typing import List, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry


def _step(content: str, operation: str = "compute") -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _fmt_num(value: int | Fraction) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return f"{sign}{abs(value.numerator)}/{value.denominator}"


def _fmt_complex(a: int | Fraction, b: int | Fraction) -> str:
    real = _fmt_num(a)
    imag = Fraction(b)
    sign = "+" if imag >= 0 else "-"
    return f"{real}{sign}{_fmt_num(abs(imag))}i"


def _fmt_pair(a: int | Fraction, b: int | Fraction) -> str:
    return f"({_fmt_num(a)},{_fmt_num(b)})"


def _fmt_complex_parts(real: str, imag: str) -> str:
    sign = "" if imag.startswith("-") else "+"
    return f"{real}{sign}{imag}i"


def _fmt_pi(coefficient: Fraction) -> str:
    coefficient = Fraction(coefficient)
    if coefficient == 0:
        return "0"
    sign = "-" if coefficient < 0 else ""
    magnitude = abs(coefficient)
    if magnitude == 1:
        return f"{sign}pi"
    if magnitude.denominator == 1:
        return f"{sign}{magnitude.numerator}pi"
    if magnitude.numerator == 1:
        return f"{sign}pi/{magnitude.denominator}"
    return f"{sign}{magnitude.numerator}pi/{magnitude.denominator}"


def _mod_turn(coefficient: Fraction) -> Fraction:
    return Fraction(coefficient.numerator % (2 * coefficient.denominator), coefficient.denominator)


def _sqrt_text(value: int) -> str:
    root = math.isqrt(value)
    if root * root == value:
        return str(root)
    return f"sqrt({value})"


def _scale_trig_value(scale: int, value: str) -> str:
    if value == "0":
        return "0"
    if value == "1":
        return str(scale)
    if value == "-1":
        return str(-scale)
    if value == "1/2":
        return _fmt_num(Fraction(scale, 2))
    if value == "-1/2":
        return _fmt_num(Fraction(-scale, 2))
    if value == "sqrt(3)/2":
        return "sqrt(3)" if scale == 2 else f"{scale}sqrt(3)/2"
    if value == "-sqrt(3)/2":
        return "-sqrt(3)" if scale == 2 else f"-{scale}sqrt(3)/2"
    raise ValueError(f"unsupported exact trig value {value!r}")


def _selected_problem_type(rng: random.Random, requested: str | None, allowed: list[str]) -> str:
    if requested is None:
        return rng.choice(allowed)
    if requested not in allowed:
        raise ValueError(f"unsupported problem_type {requested!r}; expected {allowed!r}")
    return requested


# problem_type -> (goal quantity, rule key); see coordinate_notation_bridge.py.
# Before 2026-09-04 the header was `given: complex_plane_payload` / `goal:
# <problem_type>` / `use: complex_plane_notation_bridge` (the registry name).
_HEADERS: dict[str, tuple[str, str]] = {
    "rect_components": ("component(z)", "rectangular_form"),
    "conjugate_bridge": ("conj(z)", "complex_conjugate"),
    "modulus_bridge": ("|z|", "complex_modulus"),
    "argument_gate": ("arg(z)", "complex_argument"),
    "multiply_by_i": ("i·z", "rotation_by_i"),
    "multiply_by_minus_i": ("(-i)·z", "rotation_by_i"),
    "polar_conversion": ("z", "polar_form"),
    "roots_unity_mod": ("w_k", "roots_of_unity"),
    "plane_distance": ("d(z,w)", "distance_formula"),
    "plane_midpoint": ("m", "midpoint_formula"),
}


def _problem(
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    problem_type: str,
    goal: str | None = None,
) -> Problem:
    default_goal, rule = _HEADERS[problem_type]
    header = (
        ReasoningStep(content="given: P0", operation="given"),
        ReasoningStep(content=f"goal: {goal or default_goal}", operation="goal"),
        ReasoningStep(content=f"use: {rule}", operation="use_theorem"),
    )
    return Problem(
        question_template=question,
        steps=header + steps,
        answer=answer,
        stage="11.18",
        domain=Domain.GEOMETRY,
        problem_type=problem_type,
        difficulty=1.0,
        spin_slots={},
        numeric_answer=None,
        symbolic_answer=answer,
    )


@GeneratorRegistry.register("complex_plane_notation_bridge_11_18")
class ComplexPlaneNotationBridgeGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "11.18"

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return [
            "rect_components",
            "conjugate_bridge",
            "modulus_bridge",
            "argument_gate",
            "multiply_by_i",
            "multiply_by_minus_i",
            "polar_conversion",
            "roots_unity_mod",
            "plane_distance",
            "plane_midpoint",
        ]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 1.0,
        *,
        max_digits=None,
        min_digits=None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _selected_problem_type(rng, problem_type, self.problem_types)
        builders = {
            "rect_components": self._rect_components,
            "conjugate_bridge": self._conjugate_bridge,
            "modulus_bridge": self._modulus_bridge,
            "argument_gate": self._argument_gate,
            "multiply_by_i": self._multiply_by_i,
            "multiply_by_minus_i": self._multiply_by_minus_i,
            "polar_conversion": self._polar_conversion,
            "roots_unity_mod": self._roots_unity_mod,
            "plane_distance": self._plane_distance,
            "plane_midpoint": self._plane_midpoint,
        }
        return builders[selected](rng, selected)

    def _choose_question(self, rng: random.Random, templates: tuple[str, ...], **values: str) -> str:
        return rng.choice(templates).format(**values)

    def _rect_components(self, rng: random.Random, problem_type: str) -> Problem:
        a, b, target = rng.choice(
            ((-3, 4, "Re"), (0, 5, "Im"), (7, 0, "Im"), (0, 0, "Re"), (-6, 0, "Re"), (2, -5, "Im"))
        )
        z = _fmt_complex(a, b)
        answer = _fmt_num(a if target == "Re" else b)
        question = self._choose_question(
            rng,
            (
                "For z={z}, find {target}(z).",
                "Read the {target} part of z={z}.",
                "Let z={z}; compute {target}(z).",
            ),
            z=z,
            target=target,
        )
        steps = (
            _step("z=a+bi"),
            _step(f"a={_fmt_num(a)}, b={_fmt_num(b)}"),
            _step(f"{target}(z)={answer}"),
        )
        return _problem(question, steps, answer, problem_type, goal=f"{target}(z)")

    def _conjugate_bridge(self, rng: random.Random, problem_type: str) -> Problem:
        a, b = rng.choice(((2, 3), (2, -3), (-4, 5), (0, -6), (0, 0), (-7, 0)))
        z = _fmt_complex(a, b)
        answer = _fmt_complex(a, -b)
        question = self._choose_question(
            rng,
            (
                "Find the conjugate of z={z}.",
                "For z={z}, compute conj(z).",
                "Reflect z={z} across the real axis.",
            ),
            z=z,
        )
        steps = (
            _step("z=a+bi"),
            _step(f"a={_fmt_num(a)}, b={_fmt_num(b)}"),
            _step("conj(z)=a-bi"),
            _step(f"conj({z})={answer}"),
            _step("conj(conj(z))=z"),
        )
        return _problem(question, steps, answer, problem_type)

    def _modulus_bridge(self, rng: random.Random, problem_type: str) -> Problem:
        a, b = rng.choice(((-3, 4), (0, 0), (5, 0), (0, -7), (-8, -6), (12, 5)))
        z = _fmt_complex(a, b)
        norm2 = a * a + b * b
        answer = _sqrt_text(norm2)
        question = self._choose_question(
            rng,
            (
                "For z={z}, compute modulus.",
                "Compute the modulus of z={z}.",
                "What is the distance from 0 to z={z}?",
            ),
            z=z,
        )
        steps = (
            _step("z=a+bi"),
            _step(f"a={_fmt_num(a)}, b={_fmt_num(b)}"),
            _step("|z|^2=a^2+b^2"),
            _step(f"|z|^2={a * a}+{b * b}={norm2}"),
            _step(f"|z|={answer}"),
        )
        return _problem(question, steps, answer, problem_type)

    def _argument_gate(self, rng: random.Random, problem_type: str) -> Problem:
        a, b, angle = rng.choice(
            ((0, 0, "undefined"), (1, 0, "0"), (0, 1, "pi/2"), (-1, 0, "pi"), (0, -1, "3pi/2"), (-1, -1, "5pi/4"))
        )
        z = _fmt_complex(a, b)
        question = self._choose_question(
            rng,
            (
                "Find arg({z}) in [0,2pi).",
                "For z={z}, compute arg(z).",
                "Give angle for z={z}.",
            ),
            z=z,
        )
        if angle == "undefined":
            steps = (
                _step(f"z={z}"),
                _step("|z|=0"),
                _step("gate: |z|!=0 = false"),
                _step("arg(z)=undefined"),
            )
        else:
            steps = (
                _step(f"z={z}"),
                _step("|z|!=0"),
                _step("arg_range=[0,2pi)"),
                _step(f"arg(z)={angle}"),
            )
        return _problem(question, steps, angle, problem_type)

    def _multiply_by_i(self, rng: random.Random, problem_type: str) -> Problem:
        a, b = rng.choice(((2, 3), (1, 0), (0, 1), (-4, 5), (0, 0), (6, -2)))
        z = _fmt_complex(a, b)
        answer = _fmt_complex(-b, a)
        question = self._choose_question(
            rng,
            (
                "Multiply z={z} by i.",
                "For z={z}, compute iz.",
                "Rotate z={z} by the factor i.",
            ),
            z=z,
        )
        steps = (
            _step("i(a+bi)=ai+b i^2"),
            _step("i^2=-1"),
            _step(f"i({z})={_fmt_num(a)}i+{_fmt_num(b)}(-1)"),
            _step(f"i({z})={answer}"),
        )
        return _problem(question, steps, answer, problem_type)

    def _multiply_by_minus_i(self, rng: random.Random, problem_type: str) -> Problem:
        a, b = rng.choice(((2, 3), (1, 0), (0, 1), (-4, 5), (0, 0), (6, -2)))
        z = _fmt_complex(a, b)
        answer = _fmt_complex(b, -a)
        question = self._choose_question(
            rng,
            (
                "Multiply z={z} by -i.",
                "For z={z}, compute -iz.",
                "Rotate z={z} by the factor -i.",
            ),
            z=z,
        )
        steps = (
            _step("(-i)(a+bi)=-ai-b i^2"),
            _step("i^2=-1"),
            _step(f"(-i)({z})=-{_fmt_num(a)}i-{_fmt_num(b)}(-1)"),
            _step(f"(-i)({z})={answer}"),
        )
        return _problem(question, steps, answer, problem_type)

    def _polar_conversion(self, rng: random.Random, problem_type: str) -> Problem:
        r, theta, c, s = rng.choice(
            (
                (3, Fraction(0), "1", "0"),
                (4, Fraction(1, 2), "0", "1"),
                (5, Fraction(1), "-1", "0"),
                (6, Fraction(3, 2), "0", "-1"),
                (2, Fraction(1, 3), "1/2", "sqrt(3)/2"),
                (2, Fraction(11, 6), "sqrt(3)/2", "-1/2"),
            )
        )
        theta_text = _fmt_pi(theta)
        real_text = _scale_trig_value(r, c)
        imag_text = _scale_trig_value(r, s)
        answer = _fmt_complex_parts(real_text, imag_text)
        question = self._choose_question(
            rng,
            (
                "Convert {r}(cos {theta}+i sin {theta}) to a+bi form.",
                "Write z={r}(cos {theta}+i sin {theta}) in rectangular form.",
                "Find a+bi for r={r}, t={theta}.",
            ),
            r=str(r),
            theta=theta_text,
        )
        steps = (
            _step(f"r={r}, t={theta_text}"),
            _step(f"cos(t)={c}, sin(t)={s}"),
            _step(f"z=r(cos(t)+i sin(t))"),
            _step(f"z={r}({c}+{s}i)"),
            _step(f"z={answer}"),
        )
        return _problem(question, steps, answer, problem_type)

    def _roots_unity_mod(self, rng: random.Random, problem_type: str) -> Problem:
        n, k = rng.choice(((4, 1), (4, 5), (6, 7), (8, 9), (3, 0), (5, 10)))
        raw = Fraction(2 * k, n)
        reduced = _mod_turn(raw)
        raw_text = _fmt_pi(raw)
        reduced_text = _fmt_pi(reduced)
        answer = f"cos({reduced_text})+i sin({reduced_text})"
        question = self._choose_question(
            rng,
            (
                "Normalize the {k}-th {n}-th root angle modulo 2pi.",
                "For n={n}, k={k}, give the root angle in [0,2pi).",
                "Write w_{k} for {n}-th roots with angle reduced mod 2pi.",
            ),
            n=str(n),
            k=str(k),
        )
        steps = (
            _step("w_k=cos(2pi k/n)+i sin(2pi k/n)"),
            _step(f"t=2pi*{k}/{n}={raw_text}"),
            _step(f"t mod 2pi={reduced_text}"),
            _step(f"w_{k}={answer}"),
        )
        return _problem(question, steps, answer, problem_type)

    def _plane_distance(self, rng: random.Random, problem_type: str) -> Problem:
        z1, z2 = rng.choice((((0, 0), (3, 4)), ((-1, 0), (1, 0)), ((0, -2), (0, 5)), ((-3, 4), (3, -4)), ((2, 2), (2, 2))))
        dx = z2[0] - z1[0]
        dy = z2[1] - z1[1]
        dist2 = dx * dx + dy * dy
        answer = _sqrt_text(dist2)
        z = _fmt_complex(*z1)
        w = _fmt_complex(*z2)
        question = self._choose_question(
            rng,
            (
                "Find the distance between z={z} and w={w}.",
                "In the complex plane, compute |w-z| for z={z}, w={w}.",
                "What is the plane distance from {z} to {w}?",
            ),
            z=z,
            w=w,
        )
        steps = (
            _step(f"z={_fmt_pair(*z1)}, w={_fmt_pair(*z2)}"),
            _step(f"dx={_fmt_num(dx)}, dy={_fmt_num(dy)}"),
            _step("d^2=dx^2+dy^2"),
            _step(f"d^2={dx * dx}+{dy * dy}={dist2}"),
            _step(f"d={answer}"),
        )
        return _problem(question, steps, answer, problem_type)

    def _plane_midpoint(self, rng: random.Random, problem_type: str) -> Problem:
        z1, z2 = rng.choice((((0, 0), (4, 6)), ((-1, 0), (1, 0)), ((0, -2), (0, 5)), ((-3, 4), (3, -4)), ((1, 2), (4, 5))))
        mx = Fraction(z1[0] + z2[0], 2)
        my = Fraction(z1[1] + z2[1], 2)
        answer = _fmt_complex(mx, my)
        z = _fmt_complex(*z1)
        w = _fmt_complex(*z2)
        question = self._choose_question(
            rng,
            (
                "Find the midpoint of z={z} and w={w}.",
                "In the complex plane, average z={z} and w={w}.",
                "Compute (z+w)/2 for z={z}, w={w}.",
            ),
            z=z,
            w=w,
        )
        steps = (
            _step(f"z={_fmt_pair(*z1)};w={_fmt_pair(*z2)}"),
            _step("m_x=(x1+x2)/2"),
            _step("m_y=(y1+y2)/2"),
            _step(f"m_x={_fmt_num(z1[0] + z2[0])}/2={_fmt_num(mx)}"),
            _step(f"m_y={_fmt_num(z1[1] + z2[1])}/2={_fmt_num(my)}"),
            _step(f"m={answer}"),
        )
        return _problem(question, steps, answer, problem_type)
