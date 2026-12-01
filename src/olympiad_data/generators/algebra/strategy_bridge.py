"""Stage 7 algebraic strategy bridge generators.

These generators sit after the Algebra 2 bridge. They avoid adding more
mechanical Algebra 2 drills and instead expose compact olympiad-style tactics:
substitution, hidden factor extraction, symmetric rewrites, transformed Vieta
data, bounding by squares, parameter branches, and functional-equation
telescoping.
"""

from __future__ import annotations

import random
from fractions import Fraction
from typing import Iterable, List

from olympiad_data.core.symbol_spin import (
    SCRATCH_ARROW,
    SCRATCH_GE,
    SCRATCH_MINUS,
    SCRATCH_NE,
    SCRATCH_PLUS,
    SCRATCH_TIMES,
)
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.geometry.strategy_common import spin_question
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "solve_equation_variants",
    "symmetric_pair_variants",
    "root_transform_variants",
    "extremum_variants",
    "fixed_sum_product_variants",
    "parameter_case_variants",
    "functional_equation_variants",
    "StrategySubstitutionGenerator",
    "HiddenFactorizationGenerator",
    "SymmetricExpressionGenerator",
    "VietaTransformStrategyGenerator",
    "BoundingInequalityGenerator",
    "ParameterCasesStrategyGenerator",
    "FunctionalEquationGenerator",
]

REAL = "ℝ"
EMPTY = "∅"
DOTS = "⋯"

_BORDERS = [
    -1_000,
    -999,
    -100,
    -99,
    -10,
    -9,
    -1,
    0,
    1,
    9,
    10,
    99,
    100,
    999,
    1_000,
]
_NONZERO_BORDERS = [n for n in _BORDERS if n != 0]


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


def _signed(value: int | Fraction) -> str:
    value = Fraction(value)
    if value < 0:
        return f"{SCRATCH_MINUS} {_fmt_frac(abs(value))}"
    return f"{SCRATCH_PLUS} {_fmt_frac(value)}"


def _signed_compact(value: int | Fraction) -> str:
    value = Fraction(value)
    if value < 0:
        return f"{SCRATCH_MINUS}{_fmt_frac(abs(value))}"
    return f"+{_fmt_frac(value)}"


def _choose_weighted_int(
    rng: random.Random,
    *,
    allow_zero: bool = True,
    small: int = 24,
) -> int:
    pool = list(_BORDERS if allow_zero else _NONZERO_BORDERS)
    if allow_zero:
        pool.extend([0, 0, 0])
    pool.extend(rng.randint(-small, small) for _ in range(8))
    if not allow_zero:
        pool = [n for n in pool if n != 0]
    return rng.choice(pool)


def _choose_root_pair(
    rng: random.Random,
    *,
    allow_zero: bool = True,
    allow_repeated: bool = True,
) -> tuple[int, int]:
    lane = rng.choices(
        ["zero", "repeated", "adjacent_border", "border", "general"],
        weights=[3, 3 if allow_repeated else 0, 3, 4, 8],
        k=1,
    )[0]
    if lane == "zero" and allow_zero:
        a = 0
        b = _choose_weighted_int(rng, allow_zero=False)
    elif lane == "repeated" and allow_repeated:
        a = b = _choose_weighted_int(rng, allow_zero=allow_zero)
    elif lane == "adjacent_border":
        a = rng.choice([-1_000, -100, -10, -1, 0, 9, 10, 99, 100, 999])
        b = a + rng.choice([-1, 1])
    elif lane == "border":
        sample_pool = _BORDERS if allow_zero else _NONZERO_BORDERS
        a, b = rng.sample(sample_pool, 2)
    else:
        a = rng.randint(-18, 18)
        b = rng.randint(-18, 18)

    if not allow_zero:
        while a == 0:
            a = _choose_weighted_int(rng, allow_zero=False)
        while b == 0:
            b = _choose_weighted_int(rng, allow_zero=False)

    if not allow_repeated:
        while a == b:
            b = _choose_weighted_int(rng, allow_zero=allow_zero)
            if not allow_zero and b == 0:
                b = _choose_weighted_int(rng, allow_zero=False)
    return tuple(sorted((a, b)))


def _resolve_problem_type(
    rng: random.Random,
    requested: str | None,
    options: list[str],
) -> str:
    if requested is not None:
        if requested not in options:
            raise ValueError(f"Unknown problem_type {requested!r}; expected one of {options!r}")
        return requested
    return rng.choice(options)


def _join_values(values: Iterable[int | Fraction]) -> str:
    return ", ".join(_fmt_frac(Fraction(value)) for value in values)


def _linear_root_expr(var: str, root: int, *, parens: bool = False) -> str:
    if root == 0:
        expr = var
    elif root > 0:
        expr = f"{var} {SCRATCH_MINUS} {_fmt_int(root)}"
    else:
        expr = f"{var} {SCRATCH_PLUS} {_fmt_int(abs(root))}"
    return f"({expr})" if parens else expr


def _shift_expr(var: str, shift: int, *, parens: bool = False) -> str:
    if shift == 0:
        expr = var
    elif shift > 0:
        expr = f"{var} {SCRATCH_PLUS} {_fmt_int(shift)}"
    else:
        expr = f"{var} {SCRATCH_MINUS} {_fmt_int(abs(shift))}"
    return f"({expr})" if parens else expr


def _factor(var: str, root: int) -> str:
    return _linear_root_expr(var, root, parens=True)


def _linear_expr(coeff: Fraction | int, var: str, const: Fraction | int = 0) -> str:
    coeff = Fraction(coeff)
    const = Fraction(const)
    if coeff == 0:
        expr = "0"
    else:
        expr = _coeff_var(coeff, var)
    if const != 0:
        expr += f" {_signed(const)}"
    return expr


def _coeff_var(coeff: Fraction | int, var: str) -> str:
    coeff = Fraction(coeff)
    if coeff == 1:
        return var
    if coeff == -1:
        return f"{SCRATCH_MINUS}{var}"
    return f"{_fmt_frac(coeff)}{var}"


def _quadratic_expr(var: str, linear: int | Fraction, const: int | Fraction) -> str:
    expr = f"{var}²"
    linear = Fraction(linear)
    const = Fraction(const)
    if linear != 0:
        if linear > 0:
            expr += f" {SCRATCH_PLUS} {_coeff_var(linear, var)}"
        else:
            expr += f" {SCRATCH_MINUS} {_coeff_var(abs(linear), var)}"
    if const != 0:
        expr += f" {_signed(const)}"
    return expr


def _substituted_quadratic_expr(inner: str, linear: int, const: int) -> str:
    if inner == "x":
        expr = "x²"
        linear_term = "x"
    else:
        expr = f"({inner})²"
        linear_term = f"({inner})"
    if linear != 0:
        if linear > 0:
            coeff = linear_term if linear == 1 else f"{_fmt_int(linear)}{linear_term}"
            expr += f" {SCRATCH_PLUS} {coeff}"
        else:
            coeff = linear_term if linear == -1 else f"{_fmt_int(abs(linear))}{linear_term}"
            expr += f" {SCRATCH_MINUS} {coeff}"
    if const != 0:
        expr += f" {_signed(const)}"
    return expr


def _expanded_square_expr(var: str, shift: int, const: int) -> str:
    return _quadratic_expr(var, 2 * shift, shift * shift + const)


def _format_monic_from_sum_product(var: str, root_sum: Fraction, product: Fraction) -> str:
    return f"{_quadratic_expr(var, -root_sum, product)} = 0"


