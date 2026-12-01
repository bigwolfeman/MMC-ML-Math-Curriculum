"""
Advanced literal equation generators for Stage 6.13.

These require stage 6 operations: factoring, roots, multi-step chains.

Stages:
    6.13.1: Both sides — ab + c = db + e, solve for b → factor out
    6.13.2: With roots — a² = bc, solve for a → √(bc)
    6.13.3: Multi-step — (ab + c)/d = e, solve for a
    6.13.4: Formula rearrangement — real formulas requiring 3+ steps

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
)
from olympiad_data.generators.algebra.formula_bank import (
    pick_variables,
    randomize_formula_vars,
    FORMULA_BANK,
)
from olympiad_data.generators.algebra.sym_engine import (
    get_cached_path,
    emit_steps as sym_emit_steps,
)

__all__ = [
    "LiteralBothSidesGenerator",
    "LiteralWithRootsGenerator",
    "LiteralMultiStepGenerator",
    "LiteralFormulaRearrangeGenerator",
]


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _select_problem_type(rng: random.Random, requested: str | None, problem_types: List[str]) -> str:
    if requested in problem_types:
        return requested
    return rng.choice(problem_types)


def _signed(s: str, positive: bool) -> str:
    if positive:
        return s
    return f"{SCRATCH_MINUS}{s}"


class _AdvLiteralBase(ProblemGenerator):
    def generate_reasoning(self, problem_data):
        return ()


# =========================================================================
# 6.13.1: Target on both sides — factor out
# ab + c = db + e → ab − db = e − c → b(a − d) = e − c → b = (e − c)/(a − d)
# ab + c = db   → ab − db = −c → b(a − d) = −c → b = −c/(a − d)
# =========================================================================

@GeneratorRegistry.register("literal_both_sides")
class LiteralBothSidesGenerator(_AdvLiteralBase):
    """6.13.1 — Literal equations: target variable on both sides."""

    @property
    def stage(self) -> str:
        return "6.13.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["literal_both_full", "literal_both_no_rhs_const", "literal_both_no_lhs_const", "literal_both_swapped_symbols"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        vars_ = pick_variables(rng, 5)
        a, b, c, d, e = vars_[0], vars_[1], vars_[2], vars_[3], vars_[4]
        if problem_type == "literal_both_swapped_symbols":
            a, d = d, a

        target = b
        if "no_rhs" in problem_type:
            pattern = "no_rhs_const"
        elif "no_lhs" in problem_type:
            pattern = "no_lhs_const"
        else:
            pattern = "full"

        steps = []
        if pattern == "full":
            # ab + c = db + e
            equation = f"{a}{b} {SCRATCH_PLUS} {c} = {d}{b} {SCRATCH_PLUS} {e}"
            steps.append(_step(f"{a}{b} {SCRATCH_MINUS} {d}{b} = {e} {SCRATCH_MINUS} {c}", "collect"))
            steps.append(_step(f"{b}({a} {SCRATCH_MINUS} {d}) = {e} {SCRATCH_MINUS} {c}", "factor"))
            steps.append(_step(f"{b} = ({e} {SCRATCH_MINUS} {c})/({a} {SCRATCH_MINUS} {d})", "divide"))
            answer = f"({e} {SCRATCH_MINUS} {c})/({a} {SCRATCH_MINUS} {d})"

        elif pattern == "no_rhs_const":
            # ab + c = db
            equation = f"{a}{b} {SCRATCH_PLUS} {c} = {d}{b}"
            steps.append(_step(f"{a}{b} {SCRATCH_MINUS} {d}{b} = {SCRATCH_MINUS}{c}", "collect"))
            steps.append(_step(f"{b}({a} {SCRATCH_MINUS} {d}) = {SCRATCH_MINUS}{c}", "factor"))
            steps.append(_step(f"{b} = {SCRATCH_MINUS}{c}/({a} {SCRATCH_MINUS} {d})", "divide"))
            answer = f"{SCRATCH_MINUS}{c}/({a} {SCRATCH_MINUS} {d})"

        else:
            # ab = db + e
            equation = f"{a}{b} = {d}{b} {SCRATCH_PLUS} {e}"
            steps.append(_step(f"{a}{b} {SCRATCH_MINUS} {d}{b} = {e}", "collect"))
            steps.append(_step(f"{b}({a} {SCRATCH_MINUS} {d}) = {e}", "factor"))
            steps.append(_step(f"{b} = {e}/({a} {SCRATCH_MINUS} {d})", "divide"))
            answer = f"{e}/({a} {SCRATCH_MINUS} {d})"

        question = f"{{{{SOLVE_QUERY}}}} ${equation}$ for ${target}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )


# =========================================================================
# 6.13.2: With roots
# a² = bc → a = √(bc)
# a² + b = c → a² = c − b → a = √(c − b)
# ab² = c → b² = c/a → b = √(c/a)
# =========================================================================

@GeneratorRegistry.register("literal_with_roots")
class LiteralWithRootsGenerator(_AdvLiteralBase):
    """6.13.2 — Literal equations requiring square roots."""

    @property
    def stage(self) -> str:
        return "6.13.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["literal_root_product", "literal_root_difference", "literal_root_quotient", "literal_root_unit"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        vars_ = pick_variables(rng, 3)
        a, b, c = vars_[0], vars_[1], vars_[2]

        if problem_type == "literal_root_difference":
            pattern = "sq_plus_const"
        elif problem_type == "literal_root_quotient":
            pattern = "coeff_sq"
        else:
            pattern = "sq_eq_prod"
        steps = []

        if pattern == "sq_eq_prod":
            # a² = bc → a = √(bc)
            target = a
            rhs = "1" if problem_type == "literal_root_unit" else f"{b}{c}"
            equation = f"{a}² = {rhs}"
            steps.append(_step(f"{a} = √({rhs})", "sqrt"))
            answer = f"√({rhs})"

        elif pattern == "sq_plus_const":
            # a² + b = c → a = √(c − b)
            target = a
            equation = f"{a}² {SCRATCH_PLUS} {b} = {c}"
            steps.append(_step(f"{a}² = {c} {SCRATCH_MINUS} {b}", "subtract"))
            steps.append(_step(f"{a} = √({c} {SCRATCH_MINUS} {b})", "sqrt"))
            answer = f"√({c} {SCRATCH_MINUS} {b})"

        else:
            # ab² = c → b = √(c/a)
            target = b
            equation = f"{a}{b}² = {c}"
            steps.append(_step(f"{b}² = {c}/{a}", "divide"))
            steps.append(_step(f"{b} = √({c}/{a})", "sqrt"))
            answer = f"√({c}/{a})"

        question = f"{{{{SOLVE_QUERY}}}} ${equation}$ for ${target}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )


# =========================================================================
# 6.13.3: Multi-step chains
# (ab + c)/d = e → ab + c = de → ab = de − c → a = (de − c)/b
# a(b + c) − d = e → a(b + c) = e + d → a = (e + d)/(b + c)
# ab/c + d = e → ab/c = e − d → ab = (e − d)c → a = (e − d)c/b
# =========================================================================

@GeneratorRegistry.register("literal_multi_step")
class LiteralMultiStepGenerator(_AdvLiteralBase):
    """6.13.3 — Literal equations: multi-step isolation chains."""

    @property
    def stage(self) -> str:
        return "6.13.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["literal_multi_fraction", "literal_multi_distribute", "literal_multi_nested_fraction", "literal_multi_zero_offset"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        vars_ = pick_variables(rng, 5)
        a, b, c, d, e = vars_[0], vars_[1], vars_[2], vars_[3], vars_[4]
        if problem_type == "literal_multi_zero_offset":
            c = "0"

        if "distribute" in problem_type:
            pattern = "dist_minus"
        elif "nested" in problem_type:
            pattern = "nested_frac"
        else:
            pattern = "frac_eq"
        steps = []

        if pattern == "frac_eq":
            # (ab + c)/d = e → a = (de − c)/b
            target = a
            equation = f"({a}{b} {SCRATCH_PLUS} {c})/{d} = {e}"
            steps.append(_step(f"{a}{b} {SCRATCH_PLUS} {c} = {d}{e}", "multiply"))
            steps.append(_step(f"{a}{b} = {d}{e} {SCRATCH_MINUS} {c}", "subtract"))
            steps.append(_step(f"{a} = ({d}{e} {SCRATCH_MINUS} {c})/{b}", "divide"))
            answer = f"({d}{e} {SCRATCH_MINUS} {c})/{b}"

        elif pattern == "dist_minus":
            # a(b + c) − d = e → a = (e + d)/(b + c)
            target = a
            equation = f"{a}({b} {SCRATCH_PLUS} {c}) {SCRATCH_MINUS} {d} = {e}"
            steps.append(_step(f"{a}({b} {SCRATCH_PLUS} {c}) = {e} {SCRATCH_PLUS} {d}", "add"))
            steps.append(_step(f"{a} = ({e} {SCRATCH_PLUS} {d})/({b} {SCRATCH_PLUS} {c})", "divide"))
            answer = f"({e} {SCRATCH_PLUS} {d})/({b} {SCRATCH_PLUS} {c})"

        else:
            # ab/c + d = e → a = (e − d)c/b
            target = a
            equation = f"{a}{b}/{c} {SCRATCH_PLUS} {d} = {e}"
            steps.append(_step(f"{a}{b}/{c} = {e} {SCRATCH_MINUS} {d}", "subtract"))
            steps.append(_step(f"{a}{b} = ({e} {SCRATCH_MINUS} {d}){c}", "multiply"))
            steps.append(_step(f"{a} = ({e} {SCRATCH_MINUS} {d}){c}/{b}", "divide"))
            answer = f"({e} {SCRATCH_MINUS} {d}){c}/{b}"

        question = f"{{{{SOLVE_QUERY}}}} ${equation}$ for ${target}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )


# =========================================================================
# 6.13.4: Formula rearrangement
# Uses sym_engine to generate step-by-step rearrangement from expression
# trees. Steps follow the same patterns as 6.13.1-3 (learnable, consistent).
# All solve paths are precomputed at import time — zero runtime cost.
# =========================================================================

# Pre-build list of (formula, target_idx) pairs with valid solve paths
_FORMULA_TARGETS_WITH_PATHS: List[Tuple] = []


def _init_formula_paths():
    global _FORMULA_TARGETS_WITH_PATHS
    if _FORMULA_TARGETS_WITH_PATHS:
        return
    for f in FORMULA_BANK:
        for idx, diff in f.solve_difficulty.items():
            if diff >= 2:
                target_name = f.var_names[idx]
                path = get_cached_path(f.formula_id, target_name)
                if path:
                    _FORMULA_TARGETS_WITH_PATHS.append((f, idx, path))


@GeneratorRegistry.register("literal_formula_rearrange")
class LiteralFormulaRearrangeGenerator(_AdvLiteralBase):
    """6.13.4 — Rearrange real formulas using sym_engine solve paths."""

    @property
    def stage(self) -> str:
        return "6.13.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["literal_formula_rearrange"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        _init_formula_paths()

        formula, target_idx, solve_path = rng.choice(_FORMULA_TARGETS_WITH_PATHS)
        var_map, target_sym = randomize_formula_vars(formula, rng, target_idx)
        target_name = formula.var_names[target_idx]

        # Build equation display with mapped vars
        disp = formula.expression
        for i, name in enumerate(formula.var_names):
            disp = disp.replace(f"{{{i}}}", var_map[name])

        # Emit scratchpad steps from precomputed solve path
        step_pairs, answer = sym_emit_steps(solve_path, var_map, target_name)

        steps = tuple(
            _step(content, op) for content, op in step_pairs
        )

        question = f"{{{{SOLVE_QUERY}}}} ${disp}$ for ${target_sym}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )
