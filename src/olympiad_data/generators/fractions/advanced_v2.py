"""
Advanced fraction generators (v2) for stages 3.7.2-3.14.

This module provides generators for:
- 3.7.2: Small 2-Digit Denom Add/Sub (denom 10-20) [TRANSITION]
- 3.8: 2-Digit Denom Add/Sub (denom 10-99)
- 3.9: 2-Digit Denom Mul/Div (denom 10-99)
- 3.10: 3-Digit Denom Add/Sub (denom 100-999)
- 3.11: 3-Digit Denom Mul/Div (denom 100-999)
- 3.12: Fraction Comparison (cross multiply)
- 3.13: Multi-Step Fractions (PEMDAS)
- 3.14: Fraction to Decimal Conversion (bar notation)

Key design principles:
- Uses V2 config-driven architecture with StageConfig
- Reuses reasoning strategies from olympiad_data.generators.reasoning.fractions
- Scratchpads: UTF-8 symbols, a/b notation, NO natural language
- Use LaTeX for gcd/lcm: $\\gcd(a, b) = c$ and $\\text{lcm}(a, b) = c$
- All generators registered via @GeneratorRegistry.register()
"""

import random
from math import gcd
from typing import Any, Dict, List, Optional, Tuple
from fractions import Fraction

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.config.types import OperandShape, StageConfig
from olympiad_data.generators.config.fraction_stages import (
    FRACTION_SMALL_2DIGIT_DENOM_ADD_SUB_CONFIG,
    FRACTION_2DIGIT_DENOM_ADD_SUB_CONFIG,
    FRACTION_2DIGIT_DENOM_MUL_DIV_CONFIG,
    FRACTION_3DIGIT_DENOM_ADD_SUB_CONFIG,
    FRACTION_3DIGIT_DENOM_ADD_SUB_1D_NUM_CONFIG,
    FRACTION_3DIGIT_DENOM_ADD_SUB_2D_NUM_CONFIG,
    FRACTION_3DIGIT_DENOM_ADD_SUB_3D_NUM_CONFIG,
    FRACTION_3DIGIT_DENOM_MUL_DIV_CONFIG,
    FRACTION_MIXED_DENOM_MUL_DIV_CONFIG,
    FRACTION_3DIGIT_DENOM_MUL_DIV_1D_NUM_CONFIG,
    FRACTION_3DIGIT_DENOM_MUL_DIV_2D_NUM_CONFIG,
    FRACTION_3DIGIT_DENOM_MUL_DIV_3D_NUM_CONFIG,
    FRACTION_COMPARISON_CONFIG,
    FRACTION_MULTISTEP_CONFIG,
    FRACTION_MULTISTEP_2OP_ADDSUB_CONFIG,
    FRACTION_MULTISTEP_2OP_MIXED_CONFIG,
    FRACTION_MULTISTEP_3OP_CONFIG,
    FRACTION_MULTISTEP_PARENS_CONFIG,
    FRACTION_TO_DECIMAL_CONFIG,
)
from olympiad_data.generators.reasoning.fractions import (
    LCDAddSubStrategy,
    FractionMulStrategy,
    FractionDivStrategy,
    FractionCompareStrategy,
    FractionToDecimalStrategy,
    _cross_cancel,
)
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
    spin_frac,
    spin_times,
    spin_div,
    spin_div_between,
    spin_plus,
    spin_minus,
    spin_lt,
    spin_gt,
    spin_le,
    spin_ge,
    spin_eq,
    spin_ne,
)


# =============================================================================
# Helper Functions
# =============================================================================


def lcm(a: int, b: int) -> int:
    """Compute least common multiple."""
    return abs(a * b) // gcd(a, b)


def simplify_fraction(num: int, den: int) -> Tuple[int, int]:
    """Reduce fraction to lowest terms."""
    if num == 0:
        return 0, 1
    g = gcd(abs(num), abs(den))
    if den < 0:
        num, den = -num, -den
    return num // g, den // g


def _fmt(n: int) -> str:
    """Format a number with commas for thousands."""
    from olympiad_data.core.digit_format import to_comma_format
    return to_comma_format(n)


def _format_fraction(num: int, denom: int) -> str:
    """Format a fraction as 'num/denom' or just 'num' if denom is 1."""
    if denom == 1:
        return _fmt(num)
    return f"{_fmt(num)}/{_fmt(denom)}"


def _format_mixed(whole: int, num: int, denom: int) -> str:
    """Format a mixed number as 'whole num/denom'."""
    if num == 0:
        return _fmt(whole)
    if whole == 0:
        return _format_fraction(num, denom)
    return f"{_fmt(whole)} {_fmt(num)}/{_fmt(denom)}"


def _improper_to_mixed(num: int, denom: int) -> Tuple[int, int, int]:
    """Convert improper fraction to mixed number (whole, num, denom)."""
    whole = abs(num) // denom
    remainder = abs(num) % denom
    if num < 0:
        whole = -whole
    return whole, remainder, denom


def _mixed_to_improper(whole: int, num: int, denom: int) -> Tuple[int, int]:
    """Convert mixed number to improper fraction."""
    if whole < 0:
        return whole * denom - num, denom
    return whole * denom + num, denom


def _get_op_symbol(op: str) -> str:
    """Get the scratchpad symbol for an operation."""
    if op in ("+", "add"):
        return SCRATCH_PLUS
    elif op in ("-", "sub", "subtract"):
        return SCRATCH_MINUS
    elif op in ("*", "mul", "multiply"):
        return SCRATCH_TIMES
    elif op in ("/", "div", "divide"):
        return SCRATCH_DIV
    return op


def _fraction_to_decimal_with_bar(num: int, denom: int, max_digits: int | None = None) -> str:
    """
    Convert fraction to decimal string with bar notation for repeating decimals.

    Uses combining macron (U+0304) for bar notation as specified in curriculum.
    Examples:
        1/3 = 0.3̄
        1/6 = 0.16̄
        5/12 = 0.416̄
        1/7 = 0.142857̄ (when max_digits allows)
    """
    if denom == 0:
        raise ValueError("Denominator cannot be zero")

    # Handle sign
    negative = (num < 0) != (denom < 0)
    num, denom = abs(num), abs(denom)

    # Integer part
    integer_part = num // denom
    remainder = num % denom

    if remainder == 0:
        result = str(integer_part)
        return f"-{result}" if negative else result

    # Decimal part - track remainders for cycle detection
    decimal_digits = []
    remainder_positions = {}

    # A remainder repeats or reaches zero within at most ``denom`` iterations.
    # The former max_digits=10 cutoff mislabeled longer periods as terminating
    # and emitted a numerically false truncated answer (e.g. denominators 29/97).
    while remainder != 0:
        if remainder in remainder_positions:
            # Found a cycle - repeating decimal
            cycle_start = remainder_positions[remainder]
            non_repeating = decimal_digits[:cycle_start]
            repeating = decimal_digits[cycle_start:]

            # Build result with bar notation
            result = f"{integer_part}."
            result += "".join(map(str, non_repeating))
            # Add combining macron (U+0304) to each digit in repeating part
            for digit in repeating:
                result += str(digit) + "\u0304"

            return f"-{result}" if negative else result

        remainder_positions[remainder] = len(decimal_digits)
        remainder *= 10
        digit = remainder // denom
        decimal_digits.append(digit)
        remainder = remainder % denom

    # Terminating decimal
    result = f"{integer_part}." + "".join(map(str, decimal_digits))
    return f"-{result}" if negative else result


def _is_terminating_decimal(denom: int) -> bool:
    """Check if 1/denom produces a terminating decimal."""
    # A fraction terminates iff denominator (in lowest terms) has only 2 and 5 as factors
    d = denom
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    return d == 1


# =============================================================================
# Base Classes
# =============================================================================


