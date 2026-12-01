"""
Function behavior and representation generators for Stage 6.17.

Stages:
    6.17.1: Quadratic vertex/features from vertex or standard form.
    6.17.2: Function transformations for g(x) = a f(x-h) + k.
    6.17.3: Rational function features, restrictions, and holes.

Reasoning steps are symbolic and compact. Question text may use normal
language, but trace content avoids prose.
"""

from __future__ import annotations

import random
from fractions import Fraction
from typing import List

from olympiad_data.core.symbol_spin import (
    SCRATCH_ARROW,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_TIMES,
)
from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "QuadraticFeaturesGenerator",
    "FunctionTransformationsGenerator",
    "RationalFunctionFeaturesGenerator",
]


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _fmt_int(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{abs(n):,}"
    return f"{n:,}"


def _fmt_frac(value: Fraction) -> str:
    if value.denominator == 1:
        return _fmt_int(value.numerator)
    if value.numerator < 0:
        return f"{SCRATCH_MINUS}{abs(value.numerator):,}/{value.denominator:,}"
    return f"{value.numerator:,}/{value.denominator:,}"


def _paren(value: int | Fraction) -> str:
    is_negative = value < 0
    text = _fmt_frac(value) if isinstance(value, Fraction) else _fmt_int(value)
    return f"({text})" if is_negative else text


def _signed_const(n: int | Fraction) -> str:
    value = Fraction(n)
    if value >= 0:
        return f"{SCRATCH_PLUS} {_fmt_frac(value)}"
    return f"{SCRATCH_MINUS} {_fmt_frac(abs(value))}"


def _sum_expr(start: int | Fraction, delta: int | Fraction) -> str:
    return f"{_fmt_frac(Fraction(start))} {_signed_const(delta)}"


def _weighted_int(rng: random.Random, *, allow_zero: bool = True) -> int:
    pool = [
        -1_000_000,
        -100_000,
        -10_000,
        -1_001,
        -1_000,
        -999,
        -101,
        -100,
        -99,
        -10,
        -1,
        1,
        10,
        99,
        100,
        101,
        999,
        1_000,
        1_001,
        10_000,
        100_000,
        1_000_000,
    ]
    if allow_zero:
        pool.extend([0, 0, 0])
    pool.extend(rng.randint(-250, 250) for _ in range(8))
    if not allow_zero:
        pool = [n for n in pool if n != 0]
    return rng.choice(pool)


def _weighted_coeff(rng: random.Random, *, allow_zero: bool = False) -> int:
    pool = [-10, -9, -2, -1, 0, 1, 2, 9, 10]
    pool.extend(rng.randint(-12, 12) for _ in range(6))
    if not allow_zero:
        pool = [n for n in pool if n != 0]
    return rng.choice(pool)


def _weighted_shift(rng: random.Random) -> int:
    return rng.choice(
        [
            -1_000,
            -999,
            -100,
            -99,
            -10,
            -1,
            0,
            0,
            1,
            10,
            99,
            100,
            999,
            1_000,
            rng.randint(-40, 40),
        ]
    )


def _linear_term(coef: int, var: str = "x") -> str:
    if coef == 0:
        return "0"
    if coef == 1:
        return var
    if coef == -1:
        return f"{SCRATCH_MINUS}{var}"
    return f"{_fmt_int(coef)}{var}"


def _format_quadratic_standard(a: int, b: int, c: int) -> str:
    if a == 1:
        text = "x²"
    elif a == -1:
        text = f"{SCRATCH_MINUS}x²"
    else:
        text = f"{_fmt_int(a)}x²"

    if b != 0:
        text += f" {_signed_const(b)}x"
    if c != 0:
        text += f" {_signed_const(c)}"
    return text


def _format_vertex_expr(a: int, h: int, k: int) -> str:
    if h == 0:
        if a == 1:
            expr = "x²"
        elif a == -1:
            expr = f"{SCRATCH_MINUS}x²"
        else:
            expr = f"{_fmt_int(a)}x²"
    elif h > 0:
        inner = f"x {SCRATCH_MINUS} {_fmt_int(h)}"
        if a == 1:
            expr = f"({inner})²"
        elif a == -1:
            expr = f"{SCRATCH_MINUS}({inner})²"
        else:
            expr = f"{_fmt_int(a)}({inner})²"
    else:
        inner = f"x {SCRATCH_PLUS} {_fmt_int(abs(h))}"
        if a == 1:
            expr = f"({inner})²"
        elif a == -1:
            expr = f"{SCRATCH_MINUS}({inner})²"
        else:
            expr = f"{_fmt_int(a)}({inner})²"
    if k != 0:
        expr += f" {_signed_const(k)}"
    return expr


def _format_affine(a: int, b: int, var: str = "x") -> str:
    text = _linear_term(a, var)
    if b != 0:
        text += f" {_signed_const(b)}"
    return text


def _format_linear_factor(root: int) -> str:
    if root == 0:
        return "x"
    if root > 0:
        return f"(x {SCRATCH_MINUS} {_fmt_int(root)})"
    return f"(x {SCRATCH_PLUS} {_fmt_int(abs(root))})"


def _format_denominator(c: int, d: int) -> str:
    return _format_affine(c, d)


def _fmt_point(x: int | Fraction, y: int | Fraction) -> str:
    return f"({_fmt_frac(Fraction(x))}, {_fmt_frac(Fraction(y))})"


class _FunctionBehaviorBase(ProblemGenerator):
    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("quadratic_features")
class QuadraticFeaturesGenerator(_FunctionBehaviorBase):
    """6.17.1 - Quadratic vertex, axis, range, and intercept features."""

    @property
    def stage(self) -> str:
        return "6.17.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["quadratic_features"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        feature = rng.choice(["vertex", "axis", "range", "y_intercept", "x_intercepts"])
        use_standard = rng.random() < 0.45

        a = _weighted_coeff(rng, allow_zero=False)
        h = _weighted_shift(rng)
        r = rng.choice([0, 1, 2, 3, 10, 99, 100, rng.randint(1, 25)])
        if feature == "x_intercepts":
            k = -a * r * r
        else:
            k = _weighted_int(rng, allow_zero=True)

        b = -2 * a * h
        c = a * h * h + k
        vertex_expr = _format_vertex_expr(a, h, k)
        standard_expr = _format_quadratic_standard(a, b, c)
        expr = standard_expr if use_standard else vertex_expr

        steps: list[ReasoningStep] = []
        if use_standard:
            steps.append(_step(f"q(x) = {standard_expr}", "given"))
            steps.append(_step(f"h = {SCRATCH_MINUS}b/(2a)", "formula"))
            steps.append(
                _step(
                    f"h = {SCRATCH_MINUS}({_fmt_int(b)})/(2{SCRATCH_TIMES}{_paren(a)}) = {_fmt_int(h)}",
                    "axis",
                )
            )
            steps.append(_step(f"k = q({_fmt_int(h)}) = {_fmt_int(k)}", "evaluate"))
        else:
            steps.append(_step(f"q(x) = {vertex_expr}", "given"))
            steps.append(_step(f"q(x) = a(x {SCRATCH_MINUS} h)² + k", "form"))
            steps.append(_step(f"h = {_fmt_int(h)}, k = {_fmt_int(k)}", "extract"))

        if feature == "vertex":
            answer = _fmt_point(h, k)
            steps.append(_step(f"V = {_fmt_point(h, k)}", "result"))
            question = f"{{{{FIND_QUERY}}}} the vertex of $q(x) = {expr}$?"
            numeric_answer = None
        elif feature == "axis":
            answer = f"x = {_fmt_int(h)}"
            steps.append(_step(f"axis: x = {_fmt_int(h)}", "result"))
            question = f"{{{{FIND_QUERY}}}} the axis of symmetry of $q(x) = {expr}$?"
            numeric_answer = float(h)
        elif feature == "range":
            if a > 0:
                answer = f"y >= {_fmt_int(k)}"
                steps.append(_step(f"a = {_fmt_int(a)} > 0 {SCRATCH_ARROW} y ≥ {_fmt_int(k)}", "result"))
            else:
                answer = f"y <= {_fmt_int(k)}"
                steps.append(_step(f"a = {_fmt_int(a)} < 0 {SCRATCH_ARROW} y ≤ {_fmt_int(k)}", "result"))
            question = f"{{{{FIND_QUERY}}}} the range of $q(x) = {expr}$?"
            numeric_answer = None
        elif feature == "y_intercept":
            answer = _fmt_point(0, c)
            steps.append(_step(f"q(0) = {_fmt_int(c)}", "substitute"))
            steps.append(_step(f"y\\text{{-int}} = {_fmt_point(0, c)}", "result"))
            question = f"{{{{FIND_QUERY}}}} the y-intercept of $q(x) = {expr}$?"
            numeric_answer = float(c)
        else:
            left = h - r
            right = h + r
            steps.append(_step(f"0 = {vertex_expr}", "zero"))
            steps.append(_step(f"(x {SCRATCH_MINUS} {_paren(h)})² = {_fmt_int(r * r)}", "isolate"))
            if r == 0:
                answer = f"x = {_fmt_int(h)}"
                steps.append(_step(f"x = {_fmt_int(h)}", "result"))
            else:
                answer = f"x = {_fmt_int(left)}, {_fmt_int(right)}"
                steps.append(_step(f"x = {_fmt_int(h)} ± {_fmt_int(r)}", "sqrt"))
                steps.append(_step(answer, "result"))
            question = f"{{{{FIND_QUERY}}}} the x-intercepts of $q(x) = {expr}$?"
            numeric_answer = None

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=numeric_answer,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"FIND_QUERY": "FIND_QUERY"},
        )


@GeneratorRegistry.register("function_transformations")
class FunctionTransformationsGenerator(_FunctionBehaviorBase):
    """6.17.2 - Transformations g(x)=a f(x-h)+k for x² and |x|."""

    @property
    def stage(self) -> str:
        return "6.17.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "function_transformations",
            "function_transformations_point",
            "function_transformations_scale",
            "function_transformations_horizontal_shift",
            "function_transformations_vertical_shift",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        base = rng.choice(["square", "absolute"])
        base_expr = "x²" if base == "square" else "|x|"
        a = _weighted_coeff(rng, allow_zero=False)
        h = _weighted_shift(rng)
        k = _weighted_int(rng, allow_zero=True)
        query_by_type = {
            "function_transformations_point": "point",
            "function_transformations_scale": "a",
            "function_transformations_horizontal_shift": "h",
            "function_transformations_vertical_shift": "k",
        }
        if problem_type in query_by_type:
            query = query_by_type[problem_type]
        else:
            query = rng.choice(["point", "a", "h", "k"])
            problem_type = {
                "point": "function_transformations_point",
                "a": "function_transformations_scale",
                "h": "function_transformations_horizontal_shift",
                "k": "function_transformations_vertical_shift",
            }[query]

        if h == 0:
            inside = "x"
        elif h > 0:
            inside = f"x {SCRATCH_MINUS} {_fmt_int(h)}"
        else:
            inside = f"x {SCRATCH_PLUS} {_fmt_int(abs(h))}"

        if base == "square":
            g_core = f"f({inside})"
        else:
            g_core = f"f({inside})"

        if a == 1:
            g_expr = g_core
        elif a == -1:
            g_expr = f"{SCRATCH_MINUS}{g_core}"
        else:
            g_expr = f"{_fmt_int(a)}{g_core}"
        if k != 0:
            g_expr += f" {_signed_const(k)}"

        steps = [
            _step(f"f(x) = {base_expr}", "base"),
            _step(f"g(x) = {g_expr}", "given"),
            _step(f"g(x) = a f(x {SCRATCH_MINUS} h) + k", "form"),
        ]

        if query == "point":
            u = rng.choice([-100, -99, -10, -1, 0, 1, 10, 99, 100, rng.randint(-25, 25)])
            base_y = u * u if base == "square" else abs(u)
            x_new = u + h
            y_new = a * base_y + k
            steps.extend(
                [
                    _step(f"({_fmt_int(u)}, {_fmt_int(base_y)}) \\in f", "point"),
                    _step(f"x_g = {_sum_expr(u, h)} = {_fmt_int(x_new)}", "shift"),
                    _step(
                        f"y_g = {_fmt_int(a)}{SCRATCH_TIMES}{_fmt_int(base_y)} {_signed_const(k)} = {_fmt_int(y_new)}",
                        "scale_shift",
                    ),
                    _step(f"({_fmt_int(x_new)}, {_fmt_int(y_new)}) \\in g", "result"),
                ]
            )
            question = (
                f"{{{{FIND_QUERY}}}} the transformed point for "
                f"$f(x)={base_expr}$, $g(x)={g_expr}$ from $({_fmt_int(u)}, {_fmt_int(base_y)})$?"
            )
            answer = _fmt_point(x_new, y_new)
            numeric_answer = None
        elif query == "a":
            steps.append(_step(f"a = {_fmt_int(a)}", "extract"))
            question = f"{{{{FIND_QUERY}}}} $a$ in $g(x)={g_expr}=a f(x-h)+k$?"
            answer = _fmt_int(a)
            numeric_answer = float(a)
        elif query == "h":
            steps.append(_step(f"x {SCRATCH_MINUS} h = {inside}", "match"))
            steps.append(_step(f"h = {_fmt_int(h)}", "extract"))
            question = f"{{{{FIND_QUERY}}}} $h$ in $g(x)={g_expr}=a f(x-h)+k$?"
            answer = _fmt_int(h)
            numeric_answer = float(h)
        else:
            steps.append(_step(f"k = {_fmt_int(k)}", "extract"))
            question = f"{{{{FIND_QUERY}}}} $k$ in $g(x)={g_expr}=a f(x-h)+k$?"
            answer = _fmt_int(k)
            numeric_answer = float(k)

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=numeric_answer,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=problem_type,
            spin_slots={"FIND_QUERY": "FIND_QUERY"},
        )


