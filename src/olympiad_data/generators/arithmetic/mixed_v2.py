"""
Mixed operations generators v2 for Stage 2.

This module provides config-driven generators for mixed operation problems:
- Stage 2n: Mixed addition/subtraction with 3-4 digit numbers

Unlike binary operation generators, mixed generators randomly select an
operation for each problem and delegate to operation-specific logic.

Design:
- Config-driven with StageConfig for digit ranges and difficulty tiers
- Deterministic via _rng parameter for reproducibility
- Simple reasoning steps for add/sub, detailed steps for mul/div
- Clean division (integer results only)
"""

import random
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.generators.base import (
    Domain,
    Problem,
    ProblemGenerator,
    ReasoningStep,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.digit_format import format_answer
from olympiad_data.core.symbol_spin import (
    spin_times,
    spin_div,
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
)
from olympiad_data.generators.reasoning.arithmetic import (
    _compute_carry_pattern,
    _compute_borrow_pattern,
    PlaceValueMultiplicationStrategy,
)

# Import helper for long division steps
from olympiad_data.generators.arithmetic.substage_basic import _make_long_division_steps


class MixedOpsGenerator(ProblemGenerator):
    """
    Base class for mixed operation generators.

    Randomly selects an operation (add, sub, or add/sub/mul/div) and
    generates appropriate problems with operation-specific reasoning steps.

    Subclasses configure:
    - Which operations to include
    - Digit ranges via StageConfig
    - Difficulty tiers for parameter scaling
    """

    def __init__(
        self,
        stage_id: str,
        config: "StageConfig",
        operations: List[str],
    ):
        """
        Initialize mixed ops generator.

        Args:
            stage_id: Stage identifier (e.g., "2n", "2o", "2p")
            config: StageConfig with digit ranges and difficulty tiers
            operations: List of operations to randomly select from
                       (e.g., ["add", "sub"] or ["add", "sub", "mul", "div"])
        """
        super().__init__()
        self._stage_id = stage_id
        self._config = config
        self._operations = operations

    @property
    def stage(self) -> str:
        """Return the stage identifier."""
        return self._stage_id

    @property
    def domain(self) -> Domain:
        """Return the mathematical domain from config."""
        return self._config.domain

    @property
    def problem_types(self) -> List[str]:
        """Return the problem type from config."""
        return [self._config.problem_type]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        """
        Generate a mixed operation problem.

        Args:
            problem_type: Ignored (single type per generator)
            difficulty: Difficulty level 0.0-1.0
            _rng: Random number generator for reproducibility
            **kwargs: Legacy parameters (ignored)

        Returns:
            A Problem instance with the generated question and solution
        """
        rng = _rng if _rng is not None else random.Random()

        # Select operation randomly
        op = rng.choice(self._operations)

        # Get difficulty parameters
        params = self._config.get_params_for_difficulty(difficulty)

        # Generate based on operation
        if op == "add":
            return self._generate_addition(params, difficulty, rng)
        elif op == "sub":
            return self._generate_subtraction(params, difficulty, rng)
        elif op == "mul":
            return self._generate_multiplication(params, difficulty, rng)
        elif op == "div":
            return self._generate_division(params, difficulty, rng)
        else:
            raise ValueError(f"Unknown operation: {op}")

    def _generate_addition(
        self,
        params: Dict[str, Any],
        difficulty: float,
        rng: random.Random,
    ) -> Problem:
        """Generate an addition problem."""
        min_val, max_val = params["min_val"], params["max_val"]

        a = rng.randint(min_val, max_val)
        b = rng.randint(min_val, max_val)
        result = a + b

        # Format
        a_fmt = format_answer(a)
        b_fmt = format_answer(b)
        result_fmt = format_answer(result)

        carry = _compute_carry_pattern(a, b)
        steps = (
            ReasoningStep(content=f"${a_fmt} {SCRATCH_PLUS} {b_fmt}$", operation="setup"),
            ReasoningStep(content=carry, operation="carry"),
            ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
        )

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} + {b_fmt}$?",
            steps=steps,
            answer=result_fmt,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _generate_subtraction(
        self,
        params: Dict[str, Any],
        difficulty: float,
        rng: random.Random,
    ) -> Problem:
        """Generate a subtraction problem."""
        min_val, max_val = params["min_val"], params["max_val"]

        a = rng.randint(min_val, max_val)
        b = rng.randint(min_val, max_val)

        # Ensure a >= b for non-negative result
        if a < b:
            a, b = b, a

        result = a - b

        # Format
        a_fmt = format_answer(a)
        b_fmt = format_answer(b)
        result_fmt = format_answer(result)

        borrow = _compute_borrow_pattern(a, b)
        steps = (
            ReasoningStep(content=f"${a_fmt} {SCRATCH_MINUS} {b_fmt}$", operation="setup"),
            ReasoningStep(content=borrow, operation="borrow"),
            ReasoningStep(content=f"$= {result_fmt}$", operation="result"),
        )

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} - {b_fmt}$?",
            steps=steps,
            answer=result_fmt,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _generate_multiplication(
        self,
        params: Dict[str, Any],
        difficulty: float,
        rng: random.Random,
    ) -> Problem:
        """Generate a multiplication problem with detailed steps."""
        # Get operand ranges - multiplication uses smaller ranges to control result size
        a_min, a_max = params["mul_a_min"], params["mul_a_max"]
        b_min, b_max = params["mul_b_min"], params["mul_b_max"]

        a = rng.randint(a_min, a_max)
        b = rng.randint(b_min, b_max)
        result = a * b

        # Get symbol for question
        times_sym = spin_times(rng)

        # Format
        a_fmt = format_answer(a)
        b_fmt = format_answer(b)
        result_fmt = format_answer(result)

        # Generate detailed multiplication steps via reusable strategy
        strategy = PlaceValueMultiplicationStrategy()
        steps = strategy.generate_steps({"a": a, "b": b, "result": result})

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_fmt} {times_sym} {b_fmt}$?",
            steps=steps,
            answer=result_fmt,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _generate_division(
        self,
        params: Dict[str, Any],
        difficulty: float,
        rng: random.Random,
    ) -> Problem:
        """Generate a clean division problem (integer result only)."""
        # Get operand ranges for division
        divisor_min, divisor_max = params["div_divisor_min"], params["div_divisor_max"]
        quotient_min, quotient_max = params["div_quotient_min"], params["div_quotient_max"]

        # Generate clean division: divisor * quotient = dividend
        divisor = rng.randint(divisor_min, divisor_max)
        quotient = rng.randint(quotient_min, quotient_max)
        dividend = divisor * quotient

        # Get symbol for question
        div_sym = spin_div(rng)

        # Format
        dividend_fmt = format_answer(dividend)
        divisor_fmt = format_answer(divisor)
        quotient_fmt = format_answer(quotient)

        # Generate long division steps
        steps = _make_long_division_steps(dividend, divisor, quotient)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${dividend_fmt} {div_sym} {divisor_fmt}$?",
            steps=steps,
            answer=quotient_fmt,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(quotient),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly - each operation generates its own steps."""
        return ()


# =============================================================================
# Factory Functions and Registry
# =============================================================================


def create_mixed_add_sub_3digit_generator_v2() -> MixedOpsGenerator:
    """
    Create generator for Stage 2n: Mixed addition/subtraction with 3-4 digit numbers.

    Returns:
        MixedOpsGenerator configured for 2n
    """
    from olympiad_data.generators.config.arithmetic_stages import MIXED_2N_CONFIG

    return MixedOpsGenerator(
        stage_id="2.14",
        config=MIXED_2N_CONFIG,
        operations=["add", "sub"],
    )


def create_mixed_all_ops_3digit_generator() -> MixedOpsGenerator:
    """
    Create generator for Stage 2.14: Mixed all operations with 3-digit numbers.

    Returns:
        MixedOpsGenerator configured for 2.14
    """
    from olympiad_data.generators.config.arithmetic_stages import MIXED_ALL_OPS_3DIGIT_CONFIG

    return MixedOpsGenerator(
        stage_id="2.14",
        config=MIXED_ALL_OPS_3DIGIT_CONFIG,
        operations=["add", "sub", "mul", "div"],
    )


def create_mixed_all_ops_4digit_generator() -> MixedOpsGenerator:
    """
    Create generator for Stage 2.15: Mixed all operations with 4-digit numbers.

    Returns:
        MixedOpsGenerator configured for 2.15
    """
    from olympiad_data.generators.config.arithmetic_stages import MIXED_ALL_OPS_4DIGIT_CONFIG

    return MixedOpsGenerator(
        stage_id="2.15",
        config=MIXED_ALL_OPS_4DIGIT_CONFIG,
        operations=["add", "sub", "mul", "div"],
    )


# =============================================================================
# Wrapper Classes for Registry
# =============================================================================


@GeneratorRegistry.register("mixed_add_sub_3digit_2n", override=True)
class MixedAddSub2n(MixedOpsGenerator):
    """Mixed addition/subtraction for Stage 2n (3-4 digits) - v2 implementation (replaces original)."""

    def __init__(self):
        from olympiad_data.generators.config.arithmetic_stages import MIXED_2N_CONFIG

        super().__init__(
            stage_id="2.14",
            config=MIXED_2N_CONFIG,
            operations=["add", "sub"],
        )


@GeneratorRegistry.register("mixed_all_ops_3digit")
class MixedAllOps3Digit(MixedOpsGenerator):
    """Mixed all operations (add/sub/mul/div) for Stage 2.14 (3 digits)."""

    def __init__(self):
        from olympiad_data.generators.config.arithmetic_stages import MIXED_ALL_OPS_3DIGIT_CONFIG

        super().__init__(
            stage_id="2.14",
            config=MIXED_ALL_OPS_3DIGIT_CONFIG,
            operations=["add", "sub", "mul", "div"],
        )


@GeneratorRegistry.register("mixed_all_ops_4digit")
class MixedAllOps4Digit(MixedOpsGenerator):
    """Mixed all operations (add/sub/mul/div) for Stage 2.15 (4 digits)."""

    def __init__(self):
        from olympiad_data.generators.config.arithmetic_stages import MIXED_ALL_OPS_4DIGIT_CONFIG

        super().__init__(
            stage_id="2.15",
            config=MIXED_ALL_OPS_4DIGIT_CONFIG,
            operations=["add", "sub", "mul", "div"],
        )


__all__ = [
    "MixedOpsGenerator",
    "MixedAddSub2n",
    "MixedAllOps3Digit",
    "MixedAllOps4Digit",
]
