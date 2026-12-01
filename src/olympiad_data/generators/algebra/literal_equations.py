"""
Literal equation generators for Stages 5.8 and 6.13.

Teaches pure algebraic rearrangement — isolate a target variable
from a multi-variable equation. Operations build PEMDAS-style:

Stage 5.8 (pre-algebra level):
    5.8.1: Add/Sub    — a + b = c, solve for a → a = c − b
    5.8.2: Mul/Div    — ab = c, solve for a → a = c/b
    5.8.3: Two-Step   — ab + c = d, solve for a → a = (d − c)/b
    5.8.4: Denominator — a/b + c = d, solve for b (target in denom)
    5.8.5: Distribution — a(b + c) = d, solve for b → b = d/a − c

Two generation modes:
    1. Random structure — infinite pool from algebraic templates
    2. Formula bank — real-world formulas with randomized variable names

All scratchpads are pure symbols. No NLP.
"""

from __future__ import annotations

import random
from typing import List, Tuple

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_ARROW,
    SCRATCH_EQUALS,
)
from olympiad_data.generators.algebra.formula_bank import (
    VARIABLE_POOL,
    pick_variables,
    get_formulas_by_max_difficulty,
    randomize_formula_vars,
)

__all__ = [
    "LiteralAddSubGenerator",
    "LiteralMulDivGenerator",
    "LiteralTwoStepGenerator",
    "LiteralDenominatorGenerator",
    "LiteralDistributionGenerator",
]


# =========================================================================
# Helpers
# =========================================================================

def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


class _LiteralBase(ProblemGenerator):
    """Shared base for literal equation generators."""

    def generate_reasoning(self, problem_data):
        return ()


def _pick_vars(rng: random.Random, n: int) -> List[str]:
    """Pick n distinct variables from the full pool."""
    return pick_variables(rng, n)


def _format_product(a: str, b: str) -> str:
    """Format multiplication of two variables: ab or a × b for clarity."""
    return f"{a}{b}"


def _format_frac(num: str, den: str) -> str:
    """Format fraction as num/den."""
    return f"{num}/{den}"


def _addsub_lhs(lhs_parts: List[Tuple[str, str]]) -> str:
    """Format a two-term literal add/sub left side."""
    first = lhs_parts[0][0]
    second_var, second_sign = lhs_parts[1]
    sign = SCRATCH_MINUS if second_sign == "−" else SCRATCH_PLUS
    return f"{first} {sign} {second_var}"


def _choose_type(
    rng: random.Random,
    requested: str | None,
    options: List[str],
    legacy_name: str,
) -> str:
    if requested in options:
        return requested
    if requested in (None, legacy_name):
        return rng.choice(options)
    return rng.choice(options)


# =========================================================================
# 5.8.1: Literal Add/Sub
# a + b = c → solve for a: a = c − b
# a − b = c → solve for a: a = c + b
# a − b = c → solve for b: b = a − c
# =========================================================================

def _literal_addsub_steps(
    lhs_parts: List[Tuple[str, str]],
    rhs: str,
    target: str,
    op: str,
) -> Tuple[Tuple[ReasoningStep, ...], str]:
    """Build scratchpad for single add/sub literal equation.

    Args:
        lhs_parts: [(var, sign), ...] on the left side. sign is "+" or "−".
        rhs: The variable on the right side.
        target: Which variable to solve for.
        op: "add" or "sub".

    Returns:
        (steps, answer_expr)
    """
    steps = []
    steps.append(_step(f"{_addsub_lhs(lhs_parts)} = {rhs}", "restate"))

    if op == "add":
        # a + b = c → a = c − b
        other = [v for v, _ in lhs_parts if v != target][0]
        steps.append(_step(f"{target} {SCRATCH_PLUS} {other} {SCRATCH_MINUS} {other} = {rhs} {SCRATCH_MINUS} {other}", "subtract"))
        steps.append(_step(f"{target} = {rhs} {SCRATCH_MINUS} {other}", "isolate"))
        answer = f"{rhs} {SCRATCH_MINUS} {other}"
    else:
        # a − b = c
        if lhs_parts[0][0] == target:
            # target is the minuend: a = c + b
            other = lhs_parts[1][0]
            steps.append(_step(f"{target} {SCRATCH_MINUS} {other} {SCRATCH_PLUS} {other} = {rhs} {SCRATCH_PLUS} {other}", "add"))
            steps.append(_step(f"{target} = {rhs} {SCRATCH_PLUS} {other}", "isolate"))
            answer = f"{rhs} {SCRATCH_PLUS} {other}"
        else:
            # target is the subtrahend: a − target = c → target = a − c
            other = lhs_parts[0][0]
            steps.append(_step(f"{other} {SCRATCH_MINUS} {target} {SCRATCH_MINUS} {other} = {rhs} {SCRATCH_MINUS} {other}", "subtract"))
            steps.append(_step(f"{SCRATCH_MINUS}{target} = {rhs} {SCRATCH_MINUS} {other}", "isolate"))
            steps.append(_step(f"{target} = {other} {SCRATCH_MINUS} {rhs}", "negate"))
            answer = f"{other} {SCRATCH_MINUS} {rhs}"

    return tuple(steps), answer


