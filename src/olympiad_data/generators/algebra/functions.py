"""
Function generators for Stages 5.11 and 6.14.

Stage 5.11 (pre-algebra):
    5.11.1: Function notation/evaluation — f(x) = 2x+3, find f(5)
    5.11.2: Multi-variable functions — f(x,y) = 3x + 2y, find f(4,7)
    5.11.3: Domain restrictions — f(x) = 1/(x−3), excluded x?

Stage 6.14 (algebra):
    6.14.1: Composition — f(g(x)) with linear/polynomial
    6.14.2: Inverse (linear) — f(x) = 2x+3, find f⁻¹(x)
    6.14.3: Inverse (rational) — f(x) = (x+1)/(x−2), find f⁻¹(x)

All scratchpads are pure symbols. No NLP.
"""

from __future__ import annotations

import random
from fractions import Fraction
from typing import List

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_ARROW,
)
from olympiad_data.generators.algebra.formula_bank import pick_variables

__all__ = [
    "FuncNotationGenerator",
    "FuncMultiVarGenerator",
    "FuncDomainGenerator",
    "FuncCompositionGenerator",
    "FuncInverseLinearGenerator",
    "FuncInverseRationalGenerator",
]


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _fmt(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{abs(n):,}"
    return f"{n:,}"


def _signed(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{_fmt(abs(n))}"
    return _fmt(n)


def _build_linear(a: int, b: int, var: str) -> str:
    """Build ax + b display string."""
    if a == 1:
        s = var
    elif a == -1:
        s = f"{SCRATCH_MINUS}{var}"
    else:
        s = f"{_fmt(a)}{var}"
    if b == 0:
        return s
    elif b > 0:
        return f"{s} {SCRATCH_PLUS} {_fmt(b)}"
    else:
        return f"{s} {SCRATCH_MINUS} {_fmt(abs(b))}"


class _FuncBase(ProblemGenerator):
    def generate_reasoning(self, problem_data):
        return ()


def _select_problem_type(rng: random.Random, requested: str | None, problem_types: List[str]) -> str:
    if requested in problem_types:
        return requested
    return rng.choice(problem_types)


# =========================================================================
# 5.11.1: Function notation and evaluation
# f(x) = ax + b, find f(c)
# f(x) = ax² + bx + c, find f(d)
# =========================================================================

@GeneratorRegistry.register("func_notation")
class FuncNotationGenerator(_FuncBase):
    """5.11.1 — Function notation and evaluation."""

    @property
    def stage(self) -> str:
        return "5.11.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["func_notation"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        # Pick function name and variable
        func_names = list("fghFGH") + ["φ", "α", "β"]
        fn = rng.choice(func_names)
        xvar = rng.choice(list("xyztnk"))

        use_quad = rng.random() < 0.3

        if use_quad:
            a = rng.randint(1, 5) * rng.choice([-1, 1])
            b = rng.randint(-9, 9)
            c = rng.randint(-9, 9)
            val = rng.randint(-5, 5)
            result = a * val * val + b * val + c

            # Build display
            terms = []
            if a == 1:
                terms.append(f"{xvar}²")
            elif a == -1:
                terms.append(f"{SCRATCH_MINUS}{xvar}²")
            else:
                terms.append(f"{_fmt(a)}{xvar}²")

            if b != 0:
                if b > 0:
                    terms.append(f"{SCRATCH_PLUS} {_fmt(b)}{xvar}" if b != 1 else f"{SCRATCH_PLUS} {xvar}")
                elif b == -1:
                    terms.append(f"{SCRATCH_MINUS} {xvar}")
                else:
                    terms.append(f"{SCRATCH_MINUS} {_fmt(abs(b))}{xvar}")

            if c != 0:
                if c > 0:
                    terms.append(f"{SCRATCH_PLUS} {_fmt(c)}")
                else:
                    terms.append(f"{SCRATCH_MINUS} {_fmt(abs(c))}")

            expr = " ".join(terms)

            steps = []
            steps.append(_step(f"{fn}({_signed(val)}) = {expr.replace(xvar, f'({_signed(val)})')}", "substitute"))
            v2 = val * val
            av2 = a * v2
            bv = b * val
            steps.append(_step(f"{xvar}² = {_fmt(v2)}", "square"))
            if abs(a) != 1:
                steps.append(_step(f"{_fmt(a)} {SCRATCH_TIMES} {_fmt(v2)} = {_signed(av2)}", "multiply"))
            if b != 0 and abs(b) != 1:
                steps.append(_step(f"{_fmt(b)} {SCRATCH_TIMES} {_signed(val)} = {_signed(bv)}", "multiply"))
            parts = [_signed(av2)]
            if bv > 0:
                parts.append(f"{SCRATCH_PLUS} {_fmt(bv)}")
            elif bv < 0:
                parts.append(f"{SCRATCH_MINUS} {_fmt(abs(bv))}")
            if c > 0:
                parts.append(f"{SCRATCH_PLUS} {_fmt(c)}")
            elif c < 0:
                parts.append(f"{SCRATCH_MINUS} {_fmt(abs(c))}")
            steps.append(_step(f"{' '.join(parts)} = {_signed(result)}", "sum"))

        else:
            a = rng.randint(1, 9) * rng.choice([-1, 1])
            b = rng.randint(-9, 9)
            val = rng.randint(-10, 10)
            result = a * val + b
            expr = _build_linear(a, b, xvar)

            steps = []
            steps.append(_step(f"{fn}({_signed(val)}) = {_build_linear(a, b, f'({_signed(val)})')}", "substitute"))
            av = a * val
            if abs(a) != 1:
                steps.append(_step(f"{_fmt(a)} {SCRATCH_TIMES} {_signed(val)} = {_signed(av)}", "multiply"))
            if b != 0:
                op = SCRATCH_PLUS if b > 0 else SCRATCH_MINUS
                steps.append(_step(f"{_signed(av)} {op} {_fmt(abs(b))} = {_signed(result)}", "add"))
            else:
                steps.append(_step(f"= {_signed(result)}", "result"))

        question = f"{{{{COMPUTE_QUERY}}}} ${fn}({xvar}) = {expr}$, ${fn}({_signed(val)})$?"
        answer = _signed(result)

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=float(result),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )


# =========================================================================
# 5.11.2: Multi-variable functions
# f(x, y) = ax + by + c, find f(p, q)
# =========================================================================

@GeneratorRegistry.register("func_multi_var")
class FuncMultiVarGenerator(_FuncBase):
    """5.11.2 — Multi-variable function evaluation."""

    @property
    def stage(self) -> str:
        return "5.11.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["func_multi_var"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        func_names = list("fghFGH")
        fn = rng.choice(func_names)
        xvar, yvar = rng.sample(list("xyzstuvw"), 2)

        a = rng.randint(1, 9) * rng.choice([-1, 1])
        b = rng.randint(1, 9) * rng.choice([-1, 1])
        c = rng.randint(-9, 9)

        x_val = rng.randint(-8, 8)
        y_val = rng.randint(-8, 8)
        result = a * x_val + b * y_val + c

        # Build expression
        expr_parts = [_build_linear(a, 0, xvar)]
        if b > 0:
            expr_parts.append(f"{SCRATCH_PLUS} {_build_linear(b, 0, yvar)}")
        else:
            expr_parts.append(f"{SCRATCH_MINUS} {_build_linear(abs(b), 0, yvar)}")
        if c != 0:
            if c > 0:
                expr_parts.append(f"{SCRATCH_PLUS} {_fmt(c)}")
            else:
                expr_parts.append(f"{SCRATCH_MINUS} {_fmt(abs(c))}")
        expr = " ".join(expr_parts)

        ax = a * x_val
        by = b * y_val

        steps = []
        sub_parts = [f"{_signed(a)} {SCRATCH_TIMES} {_signed(x_val)}"]
        sub_parts.append(f"{SCRATCH_PLUS if b > 0 else SCRATCH_MINUS} {_fmt(abs(b))} {SCRATCH_TIMES} {_signed(y_val)}")
        if c != 0:
            sub_parts.append(f"{SCRATCH_PLUS if c > 0 else SCRATCH_MINUS} {_fmt(abs(c))}")
        steps.append(_step(f"{fn}({_signed(x_val)}, {_signed(y_val)}) = {' '.join(sub_parts)}", "substitute"))
        steps.append(_step(f"{_signed(a)} {SCRATCH_TIMES} {_signed(x_val)} = {_signed(ax)}", "multiply"))
        steps.append(_step(f"{_signed(b)} {SCRATCH_TIMES} {_signed(y_val)} = {_signed(by)}", "multiply"))
        summands = [_signed(ax)]
        if by >= 0:
            summands.append(f"{SCRATCH_PLUS} {_fmt(by)}")
        else:
            summands.append(f"{SCRATCH_MINUS} {_fmt(abs(by))}")
        if c != 0:
            if c > 0:
                summands.append(f"{SCRATCH_PLUS} {_fmt(c)}")
            else:
                summands.append(f"{SCRATCH_MINUS} {_fmt(abs(c))}")
        steps.append(_step(f"{' '.join(summands)} = {_signed(result)}", "sum"))

        question = f"{{{{COMPUTE_QUERY}}}} ${fn}({xvar}, {yvar}) = {expr}$, ${fn}({_signed(x_val)}, {_signed(y_val)})$?"
        answer = _signed(result)

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=float(result),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )


# =========================================================================
# 5.11.3: Domain restrictions
# f(x) = a/(x − b) → x ≠ b
# f(x) = a/(x² − b²) → x ≠ ±b
# f(x) = √(x − a) → x ≥ a
# =========================================================================

@GeneratorRegistry.register("func_domain")
class FuncDomainGenerator(_FuncBase):
    """5.11.3 — Function domain restrictions."""

    @property
    def stage(self) -> str:
        return "5.11.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "func_domain_simple_positive",
            "func_domain_simple_negative",
            "func_domain_simple_boundary",
            "func_domain_squared_small",
            "func_domain_squared_boundary",
            "func_domain_sqrt_positive",
            "func_domain_sqrt_negative",
            "func_domain_sqrt_zero",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)

        fn = rng.choice(list("fghFGH"))
        xvar = rng.choice(list("xyzt"))

        if "squared" in problem_type:
            pattern = "squared_denom"
        elif "sqrt" in problem_type:
            pattern = "sqrt"
        else:
            pattern = "simple_denom"
        steps = []

        if pattern == "simple_denom":
            a = rng.randint(1, 9)
            if "boundary" in problem_type:
                b = rng.choice([-100, -99, -10, -1, 1, 9, 10, 99, 100])
            elif "negative" in problem_type:
                b = -rng.randint(1, 12)
            else:
                b = rng.randint(1, 12)
            if b > 0:
                denom = f"{xvar} {SCRATCH_MINUS} {_fmt(b)}"
            else:
                denom = f"{xvar} {SCRATCH_PLUS} {_fmt(abs(b))}"
            expr = f"{_fmt(a)}/({denom})"
            steps.append(_step(f"{denom} = 0", "set_denom_zero"))
            steps.append(_step(f"{xvar} = {_signed(b)}", "solve"))
            steps.append(_step(f"{xvar} ≠ {_signed(b)}", "exclude"))
            answer = f"{xvar} ≠ {_signed(b)}"

        elif pattern == "squared_denom":
            a = rng.randint(1, 5)
            b = rng.choice([1, 2, 3, 9, 10, 99, 100]) if "boundary" in problem_type else rng.randint(1, 9)
            expr = f"{_fmt(a)}/({xvar}² {SCRATCH_MINUS} {_fmt(b * b)})"
            steps.append(_step(f"{xvar}² {SCRATCH_MINUS} {_fmt(b * b)} = 0", "set_denom_zero"))
            steps.append(_step(f"{xvar}² = {_fmt(b * b)}", "isolate"))
            steps.append(_step(f"{xvar} = ±{_fmt(b)}", "solve"))
            steps.append(_step(f"{xvar} ≠ {_fmt(b)}, {xvar} ≠ {SCRATCH_MINUS}{_fmt(b)}", "exclude"))
            answer = f"{xvar} ≠ ±{_fmt(b)}"

        else:  # sqrt
            if "zero" in problem_type:
                b = 0
            elif "negative" in problem_type:
                b = -rng.randint(1, 12)
            else:
                b = rng.randint(1, 12)
            if b > 0:
                inner = f"{xvar} {SCRATCH_MINUS} {_fmt(b)}"
            else:
                inner = f"{xvar} {SCRATCH_PLUS} {_fmt(abs(b))}"
            expr = f"√({inner})"
            steps.append(_step(f"{inner} ≥ 0", "constraint"))
            steps.append(_step(f"{xvar} ≥ {_signed(b)}", "solve"))
            answer = f"{xvar} ≥ {_signed(b)}"

        question = f"{{{{DOMAIN_QUERY}}}} ${fn}({xvar}) = {expr}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=problem_type,
            spin_slots={"DOMAIN_QUERY": "DOMAIN_QUERY"},
        )


