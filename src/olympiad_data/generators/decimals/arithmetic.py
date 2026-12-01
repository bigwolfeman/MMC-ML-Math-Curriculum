"""
Decimal arithmetic generators for stages 4.4.x through 4.7.x.

Core pattern (integer-reduction):
    1. Align decimal places (pad shorter operand with zeros).
    2. Convert to integers (remove decimal point).
    3. Compute using integer arithmetic (reuse stage-2 carry/borrow/place-value patterns).
    4. Place decimal point back using dp:N notation.

Scratchpad rules (see generators/CLAUDE.md):
    - ZERO natural language. Pure symbols only.
    - No magic jumps. Every transformation is visible.
    - Use SCRATCH_* constants for scratchpad symbols.
    - Use spin_* functions for question template symbols.
    - Strip trailing zeros from decimal results (9.6910 → 9.691).
"""

from __future__ import annotations

import random
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.digit_format import format_answer
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_ARROW,
    spin_plus,
    spin_minus,
    spin_times,
    spin_div,
)
from olympiad_data.generators.reasoning.arithmetic import (
    _compute_carry_pattern,
    _compute_borrow_pattern,
    PlaceValueMultiplicationStrategy,
    LongDivisionStrategy,
)

__all__ = [
    # Strategies
    "DecimalCarryStrategy",
    "DecimalBorrowStrategy",
    "DecimalPlaceValueMulStrategy",
    "DecimalShiftDivStrategy",
    # Generator bases
    "DecimalAdditionGenerator",
    "DecimalSubtractionGenerator",
    "DecimalMultiplicationGenerator",
    "DecimalDivisionGenerator",
]


# =============================================================================
# Decimal formatting helpers
# =============================================================================


def _strip_trailing_zeros(s: str) -> str:
    """Strip trailing zeros from a decimal string, removing '.' if needed."""
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def _format_decimal_answer(value_str: str) -> str:
    """Format a decimal answer string: strip trailing zeros, add commas to int part."""
    stripped = _strip_trailing_zeros(value_str)
    clean = stripped.replace(",", "")
    if "." in clean:
        int_part, frac_part = clean.split(".")
        int_fmt = f"{int(int_part):,}" if int_part else "0"
        return f"{int_fmt}.{frac_part}"
    else:
        return f"{int(clean):,}"


def _generate_decimal_operand(
    int_digits: int,
    dp: int,
    rng: random.Random,
) -> Tuple[int, str]:
    """Generate a decimal number as (scaled_integer, decimal_string).

    Args:
        int_digits: Number of integer-part digits.
        dp: Decimal places (0 = pure integer).
        rng: Random number generator.

    Returns:
        (scaled_int, decimal_str) e.g. for 34.56: (3456, "34.56")
    """
    if int_digits == 1:
        int_part = rng.randint(1, 9)
    else:
        int_part = rng.randint(10 ** (int_digits - 1), 10 ** int_digits - 1)

    if dp == 0:
        return int_part, f"{int_part:,}"

    # Ensure last decimal digit != 0 to avoid trivial trailing zeros
    dec_part = rng.randint(10 ** (dp - 1), 10 ** dp - 1)
    # Force last digit non-zero
    if dec_part % 10 == 0:
        dec_part += rng.randint(1, 9)
        if dec_part >= 10 ** dp:
            dec_part -= 10  # subtract 10 to stay in range

    scaled = int_part * (10 ** dp) + dec_part
    dec_str = f"{int_part:,}.{str(dec_part).zfill(dp)}"
    return scaled, dec_str


def _resolve_dp(params: Dict[str, Any], key: str, rng: random.Random) -> int:
    """Resolve a dp value from params dict, handling fixed or ranged specs."""
    if key in params:
        return int(params[key])
    min_key = f"{key}_min"
    max_key = f"{key}_max"
    if min_key in params and max_key in params:
        return rng.randint(int(params[min_key]), int(params[max_key]))
    # Default to 1
    return 1


def _place_decimal(scaled_int: int, dp: int) -> str:
    """Convert a scaled integer back to decimal string with commas.

    E.g. scaled_int=4335, dp=2 → "43.35"
         scaled_int=16156, dp=3 → "16.156"
         scaled_int=1234567, dp=2 → "12,345.67"
    """
    s = str(abs(scaled_int)).zfill(dp + 1)
    int_part = s[:-dp] if dp < len(s) else "0"
    frac_part = s[-dp:]
    sign = "-" if scaled_int < 0 else ""
    int_fmt = f"{int(int_part):,}"
    return f"{sign}{int_fmt}.{frac_part}"


def _fmt_int(n: int) -> str:
    """Format an integer with commas. Used everywhere in scratchpads."""
    return f"{n:,}"


# =============================================================================
# Decimal Reasoning Strategies
# =============================================================================


class DecimalCarryStrategy:
    """Addition scratchpad with integer-reduction and carry pattern.

    Same-dp case (e.g., 34.56 + 8.79):
        <|1|> 3456 + 879
        <|2|> C:0|1|1|0
        <|3|> = 4335
        <|4|> dp:2 → 43.35

    Mixed-dp case (e.g., 3.456 + 12.7):
        <|1|> 3.456 + 12.700
        <|2|> 3456 + 12700
        <|3|> C:0|0|0|0|0
        <|4|> = 16156
        <|5|> dp:3 → 16.156
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        a_int: int = problem_data["a_int"]
        b_int: int = problem_data["b_int"]
        dp_a: int = problem_data["dp_a"]
        dp_b: int = problem_data["dp_b"]
        a_str: str = problem_data["a_str"]
        b_str: str = problem_data["b_str"]

        dp_result = max(dp_a, dp_b)
        same_dp = dp_a == dp_b

        # Scale both to the same dp
        if dp_a > dp_b:
            b_scale = 10 ** (dp_a - dp_b)
            b_int_aligned = b_int * b_scale
            a_int_aligned = a_int
            b_str_padded = b_str + "0" * (dp_a - dp_b)
            a_str_padded = a_str
        elif dp_b > dp_a:
            a_scale = 10 ** (dp_b - dp_a)
            a_int_aligned = a_int * a_scale
            b_int_aligned = b_int
            a_str_padded = a_str + "0" * (dp_b - dp_a)
            b_str_padded = b_str
        else:
            a_int_aligned = a_int
            b_int_aligned = b_int
            a_str_padded = a_str
            b_str_padded = b_str

        result_int = a_int_aligned + b_int_aligned
        result_dec = _place_decimal(result_int, dp_result)
        result_stripped = _strip_trailing_zeros(result_dec)

        carry = _compute_carry_pattern(a_int_aligned, b_int_aligned)

        a_int_fmt = format_answer(a_int_aligned)
        b_int_fmt = format_answer(b_int_aligned)
        result_int_fmt = format_answer(result_int)

        if same_dp:
            # Compact 4-step form
            return (
                ReasoningStep(content=f"${a_int_fmt} + {b_int_fmt}$", operation="setup"),
                ReasoningStep(content=carry, operation="carry"),
                ReasoningStep(content=f"$= {result_int_fmt}$", operation="compute"),
                ReasoningStep(content=f"$dp:{dp_result} {SCRATCH_ARROW} {result_stripped}$", operation="place_decimal"),
            )
        else:
            # Mixed-dp: show alignment step first
            return (
                ReasoningStep(content=f"${a_str_padded} + {b_str_padded}$", operation="align"),
                ReasoningStep(content=f"${a_int_fmt} + {b_int_fmt}$", operation="setup"),
                ReasoningStep(content=carry, operation="carry"),
                ReasoningStep(content=f"$= {result_int_fmt}$", operation="compute"),
                ReasoningStep(content=f"$dp:{dp_result} {SCRATCH_ARROW} {result_stripped}$", operation="place_decimal"),
            )


class DecimalBorrowStrategy:
    """Subtraction scratchpad with integer-reduction and borrow pattern.

    Same-dp case (e.g., 45.23 - 18.67):
        <|1|> 4523 − 1867
        <|2|> B:0|1|1|0
        <|3|> = 2656
        <|4|> dp:2 → 26.56

    Mixed-dp case adds alignment step.
    Ensures a >= b before computing (generator guarantees this).
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        a_int: int = problem_data["a_int"]
        b_int: int = problem_data["b_int"]
        dp_a: int = problem_data["dp_a"]
        dp_b: int = problem_data["dp_b"]
        a_str: str = problem_data["a_str"]
        b_str: str = problem_data["b_str"]

        dp_result = max(dp_a, dp_b)
        same_dp = dp_a == dp_b

        # Scale both to the same dp
        if dp_a > dp_b:
            b_scale = 10 ** (dp_a - dp_b)
            b_int_aligned = b_int * b_scale
            a_int_aligned = a_int
            b_str_padded = b_str + "0" * (dp_a - dp_b)
            a_str_padded = a_str
        elif dp_b > dp_a:
            a_scale = 10 ** (dp_b - dp_a)
            a_int_aligned = a_int * a_scale
            b_int_aligned = b_int
            a_str_padded = a_str + "0" * (dp_b - dp_a)
            b_str_padded = b_str
        else:
            a_int_aligned = a_int
            b_int_aligned = b_int
            a_str_padded = a_str
            b_str_padded = b_str

        result_int = a_int_aligned - b_int_aligned
        result_dec = _place_decimal(result_int, dp_result)
        result_stripped = _strip_trailing_zeros(result_dec)

        borrow = _compute_borrow_pattern(a_int_aligned, b_int_aligned)

        a_int_fmt = format_answer(a_int_aligned)
        b_int_fmt = format_answer(b_int_aligned)
        result_int_fmt = format_answer(result_int)

        if same_dp:
            return (
                ReasoningStep(content=f"${a_int_fmt} {SCRATCH_MINUS} {b_int_fmt}$", operation="setup"),
                ReasoningStep(content=borrow, operation="borrow"),
                ReasoningStep(content=f"$= {result_int_fmt}$", operation="compute"),
                ReasoningStep(content=f"$dp:{dp_result} {SCRATCH_ARROW} {result_stripped}$", operation="place_decimal"),
            )
        else:
            return (
                ReasoningStep(content=f"${a_str_padded} {SCRATCH_MINUS} {b_str_padded}$", operation="align"),
                ReasoningStep(content=f"${a_int_fmt} {SCRATCH_MINUS} {b_int_fmt}$", operation="setup"),
                ReasoningStep(content=borrow, operation="borrow"),
                ReasoningStep(content=f"$= {result_int_fmt}$", operation="compute"),
                ReasoningStep(content=f"$dp:{dp_result} {SCRATCH_ARROW} {result_stripped}$", operation="place_decimal"),
            )


