"""
Decimal generators: Mixed Shapes (4.8.1, 4.8.2, 4.8.3) and Comparison (4.9.1, 4.9.2).

SCRATCHPAD RULES (CLAUDE.md):
- ZERO natural language. Pure symbols and LaTeX.
- No magic jumps — every step = one transformation.
- SCRATCH_TIMES, SCRATCH_DIV, SCRATCH_MINUS, SCRATCH_ARROW, SCRATCH_LT, SCRATCH_GT used.
- Strip trailing zeros from final decimal answers.
- Commas in large integers via format_answer / to_comma_format.
"""

from __future__ import annotations

import random
from decimal import Decimal, getcontext, ROUND_HALF_UP
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import (
    SCRATCH_ARROW,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_LT,
    SCRATCH_GT,
    SCRATCH_EQ,
    spin_plus,
    spin_minus,
    spin_times,
    spin_div,
    spin_lt,
    spin_gt,
    spin_eq,
)
from olympiad_data.core.digit_format import to_comma_format
from olympiad_data.generators.config.decimal_stages.addition import (
    DECIMAL_ADD_SUB_MIXED_4_8_1_CONFIG,
)
from olympiad_data.generators.config.decimal_stages.multiplication import (
    DECIMAL_MUL_4_8_2_CONFIG,
)
from olympiad_data.generators.config.decimal_stages.division import (
    DECIMAL_DIV_4_8_3_CONFIG,
)
from olympiad_data.generators.config.decimal_stages.comparison import (
    DECIMAL_COMPARE_4_9_1_CONFIG,
    DECIMAL_COMPARE_4_9_2_CONFIG,
)

# High precision for decimal arithmetic
getcontext().prec = 40

__all__ = [
    "DecimalAddSubMixedGenerator",
    "DecimalMulMixedGenerator",
    "DecimalDivMixedGenerator",
    "DecimalCompareSmallGenerator",
    "DecimalCompareLargeGenerator",
]


# ─────────────────────────────────────────────────────────────────────────────
# Shared helpers
# ─────────────────────────────────────────────────────────────────────────────

def _gen_int_part(rng: random.Random, digits: int) -> int:
    """Generate a random integer with exactly `digits` digits (leading digit ≥ 1)."""
    if digits == 1:
        return rng.randint(1, 9)
    lo = 10 ** (digits - 1)
    hi = (10 ** digits) - 1
    return rng.randint(lo, hi)


def _gen_dec_part(rng: random.Random, dp: int) -> int:
    """Generate a random dp-digit decimal fractional part (never zero, may have leading zeros)."""
    return rng.randint(1, (10 ** dp) - 1)


def _make_decimal_str(int_part: int, frac: int, dp: int) -> str:
    """Build the string 'int_part.frac' with frac zero-padded to dp places."""
    return f"{int_part}.{frac:0{dp}d}"


def _strip_trailing_zeros(s: str) -> str:
    """Strip trailing zeros from a decimal string, removing '.' if all fracs gone."""
    if '.' not in s:
        return s
    s = s.rstrip('0').rstrip('.')
    return s


def _pad_with_commas_local(val, dp: int) -> str:
    """Format a decimal with exact dp places, commas in integer part."""
    raw = f"{val:.{dp}f}"
    if '.' in raw:
        int_part, frac_part = raw.split('.')
        sign = '-' if int_part.startswith('-') else ''
        int_part = int_part.lstrip('-')
        return f"{sign}{int(int_part):,}.{frac_part}"
    return f"{int(raw):,}"


def _fmt_dec_comma(val) -> str:
    """Format a number (Decimal, float, int) with commas in the integer part,
    stripping trailing zeros from the fractional part."""
    s = str(val)
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    if '.' in s:
        int_part, frac_part = s.split('.')
        sign = '-' if int_part.startswith('-') else ''
        int_part = int_part.lstrip('-')
        int_fmt = f"{int(int_part):,}" if int_part else "0"
        return f"{sign}{int_fmt}.{frac_part}"
    else:
        return f"{int(Decimal(s)):,}"


def _fmt_int_comma(n: int) -> str:
    """Format integer with commas for large values."""
    return to_comma_format(n)


def _get_dp(params: Dict[str, Any], key_fixed: str, key_min: str, key_max: str,
            rng: random.Random) -> int:
    """Extract dp from params — fixed or random in [min, max]."""
    if key_fixed in params:
        return params[key_fixed]
    lo = params.get(key_min, 1)
    hi = params.get(key_max, 1)
    return rng.randint(lo, hi)


