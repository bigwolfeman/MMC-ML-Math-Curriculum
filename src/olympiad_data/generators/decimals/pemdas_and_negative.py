"""
Decimal PEMDAS and Negative Decimal generators.

Stages:
    4.10.1 — decimal_pemdas_add_sub_chain : +/- chains, 3 operands, left-to-right
    4.10.2 — decimal_pemdas_mixed_2op     : ×/÷ chains, 3 operands, left-to-right
    4.10.3 — decimal_pemdas_mul_first     : mixed +×, multiplication-before-addition
    4.10.4 — decimal_pemdas_parens        : parentheses override precedence
    4.10.5 — decimal_pemdas_3op_full      : full PEMDAS, 3-4 operands, larger scale
    4.11.1 — decimal_negative_add_sub     : negative decimal addition/subtraction
    4.11.2 — decimal_negative_mul_div     : negative decimal multiplication/division
    4.11.3 — decimal_negative_pemdas      : negative decimals with PEMDAS

SCRATCHPAD RULES (enforced — see parent CLAUDE.md):
  - Zero natural language in scratchpad steps.
  - Every sub-operation uses the integer-reduction scratchpad pattern:
    show the integer equivalents, carry/borrow mask, then apply dp: annotation.
  - No magic jumps — every transformation is explicit.
  - Sign rules use (−) / (+) notation with → arrow.
  - SCRATCH_TIMES, SCRATCH_DIV, SCRATCH_MINUS for scratchpad symbols.
  - spin_times, spin_div for question template variation.
"""

from __future__ import annotations

import random
from decimal import Decimal, ROUND_HALF_UP
from math import gcd
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.generators.base import (
    Domain,
    Problem,
    ProblemGenerator,
    ReasoningStep,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import (
    SCRATCH_ARROW,
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    spin_times,
    spin_div,
    spin_plus,
    spin_minus,
)
from olympiad_data.generators.reasoning.arithmetic import (
    compute_carry_pattern,
    compute_borrow_pattern,
    _compute_carry_pattern,
    _compute_carry_pattern_multi,
    PlaceValueMultiplicationStrategy,
    LongDivisionStrategy,
)

_mul_strategy = PlaceValueMultiplicationStrategy()
_div_strategy = LongDivisionStrategy()


# =============================================================================
# Decimal arithmetic helpers
# =============================================================================

def _rand_decimal(rng: random.Random, int_digits: int, dp: int) -> Decimal:
    """Generate a random positive decimal with given integer digits and decimal places.

    Args:
        rng: RNG instance.
        int_digits: Number of integer digits (1-4).
        dp: Number of decimal places (1-2).

    Returns:
        Decimal value, e.g. Decimal("12.34").
    """
    int_min = 10 ** (int_digits - 1) if int_digits > 1 else 1
    int_max = 10 ** int_digits - 1
    int_part = rng.randint(int_min, int_max)
    dec_part = rng.randint(1, 10 ** dp - 1)  # avoid trailing zeros causing dp mismatch
    # Ensure exactly dp decimal places
    dec_str = str(dec_part).zfill(dp)
    return Decimal(f"{int_part}.{dec_str}")


def _decimal_to_int(val: Decimal) -> Tuple[int, int]:
    """Convert a Decimal to (integer_representation, num_decimal_places).

    Example: Decimal("3.45") → (345, 2)
    """
    sign, digits, exp = val.as_tuple()
    dp = -exp  if exp < 0 else 0
    int_val = int(val * (10 ** dp))
    return int_val, dp


def _fmt_dec(val: Decimal) -> str:
    """Format a Decimal for display: strip trailing zeros, add commas to integer part."""
    s = str(val)
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    if "." in s:
        int_part, frac_part = s.split(".")
        sign = "-" if int_part.startswith("-") else ""
        int_part = int_part.lstrip("-")
        int_fmt = f"{int(int_part):,}" if int_part else "0"
        return f"{sign}{int_fmt}.{frac_part}"
    else:
        return f"{int(Decimal(s)):,}"


def _align_dp(a: Decimal, b: Decimal) -> Tuple[int, int, int]:
    """Align two decimals to the same dp for addition/subtraction.

    Returns:
        (a_int, b_int, dp) — the integer representations at the common dp level.
    """
    _, exp_a = _decimal_to_int(a)
    _, exp_b = _decimal_to_int(b)
    dp = max(exp_a, exp_b)
    a_int = int(a * 10 ** dp)
    b_int = int(b * 10 ** dp)
    return a_int, b_int, dp


def _add_steps(a: Decimal, b: Decimal) -> List[ReasoningStep]:
    """Compact addition steps for PEMDAS context.

    By stage 4.10+ the model has mastered integer-reduction addition.
    Show: int conversion → carry → result → dp. 3 steps.
    """
    a_int, b_int, dp = _align_dp(a, b)
    result_int = a_int + b_int
    result = Decimal(result_int) / Decimal(10 ** dp)

    return [
        ReasoningStep(content=f"${a_int:,} + {b_int:,}$", operation="int_add"),
        ReasoningStep(content=compute_carry_pattern(a_int, b_int), operation="carry"),
        ReasoningStep(content=f"$= {result_int:,} {SCRATCH_ARROW} dp:{dp} {SCRATCH_ARROW} {_fmt_dec(result)}$", operation="result"),
    ]


def _sub_steps(a: Decimal, b: Decimal) -> List[ReasoningStep]:
    """Compact subtraction steps for PEMDAS context."""
    a_int, b_int, dp = _align_dp(a, b)
    result_int = a_int - b_int
    result = Decimal(result_int) / Decimal(10 ** dp)

    return [
        ReasoningStep(content=f"${a_int:,} {SCRATCH_MINUS} {b_int:,}$", operation="int_sub"),
        ReasoningStep(content=compute_borrow_pattern(a_int, b_int), operation="borrow"),
        ReasoningStep(content=f"$= {result_int:,} {SCRATCH_ARROW} dp:{dp} {SCRATCH_ARROW} {_fmt_dec(result)}$", operation="result"),
    ]


def _int_partial_products(base: int, decomp: int, result_int: int) -> List[ReasoningStep]:
    """Partial product decomposition matching stage 2 format.

    Shows: setup → decompose → partials (ascending) → tally → carry → result.
    """
    if base < 10 or decomp < 10 or abs(decomp) < 10:
        return [ReasoningStep(
            content=f"${base:,} {SCRATCH_TIMES} {decomp:,} = {result_int:,}$",
            operation="int_mul",
        )]

    place_vals = []
    temp, place = abs(decomp), 1
    while temp > 0:
        digit = temp % 10
        if digit > 0:
            place_vals.append(digit * place)
        temp //= 10
        place *= 10

    if len(place_vals) <= 1:
        return [ReasoningStep(
            content=f"${base:,} {SCRATCH_TIMES} {abs(decomp):,} = {result_int:,}$",
            operation="int_mul",
        )]

    place_vals_asc = sorted(place_vals)
    decomp_str = " + ".join(f"{pv:,}" for pv in sorted(place_vals, reverse=True))
    steps: List[ReasoningStep] = [
        ReasoningStep(
            content=f"$= {base:,} {SCRATCH_TIMES} ({decomp_str})$",
            operation="decompose",
        ),
    ]

    partials = []
    for pv in place_vals_asc:
        partial = base * pv
        partials.append(partial)
        steps.append(ReasoningStep(
            content=f"${base:,} {SCRATCH_TIMES} {pv:,} = {partial:,}$",
            operation="partial",
        ))

    tally = " + ".join(f"{p:,}" for p in partials)
    steps.append(ReasoningStep(content=f"${tally}$", operation="tally"))

    if len(partials) == 2:
        carry = _compute_carry_pattern(partials[0], partials[1])
    else:
        carry = _compute_carry_pattern_multi(partials)
    steps.append(ReasoningStep(content=carry, operation="carry"))
    steps.append(ReasoningStep(content=f"$= {result_int:,}$", operation="compute"))

    return steps


def _mul_dec_steps(a: Decimal, b: Decimal) -> Tuple[List[ReasoningStep], Decimal]:
    """Multiplication steps with partial product decomposition for PEMDAS context."""
    a_int, dp_a = _decimal_to_int(a)
    b_int, dp_b = _decimal_to_int(b)
    dp_total = dp_a + dp_b
    result_int = a_int * b_int
    result = Decimal(result_int) / Decimal(10 ** dp_total)

    # Decompose smaller operand
    if len(str(abs(b_int))) <= len(str(abs(a_int))):
        base, decomp = a_int, b_int
    else:
        base, decomp = b_int, a_int

    steps = _int_partial_products(base, decomp, result_int)
    steps.append(ReasoningStep(
        content=f"$dp:{dp_a}+{dp_b}={dp_total} {SCRATCH_ARROW} {_fmt_dec(result)}$",
        operation="dp_restore",
    ))
    return steps, result


def _div_dec_steps(dividend: Decimal, divisor: Decimal, rng: random.Random) -> Tuple[List[ReasoningStep], Decimal]:
    """Division steps with long division for PEMDAS context."""
    result = dividend / divisor
    _, dp_v = _decimal_to_int(divisor)

    steps: List[ReasoningStep] = []

    if dp_v > 0:
        shift = 10 ** dp_v
        shifted_dividend = dividend * shift
        shifted_divisor = int(divisor * shift)
        steps.append(
            ReasoningStep(
                content=f"${SCRATCH_TIMES}{shift:,} {SCRATCH_ARROW} {_fmt_dec(shifted_dividend)} {SCRATCH_DIV} {shifted_divisor:,}$",
                operation="shift",
            )
        )
        d_int, dp_d = _decimal_to_int(shifted_dividend)
    else:
        shifted_divisor = int(divisor)
        d_int, dp_d = _decimal_to_int(dividend)

    v_int = shifted_divisor
    quotient_int = d_int // v_int

    # Long division steps
    div_full = _div_strategy.generate_steps({
        "dividend": d_int,
        "divisor": v_int,
        "quotient": quotient_int,
    })
    # Skip setup step (first), keep division digit steps + result
    steps.extend(list(div_full[1:]))

    if dp_d > 0:
        result_placed = Decimal(quotient_int) / Decimal(10 ** dp_d)
        steps.append(
            ReasoningStep(content=f"$dp:{dp_d} {SCRATCH_ARROW} {_fmt_dec(result_placed)}$", operation="dp_restore"),
        )

    return steps, result


#: Every value ``_rand_decimal(rng, 2, 1)`` can produce, in scaled form:
#: a 2-digit integer part and a nonzero tenths digit.
_ADDEND_CANDIDATES = tuple(v for v in range(101, 1000) if v % 10)


def _small_exact_divisors(inner: Decimal) -> List[int]:
    """Divisors in [2,20] of the integer ``_div_dec_steps`` will actually divide.

    Must be computed off ``_decimal_to_int(inner)`` and nothing else. Decimal
    normalises away trailing zeros on division, so ``b*c`` comes back as
    ``Decimal("8932.1")`` (dp 1) rather than ``Decimal("8932.10")`` (dp 2), and
    a divisibility test run at an assumed dp disagrees with the long division
    for every divisor sharing a factor with 10. That mismatch produces a trace
    whose long division floors while the reported answer does not — a wrong
    trace, not merely a long one.
    """
    inner_int, _ = _decimal_to_int(inner)
    return [k for k in range(2, 21) if inner_int % k == 0]


def _pick_addend_and_exact_divisor(
    product: Decimal,
    rng: random.Random,
    int_digits: int,
    dp: int,
) -> Tuple[Decimal, int]:
    """Pick ``(a, d)`` for ``(a + b*c) / d`` so the long division terminates.

    Drawing ``a`` first and then looking for a divisor of the intermediate has
    no solution about 11% of the time, and every fallback from there is a
    degenerate instance: ``d = 1`` renders a long division whose every line is
    ``n ÷ 1 = n``, and widening the search to the intermediate's smallest prime
    factor renders ``÷ 579,757`` with the answer ``0.01``. Both were measured;
    see ``_DIVISOR_POOL_NOTE_4_10_5``.

    So the no-solution case falls back to a candidate-pool filter over ``a``
    instead of over ``d``: restrict ``a`` to the values that admit a small exact
    divisor and draw uniformly from those. Drawing uniformly from all ``a`` and
    conditioning on success is the same distribution as drawing uniformly from
    the admissible ones, so the two paths compose to a single uniform draw over
    the admissible pool — the ~89% fast path is not a biased sample of it. The
    divisor is then uniform over the intermediate's own small divisors, exactly
    as before the repair.
    """
    a = _rand_decimal(rng, int_digits, dp)
    divisors = _small_exact_divisors(a + product)
    if not divisors:
        scale = Decimal(10 ** dp)
        pool = [
            (candidate, candidate_divisors)
            for candidate in (Decimal(v) / scale for v in _ADDEND_CANDIDATES)
            if (candidate_divisors := _small_exact_divisors(candidate + product))
        ]
        # Never empty: `a` moves the intermediate through every residue class
        # mod 3, and 3 is in range. Asserted by
        # tests/generators/test_foundations_ceiling_d13.py.
        a, divisors = rng.choice(pool)
    return a, rng.choice(divisors)


def _smallest_divisor_ge2(n: int) -> int:
    """Smallest divisor >= 2 of |n| (its smallest prime factor). >= 2 for any |n| >= 2."""
    n = abs(int(n))
    if n < 2:
        return 2
    i = 2
    while i * i <= n:
        if n % i == 0:
            return i
        i += 1
    return n


def _rand_clean_divisor_pair(
    rng: random.Random,
    int_digits_dividend: int,
    int_digits_divisor: int,
    dp_dividend: int,
    dp_divisor: int,
) -> Tuple[Decimal, Decimal]:
    """Generate (dividend, divisor) where dividend ÷ divisor is clean.

    Strategy: generate divisor first, generate integer quotient, compute dividend.
    """
    div_int_min = 10 ** (int_digits_divisor - 1) if int_digits_divisor > 1 else 2
    div_int_max = 10 ** int_digits_divisor - 1
    div_int = rng.randint(div_int_min, div_int_max)
    dec_v = rng.randint(1, 10 ** dp_divisor - 1)
    divisor = Decimal(f"{div_int}.{str(dec_v).zfill(dp_divisor)}")

    # Quotient as an integer (result will be integer decimal like 3.0)
    quot_min = 2
    quot_max = max(2, 10 ** int_digits_dividend - 1)
    quotient = rng.randint(quot_min, quot_max)

    dividend = divisor * Decimal(quotient)
    return dividend, divisor


# =============================================================================
# 4.10.1 — Decimal PEMDAS Add/Sub Chain
# =============================================================================

@GeneratorRegistry.register("decimal_pemdas_add_sub_chain")
class DecimalPemdasAddSubChain(ProblemGenerator):
    """Stage 4.10.1: +/- chains with 3 decimal operands, left-to-right.

    Patterns: a+b+c, a+b-c, a-b+c, a-b-c
    Evaluates strictly left to right; no precedence needed.
    Scratchpad shows integer-reduction for each binary operation.
    """

    @property
    def stage(self) -> str:
        return "4.10.1"

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

    @property
    def problem_types(self) -> List[str]:
        return ["a+b+c", "a+b-c", "a-b+c", "a-b-c"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        # Difficulty params
        dp = 1 if difficulty < 0.5 else 2
        int_digits = 1 if difficulty < 0.3 else 2

        # Select pattern
        patterns = ["a+b+c", "a+b-c", "a-b+c", "a-b-c"]
        if problem_type not in patterns:
            problem_type = rng.choice(patterns)

        # Generate operands
        # Strategy: generate a, b, c, then ensure no negative intermediate
        max_tries = 20
        for _ in range(max_tries):
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)

            # Check intermediate stays non-negative for the pattern
            if problem_type == "a+b+c":
                inter = a + b
                valid = True
            elif problem_type == "a+b-c":
                inter = a + b
                valid = inter >= c
            elif problem_type == "a-b+c":
                valid = a >= b
                inter = a - b
            else:  # a-b-c
                inter = a - b
                valid = a >= b and inter >= c

            if valid:
                break
        else:
            # Fallback: just add everything
            problem_type = "a+b+c"
            inter = a + b
            valid = True

        # Compute result
        if problem_type == "a+b+c":
            result = a + b + c
            op1, op2 = "+", "+"
        elif problem_type == "a+b-c":
            result = a + b - c
            op1, op2 = "+", "-"
        elif problem_type == "a-b+c":
            result = a - b + c
            op1, op2 = "-", "+"
        else:
            result = a - b - c
            op1, op2 = "-", "-"

        # Build question expression using spin symbols
        sym1 = spin_plus(rng) if op1 == "+" else spin_minus(rng)
        sym2 = spin_plus(rng) if op2 == "+" else spin_minus(rng)
        expr = f"${_fmt_dec(a)} {sym1} {_fmt_dec(b)} {sym2} {_fmt_dec(c)}$"

        # Build scratchpad: two passes of integer-reduction
        steps: List[ReasoningStep] = []
        # First op
        if op1 == "+":
            steps.extend(_add_steps(a, b))
        else:
            steps.extend(_sub_steps(a, b))
        inter_val = a + b if op1 == "+" else a - b

        # Second op
        if op2 == "+":
            steps.extend(_add_steps(inter_val, c))
        else:
            steps.extend(_sub_steps(inter_val, c))

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} {expr}?",
            steps=tuple(steps),
            answer=_fmt_dec(result),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()


