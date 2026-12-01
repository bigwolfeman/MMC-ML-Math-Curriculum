"""
Decimal conversion generators.

Stage 4.2 — Fraction → Decimal  (register: "decimal_frac_to_dec")
Stage 4.3 — Decimal → Fraction  (register: "decimal_dec_to_frac")

SCRATCHPAD RULES (from parent CLAUDE.md):
- ZERO natural language in scratchpad steps.
- No magic jumps — every digit of long-division shown.
- Arrow (→) for transformations, ÷ for division, = for results.
- \\gcd for GCD (LaTeX, not bare ASCII).
"""

from __future__ import annotations

import random
from math import gcd
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.core.constants import DEFAULT_GENERATION_DIFFICULTY
from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import (
    SCRATCH_ARROW,
    SCRATCH_DIV,
    SCRATCH_GCD,
    SCRATCH_MINUS,
    SCRATCH_TIMES,
    long_division_digit_line,
    spin_frac,
)
from olympiad_data.generators.config.decimal_stages.place_value import (
    DECIMAL_FRAC_TO_DEC_4_2_CONFIG,
    DECIMAL_DEC_TO_FRAC_4_3_CONFIG,
)

__all__ = [
    "FracToDecGenerator",
    "DecToFracGenerator",
    # helpers (exposed for testing)
    "long_division_steps",
    "decimal_to_fraction_parts",
]


# ──────────────────────────────────────────────────────────────────────────────
# Shared helpers
# ──────────────────────────────────────────────────────────────────────────────

# Denominators that always produce terminating decimals (powers of 2 × 5 only)
_TERMINATING_DENOMINATORS = frozenset(
    [2, 4, 5, 8, 10, 16, 20, 25, 40, 50, 100, 125, 200]
)


def long_division_steps(
    numerator: int,
    denominator: int,
) -> Tuple[List[Tuple[int, int, int]], str]:
    """
    Compute long-division steps for numerator / denominator.

    Each step: (dividend, quotient_digit, remainder)
    Returns (steps, decimal_string).

    Terminates when remainder == 0 (guaranteed for terminating denominators).
    """
    steps: List[Tuple[int, int, int]] = []
    remainder = numerator % denominator
    integer_part = numerator // denominator

    # Collect decimal digits
    decimal_digits: List[int] = []
    current = remainder
    max_iter = 20  # Safety — terminating decimals always finish well before this
    iterations = 0

    while current != 0 and iterations < max_iter:
        current *= 10
        q = current // denominator
        r = current % denominator
        # Store (dividend_before_divide, quotient_digit, remainder)
        steps.append((current, q, r))
        decimal_digits.append(q)
        current = r
        iterations += 1

    # Build the decimal string
    if decimal_digits:
        dec_part = "".join(str(d) for d in decimal_digits)
        result_str = f"{integer_part}.{dec_part}"
    else:
        result_str = str(integer_part)

    return steps, result_str


def decimal_to_fraction_parts(decimal_str: str) -> Tuple[int, int, int, int]:
    """
    Convert a decimal string to its fraction representation.

    Returns:
        (numerator_raw, denominator_raw, gcd_val, num_simplified, den_simplified)
        packed as (num_raw, den_raw, g, num_s, den_s)
        but returned as tuple of 4: (num_raw, den_raw, g, (num_s, den_s))
        — actually returned as 4-tuple: (num_raw, den_raw, g, den_s)
        We keep it simple: return (num_raw, den_raw, gcd_value, None).

    Actually returns (num_raw, den_raw, gcd_value, simplified_numerator, simplified_denominator).
    Packed as 5-tuple.
    """
    if "." not in decimal_str:
        decimal_str = decimal_str + ".0"

    int_part_str, frac_part_str = decimal_str.split(".")
    dp = len(frac_part_str)
    denominator_raw = 10 ** dp

    int_part = int(int_part_str) if int_part_str else 0
    frac_part = int(frac_part_str) if frac_part_str else 0

    numerator_raw = int_part * denominator_raw + frac_part

    g = gcd(numerator_raw, denominator_raw)
    num_s = numerator_raw // g
    den_s = denominator_raw // g

    return numerator_raw, denominator_raw, g, num_s, den_s


# ──────────────────────────────────────────────────────────────────────────────
# Stage 4.2 — Fraction → Decimal
# ──────────────────────────────────────────────────────────────────────────────


