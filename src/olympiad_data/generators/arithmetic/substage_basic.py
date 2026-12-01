"""
Sub-stage specific generators for Stages 2a-2e and 2j-2m.

DEPRECATED: Most generators in this file have been replaced by v2 implementations
in their respective *_v2.py modules. The stub classes below remain for backward
compatibility but raise DeprecationWarning on instantiation.

Active generators (no v2 replacement yet):
- NegativeMixed2zb: Negative mixed operations (2-3 digits)
- PemdasNegative2zc: PEMDAS with negatives (1-2 digit operands)
- NegativeMixed2zd: Negative mixed operations (4-5 digits)
- NegativeMixed2ze: Negative mixed operations (6-7 digits)
- PemdasNegative2zf: PEMDAS with negatives (3-4 digit operands)
- PemdasNegative2zg: PEMDAS with negatives (5-6 digit operands)

For new code, use the v2 generators:
- addition_v2.py: AdditionGenerator, Addition2aV2, Addition2fV2, Addition2hV2
- subtraction_v2.py: SubtractionGenerator, Subtraction2bV2, Subtraction2gV2, Subtraction2iV2
- multiplication_v2.py: MultiplicationGenerator, Multiplication2*V2
- division_v2.py: DivisionGenerator, Division2*V2
- modulus_v2.py: ModulusGenerator, ModulusGenerator2e
- comparison_v2.py: ComparisonGenerator, Comparison2*
- mixed_v2.py: MixedOpsGenerator, MixedAddSub2n, MixedAllOps2*
- negative_v2.py: NegativeAddSubGenerator, NegativeMulDivGenerator, NegativeComparisonGenerator
"""