class ScaledDenomAddSubGenerator(ProblemGenerator):
    """Base class for scaled denominator add/sub generators (3.7, 3.9)."""

    def __init__(self, config: StageConfig):
        """Initialize with configuration."""
        super().__init__()
        self._config = config
        self._lcd_strategy = LCDAddSubStrategy()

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

    # Small coprime pairs for LCD-constrained denominator generation.
    # d1 = base*k1, d2 = base*k2 → GCD = base, LCD multipliers = k2, k1 (single-digit)
    _LCD_COPRIME_PAIRS = [
        (2, 3), (2, 5), (2, 7), (3, 4), (3, 5), (3, 7),
        (4, 5), (4, 7), (4, 9), (5, 6), (5, 7), (5, 8),
        (5, 9), (6, 7), (7, 8), (7, 9), (8, 9),
    ]

    def _generate_fraction(
        self,
        denom_min: int,
        denom_max: int,
        include_mixed: bool,
        rng: random.Random,
    ) -> Tuple[int, int, int, int]:
        """Generate a fraction with optional mixed number form.

        Returns: (whole, num, denom, improper_num) where improper_num = whole*denom + num
        """
        denom = rng.randint(denom_min, denom_max)

        if include_mixed and rng.random() < 0.3:
            # Generate mixed number
            whole = rng.randint(1, 5)
            num = rng.randint(1, denom - 1)
            improper_num = whole * denom + num
        else:
            # Generate proper or improper fraction
            whole = 0
            if rng.random() < 0.3:  # 30% improper fractions
                num = rng.randint(denom + 1, denom * 3)
            else:
                num = rng.randint(1, denom - 1)
            improper_num = num

        return whole, num, denom, improper_num

    def _generate_lcd_constrained_pair(
        self,
        denom_min: int,
        denom_max: int,
        rng: random.Random,
    ) -> Tuple[int, int]:
        """Generate two denominators with controlled LCD magnitude.

        Strategy: d1 = base * k1, d2 = base * k2 where k1, k2 are
        small coprime multipliers.

        Guarantees:
        - GCD(d1, d2) = base (short Euclidean algorithm — 1-2 steps)
        - LCD multipliers are k2 and k1 (single-digit)
        - LCD = base * k1 * k2 (bounded, no 6-digit explosion)

        Returns: (d1, d2)
        """
        k1, k2 = rng.choice(self._LCD_COPRIME_PAIRS)
        k_lo, k_hi = min(k1, k2), max(k1, k2)
        # Both denoms must be in [denom_min, denom_max]:
        #   base * k_lo >= denom_min → base >= ceil(denom_min / k_lo)
        #   base * k_hi <= denom_max → base <= denom_max // k_hi
        base_min = max(2, (denom_min + k_lo - 1) // k_lo)
        base_max = denom_max // k_hi
        if base_min > base_max:
            # Range too narrow for this pair — use safest pair (2,3)
            k1, k2 = 2, 3
            base_min = max(2, (denom_min + 1) // 2)
            base_max = denom_max // 3
        if base_min > base_max:
            # Extremely narrow range — just use denom_min as both
            return denom_min, denom_min
        base = rng.randint(base_min, base_max)
        return base * k1, base * k2

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        operand_shape: Optional[OperandShape] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a scaled denominator add/sub problem."""
        rng = _rng if _rng is not None else random.Random()

        # Get difficulty parameters
        params = self._config.get_params_for_difficulty(difficulty)
        denom_min = params.get("denom_min", 10)
        denom_max = params.get("denom_max", 99)
        include_mixed = params.get("include_mixed", False)

        # Choose operation
        op = rng.choice(["+", "-"])

        # Generate fractions with LCD-constrained denom pairs to prevent
        # coprime pairs that cause LCD explosion and large multipliers.
        # Applies to all ScaledDenomAddSub stages (3.7.2, 3.8, 3.10.x).
        constrained_d1, constrained_d2 = self._generate_lcd_constrained_pair(
            denom_min, denom_max, rng
        )
        w1, n1, _, imp_n1 = self._generate_fraction(
            constrained_d1, constrained_d1, include_mixed, rng
        )
        d1 = constrained_d1
        w2, n2, _, imp_n2 = self._generate_fraction(
            constrained_d2, constrained_d2, include_mixed, rng
        )
        d2 = constrained_d2

        # For subtraction, ensure first >= second
        if op == "-":
            val1 = Fraction(imp_n1, d1)
            val2 = Fraction(imp_n2, d2)
            if val1 < val2:
                w1, w2 = w2, w1
                n1, n2 = n2, n1
                d1, d2 = d2, d1
                imp_n1, imp_n2 = imp_n2, imp_n1

        # Compute LCD and result
        lcd = lcm(d1, d2)
        mult1 = lcd // d1
        mult2 = lcd // d2
        conv_n1 = imp_n1 * mult1
        conv_n2 = imp_n2 * mult2

        if op == "+":
            result_num = conv_n1 + conv_n2
        else:
            result_num = conv_n1 - conv_n2
        result_den = lcd

        # Simplify
        simp_num, simp_den = simplify_fraction(result_num, result_den)
        needs_simplify = (result_num != simp_num) or (result_den != simp_den)

        # Generate reasoning steps
        problem_data = {
            "n1": imp_n1, "d1": d1,
            "n2": imp_n2, "d2": d2,
            "op": op,
            "lcd": lcd,
            "conv_n1": conv_n1,
            "conv_n2": conv_n2,
            "result_num": result_num,
            "result_den": result_den,
            "needs_simplify": needs_simplify,
            "simplified_num": simp_num,
            "simplified_den": simp_den,
            "gcd_value": gcd(abs(result_num), result_den) if needs_simplify else 1,
        }
        steps = self._lcd_strategy.generate_steps(problem_data)

        # Format question
        frac1_display = _format_fraction(imp_n1, d1) if w1 == 0 else _format_mixed(w1, n1, d1)
        frac2_display = _format_fraction(imp_n2, d2) if w2 == 0 else _format_mixed(w2, n2, d2)
        op_spin = spin_plus(rng) if op == "+" else spin_minus(rng)

        question = f"{{{{COMPUTE_QUERY}}}} ${spin_frac(imp_n1, d1, rng)} {op_spin} {spin_frac(imp_n2, d2, rng)}$?"

        # Format answer
        answer = _format_fraction(simp_num, simp_den)

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,  # Use generator's stage property
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=simp_num / simp_den if simp_den != 0 else None,
            symbolic_answer=f"{simp_num}/{simp_den}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps."""
        return self._lcd_strategy.generate_steps(problem_data)


class ScaledDenomMulDivGenerator(ProblemGenerator):
    """Base class for scaled denominator mul/div generators (3.8, 3.10)."""

    def __init__(self, config: StageConfig):
        """Initialize with configuration."""
        super().__init__()
        self._config = config
        self._mul_strategy = FractionMulStrategy()
        self._div_strategy = FractionDivStrategy()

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

    def _generate_fraction(
        self,
        denom_min: int,
        denom_max: int,
        rng: random.Random,
        num_min: int = 1,
        num_max: int = 50,
    ) -> Tuple[int, int]:
        """Generate a fraction (num, denom)."""
        denom = rng.randint(denom_min, denom_max)
        # Keep numerators within specified range
        num = rng.randint(num_min, min(num_max, denom - 1) if num_max < denom else num_max)
        return num, denom

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        operand_shape: Optional[OperandShape] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a scaled denominator mul/div problem."""
        rng = _rng if _rng is not None else random.Random()

        # Get difficulty parameters
        params = self._config.get_params_for_difficulty(difficulty)
        denom_min = params.get("denom_min", 10)
        denom_max = params.get("denom_max", 99)
        num_min = params.get("num_min", 1)
        num_max = params.get("num_max", 50)

        # Choose operation
        op = rng.choice(["*", "/"])

        # Generate fractions
        n1, d1 = self._generate_fraction(denom_min, denom_max, rng, num_min, num_max)
        n2, d2 = self._generate_fraction(denom_min, denom_max, rng, num_min, num_max)

        # Ensure divisor is not zero
        if op == "/" and n2 == 0:
            n2 = rng.randint(1, d2 - 1)

        # Compute result
        if op == "*":
            result_num = n1 * n2
            result_den = d1 * d2
        else:  # Division
            result_num = n1 * d2
            result_den = d1 * n2

        # Simplify
        simp_num, simp_den = simplify_fraction(result_num, result_den)
        needs_simplify = (result_num != simp_num) or (result_den != simp_den)

        # Generate reasoning steps
        problem_data = {
            "n1": n1, "d1": d1,
            "n2": n2, "d2": d2,
            "result_num": result_num,
            "result_den": result_den,
            "needs_simplify": needs_simplify,
            "simplified_num": simp_num,
            "simplified_den": simp_den,
            "gcd_value": gcd(abs(result_num), result_den) if needs_simplify else 1,
        }

        # Operands are rendered BEFORE the operator is chosen, so the operator
        # can see whether either side came out as a bare `n/d` -- otherwise
        # `2/5 / 5/10` ships, which reads left-to-right as ((2/5)/5)/10 under
        # the convention bands 2 and 4 teach.
        frac1 = spin_frac(n1, d1, rng)
        frac2 = spin_frac(n2, d2, rng)
        if op == "*":
            steps = self._mul_strategy.generate_steps(problem_data)
            op_spin = spin_times(rng)
        else:
            steps = self._div_strategy.generate_steps(problem_data)
            op_spin = spin_div_between(frac1, frac2, rng)

        question = f"{{{{COMPUTE_QUERY}}}} ${frac1} {op_spin} {frac2}$?"
        answer = _format_fraction(simp_num, simp_den)

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,  # Use generator's stage property
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=simp_num / simp_den if simp_den != 0 else None,
            symbolic_answer=f"{simp_num}/{simp_den}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps."""
        if problem_data.get("op") == "*":
            return self._mul_strategy.generate_steps(problem_data)
        return self._div_strategy.generate_steps(problem_data)


# =============================================================================
# Registered Generators
# =============================================================================


@GeneratorRegistry.register("fraction_small_2digit_denom_add_sub", override=True)
class FractionSmall2DigitDenomAddSubGenerator(ScaledDenomAddSubGenerator):
    """Generator for Stage 3.7.2: Small 2-digit denominator add/sub (transition stage)."""

    def __init__(self):
        """Initialize with Stage 3.7.2 configuration."""
        super().__init__(FRACTION_SMALL_2DIGIT_DENOM_ADD_SUB_CONFIG)


@GeneratorRegistry.register("fraction_2digit_denom_add_sub", override=True)
class Fraction2DigitDenomAddSubGenerator(ScaledDenomAddSubGenerator):
    """Generator for Stage 3.8: 2-digit denominator add/sub."""

    def __init__(self):
        """Initialize with Stage 3.8 configuration."""
        super().__init__(FRACTION_2DIGIT_DENOM_ADD_SUB_CONFIG)


@GeneratorRegistry.register("fraction_2digit_denom_mul_div", override=True)
class Fraction2DigitDenomMulDivGenerator(ScaledDenomMulDivGenerator):
    """Generator for Stage 3.9: 2-digit denominator mul/div."""

    def __init__(self):
        """Initialize with Stage 3.9 configuration."""
        super().__init__(FRACTION_2DIGIT_DENOM_MUL_DIV_CONFIG)


# Legacy generator removed - use 3.10.1, 3.10.2, 3.10.3 sub-substages instead
# The old Fraction3DigitDenomAddSubGenerator has been replaced by:
# - Fraction3DigitDenomAddSub1dNumGenerator (3.10.1)
# - Fraction3DigitDenomAddSub2dNumGenerator (3.10.2)
# - Fraction3DigitDenomAddSub3dNumGenerator (3.10.3)


@GeneratorRegistry.register("fraction_3digit_denom_add_sub_1d_num", override=True)
class Fraction3DigitDenomAddSub1dNumGenerator(ScaledDenomAddSubGenerator):
    """Generator for Stage 3.10.1: 3-digit denom add/sub, 1-digit numerators."""

    def __init__(self):
        """Initialize with Stage 3.10.1 configuration."""
        super().__init__(FRACTION_3DIGIT_DENOM_ADD_SUB_1D_NUM_CONFIG)

    def _generate_fraction(
        self,
        denom_min: int,
        denom_max: int,
        include_mixed: bool,
        rng: random.Random,
    ) -> Tuple[int, int, int, int]:
        """Generate a fraction with 1-digit numerator constraint.

        Returns: (whole, num, denom, improper_num) where improper_num = whole*denom + num
        """
        denom = rng.randint(denom_min, denom_max)

        # Get numerator constraints from params (num_min, num_max)
        # For 1-digit: num_min=1, num_max=9
        params = self._config.get_params_for_difficulty(0.5)  # Use any difficulty to get params
        num_min = params.get("num_min", 1)
        num_max = params.get("num_max", 9)

        # Always generate proper fractions for sub-substages (no mixed, no improper)
        whole = 0
        # Constrain numerator to be < denom AND within digit range
        max_num = min(denom - 1, num_max)
        if max_num >= num_min:
            num = rng.randint(num_min, max_num)
        else:
            num = num_min  # Fallback if denom is too small
        improper_num = num

        return whole, num, denom, improper_num


@GeneratorRegistry.register("fraction_3digit_denom_add_sub_2d_num", override=True)
class Fraction3DigitDenomAddSub2dNumGenerator(ScaledDenomAddSubGenerator):
    """Generator for Stage 3.10.2: 3-digit denom add/sub, 2-digit numerators."""

    def __init__(self):
        """Initialize with Stage 3.10.2 configuration."""
        super().__init__(FRACTION_3DIGIT_DENOM_ADD_SUB_2D_NUM_CONFIG)

    def _generate_fraction(
        self,
        denom_min: int,
        denom_max: int,
        include_mixed: bool,
        rng: random.Random,
    ) -> Tuple[int, int, int, int]:
        """Generate a fraction with 2-digit numerator constraint.

        Returns: (whole, num, denom, improper_num) where improper_num = whole*denom + num
        """
        denom = rng.randint(denom_min, denom_max)

        # Get numerator constraints from params (num_min, num_max)
        # For 2-digit: num_min=1, num_max=99
        params = self._config.get_params_for_difficulty(0.5)
        num_min = params.get("num_min", 1)
        num_max = params.get("num_max", 99)

        # Always generate proper fractions for sub-substages (no mixed, no improper)
        whole = 0
        # Constrain numerator to be < denom AND within digit range
        max_num = min(denom - 1, num_max)
        if max_num >= num_min:
            num = rng.randint(num_min, max_num)
        else:
            num = num_min  # Fallback if denom is too small
        improper_num = num

        return whole, num, denom, improper_num


@GeneratorRegistry.register("fraction_3digit_denom_add_sub_3d_num", override=True)
class Fraction3DigitDenomAddSub3dNumGenerator(ScaledDenomAddSubGenerator):
    """Generator for Stage 3.10.3: 3-digit denom add/sub, 3-digit numerators."""

    def __init__(self):
        """Initialize with Stage 3.10.3 configuration."""
        super().__init__(FRACTION_3DIGIT_DENOM_ADD_SUB_3D_NUM_CONFIG)

    def _generate_fraction(
        self,
        denom_min: int,
        denom_max: int,
        include_mixed: bool,
        rng: random.Random,
    ) -> Tuple[int, int, int, int]:
        """Generate a fraction with 3-digit numerator constraint.

        Returns: (whole, num, denom, improper_num) where improper_num = whole*denom + num
        """
        denom = rng.randint(denom_min, denom_max)

        # Get numerator constraints from params (num_min, num_max)
        # For 3-digit: num_min=1, num_max=999
        params = self._config.get_params_for_difficulty(0.5)
        num_min = params.get("num_min", 1)
        num_max = params.get("num_max", 999)

        # No mixed numbers for 3.10.3 — they create 4-digit improper numerators
        # (e.g., whole=5, denom=882 → 4480) which is out of scope for "3-digit"
        # and produces magic jumps in LCD conversion (4480 × 7 = 31360).
        whole = 0
        max_num = min(denom - 1, num_max)
        if max_num >= num_min:
            num = rng.randint(num_min, max_num)
        else:
            num = num_min
        improper_num = num

        return whole, num, denom, improper_num


# Legacy generator removed - use 3.11.1-3.11.4 sub-substages instead
# 3.11.1: Mixed denom bridge (2-digit × 3-digit)
# 3.11.2-3.11.4: Both 3-digit denoms (1d/2d/3d numerators)


@GeneratorRegistry.register("fraction_mixed_denom_mul_div", override=True)
class FractionMixedDenomMulDivGenerator(ScaledDenomMulDivGenerator):
    """Generator for Stage 3.11.1: mixed denom mul/div bridge.

    One fraction has a 2-digit denominator, the other has a 3-digit denominator.
    Products stay ≤5 digits, bridging from 3.9 (both 2-digit) to 3.11.2+ (both 3-digit).
    """

    def __init__(self):
        """Initialize with Stage 3.11.1 bridge configuration."""
        super().__init__(FRACTION_MIXED_DENOM_MUL_DIV_CONFIG)

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        operand_shape: Optional[OperandShape] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a mixed-denom mul/div problem (one 2-digit, one 3-digit denom)."""
        rng = _rng if _rng is not None else random.Random()

        params = self._config.get_params_for_difficulty(difficulty)
        denom2d_min = params.get("denom2d_min", 10)
        denom2d_max = params.get("denom2d_max", 99)
        denom3d_min = params.get("denom3d_min", 100)
        denom3d_max = params.get("denom3d_max", 999)
        num_min = params.get("num_min", 1)
        num_max = params.get("num_max", 9)

        op = rng.choice(["*", "/"])

        # Generate one fraction with 2-digit denom, one with 3-digit denom
        n_2d, d_2d = self._generate_fraction(denom2d_min, denom2d_max, rng, num_min, num_max)
        n_3d, d_3d = self._generate_fraction(denom3d_min, denom3d_max, rng, num_min, num_max)

        # Randomly assign which position gets which denom size
        if rng.random() < 0.5:
            n1, d1, n2, d2 = n_2d, d_2d, n_3d, d_3d
        else:
            n1, d1, n2, d2 = n_3d, d_3d, n_2d, d_2d

        if op == "/" and n2 == 0:
            n2 = rng.randint(1, d2 - 1)

        # Compute result
        if op == "*":
            result_num = n1 * n2
            result_den = d1 * d2
        else:
            result_num = n1 * d2
            result_den = d1 * n2

        simp_num, simp_den = simplify_fraction(result_num, result_den)
        needs_simplify = (result_num != simp_num) or (result_den != simp_den)

        problem_data = {
            "n1": n1, "d1": d1,
            "n2": n2, "d2": d2,
            "result_num": result_num,
            "result_den": result_den,
            "needs_simplify": needs_simplify,
            "simplified_num": simp_num,
            "simplified_den": simp_den,
            "gcd_value": gcd(abs(result_num), result_den) if needs_simplify else 1,
        }

        # Operands are rendered BEFORE the operator is chosen, so the operator
        # can see whether either side came out as a bare `n/d` -- otherwise
        # `2/5 / 5/10` ships, which reads left-to-right as ((2/5)/5)/10 under
        # the convention bands 2 and 4 teach.
        frac1 = spin_frac(n1, d1, rng)
        frac2 = spin_frac(n2, d2, rng)
        if op == "*":
            steps = self._mul_strategy.generate_steps(problem_data)
            op_spin = spin_times(rng)
        else:
            steps = self._div_strategy.generate_steps(problem_data)
            op_spin = spin_div_between(frac1, frac2, rng)

        question = f"{{{{COMPUTE_QUERY}}}} ${frac1} {op_spin} {frac2}$?"
        answer = _format_fraction(simp_num, simp_den)

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=simp_num / simp_den if simp_den != 0 else None,
            symbolic_answer=f"{simp_num}/{simp_den}",
        )


@GeneratorRegistry.register("fraction_3digit_denom_mul_div_1d_num", override=True)
class Fraction3DigitDenomMulDiv1dNumGenerator(ScaledDenomMulDivGenerator):
    """Generator for Stage 3.11.2: 3-digit denominator mul/div, 1-digit numerators."""

    def __init__(self):
        """Initialize with Stage 3.11.2 configuration."""
        super().__init__(FRACTION_3DIGIT_DENOM_MUL_DIV_1D_NUM_CONFIG)


@GeneratorRegistry.register("fraction_3digit_denom_mul_div_2d_num", override=True)
class Fraction3DigitDenomMulDiv2dNumGenerator(ScaledDenomMulDivGenerator):
    """Generator for Stage 3.11.3: 3-digit denominator mul/div, 2-digit numerators."""

    def __init__(self):
        """Initialize with Stage 3.11.3 configuration."""
        super().__init__(FRACTION_3DIGIT_DENOM_MUL_DIV_2D_NUM_CONFIG)


@GeneratorRegistry.register("fraction_3digit_denom_mul_div_3d_num", override=True)
class Fraction3DigitDenomMulDiv3dNumGenerator(ScaledDenomMulDivGenerator):
    """Generator for Stage 3.11.4: 3-digit denominator mul/div, 3-digit numerators."""

    def __init__(self):
        """Initialize with Stage 3.11.4 configuration."""
        super().__init__(FRACTION_3DIGIT_DENOM_MUL_DIV_3D_NUM_CONFIG)


@GeneratorRegistry.register("fraction_comparison", override=True)
class FractionComparisonGenerator(ProblemGenerator):
    """
    Generator for Stage 3.12: Fraction Comparison.

    Uses cross multiplication to compare fractions:
    a/b ? c/d => compare a*d with b*c

    Answer states the relationship: "a/b < c/d", "a/b > c/d", or "a/b = c/d"
    """

    def __init__(self):
        """Initialize with Stage 3.12 configuration."""
        super().__init__()
        self._config = FRACTION_COMPARISON_CONFIG
        self._compare_strategy = FractionCompareStrategy()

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
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        operand_shape: Optional[OperandShape] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a fraction comparison problem."""
        rng = _rng if _rng is not None else random.Random()

        # Get difficulty parameters
        params = self._config.get_params_for_difficulty(difficulty)
        denom_min = params.get("denom_min", 2)
        denom_max = params.get("denom_max", 99)

        # Generate fractions
        d1 = rng.randint(denom_min, denom_max)
        d2 = rng.randint(denom_min, denom_max)
        n1 = rng.randint(1, d1 - 1) if d1 > 1 else 1
        n2 = rng.randint(1, d2 - 1) if d2 > 1 else 1

        # Cross multiply to compare
        cross1 = n1 * d2
        cross2 = d1 * n2

        # Determine actual relationship
        if cross1 > cross2:
            actual_rel = ">"
        elif cross1 < cross2:
            actual_rel = "<"
        else:
            actual_rel = "="

        # Generate reasoning steps (matching spec format)
        frac1 = _format_fraction(n1, d1)
        frac2 = _format_fraction(n2, d2)

        actual_sym = {
            "<": SCRATCH_LT,
            ">": SCRATCH_GT,
            "=": SCRATCH_EQ,
        }.get(actual_rel, SCRATCH_EQ)

        steps = (
            ReasoningStep(content=f"{frac1} ? {frac2}", operation="setup"),
            ReasoningStep(content=f"{_fmt(n1)} {SCRATCH_TIMES} {_fmt(d2)} = {_fmt(cross1)}", operation="cross1"),
            ReasoningStep(content=f"{_fmt(d1)} {SCRATCH_TIMES} {_fmt(n2)} = {_fmt(cross2)}", operation="cross2"),
            ReasoningStep(content=f"{_fmt(cross1)} {actual_sym} {_fmt(cross2)}", operation="compare"),
            ReasoningStep(content=f"{frac1} {actual_sym} {frac2}", operation="conclusion"),
        )

        # Format question - ask for the relationship explicitly. The generic
        # COMPARE_QUERY bank includes "Is", which is not grammatical for
        # "A and B?" comparison prompts.
        frac1_q = spin_frac(n1, d1, rng)
        frac2_q = spin_frac(n2, d2, rng)
        question = rng.choice([
            f"Compare ${frac1_q}$ and ${frac2_q}$.",
            f"Order ${frac1_q}$ and ${frac2_q}$.",
            f"Which relation holds between ${frac1_q}$ and ${frac2_q}$?",
            f"Fill in the relation: ${frac1_q} ? {frac2_q}$.",
        ])

        # Answer states the relationship
        answer = f"{frac1} {actual_sym} {frac2}"

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,  # Use generator's stage property
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={},
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps."""
        return self._compare_strategy.generate_steps(problem_data)


@GeneratorRegistry.register("fraction_multistep", override=True)
class FractionMultiStepGenerator(ProblemGenerator):
    """
    Generator for Stage 3.13: Multi-Step Fraction Operations (PEMDAS).

    Generates expressions with 2-4 operations following PEMDAS order.
    Example: 1/2 + 2/3 * 3/4
    """

    def __init__(self):
        """Initialize with Stage 3.13 configuration."""
        super().__init__()
        self._config = FRACTION_MULTISTEP_CONFIG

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

    def _generate_fraction(
        self,
        denom_min: int,
        denom_max: int,
        rng: random.Random,
        denom_pool: Optional[List[int]] = None,
    ) -> Tuple[int, int]:
        """Generate a fraction (num, denom).

        When `denom_pool` is given, the denominator is drawn from that pool
        (intersected with [denom_min, denom_max]). A pool of highly-composite
        denominators keeps LCDs small across a multi-op chain, which is what
        bounds trace length on the 3-/4-op stages (see FRACTION_MULTISTEP_3OP
        config note). Falls back to the uniform range if the pool is empty here.
        """
        if denom_pool:
            cands = [d for d in denom_pool if denom_min <= d <= denom_max]
            denom = rng.choice(cands) if cands else rng.randint(denom_min, denom_max)
        else:
            denom = rng.randint(denom_min, denom_max)
        num = rng.randint(1, denom - 1) if denom > 1 else 1
        return num, denom

    def _eval_fraction_op(
        self,
        f1: Fraction,
        op: str,
        f2: Fraction,
    ) -> Fraction:
        """Evaluate a single fraction operation."""
        if op == "+":
            return f1 + f2
        elif op == "-":
            return f1 - f2
        elif op == "*":
            return f1 * f2
        elif op == "/":
            return f1 / f2
        raise ValueError(f"Unknown operator: {op}")

    def _format_expr(
        self,
        fractions: List[Tuple[int, int]],
        operators: List[str],
        parens: Optional[Tuple[int, int]] = None,
    ) -> str:
        """Format expression string with optional parentheses."""
        parts = []
        for i, (n, d) in enumerate(fractions):
            frac_str = _format_fraction(n, d)
            if parens and i == parens[0]:
                parts.append("(")
            parts.append(frac_str)
            if parens and i == parens[1]:
                parts.append(")")
            if i < len(operators):
                parts.append(f" {_get_op_symbol(operators[i])} ")
        return "".join(parts)

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        operand_shape: Optional[OperandShape] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a multi-step fraction problem."""
        rng = _rng if _rng is not None else random.Random()

        # Get difficulty parameters
        params = self._config.get_params_for_difficulty(difficulty)
        denom_min = params.get("denom_min", 2)
        denom_max = params.get("denom_max", 50)
        num_operations = params.get("num_operations", 2)
        allowed_ops = params.get("operations", ["+", "-", "*"])
        allow_parens = params.get("allow_parentheses", False)
        # Length/shape controls (opt-in per stage; absent ⇒ legacy behaviour):
        #   denom_pool          — draw denominators from a small composite set (small LCDs)
        #   require_mul_or_div  — guarantee ≥1 × or ÷ so not every op is a 6-line LCD add/sub
        #   max_trace_chars     — reject-and-resample any trace whose (expr+steps) char
        #                         proxy exceeds this (≈ tokens/1.12), a HARD cap against the
        #                         512-token model ceiling. Calibrated 07-04-2026:
        #                         tokens ≈ 1.12·proxy − 19 (resid σ≈9).
        denom_pool = params.get("denom_pool")
        require_md = params.get("require_mul_or_div", False)
        max_trace_chars = params.get("max_trace_chars")

        # Clamp number of operations
        num_ops = min(num_operations, 3)  # Max 3 operations for reasonable complexity
        num_fractions = num_ops + 1
        md_ops = [o for o in allowed_ops if o in ("*", "/")]
        max_attempts = 24 if max_trace_chars else 1
        # Minimum useful (post-dedup) trace length for the char-budgeted multi-op
        # stages (3.13.3/3.13.4, min_steps=4). Only consulted when the resample
        # loop is active (max_trace_chars set); the legacy single-attempt path
        # (e.g. 3.13.1) is unaffected.
        MIN_USEFUL_STEPS = 4

        best = None  # (cand_key, original_fractions, original_operators, parens, final_num, final_den, steps)
        for _attempt in range(max_attempts):
            # Generate fractions
            fractions = [
                self._generate_fraction(denom_min, denom_max, rng, denom_pool)
                for _ in range(num_fractions)
            ]

            # Generate operators, guaranteeing a mul/div when the stage requires it
            operators = [rng.choice(allowed_ops) for _ in range(num_ops)]
            if require_md and md_ops and not any(o in ("*", "/") for o in operators):
                operators[rng.randrange(num_ops)] = rng.choice(md_ops)

            # Decide on parentheses
            parens = None
            if allow_parens and num_fractions >= 3 and rng.random() < 0.4:
                # Add parentheses around first two or last two terms
                if rng.random() < 0.5:
                    parens = (0, 1)
                else:
                    parens = (num_fractions - 2, num_fractions - 1)

            # Evaluate using PEMDAS
            # Convert to Fraction objects
            frac_objs = [Fraction(n, d) for n, d in fractions]

            # Preserve original fractions and operators for step generation
            original_fractions = fractions[:]
            original_operators = operators[:]

            try:
                if parens:
                    # Evaluate parenthesized part first
                    start, end = parens
                    inner_result = frac_objs[start]
                    # Operators between fractions[start] and fractions[end] are at indices start to end-1
                    for j in range(end - start):
                        op_idx = start + j
                        if op_idx < len(operators):
                            inner_result = self._eval_fraction_op(inner_result, operators[op_idx], frac_objs[start + j + 1])

                    # Build new list with parenthesis result
                    new_fracs = frac_objs[:start] + [inner_result] + frac_objs[end + 1:]
                    new_ops = operators[:start] + operators[end:]
                    frac_objs = new_fracs
                    operators = new_ops

                # Now evaluate PEMDAS: * and / first, then + and -
                # First pass: * and /
                while "*" in operators or "/" in operators:
                    for i, op in enumerate(operators):
                        if op in ("*", "/"):
                            result = self._eval_fraction_op(frac_objs[i], op, frac_objs[i + 1])
                            frac_objs = frac_objs[:i] + [result] + frac_objs[i + 2:]
                            operators = operators[:i] + operators[i + 1:]
                            break

                # Second pass: + and -
                result = frac_objs[0]
                for i, op in enumerate(operators):
                    result = self._eval_fraction_op(result, op, frac_objs[i + 1])

                final_num = result.numerator
                final_den = result.denominator

            except (ZeroDivisionError, ValueError, IndexError):
                # Fallback to simple problem if computation fails
                n1, d1 = self._generate_fraction(denom_min, denom_max, rng, denom_pool)
                n2, d2 = self._generate_fraction(denom_min, denom_max, rng, denom_pool)
                original_fractions = [(n1, d1), (n2, d2)]
                original_operators = ["+"]
                parens = None
                result = Fraction(n1, d1) + Fraction(n2, d2)
                final_num = result.numerator
                final_den = result.denominator

            # Simplify
            final_num, final_den = simplify_fraction(final_num, final_den)

            # Generate reasoning steps using original (unmodified) fractions and operators
            steps = self._generate_pemdas_steps(original_fractions, original_operators, parens, final_num, final_den)

            if not max_trace_chars:
                break  # length gate disabled → accept first sample (legacy path)

            # A degenerate expression whose two top-level terms are identical
            # (e.g. 1/2 × 5/6 + 1/2 × 5/6) collapses after fact-dedup: the two
            # byte-identical multiply lines fold to one, dropping the trace below
            # the stage's minimum useful length. Such doubled/cancelled problems
            # carry almost no signal, so resample them. Prefer any attempt that
            # both meets the floor and fits the char budget; fall back to the best
            # (floor-meeting, then shortest) attempt seen.
            meets_floor = len(steps) >= MIN_USEFUL_STEPS

            # Char proxy ≈ question expr + all step contents.
            proxy = (
                len(self._format_expr(original_fractions, original_operators, parens))
                + sum(len(s.content) for s in steps)
                + 20  # "{{COMPUTE_QUERY}} $…$?" wrapper
            )
            # Rank: floor-meeting attempts beat sub-floor ones, then shorter proxy.
            cand_key = (0 if meets_floor else 1, proxy)
            if best is None or cand_key < best[0]:
                best = (cand_key, original_fractions, original_operators, parens, final_num, final_den, steps)
            if meets_floor and proxy <= max_trace_chars:
                break

        # Adopt the accepted (or best-ranked fallback) attempt.
        if max_trace_chars and best is not None:
            _, original_fractions, original_operators, parens, final_num, final_den, steps = best

        # Format question using original fractions and operators
        expr_parts = []
        for i, (n, d) in enumerate(original_fractions):
            if parens and i == parens[0]:
                expr_parts.append("(")
            expr_parts.append(spin_frac(n, d, rng))
            if parens and i == parens[1]:
                expr_parts.append(")")
            if i < len(original_operators):
                op = original_operators[i]
                if op == "+":
                    expr_parts.append(f" {spin_plus(rng)} ")
                elif op == "-":
                    expr_parts.append(f" {spin_minus(rng)} ")
                elif op == "*":
                    expr_parts.append(f" {spin_times(rng)} ")
                elif op == "/":
                    # A multi-term chain is the worst case for this: 3.13.2
                    # shipped `2/5 / 5/10 x 2/11`, three slashes in one
                    # expression with only spacing to say which is a fraction
                    # bar. The following operand is not rendered yet, so pass
                    # the expression so far -- any inline `n/d` already present
                    # rules out a bare `/`.
                    expr_parts.append(f" {spin_div_between(''.join(expr_parts), '', rng)} ")

        question = f"{{{{COMPUTE_QUERY}}}} ${''.join(expr_parts)}$?"
        answer = _format_fraction(final_num, final_den)

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,  # Use generator's stage property
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=final_num / final_den if final_den != 0 else None,
            symbolic_answer=f"{final_num}/{final_den}",
        )

    def _generate_pemdas_steps(
        self,
        fractions: List[Tuple[int, int]],
        operators: List[str],
        parens: Optional[Tuple[int, int]],
        final_num: int,
        final_den: int,
    ) -> Tuple[ReasoningStep, ...]:
        """Generate PEMDAS reasoning steps with fully decomposed LCD and cross-cancellation."""
        steps = []

        # Step 1: Show original expression
        expr_str = self._format_expr(fractions, operators, parens)
        steps.append(ReasoningStep(content=expr_str, operation="setup"))

        frac_objs = [Fraction(n, d) for n, d in fractions]
        ops = operators[:]

        # Step 1b: expose any operand that silently reduces. Fraction() auto-reduces
        # (6/8 → 3/4), so every downstream step works on the reduced form while the
        # setup line still shows the original — a hidden transformation the model
        # would otherwise have to infer. Surface it as one explicit line per operand.
        for (on, od), fo in zip(fractions, frac_objs):
            if od != fo.denominator:  # denominator changed ⇒ operand was reducible
                steps.append(ReasoningStep(
                    content=(
                        f"{_format_fraction(on, od)} {SCRATCH_ARROW} "
                        f"{_format_fraction(fo.numerator, fo.denominator)}"
                    ),
                    operation="reduce_operand"
                ))

        # ── Helper: emit decomposed mul steps (cross-cancel + multiply) ────────
        def _emit_mul_steps(f1: Fraction, f2: Fraction) -> Fraction:
            """Cross-cancel then multiply. Emits steps into outer `steps` list."""
            n1, d1, n2, d2, cancel_steps = _cross_cancel(
                f1.numerator, f1.denominator, f2.numerator, f2.denominator
            )
            for g_val, orig_a, orig_b, sn1, sd1, sn2, sd2 in cancel_steps:
                steps.append(ReasoningStep(
                    content=(
                        f"$\\gcd({_fmt(orig_a)}, {_fmt(orig_b)}) = {_fmt(g_val)}$"
                        f" {SCRATCH_ARROW} {_format_fraction(sn1, sd1)} {SCRATCH_TIMES} {_format_fraction(sn2, sd2)}"
                    ),
                    operation="cross_cancel"
                ))
            raw_num = n1 * n2
            raw_den = d1 * d2
            simp_num, simp_den = simplify_fraction(raw_num, raw_den)
            result_str = _format_fraction(simp_num, simp_den)
            if cancel_steps:
                # Reduced operands already shown; just emit result
                steps.append(ReasoningStep(
                    content=f"= {result_str}",
                    operation="mul_result"
                ))
            else:
                f1_str = _format_fraction(f1.numerator, f1.denominator)
                f2_str = _format_fraction(f2.numerator, f2.denominator)
                steps.append(ReasoningStep(
                    content=(
                        f"{f1_str} {SCRATCH_TIMES} {f2_str} = "
                        f"({_fmt(f1.numerator)} {SCRATCH_TIMES} {_fmt(f2.numerator)})"
                        f"/({_fmt(f1.denominator)} {SCRATCH_TIMES} {_fmt(f2.denominator)})"
                        f" = {result_str}"
                    ),
                    operation="mul_result"
                ))
            return Fraction(simp_num, simp_den)

        def _emit_div_steps(f1: Fraction, f2: Fraction) -> Fraction:
            """Flip divisor, then multiply. Emits steps into outer `steps` list."""
            f1_str = _format_fraction(f1.numerator, f1.denominator)
            f2_str = _format_fraction(f2.numerator, f2.denominator)
            f2_recip_str = _format_fraction(f2.denominator, f2.numerator)
            steps.append(ReasoningStep(
                content=f"{f1_str} {SCRATCH_DIV} {f2_str} = {f1_str} {SCRATCH_TIMES} {f2_recip_str}",
                operation="div_flip"
            ))
            f2_recip = Fraction(f2.denominator, f2.numerator)
            return _emit_mul_steps(f1, f2_recip)

        def _emit_add_sub_steps(f1: Fraction, op: str, f2: Fraction) -> Fraction:
            """Fully decomposed add/sub with explicit GCD/LCD. Emits steps."""
            f1_str = _format_fraction(f1.numerator, f1.denominator)
            f2_str = _format_fraction(f2.numerator, f2.denominator)
            op_sym = SCRATCH_PLUS if op == "+" else SCRATCH_MINUS

            d1, d2 = f1.denominator, f2.denominator
            if d1 == d2:
                res_num = f1.numerator + f2.numerator if op == "+" else f1.numerator - f2.numerator
                simp_num, simp_den = simplify_fraction(res_num, d1)
                raw_str = _format_fraction(res_num, d1)
                result_str = _format_fraction(simp_num, simp_den)
                content = (
                    f"= {f1_str} {op_sym} {f2_str} = "
                    f"({_fmt(f1.numerator)} {op_sym} {_fmt(f2.numerator)})/{_fmt(d1)} = {raw_str}"
                )
                g_r = gcd(abs(res_num), d1)
                if g_r > 1:
                    # `→` reduces, as in the reduce_operand and cross_cancel lines: a trailing
                    # `= 4/5` after `$\\gcd(8, 10) = 2$` read as `2 = 4/5` (Q-DSL W1, 2026-11-06).
                    content += f", $\\gcd({_fmt(abs(res_num))}, {_fmt(d1)}) = {_fmt(g_r)}$ {SCRATCH_ARROW} {result_str}"
                steps.append(ReasoningStep(content=content, operation="add_sub"))
                return Fraction(simp_num, simp_den)

            # Different denominators: GCD → LCM → convert → combine
            g_dens = gcd(d1, d2)
            lcd_val = (d1 * d2) // g_dens
            mult1 = lcd_val // d1
            mult2 = lcd_val // d2
            conv_n1 = f1.numerator * mult1
            conv_n2 = f2.numerator * mult2

            steps.append(ReasoningStep(
                content=f"= {f1_str} {op_sym} {f2_str}",
                operation="add_sub_setup"
            ))
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(d1)}, {_fmt(d2)}) = {_fmt(g_dens)}$",
                operation="gcd_denoms"
            ))
            if g_dens == 1:
                steps.append(ReasoningStep(
                    content=f"$\\text{{lcm}} = {_fmt(d1)} {SCRATCH_TIMES} {_fmt(d2)} = {_fmt(lcd_val)}$",
                    operation="lcm"
                ))
            else:
                steps.append(ReasoningStep(
                    content=f"$\\text{{lcm}} = {_fmt(d1 // g_dens)} {SCRATCH_TIMES} {_fmt(d2)} = {_fmt(lcd_val)}$",
                    operation="lcm"
                ))
            steps.append(ReasoningStep(
                content=f"{f1_str} = {_format_fraction(conv_n1, lcd_val)}, {f2_str} = {_format_fraction(conv_n2, lcd_val)}",
                operation="lcd_convert"
            ))
            res_num = conv_n1 + conv_n2 if op == "+" else conv_n1 - conv_n2
            raw_result_str = _format_fraction(res_num, lcd_val)
            steps.append(ReasoningStep(
                content=f"= ({_fmt(conv_n1)} {op_sym} {_fmt(conv_n2)})/{_fmt(lcd_val)} = {raw_result_str}",
                operation="add_sub_combine"
            ))
            simp_num, simp_den = simplify_fraction(res_num, lcd_val)
            g_result = gcd(abs(res_num), lcd_val)
            steps.append(ReasoningStep(
                content=f"$\\gcd({_fmt(abs(res_num))}, {_fmt(lcd_val)}) = {_fmt(g_result)}$",
                operation="gcd_result"
            ))
            if g_result > 1:
                steps.append(ReasoningStep(
                    content=f"= {_format_fraction(simp_num, simp_den)}",
                    operation="simplified"
                ))
            return Fraction(simp_num, simp_den)

        # ── Handle parentheses first ───────────────────────────────────────────
        if parens:
            start, end = parens
            if end < len(frac_objs) and start < len(ops):
                inner_fracs_tup = [(f.numerator, f.denominator) for f in frac_objs[start:end + 1]]
                inner_ops_list = ops[start:end]
                inner_expr = self._format_expr(inner_fracs_tup, inner_ops_list)
                steps.append(ReasoningStep(
                    content=f"({inner_expr})",
                    operation="parens_open"
                ))

                i_fracs = frac_objs[start:end + 1]
                i_ops = inner_ops_list[:]

                # Inner mul/div first
                while "*" in i_ops or "/" in i_ops:
                    for idx, iop in enumerate(i_ops):
                        if iop in ("*", "/"):
                            if iop == "*":
                                res_f = _emit_mul_steps(i_fracs[idx], i_fracs[idx + 1])
                            else:
                                res_f = _emit_div_steps(i_fracs[idx], i_fracs[idx + 1])
                            i_fracs = i_fracs[:idx] + [res_f] + i_fracs[idx + 2:]
                            i_ops = i_ops[:idx] + i_ops[idx + 1:]
                            break

                # Inner add/sub
                cur = i_fracs[0]
                for idx, iop in enumerate(i_ops):
                    cur = _emit_add_sub_steps(cur, iop, i_fracs[idx + 1])
                simp_num, simp_den = simplify_fraction(cur.numerator, cur.denominator)

                new_fracs = [(f.numerator, f.denominator) for f in frac_objs[:start]]
                new_fracs.append((simp_num, simp_den))
                new_fracs.extend([(f.numerator, f.denominator) for f in frac_objs[end + 1:]])
                fractions = new_fracs
                frac_objs = [Fraction(n, d) for n, d in fractions]
                ops = ops[:start] + ops[end:]

        # ── Multiplication/Division first ──────────────────────────────────────
        while "*" in ops or "/" in ops:
            for i, op in enumerate(ops):
                if op in ("*", "/"):
                    f1, f2 = frac_objs[i], frac_objs[i + 1]
                    if op == "*":
                        result = _emit_mul_steps(f1, f2)
                    else:
                        result = _emit_div_steps(f1, f2)
                    frac_objs = frac_objs[:i] + [result] + frac_objs[i + 2:]
                    ops = ops[:i] + ops[i + 1:]
                    break

        # ── Addition/Subtraction ───────────────────────────────────────────────
        if len(frac_objs) > 1:
            # Expose the full flattened add/sub expression once BEFORE folding left.
            # Without this, after mul/div resolves a sub-term the pairwise fold shows
            # only "= cur op next" and any trailing operands vanish from view for
            # several steps (the model must carry invisible state). Emitting the whole
            # remaining chain keeps every operand on-screen; the fold then visibly
            # consumes it left-to-right. Only needed when a droppable tail exists
            # (≥3 operands) and something upstream (mul/div/reduce) already changed
            # the expression from the setup line.
            if len(frac_objs) > 2:
                flat = self._format_expr(
                    [(f.numerator, f.denominator) for f in frac_objs], ops
                )
                steps.append(ReasoningStep(content=f"= {flat}", operation="add_sub_flatten"))
            cur = frac_objs[0]
            for i, op in enumerate(ops):
                cur = _emit_add_sub_steps(cur, op, frac_objs[i + 1])

        # ── Self-justifying-line dedup ──────────────────────────────────────────
        # When the expression carries two identical operands (e.g. 5/20 + 5/20, or
        # a sub-product 1/2 × 5/6 that recurs) or the left-fold revisits a
        # denominator (lcm collision), the per-operand reduction, the gcd/lcm fact
        # lines, the cross-cancel/flip lines, and the *full-form* multiply line all
        # come out byte-identical to a line already shown.
        #
        # Every eligible line here is SELF-JUSTIFYING: it embeds its own inputs
        # (`a/b → c/d`, `gcd(a,b)=g`, `lcm = a × b = c`, `a ÷ b = a × d/c`,
        # `a/b × c/d = (…)/(…) = e`). Byte-identical content therefore guarantees
        # the identical computation on identical inputs — dropping the later copy
        # loses no distinct reduction, it only removes a verbatim repeat of work
        # already shown. Bare result lines (`= X` from a cancelled multiply or a
        # simplify) are NEVER eligible: two different computations can legitimately
        # reach the same value, so those are left untouched.
        #
        # Answer is unaffected; step count only decreases (these stages already run
        # above max_steps, and min_steps is far below any deduped trace).
        _DEDUP_FACT_OPS = {
            "reduce_operand", "lcm", "gcd_denoms", "gcd_result",
            "cross_cancel", "div_flip",
        }

        def _is_dedupable(step: ReasoningStep) -> bool:
            if step.operation in _DEDUP_FACT_OPS:
                return True
            # Full-form multiply line ("a × b = (…)/(…) = c") embeds its inputs;
            # the bare cancelled form ("= c") does not, so exclude it.
            if step.operation == "mul_result" and not step.content.startswith("= "):
                return True
            return False

        seen_facts: set[str] = set()
        deduped: List[ReasoningStep] = []
        for s in steps:
            if _is_dedupable(s):
                if s.content in seen_facts:
                    continue
                seen_facts.add(s.content)
            deduped.append(s)

        return tuple(deduped)

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps."""
        return self._generate_pemdas_steps(
            problem_data["fractions"],
            problem_data["operators"],
            problem_data.get("parens"),
            problem_data["final_num"],
            problem_data["final_den"],
        )


@GeneratorRegistry.register("fraction_to_decimal", override=True)
class FractionToDecimalGenerator(ProblemGenerator):
    """
    Generator for Stage 3.14: Fraction to Decimal Conversion.

    Converts fractions to decimals with bar notation for repeating decimals.
    Examples:
        1/4 = 0.25 (terminating)
        1/3 = 0.3̄ (repeating single digit)
        5/12 = 0.416̄ (mixed terminating + repeating)
    """

    def __init__(self):
        """Initialize with Stage 3.14 configuration."""
        super().__init__()
        self._config = FRACTION_TO_DECIMAL_CONFIG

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

    def _get_terminating_denom(
        self,
        denom_min: int,
        denom_max: int,
        rng: random.Random,
    ) -> int:
        """Get a denominator that produces a terminating decimal."""
        # Denominators with only 2 and 5 as prime factors produce terminating decimals
        candidates = []
        for d in range(denom_min, denom_max + 1):
            if _is_terminating_decimal(d):
                candidates.append(d)

        if candidates:
            return rng.choice(candidates)
        # Fallback
        return rng.choice([2, 4, 5, 8, 10, 16, 20, 25, 32, 40, 50])

    def _get_repeating_denom(
        self,
        denom_min: int,
        denom_max: int,
        rng: random.Random,
    ) -> int:
        """Get a denominator that produces a repeating decimal."""
        candidates = []
        for d in range(max(denom_min, 3), denom_max + 1):
            if not _is_terminating_decimal(d):
                candidates.append(d)

        if candidates:
            return rng.choice(candidates)
        # Fallback
        return rng.choice([3, 6, 7, 9, 11, 12, 13, 14, 15])

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        operand_shape: Optional[OperandShape] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a fraction to decimal conversion problem."""
        rng = _rng if _rng is not None else random.Random()

        # Get difficulty parameters
        params = self._config.get_params_for_difficulty(difficulty)
        denom_min = params.get("denom_min", 2)
        denom_max = params.get("denom_max", 100)
        decimal_type = params.get("decimal_type", "mixed")

        # Select denominator based on decimal type
        if decimal_type == "terminating":
            denom = self._get_terminating_denom(denom_min, denom_max, rng)
        elif decimal_type == "repeating":
            denom = self._get_repeating_denom(denom_min, denom_max, rng)
        else:  # mixed or any
            if rng.random() < 0.5:
                denom = self._get_terminating_denom(denom_min, denom_max, rng)
            else:
                denom = self._get_repeating_denom(denom_min, denom_max, rng)

        # Generate numerator (proper fraction for cleaner output)
        num = rng.randint(1, denom - 1) if denom > 1 else 1

        # Simplify the fraction first
        simp_num, simp_denom = simplify_fraction(num, denom)

        # Convert to decimal with bar notation
        decimal_result = _fraction_to_decimal_with_bar(simp_num, simp_denom)

        # Generate reasoning steps (following spec)
        frac_str = _format_fraction(simp_num, simp_denom)
        steps = (
            ReasoningStep(content=f"{frac_str} {SCRATCH_ARROW} decimal", operation="setup"),
            ReasoningStep(content=f"{simp_num} {SCRATCH_DIV} {simp_denom} = {decimal_result}", operation="divide"),
        )

        # Format question
        question = f"{{{{CONVERT_QUERY}}}} ${spin_frac(simp_num, simp_denom, rng)}$ to decimal?"

        return Problem(
            question_template=question,
            steps=steps,
            answer=decimal_result,
            stage=self.stage,  # Use generator's stage property
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"CONVERT_QUERY": "CONVERT_QUERY"},
            numeric_answer=simp_num / simp_denom if simp_denom != 0 else None,
            symbolic_answer=f"{simp_num}/{simp_denom}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps."""
        num = problem_data["num"]
        denom = problem_data["denom"]
        decimal_result = problem_data.get("decimal_result")

        if decimal_result is None:
            decimal_result = _fraction_to_decimal_with_bar(num, denom)

        frac_str = _format_fraction(num, denom)
        return (
            ReasoningStep(content=f"{frac_str} {SCRATCH_ARROW} decimal", operation="setup"),
            ReasoningStep(content=f"{num} {SCRATCH_DIV} {denom} = {decimal_result}", operation="divide"),
        )


@GeneratorRegistry.register("fraction_multistep_2op_addsub", override=True)
class FractionMultiStep2OpAddSubGenerator(FractionMultiStepGenerator):
    """Generator for Stage 3.13.1: 2-op add/sub only (LCD chaining, no PEMDAS ordering)."""

    def __init__(self):
        """Initialize with Stage 3.13.1 configuration."""
        super().__init__()
        self._config = FRACTION_MULTISTEP_2OP_ADDSUB_CONFIG


@GeneratorRegistry.register("fraction_multistep_2op_mixed", override=True)
class FractionMultiStep2OpMixedGenerator(FractionMultiStepGenerator):
    """Generator for Stage 3.13.2: 2-op mixed (PEMDAS ordering introduced)."""

    def __init__(self):
        """Initialize with Stage 3.13.2 configuration."""
        super().__init__()
        self._config = FRACTION_MULTISTEP_2OP_MIXED_CONFIG


@GeneratorRegistry.register("fraction_multistep_3op", override=True)
class FractionMultiStep3OpGenerator(FractionMultiStepGenerator):
    """Generator for Stage 3.13.3: 3-op all operations."""

    def __init__(self):
        """Initialize with Stage 3.13.3 configuration."""
        super().__init__()
        self._config = FRACTION_MULTISTEP_3OP_CONFIG


@GeneratorRegistry.register("fraction_multistep_parens", override=True)
class FractionMultiStepParensGenerator(FractionMultiStepGenerator):
    """Generator for Stage 3.13.4: 3-4 ops with parentheses."""

    def __init__(self):
        """Initialize with Stage 3.13.4 configuration."""
        super().__init__()
        self._config = FRACTION_MULTISTEP_PARENS_CONFIG


__all__ = [
    # Base classes
    "ScaledDenomAddSubGenerator",
    "ScaledDenomMulDivGenerator",
    # Registered generators
    "FractionSmall2DigitDenomAddSubGenerator",  # 3.7.2
    "Fraction2DigitDenomAddSubGenerator",     # 3.8
    "Fraction2DigitDenomMulDivGenerator",     # 3.9
    "Fraction3DigitDenomAddSubGenerator",     # 3.10
    "Fraction3DigitDenomMulDivGenerator",     # 3.11
    "FractionMixedDenomMulDivGenerator",      # 3.11.1 (bridge)
    "Fraction3DigitDenomMulDiv1dNumGenerator",  # 3.11.2
    "Fraction3DigitDenomMulDiv2dNumGenerator",  # 3.11.3
    "Fraction3DigitDenomMulDiv3dNumGenerator",  # 3.11.4
    "FractionComparisonGenerator",            # 3.12
    "FractionMultiStepGenerator",             # 3.13
    "FractionMultiStep2OpAddSubGenerator",    # 3.13.1
    "FractionMultiStep2OpMixedGenerator",     # 3.13.2
    "FractionMultiStep3OpGenerator",          # 3.13.3
    "FractionMultiStepParensGenerator",       # 3.13.4
    "FractionToDecimalGenerator",             # 3.14
    # Helper functions
    "lcm",
    "simplify_fraction",
]
