"""Algebra 2 case-reasoning generators for Stages 6.18-6.20.

Stages:
    6.18.1: Quadratic sign-chart inequalities
    6.18.2: Rational sign-chart inequalities
    6.19.1: Discriminant parameter cases
    6.19.2: Vieta root transformations
    6.20.1: Algebra identity simplification

The traces are intentionally symbolic and terse. They expose the decision
surface: critical values, interval signs, discriminant cases, and identity
transforms.
"""

from __future__ import annotations

import random
from fractions import Fraction
from typing import Iterable, List

from olympiad_data.core.symbol_spin import (
    SCRATCH_ARROW,
    SCRATCH_GE,
    SCRATCH_GT,
    SCRATCH_LE,
    SCRATCH_LT,
    SCRATCH_MINUS,
    SCRATCH_NE,
    SCRATCH_PLUS,
    SCRATCH_TIMES,
)
from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "QuadraticSignChartInequalityGenerator",
    "RationalSignChartInequalityGenerator",
    "DiscriminantParameterCasesGenerator",
    "VietaRootTransformGenerator",
    "AlgebraIdentitySimplificationGenerator",
]

INF = "∞"
EMPTY_SET = "∅"
UNION = "∪"

_BORDER_VALUES = [-100, -99, -10, -9, -1, 0, 1, 9, 10, 99, 100]
_NONZERO_BORDER_VALUES = [-100, -99, -10, -9, -1, 1, 9, 10, 99, 100]


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _fmt_int(value: int) -> str:
    if value < 0:
        return f"{SCRATCH_MINUS}{abs(value):,}"
    return f"{value:,}"


def _fmt_frac(value: Fraction | int) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return _fmt_int(value.numerator)
    if value.numerator < 0:
        return f"{SCRATCH_MINUS}{abs(value.numerator):,}/{value.denominator:,}"
    return f"{value.numerator:,}/{value.denominator:,}"


def _paren(value: int | Fraction) -> str:
    text = _fmt_frac(value)
    return f"({text})" if Fraction(value) < 0 else text


def _signed_term(value: int | Fraction) -> str:
    value = Fraction(value)
    if value < 0:
        return f"{SCRATCH_MINUS} {_fmt_frac(abs(value))}"
    return f"{SCRATCH_PLUS} {_fmt_frac(value)}"


def _factor(var: str, root: int) -> str:
    if root == 0:
        return f"({var})"
    if root > 0:
        return f"({var} {SCRATCH_MINUS} {_fmt_int(root)})"
    return f"({var} {SCRATCH_PLUS} {_fmt_int(abs(root))})"


def _linear_factor(var: str, root: int, denominator: bool = False) -> str:
    if root == 0:
        core = var
    elif root > 0:
        core = f"{var} {SCRATCH_MINUS} {_fmt_int(root)}"
    else:
        core = f"{var} {SCRATCH_PLUS} {_fmt_int(abs(root))}"
    return f"({core})" if denominator else core


def _choose_borderish(rng: random.Random, *, nonzero: bool = False) -> int:
    pool = _NONZERO_BORDER_VALUES if nonzero else _BORDER_VALUES
    if rng.random() < 0.55:
        return rng.choice(pool)
    value = rng.randint(-25, 25)
    if nonzero:
        while value == 0:
            value = rng.randint(-25, 25)
    return value


def _choose_distinct_pair(rng: random.Random, *, allow_zero: bool = True) -> tuple[int, int]:
    lane = rng.choices(
        ["zero", "adjacent", "border", "general"],
        weights=[3, 3, 3, 5],
        k=1,
    )[0]
    if lane == "zero" and allow_zero:
        a = 0
        b = _choose_borderish(rng, nonzero=True)
    elif lane == "adjacent":
        a = rng.choice([-100, -10, -1, 0, 9, 10, 99])
        b = a + rng.choice([-1, 1])
    elif lane == "border":
        a, b = rng.sample(_BORDER_VALUES if allow_zero else _NONZERO_BORDER_VALUES, 2)
    else:
        a = rng.randint(-18, 18)
        b = rng.randint(-18, 18)
        if not allow_zero:
            while a == 0:
                a = rng.randint(-18, 18)
            while b == 0:
                b = rng.randint(-18, 18)
    while a == b or (not allow_zero and (a == 0 or b == 0)):
        b = _choose_borderish(rng, nonzero=not allow_zero)
        if not allow_zero and a == 0:
            a = _choose_borderish(rng, nonzero=True)
    return (a, b)


