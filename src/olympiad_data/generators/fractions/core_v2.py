"""
Fraction generators v2 using config-driven architecture.

This module implements core fraction generators for Stage 3 (substages 3.2-3.7)
using the new config-driven design. Each generator uses StageConfig for parameter
ranges and difficulty tiers, and delegates reasoning to strategy classes.

Generators (registered for Stage 3):
- fraction_same_denom_add_sub: Same denominator add/sub (Stage 3.2)
- fraction_diff_denom_add_sub: Different denominator add/sub (Stage 3.3)
- fraction_multiplication_v2: Fraction multiplication (Stage 3.4)
- fraction_division_v2: Fraction division (Stage 3.5)
- mixed_number_add_sub: Mixed number add/sub (Stage 3.6)
- mixed_number_mul_div: Mixed number mul/div (Stage 3.7)

CRITICAL SCRATCHPAD RULES:
- Use UTF-8 symbols: x, /, -, -> (from SCRATCH_* constants)
- Use `a/b` inline notation, NOT `\frac{a}{b}` LaTeX
- Use LaTeX for gcd/lcm: $\\gcd(a, b) = c$ and $\\text{lcm}(a, b) = c$
- ZERO natural language - pure math notation only
"""

from __future__ import annotations

import random
from math import gcd
from typing import Any, Dict, List, Optional, Tuple, TYPE_CHECKING

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem
from olympiad_data.core.symbol_spin import (
    spin_frac,
    spin_times,
    spin_div,
    spin_div_between,
    spin_plus,
    spin_minus,
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_PLUS,
    SCRATCH_MINUS,
)
from olympiad_data.generators.base import ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.config.fraction_stages import (
    FRACTION_SAME_DENOM_ADD_SUB_CONFIG,
    FRACTION_DIFF_DENOM_ADD_SUB_CONFIG,
    FRACTION_MULTIPLICATION_CONFIG,
    FRACTION_DIVISION_CONFIG,
    MIXED_NUMBER_ADD_SUB_CONFIG,
    MIXED_NUMBER_MUL_DIV_CONFIG,
)
from olympiad_data.generators.reasoning.fractions import (
    SameDenomAddSubStrategy,
    LCDAddSubStrategy,
    FractionMulStrategy,
    FractionDivStrategy,
    MixedNumberConvertStrategy,
)

if TYPE_CHECKING:
    from olympiad_data.generators.config.types import StageConfig


__all__ = [
    # Base classes
    "FractionGenerator",
    # Generators
    "FractionSameDenomGenerator",
    "FractionDiffDenomGenerator",
    "FractionMulGenerator",
    "FractionDivGenerator",
    "MixedNumberAddSubGenerator",
    "MixedNumberMulDivGenerator",
    # Helpers
    "gcd_func",
    "lcm_func",
    "simplify_fraction",
    "mixed_to_improper",
    "improper_to_mixed",
    "format_fraction",
    "format_mixed",
]


# =============================================================================
# Helper Functions
# =============================================================================


def gcd_func(a: int, b: int) -> int:
    """Compute greatest common divisor."""
    return gcd(abs(a), abs(b))


def lcm_func(a: int, b: int) -> int:
    """Compute least common multiple."""
    if a == 0 or b == 0:
        return 0
    return abs(a * b) // gcd_func(a, b)


def simplify_fraction(num: int, den: int) -> Tuple[int, int]:
    """
    Reduce fraction to lowest terms.

    Returns (simplified_num, simplified_den) with positive denominator.
    """
    if num == 0:
        return 0, 1
    g = gcd_func(num, den)
    # Ensure denominator is positive
    if den < 0:
        num, den = -num, -den
    return num // g, den // g


def mixed_to_improper(whole: int, num: int, den: int) -> Tuple[int, int]:
    """
    Convert mixed number to improper fraction.

    whole num/den -> (whole * den + num) / den
    """
    improper_num = whole * den + num
    return improper_num, den


def improper_to_mixed(num: int, den: int) -> Tuple[int, int, int]:
    """
    Convert improper fraction to mixed number.

    Returns (whole, numerator, denominator).
    """
    if den == 0:
        raise ValueError("Denominator cannot be zero")

    # Handle negative fractions
    sign = -1 if (num < 0) != (den < 0) else 1
    num, den = abs(num), abs(den)

    # Simplify first
    g = gcd_func(num, den)
    num, den = num // g, den // g

    whole = num // den
    remainder = num % den

    if sign < 0:
        if whole > 0:
            whole = -whole
        elif remainder > 0:
            remainder = -remainder

    return whole, abs(remainder), den