@GeneratorRegistry.register("decimal_frac_to_dec")
class FracToDecGenerator(ProblemGenerator):
    """
    Stage 4.2 — Fraction → Decimal conversion using long division.

    Only generates terminating decimals (denominator has only 2 and 5 as factors).

    Scratchpad format:
        <|1|> n/d → n ÷ d
        <|2|> {10*r} ÷ d = q R r'   (repeat per decimal digit)
        ...
        <|last|> → {result}

    Answer: decimal string (e.g., "0.375").
    """

    def __init__(self):
        super().__init__()
        self._config = DECIMAL_FRAC_TO_DEC_4_2_CONFIG

    # ── ProblemGenerator interface ─────────────────────────────────────────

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
        # NOT a canned generator -- a MEASUREMENT artifact, and the fix is to
        # stop lying about the default. `normalize_generation_difficulty()`
        # returns DEFAULT_GENERATION_DIFFICULTY (1.0) and EVERY training path
        # calls it (`synthetic.py:586`, `shard_manager.py:659/879`,
        # `curriculum_sampler.py:345`), so training only ever draws tier 4. A
        # direct `generate(_rng=...)` took the signature default of 0.5, which is
        # tier 2: 1-2 decimal places, no improper part -- 55 instances against
        # the 1,017 training actually sees. `scripts/audit_canned_instances.py`
        # calls exactly that way and flagged 4.3 on the strength of it.
        difficulty: float = DEFAULT_GENERATION_DIFFICULTY,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        """Generate a fraction-to-decimal conversion problem."""
        rng = _rng if _rng is not None else random.Random()
        params = self._config.get_params_for_difficulty(difficulty)

        denominators: List[int] = params.get("denominators", [2, 4, 5, 10])
        allow_improper: bool = params.get("allow_improper", False)

        den = rng.choice(denominators)

        # Pick a numerator in [1, den-1] for proper fractions (or [1, 2*den] for improper)
        max_num = den if not allow_improper else 2 * den
        numerator = rng.randint(1, max(1, max_num))

        # Reduce to lowest terms before display
        g = gcd(numerator, den)
        num_display = numerator // g
        den_display = den // g

        # Compute long-division steps on the reduced fraction
        div_steps, result_str = long_division_steps(num_display, den_display)

        problem_data = {
            "num": num_display,
            "den": den_display,
            "div_steps": div_steps,
            "result": result_str,
        }

        steps = self.generate_reasoning(problem_data)

        # Question uses spin_frac for variation
        frac_display = spin_frac(num_display, den_display, rng)

        return Problem(
            question_template=(
                f"{{{{COMPUTE_QUERY}}}} ${frac_display} {SCRATCH_ARROW}$ decimal?"
            ),
            steps=steps,
            answer=result_str,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"CONVERT_QUERY": "CONVERT_QUERY"},
            numeric_answer=float(result_str),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """
        Generate long-division reasoning steps.

        Pure symbolic — no English words.
        """
        num: int = problem_data["num"]
        den: int = problem_data["den"]
        div_steps: List[Tuple[int, int, int]] = problem_data["div_steps"]
        result: str = problem_data["result"]

        steps: List[ReasoningStep] = []

        # Step 1: show the fraction → division setup
        steps.append(ReasoningStep(
            content=f"${num}/{den} {SCRATCH_ARROW} {num} {SCRATCH_DIV} {den}$",
            operation="setup",
        ))

        # Steps for each long-division digit: dividend ÷ den = q, den×q = product, dividend−product = r
        for dividend, quotient_digit, remainder in div_steps:
            product = quotient_digit * den
            content = long_division_digit_line(str(dividend), str(den), quotient_digit, str(product), str(remainder))
            steps.append(ReasoningStep(
                content=content,
                operation="long_division",
            ))

        # Final step: show result
        steps.append(ReasoningStep(
            content=f"${SCRATCH_ARROW} {result}$",
            operation="result",
        ))

        return tuple(steps)


# ──────────────────────────────────────────────────────────────────────────────
# Stage 4.3 — Decimal → Fraction
# ──────────────────────────────────────────────────────────────────────────────

# Decimals that result in already-simplified fractions (no GCD step needed):
# 0.1 → 1/10, 0.3 → 3/10, 0.7 → 7/10, 0.9 → 9/10,
# 0.001 → 1/1000, etc.


def _random_decimal(
    rng: random.Random,
    dp_min: int,
    dp_max: int,
    allow_improper_input: bool,
    requires_simplification: bool,
) -> str:
    """
    Generate a random decimal string satisfying the given constraints.

    If requires_simplification=True, ensures gcd(num, 10^dp) > 1.
    """
    dp = rng.randint(dp_min, dp_max)
    denom = 10 ** dp

    max_attempts = 50
    for _ in range(max_attempts):
        if allow_improper_input:
            # integer part 0-9, decimal part random
            int_part = rng.randint(0, 9)
        else:
            int_part = 0

        # Decimal digits — last digit must be non-zero so we don't lose places
        digits = [rng.randint(0, 9) for _ in range(dp - 1)]
        last_digit = rng.randint(1, 9)  # Non-zero last digit
        digits.append(last_digit)

        frac_part_int = int("".join(str(d) for d in digits))
        numerator_raw = int_part * denom + frac_part_int

        if numerator_raw == 0:
            continue

        g = gcd(numerator_raw, denom)

        if requires_simplification and g == 1:
            continue  # Need to find one that simplifies
        if not requires_simplification and g != 1:
            continue  # Need already-simplified

        # Build decimal string
        dec_str = "".join(str(d) for d in digits)
        return f"{int_part}.{dec_str}" if int_part > 0 else f"0.{dec_str}"

    # Fallback: just generate anything valid
    digits = [rng.randint(0, 9) for _ in range(dp - 1)] + [rng.randint(1, 9)]
    dec_str = "".join(str(d) for d in digits)
    return f"0.{dec_str}"