def _select_problem_type(rng: random.Random, requested: str | None, problem_types: List[str]) -> str:
    if requested in problem_types:
        return requested
    return rng.choice(problem_types)


def _interval(left: str, right: str, left_closed: bool, right_closed: bool) -> str:
    lbracket = "[" if left_closed else "("
    rbracket = "]" if right_closed else ")"
    return f"{lbracket}{left}, {right}{rbracket}"


def _point(value: int | Fraction) -> str:
    return f"{{{_fmt_frac(value)}}}"


def _join_intervals(parts: Iterable[str]) -> str:
    items = [part for part in parts if part]
    return f" {UNION} ".join(items) if items else EMPTY_SET


def _op_symbol(op: str) -> str:
    return {
        ">": SCRATCH_GT,
        "<": SCRATCH_LT,
        ">=": SCRATCH_GE,
        "<=": SCRATCH_LE,
    }[op]


def _sign_satisfies(sign: int, op: str) -> bool:
    if op == ">":
        return sign > 0
    if op == "<":
        return sign < 0
    if op == ">=":
        return sign >= 0
    if op == "<=":
        return sign <= 0
    raise ValueError(f"Unsupported inequality operator: {op}")


def _format_quadratic_from_roots(var: str, r1: int, r2: int) -> str:
    b = -(r1 + r2)
    c = r1 * r2
    return _format_quadratic_coeffs(var, 1, b, c)


def _format_quadratic_coeffs(var: str, a: int, b: int, c: int, *, equals_zero: bool = True) -> str:
    parts: list[str] = []
    if a == 1:
        parts.append(f"{var}^2")
    elif a == -1:
        parts.append(f"{SCRATCH_MINUS}{var}^2")
    else:
        parts.append(f"{_fmt_int(a)}{var}^2")

    if b != 0:
        if b > 0:
            coeff = var if b == 1 else f"{_fmt_int(b)}{var}"
            parts.append(f"{SCRATCH_PLUS} {coeff}")
        else:
            coeff = var if b == -1 else f"{_fmt_int(abs(b))}{var}"
            parts.append(f"{SCRATCH_MINUS} {coeff}")

    if c != 0:
        parts.append(_signed_term(c))

    expr = " ".join(parts)
    return f"{expr} = 0" if equals_zero else expr


def _format_linear_term(coeff: int, var: str) -> str:
    if coeff == 1:
        return var
    if coeff == -1:
        return f"{SCRATCH_MINUS}{var}"
    return f"{_fmt_int(coeff)}{var}"


def _format_quadratic_expr(a: int, b: int, c: int, var: str) -> str:
    return _format_quadratic_coeffs(var, a, b, c, equals_zero=False)


class _CaseReasoningBase(ProblemGenerator):
    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("quadratic_sign_chart_ineq")