import random
import warnings
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.generators.base import (
    Domain,
    Problem,
    ProblemGenerator,
    ReasoningStep,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.digit_format import format_answer

# Re-export symbols used by v2 modules
from olympiad_data.core.symbol_spin import (
    long_division_digit_line,
    spin_times,
    spin_div,
    spin_mod,
    spin_lt,
    spin_gt,
    spin_le,
    spin_ge,
    spin_eq,
    spin_ne,
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MOD,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
)
from olympiad_data.generators.reasoning.arithmetic import (
    PlaceValueMultiplicationStrategy,
    DistributiveStrategy,
    _compute_carry_pattern,
    _compute_borrow_pattern,
)


# =============================================================================
# Comparison Constants (used by v2 modules)
# =============================================================================

COMPARISON_EVAL = {
    "lt": lambda a, b: a < b,
    "gt": lambda a, b: a > b,
    "le": lambda a, b: a <= b,
    "ge": lambda a, b: a >= b,
    "eq": lambda a, b: a == b,
    "ne": lambda a, b: a != b,
}

COMPARISON_SPINNERS = {
    "lt": spin_lt,
    "gt": spin_gt,
    "le": spin_le,
    "ge": spin_ge,
    "eq": spin_eq,
    "ne": spin_ne,
}

COMPARISON_OPS_KEYS = list(COMPARISON_EVAL.keys())

# Legacy: COMPARISON_OPS for backward compatibility
COMPARISON_OPS = {
    "<": lambda a, b: a < b,
    ">": lambda a, b: a > b,
    "<=": lambda a, b: a <= b,
    ">=": lambda a, b: a >= b,
    "=": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
}


# =============================================================================
# Helper Functions (used by v2 modules)
# =============================================================================

def _make_long_division_steps(
    dividend: int, divisor: int, quotient: int
) -> Tuple[ReasoningStep, ...]:
    """
    Generate long division scratchpad steps.

    Format for each step:
        $current / divisor = digit$, $divisor * digit = product$, $current - product = remainder$

    Used by mixed_v2.py for division reasoning traces.
    """
    steps = []

    dividend_fmt = format_answer(dividend)
    divisor_fmt = format_answer(divisor)
    quotient_fmt = format_answer(quotient)

    steps.append(ReasoningStep(
        content=f"${dividend_fmt} {SCRATCH_DIV} {divisor_fmt}$",
        operation="setup"
    ))

    dividend_str = str(dividend)
    current = 0
    remaining_digits = list(dividend_str)

    while remaining_digits:
        while current < divisor and remaining_digits:
            current = current * 10 + int(remaining_digits.pop(0))

        if current < divisor:
            break

        q_digit = current // divisor
        product = divisor * q_digit
        remainder = current - product

        current_fmt = format_answer(current)
        product_fmt = format_answer(product)
        remainder_fmt = format_answer(remainder)

        step_content = long_division_digit_line(current_fmt, divisor_fmt, q_digit, product_fmt, remainder_fmt)
        steps.append(ReasoningStep(content=step_content, operation="divide"))

        current = remainder

    steps.append(ReasoningStep(content=f"$= {quotient_fmt}$", operation="result"))

    return tuple(steps)


def _format_negative(n: int) -> str:
    """
    Format a number with UTF-8 minus sign for negatives.

    Used by negative operation generators for consistent formatting.
    """
    if n < 0:
        return f"\u2212{format_answer(abs(n))}"
    return format_answer(n)


def _make_negative_mul_steps(a_signed: int, b_signed: int, result: int, sign_rule_str: str) -> Tuple[ReasoningStep, ...]:
    """Build full multiplication scratchpad for negative numbers.

    Args:
        a_signed: First operand (with sign)
        b_signed: Second operand (with sign)
        result: Product (with sign)
        sign_rule_str: Sign rule string like "$(−) × (−) = (+)$"

    Returns:
        Tuple of ReasoningStep showing full multiplication decomposition
    """
    # Format signed operands
    a_fmt = _format_negative(a_signed)
    b_fmt = _format_negative(b_signed)
    result_fmt = _format_negative(result)

    # Get absolute values for multiplication
    abs_a = abs(a_signed)
    abs_b = abs(b_signed)
    abs_result = abs(result)

    # Choose strategy based on operand sizes
    if abs_a < 100 and abs_b < 100:
        # Use distributive strategy for smaller numbers
        strategy = DistributiveStrategy()
    else:
        # Use place value strategy for larger numbers (3+ digits)
        strategy = PlaceValueMultiplicationStrategy()

    # Generate multiplication steps with absolute values
    mul_steps = strategy.generate_steps({
        "a": abs_a,
        "b": abs_b,
        "result": abs_result
    })

    # Build full step sequence:
    # 1. Setup (with signs)
    setup_step = ReasoningStep(content=f"${a_fmt} {SCRATCH_TIMES} {b_fmt}$", operation="setup")

    # 2. Sign rule
    sign_rule_step = ReasoningStep(content=sign_rule_str, operation="sign_rule")

    # 3. Absolute value restatement
    abs_a_fmt = format_answer(abs_a)
    abs_b_fmt = format_answer(abs_b)
    abs_restatement = ReasoningStep(
        content=f"$= {abs_a_fmt} {SCRATCH_TIMES} {abs_b_fmt}$",
        operation="abs_restatement"
    )

    # 4. Multiplication steps (skip the strategy's setup step and final result)
    strategy_steps = mul_steps[1:-1]

    # 5. Final result with correct sign
    final_step = ReasoningStep(content=f"$= {result_fmt}$", operation="result")

    return (setup_step, sign_rule_step, abs_restatement) + strategy_steps + (final_step,)


def _make_negative_addsub_steps(a: int, b: int, op: str) -> Tuple[ReasoningStep, ...]:
    """Build add/sub scratchpad for negative numbers with carry/borrow masks.

    Determines the underlying unsigned operation from the magnitudes:
    - If |result| == |a| + |b|: underlying addition → carry mask
    - Otherwise: underlying subtraction → borrow mask

    Args:
        a: First operand (signed)
        b: Second operand (signed)
        op: "add" or "sub"
    """
    result = (a + b) if op == "add" else (a - b)
    a_fmt = _format_negative(a)
    b_fmt = _format_negative(b)
    result_fmt = _format_negative(result)

    scratch_op = SCRATCH_PLUS if op == "add" else SCRATCH_MINUS

    steps = [ReasoningStep(content=f"${a_fmt} {scratch_op} {b_fmt}$", operation="setup")]

    # Sign simplification: a - (-b) → a + |b|
    if op == "sub" and b < 0:
        steps.append(ReasoningStep(
            content=f"${a_fmt} + {format_answer(abs(b))}$",
            operation="sign_simplify"
        ))

    # Determine carry or borrow from magnitudes
    mag_a, mag_b = abs(a), abs(b)
    abs_result = abs(result)

    if abs_result == mag_a + mag_b:
        # Underlying addition (same-sign add, or sub of negative)
        mask = _compute_carry_pattern(mag_a, mag_b)
    else:
        # Underlying subtraction (mixed-sign add, or same-sign sub)
        big, small = max(mag_a, mag_b), min(mag_a, mag_b)
        mask = _compute_borrow_pattern(big, small)

    steps.append(ReasoningStep(
        content=mask,
        operation="carry" if mask.startswith("C:") else "borrow"
    ))
    steps.append(ReasoningStep(content=f"$= {result_fmt}$", operation="result"))

    return tuple(steps)


# =============================================================================
# Deprecated V1 Generator Stubs
# =============================================================================
# These classes are deprecated. Use v2 generators instead.
# Full implementations removed to reduce file size (T066 code reduction).


class _DeprecatedGenerator(ProblemGenerator):
    """Base for deprecated v1 generators."""

    _v2_module: str = "v2 module"
    _stage_id: str = "2x"

    def __init__(self):
        warnings.warn(
            f"{self.__class__.__name__} is deprecated. "
            f"Use the config-driven generator from {self._v2_module} instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        super().__init__()

    @property
    def stage(self) -> str:
        return self._stage_id

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["deprecated"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 0.5, **kwargs) -> Problem:
        raise NotImplementedError(
            f"{self.__class__.__name__} is deprecated. Use v2 generator instead."
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()


class AdditionSubstage2a(_DeprecatedGenerator):
    """DEPRECATED: Use Addition2aV2 from addition_v2.py instead."""
    _v2_module = "addition_v2"
    _stage_id = "2a"


class SubtractionSubstage2b(_DeprecatedGenerator):
    """DEPRECATED: Use Subtraction2bV2 from subtraction_v2.py instead."""
    _v2_module = "subtraction_v2"
    _stage_id = "2b"


class MultiplicationSubstage2c(_DeprecatedGenerator):
    """DEPRECATED: Use Multiplication2cV2 from multiplication_v2.py instead."""
    _v2_module = "multiplication_v2"
    _stage_id = "2c"


class Multiplication2x2_2c2(_DeprecatedGenerator):
    """DEPRECATED: Use Multiplication2c2V2 from multiplication_v2.py instead."""
    _v2_module = "multiplication_v2"
    _stage_id = "2c2"


class Multiplication3x1_2c3(_DeprecatedGenerator):
    """DEPRECATED: Use Multiplication2c3V2 from multiplication_v2.py instead."""
    _v2_module = "multiplication_v2"
    _stage_id = "2c3"


class Multiplication2x3_2c4(_DeprecatedGenerator):
    """DEPRECATED: Use Multiplication2c4V2 from multiplication_v2.py instead."""
    _v2_module = "multiplication_v2"
    _stage_id = "2c4"


class DivisionSubstage2d(_DeprecatedGenerator):
    """DEPRECATED: Use Division2dV2 from division_v2.py instead."""
    _v2_module = "division_v2"
    _stage_id = "2d"


class ModulusSubstage2e(_DeprecatedGenerator):
    """DEPRECATED: Use ModulusGenerator2e from modulus_v2.py instead."""
    _v2_module = "modulus_v2"
    _stage_id = "2e"


class Addition3Digit2f(_DeprecatedGenerator):
    """DEPRECATED: Use Addition2fV2 from addition_v2.py instead."""
    _v2_module = "addition_v2"
    _stage_id = "2f"


class Subtraction3Digit2g(_DeprecatedGenerator):
    """DEPRECATED: Use Subtraction2gV2 from subtraction_v2.py instead."""
    _v2_module = "subtraction_v2"
    _stage_id = "2g"


class Addition4Digit2h(_DeprecatedGenerator):
    """DEPRECATED: Use Addition2hV2 from addition_v2.py instead."""
    _v2_module = "addition_v2"
    _stage_id = "2h"


class Subtraction4Digit2i(_DeprecatedGenerator):
    """DEPRECATED: Use Subtraction2iV2 from subtraction_v2.py instead."""
    _v2_module = "subtraction_v2"
    _stage_id = "2i"


class Multiplication3Digit2j(_DeprecatedGenerator):
    """DEPRECATED: Use Multiplication2jV2 from multiplication_v2.py instead."""
    _v2_module = "multiplication_v2"
    _stage_id = "2j"


class Division3Digit2k(_DeprecatedGenerator):
    """DEPRECATED: Use Division2kV2 from division_v2.py instead."""
    _v2_module = "division_v2"
    _stage_id = "2k"


class Multiplication4Digit2l(_DeprecatedGenerator):
    """DEPRECATED: Use Multiplication2lV2 from multiplication_v2.py instead."""
    _v2_module = "multiplication_v2"
    _stage_id = "2l"


class Division4Digit2m(_DeprecatedGenerator):
    """DEPRECATED: Use Division2mV2 from division_v2.py instead."""
    _v2_module = "division_v2"
    _stage_id = "2m"


class MixedAddSub2n(_DeprecatedGenerator):
    """DEPRECATED: Use MixedAddSub2n from mixed_v2.py instead."""
    _v2_module = "mixed_v2"
    _stage_id = "2n"


class MixedAll3Digit2o(_DeprecatedGenerator):
    """DEPRECATED: Use MixedAllOps2o from mixed_v2.py instead."""
    _v2_module = "mixed_v2"
    _stage_id = "2o"


class MixedAll4Digit2p(_DeprecatedGenerator):
    """DEPRECATED: Use MixedAllOps2p from mixed_v2.py instead."""
    _v2_module = "mixed_v2"
    _stage_id = "2p"


class Comparison2u(_DeprecatedGenerator):
    """DEPRECATED: Use Comparison2u from comparison_v2.py instead."""
    _v2_module = "comparison_v2"
    _stage_id = "2u"


class Comparison2v(_DeprecatedGenerator):
    """DEPRECATED: Use Comparison2v from comparison_v2.py instead."""
    _v2_module = "comparison_v2"
    _stage_id = "2v"


class Comparison2w(_DeprecatedGenerator):
    """DEPRECATED: Use Comparison2w from comparison_v2.py instead."""
    _v2_module = "comparison_v2"
    _stage_id = "2w"


class Comparison2x(_DeprecatedGenerator):
    """DEPRECATED: Use Comparison2x from comparison_v2.py instead."""
    _v2_module = "comparison_v2"
    _stage_id = "2x"


class NegativeAddSub2y(_DeprecatedGenerator):
    """DEPRECATED: Use NegativeAddSub2y from negative_v2.py instead."""
    _v2_module = "negative_v2"
    _stage_id = "2y"


class NegativeMulDiv2z(_DeprecatedGenerator):
    """DEPRECATED: Use NegativeMulDiv2z from negative_v2.py instead."""
    _v2_module = "negative_v2"
    _stage_id = "2z"


class NegativeComparison2za(_DeprecatedGenerator):
    """DEPRECATED: Use NegativeComparison2za from negative_v2.py instead."""
    _v2_module = "negative_v2"
    _stage_id = "2za"


# =============================================================================
# Active Generators (No V2 Replacement Yet)
# =============================================================================

@GeneratorRegistry.register("negative_mixed_2v")
class NegativeMixed2zb(ProblemGenerator):
    """
    Negative mixed operations for 2-3 digit numbers.

    Randomly selects operation (add/sub/mul/div) and sign pattern.

    Covers all sign combinations:
    - Addition: (+)+(+), (+)+(-), (-)+(+), (-)+(-)
    - Subtraction: (+)-(+), (+)-(-), (-)-(+), (-)-(-)
    - Multiplication: all sign combos
    - Division: all sign combos (integer results only)
    """

    def __init__(self):
        super().__init__()

    @property
    def stage(self) -> str:
        return "2.27"

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["negative_mixed_ops"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a negative mixed operation problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        op = rng.choice(["add", "sub", "mul", "div"])
        min_val, max_val = self._get_range(difficulty)
        sign_a = rng.choice([1, -1])
        sign_b = rng.choice([1, -1])

        if op == "add":
            a_mag = rng.randint(min_val, max_val)
            b_mag = rng.randint(min_val, max_val)
            a = sign_a * a_mag
            b = sign_b * b_mag
            result = a + b
            question_op = "+"
            scratch_op = SCRATCH_PLUS
        elif op == "sub":
            a_mag = rng.randint(min_val, max_val)
            b_mag = rng.randint(min_val, max_val)
            a = sign_a * a_mag
            b = sign_b * b_mag
            result = a - b
            question_op = SCRATCH_MINUS
            scratch_op = SCRATCH_MINUS
        elif op == "mul":
            mul_a_max = max(min_val, min(max_val, 50))
            a_mag = rng.randint(min(min_val, mul_a_max), mul_a_max)
            b_mag = rng.randint(2, 30)
            a = sign_a * a_mag
            b = sign_b * b_mag
            result = a * b
            # The caller's rng also drives the symbol spin. Rebinding `rng` to a
            # fresh `random.Random()` here defeated seeding: it reseeded from the
            # OS and every later draw in this method went with it.
            question_op = spin_times(rng)
            scratch_op = SCRATCH_TIMES
        else:  # div
            divisor_mag = rng.randint(2, 30)
            quot_max = max(min_val, min(max_val, 100))
            quotient_mag = rng.randint(min(min_val, quot_max), quot_max)
            dividend_mag = divisor_mag * quotient_mag
            a = sign_a * dividend_mag
            b = sign_b * divisor_mag
            result = a // b
            question_op = spin_div(rng)
            scratch_op = SCRATCH_DIV

        if op in ["add", "mul"] and rng.random() < 0.5:
            a, b = b, a

        a_fmt = _format_negative(a)
        b_fmt = _format_negative(b)
        result_fmt = _format_negative(result)

        if op == "div":
            # Use long division steps for division
            # Get sign rule
            if sign_a == 1 and sign_b == -1:
                sign_rule = f"(+) {SCRATCH_DIV} (−) = (−)"
            elif sign_a == -1 and sign_b == 1:
                sign_rule = f"(−) {SCRATCH_DIV} (+) = (−)"
            elif sign_a == -1 and sign_b == -1:
                sign_rule = f"(−) {SCRATCH_DIV} (−) = (+)"
            else:
                sign_rule = f"(+) {SCRATCH_DIV} (+) = (+)"

            # Get long division steps using absolute values
            long_div_steps = _make_long_division_steps(abs(a), abs(b), abs(result))
            # Take only the divide steps (skip setup and result from long division)
            divide_steps = long_div_steps[1:-1]

            steps = (
                ReasoningStep(content=f"${a_fmt} {scratch_op} {b_fmt}$", operation="setup"),
                ReasoningStep(content=f"${sign_rule}$", operation="sign_rule"),
            ) + divide_steps + (
                ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
            )
        elif op == "mul":
            # Use full multiplication decomposition with carry masks
            # Get sign rule
            if sign_a == 1 and sign_b == 1:
                sign_rule = f"$(+) {SCRATCH_TIMES} (+) = (+)$"
            elif sign_a == 1 and sign_b == -1:
                sign_rule = f"$(+) {SCRATCH_TIMES} ({SCRATCH_MINUS}) = ({SCRATCH_MINUS})$"
            elif sign_a == -1 and sign_b == 1:
                sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_TIMES} (+) = ({SCRATCH_MINUS})$"
            else:
                sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_TIMES} ({SCRATCH_MINUS}) = (+)$"

            steps = _make_negative_mul_steps(a, b, result, sign_rule)
        else:
            # Addition/subtraction: simple steps
            steps = (
                ReasoningStep(content=f"${a_fmt} {scratch_op} {b_fmt}$", operation="setup"),
                ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
            )

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} {question_op} {b_fmt}$?",
            steps=steps,
            answer=result_fmt,
            stage=self.stage,
            domain=self.domain,
            problem_type="negative_mixed_ops",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _get_range(self, difficulty: float) -> Tuple[int, int]:
        """Get magnitude range for 2-3 digits based on difficulty."""
        if difficulty < 0.3:
            return (10, 50)
        elif difficulty < 0.6:
            return (10, 99)
        elif difficulty < 0.8:
            return (50, 500)
        else:
            return (100, 999)

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()

    def validate(self, problem: Problem) -> bool:
        return problem.numeric_answer is not None


@GeneratorRegistry.register("pemdas_negative_2w")
class PemdasNegative2zc(ProblemGenerator):
    """
    PEMDAS with negative numbers for stage 2zc.

    Expression patterns with negatives (randomly selected):
    - (-a) + b * c, a * (-b) + c, (-a) * (-b) + c, etc.

    Operands: 1-2 digits (1-99) to keep results manageable.
    Division: only integer results.
    """

    def __init__(self):
        super().__init__()

    @property
    def stage(self) -> str:
        return "2.28"

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["pemdas_negative"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a PEMDAS with negatives problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        if difficulty < 0.33:
            patterns = ["neg_a_plus_b_times_c", "a_times_neg_b_plus_c", "a_plus_neg_b_times_neg_c"]
        elif difficulty < 0.66:
            patterns = ["neg_a_plus_b_times_c", "a_times_neg_b_plus_c", "neg_a_times_neg_b_plus_c",
                        "a_plus_neg_b_times_neg_c", "paren_a_plus_neg_b_times_c", "a_div_neg_b_plus_c"]
        else:
            patterns = ["neg_a_times_neg_b_plus_c", "paren_a_plus_neg_b_times_c", "neg_paren_a_plus_b_times_c",
                        "a_times_neg_b_plus_c_paren", "neg_a_times_b_minus_c_paren", "neg_a_div_neg_b_times_c"]

        pattern = rng.choice(patterns)
        return self._generate_pattern(pattern, difficulty, rng)

    def _get_operand(self, difficulty: float, rng) -> int:
        if difficulty < 0.33:
            return rng.randint(1, 20)
        elif difficulty < 0.66:
            return rng.randint(5, 50)
        else:
            return rng.randint(10, 99)

    def _get_small_operand(self, difficulty: float, rng) -> int:
        if difficulty < 0.33:
            return rng.randint(2, 9)
        elif difficulty < 0.66:
            return rng.randint(2, 12)
        else:
            return rng.randint(2, 15)

    def _generate_pattern(self, pattern: str, difficulty: float, rng) -> Problem:
        """`rng` is the caller's stream (see `generate`).

        The operand helpers and the symbol spin below all draw through it. They
        previously used the module-level `random`, so a seeded `generate` still
        produced a different problem on every run.
        """
        MINUS = "\u2212"
        TIMES = "\u00d7"
        DIV = "\u00f7"
        max_attempts = 20

        # Pattern implementations
        if pattern == "neg_a_plus_b_times_c":
            for _ in range(max_attempts):
                a = self._get_operand(difficulty, rng)
                b = self._get_small_operand(difficulty, rng)
                c = self._get_small_operand(difficulty, rng)
                product = b * c
                result = -a + product
                if abs(result) <= 999:
                    break
            expr = f"({MINUS}{a}) + {b} {TIMES} {c}"
            steps = (
                ReasoningStep(content=f"$({MINUS}{a}) + {b} {SCRATCH_TIMES} {c}$", operation="setup"),
                ReasoningStep(content=f"$= ({MINUS}{a}) + {_format_negative(product)}$", operation="multiply"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "a_times_neg_b_plus_c":
            for _ in range(max_attempts):
                a = self._get_small_operand(difficulty, rng)
                b = self._get_small_operand(difficulty, rng)
                c = self._get_operand(difficulty, rng)
                product = a * (-b)
                result = product + c
                if abs(result) <= 999:
                    break
            expr = f"{a} {TIMES} ({MINUS}{b}) + {c}"
            steps = (
                ReasoningStep(content=f"${a} {SCRATCH_TIMES} ({MINUS}{b}) + {c}$", operation="setup"),
                ReasoningStep(content=f"$= {_format_negative(product)} + {c}$", operation="multiply"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "neg_a_times_neg_b_plus_c":
            for _ in range(max_attempts):
                a = self._get_small_operand(difficulty, rng)
                b = self._get_small_operand(difficulty, rng)
                c = self._get_operand(difficulty, rng)
                product = a * b
                result = product + c
                if abs(result) <= 999:
                    break
            expr = f"({MINUS}{a}) {TIMES} ({MINUS}{b}) + {c}"
            steps = (
                ReasoningStep(content=f"$({MINUS}{a}) {SCRATCH_TIMES} ({MINUS}{b}) + {c}$", operation="setup"),
                ReasoningStep(content=f"$({MINUS}) {SCRATCH_TIMES} ({MINUS}) = (+)$", operation="sign_rule"),
                ReasoningStep(content=f"$= {_format_negative(product)} + {c}$", operation="multiply"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "a_plus_neg_b_times_neg_c":
            for _ in range(max_attempts):
                a = self._get_operand(difficulty, rng)
                b = self._get_small_operand(difficulty, rng)
                c = self._get_small_operand(difficulty, rng)
                product = b * c
                result = a + product
                if abs(result) <= 999:
                    break
            expr = f"{a} + ({MINUS}{b}) {TIMES} ({MINUS}{c})"
            steps = (
                ReasoningStep(content=f"${a} + ({MINUS}{b}) {SCRATCH_TIMES} ({MINUS}{c})$", operation="setup"),
                ReasoningStep(content=f"$({MINUS}) {SCRATCH_TIMES} ({MINUS}) = (+)$", operation="sign_rule"),
                ReasoningStep(content=f"$= {a} + {_format_negative(product)}$", operation="multiply"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "paren_a_plus_neg_b_times_c":
            for _ in range(max_attempts):
                a = self._get_operand(difficulty, rng)
                b = self._get_operand(difficulty, rng)
                c = self._get_small_operand(difficulty, rng)
                inner = a + (-b)
                result = inner * c
                if abs(result) <= 999 and abs(inner) <= 99:
                    break
            expr = f"({a} + ({MINUS}{b})) {TIMES} {c}"
            steps = (
                ReasoningStep(content=f"$({a} + ({MINUS}{b})) {SCRATCH_TIMES} {c}$", operation="setup"),
                ReasoningStep(content=f"$= ({_format_negative(inner)}) {SCRATCH_TIMES} {c}$", operation="parentheses"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "neg_paren_a_plus_b_times_c":
            for _ in range(max_attempts):
                a = self._get_operand(difficulty, rng)
                b = self._get_operand(difficulty, rng)
                c = self._get_small_operand(difficulty, rng)
                inner = a + b
                neg_inner = -inner
                result = neg_inner * c
                if abs(result) <= 999:
                    break
            expr = f"{MINUS}({a} + {b}) {TIMES} {c}"
            steps = (
                ReasoningStep(content=f"${MINUS}({a} + {b}) {SCRATCH_TIMES} {c}$", operation="setup"),
                ReasoningStep(content=f"$= ({_format_negative(neg_inner)}) {SCRATCH_TIMES} {c}$", operation="negate_parentheses"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "a_times_neg_b_plus_c_paren":
            for _ in range(max_attempts):
                a = self._get_small_operand(difficulty, rng)
                b = self._get_operand(difficulty, rng)
                c = self._get_operand(difficulty, rng)
                inner = -b + c
                result = a * inner
                if abs(result) <= 999 and abs(inner) <= 99:
                    break
            expr = f"{a} {TIMES} ({MINUS}{b} + {c})"
            steps = (
                ReasoningStep(content=f"${a} {SCRATCH_TIMES} ({MINUS}{b} + {c})$", operation="setup"),
                ReasoningStep(content=f"$= {a} {SCRATCH_TIMES} ({_format_negative(inner)})$", operation="parentheses"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "neg_a_times_b_minus_c_paren":
            for _ in range(max_attempts):
                a = self._get_small_operand(difficulty, rng)
                b = self._get_operand(difficulty, rng)
                c = self._get_operand(difficulty, rng)
                inner = b - c
                result = (-a) * inner
                if abs(result) <= 999 and abs(inner) <= 99:
                    break
            expr = f"({MINUS}{a}) {TIMES} ({b} {MINUS} {c})"
            steps = (
                ReasoningStep(content=f"$({MINUS}{a}) {SCRATCH_TIMES} ({b} {SCRATCH_MINUS} {c})$", operation="setup"),
                ReasoningStep(content=f"$= ({MINUS}{a}) {SCRATCH_TIMES} ({_format_negative(inner)})$", operation="parentheses"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "a_div_neg_b_plus_c":
            for _ in range(max_attempts):
                b = self._get_small_operand(difficulty, rng)
                quotient = rng.randint(1, 10)
                a = b * quotient
                c = self._get_operand(difficulty, rng)
                div_result = -quotient
                result = div_result + c
                if abs(result) <= 999 and a <= 99:
                    break
            expr = f"{a} {DIV} ({MINUS}{b}) + {c}"
            # Get long division steps
            long_div_steps = _make_long_division_steps(a, b, quotient)
            divide_steps = long_div_steps[1:-1]
            steps = (
                ReasoningStep(content=f"${a} {SCRATCH_DIV} ({MINUS}{b}) + {c}$", operation="setup"),
                ReasoningStep(content=f"$(+) {SCRATCH_DIV} ({MINUS}) = ({MINUS})$", operation="sign_rule"),
            ) + divide_steps + (
                ReasoningStep(content=f"$= {_format_negative(div_result)} + {c}$", operation="divide"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "neg_a_div_neg_b_times_c":
            for _ in range(max_attempts):
                b = self._get_small_operand(difficulty, rng)
                quotient = rng.randint(1, 10)
                a = b * quotient
                c = self._get_small_operand(difficulty, rng)
                div_result = quotient
                result = div_result * c
                if abs(result) <= 999 and a <= 99:
                    break
            expr = f"({MINUS}{a}) {DIV} ({MINUS}{b}) {TIMES} {c}"
            # Get long division steps
            long_div_steps = _make_long_division_steps(a, b, quotient)
            divide_steps = long_div_steps[1:-1]
            steps = (
                ReasoningStep(content=f"$({MINUS}{a}) {SCRATCH_DIV} ({MINUS}{b}) {SCRATCH_TIMES} {c}$", operation="setup"),
                ReasoningStep(content=f"$({MINUS}) {SCRATCH_DIV} ({MINUS}) = (+)$", operation="sign_rule"),
            ) + divide_steps + (
                ReasoningStep(content=f"$= {_format_negative(div_result)} {SCRATCH_TIMES} {c}$", operation="divide"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        else:
            a, b, c = 3, 4, 5
            result = -a + b * c
            expr = f"({MINUS}{a}) + {b} {TIMES} {c}"
            steps = (
                ReasoningStep(content=f"$({MINUS}{a}) + {b} {SCRATCH_TIMES} {c}$", operation="setup"),
                ReasoningStep(content=f"$= ({MINUS}{a}) + {b * c}$", operation="multiply"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        # Symbol spin draws from the caller's rng; a fresh `random.Random()`
        # here would be OS-seeded and make the question unreproducible.
        times_sym = spin_times(rng)
        div_sym = spin_div(rng)
        question_expr = expr.replace("\u00d7", times_sym).replace("\u00f7", div_sym)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${question_expr}$?",
            steps=steps,
            answer=_format_negative(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="pemdas_negative",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()


@GeneratorRegistry.register("negative_mixed_2x")
class NegativeMixed2zd(ProblemGenerator):
    """Negative mixed operations for 4-5 digit numbers."""

    def __init__(self):
        super().__init__()

    @property
    def stage(self) -> str:
        return "2.29"

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["negative_mixed_ops_4_5digit"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        op = rng.choice(["add", "sub", "mul", "div"])
        min_val, max_val = 1000, 99999
        sign_a = rng.choice([1, -1])
        sign_b = rng.choice([1, -1])

        if op == "add":
            a_mag = rng.randint(min_val, max_val)
            b_mag = rng.randint(min_val, max_val)
            a = sign_a * a_mag
            b = sign_b * b_mag
            result = a + b
            question_op = "+"
            scratch_op = SCRATCH_PLUS
        elif op == "sub":
            a_mag = rng.randint(min_val, max_val)
            b_mag = rng.randint(min_val, max_val)
            a = sign_a * a_mag
            b = sign_b * b_mag
            result = a - b
            question_op = SCRATCH_MINUS
            scratch_op = SCRATCH_MINUS
        elif op == "mul":
            a_mag = rng.randint(min_val, min(max_val, 9999))
            b_mag = rng.randint(2, 99)
            a = sign_a * a_mag
            b = sign_b * b_mag
            result = a * b
            # Symbol spin draws from the caller's rng; a fresh `random.Random()` here
            # would be OS-seeded and defeat the seed for the rest of this draw.
            question_op = spin_times(rng)
            scratch_op = SCRATCH_TIMES
        else:
            divisor_mag = rng.randint(10, 999)
            quotient_mag = rng.randint(min_val // 10, max_val // 100)
            dividend_mag = divisor_mag * quotient_mag
            a = sign_a * dividend_mag
            b = sign_b * divisor_mag
            result = a // b
            # Symbol spin draws from the caller's rng; a fresh `random.Random()` here
            # would be OS-seeded and defeat the seed for the rest of this draw.
            question_op = spin_div(rng)
            scratch_op = SCRATCH_DIV

        if op in ["add", "mul"] and rng.random() < 0.5:
            a, b = b, a

        a_fmt = _format_negative(a)
        b_fmt = _format_negative(b)
        result_fmt = _format_negative(result)

        if op == "div":
            # Use long division steps for division
            if sign_a == 1 and sign_b == -1:
                sign_rule = f"(+) {SCRATCH_DIV} (−) = (−)"
            elif sign_a == -1 and sign_b == 1:
                sign_rule = f"(−) {SCRATCH_DIV} (+) = (−)"
            elif sign_a == -1 and sign_b == -1:
                sign_rule = f"(−) {SCRATCH_DIV} (−) = (+)"
            else:
                sign_rule = f"(+) {SCRATCH_DIV} (+) = (+)"

            long_div_steps = _make_long_division_steps(abs(a), abs(b), abs(result))
            divide_steps = long_div_steps[1:-1]

            steps = (
                ReasoningStep(content=f"${a_fmt} {scratch_op} {b_fmt}$", operation="setup"),
                ReasoningStep(content=f"${sign_rule}$", operation="sign_rule"),
            ) + divide_steps + (
                ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
            )
        elif op == "mul":
            # Multiplication: show full decomposition with carry masks
            # Determine sign rule from actual a and b (may have been swapped)
            sign_a_actual = 1 if a >= 0 else -1
            sign_b_actual = 1 if b >= 0 else -1

            if sign_a_actual == 1 and sign_b_actual == 1:
                sign_rule = f"$(+) {SCRATCH_TIMES} (+) = (+)$"
            elif sign_a_actual == 1 and sign_b_actual == -1:
                sign_rule = f"$(+) {SCRATCH_TIMES} ({SCRATCH_MINUS}) = ({SCRATCH_MINUS})$"
            elif sign_a_actual == -1 and sign_b_actual == 1:
                sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_TIMES} (+) = ({SCRATCH_MINUS})$"
            else:
                sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_TIMES} ({SCRATCH_MINUS}) = (+)$"

            steps = _make_negative_mul_steps(a, b, result, sign_rule)
        else:
            # Addition/subtraction: use helper that includes carry/borrow masks
            steps = _make_negative_addsub_steps(a, b, op)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} {question_op} {b_fmt}$?",
            steps=steps,
            answer=result_fmt,
            stage=self.stage,
            domain=self.domain,
            problem_type="negative_mixed_ops_4_5digit",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()

    def validate(self, problem: Problem) -> bool:
        return problem.numeric_answer is not None


@GeneratorRegistry.register("negative_mixed_2.29.1")
class NegativeMixed229_1(ProblemGenerator):
    """
    Negative addition/subtraction only (4-5 digit numbers).
    Focus on sign simplification: a - (-b) = a + b
    """

    def __init__(self):
        super().__init__()

    @property
    def stage(self) -> str:
        return "2.29.1"

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["negative_addsub_4_5digit"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a negative add/sub problem with sign simplification."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        min_val, max_val = 1000, 99999

        # Choose operation: add or sub
        op = rng.choice(["add", "sub"])
        sign_a = rng.choice([1, -1])
        sign_b = rng.choice([1, -1])

        a_mag = rng.randint(min_val, max_val)
        b_mag = rng.randint(min_val, max_val)
        a = sign_a * a_mag
        b = sign_b * b_mag

        if op == "add":
            result = a + b
            question_op = "+"
            scratch_op = SCRATCH_PLUS
        else:  # sub
            result = a - b
            question_op = SCRATCH_MINUS
            scratch_op = SCRATCH_MINUS

        # Commutative for addition only
        if op == "add" and rng.random() < 0.5:
            a, b = b, a

        a_fmt = _format_negative(a)
        b_fmt = _format_negative(b)
        result_fmt = _format_negative(result)

        # Build scratchpad with sign simplification AND carry/borrow masks
        steps = _make_negative_addsub_steps(a, b, op)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} {question_op} {b_fmt}$?",
            steps=tuple(steps),
            answer=result_fmt,
            stage=self.stage,
            domain=self.domain,
            problem_type="negative_addsub_4_5digit",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()

    def validate(self, problem: Problem) -> bool:
        return problem.numeric_answer is not None


@GeneratorRegistry.register("negative_mixed_2.29.2")
class NegativeMixed229_2(ProblemGenerator):
    """
    Negative multiplication only (4-5 digit numbers).
    Focus on sign rule: (-) × (-) = (+), (-) × (+) = (-)
    """

    def __init__(self):
        super().__init__()

    @property
    def stage(self) -> str:
        return "2.29.2"

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["negative_mul_4_5digit"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a negative multiplication problem with sign rule."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        # Multiplier (a): 1,000-9,999
        # Multiplicand (b): 2-99
        a_mag = rng.randint(1000, 9999)
        b_mag = rng.randint(2, 99)

        sign_a = rng.choice([1, -1])
        sign_b = rng.choice([1, -1])

        a = sign_a * a_mag
        b = sign_b * b_mag
        result = a * b

        # Commutative
        if rng.random() < 0.5:
            a, b = b, a
            sign_a, sign_b = sign_b, sign_a

        a_fmt = _format_negative(a)
        b_fmt = _format_negative(b)
        result_fmt = _format_negative(result)

        # Symbol spin draws from the caller's rng; a fresh `random.Random()` here
        # would be OS-seeded and defeat the seed for the rest of this draw.
        question_op = spin_times(rng)

        # Build scratchpad with full multiplication decomposition
        # Get sign rule
        if sign_a == 1 and sign_b == 1:
            sign_rule = f"$(+) {SCRATCH_TIMES} (+) = (+)$"
        elif sign_a == 1 and sign_b == -1:
            sign_rule = f"$(+) {SCRATCH_TIMES} ({SCRATCH_MINUS}) = ({SCRATCH_MINUS})$"
        elif sign_a == -1 and sign_b == 1:
            sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_TIMES} (+) = ({SCRATCH_MINUS})$"
        else:  # both negative
            sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_TIMES} ({SCRATCH_MINUS}) = (+)$"

        steps = _make_negative_mul_steps(a, b, result, sign_rule)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} {question_op} {b_fmt}$?",
            steps=tuple(steps),
            answer=result_fmt,
            stage=self.stage,
            domain=self.domain,
            problem_type="negative_mul_4_5digit",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()

    def validate(self, problem: Problem) -> bool:
        return problem.numeric_answer is not None


@GeneratorRegistry.register("negative_mixed_2.29.3")
class NegativeMixed229_3(ProblemGenerator):
    """
    Negative division + all mixed operations (4-5 digit numbers).
    Division with sign rule, then random selection from all operations.
    """

    def __init__(self):
        super().__init__()

    @property
    def stage(self) -> str:
        return "2.29.3"

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["negative_mixed_all_4_5digit"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a negative mixed operation (all ops including division)."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        # Random operation from all four
        op = rng.choice(["add", "sub", "mul", "div"])
        min_val, max_val = 1000, 99999
        sign_a = rng.choice([1, -1])
        sign_b = rng.choice([1, -1])

        if op == "add":
            a_mag = rng.randint(min_val, max_val)
            b_mag = rng.randint(min_val, max_val)
            a = sign_a * a_mag
            b = sign_b * b_mag
            result = a + b
            question_op = "+"
            scratch_op = SCRATCH_PLUS
        elif op == "sub":
            a_mag = rng.randint(min_val, max_val)
            b_mag = rng.randint(min_val, max_val)
            a = sign_a * a_mag
            b = sign_b * b_mag
            result = a - b
            question_op = SCRATCH_MINUS
            scratch_op = SCRATCH_MINUS
        elif op == "mul":
            a_mag = rng.randint(1000, 9999)
            b_mag = rng.randint(2, 99)
            a = sign_a * a_mag
            b = sign_b * b_mag
            result = a * b
            # Symbol spin draws from the caller's rng; a fresh `random.Random()` here
            # would be OS-seeded and defeat the seed for the rest of this draw.
            question_op = spin_times(rng)
            scratch_op = SCRATCH_TIMES
        else:  # div
            # Dividends up to 99,999
            divisor_mag = rng.randint(10, 999)
            quotient_mag = rng.randint(10, max_val // divisor_mag)
            dividend_mag = divisor_mag * quotient_mag
            # Ensure dividend is within range
            if dividend_mag > max_val:
                quotient_mag = max_val // divisor_mag
                dividend_mag = divisor_mag * quotient_mag
            a = sign_a * dividend_mag
            b = sign_b * divisor_mag
            result = a // b
            # Symbol spin draws from the caller's rng; a fresh `random.Random()` here
            # would be OS-seeded and defeat the seed for the rest of this draw.
            question_op = spin_div(rng)
            scratch_op = SCRATCH_DIV

        # Commutative for add/mul
        if op in ["add", "mul"] and rng.random() < 0.5:
            a, b = b, a
            sign_a, sign_b = sign_b, sign_a

        a_fmt = _format_negative(a)
        b_fmt = _format_negative(b)
        result_fmt = _format_negative(result)

        # Build scratchpad
        if op == "div":
            # Division: show sign rule + long division steps
            if sign_a == 1 and sign_b == -1:
                sign_rule = f"$(+) {SCRATCH_DIV} ({SCRATCH_MINUS}) = ({SCRATCH_MINUS})$"
            elif sign_a == -1 and sign_b == 1:
                sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_DIV} (+) = ({SCRATCH_MINUS})$"
            elif sign_a == -1 and sign_b == -1:
                sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_DIV} ({SCRATCH_MINUS}) = (+)$"
            else:
                sign_rule = f"$(+) {SCRATCH_DIV} (+) = (+)$"

            long_div_steps = _make_long_division_steps(abs(a), abs(b), abs(result))
            divide_steps = long_div_steps[1:-1]

            steps = (
                ReasoningStep(content=f"${a_fmt} {scratch_op} {b_fmt}$", operation="setup"),
                ReasoningStep(content=sign_rule, operation="sign_rule"),
            ) + divide_steps + (
                ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
            )
        elif op == "mul":
            # Multiplication: show full decomposition with carry masks
            if sign_a == 1 and sign_b == 1:
                sign_rule = f"$(+) {SCRATCH_TIMES} (+) = (+)$"
            elif sign_a == 1 and sign_b == -1:
                sign_rule = f"$(+) {SCRATCH_TIMES} ({SCRATCH_MINUS}) = ({SCRATCH_MINUS})$"
            elif sign_a == -1 and sign_b == 1:
                sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_TIMES} (+) = ({SCRATCH_MINUS})$"
            else:
                sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_TIMES} ({SCRATCH_MINUS}) = (+)$"

            steps = _make_negative_mul_steps(a, b, result, sign_rule)
        else:
            # Addition/subtraction: use helper that includes carry/borrow masks
            steps = _make_negative_addsub_steps(a, b, op)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} {question_op} {b_fmt}$?",
            steps=steps,
            answer=result_fmt,
            stage=self.stage,
            domain=self.domain,
            problem_type="negative_mixed_all_4_5digit",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()

    def validate(self, problem: Problem) -> bool:
        return problem.numeric_answer is not None


@GeneratorRegistry.register("negative_mixed_2.30.1")
class NegativeMixed230_1(ProblemGenerator):
    """
    Negative addition/subtraction only (6-7 digit numbers).
    Ramp-in stage: extends sign simplification to larger numbers.
    """

    def __init__(self):
        super().__init__()

    @property
    def stage(self) -> str:
        return "2.30.1"

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["negative_addsub_6_7digit"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        min_val, max_val = 100000, 9999999
        op = rng.choice(["add", "sub"])
        sign_a = rng.choice([1, -1])
        sign_b = rng.choice([1, -1])

        a_mag = rng.randint(min_val, max_val)
        b_mag = rng.randint(min_val, max_val)
        a = sign_a * a_mag
        b = sign_b * b_mag

        if op == "add":
            result = a + b
            question_op = "+"
        else:
            result = a - b
            question_op = SCRATCH_MINUS

        if op == "add" and rng.random() < 0.5:
            a, b = b, a

        a_fmt = _format_negative(a)
        b_fmt = _format_negative(b)
        result_fmt = _format_negative(result)

        steps = _make_negative_addsub_steps(a, b, op)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} {question_op} {b_fmt}$?",
            steps=steps,
            answer=result_fmt,
            stage=self.stage,
            domain=self.domain,
            problem_type="negative_addsub_6_7digit",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()

    def validate(self, problem: Problem) -> bool:
        return problem.numeric_answer is not None


@GeneratorRegistry.register("negative_mixed_2.30.2")
class NegativeMixed230_2(ProblemGenerator):
    """
    Negative multiplication only (6-digit × 2-digit).
    Focus: 6 place-value partial products with sign rule.
    """

    def __init__(self):
        super().__init__()

    @property
    def stage(self) -> str:
        return "2.30.2"

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["negative_mul_6digit"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        a_mag = rng.randint(100000, 999999)
        b_mag = rng.randint(2, 99)
        sign_a = rng.choice([1, -1])
        sign_b = rng.choice([1, -1])

        a = sign_a * a_mag
        b = sign_b * b_mag
        result = a * b

        if rng.random() < 0.5:
            a, b = b, a

        a_fmt = _format_negative(a)
        b_fmt = _format_negative(b)
        result_fmt = _format_negative(result)

        # Symbol spin draws from the caller's rng; a fresh `random.Random()` here
        # would be OS-seeded and defeat the seed for the rest of this draw.
        question_op = spin_times(rng)

        if sign_a == 1 and sign_b == 1:
            sign_rule = f"$(+) {SCRATCH_TIMES} (+) = (+)$"
        elif sign_a == 1 and sign_b == -1:
            sign_rule = f"$(+) {SCRATCH_TIMES} ({SCRATCH_MINUS}) = ({SCRATCH_MINUS})$"
        elif sign_a == -1 and sign_b == 1:
            sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_TIMES} (+) = ({SCRATCH_MINUS})$"
        else:
            sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_TIMES} ({SCRATCH_MINUS}) = (+)$"

        steps = _make_negative_mul_steps(a, b, result, sign_rule)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} {question_op} {b_fmt}$?",
            steps=steps,
            answer=result_fmt,
            stage=self.stage,
            domain=self.domain,
            problem_type="negative_mul_6digit",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()

    def validate(self, problem: Problem) -> bool:
        return problem.numeric_answer is not None


@GeneratorRegistry.register("negative_mixed_2.30.3")
class NegativeMixed230_3(ProblemGenerator):
    """
    Negative division only (6-7 digit dividends).
    Focus: long division with sign rule at larger scale.
    """

    def __init__(self):
        super().__init__()

    @property
    def stage(self) -> str:
        return "2.30.3"

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["negative_div_6_7digit"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        sign_a = rng.choice([1, -1])
        sign_b = rng.choice([1, -1])

        divisor_mag = rng.randint(100, 9999)
        quot_min = max(10, 100000 // 10000)
        quot_max = max(quot_min + 10, 9999999 // 1000)
        quotient_mag = rng.randint(quot_min, quot_max)
        dividend_mag = divisor_mag * quotient_mag

        a = sign_a * dividend_mag
        b = sign_b * divisor_mag
        result = a // b

        a_fmt = _format_negative(a)
        b_fmt = _format_negative(b)
        result_fmt = _format_negative(result)

        # Symbol spin draws from the caller's rng; a fresh `random.Random()` here
        # would be OS-seeded and defeat the seed for the rest of this draw.
        question_op = spin_div(rng)

        if sign_a == 1 and sign_b == -1:
            sign_rule = f"(+) {SCRATCH_DIV} (−) = (−)"
        elif sign_a == -1 and sign_b == 1:
            sign_rule = f"(−) {SCRATCH_DIV} (+) = (−)"
        elif sign_a == -1 and sign_b == -1:
            sign_rule = f"(−) {SCRATCH_DIV} (−) = (+)"
        else:
            sign_rule = f"(+) {SCRATCH_DIV} (+) = (+)"

        long_div_steps = _make_long_division_steps(abs(a), abs(b), abs(result))
        divide_steps = long_div_steps[1:-1]

        steps = (
            ReasoningStep(content=f"${a_fmt} {SCRATCH_DIV} {b_fmt}$", operation="setup"),
            ReasoningStep(content=f"${sign_rule}$", operation="sign_rule"),
        ) + divide_steps + (
            ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
        )

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} {question_op} {b_fmt}$?",
            steps=steps,
            answer=result_fmt,
            stage=self.stage,
            domain=self.domain,
            problem_type="negative_div_6_7digit",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()

    def validate(self, problem: Problem) -> bool:
        return problem.numeric_answer is not None


@GeneratorRegistry.register("negative_mixed_2y")
class NegativeMixed2ze(ProblemGenerator):
    """Negative mixed operations (all ops) for 6-7 digit numbers. Capstone stage."""

    def __init__(self):
        super().__init__()

    @property
    def stage(self) -> str:
        return "2.30.4"

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["negative_mixed_ops_6_7digit"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        op = rng.choice(["add", "sub", "mul", "div"])
        min_val, max_val = 100000, 9999999
        sign_a = rng.choice([1, -1])
        sign_b = rng.choice([1, -1])

        if op == "add":
            a_mag = rng.randint(min_val, max_val)
            b_mag = rng.randint(min_val, max_val)
            a = sign_a * a_mag
            b = sign_b * b_mag
            result = a + b
            question_op = "+"
            scratch_op = SCRATCH_PLUS
        elif op == "sub":
            a_mag = rng.randint(min_val, max_val)
            b_mag = rng.randint(min_val, max_val)
            a = sign_a * a_mag
            b = sign_b * b_mag
            result = a - b
            question_op = SCRATCH_MINUS
            scratch_op = SCRATCH_MINUS
        elif op == "mul":
            a_mag = rng.randint(min_val, min(max_val, 999999))
            b_mag = rng.randint(2, 99)
            a = sign_a * a_mag
            b = sign_b * b_mag
            result = a * b
            # Symbol spin draws from the caller's rng; a fresh `random.Random()` here
            # would be OS-seeded and defeat the seed for the rest of this draw.
            question_op = spin_times(rng)
            scratch_op = SCRATCH_TIMES
        else:
            divisor_mag = rng.randint(100, 9999)
            quot_min = max(10, min_val // 10000)
            quot_max = max(quot_min + 10, max_val // 1000)
            quotient_mag = rng.randint(quot_min, quot_max)
            dividend_mag = divisor_mag * quotient_mag
            a = sign_a * dividend_mag
            b = sign_b * divisor_mag
            result = a // b
            # Symbol spin draws from the caller's rng; a fresh `random.Random()` here
            # would be OS-seeded and defeat the seed for the rest of this draw.
            question_op = spin_div(rng)
            scratch_op = SCRATCH_DIV

        if op in ["add", "mul"] and rng.random() < 0.5:
            a, b = b, a

        a_fmt = _format_negative(a)
        b_fmt = _format_negative(b)
        result_fmt = _format_negative(result)

        if op == "div":
            # Use long division steps for division
            if sign_a == 1 and sign_b == -1:
                sign_rule = f"(+) {SCRATCH_DIV} (−) = (−)"
            elif sign_a == -1 and sign_b == 1:
                sign_rule = f"(−) {SCRATCH_DIV} (+) = (−)"
            elif sign_a == -1 and sign_b == -1:
                sign_rule = f"(−) {SCRATCH_DIV} (−) = (+)"
            else:
                sign_rule = f"(+) {SCRATCH_DIV} (+) = (+)"

            long_div_steps = _make_long_division_steps(abs(a), abs(b), abs(result))
            divide_steps = long_div_steps[1:-1]

            steps = (
                ReasoningStep(content=f"${a_fmt} {scratch_op} {b_fmt}$", operation="setup"),
                ReasoningStep(content=f"${sign_rule}$", operation="sign_rule"),
            ) + divide_steps + (
                ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
            )
        elif op == "mul":
            # Use full multiplication decomposition with carry masks
            # Get sign rule
            if sign_a == 1 and sign_b == 1:
                sign_rule = f"$(+) {SCRATCH_TIMES} (+) = (+)$"
            elif sign_a == 1 and sign_b == -1:
                sign_rule = f"$(+) {SCRATCH_TIMES} ({SCRATCH_MINUS}) = ({SCRATCH_MINUS})$"
            elif sign_a == -1 and sign_b == 1:
                sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_TIMES} (+) = ({SCRATCH_MINUS})$"
            else:
                sign_rule = f"$({SCRATCH_MINUS}) {SCRATCH_TIMES} ({SCRATCH_MINUS}) = (+)$"

            steps = _make_negative_mul_steps(a, b, result, sign_rule)
        else:
            # Addition/subtraction: use helper that includes carry/borrow masks
            steps = _make_negative_addsub_steps(a, b, op)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} {question_op} {b_fmt}$?",
            steps=steps,
            answer=result_fmt,
            stage=self.stage,
            domain=self.domain,
            problem_type="negative_mixed_ops_6_7digit",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()

    def validate(self, problem: Problem) -> bool:
        return problem.numeric_answer is not None


# =============================================================================
# Negative PEMDAS helpers
# =============================================================================

_pemdas_neg_strategy = PlaceValueMultiplicationStrategy()


def _pemdas_neg_mul_steps(a: int, b: int) -> Tuple[ReasoningStep, ...]:
    """Multiplication steps for neg-PEMDAS embedding (no distribute)."""
    steps = _pemdas_neg_strategy.generate_steps({"a": a, "b": b, "result": a * b})
    return tuple(s for s in steps if s.operation != "distribute")


@GeneratorRegistry.register("pemdas_negative_2z")
class PemdasNegative2zf(ProblemGenerator):
    """PEMDAS with negative numbers for stage 2.31 (3-4 digit operands)."""

    _max_result = 9_999_999
    _max_inner = 9_999
    _div_q_range = (10, 100)
    _max_dividend = 9_999

    def __init__(self):
        super().__init__()

    @property
    def stage(self) -> str:
        return "2.31"

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["pemdas_negative_3_4digit"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        if difficulty < 0.33:
            patterns = ["neg_a_plus_b_times_c", "a_times_neg_b_plus_c", "a_plus_neg_b_times_neg_c"]
        elif difficulty < 0.66:
            patterns = ["neg_a_plus_b_times_c", "a_times_neg_b_plus_c", "neg_a_times_neg_b_plus_c",
                        "a_plus_neg_b_times_neg_c", "paren_a_plus_neg_b_times_c", "a_div_neg_b_plus_c"]
        else:
            patterns = ["neg_a_times_neg_b_plus_c", "paren_a_plus_neg_b_times_c", "neg_paren_a_plus_b_times_c",
                        "a_times_neg_b_plus_c_paren", "neg_a_times_b_minus_c_paren", "neg_a_div_neg_b_times_c"]

        pattern = rng.choice(patterns)
        return self._generate_pattern(pattern, difficulty, rng)

    def _get_operand(self, difficulty: float, rng) -> int:  # noqa: ARG002
        return rng.randint(100, 9999)

    def _get_small_operand(self, difficulty: float, rng) -> int:  # noqa: ARG002
        return rng.randint(2, 99)

    def _generate_pattern(self, pattern: str, difficulty: float, rng) -> Problem:  # noqa: ARG002
        """`rng` is the caller's stream (see `generate`); every draw below uses it."""
        MINUS = "\u2212"
        TIMES = "\u00d7"
        DIV = "\u00f7"
        max_attempts = 20
        max_result = self._max_result

        # --- Group A: Multiplication + add/sub patterns ---

        if pattern == "neg_a_plus_b_times_c":
            # (-a) + b × c
            for _ in range(max_attempts):
                a = self._get_operand(difficulty, rng)
                b = self._get_small_operand(difficulty, rng)
                c = self._get_small_operand(difficulty, rng)
                product = b * c
                result = -a + product
                if abs(result) <= max_result:
                    break
            expr = f"({MINUS}{format_answer(a)}) + {format_answer(b)} {TIMES} {format_answer(c)}"
            mul_steps = _pemdas_neg_mul_steps(b, c)
            if product >= a:
                mask = _compute_borrow_pattern(product, a)
            else:
                mask = _compute_borrow_pattern(a, product)
            steps = (
                ReasoningStep(content=f"${expr}$", operation="setup"),
            ) + mul_steps + (
                ReasoningStep(content=f"$({MINUS}{format_answer(a)}) + {format_answer(product)}$", operation="add"),
                ReasoningStep(content=mask, operation="borrow"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "a_times_neg_b_plus_c":
            # a × (-b) + c — product is negative
            for _ in range(max_attempts):
                a = self._get_small_operand(difficulty, rng)
                b = self._get_small_operand(difficulty, rng)
                c = self._get_operand(difficulty, rng)
                product = a * b  # absolute
                result = -product + c
                # result == product (i.e. c == 2·product) makes the final result line
                # byte-duplicate the multiplication's compute line ($= product$).
                if abs(result) <= max_result and result != product:
                    break
            expr = f"{format_answer(a)} {TIMES} ({MINUS}{format_answer(b)}) + {format_answer(c)}"
            mul_steps = _pemdas_neg_mul_steps(a, b)
            if c >= product:
                mask = _compute_borrow_pattern(c, product)
            else:
                mask = _compute_borrow_pattern(product, c)
            steps = (
                ReasoningStep(content=f"${expr}$", operation="setup"),
            ) + mul_steps + (
                ReasoningStep(content=f"${_format_negative(-product)} + {format_answer(c)}$", operation="add"),
                ReasoningStep(content=mask, operation="borrow"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "neg_a_times_neg_b_plus_c":
            # (-a) × (-b) + c — double negative, product positive
            for _ in range(max_attempts):
                a = self._get_small_operand(difficulty, rng)
                b = self._get_small_operand(difficulty, rng)
                c = self._get_operand(difficulty, rng)
                product = a * b
                result = product + c
                if abs(result) <= max_result:
                    break
            expr = f"({MINUS}{format_answer(a)}) {TIMES} ({MINUS}{format_answer(b)}) + {format_answer(c)}"
            mul_steps = _pemdas_neg_mul_steps(a, b)
            mask = _compute_carry_pattern(product, c)
            steps = (
                ReasoningStep(content=f"${expr}$", operation="setup"),
                ReasoningStep(content=f"$({MINUS}) {SCRATCH_TIMES} ({MINUS}) = (+)$", operation="sign_rule"),
            ) + mul_steps + (
                ReasoningStep(content=f"${format_answer(product)} + {format_answer(c)}$", operation="add"),
                ReasoningStep(content=mask, operation="carry"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "a_plus_neg_b_times_neg_c":
            # a + (-b) × (-c) — double negative, product positive
            for _ in range(max_attempts):
                a = self._get_operand(difficulty, rng)
                b = self._get_small_operand(difficulty, rng)
                c = self._get_small_operand(difficulty, rng)
                product = b * c
                result = a + product
                if abs(result) <= max_result:
                    break
            expr = f"{format_answer(a)} + ({MINUS}{format_answer(b)}) {TIMES} ({MINUS}{format_answer(c)})"
            mul_steps = _pemdas_neg_mul_steps(b, c)
            mask = _compute_carry_pattern(a, product)
            steps = (
                ReasoningStep(content=f"${expr}$", operation="setup"),
                ReasoningStep(content=f"$({MINUS}) {SCRATCH_TIMES} ({MINUS}) = (+)$", operation="sign_rule"),
            ) + mul_steps + (
                ReasoningStep(content=f"${format_answer(a)} + {format_answer(product)}$", operation="add"),
                ReasoningStep(content=mask, operation="carry"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        # --- Group B: Parentheses + multiplication patterns ---

        elif pattern == "paren_a_plus_neg_b_times_c":
            # (a + (-b)) × c — resolve parens first, then multiply
            for _ in range(max_attempts):
                a = self._get_operand(difficulty, rng)
                b = self._get_operand(difficulty, rng)
                c = self._get_small_operand(difficulty, rng)
                inner = a - b
                abs_inner = abs(inner)
                result = inner * c
                # inner == 0 (a == b) makes the paren_result line ($= 0$) byte-duplicate
                # the multiplication's compute line (0 × c → $= 0$), and is degenerate.
                if abs(result) <= max_result and 1 <= abs_inner <= self._max_inner:
                    break
            expr = f"({format_answer(a)} + ({MINUS}{format_answer(b)})) {TIMES} {format_answer(c)}"
            if a >= b:
                inner_mask = _compute_borrow_pattern(a, b)
            else:
                inner_mask = _compute_borrow_pattern(b, a)
            mul_steps = _pemdas_neg_mul_steps(abs_inner, c)
            steps_list = [
                ReasoningStep(content=f"${expr}$", operation="setup"),
                ReasoningStep(content=inner_mask, operation="borrow"),
                ReasoningStep(content=f"$= {_format_negative(inner)}$", operation="paren_result"),
            ]
            if inner < 0:
                steps_list.append(ReasoningStep(content=f"$({MINUS}) {SCRATCH_TIMES} (+) = ({MINUS})$", operation="sign_rule"))
            steps_list.extend(mul_steps)
            if inner < 0:
                steps_list.append(ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"))
            steps = tuple(steps_list)

        elif pattern == "neg_paren_a_plus_b_times_c":
            # -(a + b) × c — generate sum first to bound multiplication size
            for _ in range(max_attempts):
                c = self._get_small_operand(difficulty, rng)
                inner = rng.randint(100, self._max_inner)
                # Split into plausible addends (each ≥ 20% of sum)
                lo = max(1, inner // 5)
                a = rng.randint(lo, inner - lo)
                b = inner - a
                result = -inner * c
                if abs(result) <= max_result:
                    break
            expr = f"{MINUS}({format_answer(a)} + {format_answer(b)}) {TIMES} {format_answer(c)}"
            inner_mask = _compute_carry_pattern(a, b)
            mul_steps = _pemdas_neg_mul_steps(inner, c)
            steps = (
                ReasoningStep(content=f"${expr}$", operation="setup"),
                ReasoningStep(content=inner_mask, operation="carry"),
                ReasoningStep(content=f"$= {_format_negative(-inner)}$", operation="negate_parentheses"),
                ReasoningStep(content=f"$({MINUS}) {SCRATCH_TIMES} (+) = ({MINUS})$", operation="sign_rule"),
            ) + mul_steps + (
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "a_times_neg_b_plus_c_paren":
            # a × (-b + c) — resolve parens first, then multiply
            for _ in range(max_attempts):
                a = self._get_small_operand(difficulty, rng)
                b = self._get_operand(difficulty, rng)
                c = self._get_operand(difficulty, rng)
                inner = c - b
                abs_inner = abs(inner)
                result = a * inner
                if abs(result) <= max_result and abs_inner <= self._max_inner:
                    break
            expr = f"{format_answer(a)} {TIMES} ({MINUS}{format_answer(b)} + {format_answer(c)})"
            if c >= b:
                inner_mask = _compute_borrow_pattern(c, b)
            else:
                inner_mask = _compute_borrow_pattern(b, c)
            mul_steps = _pemdas_neg_mul_steps(a, abs_inner)
            steps_list = [
                ReasoningStep(content=f"${expr}$", operation="setup"),
                ReasoningStep(content=inner_mask, operation="borrow"),
                ReasoningStep(content=f"$= {format_answer(a)} {SCRATCH_TIMES} ({_format_negative(inner)})$", operation="paren_result"),
            ]
            if inner < 0:
                steps_list.append(ReasoningStep(content=f"$(+) {SCRATCH_TIMES} ({MINUS}) = ({MINUS})$", operation="sign_rule"))
            steps_list.extend(mul_steps)
            if inner < 0:
                steps_list.append(ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"))
            steps = tuple(steps_list)

        elif pattern == "neg_a_times_b_minus_c_paren":
            # (-a) × (b - c) — resolve parens, always has sign from (-a)
            for _ in range(max_attempts):
                a = self._get_small_operand(difficulty, rng)
                b = self._get_operand(difficulty, rng)
                c = self._get_operand(difficulty, rng)
                inner = b - c
                abs_inner = abs(inner)
                result = (-a) * inner
                if abs(result) <= max_result and abs_inner <= self._max_inner:
                    break
            expr = f"({MINUS}{format_answer(a)}) {TIMES} ({format_answer(b)} {MINUS} {format_answer(c)})"
            if b >= c:
                inner_mask = _compute_borrow_pattern(b, c)
            else:
                inner_mask = _compute_borrow_pattern(c, b)
            mul_steps = _pemdas_neg_mul_steps(a, abs_inner)
            steps_list = [
                ReasoningStep(content=f"${expr}$", operation="setup"),
                ReasoningStep(content=inner_mask, operation="borrow"),
                ReasoningStep(content=f"$= ({MINUS}{format_answer(a)}) {SCRATCH_TIMES} ({_format_negative(inner)})$", operation="paren_result"),
            ]
            if inner >= 0:
                steps_list.append(ReasoningStep(content=f"$({MINUS}) {SCRATCH_TIMES} (+) = ({MINUS})$", operation="sign_rule"))
            else:
                steps_list.append(ReasoningStep(content=f"$({MINUS}) {SCRATCH_TIMES} ({MINUS}) = (+)$", operation="sign_rule"))
            steps_list.extend(mul_steps)
            # When result is negative the sign changes the displayed magnitude, so the
            # result line genuinely adds the sign. When result >= 0 the multiplication's
            # final compute line already shows the answer, so an appended result line would
            # byte-duplicate it (mirrors the other paren patterns above).
            if result < 0:
                steps_list.append(ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"))
            steps = tuple(steps_list)

        # --- Group C: Division patterns ---

        elif pattern == "a_div_neg_b_plus_c":
            # a ÷ (-b) + c — division already has full steps, keep as-is
            for _ in range(max_attempts):
                b = self._get_small_operand(difficulty, rng)
                quotient = rng.randint(*self._div_q_range)
                a = b * quotient
                c = self._get_operand(difficulty, rng)
                div_result = -quotient
                result = div_result + c
                if abs(result) <= max_result and a <= self._max_dividend:
                    break
            expr = f"{format_answer(a)} {DIV} ({MINUS}{format_answer(b)}) + {format_answer(c)}"
            long_div_steps = _make_long_division_steps(a, b, quotient)
            divide_steps = long_div_steps[1:-1]
            abs_div_result = abs(div_result)
            if c > abs_div_result:
                mask = _compute_borrow_pattern(c, abs_div_result)
            else:
                mask = _compute_borrow_pattern(abs_div_result, c)
            steps = (
                ReasoningStep(content=f"${format_answer(a)} {SCRATCH_DIV} ({MINUS}{format_answer(b)}) + {format_answer(c)}$", operation="setup"),
                ReasoningStep(content=f"$(+) {SCRATCH_DIV} ({MINUS}) = ({MINUS})$", operation="sign_rule"),
            ) + divide_steps + (
                ReasoningStep(content=f"$= {_format_negative(div_result)} + {format_answer(c)}$", operation="divide"),
                ReasoningStep(content=mask, operation="borrow"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        elif pattern == "neg_a_div_neg_b_times_c":
            # (-a) ÷ (-b) × c — division then multiplication
            for _ in range(max_attempts):
                b = self._get_small_operand(difficulty, rng)
                quotient = rng.randint(*self._div_q_range)
                a = b * quotient
                c = self._get_small_operand(difficulty, rng)
                result = quotient * c
                if abs(result) <= max_result and a <= self._max_dividend:
                    break
            expr = f"({MINUS}{format_answer(a)}) {DIV} ({MINUS}{format_answer(b)}) {TIMES} {format_answer(c)}"
            long_div_steps = _make_long_division_steps(a, b, quotient)
            divide_steps = long_div_steps[1:-1]
            mul_steps = _pemdas_neg_mul_steps(quotient, c)
            steps = (
                ReasoningStep(content=f"${expr}$", operation="setup"),
                ReasoningStep(content=f"$({MINUS}) {SCRATCH_DIV} ({MINUS}) = (+)$", operation="sign_rule"),
            ) + divide_steps + (
                ReasoningStep(content=f"$= {format_answer(quotient)}$", operation="divide_result"),
            ) + mul_steps

        else:
            # Dead-code fallback (all 10 patterns handled above)
            a, b, c = 100, 20, 5
            product = b * c
            result = -a + product
            expr = f"({MINUS}{format_answer(a)}) + {format_answer(b)} {TIMES} {format_answer(c)}"
            mul_steps = _pemdas_neg_mul_steps(b, c)
            if product > a:
                mask = _compute_borrow_pattern(product, a)
            else:
                mask = _compute_borrow_pattern(a, product)
            steps = (
                ReasoningStep(content=f"${expr}$", operation="setup"),
            ) + mul_steps + (
                ReasoningStep(content=f"$({MINUS}{format_answer(a)}) + {format_answer(product)}$", operation="add"),
                ReasoningStep(content=mask, operation="borrow"),
                ReasoningStep(content=f"$= {_format_negative(result)}$", operation="result"),
            )

        # Symbol spin draws from the caller's rng; a fresh `random.Random()`
        # here would be OS-seeded and make the question unreproducible.
        times_sym = spin_times(rng)
        div_sym = spin_div(rng)
        question_expr = expr.replace("\u00d7", times_sym).replace("\u00f7", div_sym)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${question_expr}$?",
            steps=steps,
            answer=_format_negative(result),
            stage=self.stage,
            domain=self.domain,
            problem_type=self.problem_types[0],
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()


@GeneratorRegistry.register("pemdas_negative_2za")
class PemdasNegative2zg(PemdasNegative2zf):
    """PEMDAS with negative numbers for stage 2.32 (5-6 digit operands).

    Inherits all pattern logic from PemdasNegative2zf, only overrides
    operand ranges and result limits for larger digit counts.
    """

    _max_result = 99_999_999
    _max_inner = 99_999
    _div_q_range = (100, 1000)
    _max_dividend = 999_999

    @property
    def stage(self) -> str:
        return "2.32"

    @property
    def problem_types(self) -> List[str]:
        return ["pemdas_negative_5_6digit"]

    def _get_operand(self, difficulty: float, rng) -> int:  # noqa: ARG002
        return rng.randint(10000, 999999)

    def _get_small_operand(self, difficulty: float, rng) -> int:  # noqa: ARG002
        return rng.randint(2, 99)


# =============================================================================
# Exports
# =============================================================================

__all__ = [
    # Deprecated V1 Stubs (backward compatibility)
    "AdditionSubstage2a",
    "SubtractionSubstage2b",
    "MultiplicationSubstage2c",
    "Multiplication2x2_2c2",
    "Multiplication3x1_2c3",
    "Multiplication2x3_2c4",
    "DivisionSubstage2d",
    "ModulusSubstage2e",
    "Addition3Digit2f",
    "Subtraction3Digit2g",
    "Addition4Digit2h",
    "Subtraction4Digit2i",
    "Multiplication3Digit2j",
    "Division3Digit2k",
    "Multiplication4Digit2l",
    "Division4Digit2m",
    "MixedAddSub2n",
    "MixedAll3Digit2o",
    "MixedAll4Digit2p",
    "Comparison2u",
    "Comparison2v",
    "Comparison2w",
    "Comparison2x",
    "NegativeAddSub2y",
    "NegativeMulDiv2z",
    "NegativeComparison2za",
    # Active Generators (no v2 replacement)
    "NegativeMixed2zb",
    "PemdasNegative2zc",
    "NegativeMixed2zd",
    "NegativeMixed230_1",
    "NegativeMixed230_2",
    "NegativeMixed230_3",
    "NegativeMixed2ze",
    "PemdasNegative2zf",
    "PemdasNegative2zg",
    # Constants (used by v2 modules)
    "COMPARISON_EVAL",
    "COMPARISON_SPINNERS",
    "COMPARISON_OPS_KEYS",
    "COMPARISON_OPS",
    # Helper functions (used by v2 modules)
    "_make_long_division_steps",
    "_format_negative",
    # Re-exported symbols
    "spin_times",
    "spin_div",
    "spin_mod",
    "SCRATCH_TIMES",
    "SCRATCH_DIV",
    "SCRATCH_MOD",
    "SCRATCH_MINUS",
    "SCRATCH_PLUS",
]


# =============================================================================
# Backward Compatibility - Import Bridge to V2 Generators
# =============================================================================

# Addition v2 generators
from olympiad_data.generators.arithmetic.addition_v2 import (
    AdditionGenerator,
    Addition2aV2,
    Addition2fV2,
    Addition2hV2,
)

# Subtraction v2 generators
from olympiad_data.generators.arithmetic.subtraction_v2 import (
    SubtractionGenerator,
    Subtraction2bV2,
    Subtraction2gV2,
    Subtraction2iV2,
)

# Multiplication v2 generators
from olympiad_data.generators.arithmetic.multiplication_v2 import (
    MultiplicationGenerator,
    Multiplication2cV2,
    Multiplication2c2V2,
    Multiplication2c3V2,
    Multiplication2c4V2,
    Multiplication2jV2,
    Multiplication2lV2,
)

# Division v2 generators
from olympiad_data.generators.arithmetic.division_v2 import (
    DivisionGenerator,
    Division2dV2,
    Division2kV2,
    Division2mV2,
)

# Modulus v2 generators
from olympiad_data.generators.arithmetic.modulus_v2 import (
    ModulusGenerator,
    ModulusGenerator2e,
)

# Mixed operations v2 generators
from olympiad_data.generators.arithmetic.mixed_v2 import (
    MixedOpsGenerator,
    MixedAddSub2n as MixedAddSub2nV2,
)

# Comparison v2 generators
from olympiad_data.generators.arithmetic.comparison_v2 import (
    ComparisonGenerator,
)

# Negative operations v2 generators
from olympiad_data.generators.arithmetic.negative_v2 import (
    NegativeAddSubGenerator,
    NegativeMulDivGenerator,
    NegativeComparisonGenerator,
)

# Update __all__ to include v2 generators for backward compatibility
__all__.extend([
    # V2 Base Classes
    "AdditionGenerator",
    "SubtractionGenerator",
    "MultiplicationGenerator",
    "DivisionGenerator",
    "ModulusGenerator",
    "MixedOpsGenerator",
    "ComparisonGenerator",
    "NegativeAddSubGenerator",
    "NegativeMulDivGenerator",
    "NegativeComparisonGenerator",
    # V2 Stage-specific generators
    "Addition2aV2",
    "Addition2fV2",
    "Addition2hV2",
    "Subtraction2bV2",
    "Subtraction2gV2",
    "Subtraction2iV2",
    "Multiplication2cV2",
    "Multiplication2c2V2",
    "Multiplication2c3V2",
    "Multiplication2c4V2",
    "Multiplication2jV2",
    "Multiplication2lV2",
    "Division2dV2",
    "Division2kV2",
    "Division2mV2",
    "ModulusGenerator2e",
    "MixedAddSub2nV2",
])
