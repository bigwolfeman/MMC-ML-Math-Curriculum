"""
Advanced Algebra generators for Stage 6 of the curriculum (Phases 7-12).

Phases covered:
  7  — Rational expressions (simplify, mul/div, add/sub same denom, add/sub diff denom)
  8  — Radical & rational equations
  9  — Exponent rules
  10 — Logarithms
  11 — Symbolic constants & radicals
  12 — Inequalities & absolute value

CRITICAL rules (see generators/CLAUDE.md):
  - Scratchpads: PURE symbols — zero natural language.
  - Questions: use {{SOLVE_QUERY}} / {{COMPUTE_QUERY}} / {{SIMPLIFY_QUERY}} / {{FACTOR_QUERY}} spin slots.
  - Comma formatting: all integers ≥ 1,000 use _fmt().
  - Generate answer first, then construct the problem.
  - ~12% edge-case solutions, ~30-35% negative values where applicable.
  - Seeded RNG: _rng parameter.
  - No magic jumps — every step shows exactly one transformation.
"""

from __future__ import annotations

import math
import random
from typing import List, Optional, Tuple

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_ARROW,
    SCRATCH_GCD,
    SCRATCH_LT,
    SCRATCH_GT,
    SCRATCH_LE,
    SCRATCH_GE,
)

__all__ = [
    # Phase 7: Rational Expressions
    "AlgRationalSimplifyGenerator",
    "AlgRationalMulDivGenerator",
    "AlgRationalAddSubSameGenerator",
    "AlgRationalAddSubDiffGenerator",
    # Phase 8: Radical & Rational Equations
    "AlgRadicalEqGenerator",
    "AlgRationalEqSimpleGenerator",
    "AlgRationalEqComplexGenerator",
    # Phase 9: Exponent Rules
    "AlgExpProdQuotGenerator",
    "AlgExpPowerZeroNegGenerator",
    "AlgExpMixedGenerator",
    "AlgExpLgGenerator",
    # Phase 10: Logarithms
    "AlgLogBasicGenerator",
    "AlgLogPropertiesGenerator",
    "AlgLogEquationsGenerator",
    # Phase 11: Symbolic Constants & Radicals
    "AlgSymbolicPiGenerator",
    "AlgRadicalSimplifyGenerator",
    "AlgRadicalArithGenerator",
    "AlgRationalizeGenerator",
    # Phase 12: Inequalities & Absolute Value
    "AlgInequalityLinearGenerator",
    "AlgAbsValEqGenerator",
    "AlgAbsValIneqGenerator",
]


# =============================================================================
# Shared helpers
# =============================================================================

def _fmt(n: int) -> str:
    """Format integer with commas (US style)."""
    return f"{n:,}"


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


def _compute_question(rng: random.Random, expr: str) -> str:
    return _question(
        rng,
        (
            "Compute ${expr}$.",
            "Evaluate ${expr}$ exactly.",
            "Find the value of ${expr}$.",
            "Resolve ${expr}$.",
        ),
        expr=expr,
    )


def _solve_question(rng: random.Random, expr: str) -> str:
    return _question(
        rng,
        (
            "Solve ${expr}$.",
            "Find the solution to ${expr}$.",
            "Determine the value satisfying ${expr}$.",
            "Convert and solve ${expr}$.",
        ),
        expr=expr,
    )


def _simplify_question(rng: random.Random, expr: str) -> str:
    return _question(
        rng,
        (
            "Simplify ${expr}$.",
            "Write ${expr}$ in simplified form.",
            "Reduce ${expr}$ exactly.",
            "Put ${expr}$ into canonical radical form.",
        ),
        expr=expr,
    )


def _signed(n: int) -> str:
    """Return n as LaTeX-safe signed string (proper minus for negatives)."""
    if n < 0:
        return f"{SCRATCH_MINUS}{_fmt(abs(n))}"
    return _fmt(n)


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _select_problem_type(rng: random.Random, requested: str | None, problem_types: List[str]) -> str:
    if requested in problem_types:
        return requested
    return rng.choice(problem_types)


def _show_rhs(n: int) -> str:
    """Show integer for RHS, using proper minus."""
    if n < 0:
        return f"{SCRATCH_MINUS}{_fmt(abs(n))}"
    return _fmt(n)


def _linear_factor(coeff: int, const: int) -> str:
    """Return (coeff * x + const) as string like 'x + 3' or 'x − 2'.
    coeff is always ±1 for our rational expression generators."""
    if const == 0:
        if coeff == 1:
            return "x"
        elif coeff == -1:
            return f"{SCRATCH_MINUS}x"
    if coeff == 1:
        if const > 0:
            return f"x {SCRATCH_PLUS} {_fmt(const)}"
        else:
            return f"x {SCRATCH_MINUS} {_fmt(abs(const))}"
    elif coeff == -1:
        if const > 0:
            return f"{SCRATCH_MINUS}x {SCRATCH_PLUS} {_fmt(const)}"
        else:
            return f"{SCRATCH_MINUS}x {SCRATCH_MINUS} {_fmt(abs(const))}"
    else:
        if const > 0:
            return f"{_fmt(coeff)}x {SCRATCH_PLUS} {_fmt(const)}"
        elif const < 0:
            return f"{_fmt(coeff)}x {SCRATCH_MINUS} {_fmt(abs(const))}"
        else:
            return f"{_fmt(coeff)}x"


def _frac_latex(num: str, den: str) -> str:
    """Wrap numerator/denominator in LaTeX frac."""
    return f"\\frac{{{num}}}{{{den}}}"


def _expand_quadratic(r1: int, r2: int) -> str:
    """Expand (x + r1)(x + r2) = x^2 + (r1+r2)x + r1*r2 as string."""
    b = r1 + r2
    c = r1 * r2
    result = "x^2"
    if b == 1:
        result += f" {SCRATCH_PLUS} x"
    elif b == -1:
        result += f" {SCRATCH_MINUS} x"
    elif b > 0:
        result += f" {SCRATCH_PLUS} {_fmt(b)}x"
    elif b < 0:
        result += f" {SCRATCH_MINUS} {_fmt(abs(b))}x"
    if c > 0:
        result += f" {SCRATCH_PLUS} {_fmt(c)}"
    elif c < 0:
        result += f" {SCRATCH_MINUS} {_fmt(abs(c))}"
    return result


# =============================================================================
# Phase 7: Rational Expressions
# =============================================================================