# =========================================================================
# 6.14.1: Function composition
# f(g(x)) where f and g are linear/quadratic
# =========================================================================

@GeneratorRegistry.register("func_composition")
class FuncCompositionGenerator(_FuncBase):
    """6.14.1 — Function composition f(g(x))."""

    @property
    def stage(self) -> str:
        return "6.14.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["func_composition"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        xvar = rng.choice(list("xyz"))

        # f(x) = ax + b, g(x) = cx + d
        a = rng.randint(1, 5) * rng.choice([-1, 1])
        b = rng.randint(-9, 9)
        c = rng.randint(1, 5) * rng.choice([-1, 1])
        d = rng.randint(-9, 9)

        val = rng.randint(-5, 5)

        # g(val) = c*val + d
        g_val = c * val + d
        # f(g(val)) = a*(c*val+d) + b = a*g_val + b
        result = a * g_val + b

        f_expr = _build_linear(a, b, xvar)
        g_expr = _build_linear(c, d, xvar)

        steps = []
        steps.append(_step(f"g({_signed(val)}) = {_build_linear(c, d, f'({_signed(val)})')}", "inner"))
        steps.append(_step(f"g({_signed(val)}) = {_signed(g_val)}", "compute"))
        steps.append(_step(f"f({_signed(g_val)}) = {_build_linear(a, b, f'({_signed(g_val)})')}", "outer"))
        steps.append(_step(f"f(g({_signed(val)})) = {_signed(result)}", "compute"))

        question = f"{{{{COMPUTE_QUERY}}}} $f({xvar}) = {f_expr}$, $g({xvar}) = {g_expr}$, $f(g({_signed(val)}))$?"
        answer = _signed(result)

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=float(result),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )


# =========================================================================
# 6.14.2: Function inverse (linear)
# f(x) = ax + b → f⁻¹(x) = (x − b)/a
# =========================================================================

@GeneratorRegistry.register("func_inverse_linear")
class FuncInverseLinearGenerator(_FuncBase):
    """6.14.2 — Inverse of linear functions."""

    @property
    def stage(self) -> str:
        return "6.14.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["func_inverse_linear"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        xvar = rng.choice(list("xyz"))
        # The swap variable is scratch-only (never shown in the question), so it
        # must be a deterministic partner of the input letter — conventionally y,
        # or x when the input is already y. Do NOT randomize it, or the trace
        # becomes unguessable from f(xvar).
        yvar = "y" if xvar != "y" else "x"

        a = rng.randint(1, 9) * rng.choice([-1, 1])
        while a == 0:
            a = rng.randint(1, 9) * rng.choice([-1, 1])
        b = rng.randint(-9, 9)

        f_expr = _build_linear(a, b, xvar)

        steps = []
        # Step 1: swap x and y
        steps.append(_step(f"{xvar} = {_build_linear(a, b, yvar)}", "swap"))
        # Step 2: isolate y. When b == 0 there is no constant term to move, so
        # this step is a pure no-op that restates the swap line byte-for-byte
        # (e.g. "z = 9y" → "z = 9y"). Skip it and go straight to the coefficient.
        if b > 0:
            steps.append(_step(f"{xvar} {SCRATCH_MINUS} {_fmt(b)} = {_fmt(a)}{yvar}", "subtract"))
        elif b < 0:
            steps.append(_step(f"{xvar} {SCRATCH_PLUS} {_fmt(abs(b))} = {_fmt(a)}{yvar}", "add"))

        if abs(a) != 1:
            if b == 0:
                inv_expr = f"{xvar}/{_fmt(a)}"
            else:
                inv_expr = f"({xvar} {SCRATCH_MINUS} {_signed(b)})/{_fmt(a)}" if b > 0 else f"({xvar} {SCRATCH_PLUS} {_fmt(abs(b))})/{_fmt(a)}"
            steps.append(_step(f"{yvar} = {inv_expr}", "divide"))
        else:
            if a == 1:
                if b == 0:
                    inv_expr = xvar
                elif b > 0:
                    inv_expr = f"{xvar} {SCRATCH_MINUS} {_fmt(b)}"
                else:
                    inv_expr = f"{xvar} {SCRATCH_PLUS} {_fmt(abs(b))}"
            else:  # a == -1
                if b == 0:
                    inv_expr = f"{SCRATCH_MINUS}{xvar}"
                elif b > 0:
                    inv_expr = f"{SCRATCH_MINUS}{xvar} {SCRATCH_PLUS} {_fmt(b)}"
                else:
                    inv_expr = f"{SCRATCH_MINUS}{xvar} {SCRATCH_MINUS} {_fmt(abs(b))}"
            steps.append(_step(f"{yvar} = {inv_expr}", "result"))

        # Final: f⁻¹(x) = inv_expr
        steps.append(_step(f"f⁻¹({xvar}) = {inv_expr}", "result"))

        question = rng.choice(
            (
                "{{{{INVERSE_QUERY}}}} $f({x}) = {expr}$?",
                "Find the inverse function for $f({x}) = {expr}$.",
                "Solve for the input and write $f⁻¹({x})$ when $f({x}) = {expr}$.",
                "Swap variables, isolate the input, and invert $f({x}) = {expr}$.",
                "Determine $f⁻¹({x})$ for the linear rule $f({x}) = {expr}$.",
                "What is the inverse of the affine function $f({x}) = {expr}$?",
            )
        ).format(x=xvar, expr=f_expr)
        answer = f"f⁻¹({xvar}) = {inv_expr}"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"INVERSE_QUERY": "INVERSE_QUERY"},
        )