# =============================================================================
# 4.10.2 — Decimal PEMDAS Mul/Div Chain
# =============================================================================

@GeneratorRegistry.register("decimal_pemdas_mixed_2op")
class DecimalPemdasMulDivChain(ProblemGenerator):
    """Stage 4.10.2: ×/÷ chains with 3 decimal operands, left-to-right.

    Patterns: a*b*c, a*b/c, a/b*c
    All same-precedence; evaluates left to right.
    """

    @property
    def stage(self) -> str:
        return "4.10.2"

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

    @property
    def problem_types(self) -> List[str]:
        return ["a*b*c", "a*b/c", "a/b*c"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        dp = 1 if difficulty < 0.5 else 2
        int_digits = 1

        patterns = ["a*b*c", "a*b/c", "a/b*c"]
        if problem_type not in patterns:
            problem_type = rng.choice(patterns)

        times_sym = spin_times(rng)
        div_sym = spin_div(rng)

        steps: List[ReasoningStep] = []

        if problem_type == "a*b*c":
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)

            mul_steps1, inter = _mul_dec_steps(a, b)
            steps.extend(mul_steps1)
            mul_steps2, result = _mul_dec_steps(inter, c)
            steps.extend(mul_steps2)

            expr = f"${_fmt_dec(a)} {times_sym} {_fmt_dec(b)} {times_sym} {_fmt_dec(c)}$"

        elif problem_type == "a*b/c":
            # Generate a, b so that a*b has a clean divisor c >= 2. Dividing by 1 is
            # a no-op: it trivialises the problem AND makes the division's raw-quotient
            # result line byte-duplicate the multiplication's compute line. So we resample
            # a,b until a*b has a small clean divisor, and never fall back to c = 1.
            candidates: List[int] = []
            for _ in range(64):
                a = _rand_decimal(rng, int_digits, dp)
                b = _rand_decimal(rng, int_digits, dp)
                mul_steps1, inter = _mul_dec_steps(a, b)
                inter_int, inter_dp = _decimal_to_int(inter)
                candidates = [i for i in range(2, min(inter_int, 20) + 1) if inter_int % i == 0]
                if candidates:
                    break

            if candidates:
                c_int = rng.choice(candidates)
            else:
                # Guaranteed clean divisor >= 2 (smallest prime factor of a*b). Reached
                # only in the astronomically rare case that 64 products all lacked a
                # factor in 2..20; still a real (non-no-op) division, so no duplicate.
                c_int = _smallest_divisor_ge2(inter_int)
            c = Decimal(c_int)
            div_steps, result = _div_dec_steps(inter, c, rng)

            steps.extend(mul_steps1)
            steps.extend(div_steps)
            expr = f"${_fmt_dec(a)} {times_sym} {_fmt_dec(b)} {div_sym} {_fmt_dec(c)}$"

        else:  # a/b*c
            # Generate b first (divisor), then a = b * quotient
            b = _rand_decimal(rng, int_digits, dp)
            b_int, dp_b = _decimal_to_int(b)
            quotient_int = rng.randint(2, 9)
            a_int = b_int * quotient_int
            a = Decimal(a_int) / Decimal(10 ** dp_b)

            c = _rand_decimal(rng, int_digits, dp)

            div_steps, inter = _div_dec_steps(a, b, rng)
            mul_steps2, result = _mul_dec_steps(inter, c)

            steps.extend(div_steps)
            steps.extend(mul_steps2)
            expr = f"${_fmt_dec(a)} {div_sym} {_fmt_dec(b)} {times_sym} {_fmt_dec(c)}$"

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} {expr}?",
            steps=tuple(steps),
            answer=_fmt_dec(result),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()