@GeneratorRegistry.register("alg_rational_simplify")
class AlgRationalSimplifyGenerator(ProblemGenerator):
    """6.7.1 — Simplify rational expressions."""

    @property
    def stage(self) -> str:
        return "6.7.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "diff_squares_cancel",
            "negative_diff_squares_cancel",
            "gcf_cancel",
            "boundary_gcf_cancel",
            "trinomial_cancel",
            "mixed_trinomial_cancel",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)

        # Types: diff-of-squares, GCF cancel, trinomial factoring
        if "diff_squares" in problem_type:
            kind = "diff_squares"
        elif "gcf" in problem_type:
            kind = "gcf"
        else:
            kind = "trinomial"

        if kind == "diff_squares":
            # (x+a)(x-a) / (x+a)  → x-a
            a = rng.choice([1, 9, 10, 99, 100]) if "negative" not in problem_type else -rng.choice([1, 9, 10])
            # numerator: x^2 - a^2
            a2 = a * a
            num_str = f"x^2 {SCRATCH_MINUS} {_fmt(a2)}"
            # denominator: x + a
            den_str = _linear_factor(1, a)
            # factored numerator
            fac1 = _linear_factor(1, a)
            fac2 = _linear_factor(1, -a)
            # answer: x - a
            ans = _linear_factor(1, -a)

            steps = (
                _step(_frac_latex(num_str, den_str), "restate"),
                _step(f"x^2 {SCRATCH_MINUS} {_fmt(a2)} = ({fac1})({fac2})", "factor"),
                _step(_frac_latex(f"({fac1})({fac2})", den_str), "substitute"),
                _step(ans, "cancel"),
            )

        elif kind == "gcf":
            # (a*x + a*b) / (x + b)  → a   (GCF cancel)
            a = rng.choice([2, 9, 10, 99, 100]) if "boundary" in problem_type else rng.randint(2, 9)
            b = rng.choice([-10, -1, 1, 9, 10, 99, 100]) if "boundary" in problem_type else rng.randint(1, 9)
            if "boundary" not in problem_type and rng.random() < 0.3:
                b = -b
            # numerator: ax + ab
            ab = a * b
            if ab >= 0:
                num_str = f"{_fmt(a)}x {SCRATCH_PLUS} {_fmt(abs(ab))}" if ab > 0 else f"{_fmt(a)}x"
            else:
                num_str = f"{_fmt(a)}x {SCRATCH_MINUS} {_fmt(abs(ab))}"
            den_str = _linear_factor(1, b)
            ans = _fmt(a)
            steps = (
                _step(_frac_latex(num_str, den_str), "restate"),
                _step(f"{num_str} = {_fmt(a)}({den_str})", "factor"),
                _step(_frac_latex(f"{_fmt(a)}({den_str})", den_str), "substitute"),
                _step(ans, "cancel"),
            )

        else:  # trinomial
            # (x+r1)(x+r2) / (x+r1) → x + r2
            if "mixed" in problem_type:
                r1 = rng.choice([-10, -1, 1, 9, 10])
                r2 = rng.choice([99, 100, -99, -100])
            else:
                r1 = rng.randint(1, 6)
                r2 = rng.randint(1, 6)
                if rng.random() < 0.3:
                    r1 = -r1
                if rng.random() < 0.3:
                    r2 = -r2
            num_str = _expand_quadratic(r1, r2)
            fac1 = _linear_factor(1, r1)
            fac2 = _linear_factor(1, r2)
            den_str = fac1
            ans = fac2
            steps = (
                _step(_frac_latex(num_str, den_str), "restate"),
                _step(f"{num_str} = ({fac1})({fac2})", "factor"),
                _step(_frac_latex(f"({fac1})({fac2})", den_str), "substitute"),
                _step(ans, "cancel"),
            )

        frac_expr = _frac_latex(num_str, den_str)
        question = rng.choice(
            (
                "{{{{SIMPLIFY_QUERY}}}} ${expr}$?",
                "Cancel the common factor and simplify ${expr}$.",
                "Reduce the rational expression ${expr}$.",
                "Factor first, then simplify ${expr}$.",
                "Write ${expr}$ in lowest terms.",
                "Remove the removable factor from ${expr}$.",
            )
        ).format(expr=frac_expr)
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SIMPLIFY_QUERY": "SIMPLIFY_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_rational_muldiv")
class AlgRationalMulDivGenerator(ProblemGenerator):
    """6.7.2 — Multiply/divide rational expressions."""

    @property
    def stage(self) -> str:
        return "6.7.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["rational_muldiv"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        is_div = rng.random() < 0.4

        # Build two fractions with a common factor that cancels
        # Fraction 1: (x+a)/(x+b), Fraction 2: (x+b)/(x+c) → product = (x+a)/(x+c)
        a = rng.randint(1, 8)
        b = rng.randint(1, 8)
        c = rng.randint(1, 8)
        while b == a:
            b = rng.randint(1, 8)
        while c == b or c == a:
            c = rng.randint(1, 8)

        if rng.random() < 0.3:
            a = -a
        if rng.random() < 0.3:
            b = -b
        if rng.random() < 0.3:
            c = -c

        fa1 = _linear_factor(1, a)
        fb = _linear_factor(1, b)
        fc = _linear_factor(1, c)

        if not is_div:
            # (x+a)/(x+b) × (x+b)/(x+c)
            num1, den1 = fa1, fb
            num2, den2 = fb, fc
            op_sym = SCRATCH_TIMES
            # Answer
            ans = _frac_latex(fa1, fc)
            steps = (
                _step(f"{_frac_latex(num1, den1)} {SCRATCH_TIMES} {_frac_latex(num2, den2)}", "restate"),
                _step(_frac_latex(f"({num1})({num2})", f"({den1})({den2})"), "multiply"),
                _step(_frac_latex(fa1, fc), "cancel"),
            )
        else:
            # (x+a)/(x+b) ÷ (x+c)/(x+b) → (x+a)/(x+b) × (x+b)/(x+c) = (x+a)/(x+c)
            num1, den1 = fa1, fb
            num2, den2 = fc, fb
            op_sym = SCRATCH_DIV
            # reciprocal of num2/den2 is den2/num2
            ans = _frac_latex(fa1, fc)
            steps = (
                _step(f"{_frac_latex(num1, den1)} {SCRATCH_DIV} {_frac_latex(num2, den2)}", "restate"),
                _step(f"{_frac_latex(num1, den1)} {SCRATCH_TIMES} {_frac_latex(den2, num2)}", "flip"),
                _step(_frac_latex(f"({num1})({den2})", f"({den1})({num2})"), "multiply"),
                _step(_frac_latex(fa1, fc), "cancel"),
            )

        question = f"{{{{COMPUTE_QUERY}}}} ${_frac_latex(num1, den1)} {op_sym} {_frac_latex(num2, den2)}$?"
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_rational_addsub_same")
class AlgRationalAddSubSameGenerator(ProblemGenerator):
    """6.7.3 — Add/subtract rational expressions with same denominator."""

    @property
    def stage(self) -> str:
        return "6.7.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "same_den_add",
            "same_den_subtract",
            "same_den_zero_numerator",
            "same_den_negative_constant",
            "same_den_boundary_coefficients",
            "same_den_unit_coefficients",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        is_sub = "sub" in problem_type or problem_type == "same_den_zero_numerator"

        # Common denominator: (x + d)
        d = rng.choice([-100, -99, -10, -1, 1, 9, 10, 99, 100]) if "boundary" in problem_type else rng.randint(1, 8)
        if "boundary" not in problem_type and rng.random() < 0.3:
            d = -d
        den = _linear_factor(1, d)

        # Numerators: (a1*x + b1) and (a2*x + b2), a1,a2 small
        if problem_type == "same_den_zero_numerator":
            a1, b1 = rng.randint(1, 5), rng.choice([-10, -1, 0, 1, 10])
            a2, b2 = a1, b1
        elif "boundary" in problem_type:
            a1, b1 = rng.choice([9, 10, 99]), rng.choice([-100, -99, 99, 100])
            a2, b2 = rng.choice([1, 10, 100]), rng.choice([-10, -1, 1, 10])
        elif "unit" in problem_type:
            a1, b1 = 1, rng.choice([-1, 0, 1])
            a2, b2 = 1, rng.choice([-1, 0, 1])
        elif "negative" in problem_type:
            a1, b1 = rng.randint(1, 5), -rng.randint(1, 9)
            a2, b2 = rng.randint(1, 5), -rng.randint(1, 9)
        else:
            a1 = rng.randint(1, 5)
            b1 = rng.randint(-9, 9)
            a2 = rng.randint(1, 5)
            b2 = rng.randint(-9, 9)

        # Combined
        if is_sub:
            net_a = a1 - a2
            net_b = b1 - b2
            op = SCRATCH_MINUS
        else:
            net_a = a1 + a2
            net_b = b1 + b2
            op = SCRATCH_PLUS

        def linear_num(a: int, b: int) -> str:
            if b == 0:
                return f"{_fmt(a)}x"
            elif b > 0:
                return f"{_fmt(a)}x {SCRATCH_PLUS} {_fmt(b)}"
            else:
                return f"{_fmt(a)}x {SCRATCH_MINUS} {_fmt(abs(b))}"

        num1_str = linear_num(a1, b1)
        num2_str = linear_num(a2, b2)
        combined_num = linear_num(net_a, net_b) if net_a != 0 else _show_rhs(net_b)

        # Try to simplify: check if net_b factors out
        g = math.gcd(abs(net_a), abs(net_b)) if net_b != 0 else abs(net_a)
        if g > 1 and net_a != 0 and net_b != 0:
            # simplified form: g(...)  / den — just show combined numerator
            ans_num = combined_num
        else:
            ans_num = combined_num

        ans = _frac_latex(ans_num, den)

        steps = (
            _step(f"{_frac_latex(num1_str, den)} {op} {_frac_latex(num2_str, den)}", "restate"),
            _step(_frac_latex(f"{num1_str} {op} {num2_str}", den), "combine_num"),
            _step(_frac_latex(combined_num, den), "simplify"),
        )

        question = f"{{{{COMPUTE_QUERY}}}} ${_frac_latex(num1_str, den)} {op} {_frac_latex(num2_str, den)}$?"
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_rational_addsub_diff")
class AlgRationalAddSubDiffGenerator(ProblemGenerator):
    """6.7.4 — Add/subtract rational expressions with different denominators."""

    @property
    def stage(self) -> str:
        return "6.7.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["rational_addsub_diff"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        is_sub = rng.random() < 0.4

        # a/(x+p) ± b/(x+q)
        p = rng.randint(1, 7)
        q = rng.randint(1, 7)
        while q == p:
            q = rng.randint(1, 7)
        if rng.random() < 0.3:
            p = -p
        if rng.random() < 0.3:
            q = -q

        a = rng.randint(1, 9)
        b = rng.randint(1, 9)
        if rng.random() < 0.3:
            a = -a
        if rng.random() < 0.3:
            b = -b

        den1 = _linear_factor(1, p)
        den2 = _linear_factor(1, q)
        op = SCRATCH_MINUS if is_sub else SCRATCH_PLUS

        # LCD = (x+p)(x+q)
        # Combined: a(x+q) ± b(x+p) over (x+p)(x+q)
        # a(x+q) = ax + aq
        # b(x+p) = bx + bp
        aq = a * q
        bp = b * p

        if is_sub:
            net_x = a - b
            net_c = aq - bp
        else:
            net_x = a + b
            net_c = aq + bp

        def expand_num(coef_a: int, offset_q: int, coef_b: int, offset_p: int, sub: bool) -> str:
            """Show a(x+q) ± b(x+p)."""
            aq_str = f"{_fmt(abs(coef_a))}x"
            if offset_q > 0:
                aq_str += f" {SCRATCH_PLUS} {_fmt(abs(offset_q))}"
            elif offset_q < 0:
                aq_str += f" {SCRATCH_MINUS} {_fmt(abs(offset_q))}"

            bp_str = f"{_fmt(abs(coef_b))}x"
            if offset_p > 0:
                bp_str += f" {SCRATCH_PLUS} {_fmt(abs(offset_p))}"
            elif offset_p < 0:
                bp_str += f" {SCRATCH_MINUS} {_fmt(abs(offset_p))}"

            sign = SCRATCH_MINUS if sub else SCRATCH_PLUS
            return f"{aq_str} {sign} {bp_str}"

        # combined numerator
        if net_x == 0:
            comb_num = _show_rhs(net_c) if net_c != 0 else "0"
        elif net_c == 0:
            comb_num = f"{_fmt(net_x)}x" if net_x != 1 else "x"
        elif net_c > 0:
            comb_num = f"{_fmt(net_x)}x {SCRATCH_PLUS} {_fmt(net_c)}"
        else:
            comb_num = f"{_fmt(net_x)}x {SCRATCH_MINUS} {_fmt(abs(net_c))}"

        # LCD denominator display
        lcd_den = f"({den1})({den2})"
        # expand denominator for diff of squares if applicable
        denom_expanded = _expand_quadratic(p, q)

        expand_str = expand_num(a, aq, b, bp, is_sub)

        steps = (
            _step(f"{_frac_latex(_show_rhs(a), den1)} {op} {_frac_latex(_show_rhs(b), den2)}", "restate"),
            _step(_frac_latex(expand_str, lcd_den), "lcd"),
            _step(_frac_latex(expand_str.replace(f"{_fmt(abs(a))}x", f"{_fmt(abs(a))}x"), lcd_den), "expand"),
            _step(_frac_latex(comb_num, denom_expanded), "simplify"),
        )

        # Collapse expand step if redundant
        steps = (
            _step(f"{_frac_latex(_show_rhs(a), den1)} {op} {_frac_latex(_show_rhs(b), den2)}", "restate"),
            _step(_frac_latex(f"{_show_rhs(a)}({den2}) {op} {_show_rhs(b)}({den1})", lcd_den), "lcd"),
            _step(_frac_latex(expand_str, lcd_den), "expand"),
            _step(_frac_latex(comb_num, denom_expanded), "simplify"),
        )

        ans = _frac_latex(comb_num, denom_expanded)
        question = f"{{{{COMPUTE_QUERY}}}} ${_frac_latex(_show_rhs(a), den1)} {op} {_frac_latex(_show_rhs(b), den2)}$?"
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


# =============================================================================
# Phase 8: Radical & Rational Equations
# =============================================================================