# =========================================================================
# 6.14.3: Function inverse (rational)
# f(x) = (x + a)/(x + b) → swap, cross multiply, collect, solve
# =========================================================================

@GeneratorRegistry.register("func_inverse_rational")
class FuncInverseRationalGenerator(_FuncBase):
    """6.14.3 — Inverse of rational functions."""

    @property
    def stage(self) -> str:
        return "6.14.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "func_inverse_rational_general",
            "func_inverse_rational_zero_num_shift",
            "func_inverse_rational_zero_den_shift",
            "func_inverse_rational_negative_shift",
            "func_inverse_rational_boundary_shift",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)

        xvar = rng.choice(list("xyz"))
        # Swap variable is scratch-only — deterministic partner of the input so
        # the trace stays knowable from f(xvar). See 6.14.2 for rationale.
        yvar = "y" if xvar != "y" else "x"

        # f(x) = (x + a) / (x + b), a ≠ b for valid inverse
        if problem_type == "func_inverse_rational_zero_num_shift":
            a = 0
            b = rng.choice([-10, -1, 1, 10])
        elif problem_type == "func_inverse_rational_zero_den_shift":
            a = rng.choice([-10, -1, 1, 10])
            b = 0
        elif problem_type == "func_inverse_rational_negative_shift":
            a = -rng.choice([1, 9, 10])
            b = -rng.choice([2, 10, 99])
        elif problem_type == "func_inverse_rational_boundary_shift":
            a = rng.choice([-100, -99, 99, 100])
            b = rng.choice([-10, -1, 1, 10, 999, 1000])
        else:
            a = rng.randint(-7, 7)
            b = rng.randint(-7, 7)
        while b == a:
            b = rng.randint(-7, 7)

        def _plus_term(var, n):
            if n == 0:
                return var
            elif n > 0:
                return f"{var} {SCRATCH_PLUS} {_fmt(n)}"
            else:
                return f"{var} {SCRATCH_MINUS} {_fmt(abs(n))}"

        num = _plus_term(xvar, a)
        den = _plus_term(xvar, b)
        f_expr = f"({num})/({den})"

        steps = []
        # Step 1: swap
        num_y = _plus_term(yvar, a)
        den_y = _plus_term(yvar, b)
        steps.append(_step(f"{xvar} = ({num_y})/({den_y})", "swap"))

        # Step 2: cross multiply
        steps.append(_step(f"{xvar}({den_y}) = {num_y}", "cross_multiply"))

        # Step 3: distribute
        steps.append(_step(f"{xvar}{yvar} {SCRATCH_PLUS} {_signed(b)}{xvar} = {yvar} {SCRATCH_PLUS} {_signed(a)}", "distribute"))

        # Step 4: collect y terms
        steps.append(_step(f"{xvar}{yvar} {SCRATCH_MINUS} {yvar} = {_signed(a)} {SCRATCH_MINUS} {_signed(b)}{xvar}", "collect"))

        # Step 5: factor out y
        steps.append(_step(f"{yvar}({xvar} {SCRATCH_MINUS} 1) = {_signed(a)} {SCRATCH_MINUS} {_signed(b)}{xvar}", "factor"))

        # Step 6: divide
        inv_expr = f"({_signed(a)} {SCRATCH_MINUS} {_signed(b)}{xvar})/({xvar} {SCRATCH_MINUS} 1)"
        steps.append(_step(f"{yvar} = {inv_expr}", "divide"))

        steps.append(_step(f"f⁻¹({xvar}) = {inv_expr}", "result"))

        question = f"{{{{INVERSE_QUERY}}}} $f({xvar}) = {f_expr}$?"
        answer = f"f⁻¹({xvar}) = {inv_expr}"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=problem_type,
            spin_slots={"INVERSE_QUERY": "INVERSE_QUERY"},
        )