# =============================================================================
# 4.10.3 — Decimal PEMDAS Mul First (a + b×c)
# =============================================================================

@GeneratorRegistry.register("decimal_pemdas_mul_first")
class DecimalPemdasMulFirst(ProblemGenerator):
    """Stage 4.10.3: Mixed +×, multiplication evaluated before addition.

    Patterns: a+b*c, a*b+c, a-b*c, a*b-c, and with division in tier 2.
    Scratchpad: evaluate the higher-precedence op first, then substitute back.
    """

    @property
    def stage(self) -> str:
        return "4.10.3"

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

    @property
    def problem_types(self) -> List[str]:
        return ["a+b*c", "a*b+c", "a-b*c", "a*b-c", "a+b/c", "a/b+c", "a-b/c", "a/b-c"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        dp = 1
        int_digits = 1 if difficulty < 0.4 else 2

        tier1_patterns = ["a+b*c", "a*b+c", "a-b*c", "a*b-c"]
        tier2_patterns = tier1_patterns + ["a+b/c", "a/b+c", "a-b/c", "a/b-c"]
        available = tier1_patterns if difficulty < 0.5 else tier2_patterns

        if problem_type not in available:
            problem_type = rng.choice(available)

        times_sym = spin_times(rng)
        div_sym = spin_div(rng)
        steps: List[ReasoningStep] = []

        def _ensure_positive_add(base: Decimal, addend: Decimal, subtract: bool) -> bool:
            """Check subtraction won't go negative."""
            return not subtract or base >= addend

        if problem_type == "a+b*c":
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            mul_steps, product = _mul_dec_steps(b, c)
            steps.extend(mul_steps)
            steps.extend(_add_steps(a, product))
            result = a + product
            expr = f"${_fmt_dec(a)} + {_fmt_dec(b)} {times_sym} {_fmt_dec(c)}$"

        elif problem_type == "a*b+c":
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            mul_steps, product = _mul_dec_steps(a, b)
            steps.extend(mul_steps)
            steps.extend(_add_steps(product, c))
            result = product + c
            expr = f"${_fmt_dec(a)} {times_sym} {_fmt_dec(b)} + {_fmt_dec(c)}$"

        elif problem_type == "a-b*c":
            # Ensure a >= b*c
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            _, product_test = _mul_dec_steps(b, c)
            a_int_min = int(product_test * 10 ** dp) + 1
            a_int_max = a_int_min + 10 ** (int_digits + 1)
            a_int_val = rng.randint(a_int_min, a_int_max)
            dec_part = rng.randint(1, 10 ** dp - 1)
            a = Decimal(f"{a_int_val // 10 ** dp}.{str(dec_part).zfill(dp)}")
            # recompute product properly
            mul_steps, product = _mul_dec_steps(b, c)
            # ensure subtraction is safe
            if a < product:
                a = product + _rand_decimal(rng, 1, dp)
            steps.extend(mul_steps)
            steps.extend(_sub_steps(a, product))
            result = a - product
            expr = f"${_fmt_dec(a)} {SCRATCH_MINUS} {_fmt_dec(b)} {times_sym} {_fmt_dec(c)}$"
            expr = f"${_fmt_dec(a)} - {_fmt_dec(b)} {times_sym} {_fmt_dec(c)}$"

        elif problem_type == "a*b-c":
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            mul_steps, product = _mul_dec_steps(a, b)
            # Ensure product >= c
            c_int, dp_c = _decimal_to_int(product)
            c_max = max(1, c_int - 1)
            c_dec = rng.randint(1, max(1, c_max))
            c = Decimal(c_dec) / Decimal(10 ** dp)
            if product < c:
                c = Decimal(rng.randint(1, max(1, int(product * 10**dp)))) / Decimal(10**dp)
            steps.extend(mul_steps)
            steps.extend(_sub_steps(product, c))
            result = product - c
            expr = f"${_fmt_dec(a)} {times_sym} {_fmt_dec(b)} - {_fmt_dec(c)}$"

        elif problem_type == "a+b/c":
            a = _rand_decimal(rng, int_digits, dp)
            b_int_digits = int_digits
            b = _rand_decimal(rng, b_int_digits, dp)
            # Clean divisor
            b_int, dp_b = _decimal_to_int(b)
            candidates = [i for i in range(2, min(b_int, 15) + 1) if b_int % i == 0]
            if not candidates:
                candidates = [1]
            c_int = rng.choice(candidates)
            c = Decimal(c_int)
            div_steps, quotient = _div_dec_steps(b, c, rng)
            steps.extend(div_steps)
            steps.extend(_add_steps(a, quotient))
            result = a + quotient
            expr = f"${_fmt_dec(a)} + {_fmt_dec(b)} {div_sym} {_fmt_dec(c)}$"

        elif problem_type == "a/b+c":
            # a/b clean, then + c
            b = _rand_decimal(rng, int_digits, dp)
            b_int, dp_b = _decimal_to_int(b)
            quotient_int = rng.randint(2, 9)
            a_int = b_int * quotient_int
            a = Decimal(a_int) / Decimal(10 ** dp_b)
            c = _rand_decimal(rng, int_digits, dp)
            div_steps, quotient = _div_dec_steps(a, b, rng)
            steps.extend(div_steps)
            steps.extend(_add_steps(quotient, c))
            result = quotient + c
            expr = f"${_fmt_dec(a)} {div_sym} {_fmt_dec(b)} + {_fmt_dec(c)}$"

        elif problem_type == "a-b/c":
            b = _rand_decimal(rng, int_digits, dp)
            b_int, dp_b = _decimal_to_int(b)
            candidates = [i for i in range(2, min(b_int, 15) + 1) if b_int % i == 0]
            if not candidates:
                candidates = [1]
            c_int = rng.choice(candidates)
            c = Decimal(c_int)
            div_steps, quotient = _div_dec_steps(b, c, rng)
            # a >= quotient
            a = quotient + _rand_decimal(rng, int_digits, dp)
            steps.extend(div_steps)
            steps.extend(_sub_steps(a, quotient))
            result = a - quotient
            expr = f"${_fmt_dec(a)} - {_fmt_dec(b)} {div_sym} {_fmt_dec(c)}$"

        else:  # a/b-c
            b = _rand_decimal(rng, int_digits, dp)
            b_int, dp_b = _decimal_to_int(b)
            quotient_int = rng.randint(3, 12)
            a_int = b_int * quotient_int
            a = Decimal(a_int) / Decimal(10 ** dp_b)
            div_steps, quotient = _div_dec_steps(a, b, rng)
            q_scaled = max(1, int(quotient * 10**dp))
            c = Decimal(rng.randint(1, q_scaled)) / Decimal(10**dp)
            steps.extend(div_steps)
            steps.extend(_sub_steps(quotient, c))
            result = quotient - c
            expr = f"${_fmt_dec(a)} {div_sym} {_fmt_dec(b)} - {_fmt_dec(c)}$"

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} {expr}?",
            steps=tuple(steps),
            answer=_fmt_dec(result),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()


# =============================================================================
# 4.10.4 — Decimal PEMDAS Parentheses
# =============================================================================

@GeneratorRegistry.register("decimal_pemdas_parens")
class DecimalPemdasParens(ProblemGenerator):
    """Stage 4.10.4: Parentheses override standard precedence.

    Patterns: (a+b)*c, a*(b+c), (a-b)*c, a*(b-c), (a+b)/c, a/(b+c), (a-b)/c
    Scratchpad: evaluate inner expression first, then substitute.
    """

    @property
    def stage(self) -> str:
        return "4.10.4"

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

    @property
    def problem_types(self) -> List[str]:
        return ["(a+b)*c", "a*(b+c)", "(a-b)*c", "a*(b-c)",
                "(a+b)/c", "a/(b+c)", "(a-b)/c"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        dp = 1
        int_digits = 1 if difficulty < 0.4 else 2

        tier1 = ["(a+b)*c", "a*(b+c)", "(a-b)*c", "a*(b-c)"]
        tier2 = tier1 + ["(a+b)/c", "a/(b+c)", "(a-b)/c"]
        tier3 = tier2 + ["a+b*c", "a*b+c", "a-b*c"]

        if difficulty < 0.4:
            available = tier1
        elif difficulty < 0.7:
            available = tier2
        else:
            available = tier3

        if problem_type not in available:
            problem_type = rng.choice(available)

        times_sym = spin_times(rng)
        div_sym = spin_div(rng)
        steps: List[ReasoningStep] = []

        # Handle patterns without parens (tier 3 review)
        if problem_type in ["a+b*c", "a*b+c", "a-b*c"]:
            # Delegate to mul_first logic inline
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            if problem_type == "a+b*c":
                mul_steps, product = _mul_dec_steps(b, c)
                steps.extend(mul_steps)
                steps.extend(_add_steps(a, product))
                result = a + product
                expr = f"${_fmt_dec(a)} + {_fmt_dec(b)} {times_sym} {_fmt_dec(c)}$"
            elif problem_type == "a*b+c":
                mul_steps, product = _mul_dec_steps(a, b)
                steps.extend(mul_steps)
                steps.extend(_add_steps(product, c))
                result = product + c
                expr = f"${_fmt_dec(a)} {times_sym} {_fmt_dec(b)} + {_fmt_dec(c)}$"
            else:  # a-b*c
                mul_steps, product = _mul_dec_steps(b, c)
                # ensure a >= product
                _guard = 0
                while a < product:
                    _guard += 1
                    a = _rand_decimal(rng, int_digits + max(1, _guard // 5), dp)
                steps.extend(mul_steps)
                steps.extend(_sub_steps(a, product))
                result = a - product
                expr = f"${_fmt_dec(a)} - {_fmt_dec(b)} {times_sym} {_fmt_dec(c)}$"

            return Problem(
                question_template=f"{{{{COMPUTE_QUERY}}}} {expr}?",
                steps=tuple(steps),
                answer=_fmt_dec(result),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
                numeric_answer=float(result),
            )

        # Parentheses patterns
        if problem_type == "(a+b)*c":
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            inner_steps = _add_steps(a, b)
            inner = a + b
            steps.extend(inner_steps)
            mul_steps, result = _mul_dec_steps(inner, c)
            steps.extend(mul_steps)
            expr = f"$({_fmt_dec(a)} + {_fmt_dec(b)}) {times_sym} {_fmt_dec(c)}$"

        elif problem_type == "a*(b+c)":
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            a = _rand_decimal(rng, int_digits, dp)
            inner_steps = _add_steps(b, c)
            inner = b + c
            steps.extend(inner_steps)
            mul_steps, result = _mul_dec_steps(a, inner)
            steps.extend(mul_steps)
            expr = f"${_fmt_dec(a)} {times_sym} ({_fmt_dec(b)} + {_fmt_dec(c)})$"

        elif problem_type == "(a-b)*c":
            b = _rand_decimal(rng, int_digits, dp)
            a = b + _rand_decimal(rng, int_digits, dp)  # ensure a > b
            c = _rand_decimal(rng, int_digits, dp)
            inner_steps = _sub_steps(a, b)
            inner = a - b
            steps.extend(inner_steps)
            mul_steps, result = _mul_dec_steps(inner, c)
            steps.extend(mul_steps)
            expr = f"$({_fmt_dec(a)} - {_fmt_dec(b)}) {times_sym} {_fmt_dec(c)}$"

        elif problem_type == "a*(b-c)":
            c = _rand_decimal(rng, int_digits, dp)
            b = c + _rand_decimal(rng, int_digits, dp)  # ensure b > c
            a = _rand_decimal(rng, int_digits, dp)
            inner_steps = _sub_steps(b, c)
            inner = b - c
            steps.extend(inner_steps)
            mul_steps, result = _mul_dec_steps(a, inner)
            steps.extend(mul_steps)
            expr = f"${_fmt_dec(a)} {times_sym} ({_fmt_dec(b)} - {_fmt_dec(c)})$"

        elif problem_type == "(a+b)/c":
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            inner = a + b
            inner_steps = _add_steps(a, b)
            # Find clean divisor of inner
            inner_int, inner_dp_val = _decimal_to_int(inner)
            candidates = [i for i in range(2, min(inner_int, 20) + 1) if inner_int % i == 0]
            if not candidates:
                candidates = [1]
            c_int = rng.choice(candidates)
            c = Decimal(c_int)
            steps.extend(inner_steps)
            div_steps, result = _div_dec_steps(inner, c, rng)
            steps.extend(div_steps)
            expr = f"$({_fmt_dec(a)} + {_fmt_dec(b)}) {div_sym} {_fmt_dec(c)}$"

        elif problem_type == "a/(b+c)":
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            inner = b + c
            inner_steps = _add_steps(b, c)
            # a must be clean multiple of inner
            inner_int, inner_dp_val = _decimal_to_int(inner)
            quotient_int = rng.randint(2, 8)
            a_int = inner_int * quotient_int
            a = Decimal(a_int) / Decimal(10 ** inner_dp_val)
            steps.extend(inner_steps)
            div_steps, result = _div_dec_steps(a, inner, rng)
            steps.extend(div_steps)
            expr = f"${_fmt_dec(a)} {div_sym} ({_fmt_dec(b)} + {_fmt_dec(c)})$"

        else:  # (a-b)/c
            b = _rand_decimal(rng, int_digits, dp)
            a = b + _rand_decimal(rng, int_digits, dp)
            inner = a - b
            inner_steps = _sub_steps(a, b)
            # Clean divisor of inner
            inner_int, inner_dp_val = _decimal_to_int(inner)
            candidates = [i for i in range(2, min(inner_int, 20) + 1) if inner_int % i == 0]
            if not candidates:
                candidates = [1]
            c_int = rng.choice(candidates)
            c = Decimal(c_int)
            steps.extend(inner_steps)
            div_steps, result = _div_dec_steps(inner, c, rng)
            steps.extend(div_steps)
            expr = f"$({_fmt_dec(a)} - {_fmt_dec(b)}) {div_sym} {_fmt_dec(c)}$"

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} {expr}?",
            steps=tuple(steps),
            answer=_fmt_dec(result),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()


# =============================================================================
# 4.10.5 — Decimal PEMDAS 3-op Full
# =============================================================================
#
# _DIVISOR_POOL_NOTE_4_10_5 (D-13, 2026-08-01). Two instance defects lived in
# the `(a+b*c)/d` branch, both fixed by how `d` is constructed. Do not revert
# either without re-reading `tests/generators/test_token_budget_repair.py`.
#
# 1. `d = Decimal(f"{d_int}.{'0' * dp}")` built the divisor as a 1-dp value —
#    Decimal("19.0"), NOT Decimal(19) — even though `_fmt_dec` strips the
#    trailing zero, so the question always rendered a bare integer. Value
#    identical, scale not: `_div_dec_steps` branches on `dp_v > 0` and emitted a
#    `shift:` line normalising `3,337.54 ÷ 19.0` to `33,375.4 ÷ 190` for a
#    divisor the question showed as `19`. That cost the shift line AND one extra
#    digit in every operand of every `divide:` line beneath it. Measured at
#    difficulty 1.0: this ONE representation bug was the entire 4.10.5 overflow.
#    Worst-of-400 536 -> 471, 10/400 over the 512 ceiling -> 0/400. No
#    derivation line was cut: with an exact integer divisor there is nothing to
#    normalise, so the step is not applicable rather than removed. The sibling
#    `(a+b)/c+d` branch already built its divisor as `Decimal(c_int)`; this
#    branch was the outlier.
#
# 2. The candidate pool `range(2, min(inner_int, 20) + 1)` fell back to `[1]`
#    when nothing in [2,20] divided the intermediate — 10.9% of this pattern's
#    draws, 1.4% of the stage. `x ÷ 1` renders a full long division whose every
#    line is `n ÷ 1 = n`, and makes the answer a verbatim copy of the preceding
#    `result:` line, under 10-15x answer weighting. Widening the search band
#    does NOT fix this and was measured before being rejected: at [2,200] plus
#    a `_smallest_divisor_ge2` backstop, a prime intermediate renders
#    `(96.2 + 23.1 × 94.3) ÷ 227,453` with the answer `0.01`, and the modal
#    answer share went 0.08% -> 0.55%. One degenerate class traded for another.
#    `_pick_addend_and_exact_divisor` builds the pool the other way round —
#    divisor first, then `a` from the values that make the intermediate
#    divisible by it — which has a solution for every product and so needs no
#    fallback at all. Divisor share is now spread over all of 2..20 instead of
#    26.5% on `d=2`, and the answer distribution is unchanged from the
#    unrepaired stage (4,000 draws: 3,916 -> 3,917 distinct, entropy 11.922 ->
#    11.923 bits, modal 0.08%, copy 0.07%).
# =============================================================================

@GeneratorRegistry.register("decimal_pemdas_3op_full")
class DecimalPemdas3OpFull(ProblemGenerator):
    """Stage 4.10.5: Full PEMDAS, 3-4 operands, larger integer digits.

    Patterns span all precedence levels with and without parentheses.
    Evaluates in correct order; scratchpad shows each sub-op.
    """

    @property
    def stage(self) -> str:
        return "4.10.5"

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

    @property
    def problem_types(self) -> List[str]:
        return [
            "a+b*c-d", "a*(b+c)-d", "(a+b)*(c-d)",
            "a*b+c*d", "a/b+c*d", "(a+b)/c+d",
            "a*(b-c/d)", "(a+b*c)/d",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        dp = 1
        int_digits = 2

        tier1 = ["a+b*c-d", "a*(b+c)-d", "(a+b)*(c-d)", "a*b+c*d"]
        tier2 = tier1 + ["a/b+c*d", "(a+b)/c+d"]
        tier3 = tier2 + ["a*(b-c/d)", "(a+b*c)/d"]

        if difficulty < 0.4:
            available = tier1
        elif difficulty < 0.7:
            available = tier2
        else:
            available = tier3

        if problem_type not in available:
            problem_type = rng.choice(available)

        times_sym = spin_times(rng)
        div_sym = spin_div(rng)
        steps: List[ReasoningStep] = []

        if problem_type == "a+b*c-d":
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            mul_steps, product = _mul_dec_steps(b, c)
            inter = a + product
            inter_scaled = max(1, int(inter * 10**dp))
            d = Decimal(rng.randint(1, inter_scaled)) / Decimal(10**dp)
            steps.extend(mul_steps)
            steps.extend(_add_steps(a, product))
            steps.extend(_sub_steps(inter, d))
            result = inter - d
            expr = f"${_fmt_dec(a)} + {_fmt_dec(b)} {times_sym} {_fmt_dec(c)} - {_fmt_dec(d)}$"

        elif problem_type == "a*(b+c)-d":
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            inner = b + c
            inner_steps = _add_steps(b, c)
            a = _rand_decimal(rng, int_digits, dp)
            mul_steps, product = _mul_dec_steps(a, inner)
            prod_scaled = max(1, int(product * 10**dp))
            d = Decimal(rng.randint(1, prod_scaled)) / Decimal(10**dp)
            steps.extend(inner_steps)
            steps.extend(mul_steps)
            steps.extend(_sub_steps(product, d))
            result = product - d
            expr = f"${_fmt_dec(a)} {times_sym} ({_fmt_dec(b)} + {_fmt_dec(c)}) - {_fmt_dec(d)}$"

        elif problem_type == "(a+b)*(c-d)":
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            d = _rand_decimal(rng, int_digits, dp)
            c = d + _rand_decimal(rng, int_digits, dp)  # ensure c > d
            inner1 = a + b
            inner2 = c - d
            steps.extend(_add_steps(a, b))
            steps.extend(_sub_steps(c, d))
            mul_steps, result = _mul_dec_steps(inner1, inner2)
            steps.extend(mul_steps)
            expr = f"$({_fmt_dec(a)} + {_fmt_dec(b)}) {times_sym} ({_fmt_dec(c)} - {_fmt_dec(d)})$"

        elif problem_type == "a*b+c*d":
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            d = _rand_decimal(rng, int_digits, dp)
            mul_steps1, product1 = _mul_dec_steps(a, b)
            mul_steps2, product2 = _mul_dec_steps(c, d)
            steps.extend(mul_steps1)
            steps.extend(mul_steps2)
            steps.extend(_add_steps(product1, product2))
            result = product1 + product2
            expr = f"${_fmt_dec(a)} {times_sym} {_fmt_dec(b)} + {_fmt_dec(c)} {times_sym} {_fmt_dec(d)}$"

        elif problem_type == "a/b+c*d":
            b = _rand_decimal(rng, int_digits, dp)
            b_int, dp_b = _decimal_to_int(b)
            quotient_int = rng.randint(2, 8)
            a_int = b_int * quotient_int
            a = Decimal(a_int) / Decimal(10 ** dp_b)
            c = _rand_decimal(rng, int_digits, dp)
            d = _rand_decimal(rng, int_digits, dp)
            div_steps, quotient = _div_dec_steps(a, b, rng)
            mul_steps, product = _mul_dec_steps(c, d)
            steps.extend(div_steps)
            steps.extend(mul_steps)
            steps.extend(_add_steps(quotient, product))
            result = quotient + product
            expr = f"${_fmt_dec(a)} {div_sym} {_fmt_dec(b)} + {_fmt_dec(c)} {times_sym} {_fmt_dec(d)}$"

        elif problem_type == "(a+b)/c+d":
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            inner = a + b
            inner_int, inner_dp_val = _decimal_to_int(inner)
            candidates = [i for i in range(2, min(inner_int, 20) + 1) if inner_int % i == 0]
            if not candidates:
                candidates = [1]
            c_int = rng.choice(candidates)
            c = Decimal(c_int)
            d = _rand_decimal(rng, int_digits, dp)
            steps.extend(_add_steps(a, b))
            div_steps, quotient = _div_dec_steps(inner, c, rng)
            steps.extend(div_steps)
            steps.extend(_add_steps(quotient, d))
            result = quotient + d
            expr = f"$({_fmt_dec(a)} + {_fmt_dec(b)}) {div_sym} {_fmt_dec(c)} + {_fmt_dec(d)}$"

        elif problem_type == "a*(b-c/d)":
            d = _rand_decimal(rng, int_digits, dp)
            d_int, dp_d = _decimal_to_int(d)
            quotient_int = rng.randint(2, 8)
            c_int = d_int * quotient_int
            c = Decimal(c_int) / Decimal(10 ** dp_d)
            div_steps, quotient = _div_dec_steps(c, d, rng)
            b = quotient + _rand_decimal(rng, int_digits, dp)  # b > quotient
            a = _rand_decimal(rng, int_digits, dp)
            inner_steps = _sub_steps(b, quotient)
            inner = b - quotient
            mul_steps, result = _mul_dec_steps(a, inner)
            steps.extend(div_steps)
            steps.extend(inner_steps)
            steps.extend(mul_steps)
            expr = f"${_fmt_dec(a)} {times_sym} ({_fmt_dec(b)} - {_fmt_dec(c)} {div_sym} {_fmt_dec(d)})$"

        else:  # (a+b*c)/d
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            mul_steps, product = _mul_dec_steps(b, c)
            # `a` and the divisor are chosen together so the long division
            # terminates and `d` is never degenerate. See
            # _DIVISOR_POOL_NOTE_4_10_5.
            a, d_int = _pick_addend_and_exact_divisor(product, rng, int_digits, dp)
            inner = a + product
            inner_steps = _add_steps(a, product)
            d = Decimal(d_int)
            steps.extend(mul_steps)
            steps.extend(inner_steps)
            div_steps, result = _div_dec_steps(inner, d, rng)
            steps.extend(div_steps)
            expr = f"$({_fmt_dec(a)} + {_fmt_dec(b)} {times_sym} {_fmt_dec(c)}) {div_sym} {_fmt_dec(d)}$"

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} {expr}?",
            steps=tuple(steps),
            answer=_fmt_dec(result),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()


# =============================================================================
# Sign-rule helpers for negatives
# =============================================================================

def _sign_label(positive: bool) -> str:
    """Return (+) or (−) for scratchpad sign notation."""
    return "(+)" if positive else "(−)"


def _add_sign_rule(sign_a: bool, sign_b: bool, op: str) -> Tuple[str, bool]:
    """Compute the sign transformation for a signed add/sub operation.

    Args:
        sign_a: True if a is positive.
        sign_b: True if b is positive.
        op: "add" or "sub".

    Returns:
        (rule_str, result_positive)
        rule_str is the symbolic annotation like "(−) + (+) → 7.8 − 3.5"
        result_positive: sign of the result.

    The returned rule_str is a template — caller fills in the expression part.
    """
    if op == "add":
        # Real operation = sign_a + sign_b*val
        if sign_a and sign_b:
            return "(+) + (+)", True
        elif sign_a and not sign_b:
            return "(+) + (−)", None  # caller determines
        elif not sign_a and sign_b:
            return "(−) + (+)", None
        else:
            return "(−) + (−)", False
    else:  # sub
        # a - b = a + (-b)
        if sign_a and sign_b:
            return "(+) − (+)", None
        elif sign_a and not sign_b:
            return "(+) − (−)", True
        elif not sign_a and sign_b:
            return "(−) − (+)", False
        else:
            return "(−) − (−)", None


def _neg_add_sub_steps(
    a: Decimal, b: Decimal, sign_a: bool, sign_b: bool, op: str
) -> Tuple[List[ReasoningStep], Decimal]:
    """Generate scratchpad steps for signed decimal addition/subtraction.

    The sign rule is shown first, then the integer-reduction.

    Args:
        a, b: Absolute values (positive decimals).
        sign_a, sign_b: Signs of the operands.
        op: "add" or "sub".

    Returns:
        (steps, result) — result is a signed Decimal.
    """
    steps: List[ReasoningStep] = []
    sa = _sign_label(sign_a)
    sb = _sign_label(sign_b)

    # Effective signed values
    va = a if sign_a else -a
    vb = b if sign_b else -b

    if op == "add":
        effective_op_sign = "+"
        result = va + vb
    else:
        effective_op_sign = "−"
        result = va - vb

    # Determine the concrete integer-reduction to show
    # We reduce to absolute values and show the operation
    abs_result = abs(result)
    result_positive = result >= 0

    op_sym = "+" if effective_op_sign == "+" else SCRATCH_MINUS

    if op == "add":
        if sign_a and sign_b:
            # (+) + (+) → plain addition
            rule = f"$(+) + (+) {SCRATCH_ARROW} {_fmt_dec(a)} + {_fmt_dec(b)}$"
            steps.append(ReasoningStep(content=rule, operation="sign_rule"))
            steps.extend(_add_steps(a, b))
        elif sign_a and not sign_b:
            # (+) + (−) → subtract smaller from larger
            if a >= b:
                rule = f"$(+) + (−) {SCRATCH_ARROW} {_fmt_dec(a)} {SCRATCH_MINUS} {_fmt_dec(b)}$"
                steps.append(ReasoningStep(content=rule, operation="sign_rule"))
                steps.extend(_sub_steps(a, b))
            else:
                rule = f"$(+) + (−) {SCRATCH_ARROW} {SCRATCH_MINUS}({_fmt_dec(b)} {SCRATCH_MINUS} {_fmt_dec(a)})$"
                steps.append(ReasoningStep(content=rule, operation="sign_rule"))
                steps.extend(_sub_steps(b, a))
                if abs_result > 0:
                    steps.append(ReasoningStep(content=f"${SCRATCH_ARROW} {SCRATCH_MINUS}{_fmt_dec(abs_result)}$", operation="sign_apply"))
        elif not sign_a and sign_b:
            # (−) + (+) → subtract smaller from larger
            if b >= a:
                rule = f"$(−) + (+) {SCRATCH_ARROW} {_fmt_dec(b)} {SCRATCH_MINUS} {_fmt_dec(a)}$"
                steps.append(ReasoningStep(content=rule, operation="sign_rule"))
                steps.extend(_sub_steps(b, a))
            else:
                rule = f"$(−) + (+) {SCRATCH_ARROW} {SCRATCH_MINUS}({_fmt_dec(a)} {SCRATCH_MINUS} {_fmt_dec(b)})$"
                steps.append(ReasoningStep(content=rule, operation="sign_rule"))
                steps.extend(_sub_steps(a, b))
                if abs_result > 0:
                    steps.append(ReasoningStep(content=f"${SCRATCH_ARROW} {SCRATCH_MINUS}{_fmt_dec(abs_result)}$", operation="sign_apply"))
        else:
            # (−) + (−) → −(a + b)
            rule = f"$(−) + (−) {SCRATCH_ARROW} {SCRATCH_MINUS}({_fmt_dec(a)} + {_fmt_dec(b)})$"
            steps.append(ReasoningStep(content=rule, operation="sign_rule"))
            steps.extend(_add_steps(a, b))
            steps.append(ReasoningStep(content=f"${SCRATCH_ARROW} {SCRATCH_MINUS}{_fmt_dec(a + b)}$", operation="sign_apply"))
    else:  # subtraction: va − vb
        if sign_a and sign_b:
            # (+) − (+) → depends on magnitude
            if a >= b:
                rule = f"$(+) {SCRATCH_MINUS} (+) {SCRATCH_ARROW} {_fmt_dec(a)} {SCRATCH_MINUS} {_fmt_dec(b)}$"
                steps.append(ReasoningStep(content=rule, operation="sign_rule"))
                steps.extend(_sub_steps(a, b))
            else:
                rule = f"$(+) {SCRATCH_MINUS} (+) {SCRATCH_ARROW} {SCRATCH_MINUS}({_fmt_dec(b)} {SCRATCH_MINUS} {_fmt_dec(a)})$"
                steps.append(ReasoningStep(content=rule, operation="sign_rule"))
                steps.extend(_sub_steps(b, a))
                if abs_result > 0:
                    steps.append(ReasoningStep(content=f"${SCRATCH_ARROW} {SCRATCH_MINUS}{_fmt_dec(abs_result)}$", operation="sign_apply"))
        elif sign_a and not sign_b:
            # (+) − (−) = (+) + (+) = positive
            rule = f"$(+) {SCRATCH_MINUS} (−) {SCRATCH_ARROW} {_fmt_dec(a)} + {_fmt_dec(b)}$"
            steps.append(ReasoningStep(content=rule, operation="sign_rule"))
            steps.extend(_add_steps(a, b))
        elif not sign_a and sign_b:
            # (−) − (+) = −(a + b)
            rule = f"$(−) {SCRATCH_MINUS} (+) {SCRATCH_ARROW} {SCRATCH_MINUS}({_fmt_dec(a)} + {_fmt_dec(b)})$"
            steps.append(ReasoningStep(content=rule, operation="sign_rule"))
            steps.extend(_add_steps(a, b))
            steps.append(ReasoningStep(content=f"${SCRATCH_ARROW} {SCRATCH_MINUS}{_fmt_dec(a + b)}$", operation="sign_apply"))
        else:
            # (−) − (−) = (−) + (+) → reduce to signed add
            if b >= a:
                rule = f"$(−) {SCRATCH_MINUS} (−) {SCRATCH_ARROW} {_fmt_dec(b)} {SCRATCH_MINUS} {_fmt_dec(a)}$"
                steps.append(ReasoningStep(content=rule, operation="sign_rule"))
                steps.extend(_sub_steps(b, a))
            else:
                rule = f"$(−) {SCRATCH_MINUS} (−) {SCRATCH_ARROW} {SCRATCH_MINUS}({_fmt_dec(a)} {SCRATCH_MINUS} {_fmt_dec(b)})$"
                steps.append(ReasoningStep(content=rule, operation="sign_rule"))
                steps.extend(_sub_steps(a, b))
                if abs_result > 0:
                    steps.append(ReasoningStep(content=f"${SCRATCH_ARROW} {SCRATCH_MINUS}{_fmt_dec(abs_result)}$", operation="sign_apply"))

    return steps, result


def _neg_mul_div_steps(
    a: Decimal, b: Decimal, sign_a: bool, sign_b: bool, op: str
) -> Tuple[List[ReasoningStep], Decimal]:
    """Generate scratchpad steps for signed decimal multiplication/division.

    Args:
        a, b: Absolute values (positive).
        sign_a, sign_b: Signs.
        op: "mul" or "div".

    Returns:
        (steps, result) — signed result.
    """
    same_sign = sign_a == sign_b
    result_positive = same_sign

    sa = _sign_label(sign_a)
    sb = _sign_label(sign_b)

    sign_sym = "(+)" if result_positive else "(−)"

    steps: List[ReasoningStep] = []

    if op == "mul":
        op_arrow = f"${sa} {SCRATCH_TIMES} {sb} {SCRATCH_ARROW} {sign_sym}$"
        steps.append(ReasoningStep(content=op_arrow, operation="sign_rule"))
        mul_steps, abs_result = _mul_dec_steps(a, b)
        steps.extend(mul_steps)
        if not result_positive and abs_result != 0:
            steps.append(
                ReasoningStep(content=f"${SCRATCH_ARROW} {SCRATCH_MINUS}{_fmt_dec(abs_result)}$", operation="sign_apply")
            )
        result = abs_result if result_positive else -abs_result
    else:  # div
        op_arrow = f"${sa} {SCRATCH_DIV} {sb} {SCRATCH_ARROW} {sign_sym}$"
        steps.append(ReasoningStep(content=op_arrow, operation="sign_rule"))
        div_steps, abs_result = _div_dec_steps(a, b, random.Random())
        steps.extend(div_steps)
        if not result_positive and abs_result != 0:
            steps.append(
                ReasoningStep(content=f"${SCRATCH_ARROW} {SCRATCH_MINUS}{_fmt_dec(abs_result)}$", operation="sign_apply")
            )
        result = abs_result if result_positive else -abs_result

    return steps, result


def _pick_signs(rng: random.Random, sign_combos: List[str]) -> Tuple[bool, bool]:
    """Pick random sign pair from config sign_combos list."""
    combo = rng.choice(sign_combos)
    sign_map = {
        "pos_pos": (True, True),
        "pos_neg": (True, False),
        "neg_pos": (False, True),
        "neg_neg": (False, False),
    }
    return sign_map.get(combo, (True, False))


def _fmt_signed(val: Decimal, positive: bool) -> str:
    """Format a decimal with optional leading minus sign."""
    s = _fmt_dec(val)
    return s if positive else f"{SCRATCH_MINUS}{s}"


# =============================================================================
# 4.11.1 — Negative Decimal Add/Sub
# =============================================================================

@GeneratorRegistry.register("decimal_negative_add_sub")
class DecimalNegativeAddSub(ProblemGenerator):
    """Stage 4.11.1: Addition and subtraction with negative decimals.

    Sign rule shown first as symbolic transformation, then integer-reduction.
    At least one operand is negative (configured by sign_combos in tier params).
    """

    @property
    def stage(self) -> str:
        return "4.11.1"

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

    @property
    def problem_types(self) -> List[str]:
        return ["add", "sub"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        from olympiad_data.generators.config.decimal_stages.negative import (
            DECIMAL_NEG_ADD_SUB_4_11_1_CONFIG,
        )
        params = DECIMAL_NEG_ADD_SUB_4_11_1_CONFIG.get_params_for_difficulty(difficulty)

        dp_a = params.get("dp_a", params.get("dp_a_min", 1))
        dp_b = params.get("dp_b", params.get("dp_b_min", 1))
        if "dp_a_max" in params:
            dp_a = rng.randint(params.get("dp_a_min", 1), params.get("dp_a_max", 2))
        if "dp_b_max" in params:
            dp_b = rng.randint(params.get("dp_b_min", 1), params.get("dp_b_max", 2))

        int_digits = params.get("int_digits_max", 2)
        sign_combos = params.get("sign_combos", ["pos_neg", "neg_pos"])
        operations = params.get("operations", ["add"])

        op = rng.choice(operations) if problem_type not in operations else problem_type
        if op not in ["add", "sub"]:
            op = "add"

        sign_a, sign_b = _pick_signs(rng, sign_combos)

        # At least one must be negative for this stage
        if sign_a and sign_b and "pos_pos" not in sign_combos:
            sign_a = False  # force

        a = _rand_decimal(rng, int_digits, dp_a)
        b = _rand_decimal(rng, int_digits, dp_b)

        steps, result = _neg_add_sub_steps(a, b, sign_a, sign_b, op)

        # Question expression
        a_q = _fmt_dec(a) if sign_a else f"-{_fmt_dec(a)}"
        if op == "add":
            b_q = _fmt_dec(b) if sign_b else f"(-{_fmt_dec(b)})"
            sym = spin_plus(rng)
        else:
            b_q = _fmt_dec(b) if sign_b else f"(-{_fmt_dec(b)})"
            sym = spin_minus(rng)
        expr = f"${a_q} {sym} {b_q}$"

        result_str = _fmt_dec(result)
        if result < 0:
            result_str = f"-{_fmt_dec(abs(result))}"

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} {expr}?",
            steps=tuple(steps),
            answer=result_str,
            stage=self.stage,
            domain=self.domain,
            problem_type=op,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()


# =============================================================================
# 4.11.2 — Negative Decimal Mul/Div
# =============================================================================

@GeneratorRegistry.register("decimal_negative_mul_div")
class DecimalNegativeMulDiv(ProblemGenerator):
    """Stage 4.11.2: Multiplication and division with negative decimals.

    (−) × (−) → (+), (−) × (+) → (−), etc.
    Sign rule shown first, then integer-reduction.
    Division always yields clean results.
    """

    @property
    def stage(self) -> str:
        return "4.11.2"

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

    @property
    def problem_types(self) -> List[str]:
        return ["mul", "div"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        from olympiad_data.generators.config.decimal_stages.negative import (
            DECIMAL_NEG_MUL_DIV_4_11_2_CONFIG,
        )
        params = DECIMAL_NEG_MUL_DIV_4_11_2_CONFIG.get_params_for_difficulty(difficulty)

        dp_a = params.get("dp_a", params.get("dp_a_min", 1))
        dp_b = params.get("dp_b", params.get("dp_b_min", 1))
        if "dp_a_max" in params:
            dp_a = rng.randint(params.get("dp_a_min", 1), params.get("dp_a_max", 2))
        if "dp_b_max" in params:
            dp_b = rng.randint(params.get("dp_b_min", 1), params.get("dp_b_max", 2))

        int_digits = params.get("int_digits_max", 2)
        sign_combos = params.get("sign_combos", ["pos_neg", "neg_pos"])
        operations = params.get("operations", ["mul"])

        op = rng.choice(operations) if problem_type not in operations else problem_type
        if op not in ["mul", "div"]:
            op = "mul"

        sign_a, sign_b = _pick_signs(rng, sign_combos)

        times_sym = spin_times(rng)
        div_sym = spin_div(rng)

        if op == "mul":
            a = _rand_decimal(rng, int_digits, dp_a)
            b = _rand_decimal(rng, int_digits, dp_b)
            steps, result = _neg_mul_div_steps(a, b, sign_a, sign_b, "mul")
            a_q = _fmt_dec(a) if sign_a else f"-{_fmt_dec(a)}"
            b_q = _fmt_dec(b) if sign_b else f"(-{_fmt_dec(b)})"
            expr = f"${a_q} {times_sym} {b_q}$"
        else:  # div — ensure clean result
            # Generate b (divisor), then a = b * integer_quotient
            int_d = max(1, int_digits - 1)
            b = _rand_decimal(rng, max(1, int_d), dp_b)
            b_int, dp_b_actual = _decimal_to_int(b)
            quotient_int = rng.randint(2, 9)
            a_int = b_int * quotient_int
            a = Decimal(a_int) / Decimal(10 ** dp_b_actual)
            div_steps, abs_result = _div_dec_steps(a, b, rng)
            same_sign = sign_a == sign_b
            result_positive = same_sign
            sa = _sign_label(sign_a)
            sb = _sign_label(sign_b)
            sign_sym = "(+)" if result_positive else "(−)"
            rule_step = ReasoningStep(
                content=f"${sa} {SCRATCH_DIV} {sb} {SCRATCH_ARROW} {sign_sym}$",
                operation="sign_rule"
            )
            steps = [rule_step] + div_steps
            if not result_positive and abs_result != 0:
                steps.append(
                    ReasoningStep(content=f"${SCRATCH_ARROW} {SCRATCH_MINUS}{_fmt_dec(abs_result)}$", operation="sign_apply")
                )
            result = abs_result if result_positive else -abs_result
            a_q = _fmt_dec(a) if sign_a else f"-{_fmt_dec(a)}"
            b_q = _fmt_dec(b) if sign_b else f"(-{_fmt_dec(b)})"
            expr = f"${a_q} {div_sym} {b_q}$"

        result_str = _fmt_dec(result) if result >= 0 else f"-{_fmt_dec(abs(result))}"

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} {expr}?",
            steps=tuple(steps),
            answer=result_str,
            stage=self.stage,
            domain=self.domain,
            problem_type=op,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()


# =============================================================================
# 4.11.3 — Negative Decimal PEMDAS
# =============================================================================

@GeneratorRegistry.register("decimal_negative_pemdas")
class DecimalNegativePemdas(ProblemGenerator):
    """Stage 4.11.3: Full PEMDAS with negative decimals.

    Combines sign rules from 4.11.1/4.11.2 with precedence rules from 4.10.x.
    Capstone of the decimal curriculum.
    """

    @property
    def stage(self) -> str:
        return "4.11.3"

    @property
    def domain(self) -> Domain:
        return Domain.DECIMALS

    @property
    def problem_types(self) -> List[str]:
        return [
            "a+b", "a-b",                    # tier 1: simple add/sub with negatives
            "a+b*c", "a*b+c", "a-b*c", "(a+b)*c",  # tier 2: PEMDAS + negatives
            "a+b*c-d", "a*(b+c)-d", "(a+b)*(c-d)", "a*b+c*d", "(a-b)/c+d", "-(a+b)*c",  # tier 3
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        from olympiad_data.generators.config.decimal_stages.negative import (
            DECIMAL_NEG_MIXED_4_11_3_CONFIG,
        )
        params = DECIMAL_NEG_MIXED_4_11_3_CONFIG.get_params_for_difficulty(difficulty)

        dp = params.get("max_dp", 1)
        int_digits = params.get("max_int_digits", 2)
        sign_combos = params.get("sign_combos", ["pos_neg", "neg_pos"])
        patterns = params.get("patterns", ["a+b", "a-b"])

        if problem_type not in patterns:
            problem_type = rng.choice(patterns)

        times_sym = spin_times(rng)
        div_sym = spin_div(rng)
        steps: List[ReasoningStep] = []

        # ── Tier 1: simple add/sub ──
        if problem_type in ["a+b", "a-b"]:
            sign_a, sign_b = _pick_signs(rng, sign_combos)
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            op = "add" if problem_type == "a+b" else "sub"
            steps_neg, result = _neg_add_sub_steps(a, b, sign_a, sign_b, op)
            steps.extend(steps_neg)
            a_q = _fmt_dec(a) if sign_a else f"-{_fmt_dec(a)}"
            b_q = _fmt_dec(b) if sign_b else f"(-{_fmt_dec(b)})"
            sym = "+" if problem_type == "a+b" else "-"
            expr = f"${a_q} {sym} {b_q}$"

        # ── Tier 2: PEMDAS + negatives ──
        elif problem_type == "a+b*c":
            sign_a, sign_b = _pick_signs(rng, sign_combos)
            sign_c = rng.choice([True, False])
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            # Mul first: b*c with signs
            mul_steps, product = _neg_mul_div_steps(b, c, sign_b, sign_c, "mul")
            steps.extend(mul_steps)
            # Then add a + product
            prod_positive = (product >= 0)
            add_steps_neg, result = _neg_add_sub_steps(a, abs(product), sign_a, prod_positive, "add")
            steps.extend(add_steps_neg)
            a_q = _fmt_dec(a) if sign_a else f"-{_fmt_dec(a)}"
            b_q = _fmt_dec(b) if sign_b else f"-{_fmt_dec(b)}"
            c_q = _fmt_dec(c) if sign_c else f"(-{_fmt_dec(c)})"
            expr = f"${a_q} + {b_q} {times_sym} {c_q}$"

        elif problem_type == "a*b+c":
            sign_a, sign_b = _pick_signs(rng, sign_combos)
            sign_c = rng.choice([True, False])
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            mul_steps, product = _neg_mul_div_steps(a, b, sign_a, sign_b, "mul")
            steps.extend(mul_steps)
            prod_positive = (product >= 0)
            add_steps_neg, result = _neg_add_sub_steps(abs(product), c, prod_positive, sign_c, "add")
            steps.extend(add_steps_neg)
            a_q = _fmt_dec(a) if sign_a else f"-{_fmt_dec(a)}"
            b_q = _fmt_dec(b) if sign_b else f"(-{_fmt_dec(b)})"
            c_q = _fmt_dec(c) if sign_c else f"(-{_fmt_dec(c)})"
            expr = f"${a_q} {times_sym} {b_q} + {c_q}$"

        elif problem_type == "a-b*c":
            sign_a, sign_b = _pick_signs(rng, sign_combos)
            sign_c = rng.choice([True, False])
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            mul_steps, product = _neg_mul_div_steps(b, c, sign_b, sign_c, "mul")
            steps.extend(mul_steps)
            prod_positive = (product >= 0)
            sub_steps_neg, result = _neg_add_sub_steps(a, abs(product), sign_a, prod_positive, "sub")
            steps.extend(sub_steps_neg)
            a_q = _fmt_dec(a) if sign_a else f"-{_fmt_dec(a)}"
            b_q = _fmt_dec(b) if sign_b else f"-{_fmt_dec(b)}"
            c_q = _fmt_dec(c) if sign_c else f"(-{_fmt_dec(c)})"
            expr = f"${a_q} - {b_q} {times_sym} {c_q}$"

        elif problem_type == "(a+b)*c":
            sign_a, sign_b = _pick_signs(rng, sign_combos)
            sign_c = rng.choice([True, False])
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            inner_steps, inner = _neg_add_sub_steps(a, b, sign_a, sign_b, "add")
            steps.extend(inner_steps)
            inner_positive = (inner >= 0)
            mul_steps, result = _neg_mul_div_steps(abs(inner), c, inner_positive, sign_c, "mul")
            steps.extend(mul_steps)
            a_q = _fmt_dec(a) if sign_a else f"-{_fmt_dec(a)}"
            b_q = _fmt_dec(b) if sign_b else f"(-{_fmt_dec(b)})"
            c_q = _fmt_dec(c) if sign_c else f"(-{_fmt_dec(c)})"
            expr = f"$({a_q} + {b_q}) {times_sym} {c_q}$"

        # ── Tier 3: full PEMDAS + negatives ──
        elif problem_type == "a+b*c-d":
            sign_a, sign_b = _pick_signs(rng, sign_combos)
            sign_c = rng.choice([True, False])
            sign_d = rng.choice([True, False])
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            d = _rand_decimal(rng, int_digits, dp)
            mul_steps, product = _neg_mul_div_steps(b, c, sign_b, sign_c, "mul")
            steps.extend(mul_steps)
            prod_positive = (product >= 0)
            add_steps_neg, inter = _neg_add_sub_steps(a, abs(product), sign_a, prod_positive, "add")
            steps.extend(add_steps_neg)
            inter_positive = (inter >= 0)
            sub_steps_neg, result = _neg_add_sub_steps(abs(inter), d, inter_positive, sign_d, "sub")
            steps.extend(sub_steps_neg)
            a_q = _fmt_dec(a) if sign_a else f"-{_fmt_dec(a)}"
            b_q = _fmt_dec(b) if sign_b else f"-{_fmt_dec(b)}"
            c_q = _fmt_dec(c) if sign_c else f"(-{_fmt_dec(c)})"
            d_q = _fmt_dec(d) if sign_d else f"(-{_fmt_dec(d)})"
            expr = f"${a_q} + {b_q} {times_sym} {c_q} - {d_q}$"

        elif problem_type == "a*(b+c)-d":
            sign_a, sign_b = _pick_signs(rng, sign_combos)
            sign_c = rng.choice([True, False])
            sign_d = rng.choice([True, False])
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            a = _rand_decimal(rng, int_digits, dp)
            d = _rand_decimal(rng, int_digits, dp)
            inner_steps, inner = _neg_add_sub_steps(b, c, sign_b, sign_c, "add")
            steps.extend(inner_steps)
            inner_positive = (inner >= 0)
            mul_steps, product = _neg_mul_div_steps(a, abs(inner), sign_a, inner_positive, "mul")
            steps.extend(mul_steps)
            prod_positive = (product >= 0)
            sub_steps_neg, result = _neg_add_sub_steps(abs(product), d, prod_positive, sign_d, "sub")
            steps.extend(sub_steps_neg)
            a_q = _fmt_dec(a) if sign_a else f"-{_fmt_dec(a)}"
            b_q = _fmt_dec(b) if sign_b else f"(-{_fmt_dec(b)})"
            c_q = _fmt_dec(c) if sign_c else f"(-{_fmt_dec(c)})"
            d_q = _fmt_dec(d) if sign_d else f"(-{_fmt_dec(d)})"
            expr = f"${a_q} {times_sym} ({b_q} + {c_q}) - {d_q}$"

        elif problem_type == "(a+b)*(c-d)":
            sign_a, sign_b = _pick_signs(rng, sign_combos)
            sign_c = rng.choice([True, False])
            sign_d = rng.choice([True, False])
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            d = _rand_decimal(rng, int_digits, dp)
            inner1_steps, inner1 = _neg_add_sub_steps(a, b, sign_a, sign_b, "add")
            inner2_steps, inner2 = _neg_add_sub_steps(c, d, sign_c, sign_d, "sub")
            steps.extend(inner1_steps)
            steps.extend(inner2_steps)
            inner1_positive = (inner1 >= 0)
            inner2_positive = (inner2 >= 0)
            mul_steps, result = _neg_mul_div_steps(abs(inner1), abs(inner2), inner1_positive, inner2_positive, "mul")
            steps.extend(mul_steps)
            a_q = _fmt_dec(a) if sign_a else f"-{_fmt_dec(a)}"
            b_q = _fmt_dec(b) if sign_b else f"(-{_fmt_dec(b)})"
            c_q = _fmt_dec(c) if sign_c else f"-{_fmt_dec(c)}"
            d_q = _fmt_dec(d) if sign_d else f"(-{_fmt_dec(d)})"
            expr = f"$({a_q} + {b_q}) {times_sym} ({c_q} - {d_q})$"

        elif problem_type == "a*b+c*d":
            sign_a, sign_b = _pick_signs(rng, sign_combos)
            sign_c = rng.choice([True, False])
            sign_d = rng.choice([True, False])
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            d = _rand_decimal(rng, int_digits, dp)
            mul_steps1, product1 = _neg_mul_div_steps(a, b, sign_a, sign_b, "mul")
            mul_steps2, product2 = _neg_mul_div_steps(c, d, sign_c, sign_d, "mul")
            steps.extend(mul_steps1)
            steps.extend(mul_steps2)
            p1_positive = (product1 >= 0)
            p2_positive = (product2 >= 0)
            add_steps_neg, result = _neg_add_sub_steps(abs(product1), abs(product2), p1_positive, p2_positive, "add")
            steps.extend(add_steps_neg)
            a_q = _fmt_dec(a) if sign_a else f"-{_fmt_dec(a)}"
            b_q = _fmt_dec(b) if sign_b else f"(-{_fmt_dec(b)})"
            c_q = _fmt_dec(c) if sign_c else f"-{_fmt_dec(c)}"
            d_q = _fmt_dec(d) if sign_d else f"(-{_fmt_dec(d)})"
            expr = f"${a_q} {times_sym} {b_q} + {c_q} {times_sym} {d_q}$"

        elif problem_type == "(a-b)/c+d":
            sign_a, sign_b = _pick_signs(rng, sign_combos)
            sign_d = rng.choice([True, False])
            b = _rand_decimal(rng, int_digits, dp)
            a = b + _rand_decimal(rng, int_digits, dp)
            sign_a = True  # a = |a| positive for simplicity here
            inner_steps, inner = _neg_add_sub_steps(a, b, sign_a, sign_b, "sub")
            steps.extend(inner_steps)
            inner_int, inner_dp_val = _decimal_to_int(abs(inner))
            candidates = [i for i in range(2, min(inner_int, 20) + 1) if inner_int % i == 0]
            if not candidates:
                candidates = [1]
            c_int = rng.choice(candidates)
            c = Decimal(f"{c_int}.{'0' * inner_dp_val}")
            inner_positive = (inner >= 0)
            div_steps, quotient = _neg_mul_div_steps(abs(inner), c, inner_positive, True, "div")
            steps.extend(div_steps)
            d = _rand_decimal(rng, int_digits, dp)
            q_positive = (quotient >= 0)
            add_steps_neg, result = _neg_add_sub_steps(abs(quotient), d, q_positive, sign_d, "add")
            steps.extend(add_steps_neg)
            a_q = _fmt_dec(a)
            b_q = _fmt_dec(b) if sign_b else f"(-{_fmt_dec(b)})"
            c_q = _fmt_dec(c)
            d_q = _fmt_dec(d) if sign_d else f"(-{_fmt_dec(d)})"
            expr = f"$({a_q} - {b_q}) {div_sym} {c_q} + {d_q}$"

        else:  # -(a+b)*c
            sign_c = rng.choice([True, False])
            a = _rand_decimal(rng, int_digits, dp)
            b = _rand_decimal(rng, int_digits, dp)
            c = _rand_decimal(rng, int_digits, dp)
            inner_steps = _add_steps(a, b)
            inner = a + b
            steps.extend(inner_steps)
            # Negate inner: sign is False (negative)
            mul_steps, result = _neg_mul_div_steps(inner, c, False, sign_c, "mul")
            steps.extend(mul_steps)
            c_q = _fmt_dec(c) if sign_c else f"(-{_fmt_dec(c)})"
            expr = f"$-({_fmt_dec(a)} + {_fmt_dec(b)}) {times_sym} {c_q}$"

        result_str = _fmt_dec(result) if result >= 0 else f"-{_fmt_dec(abs(result))}"

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} {expr}?",
            steps=tuple(steps),
            answer=result_str,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()


__all__ = [
    "DecimalPemdasAddSubChain",
    "DecimalPemdasMulDivChain",
    "DecimalPemdasMulFirst",
    "DecimalPemdasParens",
    "DecimalPemdas3OpFull",
    "DecimalNegativeAddSub",
    "DecimalNegativeMulDiv",
    "DecimalNegativePemdas",
]
