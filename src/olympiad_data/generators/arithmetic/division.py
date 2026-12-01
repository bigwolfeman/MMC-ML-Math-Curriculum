"""
Division generators for Stages 1-7 arithmetic.

This module provides generators for:
- Single-digit division (Stage 1) - exact division only, no dual format
- 2-digit division (Stage 2) - exact division, dual format
- 3-digit division (Stage 3) - exact division, dual format
- 4-digit division (Stage 4) - exact division, dual format
- 5-digit division (Stage 5) - exact division, dual format
- 6-digit division (Stage 6) - exact division, dual format

CRITICAL: For stages 2-7, we ONLY generate exact division problems
(integer quotients, NO remainders). This is essential for the curriculum.

Generation strategy: Pick divisor and quotient first, then compute dividend.
This guarantees integer results.

Each generator is registered separately for fine-grained curriculum control.
"""

import random
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.digit_format import (
    to_pipe_format,
    format_answer,
    get_digit_range,
)
from olympiad_data.core.symbol_spin import spin_div, spin_times, SCRATCH_DIV, SCRATCH_TIMES


@GeneratorRegistry.register("division_1digit")
class SingleDigitDivisionGenerator(ProblemGenerator):
    """
    Generator for single-digit division problems (Stage 1).

    Always produces exact division (no remainders).
    Produces problems like: "Calculate $24 \\div 6$?" with answer "4"

    Generation: pick quotient and divisor, compute dividend = divisor * quotient.
    This ensures clean integer answers.
    No dual format for single-digit operands.
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: Use substage generators (2a-2e) instead

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["single_digit_division", "exact_division"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a single-digit division problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # (A fresh `random.Random()` used to be created here "for consistent symbol
        # choice within this problem". Being unseeded, it also made the symbol
        # choice unreproducible; the caller's rng above serves the same purpose.)
        div_sym = spin_div(rng)
        times_sym = spin_times(rng)

        # Generate by picking quotient and divisor first
        divisor = rng.randint(params["divisor_min"], params["divisor_max"])
        quotient = rng.randint(params["quotient_min"], params["quotient_max"])
        dividend = divisor * quotient

        problem_data = {
            "dividend": dividend,
            "divisor": divisor,
            "quotient": quotient,
            "div_sym": div_sym,
            "times_sym": times_sym,
        }
        steps = self.generate_reasoning(problem_data)

        # Use format_answer for consistency with dual-format curriculum
        formatted_answer = format_answer(quotient)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${dividend} {div_sym} {divisor}$?",
            steps=steps,
            answer=formatted_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="single_digit_division",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(quotient),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for single-digit division.

        Uses fixed SCRATCH_DIV (÷) and SCRATCH_TIMES (×) for consistent scratchpad notation.
        """
        dividend = problem_data["dividend"]
        divisor = problem_data["divisor"]
        quotient = problem_data["quotient"]

        return (
            ReasoningStep(content=f"${dividend} {SCRATCH_DIV} {divisor}$", operation="setup"),
            ReasoningStep(
                content=f"${divisor} {SCRATCH_TIMES} {quotient} = {dividend}$",
                operation="factor",
            ),
            ReasoningStep(content=f"$= {quotient}$", operation="result"),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to number ranges."""
        if difficulty < 0.3:
            return {"divisor_min": 2, "divisor_max": 5, "quotient_min": 2, "quotient_max": 5}
        elif difficulty < 0.7:
            return {"divisor_min": 2, "divisor_max": 9, "quotient_min": 2, "quotient_max": 9}
        else:
            return {"divisor_min": 6, "divisor_max": 9, "quotient_min": 6, "quotient_max": 12}

    def validate(self, problem: Problem) -> bool:
        """Validate the division result is an integer."""
        if problem.numeric_answer is None:
            return False
        return problem.numeric_answer == int(problem.numeric_answer)


class MultiDigitDivisionBase(ProblemGenerator):
    """
    Base class for multi-digit division generators (Stages 2-7).

    CRITICAL: All division problems have INTEGER results only.
    NO remainders during stages 2-7.

    Generation strategy:
    1. Pick divisor in range for desired difficulty
    2. Pick quotient to achieve desired dividend digit count
    3. Compute dividend = divisor * quotient
    4. This guarantees integer results

    Subclasses must set:
    - _digit_count: Number of digits for DIVIDEND
    - _stage: Curriculum stage
    """

    _digit_count: int = 2
    _stage: int = 2

    @property
    def stage(self) -> int:
        return self._stage

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return [f"{self._digit_count}_digit_division"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a multi-digit division problem with integer result.

        Strategy: pick divisor and quotient first, compute dividend.
        This GUARANTEES integer results (no remainders).
        """
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        # Get range for dividend
        dividend_min, dividend_max = get_digit_range(self._digit_count)

        # (A fresh `random.Random()` used to be created here "for consistent symbol
        # choice within this problem". Being unseeded, it also made the symbol
        # choice unreproducible; the caller's rng above serves the same purpose.)
        div_sym = spin_div(rng)
        times_sym = spin_times(rng)

        # Scale dividend range based on difficulty
        range_size = dividend_max - dividend_min
        if difficulty < 0.5:
            actual_max = dividend_min + int(range_size * (0.5 + difficulty))
            actual_min = dividend_min
        else:
            actual_min = dividend_min + int(range_size * (difficulty - 0.5))
            actual_max = dividend_max

        # Pick divisor based on difficulty
        if difficulty < 0.3:
            divisor = rng.randint(2, 5)  # Easy divisors
        elif difficulty < 0.6:
            divisor = rng.randint(2, 9)  # Single digit divisors
        else:
            divisor = rng.randint(10, 25)  # Two-digit divisors

        # Calculate quotient range to get dividend in desired range
        quotient_min = max(1, actual_min // divisor)  # Allow quotient=1 (audit fix)
        quotient_max = max(quotient_min, actual_max // divisor)

        # Pick quotient
        quotient = rng.randint(quotient_min, quotient_max)

        # Compute dividend (this GUARANTEES integer division)
        dividend = divisor * quotient

        problem_data = {
            "dividend": dividend,
            "divisor": divisor,
            "quotient": quotient,
            "digits": self._digit_count,
            "div_sym": div_sym,
            "times_sym": times_sym,
        }
        steps = self.generate_reasoning(problem_data)

        formatted_answer = format_answer(quotient)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${dividend} {div_sym} {divisor}$?",
            steps=steps,
            answer=formatted_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=f"{self._digit_count}_digit_division",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(quotient),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for multi-digit division with pipe notation.

        Uses fixed SCRATCH_DIV (÷) and SCRATCH_TIMES (×) for consistent scratchpad notation.
        """
        dividend = problem_data["dividend"]
        divisor = problem_data["divisor"]
        quotient = problem_data["quotient"]
        digits = problem_data.get("digits", 2)

        # Setup step - use pipe notation for multi-digit numbers
        dividend_pipe = to_pipe_format(dividend)
        divisor_pipe = to_pipe_format(divisor) if divisor >= 10 else str(divisor)
        steps = [ReasoningStep(
            content=f"${dividend_pipe} {SCRATCH_DIV} {divisor_pipe}$",
            operation="setup",
        )]

        # Different reasoning based on complexity
        if digits <= 3:
            steps.extend(self._small_division_reasoning(dividend, divisor, quotient))
        else:
            steps.extend(self._large_division_reasoning(dividend, divisor, quotient))

        # Final result - use pipe notation
        quotient_pipe = to_pipe_format(quotient)
        steps.append(ReasoningStep(
            content=f"$= {quotient_pipe}$",
            operation="result",
        ))

        return tuple(steps)

    def _small_division_reasoning(
        self, dividend: int, divisor: int, quotient: int
    ) -> List[ReasoningStep]:
        """Generate reasoning for smaller division problems with multiplication verification.

        Uses fixed SCRATCH_TIMES (×) for consistent scratchpad notation.
        Format: verify factorization (divisor × quotient = dividend)
        This teaches: "to divide, find what multiplies to give the dividend."
        """
        divisor_pipe = to_pipe_format(divisor) if divisor >= 10 else str(divisor)
        quotient_pipe = to_pipe_format(quotient) if quotient >= 10 else str(quotient)
        dividend_pipe = to_pipe_format(dividend)
        return [
            ReasoningStep(
                content=f"${divisor_pipe} {SCRATCH_TIMES} {quotient_pipe} = {dividend_pipe}$",
                operation="verify",
            ),
        ]

    def _large_division_reasoning(
        self, dividend: int, divisor: int, quotient: int
    ) -> List[ReasoningStep]:
        """Generate reasoning for larger division problems with pipe notation.

        Uses fixed SCRATCH_TIMES (×) for consistent scratchpad notation.
        """
        steps = []

        divisor_pipe = to_pipe_format(divisor) if divisor >= 10 else str(divisor)
        quotient_pipe = to_pipe_format(quotient) if quotient >= 10 else str(quotient)
        dividend_pipe = to_pipe_format(dividend)

        # Show the factorization verification with pipe notation
        steps.append(ReasoningStep(
            content=f"${divisor_pipe} {SCRATCH_TIMES} {quotient_pipe} = {dividend_pipe}$",
            operation="factor_check",
        ))

        # Show partial products if quotient has multiple digits
        if quotient >= 10:
            q_tens = (quotient // 10) * 10
            q_ones = quotient % 10
            partial1 = divisor * q_tens
            partial2 = divisor * q_ones
            steps.append(ReasoningStep(
                content=f"${divisor_pipe} {SCRATCH_TIMES} {to_pipe_format(q_tens)} = {to_pipe_format(partial1)}$",
                operation="partial_product_1",
            ))
            steps.append(ReasoningStep(
                content=f"${divisor_pipe} {SCRATCH_TIMES} {q_ones} = {to_pipe_format(partial2)}$",
                operation="partial_product_2",
            ))
            steps.append(ReasoningStep(
                content=f"${to_pipe_format(partial1)} + {to_pipe_format(partial2)} = {dividend_pipe}$",
                operation="sum_partials",
            ))

        return steps

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to generation parameters."""
        min_val, max_val = get_digit_range(self._digit_count)
        return {"min_val": min_val, "max_val": max_val, "digits": self._digit_count}

    def validate(self, problem: Problem) -> bool:
        """Validate the division result is an integer."""
        if problem.numeric_answer is None:
            return False
        # Must be an integer (no remainder)
        return problem.numeric_answer == int(problem.numeric_answer)


@GeneratorRegistry.register("division_2digit")
class TwoDigitDivisionGenerator(MultiDigitDivisionBase):
    """Generator for 2-digit dividend division problems (Stage 3).

    All results are integers - NO remainders.
    """
    _digit_count = 2
    _stage = 3  # Stage 1=format, Stage 2=1-digit, Stage 3=2-digit


@GeneratorRegistry.register("division_3digit")
class ThreeDigitDivisionGenerator(MultiDigitDivisionBase):
    """Generator for 3-digit dividend division problems (Stage 4).

    All results are integers - NO remainders.
    """
    _digit_count = 3
    _stage = 4


@GeneratorRegistry.register("division_4digit")
class FourDigitDivisionGenerator(MultiDigitDivisionBase):
    """Generator for 4-digit dividend division problems (Stage 5).

    All results are integers - NO remainders.
    """
    _digit_count = 4
    _stage = 5


@GeneratorRegistry.register("division_5digit")
class FiveDigitDivisionGenerator(MultiDigitDivisionBase):
    """Generator for 5-digit dividend division problems (Stage 6).

    All results are integers - NO remainders.
    """
    _digit_count = 5
    _stage = 6


@GeneratorRegistry.register("division_6digit")
class SixDigitDivisionGenerator(MultiDigitDivisionBase):
    """Deprecated legacy generator for 6-digit dividend division problems.

    All results are integers - NO remainders.
    """
    _digit_count = 6
    _stage = -2


# Factory function for programmatic access
def generate_division_problem(
    digit_count: int,
    difficulty: float = 0.5,
) -> Problem:
    """
    Generate a division problem for a specific digit count (of dividend).

    All division problems have INTEGER results (no remainders).

    Args:
        digit_count: Number of digits for the dividend (1-6).
        difficulty: Problem difficulty (0.0-1.0).

    Returns:
        Generated Problem instance with integer quotient.

    Raises:
        ValueError: If digit_count is out of range.
    """
    generators = {
        1: SingleDigitDivisionGenerator,
        2: TwoDigitDivisionGenerator,
        3: ThreeDigitDivisionGenerator,
        4: FourDigitDivisionGenerator,
        5: FiveDigitDivisionGenerator,
        6: SixDigitDivisionGenerator,
    }

    if digit_count not in generators:
        raise ValueError(f"digit_count must be 1-6, got {digit_count}")

    generator = generators[digit_count]()
    return generator.generate(difficulty=difficulty)


# Keep backward compatibility aliases
@GeneratorRegistry.register("division_single_digit")
class SingleDigitDivisionAlias(SingleDigitDivisionGenerator):
    """Backward compatibility alias for division_single_digit."""
    pass


@GeneratorRegistry.register("division_multi_digit")
class MultiDigitDivisionAlias(TwoDigitDivisionGenerator):
    """Backward compatibility alias for division_multi_digit (defaults to 2-digit, NO remainders)."""
    pass


MultiDigitDivisionGenerator = MultiDigitDivisionAlias