def format_fraction(num: int, den: int) -> str:
    """Format a fraction as 'num/den' or just 'num' if den is 1."""
    if den == 1:
        return str(num)
    return f"{num}/{den}"


def format_mixed(whole: int, num: int, den: int) -> str:
    """Format a mixed number as 'whole num/den'."""
    if num == 0:
        return str(whole)
    if whole == 0:
        return format_fraction(num, den)
    return f"{whole} {num}/{den}"


# =============================================================================
# Base Fraction Generator
# =============================================================================


class FractionGenerator(ProblemGenerator):
    """
    Abstract base class for fraction generators using config-driven architecture.

    Subclasses implement operation-specific logic while this base class handles:
    - Config-based difficulty parameter lookup
    - Shape matrix iteration (if applicable)
    - Consistent problem structure
    """

    def __init__(
        self,
        stage_id: str,
        config: "StageConfig",
        reasoning_strategy: Any,
    ):
        """
        Initialize the generator with configuration.

        Args:
            stage_id: String stage identifier (e.g., "3.1", "3.2")
            config: StageConfig with difficulty tiers
            reasoning_strategy: Strategy object for generating reasoning steps
        """
        super().__init__()
        self._stage_id = stage_id
        self._config = config
        self._strategy = reasoning_strategy

    @property
    def stage(self) -> str:
        """Return the stage identifier."""
        return self._stage_id

    @property
    def domain(self) -> Domain:
        """Return the mathematical domain."""
        return Domain.FRACTIONS

    @property
    def problem_types(self) -> List[str]:
        """Return the problem type from config."""
        return [self._config.problem_type]

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """
        Get parameters for the given difficulty level.

        Delegates to the StageConfig's difficulty tier lookup.
        """
        return self._config.get_params_for_difficulty(difficulty)

    def _generate_proper_fraction(
        self,
        denom: int,
        rng: random.Random,
    ) -> Tuple[int, int]:
        """Generate a proper fraction (num < denom) with given denominator."""
        num = rng.randint(1, denom - 1)
        return num, denom

    def _generate_fraction(
        self,
        params: Dict[str, Any],
        rng: random.Random,
        allow_improper: bool = False,
    ) -> Tuple[int, int]:
        """
        Generate a fraction based on difficulty parameters.

        Args:
            params: Difficulty parameters with denom_min/denom_max
            rng: Random number generator
            allow_improper: If True, numerator can exceed denominator

        Returns:
            Tuple of (numerator, denominator)
        """
        denom_min = params.get("denom_min", 2)
        denom_max = params.get("denom_max", 10)

        denom = rng.randint(denom_min, denom_max)

        if allow_improper:
            # Allow numerator to be larger (up to 2x denominator)
            num = rng.randint(1, denom * 2)
        else:
            # Proper fraction only
            num = rng.randint(1, denom - 1) if denom > 1 else 1

        return num, denom

    def validate(self, problem: Problem) -> bool:
        """Validate the generated problem."""
        return problem.numeric_answer is not None


# =============================================================================
# Stage 3.1: Same Denominator Add/Sub
# =============================================================================


@GeneratorRegistry.register("fraction_same_denom_add_sub", override=True)
class FractionSameDenomGenerator(FractionGenerator):
    """
    Generator for same denominator fraction addition/subtraction (Stage 3.2).

    Produces problems like: 3/7 + 2/7 or 5/8 - 3/8

    Scratchpad format (from spec):
        <|1|> 3/7 + 2/7
        <|2|> = (3 + 2)/7
        <|3|> = 5/7

    With simplification:
        <|1|> 5/8 - 3/8
        <|2|> = (5 - 3)/8
        <|3|> = 2/8
        <|4|> $\\gcd(2, 8) = 2$
        <|5|> = 1/4
    """

    def __init__(self):
        """Initialize with Stage 3.2 configuration."""
        super().__init__(
            "3.2",
            FRACTION_SAME_DENOM_ADD_SUB_CONFIG,
            SameDenomAddSubStrategy(),
        )

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a same-denominator fraction add/sub problem."""
        rng = _rng if _rng is not None else random.Random()
        params = self.get_difficulty_params(difficulty)

        # Choose operation
        op = rng.choice(["+", "-"])

        # Generate common denominator
        denom_min = params.get("denom_min", 2)
        denom_max = params.get("denom_max", 10)
        denom = rng.randint(denom_min, denom_max)

        # Generate numerators (proper fractions: num < denom)
        n1 = rng.randint(1, denom - 1)
        n2 = rng.randint(1, denom - 1)

        # For subtraction, ensure non-negative result
        if op == "-" and n1 < n2:
            n1, n2 = n2, n1

        # Compute result
        if op == "+":
            result_num = n1 + n2
        else:
            result_num = n1 - n2

        # Check if simplification is needed
        g = gcd_func(result_num, denom)
        needs_simplify = g > 1 and result_num != 0
        simp_num, simp_den = simplify_fraction(result_num, denom)

        # Build problem data for strategy
        problem_data = {
            "n1": n1,
            "d": denom,
            "n2": n2,
            "op": op,
            "result_num": result_num,
            "needs_simplify": needs_simplify,
            "gcd_value": g,
            "simplified_num": simp_num,
            "simplified_den": simp_den,
        }

        # Generate reasoning steps
        steps = self._strategy.generate_steps(problem_data)

        # Format answer
        answer = format_fraction(simp_num, simp_den)

        # Build question with spin
        frac1 = spin_frac(n1, denom, rng)
        frac2 = spin_frac(n2, denom, rng)
        op_sym = spin_plus(rng) if op == "+" else spin_minus(rng)
        question_template = f"{{{{COMPUTE_QUERY}}}} ${frac1} {op_sym} {frac2}$?"

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=answer,
            stage=self.stage,  # Use generator's stage property
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=simp_num / simp_den if simp_den != 0 else 0.0,
            symbolic_answer=f"{simp_num}/{simp_den}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps using the strategy."""
        return self._strategy.generate_steps(problem_data)


# =============================================================================
# Stage 3.2: Different Denominator Add/Sub
# =============================================================================


@GeneratorRegistry.register("fraction_diff_denom_add_sub", override=True)
class FractionDiffDenomGenerator(FractionGenerator):
    """
    Generator for different denominator fraction addition/subtraction (Stage 3.3).

    Produces problems like: 3/4 + 2/3 or 5/6 - 1/4

    Scratchpad format (from spec):
        <|1|> 3/4 + 2/3
        <|2|> $\text{lcm}(4, 3) = 12$
        <|3|> 3/4 = (3 x 3)/(4 x 3) = 9/12
        <|4|> 2/3 = (2 x 4)/(3 x 4) = 8/12
        <|5|> = 9/12 + 8/12
        <|6|> = (9 + 8)/12
        <|7|> = 17/12
    """

    def __init__(self):
        """Initialize with Stage 3.3 configuration."""
        super().__init__(
            "3.3",
            FRACTION_DIFF_DENOM_ADD_SUB_CONFIG,
            LCDAddSubStrategy(),
        )

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a different-denominator fraction add/sub problem."""
        rng = _rng if _rng is not None else random.Random()
        params = self.get_difficulty_params(difficulty)

        # Choose operation
        op = rng.choice(["+", "-"])

        # Generate two different denominators
        denom_min = params.get("denom_min", 2)
        denom_max = params.get("denom_max", 10)

        d1 = rng.randint(denom_min, denom_max)
        d2 = rng.randint(denom_min, denom_max)

        # Ensure denominators are different (retry if same)
        attempts = 0
        while d1 == d2 and attempts < 10:
            d2 = rng.randint(denom_min, denom_max)
            attempts += 1

        # If still same after retries, just offset by 1
        if d1 == d2:
            d2 = d1 + 1 if d1 < denom_max else d1 - 1

        # Generate proper fractions
        n1 = rng.randint(1, d1 - 1) if d1 > 1 else 1
        n2 = rng.randint(1, d2 - 1) if d2 > 1 else 1

        # Find LCD and convert
        lcd = lcm_func(d1, d2)
        mult1 = lcd // d1
        mult2 = lcd // d2
        conv_n1 = n1 * mult1
        conv_n2 = n2 * mult2

        # For subtraction, ensure non-negative result
        if op == "-" and conv_n1 < conv_n2:
            # Swap fractions
            n1, n2 = n2, n1
            d1, d2 = d2, d1
            mult1 = lcd // d1
            mult2 = lcd // d2
            conv_n1 = n1 * mult1
            conv_n2 = n2 * mult2

        # Compute result
        if op == "+":
            result_num = conv_n1 + conv_n2
        else:
            result_num = conv_n1 - conv_n2
        result_den = lcd

        # Check if simplification is needed
        g = gcd_func(result_num, result_den)
        needs_simplify = g > 1 and result_num != 0
        simp_num, simp_den = simplify_fraction(result_num, result_den)

        # Build problem data for strategy
        problem_data = {
            "n1": n1,
            "d1": d1,
            "n2": n2,
            "d2": d2,
            "op": op,
            "lcd": lcd,
            "conv_n1": conv_n1,
            "conv_n2": conv_n2,
            "result_num": result_num,
            "result_den": result_den,
            "needs_simplify": needs_simplify,
            "gcd_value": g,
            "simplified_num": simp_num,
            "simplified_den": simp_den,
        }

        # Generate reasoning steps
        steps = self._strategy.generate_steps(problem_data)

        # Format answer
        answer = format_fraction(simp_num, simp_den)

        # Build question with spin
        frac1 = spin_frac(n1, d1, rng)
        frac2 = spin_frac(n2, d2, rng)
        op_sym = spin_plus(rng) if op == "+" else spin_minus(rng)
        question_template = f"{{{{COMPUTE_QUERY}}}} ${frac1} {op_sym} {frac2}$?"

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=answer,
            stage=self.stage,  # Use generator's stage property
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=simp_num / simp_den if simp_den != 0 else 0.0,
            symbolic_answer=f"{simp_num}/{simp_den}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps using the strategy."""
        return self._strategy.generate_steps(problem_data)


# =============================================================================
# Stage 3.3: Fraction Multiplication
# =============================================================================


@GeneratorRegistry.register("fraction_multiplication_v2", override=True)
class FractionMulGenerator(FractionGenerator):
    """
    Generator for fraction multiplication (Stage 3.4).

    Produces problems like: 2/3 x 4/5 or 3/4 x 2/9

    Scratchpad format (from spec):
        <|1|> 2/3 x 4/5
        <|2|> = (2 x 4)/(3 x 5)
        <|3|> = 8/15

    With simplification:
        <|1|> 3/4 x 2/9
        <|2|> = (3 x 2)/(4 x 9)
        <|3|> = 6/36
        <|4|> $\\gcd(6, 36) = 6$
        <|5|> = (6 / 6)/(36 / 6)
        <|6|> = 1/6
    """

    def __init__(self):
        """Initialize with Stage 3.4 configuration."""
        super().__init__(
            "3.4",
            FRACTION_MULTIPLICATION_CONFIG,
            FractionMulStrategy(),
        )

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a fraction multiplication problem."""
        rng = _rng if _rng is not None else random.Random()
        params = self.get_difficulty_params(difficulty)

        # Generate two fractions
        denom_min = params.get("denom_min", 2)
        denom_max = params.get("denom_max", 10)

        d1 = rng.randint(denom_min, denom_max)
        d2 = rng.randint(denom_min, denom_max)

        # Generate proper fractions
        n1 = rng.randint(1, d1 - 1) if d1 > 1 else 1
        n2 = rng.randint(1, d2 - 1) if d2 > 1 else 1

        # Compute result: (n1/d1) x (n2/d2) = (n1*n2)/(d1*d2)
        result_num = n1 * n2
        result_den = d1 * d2

        # Check if simplification is needed
        g = gcd_func(result_num, result_den)
        needs_simplify = g > 1
        simp_num, simp_den = simplify_fraction(result_num, result_den)

        # Build problem data for strategy
        problem_data = {
            "n1": n1,
            "d1": d1,
            "n2": n2,
            "d2": d2,
            "result_num": result_num,
            "result_den": result_den,
            "needs_simplify": needs_simplify,
            "gcd_value": g,
            "simplified_num": simp_num,
            "simplified_den": simp_den,
        }

        # Generate reasoning steps
        steps = self._strategy.generate_steps(problem_data)

        # Format answer
        answer = format_fraction(simp_num, simp_den)

        # Build question with spin
        frac1 = spin_frac(n1, d1, rng)
        frac2 = spin_frac(n2, d2, rng)
        times_sym = spin_times(rng)
        question_template = f"{{{{COMPUTE_QUERY}}}} ${frac1} {times_sym} {frac2}$?"

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=answer,
            stage=self.stage,  # Use generator's stage property
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=simp_num / simp_den if simp_den != 0 else 0.0,
            symbolic_answer=f"{simp_num}/{simp_den}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps using the strategy."""
        return self._strategy.generate_steps(problem_data)


# =============================================================================
# Stage 3.4: Fraction Division
# =============================================================================


@GeneratorRegistry.register("fraction_division_v2", override=True)
class FractionDivGenerator(FractionGenerator):
    """
    Generator for fraction division (Stage 3.5).

    Produces problems like: 3/4 / 2/5 or 5/6 / 10/9

    Scratchpad format (from spec):
        <|1|> 3/4 / 2/5
        <|2|> = 3/4 x 5/2
        <|3|> = (3 x 5)/(4 x 2)
        <|4|> = 15/8

    With simplification:
        <|1|> 5/6 / 10/9
        <|2|> = 5/6 x 9/10
        <|3|> = (5 x 9)/(6 x 10)
        <|4|> = 45/60
        <|5|> $\\gcd(45, 60) = 15$
        <|6|> = (45 / 15)/(60 / 15)
        <|7|> = 3/4
    """

    def __init__(self):
        """Initialize with Stage 3.5 configuration."""
        super().__init__(
            "3.5",
            FRACTION_DIVISION_CONFIG,
            FractionDivStrategy(),
        )

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a fraction division problem."""
        rng = _rng if _rng is not None else random.Random()
        params = self.get_difficulty_params(difficulty)

        # Generate two fractions
        denom_min = params.get("denom_min", 2)
        denom_max = params.get("denom_max", 10)

        d1 = rng.randint(denom_min, denom_max)
        d2 = rng.randint(denom_min, denom_max)

        # Generate proper fractions (numerator != 0 for divisor)
        n1 = rng.randint(1, d1 - 1) if d1 > 1 else 1
        n2 = rng.randint(1, d2 - 1) if d2 > 1 else 1

        # Compute result: (n1/d1) / (n2/d2) = (n1/d1) x (d2/n2) = (n1*d2)/(d1*n2)
        result_num = n1 * d2
        result_den = d1 * n2

        # Check if simplification is needed
        g = gcd_func(result_num, result_den)
        needs_simplify = g > 1
        simp_num, simp_den = simplify_fraction(result_num, result_den)

        # Build problem data for strategy
        problem_data = {
            "n1": n1,
            "d1": d1,
            "n2": n2,
            "d2": d2,
            "result_num": result_num,
            "result_den": result_den,
            "needs_simplify": needs_simplify,
            "gcd_value": g,
            "simplified_num": simp_num,
            "simplified_den": simp_den,
        }

        # Generate reasoning steps
        steps = self._strategy.generate_steps(problem_data)

        # Format answer
        answer = format_fraction(simp_num, simp_den)

        # Build question with spin
        frac1 = spin_frac(n1, d1, rng)
        frac2 = spin_frac(n2, d2, rng)
        # `spin_div_between`, not `spin_div`: either operand may have rendered
        # as a bare `n/d`, and a bare `/` operator on top of that gives
        # `2/8 / 2/7` -- whitespace as the only cue, and the opposite reading
        # from the left-to-right `/` taught in bands 2 and 4.
        div_sym = spin_div_between(frac1, frac2, rng)
        question_template = f"{{{{COMPUTE_QUERY}}}} ${frac1} {div_sym} {frac2}$?"

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=answer,
            stage=self.stage,  # Use generator's stage property
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=simp_num / simp_den if simp_den != 0 else 0.0,
            symbolic_answer=f"{simp_num}/{simp_den}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps using the strategy."""
        return self._strategy.generate_steps(problem_data)


# =============================================================================
# Stage 3.5: Mixed Number Add/Sub
# =============================================================================


