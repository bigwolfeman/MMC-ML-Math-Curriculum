"""
Fraction-decimal conversion and decimal arithmetic generators for Stage 3.

This module provides generators for:
- Converting fractions to decimals (terminating only)
- Converting decimals to fractions
- Decimal addition, subtraction, multiplication

All generators produce exact answers without floating point errors.
"""

import random
from decimal import Decimal, ROUND_DOWN
from fractions import Fraction
from math import gcd
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import SCRATCH_TIMES, SCRATCH_DIV, SCRATCH_GCD
from olympiad_data.core.digit_format import format_answer


def latex_frac(num: int, den: int) -> str:
    """Format fraction as LaTeX."""
    if den == 1:
        return str(num)
    return f"\\frac{{{num}}}{{{den}}}"


def simplify_fraction(num: int, den: int) -> Tuple[int, int]:
    """Reduce fraction to lowest terms."""
    if num == 0:
        return 0, 1
    g = gcd(abs(num), abs(den))
    if den < 0:
        num, den = -num, -den
    return num // g, den // g


def has_terminating_decimal(denominator: int) -> bool:
    """Check if a fraction with this denominator has a terminating decimal."""
    # A fraction in lowest terms has terminating decimal iff
    # denominator only has prime factors 2 and 5
    d = denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    return d == 1


def fraction_to_decimal_str(num: int, den: int, max_places: int = 10) -> str:
    """Convert fraction to exact decimal string."""
    # Use Python's Fraction and Decimal for exact conversion
    frac = Fraction(num, den)
    # Convert to decimal with sufficient precision
    decimal_val = Decimal(frac.numerator) / Decimal(frac.denominator)
    # Format without trailing zeros but keep at least one decimal place if needed
    result = format(decimal_val, f'.{max_places}f').rstrip('0').rstrip('.')
    if '.' not in result and num % den != 0:
        result = format(decimal_val, '.1f')
    return result


def decimal_str_to_fraction(decimal_str: str) -> Tuple[int, int]:
    """Convert decimal string to fraction (num, den)."""
    frac = Fraction(decimal_str).limit_denominator(10000)
    return frac.numerator, frac.denominator


def format_decimal_result(result_val: Decimal) -> str:
    """Format a decimal result with comma formatting for large numbers.

    If the result is a whole number (no decimal part), uses format_answer
    to add comma separators for numbers >= 1000.

    If the result has a decimal part, formats the integer portion with
    commas while preserving the decimal portion.

    Args:
        result_val: The Decimal value to format.

    Returns:
        Formatted string with appropriate comma separators.
    """
    # Convert to string and strip trailing zeros
    result_str = str(result_val)
    if '.' in result_str:
        result_str = result_str.rstrip('0').rstrip('.')

    # Check if it's a whole number (no decimal point after stripping)
    if '.' not in result_str:
        # Use format_answer for integer results
        return format_answer(int(result_val))

    # Has decimal part - format integer portion with commas
    int_part, dec_part = result_str.split('.')
    int_val = int(int_part)
    formatted_int = f"{int_val:,}"
    return f"{formatted_int}.{dec_part}"


# Denominators that produce terminating decimals
TERMINATING_DENOMINATORS = [
    2, 4, 5, 8, 10, 16, 20, 25, 32, 40, 50, 64, 80, 100, 125, 200, 250, 500, 1000
]


@GeneratorRegistry.register("fraction_to_decimal")
class FractionDecimalConversionGenerator(ProblemGenerator):
    """
    Generator for fraction-to-decimal conversion problems (Stage 3).

    Produces problems like: "Convert $\\frac{3}{4}$ to a decimal"

    Only generates fractions with terminating decimal representations.

    Shows reasoning:
    1. Set up division
    2. Perform division (or recognize common fraction)
    3. State decimal result

    Difficulty scaling:
    - 0.0-0.3: Simple fractions (halves, quarters, fifths)
    - 0.3-0.7: More denominators, more decimal places
    - 0.7-1.0: Larger values, more complex conversions
    """

    @property
    def stage(self) -> int:
        return 4  # Decimals stage

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

    @property
    def problem_types(self) -> List[str]:
        return ["fraction_to_decimal", "decimal_to_fraction"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a fraction-decimal conversion problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # Randomly choose conversion direction
        if problem_type is None:
            problem_type = rng.choice(["fraction_to_decimal", "decimal_to_fraction"])

        if problem_type == "fraction_to_decimal":
            return self._generate_fraction_to_decimal(params, difficulty, rng)
        else:
            return self._generate_decimal_to_fraction(params, difficulty, rng)

    def _generate_fraction_to_decimal(
        self,
        params: Dict[str, Any],
        difficulty: float,
        rng,
    ) -> Problem:
        """Generate fraction to decimal conversion.

        `rng` is the caller's stream (see `generate`). Every operand must be
        drawn through it -- reaching for the module-level `random` here is what
        made a seeded draw unreproducible even though `generate` bound `_rng`.
        """
        # Pick a denominator that produces terminating decimal
        valid_dens = [d for d in TERMINATING_DENOMINATORS if d <= params["den_max"]]
        den = rng.choice(valid_dens)

        # Pick numerator
        num = rng.randint(1, min(params["num_max"], den * 2))

        # Simplify for cleaner display
        g = gcd(num, den)
        display_num, display_den = num // g, den // g

        # Compute decimal
        decimal_str = fraction_to_decimal_str(display_num, display_den)

        problem_data = {
            "num": display_num,
            "den": display_den,
            "decimal": decimal_str,
            "show_division": difficulty > 0.3,
        }
        steps = self._reasoning_frac_to_dec(problem_data)

        return Problem(
            question_template=f"{{{{CONVERT_QUERY}}}} ${latex_frac(display_num, display_den)}$ to a decimal?",
            steps=steps,
            answer=decimal_str,
            stage=self.stage,
            domain=self.domain,
            problem_type="fraction_to_decimal",
            difficulty=difficulty,
            spin_slots={"CONVERT_QUERY": "CONVERT_QUERY"},
            numeric_answer=float(Fraction(display_num, display_den)),
            symbolic_answer=decimal_str,
        )

    def _generate_decimal_to_fraction(
        self,
        params: Dict[str, Any],
        difficulty: float,
        rng,
    ) -> Problem:
        """Generate decimal to fraction conversion. `rng` is the caller's stream."""
        # Generate a clean decimal by starting with a fraction
        valid_dens = [d for d in TERMINATING_DENOMINATORS if d <= params["den_max"]]
        den = rng.choice(valid_dens)
        num = rng.randint(1, min(params["num_max"], den * 2))

        # Simplify
        simplified_num, simplified_den = simplify_fraction(num, den)

        # Get decimal representation
        decimal_str = fraction_to_decimal_str(simplified_num, simplified_den)

        # Count decimal places for reasoning
        if '.' in decimal_str:
            decimal_places = len(decimal_str.split('.')[1])
            power_of_10 = 10 ** decimal_places
        else:
            decimal_places = 0
            power_of_10 = 1

        problem_data = {
            "decimal": decimal_str,
            "decimal_places": decimal_places,
            "power_of_10": power_of_10,
            "num": simplified_num,
            "den": simplified_den,
            "needs_simplify": gcd(num, den) > 1,
        }
        steps = self._reasoning_dec_to_frac(problem_data)

        return Problem(
            question_template=f"{{{{CONVERT_QUERY}}}} ${decimal_str}$ to a fraction?",
            steps=steps,
            answer=latex_frac(simplified_num, simplified_den),
            stage=self.stage,
            domain=self.domain,
            problem_type="decimal_to_fraction",
            difficulty=difficulty,
            spin_slots={"CONVERT_QUERY": "CONVERT_QUERY"},
            numeric_answer=float(Fraction(simplified_num, simplified_den)),
            symbolic_answer=f"{simplified_num}/{simplified_den}",
        )

    def _reasoning_frac_to_dec(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for fraction to decimal."""
        num = problem_data["num"]
        den = problem_data["den"]
        decimal = problem_data["decimal"]
        show_division = problem_data.get("show_division", False)

        steps = [
            ReasoningStep(
                content=f"${latex_frac(num, den)}$",
                operation="setup",
            ),
        ]

        if show_division:
            steps.append(ReasoningStep(
                content=f"$= {num} {SCRATCH_DIV} {den}$",
                operation="rewrite_as_division",
            ))

        # Check for common fractions
        common_fractions = {
            (1, 2): "0.5", (1, 4): "0.25", (3, 4): "0.75",
            (1, 5): "0.2", (2, 5): "0.4", (3, 5): "0.6", (4, 5): "0.8",
            (1, 8): "0.125", (3, 8): "0.375", (5, 8): "0.625", (7, 8): "0.875",
            (1, 10): "0.1", (1, 20): "0.05", (1, 25): "0.04", (1, 50): "0.02",
        }

        # No prose hints - just show the division setup and result

        steps.append(ReasoningStep(
            content=f"$= {decimal}$",
            operation="result",
        ))

        return tuple(steps)

    def _reasoning_dec_to_frac(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for decimal to fraction."""
        decimal = problem_data["decimal"]
        decimal_places = problem_data["decimal_places"]
        power_of_10 = problem_data["power_of_10"]
        num = problem_data["num"]
        den = problem_data["den"]
        needs_simplify = problem_data.get("needs_simplify", False)

        steps = [
            ReasoningStep(
                content=f"${decimal}$",
                operation="setup",
            ),
        ]

        if decimal_places > 0:
            # Compute the unsimplified numerator
            # Remove decimal point to get integer
            int_str = decimal.replace(".", "")
            int_value = int(int_str)

            # Decimal places observation removed - purely symbolic flow

            steps.append(ReasoningStep(
                content=f"$= {latex_frac(int_value, power_of_10)}$",
                operation="write_fraction",
            ))

            if needs_simplify:
                g = gcd(int_value, power_of_10)
                # Show GCD symbolically instead of prose
                steps.append(ReasoningStep(
                    content=f"${SCRATCH_GCD}({int_value}, {power_of_10}) = {g}$",
                    operation="find_gcd",
                ))

        steps.append(ReasoningStep(
            content=f"$= {latex_frac(num, den)}$",
            operation="result",
        ))

        return tuple(steps)

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly - each type generates its own steps."""
        return ()

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to parameter ranges."""
        if difficulty < 0.3:
            return {"num_max": 10, "den_max": 10}
        elif difficulty < 0.7:
            return {"num_max": 20, "den_max": 50}
        else:
            return {"num_max": 50, "den_max": 200}


@GeneratorRegistry.register("decimal_arithmetic")
class DecimalArithmeticGenerator(ProblemGenerator):
    """
    Generator for decimal arithmetic problems (Stage 3).

    Produces problems like: "Calculate $3.25 + 1.7$?"

    Uses exact arithmetic to avoid floating point errors.

    Operations:
    - Addition
    - Subtraction
    - Multiplication

    Shows reasoning:
    1. Align decimal points (for add/sub)
    2. Perform operation
    3. Place decimal point correctly

    Difficulty scaling:
    - 0.0-0.3: 1 decimal place, small values
    - 0.3-0.7: 1-2 decimal places, medium values
    - 0.7-1.0: 2-3 decimal places, larger values
    """

    @property
    def stage(self) -> int:
        return 4  # Decimals stage

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

    @property
    def problem_types(self) -> List[str]:
        return ["decimal_addition", "decimal_subtraction", "decimal_multiplication"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a decimal arithmetic problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        if problem_type is None:
            if difficulty < 0.5:
                problem_type = rng.choice(["decimal_addition", "decimal_subtraction"])
            else:
                problem_type = rng.choice(self.problem_types)

        if problem_type == "decimal_addition":
            return self._generate_addition(difficulty, rng)
        elif problem_type == "decimal_subtraction":
            return self._generate_subtraction(difficulty, rng)
        else:
            return self._generate_multiplication(difficulty, rng)

    def _generate_decimal(self, params: Dict[str, Any], rng) -> Tuple[str, Decimal]:
        """Generate a random decimal value as string and Decimal.

        `rng` is the caller's stream (see `generate`). Drawing from the
        module-level `random` here is what made a seeded draw unreproducible.
        """
        places = rng.randint(params["places_min"], params["places_max"])
        # Generate integer value and divide
        max_int = params["int_max"] * (10 ** places)
        min_int = params["int_min"] * (10 ** places)
        int_value = rng.randint(min_int, max_int)

        decimal_val = Decimal(int_value) / Decimal(10 ** places)
        decimal_str = format(decimal_val, f'.{places}f').rstrip('0')
        if decimal_str.endswith('.'):
            decimal_str = decimal_str[:-1]
        if '.' not in decimal_str:
            # Add one decimal place for consistency
            decimal_str = format(decimal_val, '.1f')

        return decimal_str, decimal_val

    def _generate_addition(self, difficulty: float, rng) -> Problem:
        """Generate decimal addition problem."""
        params = self.get_difficulty_params(difficulty)

        a_str, a_val = self._generate_decimal(params, rng)
        b_str, b_val = self._generate_decimal(params, rng)

        result_val = a_val + b_val
        result_str = format_decimal_result(result_val)

        problem_data = {
            "a": a_str, "b": b_str,
            "a_val": a_val, "b_val": b_val,
            "result": result_str,
            "operation": "+",
        }
        steps = self._generate_add_sub_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_str} + {b_str}$?",
            steps=steps,
            answer=result_str,
            stage=self.stage,
            domain=self.domain,
            problem_type="decimal_addition",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result_val),
        )

    def _generate_subtraction(self, difficulty: float, rng) -> Problem:
        """Generate decimal subtraction problem (non-negative result)."""
        params = self.get_difficulty_params(difficulty)

        a_str, a_val = self._generate_decimal(params, rng)
        b_str, b_val = self._generate_decimal(params, rng)

        # Ensure a >= b
        if a_val < b_val:
            a_str, b_str = b_str, a_str
            a_val, b_val = b_val, a_val

        result_val = a_val - b_val
        result_str = format_decimal_result(result_val)

        problem_data = {
            "a": a_str, "b": b_str,
            "a_val": a_val, "b_val": b_val,
            "result": result_str,
            "operation": "-",
        }
        steps = self._generate_add_sub_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_str} - {b_str}$?",
            steps=steps,
            answer=result_str,
            stage=self.stage,
            domain=self.domain,
            problem_type="decimal_subtraction",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result_val),
        )

    def _generate_multiplication(self, difficulty: float, rng) -> Problem:
        """Generate decimal multiplication problem."""
        params = self.get_difficulty_params(difficulty)
        # Use smaller values for multiplication to avoid huge results
        params = dict(params)
        params["int_max"] = min(params["int_max"], 20)

        a_str, a_val = self._generate_decimal(params, rng)
        b_str, b_val = self._generate_decimal(params, rng)

        result_val = a_val * b_val
        result_str = format_decimal_result(result_val)

        # Count decimal places
        a_places = len(a_str.split('.')[1]) if '.' in a_str else 0
        b_places = len(b_str.split('.')[1]) if '.' in b_str else 0
        total_places = a_places + b_places

        problem_data = {
            "a": a_str, "b": b_str,
            "a_val": a_val, "b_val": b_val,
            "a_places": a_places, "b_places": b_places,
            "total_places": total_places,
            "result": result_str,
        }
        steps = self._generate_mult_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a_str} {SCRATCH_TIMES} {b_str}$?",
            steps=steps,
            answer=result_str,
            stage=self.stage,
            domain=self.domain,
            problem_type="decimal_multiplication",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result_val),
        )

    def _generate_add_sub_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for addition/subtraction."""
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]
        op = problem_data["operation"]

        steps = [
            ReasoningStep(
                content=f"${a} {op} {b}$",
                operation="setup",
            ),
            # Removed prose "align decimal points" - purely symbolic
            ReasoningStep(
                content=f"$= {result}$",
                operation="result",
            ),
        ]

        return tuple(steps)

    def _generate_mult_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for multiplication."""
        a = problem_data["a"]
        b = problem_data["b"]
        a_places = problem_data["a_places"]
        b_places = problem_data["b_places"]
        total_places = problem_data["total_places"]
        result = problem_data["result"]

        # Get integer values for reasoning
        a_int = a.replace(".", "")
        b_int = b.replace(".", "")
        product_int = int(a_int) * int(b_int)

        steps = [
            ReasoningStep(
                content=f"${a} {SCRATCH_TIMES} {b}$",
                operation="setup",
            ),
            # Removed prose about decimal places - show integer multiplication symbolically
            ReasoningStep(
                content=f"${a_int} {SCRATCH_TIMES} {b_int} = {product_int}$",
                operation="multiply_integers",
            ),
            ReasoningStep(
                content=f"$= {result}$",
                operation="result",
            ),
        ]

        return tuple(steps)

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly - each type generates its own steps."""
        return ()

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to parameter ranges."""
        if difficulty < 0.3:
            return {
                "int_min": 1, "int_max": 50,
                "places_min": 1, "places_max": 1,
            }
        elif difficulty < 0.7:
            return {
                "int_min": 1, "int_max": 100,
                "places_min": 1, "places_max": 2,
            }
        else:
            return {
                "int_min": 1, "int_max": 200,
                "places_min": 1, "places_max": 3,
            }


__all__ = [
    "FractionDecimalConversionGenerator",
    "DecimalArithmeticGenerator",
]
