"""
Negative number operation generators (v2).

This module provides refactored generators for negative number operations,
following the config-driven architecture while maintaining compatibility with
the pattern-based generation approach required for these operation types.

Unlike simple binary operations, negative number operations require:
- Pattern selection (e.g., pos_neg, neg_pos, neg_neg)
- Sign rule reasoning steps
- Support for PEMDAS expressions with multiple operands
- Comparison operators returning boolean results

Generators:
- NegativeAddSubGenerator: Addition/subtraction with negative numbers (2.24)
- NegativeMulDivGenerator: Multiplication/division with negative numbers (2.25)
- NegativeComparisonGenerator: Comparison operations with negatives (2.26)
- NegativeMixedGenerator: Mixed operations with negatives (future)
- PemdasNegativeGenerator: PEMDAS with negatives (future)
"""

from __future__ import annotations

import random
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.core.digit_format import format_answer
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.arithmetic.comparison_v2 import TRUTH_ANSWER_KEY
from olympiad_data.generators.config.types import StageConfig
from olympiad_data.generators.arithmetic.substage_basic import (
    SCRATCH_PLUS,
    SCRATCH_MINUS,
    SCRATCH_TIMES,
    SCRATCH_DIV,
    spin_times,
    spin_div,
    COMPARISON_OPS_KEYS,
    COMPARISON_SPINNERS,
    COMPARISON_EVAL,
    _format_negative,
    _make_long_division_steps,
)
from olympiad_data.generators.arithmetic.comparison_v2 import comparison_steps
from olympiad_data.generators.reasoning.arithmetic import (
    PlaceValueMultiplicationStrategy,
    DistributiveStrategy,
)


class NegativeAddSubGenerator(ProblemGenerator):
    """
    Generator for addition/subtraction with negative numbers.

    Patterns covered (equal probability):
    - a + (−b): positive + negative
    - (−a) + b: negative + positive
    - (−a) + (−b): negative + negative
    - a − (−b): double negative
    - (−a) − b: negative minus positive
    - (−a) − (−b): two negatives in subtraction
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
        """Generate a negative addition/subtraction problem."""
        rng = _rng if _rng is not None else random.Random()

        # Get difficulty parameters
        params = self._config.get_params_for_difficulty(difficulty)
        min_val = params["min_val"]
        max_val = params["max_val"]

        # Generate two positive magnitudes
        a = rng.randint(min_val, max_val)
        b = rng.randint(min_val, max_val)

        # Choose pattern (equal probability among 6 patterns)
        pattern = rng.choice([
            "a_plus_neg_b",      # a + (−b)
            "neg_a_plus_b",      # (−a) + b
            "neg_a_plus_neg_b",  # (−a) + (−b)
            "a_minus_neg_b",     # a − (−b)
            "neg_a_minus_b",     # (−a) − b
            "neg_a_minus_neg_b", # (−a) − (−b)
        ])

        problem_data = {"a": a, "b": b, "pattern": pattern}
        result = self._compute_result(a, b, pattern)
        problem_data["result"] = result

        steps = self.generate_reasoning(problem_data)
        question_str = self._format_question(a, b, pattern)

        # Format answer (handle negative)
        if result < 0:
            formatted_answer = f"−{format_answer(abs(result))}"
        else:
            formatted_answer = format_answer(result)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${question_str}$?",
            steps=steps,
            answer=formatted_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _compute_result(self, a: int, b: int, pattern: str) -> int:
        """Compute result for each pattern."""
        if pattern == "a_plus_neg_b":
            return a + (-b)
        elif pattern == "neg_a_plus_b":
            return (-a) + b
        elif pattern == "neg_a_plus_neg_b":
            return (-a) + (-b)
        elif pattern == "a_minus_neg_b":
            return a - (-b)
        elif pattern == "neg_a_minus_b":
            return (-a) - b
        elif pattern == "neg_a_minus_neg_b":
            return (-a) - (-b)
        else:
            raise ValueError(f"Unknown pattern: {pattern}")

    def _format_question(self, a: int, b: int, pattern: str) -> str:
        """Format question string for each pattern."""
        a_fmt = format_answer(a)
        b_fmt = format_answer(b)

        if pattern == "a_plus_neg_b":
            return f"{a_fmt} + (−{b_fmt})"
        elif pattern == "neg_a_plus_b":
            return f"(−{a_fmt}) + {b_fmt}"
        elif pattern == "neg_a_plus_neg_b":
            return f"(−{a_fmt}) + (−{b_fmt})"
        elif pattern == "a_minus_neg_b":
            return f"{a_fmt} − (−{b_fmt})"
        elif pattern == "neg_a_minus_b":
            return f"(−{a_fmt}) − {b_fmt}"
        elif pattern == "neg_a_minus_neg_b":
            return f"(−{a_fmt}) − (−{b_fmt})"
        else:
            raise ValueError(f"Unknown pattern: {pattern}")

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate 3-step reasoning for negative addition/subtraction."""
        a = problem_data["a"]
        b = problem_data["b"]
        pattern = problem_data["pattern"]
        result = problem_data["result"]

        a_fmt = format_answer(a)
        b_fmt = format_answer(b)

        # Format result
        if result < 0:
            result_fmt = f"−{format_answer(abs(result))}"
        else:
            result_fmt = format_answer(result)

        # Step 1: Setup
        setup_str = self._format_question(a, b, pattern)
        step1 = ReasoningStep(content=f"${setup_str}$", operation="setup")

        # Step 2: Simplification based on pattern
        if pattern == "a_plus_neg_b":
            simplify_str = f"{a_fmt} − {b_fmt}"
        elif pattern == "neg_a_plus_b":
            simplify_str = f"{b_fmt} − {a_fmt}"
        elif pattern == "neg_a_plus_neg_b":
            simplify_str = f"−({a_fmt} + {b_fmt})"
        elif pattern == "a_minus_neg_b":
            simplify_str = f"{a_fmt} + {b_fmt}"
        elif pattern == "neg_a_minus_b":
            simplify_str = f"−({a_fmt} + {b_fmt})"
        elif pattern == "neg_a_minus_neg_b":
            simplify_str = f"{b_fmt} − {a_fmt}"
        else:
            simplify_str = result_fmt

        step2 = ReasoningStep(content=f"$= {simplify_str}$", operation="simplify")

        # Step 3: Result
        step3 = ReasoningStep(content=f"$= {result_fmt}$", operation="result")

        return (step1, step2, step3)

    def validate(self, problem: Problem) -> bool:
        """Validate the result is within expected range."""
        if problem.numeric_answer is None:
            return False
        # Result range depends on config max_val
        params = self._config.get_params_for_difficulty(1.0)
        max_mag = params["max_val"]
        max_result = 2 * max_mag
        return -max_result <= problem.numeric_answer <= max_result


class NegativeMulDivGenerator(ProblemGenerator):
    """
    Generator for multiplication/division with negative numbers.

    Patterns covered (equal probability):
    - a × (−b): positive × negative = negative
    - (−a) × b: negative × positive = negative
    - (−a) × (−b): negative × negative = positive
    - a ÷ (−b): positive ÷ negative = negative
    - (−a) ÷ b: negative ÷ positive = negative
    - (−a) ÷ (−b): negative ÷ negative = positive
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
        """Generate a negative multiplication/division problem."""
        rng = _rng if _rng is not None else random.Random()

        params = self._config.get_params_for_difficulty(difficulty)
        min_val = params["min_val"]
        max_val = params["max_val"]

        # Choose operation first
        is_multiplication = rng.random() < 0.5

        # Choose sign pattern (3 patterns per operation)
        sign_pattern = rng.choice([
            "pos_neg",
            "neg_pos",
            "neg_neg",
        ])

        if is_multiplication:
            # Generate two values with mixed digit counts.
            # 3-digit operands are only reachable when max_val >= 100
            # (low-difficulty tiers cap max_val at 99 — "2-digit only").
            digit_choices = [2, 3] if max_val >= 100 else [2]
            a_digits = rng.choice(digit_choices)
            b_digits = rng.choice(digit_choices)

            if a_digits == 2:
                a = rng.randint(max(10, min_val), min(99, max_val))
            else:
                a = rng.randint(max(100, min_val), max_val)

            if b_digits == 2:
                b = rng.randint(max(10, min_val), min(99, max_val))
            else:
                b = rng.randint(max(100, min_val), max_val)

            # Commutativity: 50% chance to swap
            if rng.random() < 0.5:
                a, b = b, a

            operation = "mul"
        else:
            # Division: generate clean (divisor × quotient = dividend)
            quot_min = params.get("quot_min", 2)
            quot_max = params.get("quot_max", 20)
            quotient = rng.randint(quot_min, quot_max)

            # Divisor range (2-3 digit); 3-digit only reachable when max_val >= 100.
            divisor_digit_choices = [2, 3] if max_val >= 100 else [2]
            divisor_digits = rng.choice(divisor_digit_choices)
            if divisor_digits == 2:
                divisor = rng.randint(10, 99)
            else:
                divisor = rng.randint(100, min(999, max_val))

            dividend = divisor * quotient
            a, b = dividend, divisor
            operation = "div"

        problem_data = {
            "a": a,
            "b": b,
            "sign_pattern": sign_pattern,
            "operation": operation,
        }
        result = self._compute_result(problem_data)
        problem_data["result"] = result

        steps = self.generate_reasoning(problem_data)
        question_str = self._format_question(problem_data, rng)

        # Format answer (handle negative)
        if result < 0:
            formatted_answer = f"−{format_answer(abs(result))}"
        else:
            formatted_answer = format_answer(result)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${question_str}$?",
            steps=steps,
            answer=formatted_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _compute_result(self, problem_data: Dict[str, Any]) -> int:
        """Compute result based on operation and sign pattern."""
        a = problem_data["a"]
        b = problem_data["b"]
        sign_pattern = problem_data["sign_pattern"]
        operation = problem_data["operation"]

        # Determine sign of operands
        if sign_pattern == "pos_neg":
            a_signed = a
            b_signed = -b
        elif sign_pattern == "neg_pos":
            a_signed = -a
            b_signed = b
        elif sign_pattern == "neg_neg":
            a_signed = -a
            b_signed = -b
        else:
            raise ValueError(f"Unknown sign pattern: {sign_pattern}")

        if operation == "mul":
            return a_signed * b_signed
        else:  # div
            return a_signed // b_signed

    def _format_question(self, problem_data: Dict[str, Any], rng: random.Random) -> str:
        """Format question string with proper symbols."""
        a = problem_data["a"]
        b = problem_data["b"]
        sign_pattern = problem_data["sign_pattern"]
        operation = problem_data["operation"]

        a_fmt = format_answer(a)
        b_fmt = format_answer(b)
        op_sym = spin_times(rng) if operation == "mul" else spin_div(rng)

        if sign_pattern == "pos_neg":
            return f"{a_fmt} {op_sym} (−{b_fmt})"
        elif sign_pattern == "neg_pos":
            return f"(−{a_fmt}) {op_sym} {b_fmt}"
        elif sign_pattern == "neg_neg":
            return f"(−{a_fmt}) {op_sym} (−{b_fmt})"
        else:
            raise ValueError(f"Unknown sign pattern: {sign_pattern}")

    def _get_sign_rule(self, sign_pattern: str, operation: str) -> str:
        """Get the sign rule explanation for the scratchpad."""
        op_sym = SCRATCH_TIMES if operation == "mul" else SCRATCH_DIV

        if sign_pattern == "pos_neg":
            return f"(+) {op_sym} (−) = (−)"
        elif sign_pattern == "neg_pos":
            return f"(−) {op_sym} (+) = (−)"
        elif sign_pattern == "neg_neg":
            return f"(−) {op_sym} (−) = (+)"
        else:
            raise ValueError(f"Unknown sign pattern: {sign_pattern}")

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning with sign rule and long division for division."""
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]
        sign_pattern = problem_data["sign_pattern"]
        operation = problem_data["operation"]

        # Format result
        if result < 0:
            result_fmt = f"−{format_answer(abs(result))}"
        else:
            result_fmt = format_answer(result)

        # Step 1: Setup
        # Create a dummy RNG for formatting (won't affect determinism since we already chose operation)
        dummy_rng = random.Random(0)
        setup_str = self._format_question(problem_data, dummy_rng)
        step1 = ReasoningStep(content=f"${setup_str}$", operation="setup")

        # Step 2: Sign rule
        sign_rule = self._get_sign_rule(sign_pattern, operation)
        step2 = ReasoningStep(content=f"${sign_rule}$", operation="sign_rule")

        if operation == "div":
            # For division: use long division steps (working with absolute values)
            # a is dividend, b is divisor, result is quotient (may be negative)
            long_div_steps = _make_long_division_steps(a, b, abs(result))

            # Skip the setup step from long division (we already have our own setup with signs)
            # Take only the divide steps (skip first setup and last result)
            divide_steps = long_div_steps[1:-1]

            # Final result with correct sign
            final_step = ReasoningStep(content=f"$= {result_fmt}$", operation="result")

            return (step1, step2) + divide_steps + (final_step,)
        else:
            # For multiplication: use full decomposition with carry masks
            abs_a = abs(a)
            abs_b = abs(b)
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
            # 2. Sign rule
            # 3. Absolute value restatement
            # 4. Multiplication steps (skip the strategy's setup step)
            # 5. Final result with correct sign

            abs_a_fmt = format_answer(abs_a)
            abs_b_fmt = format_answer(abs_b)

            step3 = ReasoningStep(
                content=f"$= {abs_a_fmt} {SCRATCH_TIMES} {abs_b_fmt}$",
                operation="abs_restatement"
            )

            # Take all steps from the strategy except:
            # - The setup step (index 0) - we have our own
            # - The final result step (index -1) - we need to apply sign
            strategy_steps = mul_steps[1:-1]

            # Final result with correct sign
            final_step = ReasoningStep(content=f"$= {result_fmt}$", operation="result")

            return (step1, step2, step3) + strategy_steps + (final_step,)

    def validate(self, problem: Problem) -> bool:
        """Validate the result is within expected range."""
        if problem.numeric_answer is None:
            return False
        # Multiplication: reasonable range based on config
        params = self._config.get_params_for_difficulty(1.0)
        max_val = params["max_val"]
        max_result = max_val * max_val
        return -max_result <= problem.numeric_answer <= max_result


class NegativeComparisonGenerator(ProblemGenerator):
    """
    Negative comparison operators.

    Covers all negative comparison patterns:
    - Negative vs positive
    - Negative vs negative
    - Negative vs zero
    - Equal negatives
    - Opposites

    Operators: <, >, ≤, ≥, =, ≠
    Answer: 1 for True, 0 for False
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
        """Generate a negative comparison problem."""
        rng = _rng if _rng is not None else random.Random()

        # Select comparison operator key first
        op_key = rng.choice(COMPARISON_OPS_KEYS)

        # Get magnitude range based on difficulty
        params = self._config.get_params_for_difficulty(difficulty)
        min_mag = params["min_mag"]
        max_mag = params["max_mag"]

        # Strategic sampling for pattern coverage (biased by operator)
        case_roll = rng.random()

        # Generate values based on operator and case
        a, b, pattern = self._generate_comparison_pair(op_key, case_roll, min_mag, max_mag, rng)

        # 50% chance to swap for commutativity
        if rng.random() < 0.5:
            a, b = b, a

        # Get spun display symbol and evaluate
        op_display = COMPARISON_SPINNERS[op_key](rng)
        result = COMPARISON_EVAL[op_key](a, b)
        answer = 1 if result else 0

        # Format numbers with UTF-8 minus
        a_fmt = _format_negative(a)
        b_fmt = _format_negative(b)

        steps = comparison_steps(a, b, op_key)

        return Problem(
            question_template=f"{{{{COMPARE_QUERY}}}} ${a_fmt} {op_display} {b_fmt}$? {TRUTH_ANSWER_KEY}",
            steps=steps,
            answer=str(answer),
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPARE_QUERY": "COMPARE_QUERY"},
            numeric_answer=float(answer),
        )

    def _generate_comparison_pair(
        self,
        op_key: str,
        case_roll: float,
        min_mag: int,
        max_mag: int,
        rng: random.Random,
    ) -> Tuple[int, int, str]:
        """Generate a comparison pair based on operator and case."""
        # For eq operator: favor equal cases
        if op_key == "eq":
            if case_roll < 0.25:  # Equal negatives
                val = -rng.randint(min_mag, max_mag)
                return val, val, "equal_neg"
            elif case_roll < 0.40:  # Zero vs zero
                return 0, 0, "zero_vs_zero"
            elif case_roll < 0.55:  # Diff = 1
                base = -rng.randint(min_mag + 1, max_mag)
                offset = rng.choice([-1, 1])
                return base, base + offset, "diff_1"
            elif case_roll < 0.70:  # Close neg
                a = -rng.randint(min_mag, max_mag)
                offset = rng.choice([-2, 2])
                return a, a + offset, "close_neg"
            else:  # Standard neg vs neg
                a = -rng.randint(min_mag, max_mag)
                b = -rng.randint(min_mag, max_mag)
                return a, b, "neg_vs_neg"

        # For ne operator: avoid equal cases
        elif op_key == "ne":
            if case_roll < 0.20:  # Neg vs pos
                a = -rng.randint(min_mag, max_mag)
                b = rng.randint(min_mag, max_mag)
                return a, b, "neg_vs_pos"
            elif case_roll < 0.40:  # Diff = 1
                base = -rng.randint(min_mag + 1, max_mag)
                offset = rng.choice([-1, 1])
                return base, base + offset, "diff_1"
            elif case_roll < 0.55:  # Opposites
                val = rng.randint(min_mag, max_mag)
                return -val, val, "opposites"
            elif case_roll < 0.70:  # Neg vs zero
                a = -rng.randint(min_mag, max_mag)
                return a, 0, "neg_vs_zero"
            else:  # Neg vs neg (not equal)
                a = -rng.randint(min_mag, max_mag)
                b = -rng.randint(min_mag, max_mag)
                while b == a:
                    b = -rng.randint(min_mag, max_mag)
                return a, b, "neg_vs_neg"

        # Standard distribution for <, >, ≤, ≥
        else:
            if case_roll < 0.15:  # Negative vs positive
                a = -rng.randint(min_mag, max_mag)
                b = rng.randint(min_mag, max_mag)
                return a, b, "neg_vs_pos"
            elif case_roll < 0.40:  # Negative vs negative
                a = -rng.randint(min_mag, max_mag)
                b = -rng.randint(min_mag, max_mag)
                return a, b, "neg_vs_neg"
            elif case_roll < 0.50:  # Negative vs zero
                a = -rng.randint(min_mag, max_mag)
                return a, 0, "neg_vs_zero"
            elif case_roll < 0.55:  # Zero vs zero
                return 0, 0, "zero_vs_zero"
            elif case_roll < 0.65:  # Equal negatives
                val = -rng.randint(min_mag, max_mag)
                return val, val, "equal_neg"
            elif case_roll < 0.75:  # Diff = 1
                base = -rng.randint(min_mag + 1, max_mag)
                offset = rng.choice([-1, 1])
                return base, base + offset, "diff_1"
            elif case_roll < 0.85:  # Opposites
                val = rng.randint(min_mag, max_mag)
                return -val, val, "opposites"
            else:  # Mixed with positive
                if rng.random() < 0.5:
                    a = rng.randint(min_mag, max_mag)
                    b = -rng.randint(min_mag, max_mag)
                else:
                    a = -rng.randint(min_mag, max_mag)
                    b = rng.randint(min_mag, max_mag)
                return a, b, "mixed"

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        return ()

    def validate(self, problem: Problem) -> bool:
        """Validate comparison result is 0 or 1."""
        if problem.numeric_answer is None:
            return False
        return problem.numeric_answer in (0.0, 1.0)


# =============================================================================
# Registry-registered generator classes
# =============================================================================

from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.config.arithmetic_stages import (
    NEGATIVE_ADD_SUB_2S_CONFIG,
    NEGATIVE_MUL_DIV_2T_CONFIG,
    NEGATIVE_COMPARISON_2U_CONFIG,
)


@GeneratorRegistry.register("negative_add_sub_2s", override=True)
class NegativeAddSub2s(NegativeAddSubGenerator):
    """Negative addition/subtraction for Stage 2.24 - v2 implementation."""

    def __init__(self):
        """Initialize with Stage 2.24 configuration."""
        super().__init__(NEGATIVE_ADD_SUB_2S_CONFIG)


@GeneratorRegistry.register("negative_mul_div_2t", override=True)
class NegativeMulDiv2t(NegativeMulDivGenerator):
    """Negative multiplication/division for Stage 2.25 - v2 implementation."""

    def __init__(self):
        """Initialize with Stage 2.25 configuration."""
        super().__init__(NEGATIVE_MUL_DIV_2T_CONFIG)


@GeneratorRegistry.register("negative_comparison_2u", override=True)
class NegativeComparison2u(NegativeComparisonGenerator):
    """Negative comparison for Stage 2.26 - v2 implementation."""

    def __init__(self):
        """Initialize with Stage 2.26 configuration."""
        super().__init__(NEGATIVE_COMPARISON_2U_CONFIG)


__all__ = [
    "NegativeAddSubGenerator",
    "NegativeMulDivGenerator",
    "NegativeComparisonGenerator",
    "NegativeAddSub2s",
    "NegativeMulDiv2t",
    "NegativeComparison2u",
]