@GeneratorRegistry.register("decimal_dec_to_frac")
class DecToFracGenerator(ProblemGenerator):
    """
    Stage 4.3 — Decimal → Fraction conversion.

    Scratchpad format (with simplification):
        <|1|> 0.75 → 75/100
        <|2|> \\gcd(75,100) = 25
        <|3|> 3/4

    Scratchpad format (already simplified, e.g., 0.1 → 1/10):
        <|1|> 0.1 → 1/10

    Answer: fraction string (e.g., "3/4").
    """

    def __init__(self):
        super().__init__()
        self._config = DECIMAL_DEC_TO_FRAC_4_3_CONFIG

    # ── ProblemGenerator interface ─────────────────────────────────────────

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
        # NOT a canned generator -- a MEASUREMENT artifact, and the fix is to
        # stop lying about the default. `normalize_generation_difficulty()`
        # returns DEFAULT_GENERATION_DIFFICULTY (1.0) and EVERY training path
        # calls it (`synthetic.py:586`, `shard_manager.py:659/879`,
        # `curriculum_sampler.py:345`), so training only ever draws tier 4. A
        # direct `generate(_rng=...)` took the signature default of 0.5, which is
        # tier 2: 1-2 decimal places, no improper part -- 55 instances against
        # the 1,017 training actually sees. `scripts/audit_canned_instances.py`
        # calls exactly that way and flagged 4.3 on the strength of it.
        difficulty: float = DEFAULT_GENERATION_DIFFICULTY,
        *,
        _rng: Optional[random.Random] = None,
        **kwargs,
    ) -> Problem:
        """Generate a decimal-to-fraction conversion problem."""
        rng = _rng if _rng is not None else random.Random()
        params = self._config.get_params_for_difficulty(difficulty)

        # Tier-1 uses "dp" only; others use dp_min/dp_max
        if "dp" in params:
            dp_min = dp_max = params["dp"]
        else:
            dp_min = params.get("dp_min", 1)
            dp_max = params.get("dp_max", 2)

        requires_simplification: bool = params.get("requires_simplification", False)
        allow_improper_input: bool = params.get("allow_improper_input", False)

        decimal_str = _random_decimal(
            rng,
            dp_min=dp_min,
            dp_max=dp_max,
            allow_improper_input=allow_improper_input,
            requires_simplification=requires_simplification,
        )

        num_raw, den_raw, g, num_s, den_s = decimal_to_fraction_parts(decimal_str)

        # Answer
        if den_s == 1:
            answer_str = str(num_s)
        else:
            answer_str = f"{num_s}/{den_s}"

        problem_data = {
            "decimal_str": decimal_str,
            "num_raw": num_raw,
            "den_raw": den_raw,
            "g": g,
            "num_s": num_s,
            "den_s": den_s,
        }

        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=(
                f"{{{{COMPUTE_QUERY}}}} ${decimal_str} {SCRATCH_ARROW}$ fraction?"
            ),
            steps=steps,
            answer=answer_str,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"CONVERT_QUERY": "CONVERT_QUERY"},
            numeric_answer=float(decimal_str),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """
        Generate symbolic reasoning steps — no English words.

        If GCD > 1: three steps (raw fraction, GCD, simplified fraction).
        If already simplified: one step (direct arrow).
        """
        decimal_str: str = problem_data["decimal_str"]
        num_raw: int = problem_data["num_raw"]
        den_raw: int = problem_data["den_raw"]
        g: int = problem_data["g"]
        num_s: int = problem_data["num_s"]
        den_s: int = problem_data["den_s"]

        steps: List[ReasoningStep] = []

        # Step 1: decimal → raw fraction
        steps.append(ReasoningStep(
            content=f"${decimal_str} {SCRATCH_ARROW} {num_raw}/{den_raw}$",
            operation="to_fraction",
        ))

        if g > 1:
            # Step 2: GCD (LaTeX \gcd — no bare ASCII)
            steps.append(ReasoningStep(
                content=f"${SCRATCH_GCD}({num_raw},{den_raw}) = {g}$",
                operation="gcd",
            ))
            # Step 3: simplified result
            if den_s == 1:
                simplified = str(num_s)
            else:
                simplified = f"{num_s}/{den_s}"
            steps.append(ReasoningStep(
                content=f"${simplified}$",
                operation="simplify",
            ))

        return tuple(steps)
