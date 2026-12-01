"""
Negative fraction generators (v2) for Stage 3.15.X.

This module provides config-driven generators for negative fraction operations,
following the V2 architecture pattern with pattern-based sign handling.

Generators:
- NegativeFractionAddSubGenerator: Negative fraction add/sub (3.15.1)
- NegativeFractionMulDivGenerator: Negative fraction mul/div (3.15.2)
- NegativeFractionMixedGenerator: All ops with negatives (3.15.3)
- NegativeFractionCompareGenerator: Negative fraction comparison (3.15.4)

CRITICAL SCRATCHPAD RULES:
- Use UTF-8 symbols: ×, ÷, −, → (from SCRATCH_* constants)
- Use `a/b` inline notation, NOT `\frac{a}{b}` LaTeX
- Use LaTeX for gcd/lcm: $\\gcd(a, b) = c$ and $\\text{lcm}(a, b) = c$
- ZERO natural language - pure math notation only
- Sign rules: (−) × (−) = (+), (−) × (+) = (−), etc.
"""

from __future__ import annotations

import random
from math import gcd
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.core.types import Domain
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_ARROW,
    SCRATCH_GCD,
    SCRATCH_LCM,
    SCRATCH_LT,
    SCRATCH_GT,
    SCRATCH_LE,
    SCRATCH_GE,
    SCRATCH_EQ,
    SCRATCH_NE,
    spin_times,
    spin_div,
    spin_div_between,
    spin_frac,
    spin_lt,
    spin_gt,
    spin_le,
    spin_ge,
    spin_eq,
    spin_ne,
)
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.config.types import StageConfig
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.reasoning.fractions import _cross_cancel


# =============================================================================
# Helper Functions
# =============================================================================


def lcm(a: int, b: int) -> int:
    """Compute least common multiple."""
    return abs(a * b) // gcd(a, b)


def simplify_fraction(num: int, den: int) -> Tuple[int, int]:
    """Reduce fraction to lowest terms, preserving sign on numerator."""
    if num == 0:
        return 0, 1
    g = gcd(abs(num), abs(den))
    # Ensure denominator is positive, sign on numerator
    if den < 0:
        num, den = -num, -den
    return num // g, den // g


def _fmt(n: int) -> str:
    """Format a number with commas for thousands."""
    from olympiad_data.core.digit_format import to_comma_format
    return to_comma_format(n)


def format_fraction(num: int, den: int) -> str:
    """Format a fraction as 'num/den' or just 'num' if den is 1."""
    if den == 1:
        return _fmt(num)
    return f"{_fmt(num)}/{_fmt(den)}"


def format_signed_fraction(num: int, den: int, negative: bool = False) -> str:
    """Format a fraction with sign. Uses UTF-8 minus for negative."""
    if negative or num < 0:
        return f"{SCRATCH_MINUS}{_fmt(abs(num))}/{_fmt(den)}"
    return f"{_fmt(num)}/{_fmt(den)}"


def _get_op_symbol(op: str) -> str:
    """Get the scratchpad symbol for an operation."""
    if op in ("+", "add"):
        return SCRATCH_PLUS
    elif op in ("-", "sub", "subtract"):
        return SCRATCH_MINUS
    elif op in ("*", "×", "mul", "multiply"):
        return SCRATCH_TIMES
    elif op in ("/", "÷", "div", "divide"):
        return SCRATCH_DIV
    return op


def _get_compare_symbol(op: str) -> str:
    """Get the comparison symbol."""
    mapping = {
        "<": SCRATCH_LT,
        ">": SCRATCH_GT,
        "<=": SCRATCH_LE,
        "≤": SCRATCH_LE,
        ">=": SCRATCH_GE,
        "≥": SCRATCH_GE,
        "=": SCRATCH_EQ,
        "==": SCRATCH_EQ,
        "!=": SCRATCH_NE,
        "≠": SCRATCH_NE,
    }
    return mapping.get(op, op)


def _spin_compare_op(op: str, rng: random.Random) -> str:
    """Get a spun comparison symbol for questions."""
    spinners = {
        "<": spin_lt,
        ">": spin_gt,
        "<=": spin_le,
        ">=": spin_ge,
        "=": spin_eq,
        "!=": spin_ne,
    }
    spinner = spinners.get(op)
    if spinner:
        return spinner(rng)
    return op


def _sign_str(sign: int) -> str:
    """Format sign as (+) or (−)."""
    return "(+)" if sign > 0 else "(−)"


# =============================================================================
# NegativeFractionAddSubGenerator (Stage 3.15.1)
# =============================================================================


class NegativeFractionAddSubGenerator(ProblemGenerator):
    """
    Generator for negative fraction addition/subtraction (Stage 3.15.1).

    Patterns covered:
    - neg_pos: (−a/b) + (c/d) or (−a/b) − (c/d)
    - pos_neg: (a/b) + (−c/d) or (a/b) − (−c/d)
    - neg_neg: (−a/b) + (−c/d) or (−a/b) − (−c/d)

    Scratchpad format follows spec:
    ```
    <|1|> −3/4 + 1/2
    <|2|> lcm(4, 2) = 4
    <|3|> −3/4 = −3/4
    <|4|> 1/2 = 2/4
    <|5|> = −3/4 + 2/4
    <|6|> = (−3 + 2)/4
    <|7|> = −1/4
    ```
    """

    def __init__(self, config: StageConfig):
        super().__init__()
        self._config = config

    @property
    def stage(self) -> str:
        return self._config.stage_id

    @property
    def domain(self) -> Domain:
        return self._config.domain

    @property
    def problem_types(self) -> List[str]:
        return [self._config.problem_type]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        """Generate a negative fraction addition/subtraction problem."""
        rng = _rng if _rng is not None else random.Random()

        params = self._config.get_params_for_difficulty(difficulty)
        denom_min = params["denom_min"]
        denom_max = params["denom_max"]
        sign_patterns = params["sign_patterns"]
        same_denom = params.get("same_denom", False)

        # Generate denominators
        d1 = rng.randint(denom_min, denom_max)
        d2 = d1 if same_denom else rng.randint(denom_min, denom_max)

        # Generate numerators (proper fractions: num < denom)
        n1 = rng.randint(1, d1 - 1) if d1 > 1 else 1
        n2 = rng.randint(1, d2 - 1) if d2 > 1 else 1

        # Choose sign pattern and operation
        sign_pattern = rng.choice(sign_patterns)
        op = rng.choice(["+", "-"])

        # Apply signs
        if sign_pattern == "neg_pos":
            sign1, sign2 = -1, 1
        elif sign_pattern == "pos_neg":
            sign1, sign2 = 1, -1
        else:  # neg_neg
            sign1, sign2 = -1, -1

        # Compute LCD and conversion
        lcd = lcm(d1, d2)
        mult1 = lcd // d1
        mult2 = lcd // d2
        conv_n1 = n1 * mult1 * sign1
        conv_n2 = n2 * mult2 * sign2

        # Compute result
        if op == "+":
            result_num = conv_n1 + conv_n2
        else:
            result_num = conv_n1 - conv_n2
        result_den = lcd

        # Simplify
        result_num_s, result_den_s = simplify_fraction(result_num, result_den)

        problem_data = {
            "n1": n1, "d1": d1, "sign1": sign1,
            "n2": n2, "d2": d2, "sign2": sign2,
            "op": op,
            "lcd": lcd,
            "mult1": mult1, "mult2": mult2,
            "conv_n1": conv_n1, "conv_n2": conv_n2,
            "result_num": result_num,
            "result_den": result_den,
            "result_num_s": result_num_s,
            "result_den_s": result_den_s,
            "needs_simplify": (abs(result_num) != abs(result_num_s) or result_den != result_den_s),
        }

        steps = self.generate_reasoning(problem_data)
        question_str = self._format_question(problem_data, rng)

        # Format answer
        if result_num_s == 0:
            answer = "0"
        else:
            answer = format_fraction(result_num_s, result_den_s)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${question_str}$?",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=result_num_s / result_den_s if result_den_s != 0 else 0.0,
        )

    def _format_question(self, problem_data: Dict[str, Any], rng: random.Random) -> str:
        """Format question with spun fraction notation."""
        n1, d1, sign1 = problem_data["n1"], problem_data["d1"], problem_data["sign1"]
        n2, d2, sign2 = problem_data["n2"], problem_data["d2"], problem_data["sign2"]
        op = problem_data["op"]

        # Use spin_frac for variety in questions
        frac1 = spin_frac(n1, d1, rng)
        frac2 = spin_frac(n2, d2, rng)

        # Add signs
        if sign1 < 0:
            frac1 = f"(-{frac1})"
        if sign2 < 0:
            frac2 = f"(-{frac2})"

        op_sym = "+" if op == "+" else "-"
        return f"{frac1} {op_sym} {frac2}"

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for negative fraction add/sub."""
        n1, d1, sign1 = problem_data["n1"], problem_data["d1"], problem_data["sign1"]
        n2, d2, sign2 = problem_data["n2"], problem_data["d2"], problem_data["sign2"]
        op = problem_data["op"]
        lcd = problem_data["lcd"]
        conv_n1, conv_n2 = problem_data["conv_n1"], problem_data["conv_n2"]
        result_num = problem_data["result_num"]
        result_den = problem_data["result_den"]
        result_num_s = problem_data["result_num_s"]
        result_den_s = problem_data["result_den_s"]
        needs_simplify = problem_data["needs_simplify"]

        op_sym = _get_op_symbol(op)

        # Format signed fractions
        frac1 = format_signed_fraction(n1, d1, sign1 < 0)
        frac2 = format_signed_fraction(n2, d2, sign2 < 0)

        steps = [
            ReasoningStep(content=f"{frac1} {op_sym} {frac2}", operation="setup"),
        ]

        # LCD step if different denominators
        if d1 != d2:
            steps.append(ReasoningStep(
                content=f"${SCRATCH_LCM}({_fmt(d1)}, {_fmt(d2)}) = {_fmt(lcd)}$",
                operation="lcm"
            ))
            # Show conversions
            mult1 = lcd // d1
            mult2 = lcd // d2
            steps.append(ReasoningStep(
                content=f"{frac1} = {format_fraction(conv_n1, lcd)}",
                operation="convert"
            ))
            steps.append(ReasoningStep(
                content=f"{frac2} = {format_fraction(conv_n2, lcd)}",
                operation="convert"
            ))

        # Combine step
        steps.append(ReasoningStep(
            content=f"= {format_fraction(conv_n1, lcd)} {op_sym} {format_fraction(conv_n2, lcd)}",
            operation="combine"
        ))

        # Operate on numerators
        steps.append(ReasoningStep(
            content=f"= ({_fmt(conv_n1)} {op_sym} {_fmt(conv_n2)})/{_fmt(lcd)}",
            operation="operate"
        ))

        # Result
        steps.append(ReasoningStep(
            content=f"= {format_fraction(result_num, result_den)}",
            operation="compute"
        ))

        # Simplify if needed
        if needs_simplify:
            if result_num == 0:
                # Special case for zero: 0/den = 0
                # Show simplification but gcd step would be confusing (gcd(0, den) = den)
                # So just show result and verify 0/1 is simplified
                steps.append(ReasoningStep(
                    content=f"= {format_fraction(result_num_s, result_den_s)}",
                    operation="simplify"
                ))
                # Verification: gcd(0, 1) = 1 (after simplification to 0/1)
                steps.append(ReasoningStep(
                    content=f"$\\gcd(0, 1) = 1$",
                    operation="verify"
                ))
            else:
                g = gcd(abs(result_num), result_den)
                steps.append(ReasoningStep(
                    content=f"$\\gcd({_fmt(abs(result_num))}, {_fmt(result_den)}) = {_fmt(g)}$",
                    operation="gcd"
                ))
                steps.append(ReasoningStep(
                    content=f"= {format_fraction(result_num_s, result_den_s)}",
                    operation="simplify"
                ))
        return tuple(steps)

    def validate(self, problem: Problem) -> bool:
        """Validate the generated problem."""
        return problem.numeric_answer is not None


# =============================================================================
# NegativeFractionMulDivGenerator (Stage 3.15.2)
# =============================================================================


class NegativeFractionMulDivGenerator(ProblemGenerator):
    """
    Generator for negative fraction multiplication/division (Stage 3.15.2).

    Shows sign rules explicitly:
    - (−) × (−) = (+)
    - (−) × (+) = (−)
    - (+) × (−) = (−)

    Scratchpad format:
    ```
    <|1|> −2/3 × −3/5
    <|2|> (−) × (−) = (+)
    <|3|> = (2 × 3)/(3 × 5)
    <|4|> = 6/15
    <|5|> gcd(6, 15) = 3
    <|6|> = 2/5
    ```
    """

    def __init__(self, config: StageConfig):
        super().__init__()
        self._config = config

    @property
    def stage(self) -> str:
        return self._config.stage_id

    @property
    def domain(self) -> Domain:
        return self._config.domain

    @property
    def problem_types(self) -> List[str]:
        return [self._config.problem_type]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        """Generate a negative fraction multiplication/division problem."""
        rng = _rng if _rng is not None else random.Random()

        params = self._config.get_params_for_difficulty(difficulty)
        denom_min = params["denom_min"]
        denom_max = params["denom_max"]
        sign_patterns = params["sign_patterns"]

        # Generate fractions
        n1 = rng.randint(1, denom_max - 1)
        d1 = rng.randint(denom_min, denom_max)
        n2 = rng.randint(1, denom_max - 1)
        d2 = rng.randint(denom_min, denom_max)

        # Choose operation and sign pattern
        is_multiplication = rng.random() < 0.5
        op = "×" if is_multiplication else "÷"
        sign_pattern = rng.choice(sign_patterns)

        # Apply signs
        if sign_pattern == "neg_pos":
            sign1, sign2 = -1, 1
        elif sign_pattern == "pos_neg":
            sign1, sign2 = 1, -1
        else:  # neg_neg
            sign1, sign2 = -1, -1

        # Result sign
        result_sign = sign1 * sign2

        # Compute result (absolute values)
        if is_multiplication:
            result_num = n1 * n2
            result_den = d1 * d2
        else:
            # Division: a/b ÷ c/d = a/b × d/c = (a*d)/(b*c)
            result_num = n1 * d2
            result_den = d1 * n2

        # Apply result sign and simplify
        result_num_signed = result_num * result_sign
        result_num_s, result_den_s = simplify_fraction(result_num_signed, result_den)

        problem_data = {
            "n1": n1, "d1": d1, "sign1": sign1,
            "n2": n2, "d2": d2, "sign2": sign2,
            "op": op,
            "result_sign": result_sign,
            "result_num": result_num,
            "result_den": result_den,
            "result_num_s": result_num_s,
            "result_den_s": result_den_s,
            "needs_simplify": (abs(result_num_signed) != abs(result_num_s) or result_den != result_den_s),
            "is_multiplication": is_multiplication,
        }

        steps = self.generate_reasoning(problem_data)
        question_str = self._format_question(problem_data, rng)

        # Format answer
        answer = format_fraction(result_num_s, result_den_s)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${question_str}$?",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=result_num_s / result_den_s if result_den_s != 0 else None,
        )

    def _format_question(self, problem_data: Dict[str, Any], rng: random.Random) -> str:
        """Format question with spun notation."""
        n1, d1, sign1 = problem_data["n1"], problem_data["d1"], problem_data["sign1"]
        n2, d2, sign2 = problem_data["n2"], problem_data["d2"], problem_data["sign2"]
        is_mul = problem_data["is_multiplication"]

        frac1 = spin_frac(n1, d1, rng)
        frac2 = spin_frac(n2, d2, rng)

        if sign1 < 0:
            frac1 = f"(-{frac1})"
        if sign2 < 0:
            frac2 = f"(-{frac2})"

        op_sym = spin_times(rng) if is_mul else spin_div_between(frac1, frac2, rng)
        return f"{frac1} {op_sym} {frac2}"

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps with sign rule."""
        n1, d1, sign1 = problem_data["n1"], problem_data["d1"], problem_data["sign1"]
        n2, d2, sign2 = problem_data["n2"], problem_data["d2"], problem_data["sign2"]
        op = problem_data["op"]
        result_sign = problem_data["result_sign"]
        result_num = problem_data["result_num"]
        result_den = problem_data["result_den"]
        result_num_s = problem_data["result_num_s"]
        result_den_s = problem_data["result_den_s"]
        needs_simplify = problem_data["needs_simplify"]
        is_mul = problem_data["is_multiplication"]

        frac1 = format_signed_fraction(n1, d1, sign1 < 0)
        frac2 = format_signed_fraction(n2, d2, sign2 < 0)
        op_sym = SCRATCH_TIMES if is_mul else SCRATCH_DIV

        steps = [
            ReasoningStep(content=f"{frac1} {op_sym} {frac2}", operation="setup"),
        ]

        # Division: show flip (invert and multiply)
        if not is_mul:
            if n2 == 1:
                reciprocal = _fmt(d2)
            else:
                reciprocal = f"{_fmt(d2)}/{_fmt(n2)}"
            steps.append(ReasoningStep(
                content=f"= {_fmt(n1)}/{_fmt(d1)} {SCRATCH_TIMES} {reciprocal}",
                operation="flip"
            ))

        # Cross-cancellation on absolute values
        if is_mul:
            cc_a, cc_b, cc_c, cc_d, cancel_steps = _cross_cancel(n1, d1, n2, d2)
        else:
            # Division after flip: n1/d1 × d2/n2
            cc_a, cc_b, cc_c, cc_d, cancel_steps = _cross_cancel(n1, d1, d2, n2)

        for g_val, orig_a, orig_b, sn1, sd1, sn2, sd2 in cancel_steps:
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(orig_a)}, {_fmt(orig_b)}) = {_fmt(g_val)}$ {SCRATCH_ARROW} {_fmt(sn1)}/{_fmt(sd1)} {SCRATCH_TIMES} {_fmt(sn2)}/{_fmt(sd2)}",
                operation="cross_cancel"
            ))

        # Multiply step with cancelled values
        cc_result_num = cc_a * cc_c
        cc_result_den = cc_b * cc_d

        steps.append(ReasoningStep(
            content=f"= ({_fmt(cc_a)} {SCRATCH_TIMES} {_fmt(cc_c)})/({_fmt(cc_b)} {SCRATCH_TIMES} {_fmt(cc_d)})",
            operation="multiply"
        ))

        # Apply sign to result
        signed_num = cc_result_num * result_sign
        steps.append(ReasoningStep(
            content=f"= {format_fraction(signed_num, cc_result_den)}",
            operation="compute"
        ))

        # Post-multiply simplification (residual factors)
        post_g = gcd(cc_result_num, cc_result_den) if cc_result_num > 0 else 1
        if post_g > 1:
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(cc_result_num)}, {_fmt(cc_result_den)}) = {_fmt(post_g)}$",
                operation="gcd"
            ))
            steps.append(ReasoningStep(
                content=f"= {format_fraction(result_num_s, result_den_s)}",
                operation="simplify"
            ))
        return tuple(steps)

    def validate(self, problem: Problem) -> bool:
        """Validate the generated problem."""
        return problem.numeric_answer is not None


# =============================================================================
# NegativeFractionMixedGenerator (Stage 3.15.3)
# =============================================================================


class NegativeFractionMixedGenerator(ProblemGenerator):
    """
    Generator for mixed negative fraction operations (Stage 3.15.3).

    Generates multi-step problems with 2-3 operations, following PEMDAS.
    Each operand has a configurable chance of being negative.
    """

    def __init__(self, config: StageConfig):
        super().__init__()
        self._config = config

    @property
    def stage(self) -> str:
        return self._config.stage_id

    @property
    def domain(self) -> Domain:
        return self._config.domain

    @property
    def problem_types(self) -> List[str]:
        return [self._config.problem_type]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        """Generate a mixed negative fraction problem."""
        rng = _rng if _rng is not None else random.Random()

        params = self._config.get_params_for_difficulty(difficulty)
        denom_min = params["denom_min"]
        denom_max = params["denom_max"]
        num_operations = params["num_operations"]
        negative_prob = params["negative_prob"]

        # Generate operands (num_operations + 1 fractions)
        fractions = []
        signs = []
        for _ in range(num_operations + 1):
            n = rng.randint(1, denom_max - 1)
            d = rng.randint(denom_min, denom_max)
            sign = -1 if rng.random() < negative_prob else 1
            fractions.append((n, d))
            signs.append(sign)

        # Guarantee at least one negative operand (this IS a negative fraction stage)
        if all(s > 0 for s in signs):
            signs[rng.randint(0, len(signs) - 1)] = -1

        # Generate operations (prioritize * and / for PEMDAS)
        ops = []
        for _ in range(num_operations):
            ops.append(rng.choice(["+", "-", "×", "÷"]))

        # Evaluate with PEMDAS
        result, steps_list = self._evaluate_pemdas(fractions, signs, ops)

        problem_data = {
            "fractions": fractions,
            "signs": signs,
            "ops": ops,
            "result_num": result[0],
            "result_den": result[1],
            "steps_list": steps_list,
        }

        steps = self.generate_reasoning(problem_data)
        question_str = self._format_question(fractions, signs, ops, rng)

        # Format answer
        result_num_s, result_den_s = simplify_fraction(result[0], result[1])
        if result_num_s == 0:
            answer = "0"
        else:
            answer = format_fraction(result_num_s, result_den_s)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${question_str}$?",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=result_num_s / result_den_s if result_den_s != 0 else 0.0,
        )

    def _format_question(
        self,
        fractions: List[Tuple[int, int]],
        signs: List[int],
        ops: List[str],
        rng: random.Random,
    ) -> str:
        """Format the multi-step question."""
        parts = []
        for i, (frac, sign) in enumerate(zip(fractions, signs)):
            n, d = frac
            frac_str = spin_frac(n, d, rng)
            if sign < 0:
                frac_str = f"(-{frac_str})"
            parts.append(frac_str)

            if i < len(ops):
                op = ops[i]
                if op == "×":
                    parts.append(spin_times(rng))
                elif op == "÷":
                    # Multi-term chain: the operand AFTER this one is not built
                    # yet, so pass everything rendered so far. Any inline `n/d`
                    # already in the expression is enough to rule out a bare
                    # `/` operator, which is where `2/5 / 5/10 x 2/11` came
                    # from.
                    parts.append(spin_div_between(" ".join(parts), "", rng))
                else:
                    parts.append(op)

        return " ".join(parts)

    def _evaluate_pemdas(
        self,
        fractions: List[Tuple[int, int]],
        signs: List[int],
        ops: List[str],
    ) -> Tuple[Tuple[int, int], List[Tuple[str, str]]]:
        """Evaluate expression with PEMDAS, returning result and typed steps.

        Returns (result, steps) where each step is (content, operation_type).
        Operation types: flip, cross_cancel, multiply, gcd, simplify, gcd_denom, lcd, convert, combine.
        """
        # Convert to signed fractions
        values = [(f[0] * s, f[1]) for f, s in zip(fractions, signs)]
        ops = list(ops)
        steps: List[Tuple[str, str]] = []

        # Phase 1: Handle × and ÷ (left to right)
        i = 0
        while i < len(ops):
            if ops[i] in ("×", "÷"):
                a_num, a_den = values[i]
                b_num, b_den = values[i + 1]

                sign_a = 1 if a_num >= 0 else -1
                sign_b = 1 if b_num >= 0 else -1
                result_sign = sign_a * sign_b
                abs_a_num = abs(a_num)
                abs_b_num = abs(b_num)

                if ops[i] == "÷":
                    # Show reciprocal flip
                    steps.append((
                        f"{format_fraction(abs_a_num, a_den)} {SCRATCH_TIMES} {format_fraction(b_den, abs_b_num)}",
                        "flip",
                    ))
                    # Cross-cancellation for division: n1/d1 × d2/n2
                    cc_a, cc_b, cc_c, cc_d, cancel_steps = _cross_cancel(abs_a_num, a_den, b_den, abs_b_num)
                else:
                    # Cross-cancellation for multiplication: n1/d1 × n2/d2
                    cc_a, cc_b, cc_c, cc_d, cancel_steps = _cross_cancel(abs_a_num, a_den, abs_b_num, b_den)

                # Emit cross-cancel steps (only when gcd > 1)
                for g_val, orig_a, orig_b, sn1, sd1, sn2, sd2 in cancel_steps:
                    steps.append((
                        f"${SCRATCH_GCD}({_fmt(orig_a)}, {_fmt(orig_b)}) = {_fmt(g_val)}$ {SCRATCH_ARROW} {_fmt(sn1)}/{_fmt(sd1)} {SCRATCH_TIMES} {_fmt(sn2)}/{_fmt(sd2)}",
                        "cross_cancel",
                    ))

                # Multiply using post-cancellation values
                cc_res_num = cc_a * cc_c
                cc_res_den = cc_b * cc_d

                if ops[i] == "÷":
                    steps.append((
                        f"({_fmt(cc_a)} {SCRATCH_TIMES} {_fmt(cc_c)})/({_fmt(cc_b)} {SCRATCH_TIMES} {_fmt(cc_d)}) = {format_fraction(cc_res_num, cc_res_den)}",
                        "multiply",
                    ))
                else:
                    steps.append((
                        f"({_fmt(cc_a)} {SCRATCH_TIMES} {_fmt(cc_c)})/({_fmt(cc_b)} {SCRATCH_TIMES} {_fmt(cc_d)}) = {format_fraction(cc_res_num, cc_res_den)}",
                        "multiply",
                    ))

                # Post-multiply simplification (residual factors after cross-cancel)
                post_g = gcd(cc_res_num, cc_res_den) if cc_res_num > 0 else 1
                if post_g > 1:
                    steps.append((f"${SCRATCH_GCD}({_fmt(cc_res_num)}, {_fmt(cc_res_den)}) = {_fmt(post_g)}$", "gcd"))
                    cc_res_num //= post_g
                    cc_res_den //= post_g

                # Apply sign and show result
                signed_num = cc_res_num * result_sign
                steps.append((f"= {format_fraction(signed_num, cc_res_den)}", "simplify"))

                values[i] = (signed_num, cc_res_den)
                del values[i + 1]
                del ops[i]
            else:
                i += 1

        # Phase 2: Handle + and − (left to right)
        while len(ops) > 0:
            a_num, a_den = values[0]
            b_num, b_den = values[1]
            op = ops[0]
            op_sym = _get_op_symbol(op)

            lcd_val = lcm(a_den, b_den)
            conv_a = a_num * (lcd_val // a_den)
            conv_b = b_num * (lcd_val // b_den)

            # Show decomposed LCD computation and conversions if denominators differ
            if a_den != b_den:
                # Step 1: GCD of denominators
                g_den = gcd(a_den, b_den)
                steps.append((f"${SCRATCH_GCD}({_fmt(a_den)}, {_fmt(b_den)}) = {_fmt(g_den)}$", "gcd_denom"))
                # Step 2: LCM derivation from GCD
                mult = a_den // g_den
                steps.append((f"${SCRATCH_LCM} = {_fmt(a_den)} {SCRATCH_TIMES} {_fmt(b_den // g_den)} = {_fmt(lcd_val)}$", "lcd"))
                # Step 3: Conversion lines
                if a_den != lcd_val:
                    steps.append((
                        f"{format_fraction(a_num, a_den)} {SCRATCH_ARROW} {format_fraction(conv_a, lcd_val)}",
                        "convert",
                    ))
                if b_den != lcd_val:
                    steps.append((
                        f"{format_fraction(b_num, b_den)} {SCRATCH_ARROW} {format_fraction(conv_b, lcd_val)}",
                        "convert",
                    ))

            # Combine
            if op == "+":
                res_num = conv_a + conv_b
            else:
                res_num = conv_a - conv_b
            res_den = lcd_val

            steps.append((
                f"{format_fraction(conv_a, lcd_val)} {op_sym} {format_fraction(conv_b, lcd_val)} = {format_fraction(res_num, res_den)}",
                "combine",
            ))

            # Simplify if needed
            res_num_s, res_den_s = simplify_fraction(res_num, res_den)
            if abs(res_num) != abs(res_num_s) or res_den != res_den_s:
                g = gcd(abs(res_num), res_den)
                steps.append((f"${SCRATCH_GCD}({_fmt(abs(res_num))}, {_fmt(res_den)}) = {_fmt(g)}$", "gcd"))
                steps.append((f"= {format_fraction(res_num_s, res_den_s)}", "simplify"))

            values[0] = (res_num_s, res_den_s)
            del values[1]
            del ops[0]

        return values[0], steps

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for multi-step problem."""
        fractions = problem_data["fractions"]
        signs = problem_data["signs"]
        ops = problem_data["ops"]
        typed_steps = problem_data["steps_list"]

        # Format setup
        parts = []
        for i, (frac, sign) in enumerate(zip(fractions, signs)):
            n, d = frac
            frac_str = format_signed_fraction(n, d, sign < 0)
            parts.append(frac_str)
            if i < len(ops):
                parts.append(_get_op_symbol(ops[i]))
        setup = " ".join(parts)

        steps = [ReasoningStep(content=setup, operation="setup")]

        for content, op_type in typed_steps:
            steps.append(ReasoningStep(content=content, operation=op_type))

        return tuple(steps)

    def validate(self, problem: Problem) -> bool:
        """Validate the generated problem."""
        return problem.numeric_answer is not None


# =============================================================================
# NegativeFractionCompareGenerator (Stage 3.15.4)
# =============================================================================


class NegativeFractionCompareGenerator(ProblemGenerator):
    """
    Generator for negative fraction comparison (Stage 3.15.4).

    Handles comparisons with special cases:
    - Negative vs positive: negative always less than positive
    - Both negative: compare magnitudes (larger magnitude = smaller value)
    - Both positive: normal cross-multiplication

    Answer states the relationship: "-2/3 < 1/4", "-2/3 > -3/4", etc.

    Scratchpad format:
    ```
    <|1|> −2/3 ? 1/4
    <|2|> (−) < (+)
    <|3|> −2/3 < 1/4
    ```
    """

    def __init__(self, config: StageConfig):
        super().__init__()
        self._config = config

    @property
    def stage(self) -> str:
        return self._config.stage_id

    @property
    def domain(self) -> Domain:
        return self._config.domain

    @property
    def problem_types(self) -> List[str]:
        return [self._config.problem_type]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        """Generate a negative fraction comparison problem."""
        rng = _rng if _rng is not None else random.Random()

        params = self._config.get_params_for_difficulty(difficulty)
        denom_min = params["denom_min"]
        denom_max = params["denom_max"]
        sign_patterns = params["sign_patterns"]

        # Generate fractions
        n1 = rng.randint(1, denom_max - 1)
        d1 = rng.randint(denom_min, denom_max)
        n2 = rng.randint(1, denom_max - 1)
        d2 = rng.randint(denom_min, denom_max)

        # Choose sign pattern
        sign_pattern = rng.choice(sign_patterns)

        # Apply signs
        if sign_pattern == "neg_pos":
            sign1, sign2 = -1, 1
        elif sign_pattern == "pos_neg":
            sign1, sign2 = 1, -1
        else:  # neg_neg
            sign1, sign2 = -1, -1

        # Determine actual relationship
        val1 = (n1 * sign1) / d1
        val2 = (n2 * sign2) / d2

        if val1 < val2:
            actual_rel = "<"
        elif val1 > val2:
            actual_rel = ">"
        else:
            actual_rel = "="

        problem_data = {
            "n1": n1, "d1": d1, "sign1": sign1,
            "n2": n2, "d2": d2, "sign2": sign2,
            "actual_rel": actual_rel,
        }

        steps = self.generate_reasoning(problem_data)

        # Format question - asking for the relationship
        frac1_q = spin_frac(n1, d1, rng)
        frac2_q = spin_frac(n2, d2, rng)
        if sign1 < 0:
            frac1_q = f"(-{frac1_q})"
        if sign2 < 0:
            frac2_q = f"(-{frac2_q})"

        question = rng.choice([
            f"Compare ${frac1_q}$ and ${frac2_q}$.",
            f"Order ${frac1_q}$ and ${frac2_q}$.",
            f"Which relation holds between ${frac1_q}$ and ${frac2_q}$?",
            f"Fill in the relation: ${frac1_q} ? {frac2_q}$.",
        ])

        # Answer states the relationship
        frac1_ans = format_signed_fraction(n1, d1, sign1 < 0)
        frac2_ans = format_signed_fraction(n2, d2, sign2 < 0)
        actual_sym = _get_compare_symbol(actual_rel)
        answer = f"{frac1_ans} {actual_sym} {frac2_ans}"

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={},
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for negative comparison."""
        n1, d1, sign1 = problem_data["n1"], problem_data["d1"], problem_data["sign1"]
        n2, d2, sign2 = problem_data["n2"], problem_data["d2"], problem_data["sign2"]
        actual_rel = problem_data["actual_rel"]

        frac1 = format_signed_fraction(n1, d1, sign1 < 0)
        frac2 = format_signed_fraction(n2, d2, sign2 < 0)
        actual_sym = _get_compare_symbol(actual_rel)

        steps = [
            ReasoningStep(content=f"{frac1} ? {frac2}", operation="setup"),
        ]

        # Different signs: simple case
        if sign1 != sign2:
            if sign1 < 0:
                steps.append(ReasoningStep(
                    content=f"(−) {SCRATCH_LT} (+)",
                    operation="sign_compare"
                ))
            else:
                steps.append(ReasoningStep(
                    content=f"(+) {SCRATCH_GT} (−)",
                    operation="sign_compare"
                ))
        # Both negative: compare magnitudes (larger magnitude = smaller value)
        elif sign1 < 0 and sign2 < 0:
            cross1 = n1 * d2
            cross2 = d1 * n2
            steps.append(ReasoningStep(
                content=f"|{_fmt(n1)}| {SCRATCH_TIMES} {_fmt(d2)} = {_fmt(cross1)}",
                operation="cross1"
            ))
            steps.append(ReasoningStep(
                content=f"{_fmt(d1)} {SCRATCH_TIMES} |{_fmt(n2)}| = {_fmt(cross2)}",
                operation="cross2"
            ))
            mag_rel = SCRATCH_GT if cross1 > cross2 else (SCRATCH_LT if cross1 < cross2 else SCRATCH_EQ)
            # Show magnitude comparison, then arrow to sign-reversed result
            reversed_rel = SCRATCH_LT if cross1 > cross2 else (SCRATCH_GT if cross1 < cross2 else SCRATCH_EQ)
            steps.append(ReasoningStep(
                content=f"{_fmt(cross1)} {mag_rel} {_fmt(cross2)}, (−) {SCRATCH_ARROW} {reversed_rel}",
                operation="magnitude"
            ))
        # Both positive: normal comparison
        else:
            cross1 = n1 * d2
            cross2 = d1 * n2
            steps.append(ReasoningStep(
                content=f"{_fmt(n1)} {SCRATCH_TIMES} {_fmt(d2)} = {_fmt(cross1)}",
                operation="cross1"
            ))
            steps.append(ReasoningStep(
                content=f"{_fmt(d1)} {SCRATCH_TIMES} {_fmt(n2)} = {_fmt(cross2)}",
                operation="cross2"
            ))
            rel = SCRATCH_GT if cross1 > cross2 else (SCRATCH_LT if cross1 < cross2 else SCRATCH_EQ)
            steps.append(ReasoningStep(
                content=f"{_fmt(cross1)} {rel} {_fmt(cross2)}",
                operation="compare"
            ))

        steps.append(ReasoningStep(
            content=f"{frac1} {actual_sym} {frac2}",
            operation="conclusion"
        ))

        return tuple(steps)

    def validate(self, problem: Problem) -> bool:
        """Validate comparison answer contains a relationship symbol."""
        if not problem.answer:
            return False
        # Answer should contain <, >, or =
        return any(sym in problem.answer for sym in ("<", ">", "=", SCRATCH_LT, SCRATCH_GT, SCRATCH_EQ))


# =============================================================================
# Registry-registered generator classes
# =============================================================================

from olympiad_data.generators.config.fraction_stages.negative import (
    NEGATIVE_FRACTION_ADD_SUB_CONFIG,
    NEGATIVE_FRACTION_MUL_DIV_CONFIG,
    NEGATIVE_FRACTION_MIXED_2OP_SMALL_CONFIG,
    NEGATIVE_FRACTION_MIXED_2OP_CONFIG,
    NEGATIVE_FRACTION_MIXED_3OP_CONFIG,
    NEGATIVE_FRACTION_COMPARISON_CONFIG,
)


@GeneratorRegistry.register("negative_fraction_add_sub", override=True)
class NegativeFractionAddSub3151(NegativeFractionAddSubGenerator):
    """Negative fraction addition/subtraction for Stage 3.15.1."""

    def __init__(self):
        super().__init__(NEGATIVE_FRACTION_ADD_SUB_CONFIG)


@GeneratorRegistry.register("negative_fraction_mul_div", override=True)
class NegativeFractionMulDiv3152(NegativeFractionMulDivGenerator):
    """Negative fraction multiplication/division for Stage 3.15.2."""

    def __init__(self):
        super().__init__(NEGATIVE_FRACTION_MUL_DIV_CONFIG)


@GeneratorRegistry.register("negative_fraction_mixed_2op_small", override=True)
class NegativeFractionMixed31531(NegativeFractionMixedGenerator):
    """Mixed negative fraction operations for Stage 3.15.3.1 (2-op, small denoms)."""

    def __init__(self):
        super().__init__(NEGATIVE_FRACTION_MIXED_2OP_SMALL_CONFIG)


@GeneratorRegistry.register("negative_fraction_mixed_2op", override=True)
class NegativeFractionMixed31532(NegativeFractionMixedGenerator):
    """Mixed negative fraction operations for Stage 3.15.3.2 (2-op, larger denoms)."""

    def __init__(self):
        super().__init__(NEGATIVE_FRACTION_MIXED_2OP_CONFIG)


@GeneratorRegistry.register("negative_fraction_mixed_3op", override=True)
class NegativeFractionMixed31533(NegativeFractionMixedGenerator):
    """Mixed negative fraction operations for Stage 3.15.3.3 (3-op)."""

    def __init__(self):
        super().__init__(NEGATIVE_FRACTION_MIXED_3OP_CONFIG)


@GeneratorRegistry.register("negative_fraction_compare", override=True)
class NegativeFractionCompare3154(NegativeFractionCompareGenerator):
    """Negative fraction comparison for Stage 3.15.4."""

    def __init__(self):
        super().__init__(NEGATIVE_FRACTION_COMPARISON_CONFIG)


__all__ = [
    # Base generators (configurable)
    "NegativeFractionAddSubGenerator",
    "NegativeFractionMulDivGenerator",
    "NegativeFractionMixedGenerator",
    "NegativeFractionCompareGenerator",
    # Registered generators
    "NegativeFractionAddSub3151",
    "NegativeFractionMulDiv3152",
    "NegativeFractionMixed31531",
    "NegativeFractionMixed31532",
    "NegativeFractionMixed31533",
    "NegativeFractionCompare3154",
]