class DecimalPlaceValueMulStrategy:
    """Multiplication scratchpad: convert to integers, multiply with place-value
    decomposition (reusing the integer PlaceValueMultiplicationStrategy),
    then count and place the decimal point.

    Pattern (e.g., 3.4 × 2.7, both 1dp):
        <|1|> 34 × 27
        ... (place-value integer steps) ...
        <|N|> = 918
        <|N+1|> dp:1+1=2 → 9.18

    The dp-counting line is the only decimal-specific addition.
    """

    def __init__(self):
        self._int_strategy = PlaceValueMultiplicationStrategy()

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        a_int: int = problem_data["a_int"]
        b_int: int = problem_data["b_int"]
        dp_a: int = problem_data["dp_a"]
        dp_b: int = problem_data["dp_b"]
        compact: bool = problem_data.get("compact", False)

        result_int = a_int * b_int
        dp_result = dp_a + dp_b

        result_dec = _place_decimal(result_int, dp_result) if dp_result > 0 else str(result_int)
        result_stripped = _strip_trailing_zeros(result_dec)

        dp_step = ReasoningStep(
            content=f"$dp:{dp_a}+{dp_b}={dp_result} {SCRATCH_ARROW} {result_stripped}$",
            operation="place_decimal",
        )

        if compact:
            return self._compact_partial_products(a_int, b_int, result_int, dp_step)

        int_steps = self._int_strategy.generate_steps({
            "a": a_int,
            "b": b_int,
            "result": result_int,
        })

        return int_steps + (dp_step,)

    def _compact_partial_products(
        self, a_int: int, b_int: int, result_int: int, dp_step: ReasoningStep,
    ) -> Tuple[ReasoningStep, ...]:
        """Compact multiplication: decompose the SMALLER operand into place values,
        compute partial products, sum with carry. 4-6 steps total instead of
        the full PlaceValue decomposition (which can hit 15+ steps and OOM).
        """
        # Always decompose the operand with fewer place-value components
        if len(str(abs(b_int))) <= len(str(abs(a_int))):
            base, decomp = a_int, b_int
        else:
            base, decomp = b_int, a_int

        # Extract non-zero place values from decomp
        place_vals = []
        temp, place = abs(decomp), 1
        while temp > 0:
            digit = temp % 10
            if digit > 0:
                place_vals.append(digit * place)
            temp //= 10
            place *= 10

        # If decomp is single-digit or single place value, just show one multiply
        if len(place_vals) <= 1:
            return (
                ReasoningStep(
                    content=f"${base:,} {SCRATCH_TIMES} {abs(decomp):,} = {result_int:,}$",
                    operation="int_mul",
                ),
                dp_step,
            )

        place_vals_desc = sorted(place_vals, reverse=True)
        steps: list[ReasoningStep] = []

        # Step 1: show the integer multiplication setup
        steps.append(ReasoningStep(
            content=f"${base:,} {SCRATCH_TIMES} {abs(decomp):,}$",
            operation="setup",
        ))

        # Steps 2..N: partial products (largest place first)
        partials = []
        for pv in place_vals_desc:
            partial = base * pv
            partials.append(partial)
            steps.append(ReasoningStep(
                content=f"${base:,} {SCRATCH_TIMES} {pv:,} = {partial:,}$",
                operation="partial",
            ))

        # Tally → carry → result (carry guides the computation)
        tally = " + ".join(f"{p:,}" for p in partials)
        steps.append(ReasoningStep(content=f"${tally}$", operation="tally"))

        if len(partials) == 2:
            carry = _compute_carry_pattern(partials[0], partials[1])
        else:
            from olympiad_data.generators.reasoning.arithmetic import _compute_carry_pattern_multi
            carry = _compute_carry_pattern_multi(partials)
        steps.append(ReasoningStep(content=carry, operation="carry"))

        steps.append(ReasoningStep(content=f"$= {result_int:,}$", operation="compute"))

        # dp placement
        steps.append(dp_step)

        return tuple(steps)


class DecimalShiftDivStrategy:
    """Division scratchpad: shift divisor to integer, perform integer division, place decimal.

    The generator passes pre-computed clean values. The strategy just formats them.

    problem_data keys:
        a_int:          scaled dividend integer (a_dec * 10^dp_a)
        b_int:          scaled divisor integer (b_dec * 10^dp_b)
        dp_a:           decimal places of dividend
        dp_b:           decimal places of divisor (0 = integer divisor)
        a_str:          display string for dividend (e.g. "7.56")
        b_str:          display string for divisor (e.g. "1.8")
        shifted_a_int:  dividend integer after shifting by 10^dp_b (= a_int * 10^max(dp_b-dp_a,0))
        shifted_b_int:  divisor integer after shifting (= b_int, always integer)
        remaining_dp:   decimal places left in shifted_a (= max(dp_a - dp_b, 0))
        quotient_int:   integer quotient of shifted_a_int / shifted_b_int
        result_dp:      decimal places in the final result (= remaining_dp - dp_q, non-negative)
        result_str:     final result as stripped decimal string

    Dec ÷ integer (dp_b=0): 3-step
        <|1|> 756 ÷ 4
        <|2|> = 189
        <|3|> dp:2 → 1.89

    Dec ÷ Dec (dp_b>0, remaining_dp=0): 3-step (a already integer after shift)
        <|1|> ×10 → 756 ÷ 18
        <|2|> = 42
        <|3|> dp:1 → 4.2   (only if result_dp > 0)

    Dec ÷ Dec (dp_b>0, remaining_dp>0): 4-step (a still decimal after shift)
        <|1|> ×10 → 75.6 ÷ 18
        <|2|> 756 ÷ 18
        <|3|> = 42
        <|4|> dp:1 → 4.2
    """

    def _div_steps(self, dividend: int, divisor: int, quotient: int) -> list:
        """Produce long division intermediate steps for all quotients."""
        strategy = LongDivisionStrategy()
        full = strategy.generate_steps({
            "dividend": dividend,
            "divisor": divisor,
            "quotient": quotient,
        })
        # Skip the first step (setup) since the caller already shows it
        return list(full[1:])

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        dp_b: int = problem_data["dp_b"]
        shifted_a_int: int = problem_data["shifted_a_int"]
        shifted_b_int: int = problem_data["shifted_b_int"]
        remaining_dp: int = problem_data["remaining_dp"]
        quotient_int: int = problem_data["quotient_int"]
        result_dp: int = problem_data["result_dp"]
        result_str: str = problem_data["result_str"]

        steps: list = []

        sa_fmt = format_answer(shifted_a_int)
        sb_fmt = format_answer(shifted_b_int)

        if dp_b == 0:
            steps.append(ReasoningStep(
                content=f"${sa_fmt} {SCRATCH_DIV} {sb_fmt}$",
                operation="setup",
            ))
            steps.extend(self._div_steps(shifted_a_int, shifted_b_int, quotient_int))
            if result_dp > 0:
                steps.append(ReasoningStep(
                    content=f"$dp:{result_dp} {SCRATCH_ARROW} {result_str}$",
                    operation="place_decimal",
                ))
        elif remaining_dp == 0:
            shift_str = f"{10**dp_b:,}"
            steps.append(ReasoningStep(
                content=f"${SCRATCH_TIMES}{shift_str} {SCRATCH_ARROW} {sa_fmt} {SCRATCH_DIV} {sb_fmt}$",
                operation="shift",
            ))
            steps.extend(self._div_steps(shifted_a_int, shifted_b_int, quotient_int))
            if result_dp > 0:
                steps.append(ReasoningStep(
                    content=f"$dp:{result_dp} {SCRATCH_ARROW} {result_str}$",
                    operation="place_decimal",
                ))
        else:
            shift_str = f"{10**dp_b:,}"
            shifted_a_dec = _place_decimal(shifted_a_int, remaining_dp)
            steps.append(ReasoningStep(
                content=f"${SCRATCH_TIMES}{shift_str} {SCRATCH_ARROW} {shifted_a_dec} {SCRATCH_DIV} {sb_fmt}$",
                operation="shift",
            ))
            steps.append(ReasoningStep(
                content=f"${sa_fmt} {SCRATCH_DIV} {sb_fmt}$",
                operation="setup",
            ))
            steps.extend(self._div_steps(shifted_a_int, shifted_b_int, quotient_int))
            if result_dp > 0:
                steps.append(ReasoningStep(
                    content=f"$dp:{result_dp} {SCRATCH_ARROW} {result_str}$",
                    operation="place_decimal",
                ))

        return tuple(steps)


# =============================================================================
# Base generator class for decimal binary operations
# =============================================================================


class DecimalBinaryOpGenerator(ProblemGenerator):
    """Abstract base for decimal arithmetic generators.

    Subclasses implement _generate_problem_data() which returns a dict with:
        - a_int, b_int: scaled integer forms
        - dp_a, dp_b: decimal places
        - a_str, b_str: display strings
        - result_str: formatted result string (for answer)
        - numeric_answer: float result
        Plus any extra keys the strategy needs.
    """

    def __init__(self, config: "StageConfig", strategy: Any):
        super().__init__()
        self._config = config
        self._strategy = strategy

    @property
    def stage(self) -> str:
        return self._config.stage_id

    @property
    def domain(self) -> Domain:
        return self._config.domain

    @property
    def problem_types(self) -> List[str]:
        return [self._config.problem_type]

    def _get_next_shape_and_params(self, rng: random.Random):
        """Sample a shape variant and difficulty params."""
        variants = self._config.get_shape_variants()
        weights = self._config.shape_matrix.get_shape_weights()
        if weights is not None:
            idx = rng.choices(range(len(variants)), weights=weights, k=1)[0]
        else:
            idx = rng.randint(0, len(variants) - 1)
        shape, is_commuted = variants[idx]
        params = self._config.get_params_for_difficulty(0.5)  # default
        return shape, is_commuted, params

    def _get_params_for_difficulty(self, difficulty: float) -> Dict[str, Any]:
        return self._config.get_params_for_difficulty(difficulty)

    def _generate_problem_data(
        self,
        shape: Any,
        is_commuted: bool,
        params: Dict[str, Any],
        rng: random.Random,
    ) -> Dict[str, Any]:
        raise NotImplementedError

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        variants = self._config.get_shape_variants()
        weights = self._config.shape_matrix.get_shape_weights()
        if weights is not None:
            idx = rng.choices(range(len(variants)), weights=weights, k=1)[0]
        else:
            idx = rng.randint(0, len(variants) - 1)
        shape, is_commuted = variants[idx]
        params = self._config.get_params_for_difficulty(difficulty)

        data = self._generate_problem_data(shape, is_commuted, params, rng)
        steps = self._strategy.generate_steps(data)

        return Problem(
            question_template=data["question_template"],
            steps=steps,
            answer=data["result_str"],
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=data["numeric_answer"],
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]):
        return self._strategy.generate_steps(problem_data)

    def validate(self, problem: Problem) -> bool:
        return problem.numeric_answer is not None


# =============================================================================
# Addition Generator
# =============================================================================


class DecimalAdditionGenerator(DecimalBinaryOpGenerator):
    """Decimal addition using integer-reduction with carry pattern."""

    def __init__(self, config: "StageConfig"):
        super().__init__(config, DecimalCarryStrategy())

    def _generate_problem_data(self, shape, is_commuted, params, rng) -> Dict[str, Any]:
        dp_a = _resolve_dp(params, "dp_a", rng)
        dp_b = _resolve_dp(params, "dp_b", rng)

        a_int, a_str = _generate_decimal_operand(shape.a_digits, dp_a, rng)
        b_int, b_str = _generate_decimal_operand(shape.b_digits, dp_b, rng)

        if is_commuted:
            a_int, a_str, dp_a, b_int, b_str, dp_b = b_int, b_str, dp_b, a_int, a_str, dp_a

        # Compute result
        dp_result = max(dp_a, dp_b)
        a_aligned = a_int * (10 ** (dp_b - dp_a)) if dp_b > dp_a else a_int
        b_aligned = b_int * (10 ** (dp_a - dp_b)) if dp_a > dp_b else b_int
        result_scaled = a_aligned + b_aligned
        result_dec = _place_decimal(result_scaled, dp_result)
        result_stripped = _strip_trailing_zeros(result_dec)
        result_formatted = _format_decimal_answer(result_dec)

        symbol = spin_plus(rng)
        question_template = f"{{{{COMPUTE_QUERY}}}} ${a_str} {symbol} {b_str}$?"

        return {
            "a_int": a_int,
            "b_int": b_int,
            "dp_a": dp_a,
            "dp_b": dp_b,
            "a_str": a_str,
            "b_str": b_str,
            "result_str": result_stripped,
            "numeric_answer": float(result_stripped.replace(",", "")),
            "question_template": question_template,
        }


# =============================================================================
# Subtraction Generator
# =============================================================================


class DecimalSubtractionGenerator(DecimalBinaryOpGenerator):
    """Decimal subtraction using integer-reduction with borrow pattern.

    Ensures a >= b so result is non-negative.
    """

    def __init__(self, config: "StageConfig"):
        super().__init__(config, DecimalBorrowStrategy())

    def _generate_problem_data(self, shape, is_commuted, params, rng) -> Dict[str, Any]:
        dp_a = _resolve_dp(params, "dp_a", rng)
        dp_b = _resolve_dp(params, "dp_b", rng)

        # Generate operands and ensure a >= b (scaled, accounting for different dp)
        max_attempts = 20
        for _ in range(max_attempts):
            a_int, a_str = _generate_decimal_operand(shape.a_digits, dp_a, rng)
            b_int, b_str = _generate_decimal_operand(shape.b_digits, dp_b, rng)

            # Compare on common scale
            dp_result = max(dp_a, dp_b)
            a_aligned = a_int * (10 ** (dp_b - dp_a)) if dp_b > dp_a else a_int
            b_aligned = b_int * (10 ** (dp_a - dp_b)) if dp_a > dp_b else b_int

            if a_aligned >= b_aligned and (a_aligned - b_aligned) > 0:
                break
        else:
            # Fallback: swap to guarantee a > b
            if a_aligned < b_aligned:
                a_int, a_str, dp_a, b_int, b_str, dp_b = b_int, b_str, dp_b, a_int, a_str, dp_a
                a_aligned, b_aligned = b_aligned, a_aligned

        result_scaled = a_aligned - b_aligned
        result_dec = _place_decimal(result_scaled, dp_result)
        result_stripped = _strip_trailing_zeros(result_dec)

        symbol = spin_minus(rng)
        question_template = f"{{{{COMPUTE_QUERY}}}} ${a_str} {symbol} {b_str}$?"

        return {
            "a_int": a_int,
            "b_int": b_int,
            "dp_a": dp_a,
            "dp_b": dp_b,
            "a_str": a_str,
            "b_str": b_str,
            "result_str": result_stripped,
            "numeric_answer": float(result_stripped.replace(",", "")),
            "question_template": question_template,
        }


# =============================================================================
# Multiplication Generator
# =============================================================================


class DecimalMultiplicationGenerator(DecimalBinaryOpGenerator):
    """Decimal multiplication using integer-reduction with place-value decomposition."""

    def __init__(self, config: "StageConfig"):
        super().__init__(config, DecimalPlaceValueMulStrategy())

    def _generate_problem_data(self, shape, is_commuted, params, rng) -> Dict[str, Any]:
        dp_a = _resolve_dp(params, "dp_a", rng)
        dp_b = _resolve_dp(params, "dp_b", rng)

        a_int, a_str = _generate_decimal_operand(shape.a_digits, dp_a, rng)
        b_int, b_str = _generate_decimal_operand(shape.b_digits, dp_b, rng)

        if is_commuted:
            a_int, a_str, dp_a, b_int, b_str, dp_b = b_int, b_str, dp_b, a_int, a_str, dp_a

        result_int = a_int * b_int
        dp_result = dp_a + dp_b
        result_dec = _place_decimal(result_int, dp_result) if dp_result > 0 else str(result_int)
        result_stripped = _strip_trailing_zeros(result_dec)

        symbol = spin_times(rng)
        question_template = f"{{{{COMPUTE_QUERY}}}} ${a_str} {symbol} {b_str}$?"

        compact = self._config.stage_id in ("4.6.3", "4.7.3", "4.8.2")

        return {
            "a_int": a_int,
            "b_int": b_int,
            "dp_a": dp_a,
            "dp_b": dp_b,
            "a_str": a_str,
            "b_str": b_str,
            "result_str": result_stripped,
            "numeric_answer": float(result_stripped.replace(",", "")),
            "question_template": question_template,
            "compact": compact,
        }


# =============================================================================
# Division Generator
# =============================================================================


class DecimalDivisionGenerator(DecimalBinaryOpGenerator):
    """Decimal division using the shift-to-integer technique.

    Generates dividend = divisor × quotient to guarantee terminating results.
    Quotient has 0-2 decimal places.
    """

    def __init__(self, config: "StageConfig"):
        super().__init__(config, DecimalShiftDivStrategy())

    def _generate_problem_data(self, shape, is_commuted, params, rng) -> Dict[str, Any]:
        """Generate a decimal division problem a ÷ b with a clean terminating result.

        Strategy: generate b and a clean quotient q, then compute a = b * q.
        This guarantees the result is exact and terminating.

        Math:
            a_dec = b_dec * q_dec
            a_int = a_dec * 10^dp_a = b_int * q_int * 10^(dp_a - dp_b - dp_q)

        After shifting both sides by 10^dp_b (to make divisor integer):
            shifted_a = a_dec * 10^dp_b  (has remaining_dp = dp_a - dp_b decimal places)
            shifted_b = b_dec * 10^dp_b = b_int  (integer)
            quotient of shifted_a / shifted_b = q_dec (has dp_q decimal places)

        For integer division: shifted_a * 10^dp_q / shifted_b = q_int (integer)
        So: shifted_a_int = a_int * 10^max(dp_b-dp_a,0) (scaled integer form of shifted_a)
        """
        dp_b = _resolve_dp(params, "dp_b", rng)
        dp_a = _resolve_dp(params, "dp_a", rng)

        # For the shift strategy, ensure dp_a >= dp_b so shifted_a stays >= integer part
        if dp_a < dp_b:
            dp_a, dp_b = dp_b, dp_a

        # Two strategies based on whether divisor is integer or decimal:
        remaining_dp = dp_a - dp_b  # decimal places after shift

        if dp_b == 0:
            # Dec ÷ integer: generate a with non-zero fractional part, find b that divides a_int
            # Scratchpad: a_int ÷ b_int = quotient_int, dp:dp_a → result
            found = False
            for _ in range(60):
                a_int, a_str = _generate_decimal_operand(shape.a_digits, dp_a, rng)
                # a_int fractional part is non-zero by _generate_decimal_operand contract
                # Generate a small divisor (from the b shape)
                b_int, b_str = _generate_decimal_operand(shape.b_digits, 0, rng)
                if b_int == 0:
                    continue
                if a_int % b_int == 0:
                    found = True
                    break

            if not found:
                # Force: pick b that divides a_int
                a_int, a_str = _generate_decimal_operand(shape.a_digits, dp_a, rng)
                # Find any single-digit divisor of a_int
                for d in [2, 3, 4, 5, 7, 1]:
                    if a_int % d == 0:
                        b_int = d
                        b_str = str(d)
                        break
                else:
                    a_int += 1  # nudge a_int
                    b_int = 1
                    b_str = "1"

            quotient_int = a_int // b_int  # exact integer
            result_dp = dp_a
            if result_dp > 0:
                result_dec = _place_decimal(quotient_int, result_dp)
                result_str = _strip_trailing_zeros(result_dec)
            else:
                result_str = format_answer(quotient_int)

            shifted_a_int = a_int
            shifted_b_int = b_int

        else:
            # Dec ÷ Dec: shift divisor to integer, check exact division
            # After shift: shifted_a = a_dec * 10^dp_b (has remaining_dp decimal places)
            # shifted_a_int = a_int (the integer form of shifted_a with remaining_dp dp)
            # shifted_b_int = b_int (true integer after shift)
            # For exact integer division: a_int % b_int == 0
            # quotient_int = a_int // b_int
            # result_dp = remaining_dp
            found = False
            for _ in range(60):
                b_int, b_str = _generate_decimal_operand(shape.b_digits, dp_b, rng)
                a_int, a_str_raw = _generate_decimal_operand(shape.a_digits, dp_a, rng)
                # Check divisibility: a_int must be divisible by b_int
                if b_int != 0 and a_int % b_int == 0:
                    # Ensure a_dec >= b_dec (reasonable: dividend >= divisor for meaningful result)
                    # a_dec / 10^dp_a >= b_dec / 10^dp_b
                    # a_int / 10^dp_a >= b_int / 10^dp_b
                    # a_int * 10^dp_b >= b_int * 10^dp_a
                    if a_int * (10 ** dp_b) >= b_int * (10 ** dp_a):
                        a_str = a_str_raw
                        found = True
                        break

            if not found:
                # Fallback: generate b, compute a = b * small_q * 10^remaining_dp
                b_int, b_str = _generate_decimal_operand(shape.b_digits, dp_b, rng)
                q_small = rng.randint(2, 9)
                a_int = b_int * q_small * (10 ** remaining_dp)
                a_dec_str = _place_decimal(a_int, dp_a)
                a_str_stripped = _strip_trailing_zeros(a_dec_str)
                a_str = a_str_stripped if "." in a_str_stripped else a_dec_str

            quotient_int = a_int // b_int
            result_dp = remaining_dp
            if result_dp > 0:
                result_dec = _place_decimal(quotient_int, result_dp)
                result_str = _strip_trailing_zeros(result_dec)
            else:
                result_str = format_answer(quotient_int)

            shifted_a_int = a_int
            shifted_b_int = b_int

        symbol = spin_div(rng)
        question_template = f"{{{{COMPUTE_QUERY}}}} ${a_str} {symbol} {b_str}$?"

        return {
            "a_int": a_int,
            "b_int": b_int,
            "dp_a": dp_a,
            "dp_b": dp_b,
            "a_str": a_str,
            "b_str": b_str,
            "shifted_a_int": shifted_a_int,
            "shifted_b_int": shifted_b_int,
            "remaining_dp": remaining_dp,
            "quotient_int": quotient_int,
            "result_dp": result_dp,
            "result_str": result_str,
            "numeric_answer": float(result_str.replace(",", "")),
            "question_template": question_template,
        }


# =============================================================================
# Registered Generator Classes — Addition (4 substages)
# =============================================================================


@GeneratorRegistry.register("decimal_add_4_4_1")
class DecimalAdd_4_4_1(DecimalAdditionGenerator):
    """Stage 4.4.1: Decimal Addition (1-2 int digits, 1dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.addition import DECIMAL_ADD_4_4_1_CONFIG
        super().__init__(DECIMAL_ADD_4_4_1_CONFIG)


@GeneratorRegistry.register("decimal_add_4_5_1")
class DecimalAdd_4_5_1(DecimalAdditionGenerator):
    """Stage 4.5.1: Decimal Addition (1-2 int digits, 2dp / mixed dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.addition import DECIMAL_ADD_4_5_1_CONFIG
        super().__init__(DECIMAL_ADD_4_5_1_CONFIG)


@GeneratorRegistry.register("decimal_add_4_6_1")
class DecimalAdd_4_6_1(DecimalAdditionGenerator):
    """Stage 4.6.1: Decimal Addition (3 int digits, 1-2dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.addition import DECIMAL_ADD_4_6_1_CONFIG
        super().__init__(DECIMAL_ADD_4_6_1_CONFIG)


@GeneratorRegistry.register("decimal_add_4_7_1")
class DecimalAdd_4_7_1(DecimalAdditionGenerator):
    """Stage 4.7.1: Decimal Addition (4 int digits, 1-2dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.addition import DECIMAL_ADD_4_7_1_CONFIG
        super().__init__(DECIMAL_ADD_4_7_1_CONFIG)


# =============================================================================
# Registered Generator Classes — Subtraction (4 substages)
# =============================================================================


@GeneratorRegistry.register("decimal_sub_4_4_2")
class DecimalSub_4_4_2(DecimalSubtractionGenerator):
    """Stage 4.4.2: Decimal Subtraction (1-2 int digits, 1dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.subtraction import DECIMAL_SUB_4_4_2_CONFIG
        super().__init__(DECIMAL_SUB_4_4_2_CONFIG)


@GeneratorRegistry.register("decimal_sub_4_5_2")
class DecimalSub_4_5_2(DecimalSubtractionGenerator):
    """Stage 4.5.2: Decimal Subtraction (1-2 int digits, 2dp / mixed dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.subtraction import DECIMAL_SUB_4_5_2_CONFIG
        super().__init__(DECIMAL_SUB_4_5_2_CONFIG)


@GeneratorRegistry.register("decimal_sub_4_6_2")
class DecimalSub_4_6_2(DecimalSubtractionGenerator):
    """Stage 4.6.2: Decimal Subtraction (3 int digits, 1-2dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.subtraction import DECIMAL_SUB_4_6_2_CONFIG
        super().__init__(DECIMAL_SUB_4_6_2_CONFIG)


@GeneratorRegistry.register("decimal_sub_4_7_2")
class DecimalSub_4_7_2(DecimalSubtractionGenerator):
    """Stage 4.7.2: Decimal Subtraction (4 int digits, 1-2dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.subtraction import DECIMAL_SUB_4_7_2_CONFIG
        super().__init__(DECIMAL_SUB_4_7_2_CONFIG)


# =============================================================================
# Registered Generator Classes — Multiplication (6 substages)
# =============================================================================


@GeneratorRegistry.register("decimal_mul_4_4_3")
class DecimalMul_4_4_3(DecimalMultiplicationGenerator):
    """Stage 4.4.3: Dec × Integer (1-2 int digits, 1dp × integer)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.multiplication import DECIMAL_MUL_4_4_3_CONFIG
        super().__init__(DECIMAL_MUL_4_4_3_CONFIG)


@GeneratorRegistry.register("decimal_mul_4_4_4")
class DecimalMul_4_4_4(DecimalMultiplicationGenerator):
    """Stage 4.4.4: Dec × Dec (1dp × 1dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.multiplication import DECIMAL_MUL_4_4_4_CONFIG
        super().__init__(DECIMAL_MUL_4_4_4_CONFIG)


@GeneratorRegistry.register("decimal_mul_4_5_3")
class DecimalMul_4_5_3(DecimalMultiplicationGenerator):
    """Stage 4.5.3: Dec × Dec (2dp × 1dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.multiplication import DECIMAL_MUL_4_5_3_CONFIG
        super().__init__(DECIMAL_MUL_4_5_3_CONFIG)


@GeneratorRegistry.register("decimal_mul_4_5_4")
class DecimalMul_4_5_4(DecimalMultiplicationGenerator):
    """Stage 4.5.4: Dec × Dec (2dp × 2dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.multiplication import DECIMAL_MUL_4_5_4_CONFIG
        super().__init__(DECIMAL_MUL_4_5_4_CONFIG)


@GeneratorRegistry.register("decimal_mul_4_6_3")
class DecimalMul_4_6_3(DecimalMultiplicationGenerator):
    """Stage 4.6.3: Dec × Dec (3 int digits, 1-2dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.multiplication import DECIMAL_MUL_4_6_3_CONFIG
        super().__init__(DECIMAL_MUL_4_6_3_CONFIG)


@GeneratorRegistry.register("decimal_mul_4_7_3")
class DecimalMul_4_7_3(DecimalMultiplicationGenerator):
    """Stage 4.7.3: Dec × Dec (4 int digits, 1-2dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.multiplication import DECIMAL_MUL_4_7_3_CONFIG
        super().__init__(DECIMAL_MUL_4_7_3_CONFIG)


# =============================================================================
# Registered Generator Classes — Division (5 substages)
# =============================================================================


@GeneratorRegistry.register("decimal_div_4_4_5")
class DecimalDiv_4_4_5(DecimalDivisionGenerator):
    """Stage 4.4.5: Dec ÷ Integer (1-2 int digits, 1dp dividend)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.division import DECIMAL_DIV_4_4_5_CONFIG
        super().__init__(DECIMAL_DIV_4_4_5_CONFIG)


@GeneratorRegistry.register("decimal_div_4_4_6")
class DecimalDiv_4_4_6(DecimalDivisionGenerator):
    """Stage 4.4.6: Dec ÷ Dec (1dp ÷ 1dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.division import DECIMAL_DIV_4_4_6_CONFIG
        super().__init__(DECIMAL_DIV_4_4_6_CONFIG)


@GeneratorRegistry.register("decimal_div_4_5_5")
class DecimalDiv_4_5_5(DecimalDivisionGenerator):
    """Stage 4.5.5: Dec ÷ Dec (2dp ÷ 1-2dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.division import DECIMAL_DIV_4_5_5_CONFIG
        super().__init__(DECIMAL_DIV_4_5_5_CONFIG)


@GeneratorRegistry.register("decimal_div_4_6_4")
class DecimalDiv_4_6_4(DecimalDivisionGenerator):
    """Stage 4.6.4: Dec ÷ Dec (3 int digits, 1-2dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.division import DECIMAL_DIV_4_6_4_CONFIG
        super().__init__(DECIMAL_DIV_4_6_4_CONFIG)


@GeneratorRegistry.register("decimal_div_4_7_4")
class DecimalDiv_4_7_4(DecimalDivisionGenerator):
    """Stage 4.7.4: Dec ÷ Dec (4 int digits, 1-2dp)."""
    def __init__(self):
        from olympiad_data.generators.config.decimal_stages.division import DECIMAL_DIV_4_7_4_CONFIG
        super().__init__(DECIMAL_DIV_4_7_4_CONFIG)