def _generate_carry_string(a_int: int, b_int: int, total_digits: int) -> str:
    """Generate a carry bitmask for integer addition, MSB-first, length=total_digits."""
    # Walk through digits right-to-left, track carry
    a_str = str(a_int).zfill(total_digits)
    b_str = str(b_int).zfill(total_digits)
    carries = ['0'] * total_digits
    carry = 0
    for i in range(total_digits - 1, -1, -1):
        d = int(a_str[i]) + int(b_str[i]) + carry
        carry = 1 if d >= 10 else 0
        # Mark carry at position i (carry propagated INTO this position)
        if carry:
            carries[i] = '1'
    return 'C:' + ''.join(carries)


def _generate_borrow_string(a_int: int, b_int: int, total_digits: int) -> str:
    """Generate a borrow bitmask for integer subtraction, MSB-first."""
    a_str = str(a_int).zfill(total_digits)
    b_str = str(b_int).zfill(total_digits)
    borrows = ['0'] * total_digits
    borrow = 0
    for i in range(total_digits - 1, -1, -1):
        d = int(a_str[i]) - int(b_str[i]) - borrow
        if d < 0:
            borrow = 1
            borrows[i] = '1'
        else:
            borrow = 0
    return 'B:' + '|'.join(borrows)


# ─────────────────────────────────────────────────────────────────────────────
# 4.8.1 — Mixed Shape Add/Sub
# ─────────────────────────────────────────────────────────────────────────────

@GeneratorRegistry.register("decimal_add_sub_mixed")
class DecimalAddSubMixedGenerator(ProblemGenerator):
    """
    Stage 4.8.1 — Decimal Add/Sub with extreme shape mismatches.

    Trains alignment (zero-padding to max dp), integer-conversion, carry/borrow,
    and decimal-point reintroduction across operands with wildly different
    integer-digit counts and decimal-place counts.

    Scratchpad (add):
        <|1|> XXXX.ddd + X.dd → XXXX.ddd + X.dd0   (align: pad to max dp)
        <|2|> XXXXXXX + XXXXX                        (integers)
        <|3|> C:0|0|0|1|0|...                        (carry mask)
        <|4|> = XXXXXXX                              (integer result)
        <|5|> dp:3 → X,XXX.ddd                       (reinsert decimal, comma-format)

    Scratchpad (sub, a ≥ b guaranteed):
        <|1|> XXXX.ddd − X.dd0   (aligned)
        <|2|> XXXXXXX − XXXXX
        <|3|> B:0|0|...
        <|4|> = XXXXXXX
        <|5|> dp:3 → X,XXX.ddd
    """

    def __init__(self):
        super().__init__()
        self._config = DECIMAL_ADD_SUB_MIXED_4_8_1_CONFIG

    @property
    def stage(self) -> str:
        return self._config.stage_id

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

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
        rng = _rng if _rng is not None else random.Random()
        params = self._config.get_params_for_difficulty(difficulty)

        # Pick shape (a_digits, b_digits for integer parts)
        shape, _ = self._config.get_shape_variants()[
            rng.randint(0, len(self._config.get_shape_variants()) - 1)
        ]
        a_int_digits = shape.a_digits
        b_int_digits = shape.b_digits

        dp_a = _get_dp(params, 'dp_a', 'dp_a_min', 'dp_a_max', rng)
        dp_b = _get_dp(params, 'dp_b', 'dp_b_min', 'dp_b_max', rng)

        operations = params.get('operations', ['add'])
        op = rng.choice(operations)

        # Generate operands
        a_int = _gen_int_part(rng, a_int_digits)
        b_int = _gen_int_part(rng, b_int_digits)
        a_frac = _gen_dec_part(rng, dp_a)
        b_frac = _gen_dec_part(rng, dp_b)

        # Build decimal values
        a_val = Decimal(f"{a_int}.{a_frac:0{dp_a}d}")
        b_val = Decimal(f"{b_int}.{b_frac:0{dp_b}d}")

        if op == 'sub':
            # Ensure a >= b for clean subtraction
            if a_val < b_val:
                a_val, b_val = b_val, a_val
                a_int, b_int = b_int, a_int
                a_frac, b_frac = b_frac, a_frac
                dp_a, dp_b = dp_b, dp_a

        # Compute result
        result_val = a_val + b_val if op == 'add' else a_val - b_val

        problem_data = {
            'a_val': a_val,
            'b_val': b_val,
            'result_val': result_val,
            'dp_a': dp_a,
            'dp_b': dp_b,
            'op': op,
        }
        steps = self.generate_reasoning(problem_data)

        # Build answer string (strip trailing zeros, add commas)
        answer_str = _fmt_dec_comma(result_val)

        # Question
        a_str = _fmt_dec_comma(a_val)
        b_str = _fmt_dec_comma(b_val)
        if op == 'add':
            sym = spin_plus(rng)
        else:
            sym = spin_minus(rng)

        question_template = f"{{{{COMPUTE_QUERY}}}} ${a_str} {sym} {b_str}$?"

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=answer_str,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result_val),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        a_val: Decimal = problem_data['a_val']
        b_val: Decimal = problem_data['b_val']
        result_val: Decimal = problem_data['result_val']
        dp_a: int = problem_data['dp_a']
        dp_b: int = problem_data['dp_b']
        op: str = problem_data['op']

        max_dp = max(dp_a, dp_b)
        op_sym = SCRATCH_PLUS if op == 'add' else SCRATCH_MINUS

        # Pad both to max_dp, with commas in integer part (preserve trailing zeros for alignment)
        def _pad_with_commas(val, dp):
            raw = f"{val:.{dp}f}"
            if '.' in raw:
                int_part, frac_part = raw.split('.')
                sign = '-' if int_part.startswith('-') else ''
                int_part = int_part.lstrip('-')
                return f"{sign}{int(int_part):,}.{frac_part}"
            return f"{int(raw):,}"
        a_padded = _pad_with_commas(a_val, max_dp)
        b_padded = _pad_with_commas(b_val, max_dp)

        # Integer equivalents (no decimal point)
        scale = 10 ** max_dp
        a_int_scaled = int(round(a_val * scale))
        b_int_scaled = int(round(b_val * scale))
        result_int_scaled = int(round(result_val * scale))

        total_digits = max(len(str(a_int_scaled)), len(str(b_int_scaled)))

        # Carry / borrow mask
        if op == 'add':
            mask = _generate_carry_string(a_int_scaled, b_int_scaled, total_digits)
        else:
            mask = _generate_borrow_string(a_int_scaled, b_int_scaled, total_digits)

        # Final decimal result with comma formatting on integer part
        result_str = _strip_trailing_zeros(f"{result_val:.{max_dp}f}")
        # Add comma formatting to integer part of result
        if '.' in result_str:
            r_int_s, r_dec_s = result_str.split('.')
            result_display = f"{_fmt_int_comma(int(r_int_s))}.{r_dec_s}"
        else:
            result_display = _fmt_int_comma(int(result_str))

        steps = [
            ReasoningStep(
                content=f"${a_padded} {op_sym} {b_padded}$",
                operation="align",
            ),
            ReasoningStep(
                content=f"${_fmt_int_comma(a_int_scaled)} {op_sym} {_fmt_int_comma(b_int_scaled)}$",
                operation="to_integer",
            ),
            ReasoningStep(
                content=f"${mask}$",
                operation="carry_borrow",
            ),
            ReasoningStep(
                content=f"$= {_fmt_int_comma(result_int_scaled)}$",
                operation="integer_result",
            ),
            ReasoningStep(
                content=f"$dp:{max_dp} {SCRATCH_ARROW} {result_display}$",
                operation="place_decimal",
            ),
        ]
        return tuple(steps)


# ─────────────────────────────────────────────────────────────────────────────
# 4.8.2 — Mixed Shape Multiplication
# ─────────────────────────────────────────────────────────────────────────────

@GeneratorRegistry.register("decimal_mul_mixed")
class DecimalMulMixedGenerator(ProblemGenerator):
    """
    Stage 4.8.2 — Decimal Multiplication with extreme shape mismatches.

    Converts both operands to integers, applies standard long multiplication
    (decomposing the second operand by digit), then reinserts the decimal
    point using dp_a + dp_b rule.

    Scratchpad:
        <|1|> XXXXX × YYY              (integer equivalents)
        <|2|> XXXXX × Y00 = ZZZ        (hundreds digit contribution)
        <|3|> XXXXX × Y0 = ZZZ         (tens digit contribution)
        <|4|> XXXXX × Y = ZZZ          (units digit contribution)
        <|5|> ZZZ + ZZZ + ZZZ = ZZZZZ  (sum)
        <|6|> dp:a+b=c → X.XXXX        (decimal placement)
        <|7|> → X.XXX                   (strip trailing zeros, if needed)
    """

    def __init__(self):
        super().__init__()
        self._config = DECIMAL_MUL_4_8_2_CONFIG

    @property
    def stage(self) -> str:
        return self._config.stage_id

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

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
        rng = _rng if _rng is not None else random.Random()
        params = self._config.get_params_for_difficulty(difficulty)

        shape, _ = self._config.get_shape_variants()[
            rng.randint(0, len(self._config.get_shape_variants()) - 1)
        ]

        dp_a = _get_dp(params, 'dp_a', 'dp_a_min', 'dp_a_max', rng)
        dp_b = _get_dp(params, 'dp_b', 'dp_b_min', 'dp_b_max', rng)

        a_int = _gen_int_part(rng, shape.a_digits)
        b_int = _gen_int_part(rng, shape.b_digits)
        a_frac = _gen_dec_part(rng, dp_a)
        b_frac = _gen_dec_part(rng, dp_b)

        a_val = Decimal(f"{a_int}.{a_frac:0{dp_a}d}")
        b_val = Decimal(f"{b_int}.{b_frac:0{dp_b}d}")
        result_val = a_val * b_val

        problem_data = {
            'a_val': a_val,
            'b_val': b_val,
            'result_val': result_val,
            'dp_a': dp_a,
            'dp_b': dp_b,
        }
        steps = self.generate_reasoning(problem_data)

        answer_str = _fmt_dec_comma(result_val.normalize())

        a_str = _fmt_dec_comma(a_val)
        b_str = _fmt_dec_comma(b_val)
        sym = spin_times(rng)
        question_template = f"{{{{COMPUTE_QUERY}}}} ${a_str} {sym} {b_str}$?"

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=answer_str,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result_val),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        a_val: Decimal = problem_data['a_val']
        b_val: Decimal = problem_data['b_val']
        result_val: Decimal = problem_data['result_val']
        dp_a: int = problem_data['dp_a']
        dp_b: int = problem_data['dp_b']

        # Integer equivalents
        scale_a = 10 ** dp_a
        scale_b = 10 ** dp_b
        a_int_eq = int(round(a_val * scale_a))
        b_int_eq = int(round(b_val * scale_b))
        total_dp = dp_a + dp_b

        steps: List[ReasoningStep] = [
            ReasoningStep(
                content=f"${_fmt_int_comma(a_int_eq)} {SCRATCH_TIMES} {_fmt_int_comma(b_int_eq)}$",
                operation="to_integer",
            )
        ]

        # Decompose b_int_eq by digit, MSB first
        b_str_digits = str(b_int_eq)
        n_digits = len(b_str_digits)
        partial_products: List[int] = []
        for i, d_char in enumerate(b_str_digits):
            d = int(d_char)
            place_value = 10 ** (n_digits - 1 - i)
            contribution = d * place_value
            partial = a_int_eq * contribution
            partial_products.append(partial)
            if contribution == 0:
                continue
            steps.append(ReasoningStep(
                content=(
                    f"${_fmt_int_comma(a_int_eq)} {SCRATCH_TIMES} "
                    f"{_fmt_int_comma(contribution)} = {_fmt_int_comma(partial)}$"
                ),
                operation="partial_product",
            ))

        # Sum step: tally → carry → result
        result_int = a_int_eq * b_int_eq
        non_zero = [p for p in partial_products if p != 0]
        if len(non_zero) > 1:
            sum_parts = ' + '.join(_fmt_int_comma(p) for p in non_zero)
            steps.append(ReasoningStep(content=f"${sum_parts}$", operation="tally"))

            from olympiad_data.generators.reasoning.arithmetic import (
                _compute_carry_pattern, _compute_carry_pattern_multi,
            )
            if len(non_zero) == 2:
                carry = _compute_carry_pattern(non_zero[0], non_zero[1])
            else:
                carry = _compute_carry_pattern_multi(non_zero)
            steps.append(ReasoningStep(content=carry, operation="carry"))
            steps.append(ReasoningStep(
                content=f"$= {_fmt_int_comma(result_int)}$",
                operation="compute",
            ))

        # Decimal placement
        result_raw = f"{result_val:.{total_dp}f}"
        result_stripped = _strip_trailing_zeros(result_raw)
        if '.' in result_stripped:
            r_int_s, r_dec_s = result_stripped.split('.')
            result_display = f"{_fmt_int_comma(int(r_int_s))}.{r_dec_s}"
        else:
            result_display = _fmt_int_comma(int(result_stripped))

        raw_display = _pad_with_commas_local(result_val, total_dp)
        steps.append(ReasoningStep(
            content=f"$dp:{dp_a}+{dp_b}={total_dp} {SCRATCH_ARROW} {raw_display}$",
            operation="place_decimal",
        ))

        if result_raw != result_stripped:
            steps.append(ReasoningStep(
                content=f"${SCRATCH_ARROW} {result_display}$",
                operation="strip_zeros",
            ))

        return tuple(steps)


# ─────────────────────────────────────────────────────────────────────────────
# 4.8.3 — Mixed Shape Division
# ─────────────────────────────────────────────────────────────────────────────

@GeneratorRegistry.register("decimal_div_mixed")
class DecimalDivMixedGenerator(ProblemGenerator):
    """
    Stage 4.8.3 — Decimal Division with extreme shape mismatches.

    Generation strategy: pick quotient first, then compute dividend = divisor × quotient.
    This guarantees terminating, clean decimal results.

    Shift technique: multiply both by 10^(dp_b) to make divisor an integer,
    then shift dividend dp_a more places to get the final integer division.

    Scratchpad:
        <|1|> ×10^dp_b → XXXXXXX.d ÷ YYY     (divisor becomes integer)
        <|2|> XXXXXXXX ÷ YYYY = ZZZZZ         (integer ÷ integer = quotient integer)
        <|3|> dp:(dp_a - dp_b) → Z.ZZZ        (or dp:dp_a → Z.ZZZ if shift net)
    """

    def __init__(self):
        super().__init__()
        self._config = DECIMAL_DIV_4_8_3_CONFIG

    @property
    def stage(self) -> str:
        return self._config.stage_id

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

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
        rng = _rng if _rng is not None else random.Random()
        params = self._config.get_params_for_difficulty(difficulty)

        shape, _ = self._config.get_shape_variants()[
            rng.randint(0, len(self._config.get_shape_variants()) - 1)
        ]

        dp_a = _get_dp(params, 'dp_a', 'dp_a_min', 'dp_a_max', rng)
        dp_b = _get_dp(params, 'dp_b', 'dp_b_min', 'dp_b_max', rng)

        # Generate divisor (b)
        b_int = _gen_int_part(rng, shape.b_digits)
        b_frac = _gen_dec_part(rng, dp_b)
        b_val = Decimal(f"{b_int}.{b_frac:0{dp_b}d}")

        # Generate quotient (integer, 1-4 digits based on shape.a_digits - shape.b_digits + 1)
        q_digits = max(1, shape.a_digits - shape.b_digits + 1)
        q_int = _gen_int_part(rng, q_digits)
        # Quotient can have dp_a - dp_b decimal places (or 0 if dp_a <= dp_b)
        q_dp = max(0, dp_a - dp_b)
        if q_dp > 0:
            q_frac = _gen_dec_part(rng, q_dp)
            q_val = Decimal(f"{q_int}.{q_frac:0{q_dp}d}")
        else:
            q_val = Decimal(q_int)

        # Compute dividend = divisor × quotient
        a_val = b_val * q_val
        result_val = q_val

        # Verify a_val has at most dp_a decimal places
        # (it may have dp_b + q_dp = dp_a places, which is correct)
        problem_data = {
            'a_val': a_val,
            'b_val': b_val,
            'result_val': result_val,
            'dp_a': dp_a,
            'dp_b': dp_b,
        }
        steps = self.generate_reasoning(problem_data)

        answer_str = _fmt_dec_comma(result_val.normalize())
        # Handle the case where normalize gives scientific notation
        if 'E' in answer_str or 'e' in answer_str:
            answer_str = _fmt_dec_comma(Decimal(f"{result_val:.{dp_a}f}"))

        a_str = _fmt_dec_comma(a_val)
        b_str = _fmt_dec_comma(b_val)
        sym = spin_div(rng)
        question_template = f"{{{{COMPUTE_QUERY}}}} ${a_str} {sym} {b_str}$?"

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=answer_str,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result_val),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        a_val: Decimal = problem_data['a_val']
        b_val: Decimal = problem_data['b_val']
        result_val: Decimal = problem_data['result_val']
        dp_a: int = problem_data['dp_a']
        dp_b: int = problem_data['dp_b']

        # Multiply both by 10^dp_b: divisor becomes integer
        scale_b = 10 ** dp_b
        a_shifted = a_val * scale_b   # still has dp_a - dp_b decimal places (or dp_a if dp_b=0)
        b_shifted = b_val * scale_b   # now integer

        a_shifted_str = _fmt_dec_comma(Decimal(f"{a_shifted:.{max(0, dp_a - dp_b)}f}"))
        b_shifted_int = int(round(b_shifted))

        steps: List[ReasoningStep] = []

        # Step 1: shift to make divisor integer
        steps.append(ReasoningStep(
            content=(
                f"${SCRATCH_TIMES}10^{{{dp_b}}} {SCRATCH_ARROW} "
                f"{a_shifted_str} {SCRATCH_DIV} {_fmt_int_comma(b_shifted_int)}$"
            ),
            operation="shift_divisor",
        ))

        # Step 2: convert dividend to integer, long division
        net_dp = max(0, dp_a - dp_b)
        scale_a = 10 ** net_dp
        a_int_final = int(round(a_shifted * scale_a))
        result_int = int(round(result_val * scale_a))

        from olympiad_data.generators.reasoning.arithmetic import LongDivisionStrategy
        _ldiv = LongDivisionStrategy()
        div_full = _ldiv.generate_steps({
            "dividend": a_int_final,
            "divisor": b_shifted_int,
            "quotient": result_int,
        })
        steps.extend(list(div_full[1:]))  # skip setup (already shown)

        # Step 3: reinsert decimal
        result_str = _strip_trailing_zeros(f"{result_val:.{net_dp}f}" if net_dp > 0 else str(int(result_int)))
        if '.' in result_str:
            r_int_s, r_dec_s = result_str.split('.')
            result_display = f"{_fmt_int_comma(int(r_int_s))}.{r_dec_s}"
        else:
            result_display = _fmt_int_comma(int(result_str))

        if net_dp > 0:
            steps.append(ReasoningStep(
                content=f"$dp:{net_dp} {SCRATCH_ARROW} {result_display}$",
                operation="place_decimal",
            ))

        return tuple(steps)


# ─────────────────────────────────────────────────────────────────────────────
# Comparison helpers (shared by 4.9.1 and 4.9.2)
# ─────────────────────────────────────────────────────────────────────────────

def _compare_decimals_steps(
    a_str: str,
    b_str: str,
) -> Tuple[List[ReasoningStep], str]:
    """
    Generate digit-by-digit comparison reasoning steps.

    Returns (steps, relation) where relation is '<', '>', or '='.
    """
    # Pad to same number of decimal places for alignment
    a_parts = a_str.split('.')
    b_parts = b_str.split('.')
    a_int_str = a_parts[0]
    b_int_str = b_parts[0]
    a_dec_str = a_parts[1] if len(a_parts) > 1 else ''
    b_dec_str = b_parts[1] if len(b_parts) > 1 else ''

    max_dp = max(len(a_dec_str), len(b_dec_str))
    a_dec_padded = a_dec_str.ljust(max_dp, '0')
    b_dec_padded = b_dec_str.ljust(max_dp, '0')

    # Aligned versions for display (step 1 = show both aligned)
    a_aligned = f"{a_int_str}.{a_dec_padded}" if max_dp > 0 else a_int_str
    b_aligned = f"{b_int_str}.{b_dec_padded}" if max_dp > 0 else b_int_str

    steps: List[ReasoningStep] = [
        ReasoningStep(
            content=f"${a_aligned}$ vs $\\ {b_aligned}$",
            operation="align",
        )
    ]

    # Compare integer parts first (digit by digit, left-aligned by zero-padding)
    max_int_len = max(len(a_int_str), len(b_int_str))
    a_int_padded = a_int_str.zfill(max_int_len)
    b_int_padded = b_int_str.zfill(max_int_len)

    relation = '='
    comparison_step_added = False

    # Compare integer digits
    for i in range(max_int_len):
        da = int(a_int_padded[i])
        db = int(b_int_padded[i])
        if da < db:
            relation = '<'
            steps.append(ReasoningStep(
                content=f"${da} {SCRATCH_LT} {db}$",
                operation="compare_digit",
            ))
            comparison_step_added = True
            break
        elif da > db:
            relation = '>'
            steps.append(ReasoningStep(
                content=f"${da} {SCRATCH_GT} {db}$",
                operation="compare_digit",
            ))
            comparison_step_added = True
            break
        else:
            steps.append(ReasoningStep(
                content=f"${da} {SCRATCH_EQ} {db}$",
                operation="compare_digit",
            ))

    # If integer parts equal, compare decimal digits
    if relation == '=':
        for i in range(max_dp):
            da = int(a_dec_padded[i])
            db = int(b_dec_padded[i])
            if da < db:
                relation = '<'
                steps.append(ReasoningStep(
                    content=f"${da} {SCRATCH_LT} {db}$",
                    operation="compare_digit",
                ))
                comparison_step_added = True
                break
            elif da > db:
                relation = '>'
                steps.append(ReasoningStep(
                    content=f"${da} {SCRATCH_GT} {db}$",
                    operation="compare_digit",
                ))
                comparison_step_added = True
                break
            else:
                steps.append(ReasoningStep(
                    content=f"${da} {SCRATCH_EQ} {db}$",
                    operation="compare_digit",
                ))

    # Final conclusion step
    if relation == '<':
        conclusion_sym = SCRATCH_LT
    elif relation == '>':
        conclusion_sym = SCRATCH_GT
    else:
        conclusion_sym = SCRATCH_EQ

    steps.append(ReasoningStep(
        content=f"${a_str} {conclusion_sym} {b_str}$",
        operation="conclusion",
    ))

    return steps, relation


def _build_comparison_problem(
    rng: random.Random,
    config,
    params: Dict[str, Any],
    stage_id: str,
    problem_type: str,
) -> Problem:
    """
    Shared problem generation for 4.9.1 and 4.9.2.

    Handles trailing_zeros, close_values, include_equal, mixed dp.
    """
    shape_variants = config.get_shape_variants()
    shape, _ = shape_variants[rng.randint(0, len(shape_variants) - 1)]
    a_int_digits = shape.a_digits
    b_int_digits = shape.b_digits

    # Determine dp for each operand
    if 'dp' in params:
        dp_a = params['dp']
        dp_b = params['dp']
    else:
        dp_a_min = params.get('dp_a_min', params.get('dp_min', 1))
        dp_a_max = params.get('dp_a_max', params.get('dp_max', 2))
        dp_b_min = params.get('dp_b_min', params.get('dp_min', 1))
        dp_b_max = params.get('dp_b_max', params.get('dp_max', 2))
        dp_a = rng.randint(dp_a_min, dp_a_max)
        dp_b = rng.randint(dp_b_min, dp_b_max)

    include_equal: bool = params.get('include_equal', True)
    trailing_zeros: bool = params.get('trailing_zeros', False)
    close_values: bool = params.get('close_values', False)

    # Generate operands
    a_int = _gen_int_part(rng, a_int_digits)
    b_int = _gen_int_part(rng, b_int_digits)
    a_frac = _gen_dec_part(rng, dp_a)
    b_frac = _gen_dec_part(rng, dp_b)

    # Build decimal values
    a_val = Decimal(f"{a_int}.{a_frac:0{dp_a}d}")
    b_val = Decimal(f"{b_int}.{b_frac:0{dp_b}d}")

    # Close values: force them to differ only in the last decimal place
    if close_values and a_int_digits == b_int_digits:
        # Use same integer part; make decimal parts close
        b_int = a_int
        a_frac_val = a_frac
        b_frac_val = max(0, a_frac + rng.choice([-1, 0, 1]))
        if not include_equal and b_frac_val == a_frac_val:
            b_frac_val = a_frac_val + 1 if a_frac_val < (10 ** dp_b - 1) else a_frac_val - 1
        b_frac_val = min(b_frac_val, (10 ** dp_b) - 1)
        b_val = Decimal(f"{b_int}.{b_frac_val:0{dp_b}d}")
        a_val = Decimal(f"{a_int}.{a_frac_val:0{dp_a}d}")

    # Trailing zeros: add trailing zero to one operand's display
    # (display differs from value, e.g., 3.50 vs 3.5)
    if trailing_zeros and rng.random() < 0.4:
        # Make equal comparison: a_val == b_val but display differs
        b_val = a_val
        dp_b = dp_a + 1  # add one trailing zero to b's display

    # If we got equal values and include_equal is False, regenerate b
    if a_val == b_val and not include_equal:
        b_frac_new = (a_frac + 1) % (10 ** dp_b)
        b_val = Decimal(f"{a_int}.{b_frac_new:0{dp_b}d}")

    # Build display strings
    a_display = f"{a_int}.{a_frac:0{dp_a}d}"
    # For b: use dp_b places (may show trailing zero)
    b_int_part = int(b_val)
    b_frac_full = int(round((b_val - b_int_part) * (10 ** dp_b)))
    b_display = f"{b_int_part}.{b_frac_full:0{dp_b}d}"

    # Generate reasoning steps
    steps, relation = _compare_decimals_steps(a_display, b_display)

    # Question: spin the comparison verb
    sym = spin_lt(rng)  # placeholder — question just asks for comparison
    question_template = (
        f"{{{{COMPARE_QUERY}}}} ${a_display}$ ? ${b_display}$"
    )

    return Problem(
        question_template=question_template,
        steps=tuple(steps),
        answer=relation,
        stage=stage_id,
        domain=Domain.DECIMALS,
        problem_type=problem_type,
        difficulty=0.5,
        spin_slots={"COMPARE_QUERY": "COMPARE_QUERY"},
        numeric_answer=None,  # Comparison — no numeric answer
    )


# ─────────────────────────────────────────────────────────────────────────────
# 4.9.1 — Decimal Comparison Small
# ─────────────────────────────────────────────────────────────────────────────

@GeneratorRegistry.register("decimal_compare_small")
class DecimalCompareSmallGenerator(ProblemGenerator):
    """
    Stage 4.9.1 — Decimal comparison, same integer digit count (1-4 int, 1-3dp).

    Scratchpad does digit-by-digit comparison from most significant position.
    Answer is one of: '<', '>', '='.
    """

    def __init__(self):
        super().__init__()
        self._config = DECIMAL_COMPARE_4_9_1_CONFIG

    @property
    def stage(self) -> str:
        return self._config.stage_id

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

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
        rng = _rng if _rng is not None else random.Random()
        params = self._config.get_params_for_difficulty(difficulty)
        problem = _build_comparison_problem(
            rng, self._config, params, self.stage, self._config.problem_type
        )
        # Patch difficulty onto the problem (frozen dataclass; rebuild)
        return Problem(
            question_template=problem.question_template,
            steps=problem.steps,
            answer=problem.answer,
            stage=problem.stage,
            domain=problem.domain,
            problem_type=problem.problem_type,
            difficulty=difficulty,
            spin_slots=problem.spin_slots,
            numeric_answer=problem.numeric_answer,
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        a_str: str = problem_data['a_str']
        b_str: str = problem_data['b_str']
        steps, _ = _compare_decimals_steps(a_str, b_str)
        return tuple(steps)


# ─────────────────────────────────────────────────────────────────────────────
# 4.9.2 — Decimal Comparison Large (mixed int digit counts + mixed dp)
# ─────────────────────────────────────────────────────────────────────────────

@GeneratorRegistry.register("decimal_compare_large")
class DecimalCompareLargeGenerator(ProblemGenerator):
    """
    Stage 4.9.2 — Decimal comparison, mixed integer digit counts and mixed dp.

    Same digit-by-digit pattern as 4.9.1 but with mismatched integer parts
    (e.g., ###.dd vs ##.ddd) and equal-value edge cases (3.5 vs 3.50).
    Answer is one of: '<', '>', '='.
    """

    def __init__(self):
        super().__init__()
        self._config = DECIMAL_COMPARE_4_9_2_CONFIG

    @property
    def stage(self) -> str:
        return self._config.stage_id

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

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
        rng = _rng if _rng is not None else random.Random()
        params = self._config.get_params_for_difficulty(difficulty)
        problem = _build_comparison_problem(
            rng, self._config, params, self.stage, self._config.problem_type
        )
        return Problem(
            question_template=problem.question_template,
            steps=problem.steps,
            answer=problem.answer,
            stage=problem.stage,
            domain=problem.domain,
            problem_type=problem.problem_type,
            difficulty=difficulty,
            spin_slots=problem.spin_slots,
            numeric_answer=problem.numeric_answer,
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        a_str: str = problem_data['a_str']
        b_str: str = problem_data['b_str']
        steps, _ = _compare_decimals_steps(a_str, b_str)
        return tuple(steps)