def _format_rhs(scale: int, factor: str, delta: int) -> str:
    parts: list[str] = []
    if scale != 0:
        coeff = "" if scale == 1 else f"{_fmt_int(scale)}"
        parts.append(f"{coeff}({factor})")
    if delta != 0:
        if parts:
            parts.append(_signed(delta))
        else:
            parts.append(_fmt_int(delta))
    return " ".join(parts) if parts else "0"


def _subtract_scaled_factor(scale: int, factor: str) -> str:
    if scale == 0:
        return ""
    if scale > 0:
        return f" {SCRATCH_MINUS} {_fmt_int(scale)}{factor}"
    return f" {SCRATCH_PLUS} {_fmt_int(abs(scale))}{factor}"


# ---------------------------------------------------------------------------
# Question-surface variants (repair for D-7)
#
# Band 7 shipped ONE or TWO sentence skeletons per stage -- the thinnest
# question-language diversity in the curriculum -- even though its math varied
# fine (37-40 distinct questions per 40 draws). That is backwards under the
# project's own split: question language is where parsing robustness belongs,
# the trace DSL is what stays canonical. These builders widen the SURFACE only.
#
# Invariants every builder must preserve, in order of importance:
#
#   1. NO TRACE CHANGES. Nothing here reaches a ReasoningStep.
#   2. EVERY VARIANT OF AN INSTANCE CARRIES THE SAME DATA. A rephrasing that
#      quietly drops a given would make the answer non-unique -- worse than the
#      defect being fixed. `test_band7_question_diversity` asserts the numeral
#      multiset is identical across a builder's variants.
#   3. The variants are built from already-interpolated strings and selected by
#      a single `spin_question` draw made LAST in `generate()`, so the numbers
#      in a problem are bit-identical no matter which phrasing wins.
#
# Slot-position rules, observed by rendering the banks rather than assuming
# (this repo has a documented history of banks that are ungrammatical in the
# slot they were spliced into):
#
#   * A variant that splices a bank containing an INTERROGATIVE entry ends in
#     "?" -- SOLVE_QUERY carries "What value satisfies" and FIND_QUERY carries
#     "What is". Terminating those with "." is what produced the reported
#     "capitalised FIND_QUERY mid-clause" family of defects.
#     `{{SOLVE_QUERY}} $eq$?` is also the existing house call site
#     (algebra_advanced.py, absolute_value.py).
#   * `{{FIND_QUERY}}` is always followed by a SINGULAR noun phrase: "What is
#     the real solution set of ..." renders, "What is all real $x$ ..." does
#     not.
#   * UPDATED 2026-08-01 (D-19). The two rules below used to read "SOLVE_QUERY
#     carries ...'What makes'/'For what value does'" and "COMPUTE_QUERY is
#     deliberately NOT used anywhere in band 7". Both were consequences of a
#     bank defect, not of band 7: those three entries need a complement the
#     call site never supplied. The banks are now split, so the
#     complement-taking phrasings are reachable HERE by splicing the pair --
#     `{{SOLVE_HOLDS_QUERY}} $eq$ {{SOLVE_HOLDS_COMPLEMENT}}?` -- and
#     COMPUTE_QUERY is now usable, both of which this file does below. Use
#     `language/query_templates.py` rather than writing the marker pairs out.
# ---------------------------------------------------------------------------


def solve_equation_variants(equation: str) -> tuple[str, ...]:
    """Phrasings of "solve <equation> over the reals"."""
    return (
        f"{{{{SOLVE_QUERY}}}} ${equation}$?",
        f"{{{{FIND_QUERY}}}} the set of real $x$ with ${equation}$?",
        f"{{{{GIVEN_IF}}}} ${equation}$, list every real $x$.",
        f"{{{{FIND_QUERY}}}} the real solution set of ${equation}$?",
        f"Real $x$ satisfies ${equation}$. {{{{FIND_QUERY}}}} the complete solution set?",
        # "Over the reals," LEADS here on purpose. Written as a trailing phrase
        # -- "{{SOLVE_QUERY}} $eq$ over the reals?" -- the slot's interrogative
        # entries compound into nonsense ("What value satisfies
        # $(x − 3)(x + 5) = 0$ over the reals?"). Leading, the slot lands in the
        # same object position as variant 0, which is the established call site.
        f"Over the reals, {{{{SOLVE_QUERY}}}} ${equation}$?",
        # D-19: the two complement-taking solve banks. Before the split these
        # phrasings existed inside SOLVE_QUERY and rendered without their
        # complement ("For what value does $(x − 3)(x + 5) = 0$?"), which is
        # why the band-7 repair routed around them.
        f"{{{{SOLVE_MAKES_QUERY}}}} ${equation}$ {{{{SOLVE_MAKES_COMPLEMENT}}}} over the reals?",
        f"{{{{SOLVE_HOLDS_QUERY}}}} ${equation}$ {{{{SOLVE_HOLDS_COMPLEMENT}}}} for a real $x$?",
    )


def symmetric_pair_variants(sum_text: str, product_text: str, target: str) -> tuple[str, ...]:
    """Phrasings of "given the sum and product of $x,y$, evaluate <target>"."""
    return (
        f"{{{{GIVEN_IF}}}} $x + y = {sum_text}$ and $xy = {product_text}$, "
        f"{{{{FIND_QUERY}}}} the value of ${target}$?",
        f"{{{{GIVEN_IF}}}} $xy = {product_text}$ and $x + y = {sum_text}$, "
        f"{{{{FIND_QUERY}}}} the value of ${target}$?",
        f"Real numbers $x,y$ satisfy $x + y = {sum_text}$ and $xy = {product_text}$. "
        f"{{{{FIND_QUERY}}}} the value of ${target}$?",
        f"The pair $x,y$ has sum ${sum_text}$ and product ${product_text}$. "
        f"{{{{FIND_QUERY}}}} the value of ${target}$?",
        f"{{{{GIVEN_IF}}}} the sum of $x$ and $y$ is ${sum_text}$ while their product is "
        f"${product_text}$, {{{{FIND_QUERY}}}} the value of ${target}$?",
        f"{{{{FIND_QUERY}}}} the value of ${target}$ when $x + y = {sum_text}$ "
        f"and $xy = {product_text}$?",
        # D-19: band 7 previously declined COMPUTE_QUERY entirely because its
        # "What does" entry had no grammatical position. "What does" now lives
        # in COMPUTE_EQUALS_QUERY with its own complement, so both halves are
        # usable here and the evaluate-lane gains its natural register.
        f"{{{{GIVEN_IF}}}} $x + y = {sum_text}$ and $xy = {product_text}$, "
        f"{{{{COMPUTE_QUERY}}}} ${target}$?",
        f"{{{{GIVEN_IF}}}} $x + y = {sum_text}$ and $xy = {product_text}$, "
        f"{{{{COMPUTE_EQUALS_QUERY}}}} ${target}$ {{{{COMPUTE_EQUALS_COMPLEMENT}}}}?",
    )


def root_transform_variants(
    source: str,
    first_image: str,
    second_image: str,
    *,
    qualifier: str = "",
) -> tuple[str, ...]:
    """Phrasings of "from the roots of <source>, build the monic image equation".

    ``qualifier`` is spliced before the word "roots" (the inverse-roots lane
    needs "nonzero"); it is a genuine given, so it appears in every variant.
    """
    qual = f"{qualifier} " if qualifier else ""
    return (
        f"Let $α,β$ be {qual}roots of ${source}$. {{{{FIND_QUERY}}}} the monic equation "
        f"with roots ${first_image}$ and ${second_image}$?",
        f"{{{{GIVEN_IF}}}} $α$ and $β$ are the {qual}roots of ${source}$, {{{{FIND_QUERY}}}} "
        f"the monic equation whose roots are ${first_image}$ and ${second_image}$?",
        f"The {qual}roots of ${source}$ are $α$ and $β$. {{{{FIND_QUERY}}}} the monic "
        f"quadratic with roots ${first_image}$ and ${second_image}$?",
        f"{{{{FIND_QUERY}}}} the monic equation whose roots are ${first_image}$ and "
        f"${second_image}$, where $α,β$ are the {qual}roots of ${source}$?",
        f"Suppose ${source}$ has {qual}roots $α,β$. {{{{FIND_QUERY}}}} the monic equation "
        f"with roots ${first_image}$ and ${second_image}$?",
    )


def extremum_variants(expression: str, *, maximize: bool) -> tuple[str, ...]:
    """Phrasings of "bound <expression> over the reals and report the extremum"."""
    word = "maximum" if maximize else "minimum"
    superlative = "largest" if maximize else "smallest"
    return (
        f"{{{{FIND_QUERY}}}} the {word} of ${expression}$?",
        f"{{{{FIND_QUERY}}}} the {word} value of ${expression}$ over real $x$?",
        f"Over all real $x$, {{{{FIND_QUERY}}}} the {word} of ${expression}$?",
        f"{{{{FIND_QUERY}}}} the {superlative} value attained by ${expression}$ for real $x$?",
        f"For real $x$, {{{{FIND_QUERY}}}} the {superlative} value of ${expression}$?",
    )


def fixed_sum_product_variants(total: str) -> tuple[str, ...]:
    """Phrasings of "maximize $xy$ subject to a fixed real sum"."""
    return (
        f"For real $x,y$ with $x + y = {total}$, {{{{FIND_QUERY}}}} the maximum of $xy$?",
        f"{{{{GIVEN_IF}}}} $x + y = {total}$ for real $x,y$, {{{{FIND_QUERY}}}} the largest "
        "possible value of $xy$?",
        f"Real numbers $x,y$ have sum ${total}$. {{{{FIND_QUERY}}}} the maximum of $xy$?",
        f"{{{{FIND_QUERY}}}} the greatest value of $xy$ subject to $x + y = {total}$ "
        "with $x,y$ real?",
        f"{{{{FIND_QUERY}}}} the maximum of $xy$ when $x,y$ are real and $x + y = {total}$?",
    )


def parameter_case_variants(equation: str) -> tuple[str, ...]:
    """Phrasings of "solve <equation> in $x$, case-splitting on the parameter $m$".

    SOLVE_QUERY is unusable in this slot -- not for the reason recorded before
    D-19 (2026-08-01). The old note blamed "For what value does $(m − 3)x = 5$
    in $x$ ...?", i.e. a bank entry that has since moved to SOLVE_HOLDS_QUERY.
    The real reason is that the answer here is a CASE SPLIT on the parameter,
    not a value, so every "for what value" framing misstates the goal. FIND_QUERY
    plus an explicit "solution set / in every case" noun phrase is correct.
    """
    return (
        f"{{{{FIND_QUERY}}}} the solution in $x$ of ${equation}$ for every real parameter $m$?",
        f"Treating $m$ as a real parameter, {{{{FIND_QUERY}}}} the solution in $x$ "
        f"of ${equation}$?",
        f"{{{{GIVEN_IF}}}} $m$ is a real parameter, {{{{FIND_QUERY}}}} the solution in $x$ "
        f"of ${equation}$?",
        f"{{{{FIND_QUERY}}}} the solution set in $x$ of ${equation}$, split by the real "
        "parameter $m$?",
        f"The real parameter $m$ is unknown. {{{{FIND_QUERY}}}} the solution in $x$ "
        f"of ${equation}$ in every case?",
        f"Solve ${equation}$ for $x$, distinguishing the cases in the real parameter $m$.",
    )


def functional_equation_variants(
    givens: str,
    argument: str,
    *,
    quantified: str = "n",
) -> tuple[str, ...]:
    """Phrasings of "given a recurrence on ℤ≥0, evaluate $f(<argument>)$".

    ``givens`` is a clause listing every seed value and the recurrence, e.g.
    ``"$f(0)=3$ and $f(n+1)-f(n)=2n+5$"``. It is spliced whole into every
    variant so no lane can lose a seed value to a rephrasing.

    ``quantified`` names the variable(s) the recurrence ranges over. The Cauchy
    lane quantifies ``x,y`` rather than ``n``; announcing "for nonnegative
    integers $n$" in front of a clause where no ``n`` appears is exactly the
    kind of ungrounded boilerplate this repair exists to remove.
    """
    return (
        f"For nonnegative integers ${quantified}$, {givens}. "
        f"{{{{FIND_QUERY}}}} $f({argument})$?",
        f"A function $f$ on the nonnegative integers has {givens}. {{{{FIND_QUERY}}}} "
        f"the value of $f({argument})$?",
        f"{{{{GIVEN_IF}}}} {givens} for nonnegative integers ${quantified}$, "
        f"{{{{FIND_QUERY}}}} $f({argument})$?",
        f"{{{{FIND_QUERY}}}} $f({argument})$ for the function $f$ on $ℤ_{{≥0}}$ "
        f"with {givens}?",
        f"Let $f$ on $ℤ_{{≥0}}$ satisfy {givens}. {{{{FIND_QUERY}}}} $f({argument})$?",
        f"On the nonnegative integers, {givens}. {{{{FIND_QUERY}}}} the value "
        f"of $f({argument})$?",
    )


class _StrategyBridgeBase(ProblemGenerator):
    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("strategy_substitution_7_1")
class StrategySubstitutionGenerator(_StrategyBridgeBase):
    """7.1 - Choose a substitution before factoring."""

    @property
    def stage(self) -> str:
        return "7.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "strategy_substitution_7_1",
            "strategy_substitution_affine_7_1",
            "strategy_substitution_square_inner_7_1",
            "strategy_substitution_square_reject_7_1",
        ]

    def generate(self, problem_type=None, difficulty=1.0, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        selected_type = _resolve_problem_type(rng, problem_type, self.problem_types)

        if selected_type == "strategy_substitution_affine_7_1":
            coeff = rng.choice([-5, -3, -2, 2, 3, 5, 10])
            offset = _choose_weighted_int(rng, small=18)
            r1, r2 = _choose_root_pair(rng, allow_zero=True, allow_repeated=True)
            p = -(r1 + r2)
            q = r1 * r2
            inner = _linear_expr(coeff, "x", offset)
            expr = _substituted_quadratic_expr(inner, p, q)
            x_roots = sorted({Fraction(root - offset, coeff) for root in (r1, r2)})

            if r1 == r2:
                factor_line = f"{_factor('u', r1)}² = 0"
                u_values = _fmt_int(r1)
            else:
                factor_line = f"{_factor('u', r1)}{_factor('u', r2)} = 0"
                u_values = _join_values([r1, r2])

            steps = (
                _step(f"u = {inner}", "affine_substitute"),
                _step(f"{_quadratic_expr('u', p, q)} = 0", "rewrite"),
                _step(factor_line, "factor"),
                _step(f"u = {u_values}", "roots"),
                _step(f"{inner} = {u_values}", "back_substitute"),
                _step(f"x = {_join_values(x_roots)}", "solve_linear"),
            )
            answer = f"x = {_join_values(x_roots)}"
            return Problem(
                question_template=spin_question(rng, *solve_equation_variants(f"{expr} = 0")),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        if selected_type == "strategy_substitution_square_inner_7_1":
            shift = _choose_weighted_int(rng, small=20)
            square_roots = rng.sample([0, 1, 4, 9, 16, 100, 10_000], 2)
            r1, r2 = sorted(square_roots)
            p = -(r1 + r2)
            q = r1 * r2
            inner = f"{_shift_expr('x', shift, parens=True)}²" if shift != 0 else "x²"
            expr = _substituted_quadratic_expr(inner, p, q)
            x_values: set[Fraction] = set()
            for value in (r1, r2):
                root = int(value**0.5)
                x_values.add(Fraction(-shift + root))
                x_values.add(Fraction(-shift - root))
            x_roots = sorted(x_values)

            steps = (
                _step(f"u = {inner}", "square_substitute"),
                _step(f"{_quadratic_expr('u', p, q)} = 0", "rewrite"),
                _step(f"{_factor('u', r1)}{_factor('u', r2)} = 0", "factor"),
                _step(f"u = {_join_values([r1, r2])}", "roots"),
                _step(f"u {SCRATCH_GE} 0", "domain"),
                _step(f"x = {_join_values(x_roots)}", "square_roots"),
            )
            answer = f"x = {_join_values(x_roots)}"
            return Problem(
                question_template=spin_question(rng, *solve_equation_variants(f"{expr} = 0")),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        if selected_type == "strategy_substitution_square_reject_7_1":
            shift = _choose_weighted_int(rng, small=20)
            positive_root = rng.choice([0, 1, 4, 9, 16, 100, 10_000])
            negative_root = -abs(_choose_weighted_int(rng, allow_zero=False, small=20))
            r1, r2 = sorted((negative_root, positive_root))
            p = -(r1 + r2)
            q = r1 * r2
            inner = f"{_shift_expr('x', shift, parens=True)}²" if shift != 0 else "x²"
            expr = _substituted_quadratic_expr(inner, p, q)
            root = int(positive_root**0.5)
            x_roots = sorted({Fraction(-shift + root), Fraction(-shift - root)})
            steps = (
                _step(f"u = {inner}", "square_substitute"),
                _step(f"{_quadratic_expr('u', p, q)} = 0", "rewrite"),
                _step(f"{_factor('u', r1)}{_factor('u', r2)} = 0", "factor"),
                _step(f"u = {_join_values([r1, r2])}", "roots"),
                _step(f"u {SCRATCH_GE} 0, u {SCRATCH_NE} {_fmt_int(negative_root)}", "domain"),
                _step(f"x = {_join_values(x_roots)}", "square_roots"),
            )
            answer = f"x = {_join_values(x_roots)}"
            return Problem(
                question_template=spin_question(rng, *solve_equation_variants(f"{expr} = 0")),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        # A zero shift makes the substitution trivial (u = x): the `substitute`
        # line "u = x" and the `back_substitute` line "u = x" would be identical,
        # and the substitution teaches nothing. Force a real shift.
        shift = _choose_weighted_int(rng, allow_zero=False)
        r1, r2 = _choose_root_pair(rng, allow_zero=True, allow_repeated=True)
        p = -(r1 + r2)
        q = r1 * r2
        inner = _shift_expr("x", shift)
        expr = _substituted_quadratic_expr(inner, p, q)
        x_roots = sorted({r1 - shift, r2 - shift})

        if r1 == r2:
            factor_line = f"{_factor('u', r1)}² = 0"
            u_values = _fmt_int(r1)
        else:
            factor_line = f"{_factor('u', r1)}{_factor('u', r2)} = 0"
            u_values = _join_values([r1, r2])

        back_substitute = f"{inner} = {u_values}"
        steps = (
            _step(f"u = {inner}", "substitute"),
            _step(f"{_quadratic_expr('u', p, q)} = 0", "rewrite"),
            _step(factor_line, "factor"),
            _step(f"u = {u_values}", "roots"),
            _step(back_substitute, "back_substitute"),
            _step(f"x = {_join_values(x_roots)}", "solve"),
        )

        answer = f"x = {_join_values(x_roots)}"
        return Problem(
            question_template=spin_question(rng, *solve_equation_variants(f"{expr} = 0")),
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=selected_type,
            difficulty=1.0,
            spin_slots={},
            symbolic_answer=answer,
        )


@GeneratorRegistry.register("hidden_factorization_7_2")
class HiddenFactorizationGenerator(_StrategyBridgeBase):
    """7.2 - Reveal a hidden common factor."""

    @property
    def stage(self) -> str:
        return "7.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "hidden_factorization_7_2",
            "hidden_factorization_grouping_7_2",
            "hidden_factorization_difference_squares_7_2",
            "hidden_factorization_domain_cancel_7_2",
        ]

    def generate(self, problem_type=None, difficulty=1.0, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        selected_type = _resolve_problem_type(rng, problem_type, self.problem_types)

        if selected_type == "hidden_factorization_grouping_7_2":
            common_root = _choose_weighted_int(rng, small=18)
            b = _choose_weighted_int(rng, small=18)
            c = _choose_weighted_int(rng, small=18)
            while c == b:
                c = _choose_weighted_int(rng, small=18)
            common = _factor("x", common_root)
            first = _factor("x", b)
            second = _factor("x", c)
            combined = _linear_expr(2, "x", -(b + c))
            second_root = Fraction(b + c, 2)
            roots = sorted({Fraction(common_root), second_root})
            steps = (
                _step(f"{common}{first} {SCRATCH_PLUS} {common}{second} = 0", "group"),
                _step(f"{common}({first} {SCRATCH_PLUS} {second}) = 0", "common_factor"),
                _step(f"{common}({combined}) = 0", "combine_linear"),
                _step(f"x = {_join_values(roots)}", "roots"),
            )
            answer = f"x = {_join_values(roots)}"
            return Problem(
                question_template=spin_question(
                    rng,
                    *solve_equation_variants(
                        f"{common}{first} {SCRATCH_PLUS} {common}{second} = 0"
                    ),
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        if selected_type == "hidden_factorization_difference_squares_7_2":
            center = _choose_weighted_int(rng, small=30)
            radius = abs(_choose_weighted_int(rng, allow_zero=False, small=30))
            left = _shift_expr("x", -center, parens=True)
            roots = sorted({center - radius, center + radius})
            steps = (
                _step(f"{left}² = {_fmt_int(radius * radius)}", "given"),
                _step(f"{left}² {_signed(-(radius * radius))} = 0", "zero_form"),
                _step(f"({left} {_signed(-radius)})({left} {_signed(radius)}) = 0", "difference_squares"),
                _step(f"x = {_join_values(roots)}", "roots"),
            )
            answer = f"x = {_join_values(roots)}"
            return Problem(
                question_template=spin_question(
                    rng, *solve_equation_variants(f"{left}² = {_fmt_int(radius * radius)}")
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        if selected_type == "hidden_factorization_domain_cancel_7_2":
            forbidden = _choose_weighted_int(rng, small=20)
            root = _choose_weighted_int(rng, small=20)
            while root == forbidden:
                root = _choose_weighted_int(rng, small=20)
            top = f"{_factor('x', forbidden)}{_factor('x', root)}"
            bottom = _factor("x", forbidden)
            steps = (
                _step(f"x {SCRATCH_NE} {_fmt_int(forbidden)}", "domain"),
                _step(f"{top}/{bottom} = 0", "given"),
                _step(f"{_factor('x', root)} = 0", "cancel_nonzero"),
                _step(f"x = {_fmt_int(root)}", "roots"),
            )
            answer = f"x = {_fmt_int(root)}"
            return Problem(
                question_template=spin_question(
                    rng, *solve_equation_variants(f"{top}/{bottom} = 0")
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        root = _choose_weighted_int(rng)
        other_shift = _choose_weighted_int(rng, small=16)
        target = _choose_weighted_int(rng, small=16)
        common = _factor("x", root)
        other_inner = _shift_expr("x", other_shift)
        other = f"({other_inner})"
        hidden_root = target - other_shift
        rhs = "0" if target == 0 else f"{_fmt_int(target)}{common}"
        inner_after_subtraction = other_inner if target == 0 else f"{other_inner} {_signed(-target)}"
        roots = sorted({root, hidden_root})

        if target == 0:
            steps = (
                _step(f"{common}{other} = 0", "zero_product"),
                _step(f"{common}=0 ∨ {other}=0", "split"),
                _step(f"x = {_fmt_int(root)} ∨ x = {_fmt_int(hidden_root)}", "solve_factors"),
                _step(f"x = {_join_values(roots)}", "roots"),
            )
        else:
            steps = (
                _step(f"{common}{other}{_subtract_scaled_factor(target, common)} = 0", "zero_form"),
                _step(f"{common}({inner_after_subtraction}) = 0", "common_factor"),
                _step(f"{common}=0 ∨ {_factor('x', hidden_root)}=0", "split"),
                _step(f"x = {_join_values(roots)}", "roots"),
            )

        answer = f"x = {_join_values(roots)}"
        return Problem(
            question_template=spin_question(
                rng, *solve_equation_variants(f"{common}{other} = {rhs}")
            ),
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=selected_type,
            difficulty=1.0,
            spin_slots={},
            symbolic_answer=answer,
        )


@GeneratorRegistry.register("symmetric_expression_7_3")
class SymmetricExpressionGenerator(_StrategyBridgeBase):
    """7.3 - Rewrite symmetric expressions using sum and product."""

    @property
    def stage(self) -> str:
        return "7.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["symmetric_expression_7_3"]

    def generate(self, problem_type=None, difficulty=1.0, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        x, y = _choose_root_pair(rng, allow_zero=True, allow_repeated=True)
        s = x + y
        p = x * y
        mode = rng.choice(["square_sum", "cube_sum", "difference_square"])

        if mode == "square_sum":
            target = "x² + y²"
            answer_value = s * s - 2 * p
            steps = (
                _step(f"s = x + y = {_fmt_int(s)}, p = xy = {_fmt_int(p)}", "data"),
                _step("x² + y² = s² − 2p", "identity"),
                _step(
                    f"x² + y² = ({_fmt_int(s)})² − 2({_fmt_int(p)}) = {_fmt_int(answer_value)}",
                    "compute",
                ),
            )
        elif mode == "cube_sum":
            target = "x³ + y³"
            answer_value = s * s * s - 3 * p * s
            steps = (
                _step(f"s = x + y = {_fmt_int(s)}, p = xy = {_fmt_int(p)}", "data"),
                _step("x³ + y³ = s³ − 3ps", "identity"),
                _step(
                    f"x³ + y³ = ({_fmt_int(s)})³ − 3({_fmt_int(p)})({_fmt_int(s)}) = {_fmt_int(answer_value)}",
                    "compute",
                ),
            )
        else:
            target = "(x − y)²"
            answer_value = s * s - 4 * p
            steps = (
                _step(f"s = x + y = {_fmt_int(s)}, p = xy = {_fmt_int(p)}", "data"),
                _step("(x − y)² = s² − 4p", "identity"),
                _step(
                    f"(x − y)² = ({_fmt_int(s)})² − 4({_fmt_int(p)}) = {_fmt_int(answer_value)}",
                    "compute",
                ),
            )

        answer = _fmt_int(answer_value)
        return Problem(
            question_template=spin_question(
                rng, *symmetric_pair_variants(_fmt_int(s), _fmt_int(p), target)
            ),
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=self.problem_types[0],
            difficulty=1.0,
            spin_slots={},
            numeric_answer=float(answer_value),
            symbolic_answer=answer,
        )


@GeneratorRegistry.register("vieta_transform_7_4")
class VietaTransformStrategyGenerator(_StrategyBridgeBase):
    """7.4 - Transform roots by a reciprocal shift using Vieta data."""

    @property
    def stage(self) -> str:
        return "7.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "vieta_transform_7_4",
            "vieta_transform_affine_image_7_4",
            "vieta_transform_square_image_7_4",
            "vieta_transform_inverse_roots_7_4",
        ]

    def generate(self, problem_type=None, difficulty=1.0, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        selected_type = _resolve_problem_type(rng, problem_type, self.problem_types)

        if selected_type == "vieta_transform_affine_image_7_4":
            r1, r2 = _choose_root_pair(rng, allow_zero=True, allow_repeated=True)
            scale = rng.choice([-5, -3, -2, 2, 3, 5, 10])
            offset = _choose_weighted_int(rng, small=16)
            s = r1 + r2
            p = r1 * r2
            new_sum = scale * s + 2 * offset
            new_product = scale * scale * p + scale * offset * s + offset * offset
            source = _format_monic_from_sum_product("x", Fraction(s), Fraction(p))
            answer = _format_monic_from_sum_product("z", Fraction(new_sum), Fraction(new_product))
            transform = _linear_expr(scale, "α", offset)
            transform_beta = _linear_expr(scale, "β", offset)
            steps = (
                _step(f"s = α + β = {_fmt_int(s)}, p = αβ = {_fmt_int(p)}", "vieta"),
                _step(f"S = ({transform}) + ({transform_beta}) = {_fmt_int(new_sum)}", "image_sum"),
                _step(f"P = ({transform})({transform_beta}) = {_fmt_int(new_product)}", "image_product"),
                _step(answer, "result"),
            )
            return Problem(
                question_template=spin_question(
                    rng, *root_transform_variants(source, transform, transform_beta)
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        if selected_type == "vieta_transform_square_image_7_4":
            r1, r2 = _choose_root_pair(rng, allow_zero=True, allow_repeated=True)
            s = r1 + r2
            p = r1 * r2
            new_sum = s * s - 2 * p
            new_product = p * p
            source = _format_monic_from_sum_product("x", Fraction(s), Fraction(p))
            answer = _format_monic_from_sum_product("z", Fraction(new_sum), Fraction(new_product))
            steps = (
                _step(f"s = α + β = {_fmt_int(s)}, p = αβ = {_fmt_int(p)}", "vieta"),
                _step(f"α² + β² = s² − 2p = {_fmt_int(new_sum)}", "square_sum"),
                _step(f"α²β² = p² = {_fmt_int(new_product)}", "square_product"),
                _step(answer, "result"),
            )
            return Problem(
                question_template=spin_question(
                    rng, *root_transform_variants(source, "α²", "β²")
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        if selected_type == "vieta_transform_inverse_roots_7_4":
            r1, r2 = _choose_root_pair(rng, allow_zero=False, allow_repeated=True)
            s = r1 + r2
            p = r1 * r2
            new_sum = Fraction(s, p)
            new_product = Fraction(1, p)
            source = _format_monic_from_sum_product("x", Fraction(s), Fraction(p))
            answer = _format_monic_from_sum_product("z", new_sum, new_product)
            steps = (
                _step(f"s = α + β = {_fmt_int(s)}, p = αβ = {_fmt_int(p)}", "vieta"),
                _step(f"p {SCRATCH_NE} 0", "domain"),
                _step(f"S = 1/α + 1/β = s/p = {_fmt_frac(new_sum)}", "inverse_sum"),
                _step(f"P = 1/(αβ) = 1/p = {_fmt_frac(new_product)}", "inverse_product"),
                _step(answer, "result"),
            )
            return Problem(
                question_template=spin_question(
                    rng,
                    *root_transform_variants(source, "1/α", "1/β", qualifier="nonzero"),
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        r1, r2 = _choose_root_pair(rng, allow_zero=True, allow_repeated=True)
        shift = _choose_weighted_int(rng, small=12)
        while shift in {r1, r2}:
            shift = _choose_weighted_int(rng, small=12)

        s = r1 + r2
        p = r1 * r2
        denom = p - shift * s + shift * shift
        new_sum = Fraction(s - 2 * shift, denom)
        new_product = Fraction(1, denom)
        source = _format_monic_from_sum_product("x", Fraction(s), Fraction(p))
        answer = _format_monic_from_sum_product("z", new_sum, new_product)

        steps = (
            _step(f"s = α + β = {_fmt_int(s)}, p = αβ = {_fmt_int(p)}", "vieta"),
            _step(
                f"d = (α {_signed(-shift)})(β {_signed(-shift)}) = p {_signed(-shift)}s {_signed(shift * shift)}",
                "denominator",
            ),
            _step(f"d = {_fmt_int(denom)}", "compute_denominator"),
            _step(
                f"s' = 1/(α {_signed(-shift)}) + 1/(β {_signed(-shift)}) = (s {_signed(-2 * shift)})/d = {_fmt_frac(new_sum)}",
                "new_sum",
            ),
            _step(f"p' = 1/d = {_fmt_frac(new_product)}", "new_product"),
            _step(answer, "result"),
        )

        return Problem(
            question_template=spin_question(
                rng,
                *root_transform_variants(
                    source,
                    f"1/(α {_signed(-shift)})",
                    f"1/(β {_signed(-shift)})",
                ),
            ),
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=selected_type,
            difficulty=1.0,
            spin_slots={},
            symbolic_answer=answer,
        )


@GeneratorRegistry.register("bounding_inequality_7_5")
class BoundingInequalityGenerator(_StrategyBridgeBase):
    """7.5 - Bound a quadratic by exposing a square."""

    @property
    def stage(self) -> str:
        return "7.5"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "bounding_inequality_7_5",
            "bounding_inequality_upper_7_5",
            "bounding_inequality_two_squares_7_5",
            "bounding_inequality_fixed_sum_product_7_5",
        ]

    def generate(self, problem_type=None, difficulty=1.0, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        selected_type = _resolve_problem_type(rng, problem_type, self.problem_types)

        if selected_type == "bounding_inequality_upper_7_5":
            shift = _choose_weighted_int(rng, small=40)
            upper_bound = _choose_weighted_int(rng)
            square = f"{_shift_expr('x', shift, parens=True)}²" if shift != 0 else "x²"
            expr = f"{_fmt_int(upper_bound)} {SCRATCH_MINUS} {square}"
            equality_x = -shift
            steps = (
                _step(f"{square} {SCRATCH_GE} 0", "nonnegative_square"),
                _step(f"{SCRATCH_MINUS}{square} ≤ 0", "negate"),
                _step(f"{expr} ≤ {_fmt_int(upper_bound)}", "upper_bound"),
                _step(f"x = {_fmt_int(equality_x)} {SCRATCH_ARROW} {_fmt_int(upper_bound)}", "equality"),
            )
            answer = f"max = {_fmt_int(upper_bound)} at x = {_fmt_int(equality_x)}"
            return Problem(
                question_template=spin_question(
                    rng, *extremum_variants(expr, maximize=True)
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        if selected_type == "bounding_inequality_two_squares_7_5":
            a = _choose_weighted_int(rng, small=30)
            b = _choose_weighted_int(rng, small=30)
            if (a + b) % 2:
                b += 1
            const = _choose_weighted_int(rng, small=30)
            mid = Fraction(a + b, 2)
            min_value = Fraction((a - b) * (a - b), 2) + const
            left = _shift_expr("x", -a, parens=True)
            right = _shift_expr("x", -b, parens=True)
            centered = _linear_expr(1, "x", -mid)
            steps = (
                _step(f"{left}² {SCRATCH_PLUS} {right}² {_signed(const)}", "given"),
                _step(
                    f"{left}² {SCRATCH_PLUS} {right}² = 2({centered})² {_signed(Fraction((a - b) * (a - b), 2))}",
                    "complete_square",
                ),
                _step(f"2({centered})² {SCRATCH_GE} 0", "nonnegative_square"),
                _step(f"x = {_fmt_frac(mid)} {SCRATCH_ARROW} {_fmt_frac(min_value)}", "equality"),
            )
            answer = f"min = {_fmt_frac(min_value)} at x = {_fmt_frac(mid)}"
            return Problem(
                question_template=spin_question(
                    rng,
                    *extremum_variants(
                        f"{left}² {SCRATCH_PLUS} {right}² {_signed(const)}", maximize=False
                    ),
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        if selected_type == "bounding_inequality_fixed_sum_product_7_5":
            total = _choose_weighted_int(rng, small=40)
            max_product = Fraction(total * total, 4)
            half = Fraction(total, 2)
            steps = (
                _step("(x − y)² ≥ 0", "nonnegative_square"),
                _step("x² + y² ≥ 2xy", "expand"),
                _step(f"{_fmt_int(total)}² = x² + 2xy + y² ≥ 4xy", "fixed_sum"),
                _step(f"xy ≤ {_fmt_frac(max_product)}", "upper_bound"),
                _step(f"x = y = {_fmt_frac(half)} {SCRATCH_ARROW} xy = {_fmt_frac(max_product)}", "equality"),
            )
            answer = f"max = {_fmt_frac(max_product)} at x = y = {_fmt_frac(half)}"
            return Problem(
                question_template=spin_question(
                    rng, *fixed_sum_product_variants(_fmt_int(total))
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        shift = _choose_weighted_int(rng, small=40)
        lower_bound = _choose_weighted_int(rng)
        expr = _expanded_square_expr("x", shift, lower_bound)
        square = f"{_shift_expr('x', shift, parens=True)}²" if shift != 0 else "x²"
        equality_x = -shift

        if expr == square and lower_bound == 0:
            steps = (
                _step(f"{expr} = {square}", "complete_square"),
                _step(f"{square} {SCRATCH_GE} 0", "nonnegative_square"),
                _step(f"x = 0 {SCRATCH_ARROW} {square} = 0", "equality_case"),
                _step("min = 0", "minimum"),
            )
        else:
            steps = (
                _step(f"{expr} = {square} {_signed(lower_bound)}", "complete_square"),
                _step(f"{square} {SCRATCH_GE} 0", "nonnegative_square"),
                _step(f"{expr} {SCRATCH_GE} {_fmt_int(lower_bound)}", "bound"),
                _step(f"x = {_fmt_int(equality_x)} {SCRATCH_ARROW} {_fmt_int(lower_bound)}", "equality"),
            )

        answer = f"min = {_fmt_int(lower_bound)} at x = {_fmt_int(equality_x)}"
        return Problem(
            question_template=spin_question(rng, *extremum_variants(expr, maximize=False)),
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=selected_type,
            difficulty=1.0,
            spin_slots={},
            symbolic_answer=answer,
        )


@GeneratorRegistry.register("parameter_cases_7_6")
class ParameterCasesStrategyGenerator(_StrategyBridgeBase):
    """7.6 - Split parameter cases before dividing by a factor."""

    @property
    def stage(self) -> str:
        return "7.6"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "parameter_cases_7_6",
            "parameter_cases_denominator_7_6",
            "parameter_cases_zero_factor_7_6",
            "parameter_cases_quadratic_drop_7_6",
        ]

    def generate(self, problem_type=None, difficulty=1.0, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        selected_type = _resolve_problem_type(rng, problem_type, self.problem_types)

        if selected_type == "parameter_cases_denominator_7_6":
            root = _choose_weighted_int(rng)
            value = _choose_weighted_int(rng, small=20)
            factor = _linear_root_expr("m", root)
            special = _fmt_int(root)
            steps = (
                _step(f"{factor} {SCRATCH_NE} 0 {SCRATCH_ARROW} m {SCRATCH_NE} {special}", "domain"),
                _step(f"m {SCRATCH_NE} {special} {SCRATCH_ARROW} x = {_fmt_int(value)}({factor})", "generic_case"),
                _step(f"m = {special} {SCRATCH_ARROW} /0 {SCRATCH_ARROW} {EMPTY}", "special_case"),
                _step(f"m {SCRATCH_NE} {special}: x = {_fmt_int(value)}({factor}); m = {special}: {EMPTY}", "result"),
            )
            answer = f"m ≠ {special}: x = {_fmt_int(value)}({factor}); m = {special}: {EMPTY}"
            return Problem(
                question_template=spin_question(
                    rng, *parameter_case_variants(f"x/({factor}) = {_fmt_int(value)}")
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        if selected_type == "parameter_cases_zero_factor_7_6":
            root = _choose_weighted_int(rng)
            target = _choose_weighted_int(rng, small=20)
            factor = _linear_root_expr("m", root)
            special = _fmt_int(root)
            target_factor = _linear_root_expr("x", target)
            steps = (
                _step(f"{factor} = 0 {SCRATCH_ARROW} m = {special}", "critical_parameter"),
                _step(f"m {SCRATCH_NE} {special} {SCRATCH_ARROW} {target_factor} = 0 {SCRATCH_ARROW} x = {_fmt_int(target)}", "generic_case"),
                _step(f"m = {special} {SCRATCH_ARROW} 0 = 0 {SCRATCH_ARROW} x ∈ {REAL}", "special_case"),
                _step(f"m {SCRATCH_NE} {special}: x = {_fmt_int(target)}; m = {special}: x ∈ {REAL}", "result"),
            )
            answer = f"m ≠ {special}: x = {_fmt_int(target)}; m = {special}: x ∈ {REAL}"
            return Problem(
                question_template=spin_question(
                    rng, *parameter_case_variants(f"({factor})({target_factor}) = 0")
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        if selected_type == "parameter_cases_quadratic_drop_7_6":
            root = _choose_weighted_int(rng)
            linear = _choose_weighted_int(rng, allow_zero=False, small=20)
            factor = _linear_root_expr("m", root)
            special = _fmt_int(root)
            second_root = Fraction(-linear, 1)
            steps = (
                _step(f"({factor})x² {_signed(linear)}x = x(({factor})x {_signed(linear)})", "factor_x"),
                _step(f"m {SCRATCH_NE} {special} {SCRATCH_ARROW} x = 0 ∨ x = {_fmt_frac(second_root)}/({factor})", "generic_case"),
                _step(f"m = {special} {SCRATCH_ARROW} {_fmt_int(linear)}x = 0 {SCRATCH_ARROW} x = 0", "special_case"),
                _step(f"m {SCRATCH_NE} {special}: x = 0, {_fmt_frac(second_root)}/({factor}); m = {special}: x = 0", "result"),
            )
            answer = f"m ≠ {special}: x = 0, {_fmt_frac(second_root)}/({factor}); m = {special}: x = 0"
            return Problem(
                question_template=spin_question(
                    rng, *parameter_case_variants(f"({factor})x² {_signed(linear)}x = 0")
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                symbolic_answer=answer,
            )

        root = _choose_weighted_int(rng)
        scale = _choose_weighted_int(rng, small=20)
        delta = rng.choices(
            [0, _choose_weighted_int(rng, allow_zero=False, small=20)],
            weights=[3, 2],
            k=1,
        )[0]
        factor = _linear_root_expr("m", root)
        rhs = _format_rhs(scale, factor, delta)
        special = _fmt_int(root)

        if delta == 0:
            generic_solution = f"x = {_fmt_int(scale)}"
            special_solution = f"x ∈ {REAL}"
            special_line = f"m = {special} {SCRATCH_ARROW} 0 = 0 {SCRATCH_ARROW} x ∈ {REAL}"
        else:
            generic_solution = f"x = {_fmt_int(scale)} {_signed(delta)}/({factor})"
            special_solution = EMPTY
            # The equation at m = special is 0x = delta, which no x solves; `0 = delta`
            # stated a false equation (Q-DSL W1, 2026-11-06).
            special_line = f"m = {special} {SCRATCH_ARROW} 0x = {_fmt_int(delta)} {SCRATCH_ARROW} {EMPTY}"

        steps = (
            _step(f"{factor} = 0 {SCRATCH_ARROW} m = {special}", "critical_parameter"),
            _step(f"m {SCRATCH_NE} {special} {SCRATCH_ARROW} {generic_solution}", "generic_case"),
            _step(special_line, "special_case"),
            _step(f"m {SCRATCH_NE} {special}: {generic_solution}; m = {special}: {special_solution}", "result"),
        )

        answer = f"m ≠ {special}: {generic_solution}; m = {special}: {special_solution}"
        return Problem(
            question_template=spin_question(
                rng, *parameter_case_variants(f"({factor})x = {rhs}")
            ),
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=selected_type,
            difficulty=1.0,
            spin_slots={},
            symbolic_answer=answer,
        )


@GeneratorRegistry.register("functional_equation_7_7")
class FunctionalEquationGenerator(_StrategyBridgeBase):
    """7.7 - Telescope a functional equation on nonnegative integers."""

    @property
    def stage(self) -> str:
        return "7.7"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "functional_equation_7_7",
            "functional_equation_arithmetic_difference_7_7",
            "functional_equation_second_difference_7_7",
            "functional_equation_parity_step_7_7",
            "functional_equation_geometric_step_7_7",
        ]

    def generate(self, problem_type=None, difficulty=1.0, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        selected_type = _resolve_problem_type(rng, problem_type, self.problem_types)

        if selected_type == "functional_equation_arithmetic_difference_7_7":
            slope = _choose_weighted_int(rng, small=12)
            intercept = _choose_weighted_int(rng, small=18)
            start = _choose_weighted_int(rng, small=20)
            n_value = rng.choice([1, 2, 9, 10, 99, 100, 999, 1_000, rng.randint(3, 40)])
            triangle = n_value * (n_value - 1) // 2
            answer_value = start + n_value * intercept + slope * triangle
            steps = (
                _step(f"n {SCRATCH_GE} 0, f(n+1) − f(n) = {_fmt_int(slope)}n {_signed(intercept)}", "difference"),
                _step(
                    f"f({_fmt_int(n_value)}) = {_fmt_int(start)} {_signed(intercept)}({_fmt_int(n_value)}) {_signed(slope)}(0 + 1 + {DOTS} + {_fmt_int(n_value - 1)})",
                    "telescope",
                ),
                _step(
                    f"0 + 1 + {DOTS} + {_fmt_int(n_value - 1)} = {_fmt_int(n_value)}({_fmt_int(n_value - 1)})/2 = {_fmt_int(triangle)}",
                    "sum",
                ),
                _step(f"f({_fmt_int(n_value)}) = {_fmt_int(answer_value)}", "result"),
            )
            answer = _fmt_int(answer_value)
            return Problem(
                question_template=spin_question(
                    rng,
                    *functional_equation_variants(
                        f"$f(0)={_fmt_int(start)}$ and "
                        f"$f(n+1)-f(n)={_fmt_int(slope)}n{_signed_compact(intercept)}$",
                        _fmt_int(n_value),
                    ),
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                numeric_answer=float(answer_value),
                symbolic_answer=answer,
            )

        if selected_type == "functional_equation_second_difference_7_7":
            curvature = _choose_weighted_int(rng, small=10)
            f0 = _choose_weighted_int(rng, small=20)
            f1 = _choose_weighted_int(rng, small=20)
            n_value = rng.choice([2, 9, 10, 99, 100, 999, 1_000, rng.randint(3, 35)])
            first_delta = f1 - f0
            triangle = n_value * (n_value - 1) // 2
            answer_value = f0 + n_value * first_delta + curvature * triangle
            steps = (
                _step(f"Δf(0) = f(1) − f(0) = {_fmt_int(first_delta)}", "first_difference"),
                _step(f"Δf(n+1) − Δf(n) = {_fmt_int(curvature)}", "second_difference"),
                _step(f"Δf(k) = {_fmt_int(first_delta)} {_signed(curvature)}k", "difference_formula"),
                _step(
                    f"f({_fmt_int(n_value)}) = {_fmt_int(f0)} + {_fmt_int(n_value)}({_fmt_int(first_delta)}) {_signed(curvature)}(0 + 1 + {DOTS} + {_fmt_int(n_value - 1)})",
                    "telescope",
                ),
                _step(f"f({_fmt_int(n_value)}) = {_fmt_int(answer_value)}", "result"),
            )
            answer = _fmt_int(answer_value)
            return Problem(
                question_template=spin_question(
                    rng,
                    *functional_equation_variants(
                        f"$f(0)={_fmt_int(f0)}$, $f(1)={_fmt_int(f1)}$, and "
                        f"$f(n+2)-2f(n+1)+f(n)={_fmt_int(curvature)}$",
                        _fmt_int(n_value),
                    ),
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                numeric_answer=float(answer_value),
                symbolic_answer=answer,
            )

        if selected_type == "functional_equation_parity_step_7_7":
            even_start = _choose_weighted_int(rng, small=20)
            odd_start = _choose_weighted_int(rng, small=20)
            jump = _choose_weighted_int(rng, small=16)
            n_value = rng.choice([0, 1, 2, 9, 10, 99, 100, 999, 1_000, rng.randint(3, 45)])
            if n_value % 2 == 0:
                k = n_value // 2
                answer_value = even_start + k * jump
                branch_line = f"n = 2k, k = {_fmt_int(k)}"
                base_line = f"f({_fmt_int(n_value)}) = f(0) {_signed(jump)}({_fmt_int(k)})"
            else:
                k = (n_value - 1) // 2
                answer_value = odd_start + k * jump
                branch_line = f"n = 2k + 1, k = {_fmt_int(k)}"
                base_line = f"f({_fmt_int(n_value)}) = f(1) {_signed(jump)}({_fmt_int(k)})"
            steps = (
                _step(f"f(n+2) − f(n) = {_fmt_int(jump)}", "two_step"),
                _step(branch_line, "parity_case"),
                _step(base_line, "telescope"),
                _step(f"f({_fmt_int(n_value)}) = {_fmt_int(answer_value)}", "result"),
            )
            answer = _fmt_int(answer_value)
            return Problem(
                question_template=spin_question(
                    rng,
                    *functional_equation_variants(
                        f"$f(0)={_fmt_int(even_start)}$, $f(1)={_fmt_int(odd_start)}$, and "
                        f"$f(n+2)=f(n){_signed_compact(jump)}$",
                        _fmt_int(n_value),
                    ),
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                numeric_answer=float(answer_value),
                symbolic_answer=answer,
            )

        if selected_type == "functional_equation_geometric_step_7_7":
            ratio = rng.choice([-2, -1, 2, 3])
            start = _choose_weighted_int(rng, small=12)
            add = _choose_weighted_int(rng, small=12)
            n_value = rng.choice([1, 2, 3, 4, 5, 9, 10])
            power = ratio**n_value
            geom_sum = sum(ratio**i for i in range(n_value))
            answer_value = power * start + add * geom_sum
            if n_value == 1:
                series = "1"
            elif n_value == 2:
                series = f"1 {_signed(ratio)}"
            else:
                series = f"1 {_signed(ratio)} {SCRATCH_PLUS} {DOTS} {_signed(ratio ** (n_value - 1))}"
            steps = (
                _step(f"{_fmt_int(ratio)} {SCRATCH_NE} 0, f(n+1) = {_fmt_int(ratio)}f(n) {_signed(add)}", "recurrence"),
                _step(f"f({_fmt_int(n_value)}) = {_fmt_int(ratio)}^{_fmt_int(n_value)}f(0) {_signed(add)}({series})", "iterate"),
                _step(f"{series} = {_fmt_int(geom_sum)}", "geometric_sum"),
                _step(f"f({_fmt_int(n_value)}) = {_fmt_int(answer_value)}", "result"),
            )
            answer = _fmt_int(answer_value)
            return Problem(
                question_template=spin_question(
                    rng,
                    *functional_equation_variants(
                        f"$f(0)={_fmt_int(start)}$ and "
                        f"$f(n+1)={_fmt_int(ratio)}f(n){_signed_compact(add)}$",
                        _fmt_int(n_value),
                    ),
                ),
                steps=steps,
                answer=answer,
                stage=self.stage,
                domain=self.domain,
                problem_type=selected_type,
                difficulty=1.0,
                spin_slots={},
                numeric_answer=float(answer_value),
                symbolic_answer=answer,
            )

        coefficient = _choose_weighted_int(rng, small=18)
        cross = _choose_weighted_int(rng, small=12)
        n_value = rng.choice([1, 2, 9, 10, 99, 100, 999, 1_000, rng.randint(3, 40)])
        triangle = n_value * (n_value - 1) // 2
        answer_value = n_value * coefficient + cross * triangle

        steps = (
            _step(f"f(n+1) = f(n) + f(1) {_signed(cross)}n", "unit_step"),
            _step(f"f(n+1) − f(n) = {_fmt_int(coefficient)} {_signed(cross)}n", "difference"),
            _step(
                f"f({_fmt_int(n_value)}) = {_fmt_int(n_value)}({_fmt_int(coefficient)}) {_signed(cross)}(0 + 1 + {DOTS} + {_fmt_int(n_value - 1)})",
                "telescope",
            ),
            _step(
                f"0 + 1 + {DOTS} + {_fmt_int(n_value - 1)} = {_fmt_int(n_value)}({_fmt_int(n_value - 1)})/2 = {_fmt_int(triangle)}",
                "sum",
            ),
            _step(f"f({_fmt_int(n_value)}) = {_fmt_int(answer_value)}", "result"),
        )

        answer = _fmt_int(answer_value)
        return Problem(
            question_template=spin_question(
                rng,
                *functional_equation_variants(
                    f"$f(0)=0$, $f(x+y)=f(x)+f(y){_signed_compact(cross)}xy$, "
                    f"and $f(1)={_fmt_int(coefficient)}$",
                    _fmt_int(n_value),
                    quantified="x,y",
                ),
            ),
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=selected_type,
            difficulty=1.0,
            spin_slots={},
            numeric_answer=float(answer_value),
            symbolic_answer=answer,
        )