@GeneratorRegistry.register("literal_addsub")
class LiteralAddSubGenerator(_LiteralBase):
    """5.8.1 — Literal equations: addition and subtraction."""

    @property
    def stage(self) -> str:
        return "5.8.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "literal_add_target_left",
            "literal_add_target_right",
            "literal_sub_minuend",
            "literal_sub_subtrahend",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        vars_ = _pick_vars(rng, 3)
        a, b, c = vars_[0], vars_[1], vars_[2]

        selected_type = _choose_type(rng, problem_type, self.problem_types, "literal_addsub")

        if selected_type in {"literal_add_target_left", "literal_add_target_right"}:
            op = "add"
            equation = f"{a} {SCRATCH_PLUS} {b} = {c}"
            target = a if selected_type == "literal_add_target_left" else b
            lhs_parts = [(a, "+"), (b, "+")]
        else:
            op = "sub"
            equation = f"{a} {SCRATCH_MINUS} {b} = {c}"
            target = a if selected_type == "literal_sub_minuend" else b
            lhs_parts = [(a, "+"), (b, "−")]

        steps, answer = _literal_addsub_steps(lhs_parts, c, target, op)

        question = f"{{{{SOLVE_QUERY}}}} ${equation}$ for ${target}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=selected_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )


# =========================================================================
# 5.8.2: Literal Mul/Div
# ab = c → solve for a: a = c/b
# a/b = c → solve for a: a = cb
# a/b = c → solve for b: b = a/c
# =========================================================================

@GeneratorRegistry.register("literal_muldiv")
class LiteralMulDivGenerator(_LiteralBase):
    """5.8.2 — Literal equations: multiplication and division."""

    @property
    def stage(self) -> str:
        return "5.8.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "literal_product_target_left",
            "literal_product_target_right",
            "literal_quotient_numerator",
            "literal_quotient_denominator",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        vars_ = _pick_vars(rng, 3)
        a, b, c = vars_[0], vars_[1], vars_[2]

        selected_type = _choose_type(rng, problem_type, self.problem_types, "literal_muldiv")
        steps = []

        if selected_type in {"literal_product_target_left", "literal_product_target_right"}:
            equation = f"{a}{b} = {c}"
            target = a if selected_type == "literal_product_target_left" else b
            other = b if target == a else a
            steps.append(_step(equation, "restate"))
            steps.append(_step(f"{target}{other}/{other} = {c}/{other}", "divide"))
            steps.append(_step(f"{target} = {c}/{other}", "isolate"))
            answer = f"{c}/{other}"
        else:
            equation = f"{a}/{b} = {c}"
            target = a if selected_type == "literal_quotient_numerator" else b
            steps.append(_step(equation, "restate"))
            if target == a:
                steps.append(_step(f"{a}/{b} {SCRATCH_TIMES} {b} = {c}{b}", "multiply"))
                steps.append(_step(f"{a} = {c}{b}", "isolate"))
                answer = f"{c}{b}"
            else:
                steps.append(_step(f"{a} = {c}{b}", "cross_multiply"))
                steps.append(_step(f"{c}{b}/{c} = {a}/{c}", "divide"))
                steps.append(_step(f"{b} = {a}/{c}", "isolate"))
                answer = f"{a}/{c}"

        question = f"{{{{SOLVE_QUERY}}}} ${equation}$ for ${target}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=selected_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )


# =========================================================================
# 5.8.3: Literal Two-Step
# ab + c = d → solve for a: a = (d − c)/b
# ab − c = d → solve for a: a = (d + c)/b
# a/b + c = d → solve for a: a = (d − c)b
# =========================================================================