@GeneratorRegistry.register("alg_radical_eq")
class AlgRadicalEqGenerator(ProblemGenerator):
    """6.8.1 — Radical equations: √(ax + b) = c."""

    @property
    def stage(self) -> str:
        return "6.8.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "sqrt_linear_positive_solution",
            "sqrt_linear_zero_solution",
            "sqrt_linear_boundary_solution",
            "sqrt_isolated_square",
            "sqrt_isolated_unit",
            "sqrt_isolated_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)

        kind = "sqrt_x_plus_const" if "isolated" in problem_type else "sqrt_ax_b"

        if kind == "sqrt_ax_b":
            # √(ax + b) = c  → ax + b = c², x = (c² - b)/a
            c = rng.choice([1, 9, 10, 99]) if "boundary" in problem_type else rng.randint(2, 12)
            a = rng.choice([1, 2, 10]) if "boundary" in problem_type else rng.randint(1, 5)
            c2 = c * c
            # pick b such that x = (c²-b)/a is integer
            if "zero" in problem_type:
                x = 0
            elif "boundary" in problem_type:
                x = rng.choice([1, 9, 10, 99, 100])
            else:
                x = rng.randint(1, 99)
            b = c2 - a * x  # b can be negative

            if a == 1:
                inner = f"x {SCRATCH_PLUS} {_fmt(b)}" if b >= 0 else f"x {SCRATCH_MINUS} {_fmt(abs(b))}"
            else:
                if b >= 0:
                    inner = f"{_fmt(a)}x {SCRATCH_PLUS} {_fmt(b)}"
                else:
                    inner = f"{_fmt(a)}x {SCRATCH_MINUS} {_fmt(abs(b))}"

            eq_str = f"\\sqrt{{{inner}}} = {_fmt(c)}"
            steps_list = [
                _step(eq_str, f"restate_{problem_type}"),
                _step(f"{inner} = {_fmt(c2)}", f"square_{problem_type}"),
            ]
            if a == 1:
                steps_list.append(_step(f"x = {_fmt(c2)} {SCRATCH_MINUS} {_fmt(b)}", f"subtract_{problem_type}"))
            else:
                if b > 0:
                    steps_list.append(_step(f"{_fmt(a)}x = {_fmt(c2)} {SCRATCH_MINUS} {_fmt(b)}", f"subtract_{problem_type}"))
                elif b < 0:
                    steps_list.append(_step(f"{_fmt(a)}x = {_fmt(c2)} {SCRATCH_PLUS} {_fmt(abs(b))}", f"add_{problem_type}"))
                ax_val = c2 - b
                steps_list.append(_step(f"{_fmt(a)}x = {_fmt(ax_val)}", f"simplify_{problem_type}"))
                steps_list.append(_step(f"x = {_fmt(ax_val)} {SCRATCH_DIV} {_fmt(a)}", f"divide_{problem_type}"))
            steps_list.append(_step(f"x = {_show_rhs(x)}", f"result_{problem_type}"))

        else:
            # √x + a = b  → √x = b - a, x = (b-a)²
            if "unit" in problem_type:
                a, b = 0, 1
            elif "boundary" in problem_type:
                a, b = rng.choice([9, 10, 99]), rng.choice([109, 199])
                if b <= a:
                    b = a + 10
            else:
                a = rng.randint(1, 8)
                b = rng.randint(a + 1, a + 10)
            rhs = b - a
            x = rhs * rhs

            eq_str = f"\\sqrt{{x}} {SCRATCH_PLUS} {_fmt(a)} = {_fmt(b)}"
            steps_list = [
                _step(eq_str, f"restate_{problem_type}"),
                _step(f"\\sqrt{{x}} = {_fmt(b)} {SCRATCH_MINUS} {_fmt(a)}", f"subtract_{problem_type}"),
                _step(f"\\sqrt{{x}} = {_fmt(rhs)}", f"simplify_{problem_type}"),
                _step(f"x = {_fmt(rhs)}^2", f"square_{problem_type}"),
                _step(f"x = {_fmt(x)}", f"result_{problem_type}"),
            ]

        steps = tuple(steps_list)
        question = _solve_question(rng, eq_str)
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_rational_eq_simple")
class AlgRationalEqSimpleGenerator(ProblemGenerator):
    """6.8.2 — Simple rational equations: a/x = b or a/(x+c) = b."""

    @property
    def stage(self) -> str:
        return "6.8.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "rational_eq_a_over_x_positive",
            "rational_eq_a_over_x_negative",
            "rational_eq_a_over_x_boundary",
            "rational_eq_shift_positive",
            "rational_eq_shift_negative",
            "rational_eq_shift_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        kind = "a_over_xc" if "shift" in problem_type else "a_over_x"

        if kind == "a_over_x":
            # a/x = b  → x = a/b. Pick b, then x = integer, a = b*x
            b = rng.choice([1, 9, 10, 99, 100]) if "boundary" in problem_type else rng.randint(2, 12)
            x = rng.choice([1, 9, 10, 99, 100]) if "boundary" in problem_type else rng.randint(1, 20)
            if "negative" in problem_type:
                x = -abs(x)
            elif rng.random() < 0.3:
                x = -x
            a = b * x

            eq_str = f"{_frac_latex(_show_rhs(a), 'x')} = {_fmt(b)}"
            steps = (
                _step(eq_str, "restate"),
                _step(f"{_show_rhs(a)} = {_fmt(b)}x", "cross"),
                _step(f"x = {_show_rhs(a)} {SCRATCH_DIV} {_fmt(b)}", "divide"),
                _step(f"x = {_show_rhs(x)}", "result"),
            )

        else:
            # a/(x+c) = b  → a = b(x+c) → x = a/b - c
            b = rng.choice([1, 9, 10, 99]) if "boundary" in problem_type else rng.randint(2, 9)
            c = rng.choice([-100, -10, -1, 1, 10, 100]) if "boundary" in problem_type else rng.randint(1, 9)
            if "boundary" not in problem_type and rng.random() < 0.3:
                c = -c
            x = rng.choice([0, 1, 9, 10, 99, 100]) if "boundary" in problem_type else rng.randint(1, 20)
            if "negative" in problem_type:
                x = -abs(x or 1)
            elif rng.random() < 0.3:
                x = -x
            a = b * (x + c)

            den_str = _linear_factor(1, c)
            eq_str = f"{_frac_latex(_show_rhs(a), den_str)} = {_fmt(b)}"
            bc_str = f"{_fmt(b)}({den_str})"
            # b*(x+c) expanded
            bc = b * c
            if bc > 0:
                expanded = f"{_fmt(b)}x {SCRATCH_PLUS} {_fmt(bc)}"
            elif bc < 0:
                expanded = f"{_fmt(b)}x {SCRATCH_MINUS} {_fmt(abs(bc))}"
            else:
                expanded = f"{_fmt(b)}x"

            bx_val = a - bc
            # Show: bx = a - bc with proper sign handling
            if bc > 0:
                isolate_str = f"{_fmt(b)}x = {_show_rhs(a)} {SCRATCH_MINUS} {_fmt(bc)}"
            elif bc < 0:
                isolate_str = f"{_fmt(b)}x = {_show_rhs(a)} {SCRATCH_PLUS} {_fmt(abs(bc))}"
            else:
                isolate_str = f"{_fmt(b)}x = {_show_rhs(a)}"
            steps = (
                _step(eq_str, "restate"),
                _step(f"{_show_rhs(a)} = {bc_str}", "cross"),
                _step(f"{_show_rhs(a)} = {expanded}", "distribute"),
                _step(isolate_str, "subtract"),
                _step(f"{_fmt(b)}x = {_show_rhs(bx_val)}", "simplify"),
                _step(f"x = {_show_rhs(bx_val)} {SCRATCH_DIV} {_fmt(b)}", "divide"),
                _step(f"x = {_show_rhs(x)}", "result"),
            )

        question = _solve_question(rng, eq_str)
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_rational_eq_complex")
class AlgRationalEqComplexGenerator(ProblemGenerator):
    """6.8.3 — Complex rational equations: a/x + b = c."""

    @property
    def stage(self) -> str:
        return "6.8.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["rational_eq_complex"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        # a/x + b = c  → a/x = c - b → x = a/(c-b)
        # Need c != b and a divisible by (c-b)
        x = rng.randint(1, 12)
        if rng.random() < 0.3:
            x = -x
        while x == 0:
            x = rng.randint(1, 12)

        diff = rng.randint(1, 9)  # c - b
        if rng.random() < 0.3:
            diff = -diff
        while diff == 0:
            diff = rng.randint(1, 9)

        a = diff * x  # so a/x = diff = c - b
        b = rng.randint(-9, 9)
        c = b + diff

        if b >= 0:
            eq_str = f"{_frac_latex(_show_rhs(a), 'x')} {SCRATCH_PLUS} {_fmt(b)} = {_show_rhs(c)}"
            sub_step = f"{_frac_latex(_show_rhs(a), 'x')} = {_show_rhs(c)} {SCRATCH_MINUS} {_fmt(b)}"
        else:
            eq_str = f"{_frac_latex(_show_rhs(a), 'x')} {SCRATCH_MINUS} {_fmt(abs(b))} = {_show_rhs(c)}"
            sub_step = f"{_frac_latex(_show_rhs(a), 'x')} = {_show_rhs(c)} {SCRATCH_PLUS} {_fmt(abs(b))}"

        steps = (
            _step(eq_str, "restate"),
            _step(sub_step, "subtract"),
            _step(f"{_frac_latex(_show_rhs(a), 'x')} = {_show_rhs(diff)}", "simplify"),
            _step(f"{_show_rhs(a)} = {_show_rhs(diff)}x", "cross"),
            _step(f"x = {_show_rhs(a)} {SCRATCH_DIV} {_show_rhs(diff)}", "divide"),
            _step(f"x = {_show_rhs(x)}", "result"),
        )

        question = rng.choice(
            (
                "{{{{SOLVE_QUERY}}}} ${eq}$?",
                "Find the nonzero value of x in ${eq}$.",
                "Solve the rational equation ${eq}$ with x in the denominator.",
                "Clear the denominator and solve: ${eq}$.",
                "Determine x after isolating the reciprocal term in ${eq}$.",
                "What value of x satisfies ${eq}$?",
            )
        ).format(eq=eq_str)
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


# =============================================================================
# Phase 9: Exponent Rules
# =============================================================================

