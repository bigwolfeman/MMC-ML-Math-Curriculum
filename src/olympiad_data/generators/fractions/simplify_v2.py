"""
Fraction simplification generators (v2) for stages 3.1.1, 3.1.2, 3.1.3.

This module provides generators for reducing fractions to lowest terms
with different digit counts in the numerator and denominator:
- 3.1.1: 2-digit numerators/denominators (10-99)
- 3.1.2: 3-digit numerators/denominators (100-999)
- 3.1.3: 4-digit numerators/denominators (1000-9999)

CRITICAL SCRATCHPAD RULES:
- Use one explicit Euclidean schema at every operand size
- Never use thousands separators inside arithmetic or function arguments
- Use `$\\gcd(a, b) = c$` for GCD display (LaTeX as specified in task)
- Use UTF-8 multiplication/division symbols: × and ÷
- Use `a/b` inline notation for fractions
- ZERO natural language - pure math notation only
"""

from __future__ import annotations

import random
from math import gcd
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem
from olympiad_data.core.symbol_spin import (
    SCRATCH_DIV,
    SCRATCH_TIMES,
    spin_frac,
)
from olympiad_data.generators.base import ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.config.types import (
    DifficultyTier,
    OperandShape,
    ShapeMatrix,
    StageConfig,
)


__all__ = [
    # Configs
    "FRACTION_SIMPLIFICATION_2DIGIT_CONFIG",
    "FRACTION_SIMPLIFICATION_3DIGIT_CONFIG",
    "FRACTION_SIMPLIFICATION_4DIGIT_CONFIG",
    # Generators
    "FractionSimplification2DigitGenerator",
    "FractionSimplification3DigitGenerator",
    "FractionSimplification4DigitGenerator",
    # Helper
    "simplify_fraction",
    "format_fraction",
]


# =============================================================================
# Helper Functions
# =============================================================================


def simplify_fraction(num: int, den: int) -> Tuple[int, int]:
    """Reduce fraction to lowest terms, preserving sign on numerator."""
    if num == 0:
        return 0, 1
    g = gcd(abs(num), abs(den))
    # Ensure denominator is positive, sign on numerator
    if den < 0:
        num, den = -num, -den
    return num // g, den // g


def format_fraction(num: int, den: int) -> str:
    """Format a fraction as 'num/den' or just 'num' if den is 1."""
    if den == 1:
        return f"{num:,}"
    return f"{num:,}/{den:,}"


def latex_frac(num: int, den: int) -> str:
    """Format fraction as LaTeX \\frac{num}{den}."""
    if den == 1:
        return f"{num:,}"
    return f"\\frac{{{num:,}}}{{{den:,}}}"


def get_common_divisors(a: int, b: int) -> list[int]:
    """
    Get all common divisors of a and b, sorted descending.

    Returns list of divisors from largest (gcd) to smallest (2).
    """
    g = gcd(abs(a), abs(b))
    if g == 1:
        return []
    # Get all divisors of gcd
    divisors = []
    for i in range(2, int(g**0.5) + 1):
        if g % i == 0:
            divisors.append(i)
            if i != g // i:
                divisors.append(g // i)
    divisors.append(g)
    return sorted(set(divisors), reverse=True)


def iterative_simplify(
    num: int,
    den: int,
    rng: random.Random,
    suboptimal_prob: float = 0.3,
) -> list[tuple[int, int, int]]:
    """
    Generate iterative simplification steps.

    Returns list of (divisor, new_num, new_den) tuples showing each step.
    With probability suboptimal_prob, uses a suboptimal divisor to teach iteration.

    Args:
        num: Numerator to simplify
        den: Denominator to simplify
        rng: Random number generator
        suboptimal_prob: Probability of using suboptimal divisor (0.0 to 1.0)

    Returns:
        List of (divisor, result_num, result_den) tuples.
        Final tuple always has divisor=1 (verification step).

    Example:
        [(4, 9, 16), (1, 9, 16)]  # Optimal: one step
        [(2, 18, 32), (2, 9, 16), (1, 9, 16)]  # Suboptimal: two steps
    """
    steps = []
    current_num = num
    current_den = den

    while True:
        g = gcd(abs(current_num), abs(current_den))

        if g == 1:
            # Final verification step
            steps.append((1, current_num, current_den))
            break

        # Decide whether to use suboptimal divisor
        divisors = get_common_divisors(current_num, current_den)

        if len(divisors) > 1 and rng.random() < suboptimal_prob:
            # Pick a random divisor that's not the GCD (which is divisors[0])
            non_optimal = [d for d in divisors if d < g]
            if non_optimal:
                divisor = rng.choice(non_optimal)
            else:
                # GCD is prime, can't use suboptimal
                divisor = g
        else:
            # Use optimal GCD
            divisor = g

        # Apply the divisor
        current_num = current_num // divisor
        current_den = current_den // divisor
        steps.append((divisor, current_num, current_den))

    return steps


# =============================================================================
# Stage Configurations
# =============================================================================


FRACTION_SIMPLIFICATION_2DIGIT_CONFIG = StageConfig(
    stage_id="3.1.1",
    domain=Domain.FRACTIONS,
    operation="fraction_simplification_2digit",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # ##/## (e.g., 48/64)
        ),
        is_commutative=False,  # Not an operation with two operands
    ),
    difficulty_tiers=(
        # Tier 1: Small GCDs (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "num_min": 10, "num_max": 50,
                "den_min": 10, "den_max": 50,
                "multiplier_min": 2, "multiplier_max": 4,
            },
        ),
        # Tier 2: Medium GCDs (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "num_min": 10, "num_max": 70,
                "den_min": 10, "den_max": 70,
                "multiplier_min": 2, "multiplier_max": 6,
            },
        ),
        # Tier 3: Larger GCDs (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "num_min": 10, "num_max": 90,
                "den_min": 10, "den_max": 90,
                "multiplier_min": 3, "multiplier_max": 8,
            },
        ),
        # Tier 4: Full range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "num_min": 10, "num_max": 99,
                "den_min": 10, "den_max": 99,
                "multiplier_min": 2, "multiplier_max": 9,
            },
        ),
    ),
    reasoning_strategy="fraction_simplify",
    problem_type="fraction_simplification_2digit",
)


FRACTION_SIMPLIFICATION_3DIGIT_CONFIG = StageConfig(
    stage_id="3.1.2",
    domain=Domain.FRACTIONS,
    operation="fraction_simplification_3digit",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # ###/### (e.g., 125/500)
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: Lower 3-digit (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "num_min": 100, "num_max": 300,
                "den_min": 100, "den_max": 300,
                "multiplier_min": 2, "multiplier_max": 5,
            },
        ),
        # Tier 2: Mid 3-digit (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "num_min": 100, "num_max": 500,
                "den_min": 100, "den_max": 500,
                "multiplier_min": 2, "multiplier_max": 8,
            },
        ),
        # Tier 3: Higher 3-digit (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "num_min": 100, "num_max": 800,
                "den_min": 100, "den_max": 800,
                "multiplier_min": 3, "multiplier_max": 10,
            },
        ),
        # Tier 4: Full range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "num_min": 100, "num_max": 999,
                "den_min": 100, "den_max": 999,
                "multiplier_min": 2, "multiplier_max": 12,
            },
        ),
    ),
    reasoning_strategy="fraction_simplify",
    problem_type="fraction_simplification_3digit",
)


FRACTION_SIMPLIFICATION_4DIGIT_CONFIG = StageConfig(
    stage_id="3.1.3",
    domain=Domain.FRACTIONS,
    operation="fraction_simplification_4digit",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 4),  # ####/#### (e.g., 1250/5000)
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: Lower 4-digit (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "num_min": 1000, "num_max": 3000,
                "den_min": 1000, "den_max": 3000,
                "multiplier_min": 2, "multiplier_max": 5,
            },
        ),
        # Tier 2: Mid 4-digit (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "num_min": 1000, "num_max": 5000,
                "den_min": 1000, "den_max": 5000,
                "multiplier_min": 2, "multiplier_max": 8,
            },
        ),
        # Tier 3: Higher 4-digit (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "num_min": 1000, "num_max": 8000,
                "den_min": 1000, "den_max": 8000,
                "multiplier_min": 3, "multiplier_max": 10,
            },
        ),
        # Tier 4: Full range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "num_min": 1000, "num_max": 9999,
                "den_min": 1000, "den_max": 9999,
                "multiplier_min": 2, "multiplier_max": 15,
            },
        ),
    ),
    reasoning_strategy="fraction_simplify",
    problem_type="fraction_simplification_4digit",
)


# =============================================================================
# Base Simplification Generator
# =============================================================================


class FractionSimplificationGenerator(ProblemGenerator):
    """
    Base generator for fraction simplification problems.

    Generates problems that require reducing fractions to lowest terms.

    Scratchpad format (one schema at every digit width):
        <|0|> 64 = 1 × 48 + 16
        <|1|> 48 = 3 × 16 + 0
        <|2|> $\\gcd(48, 64) = 16$
        <|3|> 48 ÷ 16 = 3
        <|4|> 64 ÷ 16 = 4
        <|5|> 48/64 = 3/4
        <|6|> $\\gcd(3, 4) = 1$

    Generation strategy:
    - Pick a simplified fraction first
    - Multiply both num and den by a factor to create the unsimplified fraction
    - This ensures the problem always has a clean solution
    """

    def __init__(self, config: StageConfig):
        """Initialize with stage configuration."""
        super().__init__()
        self._config = config

    @property
    def stage(self) -> str:
        """Return the stage identifier."""
        return self._config.stage_id

    @property
    def domain(self) -> Domain:
        """Return the mathematical domain."""
        return self._config.domain

    @property
    def problem_types(self) -> List[str]:
        """Return supported problem types."""
        return [self._config.problem_type]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        """Generate a fraction simplification problem."""
        rng = _rng if _rng is not None else random.Random()
        params = self._config.get_params_for_difficulty(difficulty)

        # Get parameter ranges
        num_min = params.get("num_min", 10)
        num_max = params.get("num_max", 99)
        den_min = params.get("den_min", 10)
        den_max = params.get("den_max", 99)
        mult_min = params.get("multiplier_min", 2)
        mult_max = params.get("multiplier_max", 9)

        # Generate a simplified fraction first
        # This ensures we always have a valid simplification
        # Calculate safe ranges for the simplified fraction
        # After multiplying by mult_max, the result should fit in [num_min, num_max]
        simple_num_max = max(1, num_max // mult_min)
        simple_den_max = max(2, den_max // mult_min)

        simple_num = rng.randint(1, max(1, simple_num_max))
        simple_den = rng.randint(max(2, simple_num + 1), max(simple_num + 2, simple_den_max))

        # Ensure they're coprime
        g = gcd(simple_num, simple_den)
        simple_num //= g
        simple_den //= g

        # Ensure simple_den > simple_num for proper fractions most of the time (70%)
        if rng.random() < 0.7 and simple_num > simple_den and simple_den > 1:
            simple_num, simple_den = simple_den, simple_num

        # Multiply by a factor to create the unsimplified fraction
        multiplier = rng.randint(mult_min, mult_max)
        unsimplified_num = simple_num * multiplier
        unsimplified_den = simple_den * multiplier

        # Ensure the unsimplified values are within range
        # If too large, reduce the multiplier
        max_attempts = 10
        for _ in range(max_attempts):
            if unsimplified_num <= num_max and unsimplified_den <= den_max:
                break
            multiplier = max(2, multiplier - 1)
            unsimplified_num = simple_num * multiplier
            unsimplified_den = simple_den * multiplier

        # Compute the actual GCD (always use optimal)
        actual_gcd = gcd(unsimplified_num, unsimplified_den)

        # Build problem data
        problem_data = {
            "unsimplified_num": unsimplified_num,
            "unsimplified_den": unsimplified_den,
            "gcd_value": actual_gcd,
            "simplified_num": simple_num,
            "simplified_den": simple_den,
        }

        # Generate reasoning steps
        steps = self.generate_reasoning(problem_data, rng)

        # Keep the complete simplification family on one ungrouped numeric
        # representation. Thousands separators inside gcd(a, b) are
        # indistinguishable from function-argument separators.
        answer = f"{simple_num}/{simple_den}"

        # Build question with spin for variation
        frac_display = spin_frac(unsimplified_num, unsimplified_den, rng)
        question_template = f"{{{{SIMPLIFY_QUERY}}}} ${frac_display}$?"

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=answer,
            stage=self.stage,  # Use generator's stage property
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"SIMPLIFY_QUERY": "SIMPLIFY_QUERY"},
            numeric_answer=simple_num / simple_den if simple_den != 0 else None,
            symbolic_answer=f"{simple_num}/{simple_den}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
        rng: random.Random,
    ) -> Tuple[ReasoningStep, ...]:
        """
        Generate reasoning steps for fraction simplification.

        Uses a fixed explicit Euclidean algorithm at every digit width, followed
        by separate exact divisions and a coprimality check. Operand size never
        selects between opaque and decomposed trace schemas.
        """
        unsimplified_num = problem_data["unsimplified_num"]
        unsimplified_den = problem_data["unsimplified_den"]
        gcd_value = problem_data["gcd_value"]
        simplified_num = problem_data["simplified_num"]
        simplified_den = problem_data["simplified_den"]

        steps: list[ReasoningStep] = []
        dividend = max(abs(unsimplified_num), abs(unsimplified_den))
        divisor = min(abs(unsimplified_num), abs(unsimplified_den))
        while divisor:
            quotient, remainder = divmod(dividend, divisor)
            steps.append(
                ReasoningStep(
                    content=(
                        f"{dividend} = {quotient} {SCRATCH_TIMES} "
                        f"{divisor} + {remainder}"
                    ),
                    operation="euclidean_division",
                )
            )
            dividend, divisor = divisor, remainder

        steps.extend(
            (
                ReasoningStep(
                    content=(
                        f"$\\gcd({unsimplified_num}, {unsimplified_den}) = "
                        f"{gcd_value}$"
                    ),
                    operation="find_gcd",
                ),
                ReasoningStep(
                    content=(
                        f"{unsimplified_num} {SCRATCH_DIV} {gcd_value} = "
                        f"{simplified_num}"
                    ),
                    operation="divide_numerator",
                ),
                ReasoningStep(
                    content=(
                        f"{unsimplified_den} {SCRATCH_DIV} {gcd_value} = "
                        f"{simplified_den}"
                    ),
                    operation="divide_denominator",
                ),
                ReasoningStep(
                    content=(
                        f"{unsimplified_num}/{unsimplified_den} = "
                        f"{simplified_num}/{simplified_den}"
                    ),
                    operation="reduce_fraction",
                ),
                ReasoningStep(
                    content=f"$\\gcd({simplified_num}, {simplified_den}) = 1$",
                    operation="verify",
                ),
            )
        )

        return tuple(steps)

    def validate(self, problem: Problem) -> bool:
        """Validate the simplification is correct."""
        if problem.symbolic_answer is None:
            return False
        try:
            parts = problem.symbolic_answer.split("/")
            if len(parts) != 2:
                return len(parts) == 1  # Whole number is valid
            num, den = int(parts[0]), int(parts[1])
            # Check it's actually simplified (GCD = 1)
            return gcd(abs(num), abs(den)) == 1
        except (ValueError, ZeroDivisionError):
            return False


# =============================================================================
# Registered Generators
# =============================================================================


@GeneratorRegistry.register("fraction_simplification_2digit", override=True)
class FractionSimplification2DigitGenerator(FractionSimplificationGenerator):
    """Generator for Stage 3.1.1: 2-digit fraction simplification."""

    def __init__(self):
        """Initialize with Stage 3.1.1 configuration."""
        super().__init__(FRACTION_SIMPLIFICATION_2DIGIT_CONFIG)


@GeneratorRegistry.register("fraction_simplification_3digit", override=True)
class FractionSimplification3DigitGenerator(FractionSimplificationGenerator):
    """Generator for Stage 3.1.2: 3-digit fraction simplification."""

    def __init__(self):
        """Initialize with Stage 3.1.2 configuration."""
        super().__init__(FRACTION_SIMPLIFICATION_3DIGIT_CONFIG)


@GeneratorRegistry.register("fraction_simplification_4digit", override=True)
class FractionSimplification4DigitGenerator(FractionSimplificationGenerator):
    """Generator for Stage 3.1.3: 4-digit fraction simplification."""

    def __init__(self):
        """Initialize with Stage 3.1.3 configuration."""
        super().__init__(FRACTION_SIMPLIFICATION_4DIGIT_CONFIG)