class QuadraticSignChartInequalityGenerator(_CaseReasoningBase):
    """6.18.1 — Solve factored quadratic inequalities by sign chart."""

    @property
    def stage(self) -> str:
        return "6.18.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "quadratic_sign_positive_outside",
            "quadratic_sign_negative_between",
            "quadratic_sign_closed_outside",
            "quadratic_sign_closed_between",
            "quadratic_sign_repeated_empty",
            "quadratic_sign_repeated_point",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        var = rng.choice(list("xytmn"))
        op = {
            "quadratic_sign_positive_outside": ">",
            "quadratic_sign_negative_between": "<",
            "quadratic_sign_closed_outside": ">=",
            "quadratic_sign_closed_between": "<=",
            "quadratic_sign_repeated_empty": "<",
            "quadratic_sign_repeated_point": "<=",
        }[problem_type]
        if "repeated" in problem_type:
            root = _choose_borderish(rng)
            r1 = r2 = root
        else:
            r1, r2 = _choose_distinct_pair(rng)
            r1, r2 = sorted((r1, r2))

        expr = f"{_factor(var, r1)}{_factor(var, r2)}"
        op_display = _op_symbol(op)
        answer = self._solve_interval(r1, r2, op)
        signs = self._sign_chart_text(r1, r2)

        if r1 == r2:
            critical = f"{var} = {_fmt_int(r1)}"
        else:
            critical = f"{var} = {_fmt_int(r1)}, {_fmt_int(r2)}"

        steps = (
            _step(f"{expr} = 0 {SCRATCH_ARROW} {critical}", "roots"),
            _step(signs, "sign_chart"),
            _step(f"{expr} {op_display} 0 {SCRATCH_ARROW} {answer}", "result"),
        )

        return Problem(
            question_template=f"{{{{SOLVE_INEQUALITY_QUERY}}}} ${expr} {op_display} 0$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_INEQUALITY_QUERY": "SOLVE_INEQUALITY_QUERY"},
            symbolic_answer=answer,
        )

    def _solve_interval(self, r1: int, r2: int, op: str) -> str:
        if r1 == r2:
            if op == ">":
                return _join_intervals([
                    _interval(f"{SCRATCH_MINUS}{INF}", _fmt_int(r1), False, False),
                    _interval(_fmt_int(r1), INF, False, False),
                ])
            if op == ">=":
                return f"({SCRATCH_MINUS}{INF}, {INF})"
            if op == "<":
                return EMPTY_SET
            return _point(r1)

        if op == ">":
            return _join_intervals([
                _interval(f"{SCRATCH_MINUS}{INF}", _fmt_int(r1), False, False),
                _interval(_fmt_int(r2), INF, False, False),
            ])
        if op == "<":
            return _interval(_fmt_int(r1), _fmt_int(r2), False, False)
        if op == ">=":
            return _join_intervals([
                _interval(f"{SCRATCH_MINUS}{INF}", _fmt_int(r1), False, True),
                _interval(_fmt_int(r2), INF, True, False),
            ])
        return _interval(_fmt_int(r1), _fmt_int(r2), True, True)

    def _sign_chart_text(self, r1: int, r2: int) -> str:
        if r1 == r2:
            return f"({SCRATCH_MINUS}{INF}, {_fmt_int(r1)}): +, {_point(r1)}: 0, ({_fmt_int(r1)}, {INF}): +"
        return (
            f"({SCRATCH_MINUS}{INF}, {_fmt_int(r1)}): +, "
            f"({_fmt_int(r1)}, {_fmt_int(r2)}): {SCRATCH_MINUS}, "
            f"({_fmt_int(r2)}, {INF}): +"
        )


@GeneratorRegistry.register("rational_sign_chart_ineq")
class RationalSignChartInequalityGenerator(_CaseReasoningBase):
    """6.18.2 — Solve rational inequalities by sign chart."""

    @property
    def stage(self) -> str:
        return "6.18.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "rational_sign_positive",
            "rational_sign_negative",
            "rational_sign_closed_positive",
            "rational_sign_closed_negative",
            "rational_sign_zero_denominator",
            "rational_sign_boundary_points",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        var = rng.choice(list("xytmn"))
        op = {
            "rational_sign_positive": ">",
            "rational_sign_negative": "<",
            "rational_sign_closed_positive": ">=",
            "rational_sign_closed_negative": "<=",
            "rational_sign_zero_denominator": ">",
            "rational_sign_boundary_points": "<=",
        }[problem_type]

        if problem_type == "rational_sign_zero_denominator":
            lane = "denom_zero"
        elif problem_type == "rational_sign_boundary_points":
            lane = "border"
        else:
            lane = rng.choices(["denom_zero", "adjacent", "border", "general"], weights=[3, 3, 3, 5], k=1)[0]
        if lane == "denom_zero":
            b = 0
            a = _choose_borderish(rng, nonzero=True)
        elif lane == "adjacent":
            b = rng.choice([-100, -10, -1, 0, 9, 10, 99])
            a = b + rng.choice([-1, 1])
        elif lane == "border":
            a, b = rng.sample(_BORDER_VALUES, 2)
        else:
            a, b = _choose_distinct_pair(rng)
        while a == b:
            a = _choose_borderish(rng)

        numerator = _linear_factor(var, a)
        denominator = _linear_factor(var, b, denominator=True)
        expr = f"({numerator})/{denominator}"
        op_display = _op_symbol(op)
        answer = self._solve_interval(a, b, op)
        signs = self._sign_chart_text(a, b)

        steps = (
            _step(f"{numerator} = 0 {SCRATCH_ARROW} {var} = {_fmt_int(a)}", "zero"),
            _step(f"{denominator} = 0 {SCRATCH_ARROW} {var} {SCRATCH_NE} {_fmt_int(b)}", "undefined"),
            _step(signs, "sign_chart"),
            _step(f"{expr} {op_display} 0 {SCRATCH_ARROW} {answer}", "result"),
        )

        return Problem(
            question_template=f"{{{{SOLVE_INEQUALITY_QUERY}}}} ${expr} {op_display} 0$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_INEQUALITY_QUERY": "SOLVE_INEQUALITY_QUERY"},
            symbolic_answer=answer,
        )

    def _solve_interval(self, zero: int, undefined: int, op: str) -> str:
        points = sorted([zero, undefined])
        candidates: list[tuple[str, str, int | None, int | None]] = [
            (f"{SCRATCH_MINUS}{INF}", _fmt_int(points[0]), None, points[0]),
            (_fmt_int(points[0]), _fmt_int(points[1]), points[0], points[1]),
            (_fmt_int(points[1]), INF, points[1], None),
        ]
        intervals: list[str] = []
        for left_text, right_text, left_value, right_value in candidates:
            test = self._test_point(left_value, right_value)
            sign = 1 if Fraction(test - zero, test - undefined) > 0 else -1
            if not _sign_satisfies(sign, op):
                continue
            left_closed = op in {">=", "<="} and left_value == zero
            right_closed = op in {">=", "<="} and right_value == zero
            intervals.append(_interval(left_text, right_text, left_closed, right_closed))
        return _join_intervals(intervals)

    def _sign_chart_text(self, zero: int, undefined: int) -> str:
        points = sorted([zero, undefined])
        labels = [
            (None, points[0]),
            (points[0], points[1]),
            (points[1], None),
        ]
        parts: list[str] = []
        for left, right in labels:
            test = self._test_point(left, right)
            sign = "+" if Fraction(test - zero, test - undefined) > 0 else SCRATCH_MINUS
            left_text = f"{SCRATCH_MINUS}{INF}" if left is None else _fmt_int(left)
            right_text = INF if right is None else _fmt_int(right)
            parts.append(f"({left_text}, {right_text}): {sign}")
        return ", ".join(parts)

    def _test_point(self, left: int | None, right: int | None) -> Fraction:
        if left is None and right is None:
            return Fraction(0)
        if left is None:
            return Fraction(right - 1)
        if right is None:
            return Fraction(left + 1)
        return Fraction(left + right, 2)