@GeneratorRegistry.register("literal_two_step")
class LiteralTwoStepGenerator(_LiteralBase):
    """5.8.3 — Literal equations: two-step isolation."""

    @property
    def stage(self) -> str:
        return "5.8.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "literal_two_step_product_add_left",
            "literal_two_step_product_add_right",
            "literal_two_step_product_sub_left",
            "literal_two_step_product_sub_right",
            "literal_two_step_quotient_add",
            "literal_two_step_quotient_sub",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        vars_ = _pick_vars(rng, 4)
        a, b, c, d = vars_[0], vars_[1], vars_[2], vars_[3]

        selected_type = _choose_type(rng, problem_type, self.problem_types, "literal_two_step")
        steps = []

        if selected_type in {"literal_two_step_product_add_left", "literal_two_step_product_add_right"}:
            equation = f"{a}{b} {SCRATCH_PLUS} {c} = {d}"
            target = a if selected_type == "literal_two_step_product_add_left" else b
            other = b if target == a else a
            steps.append(_step(equation, "restate"))
            steps.append(_step(f"{a}{b} = {d} {SCRATCH_MINUS} {c}", "subtract"))
            steps.append(_step(f"{target} = ({d} {SCRATCH_MINUS} {c})/{other}", "divide"))
            answer = f"({d} {SCRATCH_MINUS} {c})/{other}"

        elif selected_type in {"literal_two_step_product_sub_left", "literal_two_step_product_sub_right"}:
            equation = f"{a}{b} {SCRATCH_MINUS} {c} = {d}"
            target = a if selected_type == "literal_two_step_product_sub_left" else b
            other = b if target == a else a
            steps.append(_step(equation, "restate"))
            steps.append(_step(f"{a}{b} = {d} {SCRATCH_PLUS} {c}", "add"))
            steps.append(_step(f"{target} = ({d} {SCRATCH_PLUS} {c})/{other}", "divide"))
            answer = f"({d} {SCRATCH_PLUS} {c})/{other}"

        elif selected_type == "literal_two_step_quotient_add":
            equation = f"{a}/{b} {SCRATCH_PLUS} {c} = {d}"
            target = a
            steps.append(_step(equation, "restate"))
            steps.append(_step(f"{a}/{b} = {d} {SCRATCH_MINUS} {c}", "subtract"))
            steps.append(_step(f"{a} = ({d} {SCRATCH_MINUS} {c}){b}", "multiply"))
            answer = f"({d} {SCRATCH_MINUS} {c}){b}"

        else:  # literal_two_step_quotient_sub
            equation = f"{a}/{b} {SCRATCH_MINUS} {c} = {d}"
            target = a
            steps.append(_step(equation, "restate"))
            steps.append(_step(f"{a}/{b} = {d} {SCRATCH_PLUS} {c}", "add"))
            steps.append(_step(f"{a} = ({d} {SCRATCH_PLUS} {c}){b}", "multiply"))
            answer = f"({d} {SCRATCH_PLUS} {c}){b}"

        question = f"{{{{SOLVE_QUERY}}}} ${equation}$ for ${target}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=selected_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )


# =========================================================================
# 5.8.4: Literal Denominator (target in denominator)
# a/b + c = d → solve for b: b = a/(d − c)
# c + a/b = d → solve for b: b = a/(d − c)
# =========================================================================

@GeneratorRegistry.register("literal_denominator")
class LiteralDenominatorGenerator(_LiteralBase):
    """5.8.4 — Literal equations: target variable in denominator."""

    @property
    def stage(self) -> str:
        return "5.8.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "literal_denominator_fraction_plus",
            "literal_denominator_fraction_minus",
            "literal_denominator_plus_fraction",
            "literal_denominator_minus_fraction",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        vars_ = _pick_vars(rng, 4)
        a, b, c, d = vars_[0], vars_[1], vars_[2], vars_[3]
        target = b

        selected_type = _choose_type(rng, problem_type, self.problem_types, "literal_denominator")
        steps = []

        if selected_type == "literal_denominator_fraction_plus":
            equation = f"{a}/{b} {SCRATCH_PLUS} {c} = {d}"
            steps.append(_step(equation, "restate"))
            steps.append(_step(f"{a}/{b} = {d} {SCRATCH_MINUS} {c}", "subtract"))
            steps.append(_step(f"{a} = ({d} {SCRATCH_MINUS} {c}){b}", "cross_multiply"))
            steps.append(_step(f"{b} = {a}/({d} {SCRATCH_MINUS} {c})", "isolate"))
            answer = f"{a}/({d} {SCRATCH_MINUS} {c})"

        elif selected_type == "literal_denominator_fraction_minus":
            equation = f"{a}/{b} {SCRATCH_MINUS} {c} = {d}"
            steps.append(_step(equation, "restate"))
            steps.append(_step(f"{a}/{b} = {d} {SCRATCH_PLUS} {c}", "add"))
            steps.append(_step(f"{a} = ({d} {SCRATCH_PLUS} {c}){b}", "cross_multiply"))
            steps.append(_step(f"{b} = {a}/({d} {SCRATCH_PLUS} {c})", "isolate"))
            answer = f"{a}/({d} {SCRATCH_PLUS} {c})"

        elif selected_type == "literal_denominator_plus_fraction":
            equation = f"{c} {SCRATCH_PLUS} {a}/{b} = {d}"
            steps.append(_step(equation, "restate"))
            steps.append(_step(f"{a}/{b} = {d} {SCRATCH_MINUS} {c}", "subtract"))
            steps.append(_step(f"{a} = ({d} {SCRATCH_MINUS} {c}){b}", "cross_multiply"))
            steps.append(_step(f"{b} = {a}/({d} {SCRATCH_MINUS} {c})", "isolate"))
            answer = f"{a}/({d} {SCRATCH_MINUS} {c})"

        else:  # literal_denominator_minus_fraction
            equation = f"{c} {SCRATCH_MINUS} {a}/{b} = {d}"
            steps.append(_step(equation, "restate"))
            steps.append(_step(f"{SCRATCH_MINUS}{a}/{b} = {d} {SCRATCH_MINUS} {c}", "subtract"))
            steps.append(_step(f"{a}/{b} = {c} {SCRATCH_MINUS} {d}", "negate"))
            steps.append(_step(f"{a} = ({c} {SCRATCH_MINUS} {d}){b}", "cross_multiply"))
            steps.append(_step(f"{b} = {a}/({c} {SCRATCH_MINUS} {d})", "isolate"))
            answer = f"{a}/({c} {SCRATCH_MINUS} {d})"

        question = f"{{{{SOLVE_QUERY}}}} ${equation}$ for ${target}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=selected_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )


# =========================================================================
# 5.8.5: Literal Distribution
# a(b + c) = d → solve for b: b = d/a − c
# a(b − c) = d → solve for b: b = d/a + c
# a(b + c) = d → solve for a: a = d/(b + c)
# =========================================================================

@GeneratorRegistry.register("literal_distribution")
class LiteralDistributionGenerator(_LiteralBase):
    """5.8.5 — Literal equations: distribution/factoring."""

    @property
    def stage(self) -> str:
        return "5.8.5"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "literal_distribution_add_outer_factor",
            "literal_distribution_add_inner_first",
            "literal_distribution_add_inner_second",
            "literal_distribution_sub_outer_factor",
            "literal_distribution_sub_inner_first",
            "literal_distribution_sub_inner_second",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        vars_ = _pick_vars(rng, 4)
        a, b, c, d = vars_[0], vars_[1], vars_[2], vars_[3]

        selected_type = _choose_type(rng, problem_type, self.problem_types, "literal_distribution")
        inner_op = "add" if "_add_" in selected_type else "sub"
        op_sym = SCRATCH_PLUS if inner_op == "add" else SCRATCH_MINUS
        inv_sym = SCRATCH_MINUS if inner_op == "add" else SCRATCH_PLUS

        equation = f"{a}({b} {op_sym} {c}) = {d}"

        if selected_type.endswith("_outer_factor"):
            target = a
        elif selected_type.endswith("_inner_first"):
            target = b
        else:
            target = c
        steps = []
        steps.append(_step(equation, "restate"))

        if target == a:
            steps.append(_step(f"{a}({b} {op_sym} {c})/({b} {op_sym} {c}) = {d}/({b} {op_sym} {c})", "divide"))
            steps.append(_step(
                f"{a} = {d}/({b} {op_sym} {c})", "divide"
            ))
            answer = f"{d}/({b} {op_sym} {c})"

        elif target == b:
            steps.append(_step(f"{b} {op_sym} {c} = {d}/{a}", "divide"))
            steps.append(_step(f"{b} = {d}/{a} {inv_sym} {c}", "isolate"))
            answer = f"{d}/{a} {inv_sym} {c}"

        else:  # target == c
            steps.append(_step(f"{b} {op_sym} {c} = {d}/{a}", "divide"))
            if inner_op == "add":
                steps.append(_step(f"{c} = {d}/{a} {SCRATCH_MINUS} {b}", "isolate"))
                answer = f"{d}/{a} {SCRATCH_MINUS} {b}"
            else:
                steps.append(_step(f"{SCRATCH_MINUS}{c} = {d}/{a} {SCRATCH_MINUS} {b}", "isolate"))
                steps.append(_step(f"{c} = {b} {SCRATCH_MINUS} {d}/{a}", "negate"))
                answer = f"{b} {SCRATCH_MINUS} {d}/{a}"

        question = f"{{{{SOLVE_QUERY}}}} ${equation}$ for ${target}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=selected_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )
