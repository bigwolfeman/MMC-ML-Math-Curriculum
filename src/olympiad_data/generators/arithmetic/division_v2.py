"""
Division generator v2 using BinaryOpGenerator architecture.

Division is special compared to other binary operations:
- We generate quotient and divisor FIRST, then compute dividend = divisor * quotient
- This ensures exact division (no remainders)
- The "shape" refers to the dividend digits, but we control it indirectly

For division a ÷ b = c:
- dividend (a) = divisor (b) × quotient (c)
- We generate b and c first, then compute a
- Shape matrix defines dividend digit counts, but generation is reversed
"""

from __future__ import annotations

import random
from typing import TYPE_CHECKING

from olympiad_data.generators.arithmetic.binary_op import BinaryOpGenerator
from olympiad_data.core.symbol_spin import spin_div, SCRATCH_DIV

if TYPE_CHECKING:
    from olympiad_data.generators.config.types import StageConfig
    from olympiad_data.generators.reasoning import ReasoningStrategy


__all__ = [
    "DivisionGenerator",
    "Division2dV2",
    "Division2kV2",
    "Division2k1V2",
    "Division2k2V2",
    "Division2k3V2",
    "Division2mV2",
]


class DivisionGenerator(BinaryOpGenerator):
    """
    Division generator extending BinaryOpGenerator.

    CRITICAL: Division generation is reversed from other operations.
    - For addition: generate a, b -> compute a + b
    - For division: generate b (divisor), c (quotient) -> compute a = b × c

    The shape matrix defines DIVIDEND digit counts, but we achieve this by:
    1. Selecting target dividend digit count from shape
    2. Generating divisor (b) and quotient (c) to hit that target
    3. Computing dividend (a) = b × c

    This ensures all divisions are exact (integer quotients, no remainders).

    Example:
        >>> config = DIVISION_2D_CONFIG  # 1-2 digit dividends
        >>> gen = DivisionGenerator(config, VerifyFactorizationStrategy())
        >>> problem = gen.generate(difficulty=0.5, _rng=random.Random(42))
    """

    def _compute(self, a: int, b: int) -> int:
        """
        Compute division result (integer division).

        Args:
            a: Dividend
            b: Divisor (must be non-zero)

        Returns:
            Quotient (a // b)
        """
        return a // b

    def _get_symbol(self, rng: random.Random) -> str:
        """
        Get division symbol for question template.

        Uses spin_div for symbol variation (÷, /, \\div).

        Args:
            rng: Random number generator for symbol selection

        Returns:
            LaTeX-formatted division symbol
        """
        return spin_div(rng)

    def _get_scratchpad_symbol(self) -> str:
        """
        Get fixed division symbol for reasoning steps.

        Returns:
            Fixed UTF-8 division symbol (÷)
        """
        return SCRATCH_DIV

    def _generate_operand(
        self,
        digit_count: int,
        params: dict,
        rng: random.Random,
    ) -> int:
        """
        Generate operand - OVERRIDDEN for division's special generation.

        This method is NOT used for division. Division uses _generate_division_pair
        instead to ensure exact division.

        Args:
            digit_count: Number of digits
            params: Difficulty parameters
            rng: Random number generator

        Returns:
            Random integer with digit_count digits
        """
        # This is called by parent's generate() but we override the whole flow
        # Keep implementation for potential future use
        if digit_count == 1:
            return rng.randint(1, 9)
        else:
            min_val = 10 ** (digit_count - 1)
            max_val = (10 ** digit_count) - 1
            return rng.randint(min_val, max_val)

    def generate(
        self,
        problem_type: str | None = None,
        difficulty: float = 0.5,
        *,
        max_digits: int | None = None,
        min_digits: int | None = None,
        operand_shape: "OperandShape | None" = None,
        commute: bool | None = None,
        _rng: random.Random | None = None,
    ) -> "Problem":
        """
        Generate a division problem.

        OVERRIDE: Division requires special generation logic because we must
        ensure exact division (no remainders). We generate divisor and quotient
        first, then compute dividend.

        Args:
            problem_type: Ignored (single type per generator)
            difficulty: Difficulty level 0.0-1.0
            max_digits: Legacy parameter (ignored)
            min_digits: Legacy parameter (ignored)
            operand_shape: Explicit shape (dividend digits) to use
            commute: Force commutation (ignored - division is non-commutative)
            _rng: Random number generator for reproducibility

        Returns:
            A Problem instance with exact division
        """
        rng = _rng if _rng is not None else random.Random()

        # Get shape - for division, shape.a_digits is DIVIDEND digits, shape.b_digits is DIVISOR digits
        # Commutation is ignored for division (non-commutative)
        if operand_shape is not None:
            shape = operand_shape
        else:
            # Sample from shape matrix (only use first element of tuple, ignore commutation)
            shape, _ = self._get_next_shape_variant(rng)

        # Get difficulty parameters
        params = self._config.get_params_for_difficulty(difficulty)

        # Generate divisor and quotient to achieve target dividend digit count
        divisor, quotient, dividend = self._generate_division_pair(
            target_dividend_digits=shape.a_digits,
            target_divisor_digits=shape.b_digits,
            params=params,
            rng=rng,
        )

        # Compute result (should equal quotient by construction)
        result = dividend // divisor
        assert result == quotient, f"Division mismatch: {dividend} // {divisor} = {result} != {quotient}"

        # Build problem data for reasoning strategy
        problem_data = {
            "dividend": dividend,
            "divisor": divisor,
            "quotient": quotient,
            "a": dividend,  # For compatibility with base class
            "b": divisor,
            "result": quotient,
        }

        # Generate reasoning steps
        steps = self._strategy.generate_steps(problem_data)

        # Format answer
        from olympiad_data.core.digit_format import format_answer
        formatted_answer = format_answer(quotient)

        # Get symbol for question
        symbol = self._get_symbol(rng)

        # Build question template
        question_template = f"{{{{COMPUTE_QUERY}}}} ${dividend} {symbol} {divisor}$?"

        from olympiad_data.generators.base import Problem
        return Problem(
            question_template=question_template,
            steps=steps,
            answer=formatted_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(quotient),
        )

    def _generate_division_pair(
        self,
        target_dividend_digits: int,
        target_divisor_digits: int,
        params: dict,
        rng: random.Random,
    ) -> tuple[int, int, int]:
        """
        Generate (divisor, quotient, dividend) for exact division.

        Strategy:
        - Use target_divisor_digits to constrain divisor size
        - If params specify divisor/quotient ranges, use those directly
        - Otherwise use default ranges based on digit counts

        Args:
            target_dividend_digits: Desired digit count for dividend
            target_divisor_digits: Desired digit count for divisor
            params: Difficulty parameters from config
            rng: Random number generator

        Returns:
            Tuple of (divisor, quotient, dividend) where dividend = divisor * quotient
        """
        min_dividend = 10 ** (target_dividend_digits - 1) if target_dividend_digits > 1 else 1
        max_dividend = 10 ** target_dividend_digits - 1

        # Check if params specify divisor/quotient ranges (for substages)
        if "divisor_min" in params and "divisor_max" in params:
            # Use specified ranges from config
            divisor_min = params["divisor_min"]
            divisor_max = params["divisor_max"]
            quotient_min = params["quotient_min"]
            quotient_max = params["quotient_max"]

            divisor = rng.randint(divisor_min, divisor_max)
            quotient = rng.randint(quotient_min, quotient_max)
            dividend = divisor * quotient
            return divisor, quotient, dividend

        else:
            divisor_min = 10 ** (target_divisor_digits - 1) if target_divisor_digits > 1 else 2
            divisor_max = 10 ** target_divisor_digits - 1
            quotient_min = 2
            quotient_max = max_dividend

        eligible_divisors = []
        for divisor_candidate in range(divisor_min, divisor_max + 1):
            q_min = max(quotient_min, (min_dividend + divisor_candidate - 1) // divisor_candidate)
            q_max = min(quotient_max, max_dividend // divisor_candidate)
            if q_min <= q_max:
                eligible_divisors.append((divisor_candidate, q_min, q_max))

        if not eligible_divisors:
            raise ValueError(
                "No exact division pair can satisfy "
                f"{target_dividend_digits}-digit dividend and {target_divisor_digits}-digit divisor "
                f"with quotient range [{quotient_min}, {quotient_max}]"
            )

        divisor, adjusted_quotient_min, adjusted_quotient_max = rng.choice(eligible_divisors)
        quotient = rng.randint(adjusted_quotient_min, adjusted_quotient_max)
        dividend = divisor * quotient

        return divisor, quotient, dividend


# =============================================================================
# Registry Functions
# =============================================================================

def create_division_2d_v2() -> DivisionGenerator:
    """
    Create division generator for stage 2d (1-2 digit dividends).

    Returns:
        DivisionGenerator configured for stage 2d
    """
    from olympiad_data.generators.config.arithmetic_stages import DIVISION_2D_CONFIG
    from olympiad_data.generators.reasoning.arithmetic import VerifyFactorizationStrategy

    return DivisionGenerator("2.4", DIVISION_2D_CONFIG, VerifyFactorizationStrategy())


def create_division_2k_v2() -> DivisionGenerator:
    """
    Create division generator for stage 2k (3-digit dividends).

    Returns:
        DivisionGenerator configured for stage 2k
    """
    from olympiad_data.generators.config.arithmetic_stages import DIVISION_2K_CONFIG
    from olympiad_data.generators.reasoning.arithmetic import VerifyFactorizationStrategy

    return DivisionGenerator("2.11", DIVISION_2K_CONFIG, VerifyFactorizationStrategy())


def create_division_2m_v2() -> DivisionGenerator:
    """
    Create division generator for stage 2m (4-digit dividends).

    Returns:
        DivisionGenerator configured for stage 2m
    """
    from olympiad_data.generators.config.arithmetic_stages import DIVISION_2M_CONFIG
    from olympiad_data.generators.reasoning.arithmetic import VerifyFactorizationStrategy

    return DivisionGenerator("2.13", DIVISION_2M_CONFIG, VerifyFactorizationStrategy())


# =============================================================================
# Registry Registration
# =============================================================================

# Note: GeneratorRegistry expects classes, not instances.
# We create wrapper classes that instantiate with the correct config.

from olympiad_data.generators.registry import GeneratorRegistry


@GeneratorRegistry.register("division_substage_2d", override=True)
class Division2dV2(DivisionGenerator):
    """Division generator for stage 2d (1-2 digits) - v2."""

    def __init__(self):
        from olympiad_data.generators.config.arithmetic_stages import DIVISION_2D_CONFIG
        from olympiad_data.generators.reasoning.arithmetic import VerifyFactorizationStrategy

        super().__init__(
            stage_id="2.4",
            config=DIVISION_2D_CONFIG,
            reasoning_strategy=VerifyFactorizationStrategy(),
        )


@GeneratorRegistry.register("division_3digit_2k", override=True)
class Division2kV2(DivisionGenerator):
    """Division generator for stage 2k (3 digits) - v2."""

    def __init__(self):
        from olympiad_data.generators.config.arithmetic_stages import DIVISION_2K_CONFIG
        from olympiad_data.generators.reasoning.arithmetic import LongDivisionStrategy

        super().__init__(
            stage_id="2.11",
            config=DIVISION_2K_CONFIG,
            reasoning_strategy=LongDivisionStrategy(),
        )


@GeneratorRegistry.register("division_3div1_2k1", override=True)
class Division2k1V2(DivisionGenerator):
    """Division generator for stage 2.11.1 (3÷1 digits) - v2."""

    def __init__(self):
        from olympiad_data.generators.config.arithmetic_stages import DIVISION_2K1_CONFIG
        from olympiad_data.generators.reasoning.arithmetic import LongDivisionStrategy

        super().__init__(
            stage_id="2.11.1",
            config=DIVISION_2K1_CONFIG,
            reasoning_strategy=LongDivisionStrategy(),
        )


@GeneratorRegistry.register("division_3div2_2k2", override=True)
class Division2k2V2(DivisionGenerator):
    """Division generator for stage 2.11.2 (3÷2 digits) - v2."""

    def __init__(self):
        from olympiad_data.generators.config.arithmetic_stages import DIVISION_2K2_CONFIG
        from olympiad_data.generators.reasoning.arithmetic import LongDivisionStrategy

        super().__init__(
            stage_id="2.11.2",
            config=DIVISION_2K2_CONFIG,
            reasoning_strategy=LongDivisionStrategy(),
        )


@GeneratorRegistry.register("division_3div3_2k3", override=True)
class Division2k3V2(DivisionGenerator):
    """Division generator for stage 2.11.3 (3÷3 digits) - v2."""

    def __init__(self):
        from olympiad_data.generators.config.arithmetic_stages import DIVISION_2K3_CONFIG
        from olympiad_data.generators.reasoning.arithmetic import LongDivisionStrategy

        super().__init__(
            stage_id="2.11.3",
            config=DIVISION_2K3_CONFIG,
            reasoning_strategy=LongDivisionStrategy(),
        )


@GeneratorRegistry.register("division_4digit_2m", override=True)
class Division2mV2(DivisionGenerator):
    """Division generator for stage 2m (4 digits) - v2."""

    def __init__(self):
        from olympiad_data.generators.config.arithmetic_stages import DIVISION_2M_CONFIG
        from olympiad_data.generators.reasoning.arithmetic import LongDivisionStrategy

        super().__init__(
            stage_id="2.13",
            config=DIVISION_2M_CONFIG,
            reasoning_strategy=LongDivisionStrategy(),
        )