@GeneratorRegistry.register("discriminant_parameter_cases")
class DiscriminantParameterCasesGenerator(_CaseReasoningBase):
    """6.19.1 — Parameter cases from the quadratic discriminant."""

    @property
    def stage(self) -> str:
        return "6.19.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "discriminant_two_roots",
            "discriminant_repeated_root",
            "discriminant_no_real_roots",
            "discriminant_zero_boundary",
            "discriminant_large_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        var = rng.choice(list("xytmn"))
        if problem_type == "discriminant_zero_boundary":
            b = 0
        elif problem_type == "discriminant_large_boundary":
            b = rng.choice([98, 100, -100])
        else:
            b = _choose_borderish(rng)
        target = {
            "discriminant_two_roots": "two",
            "discriminant_repeated_root": "equal",
            "discriminant_no_real_roots": "none",
            "discriminant_zero_boundary": "equal",
            "discriminant_large_boundary": rng.choice(["two", "none"]),
        }[problem_type]
        threshold = Fraction(b * b, 4)

        equation = self._format_equation(var, b)
        if target == "two":
            condition = f"k < {_fmt_frac(threshold)}"
            discrim_condition = "D > 0"
            question_tail = "two real roots"
        elif target == "equal":
            condition = f"k = {_fmt_frac(threshold)}"
            discrim_condition = "D = 0"
            question_tail = "one repeated real root"
        else:
            condition = f"k > {_fmt_frac(threshold)}"
            discrim_condition = "D < 0"
            question_tail = "no real roots"

        b2 = b * b
        steps = (
            _step(f"D = b^2 {SCRATCH_MINUS} 4ac", "formula"),
            _step(f"D = ({_fmt_int(b)})^2 {SCRATCH_MINUS} 4(1)(k) = {_fmt_int(b2)} {SCRATCH_MINUS} 4k", "substitute"),
            _step(f"{discrim_condition} {SCRATCH_ARROW} {_fmt_int(b2)} {self._op_for_target(target)} 4k", "case"),
            _step(condition, "solve"),
        )

        return Problem(
            question_template=f"For which $k$ does ${equation}$ have {question_tail}?",
            answer=condition,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={},
            symbolic_answer=condition,
        )

    def _format_equation(self, var: str, b: int) -> str:
        parts = [f"{var}^2"]
        if b > 0:
            parts.append(f"{SCRATCH_PLUS} {_format_linear_term(b, var)}")
        elif b < 0:
            parts.append(f"{SCRATCH_MINUS} {_format_linear_term(abs(b), var)}")
        parts.append(f"{SCRATCH_PLUS} k = 0")
        return " ".join(parts)

    def _op_for_target(self, target: str) -> str:
        if target == "two":
            return SCRATCH_GT
        if target == "equal":
            return "="
        return SCRATCH_LT