@GeneratorRegistry.register("rational_function_features")
class RationalFunctionFeaturesGenerator(_FunctionBehaviorBase):
    """6.17.3 - Rational asymptotes, domain restrictions, and holes."""

    @property
    def stage(self) -> str:
        return "6.17.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["rational_function_features"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        feature = rng.choice(["vertical_asymptote", "horizontal_asymptote", "domain", "hole"])
        if feature == "hole":
            return self._generate_hole(difficulty=difficulty, rng=rng)
        return self._generate_simple(feature=feature, difficulty=difficulty, rng=rng)

    def _generate_simple(self, *, feature: str, difficulty: float, rng: random.Random) -> Problem:
        c = _weighted_coeff(rng, allow_zero=False)
        root = _weighted_shift(rng)
        # A bare unit denominator "x" (c == 1, root == 0) collapses the
        # zero-solve step: "x = 0" (set denominator to zero) is byte-identical
        # to the solved restriction "x = 0". Force a non-trivial denominator so
        # the solve carries a real transformation.
        while c == 1 and root == 0:
            root = _weighted_shift(rng)
        d = -c * root
        a = _weighted_coeff(rng, allow_zero=False)
        b = _weighted_int(rng, allow_zero=True)
        while a * root + b == 0:
            b = _weighted_int(rng, allow_zero=True)

        numerator = _format_affine(a, b)
        denominator = _format_denominator(c, d)
        expr = f"({numerator})/({denominator})"
        x_bad = Fraction(-d, c)
        horiz = Fraction(a, c)

        steps = [
            _step(f"r(x) = {expr}", "given"),
            _step(f"den = {denominator}", "denominator"),
            _step(f"{denominator} = 0", "zero"),
            _step(f"x = {_fmt_frac(x_bad)}", "restriction"),
        ]

        if feature == "vertical_asymptote":
            answer = f"x = {_fmt_frac(x_bad)}"
            numeric_answer = float(x_bad)
            steps.append(_step(f"VA: x = {_fmt_frac(x_bad)}", "result"))
            question = f"{{{{FIND_QUERY}}}} the vertical asymptote of $r(x) = {expr}$?"
        elif feature == "horizontal_asymptote":
            answer = f"y = {_fmt_frac(horiz)}"
            numeric_answer = float(horiz)
            steps.append(_step(f"deg(num)=deg(den)=1", "degree"))
            steps.append(_step(f"HA: y = {_fmt_int(a)}/{_paren(c)} = {_fmt_frac(horiz)}", "result"))
            question = f"{{{{FIND_QUERY}}}} the horizontal asymptote of $r(x) = {expr}$?"
        else:
            answer = f"x ≠ {_fmt_frac(x_bad)}"
            numeric_answer = None
            steps.append(_step(f"domain: x ≠ {_fmt_frac(x_bad)}", "result"))
            question = f"{{{{FIND_QUERY}}}} the domain restriction of $r(x) = {expr}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=numeric_answer,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"FIND_QUERY": "FIND_QUERY"},
        )

    def _generate_hole(self, *, difficulty: float, rng: random.Random) -> Problem:
        hole_x = _weighted_shift(rng)
        va_root = _weighted_shift(rng)
        while va_root == hole_x:
            va_root = _weighted_shift(rng)

        c = _weighted_coeff(rng, allow_zero=False)
        d = -c * va_root
        a = _weighted_coeff(rng, allow_zero=False)
        b = _weighted_int(rng, allow_zero=True)
        while c * hole_x + d == 0:
            va_root = _weighted_shift(rng)
            while va_root == hole_x:
                va_root = _weighted_shift(rng)
            d = -c * va_root

        common = _format_linear_factor(hole_x)
        reduced_num = _format_affine(a, b)
        reduced_den = _format_denominator(c, d)
        expr = f"{common}({reduced_num})/{common}({reduced_den})"
        hole_y = Fraction(a * hole_x + b, c * hole_x + d)
        va = Fraction(-d, c)

        steps = [
            _step(f"r(x) = {expr}", "given"),
            _step(f"{common} = 0 {SCRATCH_ARROW} x = {_fmt_int(hole_x)}", "restriction"),
            _step(f"{reduced_den} = 0 {SCRATCH_ARROW} x = {_fmt_frac(va)}", "restriction"),
            _step(f"r(x) = ({reduced_num})/({reduced_den}), x ≠ {_fmt_int(hole_x)}", "cancel"),
            _step(
                f"y = ({_fmt_int(a)}{SCRATCH_TIMES}{_paren(hole_x)} {_signed_const(b)})/"
                f"({_fmt_int(c)}{SCRATCH_TIMES}{_paren(hole_x)} {_signed_const(d)})",
                "substitute",
            ),
            _step(f"y = {_fmt_frac(hole_y)}", "evaluate"),
            _step(f"hole = {_fmt_point(hole_x, hole_y)}", "result"),
        ]

        return Problem(
            question_template=f"{{{{FIND_QUERY}}}} the hole of $r(x) = {expr}$?",
            answer=_fmt_point(hole_x, hole_y),
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"FIND_QUERY": "FIND_QUERY"},
        )