@GeneratorRegistry.register("mixed_number_add_sub", override=True)
class MixedNumberAddSubGenerator(FractionGenerator):
    """
    Generator for mixed number addition/subtraction (Stage 3.6).

    Produces problems like: 2 1/4 + 1 2/3 or 3 1/2 - 1 3/4

    Scratchpad format (from spec):
        <|1|> 2 1/4 + 1 2/3
        <|2|> 2 1/4 = (2 x 4 + 1)/4 = 9/4
        <|3|> 1 2/3 = (1 x 3 + 2)/3 = 5/3
        <|4|> $\text{lcm}(4, 3) = 12$
        <|5|> 9/4 = 27/12
        <|6|> 5/3 = 20/12
        <|7|> = (27 + 20)/12 = 47/12
        <|8|> 47 / 12 = 3 R 11
        <|9|> = 3 11/12
    """

    def __init__(self):
        """Initialize with Stage 3.6 configuration."""
        super().__init__(
            "3.6",
            MIXED_NUMBER_ADD_SUB_CONFIG,
            MixedNumberConvertStrategy(),
        )

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a mixed number add/sub problem."""
        rng = _rng if _rng is not None else random.Random()
        params = self.get_difficulty_params(difficulty)

        # Choose operation
        op = rng.choice(["+", "-"])

        # Get parameter ranges
        whole_min = params.get("whole_min", 1)
        whole_max = params.get("whole_max", 10)
        denom_min = params.get("denom_min", 2)
        denom_max = params.get("denom_max", 10)

        # Generate two mixed numbers. Enforce distinct operands: identical mixed
        # numbers make the two "convert" trace lines byte-identical (unlearnable
        # target noise) and, for subtraction, collapse the problem to the trivial
        # x − x = 0. Resampling the second operand removes both degeneracies while
        # keeping the answer honest.
        whole1 = rng.randint(whole_min, whole_max)
        d1 = rng.randint(denom_min, denom_max)
        n1 = rng.randint(1, d1 - 1) if d1 > 1 else 1

        for _ in range(64):
            whole2 = rng.randint(whole_min, whole_max)
            d2 = rng.randint(denom_min, denom_max)
            n2 = rng.randint(1, d2 - 1) if d2 > 1 else 1
            if (whole2, n2, d2) != (whole1, n1, d1):
                break

        # Convert to improper fractions
        improper_n1, improper_d1 = mixed_to_improper(whole1, n1, d1)
        improper_n2, improper_d2 = mixed_to_improper(whole2, n2, d2)

        # Find LCD and convert
        lcd = lcm_func(improper_d1, improper_d2)
        conv_n1 = improper_n1 * (lcd // improper_d1)
        conv_n2 = improper_n2 * (lcd // improper_d2)

        # For subtraction, ensure non-negative result
        if op == "-" and conv_n1 < conv_n2:
            # Swap mixed numbers
            whole1, whole2 = whole2, whole1
            n1, n2 = n2, n1
            d1, d2 = d2, d1
            improper_n1, improper_d1 = mixed_to_improper(whole1, n1, d1)
            improper_n2, improper_d2 = mixed_to_improper(whole2, n2, d2)
            conv_n1 = improper_n1 * (lcd // improper_d1)
            conv_n2 = improper_n2 * (lcd // improper_d2)

        # Compute result
        if op == "+":
            result_num = conv_n1 + conv_n2
        else:
            result_num = conv_n1 - conv_n2
        result_den = lcd

        # Simplify result
        simp_num, simp_den = simplify_fraction(result_num, result_den)

        # Convert back to mixed number
        result_whole, result_frac_num, result_frac_den = improper_to_mixed(simp_num, simp_den)

        # Build problem data for strategy
        problem_data = {
            "whole1": whole1,
            "n1": n1,
            "d1": d1,
            "whole2": whole2,
            "n2": n2,
            "d2": d2,
            "op": op,
            "improper_n1": improper_n1,
            "improper_d1": improper_d1,
            "improper_n2": improper_n2,
            "improper_d2": improper_d2,
            "lcd": lcd,
            "conv_n1": conv_n1,
            "conv_n2": conv_n2,
            "result_num": simp_num,
            "result_den": simp_den,
            "result_whole": result_whole,
            "result_frac_num": result_frac_num,
            "result_frac_den": result_frac_den,
        }

        # Generate reasoning steps
        steps = self._strategy.generate_steps(problem_data)

        # Format answer
        answer = format_mixed(result_whole, result_frac_num, result_frac_den)

        # Build question with spin
        mixed1_str = f"{whole1}\\frac{{{n1}}}{{{d1}}}"
        mixed2_str = f"{whole2}\\frac{{{n2}}}{{{d2}}}"
        op_sym = spin_plus(rng) if op == "+" else spin_minus(rng)
        question_template = f"{{{{COMPUTE_QUERY}}}} ${mixed1_str} {op_sym} {mixed2_str}$?"

        # Compute numeric answer
        numeric = result_whole + (result_frac_num / result_frac_den) if result_frac_den != 0 else float(result_whole)

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=answer,
            stage=self.stage,  # Use generator's stage property
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=numeric,
            symbolic_answer=answer,
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps using the strategy."""
        return self._strategy.generate_steps(problem_data)


# =============================================================================
# Stage 3.6: Mixed Number Mul/Div
# =============================================================================


@GeneratorRegistry.register("mixed_number_mul_div", override=True)
class MixedNumberMulDivGenerator(FractionGenerator):
    """
    Generator for mixed number multiplication/division (Stage 3.7.1).

    Produces problems like: 1 1/2 x 2 2/3 or 2 1/4 / 1 1/2

    Scratchpad format (from spec):
        <|1|> 1 1/2 x 2 2/3
        <|2|> 1 1/2 = (1 x 2 + 1)/2 = 3/2
        <|3|> 2 2/3 = (2 x 3 + 2)/3 = 8/3
        <|4|> = 3/2 x 8/3
        <|5|> = (3 x 8)/(2 x 3)
        <|6|> = 24/6
        <|7|> = 4
    """

    def __init__(self):
        """Initialize with Stage 3.7.1 configuration."""
        super().__init__(
            "3.7.1",
            MIXED_NUMBER_MUL_DIV_CONFIG,
            MixedNumberConvertStrategy(),
        )

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a mixed number mul/div problem."""
        rng = _rng if _rng is not None else random.Random()
        params = self.get_difficulty_params(difficulty)

        # Choose operation
        op = rng.choice(["*", "/"])

        # Get parameter ranges
        whole_min = params.get("whole_min", 1)
        whole_max = params.get("whole_max", 10)
        denom_min = params.get("denom_min", 2)
        denom_max = params.get("denom_max", 10)

        # Generate two mixed numbers
        whole1 = rng.randint(whole_min, whole_max)
        d1 = rng.randint(denom_min, denom_max)
        n1 = rng.randint(1, d1 - 1) if d1 > 1 else 1

        whole2 = rng.randint(whole_min, whole_max)
        d2 = rng.randint(denom_min, denom_max)
        n2 = rng.randint(1, d2 - 1) if d2 > 1 else 1

        # Convert to improper fractions
        improper_n1, improper_d1 = mixed_to_improper(whole1, n1, d1)
        improper_n2, improper_d2 = mixed_to_improper(whole2, n2, d2)

        # Compute result based on operation
        if op == "*":
            # Multiplication: (a/b) x (c/d) = (a*c)/(b*d)
            result_num = improper_n1 * improper_n2
            result_den = improper_d1 * improper_d2
        else:
            # Division: (a/b) / (c/d) = (a/b) x (d/c) = (a*d)/(b*c)
            result_num = improper_n1 * improper_d2
            result_den = improper_d1 * improper_n2

        # Simplify result
        simp_num, simp_den = simplify_fraction(result_num, result_den)

        # Convert back to mixed number
        result_whole, result_frac_num, result_frac_den = improper_to_mixed(simp_num, simp_den)

        # Build problem data for strategy
        problem_data = {
            "whole1": whole1,
            "n1": n1,
            "d1": d1,
            "whole2": whole2,
            "n2": n2,
            "d2": d2,
            "op": op,
            "improper_n1": improper_n1,
            "improper_d1": improper_d1,
            "improper_n2": improper_n2,
            "improper_d2": improper_d2,
            "lcd": None,  # Not used for mul/div
            "conv_n1": None,
            "conv_n2": None,
            "result_num": simp_num,
            "result_den": simp_den,
            "result_whole": result_whole,
            "result_frac_num": result_frac_num,
            "result_frac_den": result_frac_den,
        }

        # Generate reasoning steps
        steps = self._strategy.generate_steps(problem_data)

        # Format answer
        answer = format_mixed(result_whole, result_frac_num, result_frac_den)

        # Build question with spin
        mixed1_str = f"{whole1}\\frac{{{n1}}}{{{d1}}}"
        mixed2_str = f"{whole2}\\frac{{{n2}}}{{{d2}}}"
        op_sym = spin_times(rng) if op == "*" else spin_div(rng)
        question_template = f"{{{{COMPUTE_QUERY}}}} ${mixed1_str} {op_sym} {mixed2_str}$?"

        # Compute numeric answer
        numeric = result_whole + (result_frac_num / result_frac_den) if result_frac_den != 0 else float(result_whole)

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=answer,
            stage=self.stage,  # Use generator's stage property
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=numeric,
            symbolic_answer=answer,
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps using the strategy."""
        return self._strategy.generate_steps(problem_data)