@GeneratorRegistry.register("vieta_root_transform")
class VietaRootTransformGenerator(_CaseReasoningBase):
    """6.19.2 — Construct and transform roots using Vieta data."""

    @property
    def stage(self) -> str:
        return "6.19.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["vieta_root_transform"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        var = rng.choice(list("xytmn"))
        mode = rng.choice(["construct", "shift", "square", "reciprocal"])
        if mode == "reciprocal":
            r1, r2 = _choose_distinct_pair(rng, allow_zero=False)
        else:
            r1, r2 = _choose_distinct_pair(rng)
        r1, r2 = sorted((r1, r2))
        s = r1 + r2
        p = r1 * r2

        if mode == "construct":
            answer = _format_quadratic_from_roots(var, r1, r2)
            # Declare the variable in the question: it is the only place the
            # answer's letter is knowable (the roots alone don't fix it).
            question = f"Construct the monic quadratic in ${var}$ with roots ${_fmt_int(r1)}$ and ${_fmt_int(r2)}$."
            steps = (
                _step(f"s = {_fmt_int(r1)} {SCRATCH_PLUS} {_paren(r2)} = {_fmt_int(s)}", "sum"),
                _step(f"p = {_fmt_int(r1)} {SCRATCH_TIMES} {_paren(r2)} = {_fmt_int(p)}", "product"),
                _step(f"{var}^2 {SCRATCH_MINUS} s{var} {SCRATCH_PLUS} p = 0", "vieta"),
                _step(answer, "result"),
            )
        elif mode == "shift":
            shift = rng.choice([-10, -9, -1, 1, 9, 10])
            new_sum = s + 2 * shift
            new_product = p + shift * s + shift * shift
            answer = f"s' = {_fmt_int(new_sum)}, p' = {_fmt_int(new_product)}"
            question = (
                f"If roots $α,β$ have $s = {_fmt_int(s)}$, $p = {_fmt_int(p)}$, "
                f"find sum/product of $α {_signed_term(shift)}, β {_signed_term(shift)}$."
            )
            steps = (
                _step(f"s = α + β = {_fmt_int(s)}, p = αβ = {_fmt_int(p)}", "vieta"),
                _step(f"s' = (α {_signed_term(shift)}) + (β {_signed_term(shift)}) = s {_signed_term(2 * shift)}", "target_sum"),
                _step(f"s' = {_fmt_int(new_sum)}", "compute_sum"),
                _step(f"p' = (α {_signed_term(shift)})(β {_signed_term(shift)}) = p {_signed_term(shift)}s {_signed_term(shift * shift)}", "target_product"),
                _step(f"p' = {_fmt_int(new_product)}", "compute_product"),
            )
        elif mode == "square":
            new_sum = s * s - 2 * p
            new_product = p * p
            answer = f"s' = {_fmt_int(new_sum)}, p' = {_fmt_int(new_product)}"
            question = (
                f"If roots $α,β$ have $s = {_fmt_int(s)}$, $p = {_fmt_int(p)}$, "
                "find sum/product of $α^2, β^2$."
            )
            steps = (
                _step(f"s = α + β = {_fmt_int(s)}, p = αβ = {_fmt_int(p)}", "vieta"),
                _step(f"s' = α^2 + β^2 = s^2 {SCRATCH_MINUS} 2p", "target_sum"),
                _step(f"s' = ({_fmt_int(s)})^2 {SCRATCH_MINUS} 2({_fmt_int(p)}) = {_fmt_int(new_sum)}", "compute_sum"),
                _step(f"p' = α^2β^2 = p^2 = ({_fmt_int(p)})^2 = {_fmt_int(new_product)}", "compute_product"),
            )
        else:
            new_sum = Fraction(s, p)
            new_product = Fraction(1, p)
            answer = f"s' = {_fmt_frac(new_sum)}, p' = {_fmt_frac(new_product)}"
            question = (
                f"If roots $α,β$ have $s = {_fmt_int(s)}$, $p = {_fmt_int(p)}$, "
                "find sum/product of $1/α, 1/β$."
            )
            steps = (
                _step(f"s = α + β = {_fmt_int(s)}, p = αβ = {_fmt_int(p)}", "vieta"),
                _step(f"s' = 1/α + 1/β = (α + β)/(αβ) = s/p", "target_sum"),
                _step(f"s' = {_fmt_int(s)}/{_fmt_int(p)} = {_fmt_frac(new_sum)}", "compute_sum"),
                _step(f"p' = 1/(αβ) = 1/p = {_fmt_frac(new_product)}", "compute_product"),
            )

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={},
            symbolic_answer=answer,
        )