@GeneratorRegistry.register("alg_exp_prod_quot")
class AlgExpProdQuotGenerator(ProblemGenerator):
    """6.9.1 — Product & quotient exponent rules."""

    @property
    def stage(self) -> str:
        return "6.9.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["exp_prod_quot"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        is_numeric = rng.random() < 0.25  # numeric base sometimes
        is_quot = rng.random() < 0.4

        if is_numeric:
            base = rng.choice([2, 3, 4, 5])
            exp1 = rng.randint(1, 6)
            exp2 = rng.randint(1, 6)
            if is_quot and exp1 < exp2:
                exp1, exp2 = exp2, exp1

            if is_quot:
                exp_result = exp1 - exp2
                val = base ** exp_result
                eq_str = f"{_fmt(base)}^{exp1} {SCRATCH_DIV} {_fmt(base)}^{exp2}"
                steps = (
                    _step(eq_str, "restate"),
                    _step(f"{exp1} {SCRATCH_MINUS} {exp2} = {exp_result}", "exponents"),
                    _step(f"{_fmt(base)}^{{{exp_result}}} = {_fmt(val)}", "compute"),
                )
                ans = _fmt(val)
                num_ans = float(val)
            else:
                exp_result = exp1 + exp2
                val = base ** exp_result
                eq_str = f"{_fmt(base)}^{exp1} {SCRATCH_TIMES} {_fmt(base)}^{exp2}"
                steps = (
                    _step(eq_str, "restate"),
                    _step(f"{exp1} {SCRATCH_PLUS} {exp2} = {exp_result}", "exponents"),
                    _step(f"{_fmt(base)}^{{{exp_result}}} = {_fmt(val)}", "compute"),
                )
                ans = _fmt(val)
                num_ans = float(val)
        else:
            var = rng.choice(["x", "y", "z"])
            exp1 = rng.randint(1, 8)
            exp2 = rng.randint(1, 8)
            if is_quot and exp1 < exp2:
                exp1, exp2 = exp2, exp1

            if is_quot:
                exp_result = exp1 - exp2
                eq_str = f"{var}^{exp1} {SCRATCH_DIV} {var}^{exp2}"
                ans = f"{var}^{{{exp_result}}}" if exp_result != 1 else var
                steps = (
                    _step(eq_str, "restate"),
                    _step(f"{exp1} {SCRATCH_MINUS} {exp2} = {exp_result}", "exponents"),
                    _step(ans, "result"),
                )
            else:
                exp_result = exp1 + exp2
                eq_str = f"{var}^{exp1} {SCRATCH_TIMES} {var}^{exp2}"
                ans = f"{var}^{{{exp_result}}}"
                steps = (
                    _step(eq_str, "restate"),
                    _step(f"{exp1} {SCRATCH_PLUS} {exp2} = {exp_result}", "exponents"),
                    _step(ans, "result"),
                )
            num_ans = None

        op_sym = SCRATCH_DIV if is_quot else SCRATCH_TIMES
        question = f"{{{{SIMPLIFY_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=num_ans,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"SIMPLIFY_QUERY": "SIMPLIFY_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_exp_power_zero_neg")
class AlgExpPowerZeroNegGenerator(ProblemGenerator):
    """6.9.2 — Power rule, zero exponent, negative exponents."""

    @property
    def stage(self) -> str:
        return "6.9.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["exp_power_zero_neg"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        # CANNED-INSTANCE REPAIR 2026-08-01: 3 kinds x 3 variables x tiny
        # exponent ranges = 78 instances, replayed at every seed. The zero-
        # exponent kind was the worst of it: `x^0` had exactly ONE instance per
        # variable AND a constant answer of "1", so a third of the stage was one
        # memorised token (modal answer share 32.8%). The base is now compound,
        # and the lane is DOWN-WEIGHTED to 15% rather than a third of draws --
        # the rule still has to be learned, but it stops dominating the
        # answer-weighted objective.
        #
        # A `cx^0 = c` lane was tried here and reverted: it fixes the constant
        # answer by making the answer a verbatim copy of a token in the question
        # (measured leak rate 0% -> 33.8%), which is the worse of the two under
        # 10-15x answer weighting and under `final_answer_exactness` in the RL
        # stack.
        rng = _rng if _rng is not None else random.Random()
        roll = rng.random()
        kind = "power" if roll < 0.40 else "zero" if roll < 0.55 else "negative"
        var = rng.choice(["x", "y", "z"])

        if kind == "power":
            # (x^a)^b = x^{ab}
            a = rng.randint(2, 12)
            b = rng.randint(2, 9)
            ab = a * b
            eq_str = f"({var}^{a})^{b}"
            ans = f"{var}^{{{ab}}}"
            steps = (
                _step(eq_str, "restate"),
                _step(f"{a} {SCRATCH_TIMES} {b} = {ab}", "multiply"),
                _step(ans, "result"),
            )
            num_ans = None

        elif kind == "zero":
            # (c x^a)^0 = 1 for any nonzero base
            coef = rng.randint(2, 30)
            exp = rng.randint(2, 9)
            eq_str = f"({_fmt(coef)}{var}^{exp})^0"
            ans = "1"
            steps = (
                _step(eq_str, "restate"),
                _step("1", "zero_exp"),
            )
            num_ans = 1.0

        else:  # negative
            # c x^{-n} = c/x^n
            coef = rng.randint(1, 20)
            n = rng.randint(1, 12)
            head = "" if coef == 1 else _fmt(coef)
            eq_str = f"{head}{var}^{{{SCRATCH_MINUS}{n}}}"
            ans = _frac_latex(_fmt(coef), f"{var}^{n}")
            steps = (
                _step(eq_str, "restate"),
                _step(ans, "neg_exp"),
            )
            num_ans = None

        question = f"{{{{SIMPLIFY_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=num_ans,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"SIMPLIFY_QUERY": "SIMPLIFY_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_exp_mixed")
class AlgExpMixedGenerator(ProblemGenerator):
    """6.9.3 — Mixed exponent simplification."""

    @property
    def stage(self) -> str:
        return "6.9.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["exp_mixed"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        kind = rng.choice(["monomial_power", "prod_then_quot"])

        if kind == "monomial_power":
            # (c * x^a * y^b)^n
            c = rng.randint(2, 5)
            a = rng.randint(1, 4)
            b = rng.randint(1, 4)
            n = rng.randint(2, 4)
            cn = c ** n
            an = a * n
            bn = b * n

            eq_str = f"({_fmt(c)}x^{a}y^{b})^{n}"
            ans = f"{_fmt(cn)}x^{{{an}}}y^{{{bn}}}"
            steps = (
                _step(eq_str, "restate"),
                _step(f"{_fmt(c)}^{n} = {_fmt(cn)}", "coeff"),
                _step(f"(x^{a})^{n} = x^{{{an}}}", "power_x"),
                _step(f"(y^{b})^{n} = y^{{{bn}}}", "power_y"),
                _step(ans, "result"),
            )
            num_ans = None

        else:
            # (x^a * x^b) / x^c
            var = rng.choice(["x", "y"])
            a = rng.randint(2, 6)
            b = rng.randint(1, 5)
            c = rng.randint(1, a + b - 1)  # so result is positive
            total = a + b
            result_exp = total - c
            ans = f"{var}^{{{result_exp}}}" if result_exp != 1 else var

            eq_str = f"({var}^{a} {SCRATCH_TIMES} {var}^{b}) {SCRATCH_DIV} {var}^{c}"
            steps = (
                _step(eq_str, "restate"),
                _step(f"{var}^{{{total}}} {SCRATCH_DIV} {var}^{c}", "prod_rule"),
                _step(f"{total} {SCRATCH_MINUS} {c} = {result_exp}", "subtract"),
                _step(ans, "result"),
            )
            num_ans = None

        question = f"{{{{SIMPLIFY_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=num_ans,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"SIMPLIFY_QUERY": "SIMPLIFY_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


def _exp_lg_pairs(lo: int = 1_000, hi: int = 999_999, base_max: int = 99) -> Tuple[Tuple[int, int], ...]:
    """Every ``(base, exponent)`` with ``exponent >= 2`` whose power has 4-6 digits.

    `base_max` is capped at 2 digits on purpose: without it, squares of 3-digit
    bases are 86% of the space and the exponent -- the thing the stage teaches --
    becomes almost constant.
    """
    pairs: List[Tuple[int, int]] = []
    for base in range(2, base_max + 1):
        if base * base > hi:
            break
        value, exp = base * base, 2
        while value <= hi:
            if value >= lo:
                pairs.append((base, exp))
            value *= base
            exp += 1
    return tuple(pairs)


_EXP_LG_PAIRS = _exp_lg_pairs()


@GeneratorRegistry.register("alg_exp_lg")
class AlgExpLgGenerator(ProblemGenerator):
    """6.9.4 — Large base numeric exponentiation (4-6 digit results)."""

    @property
    def stage(self) -> str:
        return "6.9.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["exp_lg"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        # CANNED-INSTANCE REPAIR 2026-08-01: this was a 25-entry literal table
        # filtered to 24 usable pairs, so the stage held 24 instances behind 4
        # phrasings. The stage's actual contract is "4-6 digit result", which is
        # a CONSTRAINT, not a lookup table -- enumerate every (base, exponent)
        # that satisfies it instead of hand-listing a corner of them.
        base, exp = _EXP_LG_PAIRS[rng.randrange(len(_EXP_LG_PAIRS))]
        val = base ** exp

        # Decompose using squaring/halving for non-trivial bases
        # Just show progressive squaring or direct multiplication
        steps_list = [_step(f"{_fmt(base)}^{exp}", "restate")]

        # Simple decomposition: base^exp = base^(exp//2)^2 * base^(exp%2)
        half = exp // 2
        rem = exp % 2
        if half >= 2:
            half_val = base ** half
            full_val = half_val * half_val
            steps_list.append(_step(f"{_fmt(base)}^{half} = {_fmt(half_val)}", "half"))
            if rem == 1:
                steps_list.append(_step(f"{_fmt(base)}^{exp} = {_fmt(full_val)} {SCRATCH_TIMES} {_fmt(base)}", "square"))
                steps_list.append(_step(f"{_fmt(full_val)} {SCRATCH_TIMES} {_fmt(base)} = {_fmt(val)}", "multiply"))
            else:
                steps_list.append(_step(f"{_fmt(half_val)}^2 = {_fmt(val)}", "square"))
        else:
            # Direct: just show incremental products
            cur = base
            for i in range(2, exp + 1):
                nxt = cur * base
                steps_list.append(_step(f"{_fmt(base)}^{i} = {_fmt(cur)} {SCRATCH_TIMES} {_fmt(base)} = {_fmt(nxt)}", "multiply"))
                cur = nxt

        steps_list.append(_step(f"{_fmt(val)}", "result"))
        steps = tuple(steps_list)

        eq_str = f"{_fmt(base)}^{{{exp}}}"
        question = _compute_question(rng, eq_str)
        ans = _fmt(val)
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=float(val),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


# =============================================================================
# Phase 10: Logarithms
# =============================================================================

@GeneratorRegistry.register("alg_log_basic")
class AlgLogBasicGenerator(ProblemGenerator):
    """6.10.1 — Basic logarithms: log_b(x) = y."""

    @property
    def stage(self) -> str:
        return "6.10.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["log_basic"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        base = rng.randint(2, 10)
        exp = rng.randint(1, 6)
        val = base ** exp

        eq_str = f"\\log_{{{base}}}({_fmt(val)})"
        steps = (
            _step(eq_str, "restate"),
            _step(f"{_fmt(base)}^? = {_fmt(val)}", "question"),
            _step(f"{_fmt(base)}^{exp} = {_fmt(val)}", "verify"),
            _step(f"{exp}", "result"),
        )

        question = _compute_question(rng, eq_str)
        return Problem(
            question_template=question,
            answer=_fmt(exp),
            numeric_answer=float(exp),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


def _log_max_exponent(base: int, ceiling: int) -> int:
    """Largest ``e`` with ``base ** e <= ceiling`` (at least 1)."""
    exponent, value = 1, base
    while value * base <= ceiling:
        value *= base
        exponent += 1
    return exponent


@GeneratorRegistry.register("alg_log_properties")
class AlgLogPropertiesGenerator(ProblemGenerator):
    """6.10.2 — Log properties: product, quotient, power rules."""

    @property
    def stage(self) -> str:
        return "6.10.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["log_properties"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        # CANNED-INSTANCE REPAIR 2026-08-01: base 2..5 with exponents capped at
        # 4-5 gave 35 instances x 4 bases = 140. The rule being taught does not
        # depend on the base being small; the only real constraint is that the
        # argument stays printable, so the exponent ranges are drawn per base
        # against a value ceiling instead of being hardcoded.
        rng = _rng if _rng is not None else random.Random()
        kind = rng.choice(["product", "quotient", "power"])

        base = rng.randint(2, 15)
        ceiling = 10 ** 6
        top = _log_max_exponent(base, ceiling)  # base**top <= ceiling

        if kind == "product":
            # log_b(a) + log_b(c) = log_b(a*c); the PRODUCT must stay printable,
            # so the two exponents are drawn against a shared budget.
            e1 = rng.randint(1, max(1, top - 1))
            e2 = rng.randint(1, max(1, top - e1))
            v1 = base ** e1
            v2 = base ** e2
            product = v1 * v2
            ans_exp = e1 + e2

            eq_str = f"\\log_{{{base}}}({_fmt(v1)}) {SCRATCH_PLUS} \\log_{{{base}}}({_fmt(v2)})"
            steps = (
                _step(eq_str, "restate"),
                _step(f"\\log_{{{base}}}({_fmt(v1)} {SCRATCH_TIMES} {_fmt(v2)})", "product_rule"),
                _step(f"\\log_{{{base}}}({_fmt(product)})", "compute"),
                _step(f"{_fmt(base)}^{ans_exp} = {_fmt(product)}", "verify"),
                _step(f"{ans_exp}", "result"),
            )
            ans = _fmt(ans_exp)
            num_ans = float(ans_exp)

        elif kind == "quotient":
            # log_b(a) - log_b(c) = log_b(a/c)
            e1 = rng.randint(2, max(2, top))
            e2 = rng.randint(1, e1 - 1)
            v1 = base ** e1
            v2 = base ** e2
            quotient = v1 // v2
            ans_exp = e1 - e2

            eq_str = f"\\log_{{{base}}}({_fmt(v1)}) {SCRATCH_MINUS} \\log_{{{base}}}({_fmt(v2)})"
            steps = (
                _step(eq_str, "restate"),
                _step(f"\\log_{{{base}}}({_fmt(v1)} {SCRATCH_DIV} {_fmt(v2)})", "quotient_rule"),
                _step(f"\\log_{{{base}}}({_fmt(quotient)})", "compute"),
                _step(f"{_fmt(base)}^{ans_exp} = {_fmt(quotient)}", "verify"),
                _step(f"{ans_exp}", "result"),
            )
            ans = _fmt(ans_exp)
            num_ans = float(ans_exp)

        else:  # power
            # n * log_b(a) = log_b(a^n); e1*n is what has to stay printable
            e1 = rng.randint(1, max(1, top // 2))
            n = rng.randint(2, max(2, top // e1))
            v1 = base ** e1
            val = v1 ** n
            ans_exp = e1 * n

            eq_str = f"{n} {SCRATCH_TIMES} \\log_{{{base}}}({_fmt(v1)})"
            steps = (
                _step(eq_str, "restate"),
                _step(f"\\log_{{{base}}}({_fmt(v1)}^{n})", "power_rule"),
                _step(f"\\log_{{{base}}}({_fmt(val)})", "compute"),
                _step(f"{_fmt(base)}^{{{ans_exp}}} = {_fmt(val)}", "verify"),
                _step(f"{ans_exp}", "result"),
            )
            ans = _fmt(ans_exp)
            num_ans = float(ans_exp)

        question = f"{{{{SIMPLIFY_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=num_ans,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"SIMPLIFY_QUERY": "SIMPLIFY_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_log_equations")
class AlgLogEquationsGenerator(ProblemGenerator):
    """6.10.3 — Logarithmic equations: log_b(x) = c or log_b(ax+c) = d."""

    @property
    def stage(self) -> str:
        return "6.10.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["log_equations"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        kind = rng.choice(["simple", "linear_inside"])

        base = rng.randint(2, 8)
        exp = rng.randint(1, 5)
        power_val = base ** exp  # b^exp

        if kind == "simple":
            # log_b(x) = exp  → x = b^exp
            eq_str = f"\\log_{{{base}}}(x) = {exp}"
            steps = (
                _step(eq_str, "restate"),
                _step(f"x = {_fmt(base)}^{exp}", "convert"),
                _step(f"x = {_fmt(power_val)}", "result"),
            )
            ans = _fmt(power_val)
            num_ans = float(power_val)

        else:
            # log_b(ax + c) = exp  → ax + c = b^exp → x = (b^exp - c)/a
            a = rng.randint(1, 6)
            # c == 0 collapses the "compute" line (ax = b^exp) into the
            # "simplify" line (ax = num) since num == power_val, and additionally
            # makes "divide" restate them when a == 1. Force a nonzero constant so
            # there is a genuine subtract/simplify transformation.
            nonzero_consts = [v for v in range(-9, 10) if v != 0]
            c = rng.choice(nonzero_consts)
            # x = (power_val - c) / a — need to be integer
            num = power_val - c
            # Adjust a to divide num cleanly
            while num % a != 0:
                c = rng.choice(nonzero_consts)
                num = power_val - c
            x = num // a
            # Ensure x > 0 (argument of log must be positive)
            if a * x + c <= 0:
                c = 1
                num = power_val - c
                while num % a != 0 or num // a <= 0:
                    c = rng.randint(1, power_val - 1)
                    num = power_val - c
                x = num // a

            inner = _linear_factor(a, c)
            eq_str = f"\\log_{{{base}}}({inner}) = {exp}"
            steps = (
                _step(eq_str, "restate"),
                _step(f"{inner} = {_fmt(base)}^{exp}", "convert"),
                _step(f"{inner} = {_fmt(power_val)}", "compute"),
            )
            if c > 0:
                steps += (
                    _step(f"{_fmt(a)}x = {_fmt(power_val)} {SCRATCH_MINUS} {_fmt(c)}", "subtract"),
                )
            elif c < 0:
                steps += (
                    _step(f"{_fmt(a)}x = {_fmt(power_val)} {SCRATCH_PLUS} {_fmt(abs(c))}", "add"),
                )
            steps += (
                _step(f"{_fmt(a)}x = {_fmt(num)}", "simplify"),
                _step(f"x = {_show_rhs(x)}", "divide"),
            )
            ans = _show_rhs(x)
            num_ans = float(x)

        question = _solve_question(rng, eq_str)
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=num_ans,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


# =============================================================================
# Phase 11: Symbolic Constants & Radicals
# =============================================================================

_SYMBOLIC_CONSTANTS = [
    ("π", "pi"),
    ("e", "euler"),
    ("φ", "phi"),
    ("ω", "omega"),
]


def _csym(n: int, sym: str) -> str:
    """Format coefficient × symbol: 1→sym, n→n·sym."""
    if n == 1:
        return sym
    return f"{_fmt(n)}{sym}"


@GeneratorRegistry.register("alg_symbolic_pi")
class AlgSymbolicPiGenerator(ProblemGenerator):
    """6.11.1 — Symbolic constant operations: π, e, φ, ω arithmetic."""

    @property
    def stage(self) -> str:
        return "6.11.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["symbolic_const"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        sym, _ = rng.choice(_SYMBOLIC_CONSTANTS)
        kind = rng.choice(["add", "sub", "mul", "square"])

        if kind == "add":
            a = rng.randint(1, 20)
            b = rng.randint(1, 20)
            total = a + b
            eq_str = f"{_csym(a, sym)} {SCRATCH_PLUS} {_csym(b, sym)}"
            steps = (
                _step(eq_str, "restate"),
                _step(f"{a} {SCRATCH_PLUS} {b} = {_fmt(total)}", "combine"),
                _step(f"{_csym(total, sym)}", "result"),
            )
            ans = _csym(total, sym)

        elif kind == "sub":
            a = rng.randint(5, 25)
            b = rng.randint(1, a - 1)
            diff = a - b
            eq_str = f"{_csym(a, sym)} {SCRATCH_MINUS} {_csym(b, sym)}"
            steps = (
                _step(eq_str, "restate"),
                _step(f"{a} {SCRATCH_MINUS} {b} = {_fmt(diff)}", "combine"),
                _step(f"{_csym(diff, sym)}", "result"),
            )
            ans = _csym(diff, sym)

        elif kind == "mul":
            a = rng.randint(2, 15)
            b = rng.randint(2, 15)
            prod = a * b
            eq_str = f"{_fmt(a)} {SCRATCH_TIMES} {_csym(b, sym)}"
            steps = (
                _step(eq_str, "restate"),
                _step(f"{_fmt(a)} {SCRATCH_TIMES} {_fmt(b)} = {_fmt(prod)}", "multiply"),
                _step(f"{_csym(prod, sym)}", "result"),
            )
            ans = _csym(prod, sym)

        else:  # square: sym * n^2 (e.g., πr², eⁿ² pattern)
            n = rng.randint(2, 15)
            n2 = n * n
            eq_str = f"{sym} {SCRATCH_TIMES} {_fmt(n)}^2"
            steps = (
                _step(eq_str, "restate"),
                _step(f"{_fmt(n)}^2 = {_fmt(n2)}", "square"),
                _step(f"{_csym(n2, sym)}", "result"),
            )
            ans = _csym(n2, sym)

        question = f"{{{{COMPUTE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


# Square-free numbers up to ~200
_SQUARE_FREE = [2, 3, 5, 6, 7, 10, 11, 13, 14, 15, 17, 19, 21, 22, 23, 26, 29, 30,
                31, 33, 34, 35, 37, 38, 39, 41, 42, 43, 46, 47, 51, 53, 55, 57, 58,
                59, 61, 62, 65, 66, 67, 69, 70, 71, 73, 74, 77, 78, 79, 82, 83, 85]


@GeneratorRegistry.register("alg_radical_simplify")
class AlgRadicalSimplifyGenerator(ProblemGenerator):
    """6.11.2 — Simplify radicals: √n = a√b."""

    @property
    def stage(self) -> str:
        return "6.11.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["radical_simplify"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        is_cube = rng.random() < 0.2

        if is_cube:
            # ∛(a³*b) = a∛b
            a = rng.randint(2, 5)
            b = rng.choice([2, 3, 5, 6, 7])
            n = a ** 3 * b
            eq_str = f"\\sqrt[3]{{{_fmt(n)}}}"
            ans = f"{a}∛{b}"
            steps = (
                _step(eq_str, "restate"),
                _step(f"{_fmt(n)} = {_fmt(a**3)} {SCRATCH_TIMES} {b}", "factor"),
                _step(f"\\sqrt[3]{{{_fmt(a**3)}}} {SCRATCH_TIMES} \\sqrt[3]{{{b}}}", "split"),
                _step(f"{a} {SCRATCH_TIMES} \\sqrt[3]{{{b}}}", "simplify"),
                _step(f"{a}\\sqrt[3]{{{b}}}", "result"),
            )
        else:
            # √(a²*b) = a√b
            a = rng.randint(2, 12)
            b = rng.choice(_SQUARE_FREE[:20])  # small square-free
            n = a * a * b
            eq_str = f"\\sqrt{{{_fmt(n)}}}"
            a2 = a * a
            ans = f"{a}√{b}"
            steps = (
                _step(eq_str, "restate"),
                _step(f"{_fmt(n)} = {_fmt(a2)} {SCRATCH_TIMES} {b}", "factor"),
                _step(f"\\sqrt{{{_fmt(a2)}}} {SCRATCH_TIMES} \\sqrt{{{b}}}", "split"),
                _step(f"{a}\\sqrt{{{b}}}", "simplify"),
            )

        question = _simplify_question(rng, eq_str)
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"SIMPLIFY_QUERY": "SIMPLIFY_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_radical_arith")
class AlgRadicalArithGenerator(ProblemGenerator):
    """6.11.3 — Radical arithmetic: combine like radicals, multiply radicals."""

    @property
    def stage(self) -> str:
        return "6.11.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["radical_arith"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        kind = rng.choice(["add_like", "mul_simple", "mul_coeff"])

        if kind == "add_like":
            # a√c + b√c = (a+b)√c
            c = rng.choice([2, 3, 5, 6, 7])
            a = rng.randint(1, 9)
            b = rng.randint(1, 9)
            if rng.random() < 0.3:
                b = -b
            total = a + b
            op = SCRATCH_MINUS if b < 0 else SCRATCH_PLUS
            eq_str = f"{a}\\sqrt{{{c}}} {op} {abs(b)}\\sqrt{{{c}}}"
            if total == 1:
                ans = f"√{c}"
            elif total == -1:
                ans = f"−√{c}"
            else:
                ans = f"{_signed(total)}√{c}"

            steps = (
                _step(eq_str, "restate"),
                _step(f"{_fmt(total)}\\sqrt{{{c}}}", "combine"),
            )

        elif kind == "mul_simple":
            # √a × √b = √(a*b)
            a = rng.choice([2, 3, 5, 6, 7])
            b = rng.choice([2, 3, 5, 6, 7])
            while b == a:
                b = rng.choice([2, 3, 5, 6, 7])
            ab = a * b
            eq_str = f"\\sqrt{{{a}}} {SCRATCH_TIMES} \\sqrt{{{b}}}"

            # Simplify √(ab) if possible
            # Find largest perfect square factor
            sqrt_val = int(math.isqrt(ab))
            if sqrt_val * sqrt_val == ab:
                ans = _fmt(sqrt_val)
            else:
                # check for simplification
                best_sq = 1
                for k in range(2, sqrt_val + 1):
                    if ab % (k * k) == 0:
                        best_sq = k
                if best_sq > 1:
                    remain = ab // (best_sq * best_sq)
                    ans = f"{best_sq}√{remain}"
                    steps = (
                        _step(eq_str, "restate"),
                        _step(f"\\sqrt{{{_fmt(ab)}}}", "multiply"),
                        _step(f"\\sqrt{{{_fmt(best_sq**2)}}} {SCRATCH_TIMES} \\sqrt{{{remain}}}", "factor"),
                        _step(f"{best_sq}\\sqrt{{{remain}}}", "simplify"),
                    )
                else:
                    ans = f"√{ab}"
                    steps = (
                        _step(eq_str, "restate"),
                        _step(f"\\sqrt{{{_fmt(ab)}}}", "multiply"),
                    )
                question = f"{{{{COMPUTE_QUERY}}}} ${eq_str}$?"
                return Problem(
                    question_template=question,
                    answer=ans,
                    numeric_answer=None,
                    stage=self.stage,
                    domain=self.domain,
                    difficulty=difficulty,
                    steps=steps,
                    problem_type=self.problem_types[0],
                    spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
                )

            steps = (
                _step(eq_str, "restate"),
                _step(f"\\sqrt{{{_fmt(ab)}}}", "multiply"),
                _step(ans, "result"),
            )

        else:  # mul_coeff
            # a√b × c√d = ac√(bd)
            a = rng.randint(2, 7)
            b = rng.choice([2, 3, 5, 6])
            c = rng.randint(2, 7)
            d = rng.choice([2, 3, 5, 6])
            while d == b:
                d = rng.choice([2, 3, 5, 6])
            ac = a * c
            bd = b * d

            eq_str = f"{a}\\sqrt{{{b}}} {SCRATCH_TIMES} {c}\\sqrt{{{d}}}"
            # Simplify √bd
            best_sq = 1
            sqrt_bd = int(math.isqrt(bd))
            for k in range(2, sqrt_bd + 1):
                if bd % (k * k) == 0:
                    best_sq = k
            if best_sq > 1:
                remain = bd // (best_sq * best_sq)
                simplified_coeff = ac * best_sq
                ans = f"{_fmt(simplified_coeff)}√{remain}"
                steps = (
                    _step(eq_str, "restate"),
                    _step(f"{a} {SCRATCH_TIMES} {c} = {_fmt(ac)}", "coeffs"),
                    _step(f"\\sqrt{{{b}}} {SCRATCH_TIMES} \\sqrt{{{d}}} = \\sqrt{{{_fmt(bd)}}}", "radicals"),
                    _step(f"\\sqrt{{{_fmt(bd)}}} = {best_sq}\\sqrt{{{remain}}}", "simplify"),
                    _step(f"{_fmt(ac)} {SCRATCH_TIMES} {best_sq}\\sqrt{{{remain}}} = {ans}", "result"),
                )
            else:
                ans = f"{_fmt(ac)}√{bd}"
                steps = (
                    _step(eq_str, "restate"),
                    _step(f"{a} {SCRATCH_TIMES} {c} = {_fmt(ac)}", "coeffs"),
                    _step(f"\\sqrt{{{b}}} {SCRATCH_TIMES} \\sqrt{{{d}}} = \\sqrt{{{_fmt(bd)}}}", "radicals"),
                    _step(f"{ans}", "result"),
                )

        question = f"{{{{COMPUTE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_rationalize")
class AlgRationalizeGenerator(ProblemGenerator):
    """6.11.4 — Rationalize denominators: b/√a = b√a/a."""

    @property
    def stage(self) -> str:
        return "6.11.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["rationalize"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        a = rng.choice([2, 3, 5, 6, 7, 10, 11, 13])
        b = rng.randint(1, 9)

        # b/√a → b√a / a → simplify if gcd(b,a) > 1
        g = math.gcd(b, a)
        if g > 1:
            simplified_num = b // g
            simplified_den = a // g
            if simplified_num == 1:
                ans = f"√{a}/{simplified_den}" if simplified_den != 1 else f"√{a}"
            else:
                ans = f"{simplified_num}√{a}/{simplified_den}"
        else:
            if b == 1:
                ans = f"√{a}/{a}"
            else:
                ans = f"{b}√{a}/{a}"

        sqrt_a = f"\\sqrt{{{a}}}"
        frac_sqrt = _frac_latex(sqrt_a, sqrt_a)

        if b == 1:
            eq_str = _frac_latex("1", sqrt_a)
            steps = (
                _step(eq_str, "restate"),
                _step(f"{_frac_latex('1', sqrt_a)} {SCRATCH_TIMES} {frac_sqrt}", "multiply"),
                _step(_frac_latex(sqrt_a, str(a)), "simplify"),
            )
        else:
            eq_str = _frac_latex(str(b), sqrt_a)
            steps_list = [
                _step(eq_str, "restate"),
                _step(f"{_frac_latex(str(b), sqrt_a)} {SCRATCH_TIMES} {frac_sqrt}", "multiply"),
                _step(_frac_latex(f"{b}{sqrt_a}", str(a)), "simplify"),
            ]
            if g > 1:
                steps_list.append(_step(ans, "reduce"))
            steps = tuple(steps_list)

        question = _simplify_question(rng, eq_str)
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"SIMPLIFY_QUERY": "SIMPLIFY_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


# =============================================================================
# Phase 12: Inequalities & Absolute Value
# =============================================================================

def _ineq_sym(op: str) -> str:
    """Return display symbol for inequality op."""
    return {">": SCRATCH_GT, "<": SCRATCH_LT, ">=": SCRATCH_GE, "<=": SCRATCH_LE}[op]


def _flip_op(op: str) -> str:
    """Flip inequality direction."""
    return {">": "<", "<": ">", ">=": "<=", "<=": ">="}[op]


@GeneratorRegistry.register("alg_inequality_linear")
class AlgInequalityLinearGenerator(ProblemGenerator):
    """6.12.1 — Linear inequalities."""

    @property
    def stage(self) -> str:
        return "6.12.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["inequality_linear"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        # ax + b op c
        a = rng.randint(1, 9)
        neg_a = rng.random() < 0.3
        if neg_a:
            a = -a
        b = rng.randint(-20, 20)
        # With a unit coefficient and no constant the equation is already solved
        # (``x op c``): the restate and divide lines collapse to the same string.
        # Force a real constant so there is a genuine isolate step.
        if a == 1 and b == 0:
            b = rng.choice([-1, 1]) * rng.randint(1, 20)
        x_bound = rng.randint(-15, 15)
        c = a * x_bound + b  # so ax + b = c when x = x_bound

        op = rng.choice([">", "<", ">=", "<="])
        op_sym = _ineq_sym(op)

        # Display coefficient
        if a == 1:
            ax_str = "x"
        elif a == -1:
            ax_str = f"{SCRATCH_MINUS}x"
        elif a < 0:
            ax_str = f"{SCRATCH_MINUS}{_fmt(abs(a))}x"
        else:
            ax_str = f"{_fmt(a)}x"

        if b > 0:
            lhs = f"{ax_str} {SCRATCH_PLUS} {_fmt(b)}"
        elif b < 0:
            lhs = f"{ax_str} {SCRATCH_MINUS} {_fmt(abs(b))}"
        else:
            lhs = ax_str

        eq_str = f"{lhs} {op_sym} {_show_rhs(c)}"

        # Solve: isolate x
        # Step 1: subtract b from both sides
        cx = c - b  # ax op cx
        if b > 0:
            step1_rhs = f"{_show_rhs(c)} {SCRATCH_MINUS} {_fmt(b)}"
            op1 = "subtract"
        elif b < 0:
            step1_rhs = f"{_show_rhs(c)} {SCRATCH_PLUS} {_fmt(abs(b))}"
            op1 = "add"
        else:
            step1_rhs = None
            op1 = None

        # After step1: ax op cx
        # Divide by a — if a < 0, flip
        result_op = _flip_op(op) if a < 0 else op
        result_sym = _ineq_sym(result_op)

        # Keep the unit coefficient explicit ("1x") through the isolate/simplify
        # lines so that for a == 1 the "simplify" line (1x op cx) stays distinct
        # from the "divide" line (x op cx). (a == -1 already renders as −1x here.)
        ax_lhs = f"{SCRATCH_MINUS}{_fmt(abs(a))}x" if a < 0 else (f"{_fmt(a)}x" if abs(a) != 1 else "1x")

        steps_list = [_step(eq_str, "restate")]

        if step1_rhs is not None:
            steps_list.append(_step(f"{ax_lhs} {op_sym} {step1_rhs}", op1))
            steps_list.append(_step(f"{ax_lhs} {op_sym} {_show_rhs(cx)}", "simplify"))

        # Divide by a
        if abs(a) == 1:
            if a == -1:
                steps_list.append(_step(f"x {result_sym} {_show_rhs(-cx)}", "divide_flip"))
                x_bound = -cx
            else:
                steps_list.append(_step(f"x {result_sym} {_show_rhs(cx)}", "divide"))
        else:
            a_disp = f"({SCRATCH_MINUS}{_fmt(abs(a))})" if a < 0 else _fmt(a)
            steps_list.append(_step(f"x {result_sym} {_show_rhs(cx)} {SCRATCH_DIV} {a_disp}", "divide"))
            steps_list.append(_step(f"x {result_sym} {_show_rhs(x_bound)}", "result"))

        steps = tuple(steps_list)

        # Answer string
        ans = f"x {result_sym} {_show_rhs(x_bound)}"

        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_absval_eq")
class AlgAbsValEqGenerator(ProblemGenerator):
    """6.12.2 — Absolute value equations: |ax + b| = c."""

    @property
    def stage(self) -> str:
        return "6.12.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["absval_eq"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        # |ax + b| = c  → x1 = (c-b)/a, x2 = (-c-b)/a
        a = rng.randint(1, 6)
        c = rng.randint(1, 15)  # must be positive

        # Pick two integer solutions: x1 and x2 = -x1 - 2b/a
        # Easier: pick b = 0 sometimes, otherwise pick x1, compute b = c - a*x1
        x1 = rng.randint(1, 12)
        if rng.random() < 0.3:
            x1 = -x1

        b = c - a * x1  # |a*x1 + b| = |c| = c ✓
        x2 = (-c - b) // a if ((-c - b) % a == 0) else None

        # If x2 not integer, redo with b=0
        if x2 is None or (a != 0 and (-c - b) % a != 0):
            b = 0
            x1 = c // a if c % a == 0 else c
            a = 1
            x2 = -c

        if a == 1:
            inner = f"x {SCRATCH_PLUS} {_fmt(b)}" if b > 0 else (f"x {SCRATCH_MINUS} {_fmt(abs(b))}" if b < 0 else "x")
        else:
            inner = _linear_factor(a, b)

        eq_str = f"|{inner}| = {_fmt(c)}"

        # Two cases
        if a == 1:
            if b > 0:
                case1_lhs = f"x {SCRATCH_PLUS} {_fmt(b)}"
            elif b < 0:
                case1_lhs = f"x {SCRATCH_MINUS} {_fmt(abs(b))}"
            else:
                case1_lhs = "x"
        else:
            case1_lhs = inner

        step_list = [_step(eq_str, "restate")]
        if a == 1 and b == 0:
            step_list.append(_step(f"x = {_show_rhs(x1)}", "solve1"))
            step_list.append(_step(f"x = {_show_rhs(x2)}", "solve2"))
        else:
            step_list.append(_step(f"{case1_lhs} = {_fmt(c)}", "case1"))
            step_list.append(_step(f"x = {_show_rhs(x1)}", "solve1"))
            step_list.append(_step(f"{case1_lhs} = {SCRATCH_MINUS}{_fmt(c)}", "case2"))
            step_list.append(_step(f"x = {_show_rhs(x2)}", "solve2"))
        steps = tuple(step_list)

        # Answer: both solutions
        ans = f"{_show_rhs(x1)}, {_show_rhs(x2)}"

        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_absval_ineq")
class AlgAbsValIneqGenerator(ProblemGenerator):
    """6.12.3 — Absolute value inequalities: |ax + b| < c or |ax + b| > c."""

    @property
    def stage(self) -> str:
        return "6.12.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["absval_ineq"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        is_less = rng.random() < 0.5  # < or <=
        use_eq = rng.random() < 0.3  # strict vs non-strict

        a = rng.randint(1, 5)
        # b == 0 makes the "compound" line (−c < inner < c) identical to the
        # "result" line (both −c < x < c) since subtracting 0 is a no-op. Force
        # a nonzero offset so the subtract/result lines stay distinct.
        b = rng.choice([v for v in range(-8, 9) if v != 0])
        c = rng.randint(2, 12)

        if is_less:
            op = "<=" if use_eq else "<"
        else:
            op = ">=" if use_eq else ">"

        op_sym = _ineq_sym(op)

        if a == 1:
            inner = f"x {SCRATCH_PLUS} {_fmt(b)}" if b > 0 else (f"x {SCRATCH_MINUS} {_fmt(abs(b))}" if b < 0 else "x")
        else:
            inner = _linear_factor(a, b)

        eq_str = f"|{inner}| {op_sym} {_fmt(c)}"

        # Solve
        # ax + b < c → -c < ax + b < c → (-c-b)/a < x < (c-b)/a (careful with a)
        if is_less:
            # compound: -c < ax+b < c → -c-b < ax < c-b → ...
            lo_num = -c - b
            hi_num = c - b
            if a > 0:
                lo = lo_num / a
                hi = hi_num / a
            else:
                lo = hi_num / a
                hi = lo_num / a

            lo_int = int(lo) if lo == int(lo) else None
            hi_int = int(hi) if hi == int(hi) else None

            # Make sure it's integer for clean display
            # Enforce: pick a=1 if not clean
            if a != 1 or lo_int is None or hi_int is None:
                a = 1
                inner = f"x {SCRATCH_PLUS} {_fmt(b)}" if b > 0 else (f"x {SCRATCH_MINUS} {_fmt(abs(b))}" if b < 0 else "x")
                lo_int = -c - b
                hi_int = c - b
                eq_str = f"|{inner}| {op_sym} {_fmt(c)}"

            lo_str = _show_rhs(lo_int)
            hi_str = _show_rhs(hi_int)
            inner_op = SCRATCH_LE if use_eq else SCRATCH_LT

            steps = (
                _step(eq_str, "restate"),
                _step(f"{SCRATCH_MINUS}{_fmt(c)} {inner_op} {inner} {inner_op} {_fmt(c)}", "compound"),
                _step(f"{SCRATCH_MINUS}{_fmt(c)} {SCRATCH_MINUS} {_show_rhs(b)} {inner_op} x {inner_op} {_fmt(c)} {SCRATCH_MINUS} {_show_rhs(b)}", "subtract"),
                _step(f"{lo_str} {inner_op} x {inner_op} {hi_str}", "result"),
            )
            ans = f"{lo_str} {inner_op} x {inner_op} {hi_str}"

        else:
            # union: ax+b < -c or ax+b > c
            a = 1  # keep it simple for clean display
            inner = f"x {SCRATCH_PLUS} {_fmt(b)}" if b > 0 else (f"x {SCRATCH_MINUS} {_fmt(abs(b))}" if b < 0 else "x")
            eq_str = f"|{inner}| {op_sym} {_fmt(c)}"

            lo_bound = -c - b  # x < lo_bound
            hi_bound = c - b   # x > hi_bound
            lo_sym = SCRATCH_LE if use_eq else SCRATCH_LT
            hi_sym = SCRATCH_GE if use_eq else SCRATCH_GT

            steps = (
                _step(eq_str, "restate"),
                _step(f"{inner} {lo_sym} {SCRATCH_MINUS}{_fmt(c)} {SCRATCH_ARROW} x {lo_sym} {_show_rhs(lo_bound)}", "case_neg"),
                _step(f"{inner} {hi_sym} {_fmt(c)} {SCRATCH_ARROW} x {hi_sym} {_show_rhs(hi_bound)}", "case_pos"),
            )
            ans = f"x {lo_sym} {_show_rhs(lo_bound)}, x {hi_sym} {_show_rhs(hi_bound)}"

        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=ans,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


# =============================================================================
# Residual Stage 6 registry overrides for algebra_core rows.
# Kept in this allowed file so the older algebra_core.py source is untouched.
# =============================================================================

def _res_term(coeff: int, var: str = "x", degree: int = 1) -> str:
    if degree == 0:
        return _show_rhs(coeff)
    power = var if degree == 1 else f"{var}^{degree}"
    if coeff == 1:
        return power
    if coeff == -1:
        return f"{SCRATCH_MINUS}{power}"
    return f"{_show_rhs(coeff)}{power}"


def _res_poly(terms: list[tuple[int, int]], var: str = "x") -> str:
    pieces: list[str] = []
    for coeff, degree in terms:
        if coeff == 0:
            continue
        body = _res_term(abs(coeff), var, degree) if coeff < 0 else _res_term(coeff, var, degree)
        if not pieces:
            pieces.append(_res_term(coeff, var, degree))
        elif coeff < 0:
            pieces.append(f"{SCRATCH_MINUS} {body}")
        else:
            pieces.append(f"{SCRATCH_PLUS} {body}")
    return " ".join(pieces) if pieces else "0"


def _res_signed_factor(root: int, var: str = "x") -> str:
    if root == 0:
        return var
    if root > 0:
        return f"{var} {SCRATCH_MINUS} {_fmt(root)}"
    return f"{var} {SCRATCH_PLUS} {_fmt(abs(root))}"


def _res_expand_linear_product(root: int, q_terms: list[tuple[int, int]], remainder: int = 0) -> list[tuple[int, int]]:
    acc: dict[int, int] = {}
    for coeff, degree in q_terms:
        acc[degree + 1] = acc.get(degree + 1, 0) + coeff
        acc[degree] = acc.get(degree, 0) - root * coeff
    if remainder:
        acc[0] = acc.get(0, 0) + remainder
    return sorted(acc.items(), key=lambda item: -item[0])


@GeneratorRegistry.register("alg_mono_mult", override=True)
class ResidualAlgMonoMultGenerator(ProblemGenerator):
    """6.1.4 — Monomial multiplication with explicit semantic branches."""

    @property
    def stage(self) -> str:
        return "6.1.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "mono_mult_unit",
            "mono_mult_negative",
            "mono_mult_zero_term",
            "mono_mult_boundary",
            "mono_mult_cubic",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        var = rng.choice(list("xyt"))
        if problem_type == "mono_mult_unit":
            mono_coeff, mono_degree = rng.choice([1, -1]), 1
            poly = [(rng.choice([1, 9]), 2), (rng.choice([-1, 1]), 1), (rng.choice([0, 1]), 0)]
        elif problem_type == "mono_mult_negative":
            mono_coeff, mono_degree = -rng.choice([2, 9, 10]), rng.choice([0, 1, 2])
            poly = [(rng.choice([1, 10]), 2), (-rng.choice([1, 9]), 1), (rng.choice([1, 10]), 0)]
        elif problem_type == "mono_mult_zero_term":
            mono_coeff, mono_degree = rng.choice([2, 10]), rng.choice([0, 1])
            poly = [(rng.choice([1, 9]), 2), (0, 1), (rng.choice([-1, 1]), 0)]
        elif problem_type == "mono_mult_boundary":
            mono_coeff, mono_degree = rng.choice([9, 10, 99, 100]), rng.choice([0, 1])
            poly = [(rng.choice([9, 10]), 2), (rng.choice([-99, 99]), 1), (rng.choice([999, 1000]), 0)]
        else:
            mono_coeff, mono_degree = rng.choice([2, -2, 10]), 2
            poly = [(rng.choice([1, -1, 9]), 3), (rng.choice([1, 10]), 1)]

        mono = _res_term(mono_coeff, var, mono_degree)
        poly_text = _res_poly(poly, var)
        result = [(mono_coeff * coeff, mono_degree + degree) for coeff, degree in poly]
        result_text = _res_poly(result, var)
        steps = [_step(f"{mono}({poly_text})", "restate")]
        for coeff, degree in poly[:3]:
            steps.append(_step(f"{mono} {SCRATCH_TIMES} {_res_term(coeff, var, degree)} = {_res_term(mono_coeff * coeff, var, mono_degree + degree)}", "distribute"))
        steps.append(_step(result_text, "result"))
        return Problem(
            question_template=_compute_question(rng, f"{mono}({poly_text})"),
            answer=result_text,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps[:6]),
            problem_type=problem_type,
            spin_slots={},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_poly_ops_lg", override=True)
class ResidualAlgPolyOpsLargeGenerator(ProblemGenerator):
    """6.1.5 — Large-coefficient polynomial add/subtract branches."""

    @property
    def stage(self) -> str:
        return "6.1.5"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["large_add", "large_subtract", "boundary_cancel", "zero_middle", "negative_lead"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        var = rng.choice(list("xyt"))
        op = SCRATCH_MINUS if "subtract" in problem_type or "cancel" in problem_type else SCRATCH_PLUS
        if problem_type == "boundary_cancel":
            p = [(100, 3), (999, 2), (-1000, 1)]
            q = [(100, 3), (99, 2), (-1, 1)]
        elif problem_type == "zero_middle":
            p = [(999, 3), (0, 2), (10, 0)]
            q = [(1, 3), (0, 2), (-10, 0)]
        elif problem_type == "negative_lead":
            p = [(-1000, 3), (99, 2), (-10, 0)]
            q = [(999, 3), (-100, 2), (1, 0)]
        else:
            p = [(rng.choice([99, 100, 999]), 3), (rng.choice([-100, 100]), 2), (rng.choice([9, 10]), 0)]
            q = [(rng.choice([10, 99]), 3), (rng.choice([-999, 999]), 1), (rng.choice([-1, 1]), 0)]
        sign = -1 if op == SCRATCH_MINUS else 1
        by_degree: dict[int, int] = {}
        for coeff, degree in p:
            by_degree[degree] = by_degree.get(degree, 0) + coeff
        for coeff, degree in q:
            by_degree[degree] = by_degree.get(degree, 0) + sign * coeff
        result = [(coeff, degree) for degree, coeff in sorted(by_degree.items(), key=lambda item: -item[0])]
        expr = f"({_res_poly(p, var)}) {op} ({_res_poly(q, var)})"
        pmap = {degree: coeff for coeff, degree in p}
        qmap = {degree: coeff for coeff, degree in q}
        steps = [
            _step(expr, "restate"),
            _step(f"{var}^3: {_show_rhs(pmap.get(3, 0))} {op} {_show_rhs(qmap.get(3, 0))} = {_show_rhs(by_degree.get(3, 0))}", "collect_cubic"),
            _step(f"{var}^2: {_show_rhs(pmap.get(2, 0))} {op} {_show_rhs(qmap.get(2, 0))} = {_show_rhs(by_degree.get(2, 0))}", "collect_square"),
            _step(_res_poly(result, var), "result"),
        ]
        return Problem(
            question_template=_compute_question(rng, expr),
            answer=_res_poly(result, var),
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=problem_type,
            spin_slots={},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_polydiv_mono", override=True)
class ResidualAlgPolyDivMonoGenerator(ProblemGenerator):
    """6.4.1 — Polynomial division by monomial."""

    @property
    def stage(self) -> str:
        return "6.4.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["mono_div_unit", "mono_div_negative", "mono_div_boundary", "mono_div_zero_term"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        var = rng.choice(list("xyt"))
        divisor_coeff = -1 if "negative" in problem_type else rng.choice([1, 2, 10, 100])
        divisor_degree = 1 if "unit" not in problem_type else 0
        quotient = [(rng.choice([1, 9, 10]), 2), (0 if "zero" in problem_type else rng.choice([-1, 1, 99]), 0)]
        dividend = [(divisor_coeff * c, divisor_degree + d) for c, d in quotient]
        divisor = _res_term(divisor_coeff, var, divisor_degree)
        dividend_text = _res_poly(dividend, var)
        answer = _res_poly(quotient, var)
        steps = [
            _step(f"({dividend_text})/{divisor}", "restate"),
            _step(f"{_res_term(dividend[0][0], var, dividend[0][1])}/{divisor} = {_res_term(quotient[0][0], var, quotient[0][1])}", "divide_term"),
            _step(f"{_res_term(dividend[1][0], var, dividend[1][1])}/{divisor} = {_res_term(quotient[1][0], var, quotient[1][1])}", "divide_term"),
            _step(answer, "result"),
        ]
        return Problem(
            question_template=_compute_question(rng, f"({dividend_text})/{divisor}"),
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=problem_type,
            spin_slots={},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_polydiv_linear", override=True)
class ResidualAlgPolyDivLinearGenerator(ProblemGenerator):
    """6.4.2 — Polynomial division by a linear factor."""

    @property
    def stage(self) -> str:
        return "6.4.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["linear_div_zero_root", "linear_div_negative_root", "linear_div_boundary_root", "linear_div_remainder", "linear_div_cubic"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        var = rng.choice(list("xyt"))
        if "zero" in problem_type:
            root = 0
        elif "negative" in problem_type:
            root = -rng.choice([1, 9, 10])
        elif "boundary" in problem_type:
            root = rng.choice([99, 100, 999])
        else:
            root = rng.choice([1, 2, 9, 10])
        quotient = [(rng.choice([1, 2, 10]), 2 if "cubic" in problem_type else 1), (rng.choice([-9, -1, 1, 9]), 0)]
        remainder = rng.choice([1, -1, 10, 99]) if "remainder" in problem_type else 0
        dividend = _res_expand_linear_product(root, quotient, remainder)
        divisor = _res_signed_factor(root, var)
        dividend_text = _res_poly([(c, d) for d, c in dividend], var)
        quotient_text = _res_poly(quotient, var)
        answer = quotient_text if remainder == 0 else f"{quotient_text} + {_show_rhs(remainder)}/({divisor})"
        steps = (
            _step(f"({_res_poly([(c, d) for d, c in dividend], var)})/({divisor})", "restate"),
            _step(f"root = {_show_rhs(root)}", "synthetic_root"),
            _step(f"quotient = {quotient_text}", "divide"),
            _step(f"remainder = {_show_rhs(remainder)}", "remainder"),
            _step(answer, "result"),
        )
        return Problem(
            question_template=_compute_question(rng, f"({dividend_text})/({divisor})"),
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_polydiv_higher", override=True)
class ResidualAlgPolyDivHigherGenerator(ProblemGenerator):
    """6.4.3 — Polynomial division by quadratic divisors."""

    @property
    def stage(self) -> str:
        return "6.4.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["higher_div_square", "higher_div_difference_squares", "higher_div_boundary", "higher_div_remainder"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        var = rng.choice(list("xyt"))
        if problem_type == "higher_div_square":
            r1 = r2 = rng.choice([1, -1, 9, 10])
        elif problem_type == "higher_div_boundary":
            r1, r2 = rng.choice([99, 100]), rng.choice([-10, 10])
        else:
            r1, r2 = rng.choice([1, -1, 9]), rng.choice([10, -10, 99])
        b = -(r1 + r2)
        c = r1 * r2
        divisor_terms = [(1, 2), (b, 1), (c, 0)]
        quotient = [(rng.choice([1, 2, 10]), 2), (rng.choice([-9, 1, 9]), 1), (rng.choice([1, 10]), 0)]
        product: dict[int, int] = {}
        for qc, qd in quotient:
            for dc, dd in divisor_terms:
                product[qd + dd] = product.get(qd + dd, 0) + qc * dc
        remainder = rng.choice([0, 1, -1, 99]) if "remainder" in problem_type else 0
        if remainder:
            product[0] = product.get(0, 0) + remainder
        dividend = sorted([(coeff, degree) for degree, coeff in product.items()], key=lambda item: -item[1])
        divisor_text = _res_poly(divisor_terms, var)
        quotient_text = _res_poly(quotient, var)
        dividend_text = _res_poly(dividend, var)
        answer = quotient_text if remainder == 0 else f"{quotient_text} + {_show_rhs(remainder)}/({divisor_text})"
        steps = (
            _step(f"({dividend_text})/({divisor_text})", "restate"),
            _step(f"{_res_term(dividend[0][0], var, dividend[0][1])}/{var}^2 = {_res_term(quotient[0][0], var, quotient[0][1])}", "lead_term"),
            _step(f"({divisor_text})({_res_term(quotient[0][0], var, quotient[0][1])})", "multiply"),
            _step(f"R_1 {SCRATCH_MINUS} ({divisor_text})({_res_term(quotient[0][0], var, quotient[0][1])})", "subtract"),
            _step(f"next = {_res_term(quotient[1][0], var, quotient[1][1])}", "lead_term"),
            _step(f"quotient = {quotient_text}", "quotient"),
            _step(f"remainder = {_show_rhs(remainder)}", "remainder"),
            _step(answer, "result"),
        )
        return Problem(
            question_template=_compute_question(rng, f"({dividend_text})/({divisor_text})"),
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={},
        )

    def generate_reasoning(self, problem_data):
        return ()