@GeneratorRegistry.register("algebra_identity_simplify")
class AlgebraIdentitySimplificationGenerator(_CaseReasoningBase):
    """6.20.1 — Simplify expressions using standard algebra identities."""

    @property
    def stage(self) -> str:
        return "6.20.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "identity_difference_squares",
            "identity_binomial_square_plus",
            "identity_binomial_square_minus",
            "identity_sum_cubes",
            "identity_difference_cubes",
            "identity_boundary_coefficients",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        var = rng.choice(list("xytmn"))
        if problem_type == "identity_difference_squares":
            mode = "difference_squares"
        elif "binomial" in problem_type:
            mode = "binomial_square"
        else:
            mode = "cube_quotient"
        coeff = rng.choice([99, -99, 100, -100]) if "boundary" in problem_type else rng.choice([1, -1, 2, -2, 9, -9, 10, -10])
        const = rng.choice([99, 100, 999, 1000]) if "boundary" in problem_type else rng.choice([1, 2, 9, 10, 99, 100])

        if mode == "difference_squares":
            a_term = _format_linear_term(coeff, var)
            expression = f"({a_term} {SCRATCH_PLUS} {_fmt_int(const)})({a_term} {SCRATCH_MINUS} {_fmt_int(const)})"
            answer = _format_quadratic_expr(coeff * coeff, 0, -(const * const), var)
            steps = (
                _step(f"A = {a_term}, B = {_fmt_int(const)}", "bind"),
                _step(f"(A + B)(A {SCRATCH_MINUS} B) = A^2 {SCRATCH_MINUS} B^2", "identity"),
                _step(f"({a_term})^2 {SCRATCH_MINUS} ({_fmt_int(const)})^2", "substitute"),
                _step(answer, "result"),
            )
        elif mode == "binomial_square":
            sign = -1 if problem_type == "identity_binomial_square_minus" else 1
            a_term = _format_linear_term(coeff, var)
            op = SCRATCH_PLUS if sign > 0 else SCRATCH_MINUS
            expression = f"({a_term} {op} {_fmt_int(const)})^2"
            middle = 2 * coeff * const * sign
            answer = _format_quadratic_expr(coeff * coeff, middle, const * const, var)
            identity = f"(A {op} B)^2 = A^2 {SCRATCH_PLUS if sign > 0 else SCRATCH_MINUS} 2AB {SCRATCH_PLUS} B^2"
            steps = (
                _step(f"A = {a_term}, B = {_fmt_int(const)}", "bind"),
                _step(identity, "identity"),
                _step(f"({a_term})^2 {_signed_term(middle)}{var} {SCRATCH_PLUS} ({_fmt_int(const)})^2", "substitute"),
                _step(answer, "result"),
            )
        else:
            sign = 1 if problem_type == "identity_sum_cubes" else -1
            op = SCRATCH_PLUS if sign > 0 else SCRATCH_MINUS
            denominator = f"{var} {op} {_fmt_int(const)}"
            numerator = f"{var}^3 {op} {_fmt_int(const ** 3)}"
            expression = f"({numerator})/({denominator})"
            if sign > 0:
                answer = _format_quadratic_expr(1, -const, const * const, var)
                identity = f"A^3 {SCRATCH_PLUS} B^3 = (A {SCRATCH_PLUS} B)(A^2 {SCRATCH_MINUS} AB {SCRATCH_PLUS} B^2)"
            else:
                answer = _format_quadratic_expr(1, const, const * const, var)
                identity = f"A^3 {SCRATCH_MINUS} B^3 = (A {SCRATCH_MINUS} B)(A^2 {SCRATCH_PLUS} AB {SCRATCH_PLUS} B^2)"
            steps = (
                _step(f"A = {var}, B = {_fmt_int(const)}", "bind"),
                _step(identity, "identity"),
                _step(f"({denominator})({answer})/({denominator})", "factor"),
                _step(answer, "result"),
            )

        return Problem(
            question_template=f"{{{{SIMPLIFY_QUERY}}}} ${expression}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SIMPLIFY_QUERY": "SIMPLIFY_QUERY"},
            symbolic_answer=answer,
        )
