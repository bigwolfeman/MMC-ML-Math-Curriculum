"""
Exponent and power generators for Stage 10 (Advanced Mathematics).

This module provides generators for:
- Basic exponentiation (10.1)
- Exponent rules: (a^b)^c = a^(bc), a^b * a^c = a^(b+c) (10.2)

All problems generate by picking the answer first, then constructing
the problem to ensure integer solutions.
"""

import random
import math
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import spin_sqrt, SCRATCH_MINUS, SCRATCH_TIMES


# Trace-only glyphs. The QUESTION stays ASCII (input-distribution surface); the
# derivation uses one minus glyph throughout -- see the notation contract in
# generators/CLAUDE.md and tests/generators/test_inequality_family_traces.py.
_MINUS = SCRATCH_MINUS
_TIMES = SCRATCH_TIMES


def _trace_num(value) -> str:
    """Render a signed number for a TRACE line (U+2212, never ASCII hyphen)."""
    return str(value).replace("-", _MINUS)


@GeneratorRegistry.register("exponent_basic_10a")
class ExponentBasicGenerator(ProblemGenerator):
    """
    Generator for basic exponentiation problems (Stage 10.1).

    Produces problems like:
    - "Compute $2^5$" with answer "32"
    - "Compute $3^4$" with answer "81"
    - "Compute $5^3$" with answer "125"

    Generates by: pick base and exponent, compute power.
    """

    @property
    def stage(self) -> str:
        return -2  # DEPRECATED: old Stage 10 moved out of active curriculum

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "exp_small",
            "exp_medium",
            "exp_larger",
            "exp_squared",
            "exp_cubed",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a basic exponentiation problem."""
        params = self.get_difficulty_params(difficulty)

        if problem_type is None:
            problem_type = random.choice(self.problem_types)

        rng = kwargs.get("_rng", random)

        if problem_type == "exp_small":
            base = rng.randint(2, 5)
            exp = rng.randint(2, 4)
        elif problem_type == "exp_medium":
            base = rng.randint(2, 6)
            exp = rng.randint(2, 5)
        elif problem_type == "exp_larger":
            base = rng.randint(2, 8)
            exp = rng.randint(2, 4)
        elif problem_type == "exp_squared":
            base = rng.randint(2, params["base_max"])
            exp = 2
        elif problem_type == "exp_cubed":
            base = rng.randint(2, params["base_max"] // 2)
            exp = 3
        else:
            base = rng.randint(2, 5)
            exp = rng.randint(2, 4)

        result = base ** exp

        problem_data = {
            "base": base,
            "exp": exp,
            "result": result,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{COMPUTE_POWER}}}} ${base}^{{{exp}}}$",
            steps=steps,
            answer=str(result),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_POWER": "COMPUTE_POWER"},
            numeric_answer=float(result),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "base_max": 10 + int(difficulty * 10),
            "exp_max": 3 + int(difficulty * 3),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        base = problem_data["base"]
        exp = problem_data["exp"]
        result = problem_data["result"]

        steps = [
            ReasoningStep(
                content=f"${base}^{{{exp}}}$",
                operation="setup",
            ),
        ]

        if exp == 2:
            steps.append(ReasoningStep(
                content=f"${base} \\times {base}$",
                operation="expand",
            ))
        elif exp == 3:
            steps.append(ReasoningStep(
                content=f"${base} \\times {base} \\times {base}$",
                operation="expand",
            ))
        else:
            for i in range(1, exp):
                if i == 1:
                    steps.append(ReasoningStep(
                        content=f"${base}^{{{i}}} = {base ** i}$",
                        operation="compute",
                    ))
                else:
                    prev = base ** i
                    steps.append(ReasoningStep(
                        content=f"${prev} \\times {base} = {base ** (i + 1)}$",
                        operation="multiply",
                    ))

        steps.append(ReasoningStep(
            content=f"$= {result}$",
            operation="result",
        ))

        return tuple(steps)


# ---------------------------------------------------------------------------
# Stage 6.9.x / 6.10.4-6 -- exponent rules and exponential equations
# ---------------------------------------------------------------------------
#
# These substages used to replay a fixed lookup table: every `problem_type`
# mapped to a hardcoded exponent tuple drawn from a 3-element list (6.9.x, 72
# instances) or to ONE hardcoded `(base, value)` pair (6.10.5 / 6.10.6, eight
# instances for the whole substage). 2,000 seeds produced those same few
# questions, and the `_b` registration produced byte-identical output to `_a` at
# every seed, so it contributed exactly zero additional instances.
#
# The type name now selects the SHAPE -- and is stated in the question, so the
# trace shape stays a function of the question, as the pretraining contract
# requires -- while the NUMBERS come from `rng` over the range that makes the
# shape meaningful. 6.10.4 additionally had its named cases NOT control the
# instance at all (`unit_coefficient` drew from a shared six-tuple), so the
# question announced a shape the derivation did not follow; the type is now
# load-bearing.

_NON_MULTIPLE_TENTHS = tuple(t for t in range(1, 100) if t % 10)
# Decimal targets for `b^x = v` must not be an exact power of b, or the answer
# is a plain integer wearing a logarithm's clothes. Everything at or above 1.1
# that is not a whole number is safe: b^k is an integer for k >= 1 and at most 1
# for k <= 0.
_IRRATIONAL_TENTHS = tuple(t for t in range(11, 100) if t % 10)


class _Stage6AlgebraDiversityBase(ProblemGenerator):
    """Shared plumbing for the stage-6 `*_diversity_*` lanes.

    `_lane` splits the shapes across the two registrations that serve each
    substage. The stage still sees every shape because `ShardManager` picks a
    generator per SAMPLE (`rng.choice(generators)`), not once per shard.
    """

    _stage_id = ""
    _lane = "a"

    @property
    def stage(self) -> str:
        return self._stage_id

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        steps = problem_data.get("steps")
        if steps is None:
            raise ValueError("Stage 6 diversity reasoning requires precomputed steps")
        return tuple(steps)

    def _lane_types(self, all_types: Tuple[str, ...]) -> List[str]:
        return list(all_types[0 if self._lane == "a" else 1::2])

    def _finish(self, question: str, answer: str, steps, problem_type: str, difficulty: float) -> Problem:
        return Problem(
            question_template=question,
            steps=tuple(steps),
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={},
            numeric_answer=float(answer) if answer.lstrip("-").isdigit() else None,
            symbolic_answer=answer,
        )


def _power_pairs(bases, min_digits, max_digits, min_exponent, max_exponent):
    """`(base, exponent)` pairs whose power lands in the stage's digit window."""
    low, high = 10 ** (min_digits - 1), 10 ** max_digits - 1
    pairs = []
    for base in bases:
        for exponent in range(min_exponent, max_exponent + 1):
            value = base ** exponent
            if value > high:
                break
            if value >= low:
                pairs.append((base, exponent))
    return tuple(pairs)


def _reciprocal_pairs(bases, min_exponent, max_exponent, ceiling=10 ** 6):
    return tuple(
        (base, exponent)
        for base in bases
        for exponent in range(min_exponent, max_exponent + 1)
        if base ** exponent <= ceiling
    )


def _build_exponent_regimes():
    """Per-substage numeric regime.

    The step bounds mirror `SUBSTAGE_CONFIGS[stage].min_steps/max_steps` and are
    load-bearing in both directions: the numeric-power lanes render one ladder
    rung per multiplication (no magic jumps), so the step budget is exactly what
    bounds the exponent those lanes may draw. The digit window implements each
    substage's declared `min_digits`/`max_digits` intent (6.9.4 is "Exponent
    Large Results", 4-6 digits).
    """
    regimes = {}
    for stage_id, bases, exp_max, coef_max, digits, steps in (
        ("6.9.1", tuple(range(2, 13)), 9, 99, (2, 4), (2, 3)),
        ("6.9.2", tuple(range(2, 14)), 10, 99, (2, 5), (2, 3)),
        ("6.9.3", tuple(range(2, 16)), 12, 199, (3, 5), (3, 5)),
        ("6.9.4", tuple(range(2, 21)), 15, 999, (4, 6), (3, 6)),
    ):
        steps_min, steps_max = steps
        regimes[stage_id] = {
            "bases": bases,
            "exp_max": exp_max,
            "coef_max": coef_max,
            # `boundary_power` renders (exponent - 1) rungs plus a result line,
            # so its step count IS its exponent.
            "power_pairs": _power_pairs(
                bases, digits[0], digits[1], max(2, steps_min), steps_max
            ),
            # `negative_exponent` adds a reciprocal line, so it is one tighter.
            "reciprocal_pairs": _reciprocal_pairs(
                bases, max(1, steps_min - 1), steps_max - 1
            ),
        }
    return regimes


_STAGE6_EXPONENT_REGIME = _build_exponent_regimes()


class _Stage6ExponentDiversityGenerator(_Stage6AlgebraDiversityBase):
    """Stage 6.9.x exponent-rule drills."""

    _stage_id = "6.9.1"

    _ALL_TYPES = (
        "product_rule",       # lane a
        "quotient_rule",      # lane b
        "power_of_power",     # lane a
        "zero_exponent",      # lane b
        "negative_exponent",  # lane a
        "one_base",           # lane b
        "minus_one_base",     # lane a
        "boundary_power",     # lane b
    )

    @property
    def problem_types(self) -> List[str]:
        return self._lane_types(self._ALL_TYPES)

    @property
    def _regime(self) -> Dict[str, Any]:
        return _STAGE6_EXPONENT_REGIME[self._stage_id]

    @staticmethod
    def _ladder(base: int, exponent: int) -> Tuple[ReasoningStep, ...]:
        """One rung per multiplication -- `b^k` is never asserted in one jump."""
        return tuple(
            ReasoningStep(f"${base ** rung}{_TIMES}{base}={base ** (rung + 1)}$", "multiply")
            for rung in range(1, exponent)
        )

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 0.5, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        builder = getattr(self, f"_build_{problem_type}", None)
        if builder is None:
            raise ValueError(
                f"{type(self).__name__} ({self._stage_id}, lane {self._lane}) has no "
                f"shape named {problem_type!r}; it serves {self.problem_types}"
            )
        question, answer, steps = builder(rng, self._regime)
        return self._finish(question, answer, steps, problem_type, difficulty)

    # -- lane a ------------------------------------------------------------

    def _build_product_rule(self, rng, regime):
        # Exponents start at 1: `b^0 * b^5` answers `b^5`, a term the question
        # already prints. The zero-exponent identity has its own shape.
        base = rng.choice(regime["bases"])
        left = rng.randint(1, regime["exp_max"])
        right = rng.randint(1, regime["exp_max"])
        answer = f"{base}^{{{left + right}}}"
        return (
            f"Simplify product-rule ${base}^{{{left}}} \\cdot {base}^{{{right}}}$",
            answer,
            (
                ReasoningStep(f"${base}^{{{left}}}\\cdot{base}^{{{right}}}$", "setup"),
                ReasoningStep(f"${left}+{right}={left + right}$", "add_exponents"),
                ReasoningStep(f"$= {answer}$", "result"),
            ),
        )

    def _build_power_of_power(self, rng, regime):
        # `outer == 1` answers `b^inner`, which the question prints verbatim.
        base = rng.choice(regime["bases"])
        inner = rng.randint(1, regime["exp_max"])
        outer = rng.randint(2, max(2, regime["exp_max"]))
        answer = f"{base}^{{{inner * outer}}}"
        return (
            f"Simplify power-of-power $({base}^{{{inner}}})^{{{outer}}}$",
            answer,
            (
                ReasoningStep(f"$({base}^{{{inner}}})^{{{outer}}}$", "setup"),
                ReasoningStep(f"${inner}\\cdot{outer}={inner * outer}$", "multiply_exponents"),
                ReasoningStep(f"$= {answer}$", "result"),
            ),
        )

    def _build_negative_exponent(self, rng, regime):
        base, exponent = rng.choice(regime["reciprocal_pairs"])
        value = base ** exponent
        steps = (
            ReasoningStep(
                f"${base}^{{{_MINUS}{exponent}}}=\\frac{{1}}{{{base}^{{{exponent}}}}}$",
                "reciprocal",
            ),
            *self._ladder(base, exponent),
            ReasoningStep(f"$= \\frac{{1}}{{{value}}}$", "result"),
        )
        return f"Simplify negative-exponent ${base}^{{-{exponent}}}$", f"1/{value}", steps

    def _build_minus_one_base(self, rng, regime):
        # The addend, rather than a bare coefficient, is deliberate: `c*(-1)^p`
        # answers `c` verbatim on every even exponent, which is a copy from the
        # question carrying the 10-15x answer weight. Adding forces the parity
        # result to actually be used.
        addend = rng.randint(2, regime["coef_max"])
        exponent = rng.randint(0, 99)
        sign = 1 if exponent % 2 == 0 else -1
        answer = str(sign + addend)
        return (
            f"Simplify minus-one-base $(-1)^{{{exponent}}} + {addend}$",
            answer,
            (
                ReasoningStep(f"${exponent}\\bmod2={exponent % 2}$", "parity"),
                ReasoningStep(f"$({_MINUS}1)^{{{exponent}}}={_trace_num(sign)}$", "sign"),
                ReasoningStep(f"$= {_trace_num(sign)}+{addend}={answer}$", "result"),
            ),
        )

    # -- lane b ------------------------------------------------------------

    def _build_quotient_rule(self, rng, regime):
        # `right == 0` answers the numerator and `left == 2*right` answers the
        # denominator; both are printed in the question.
        base = rng.choice(regime["bases"])
        left = rng.randint(1, regime["exp_max"])
        right = rng.randint(1, regime["exp_max"])
        if left == 2 * right:
            left = left % regime["exp_max"] + 1
        difference = left - right
        answer = f"{base}^{{{difference}}}"
        return (
            f"Simplify quotient-rule $\\frac{{{base}^{{{left}}}}}{{{base}^{{{right}}}}}$",
            answer,
            (
                ReasoningStep(f"$\\frac{{{base}^{{{left}}}}}{{{base}^{{{right}}}}}$", "setup"),
                ReasoningStep(
                    f"${left}{_MINUS}{right}={_trace_num(difference)}$", "subtract_exponents"
                ),
                ReasoningStep(f"$= {base}^{{{_trace_num(difference)}}}$", "result"),
            ),
        )

    def _build_zero_exponent(self, rng, regime):
        # `c * b^0` answers `c`, which is a token of the question -- a copy at
        # 10-15x answer weight. The addend keeps the identity as the taught step
        # while making the answer something the derivation has to produce.
        base = rng.choice(regime["bases"])
        addend = rng.randint(2, regime["coef_max"])
        return (
            f"Simplify zero-exponent ${base}^0 + {addend}$",
            str(addend + 1),
            (
                ReasoningStep(f"${base}^{{0}}=1$", "zero_power"),
                ReasoningStep(f"$1+{addend}$", "substitute"),
                ReasoningStep(f"$= {addend + 1}$", "result"),
            ),
        )

    def _build_one_base(self, rng, regime):
        addend = rng.randint(2, regime["coef_max"])
        exponent = rng.randint(0, 99)
        return (
            f"Simplify one-base $1^{{{exponent}}} + {addend}$",
            str(addend + 1),
            (
                ReasoningStep(f"$1^{{{exponent}}}=1$", "one_power"),
                ReasoningStep(f"$1+{addend}$", "substitute"),
                ReasoningStep(f"$= {addend + 1}$", "result"),
            ),
        )

    def _build_boundary_power(self, rng, regime):
        base, exponent = rng.choice(regime["power_pairs"])
        value = base ** exponent
        return (
            f"Compute boundary-power ${base}^{{{exponent}}}$",
            str(value),
            (*self._ladder(base, exponent), ReasoningStep(f"$= {value}$", "result")),
        )


def _primes_below(limit: int) -> Tuple[int, ...]:
    sieve = bytearray([1]) * limit
    sieve[0:2] = b"\x00\x00"
    for candidate in range(2, int(limit ** 0.5) + 1):
        if sieve[candidate]:
            sieve[candidate * candidate::candidate] = bytearray(
                len(range(candidate * candidate, limit, candidate))
            )
    return tuple(index for index, flag in enumerate(sieve) if flag)


_PRIMES_BELOW_1000 = _primes_below(1000)


def _is_exact_power(value: int, base: int) -> bool:
    power = 1
    while power < value:
        power *= base
    return power == value


def _draw_non_power(rng, base: int, low: int, high: int, step: int = 1) -> int:
    """A value in `[low, high]` that is NOT an exact power of `base`.

    A deterministic sweep from one `rng` draw rather than a retry loop:
    guaranteed to terminate, and it cannot silently degrade to a constant.
    """
    count = (high - low) // step + 1
    start = rng.randrange(count)
    for offset in range(count):
        value = low + ((start + offset) % count) * step
        if value > 1 and not _is_exact_power(value, base):
            return value
    raise ValueError(f"every value in [{low}, {high}] is a power of {base}")


def _exponential_match_pairs(bases, exponents, ceiling=10 ** 9):
    return tuple(
        (base, exponent)
        for base in bases
        for exponent in exponents
        if base ** abs(exponent) <= ceiling
    )


_INTEGER_SOLUTION_PAIRS = _exponential_match_pairs(range(2, 100), range(2, 9))
_NEGATIVE_SOLUTION_PAIRS = _exponential_match_pairs(range(2, 21), range(-6, 0))
_BASE_TEN_PAIRS = _exponential_match_pairs(
    (10, 100, 1000), [k for k in range(-6, 7) if k != 0]
)
# `b^(m x) = b^(m q)`; `m | k` by construction so the solution stays integral.
# Keyed by `(multiplier, quotient)` rather than flattened: the feasible base set
# shrinks fast with `m*q`, so a flat table would draw `quotient == 1` most of the
# time and pile the answer distribution onto a single value.
_SCALED_EXPONENT_BASES = {
    (multiplier, quotient): tuple(
        base for base in range(2, 100) if base ** (multiplier * quotient) <= 10 ** 9
    )
    for multiplier in range(2, 7)
    for quotient in range(2, 6)
}
_SCALED_EXPONENT_SHAPES = tuple(
    shape for shape, bases in _SCALED_EXPONENT_BASES.items() if bases
)

_STAGE6_EXP_EQUATION_TYPES = {
    # Three of these shapes -- `zero_solution`, `unit_coefficient`,
    # `minus_unit_coefficient` -- have a definitionally fixed answer (0, 1, -1).
    # They are boundary drills and cannot be widened, so the ordering below
    # exists to keep each lane at five shapes: at 1-in-5 the modal answer share
    # per lane is ~20% instead of the ~25-28% an eight-shape split produced.
    "6.10.4": (
        "integer_solution",         # lane a
        "zero_solution",            # lane b
        "negative_solution",        # lane a
        "boundary_base10",          # lane b
        "log_symbolic",             # lane a
        "natural_log_symbolic",     # lane b
        "unit_coefficient",         # lane a
        "shifted_exponent",         # lane b
        "scaled_exponent",          # lane a
        "minus_unit_coefficient",   # lane b
    ),
    "6.10.5": (
        "log_symbolic",             # lane a
        "log_boundary_two_digit",   # lane b
        "log_boundary_hundred",     # lane a
        "log_boundary_thousand",    # lane b
        "log_prime_value",          # lane a
        "log_fraction_target",      # lane b
        "log_decimal_target",       # lane a
        "log_large_value",          # lane b
    ),
    "6.10.6": (
        "natural_log_symbolic",     # lane a
        "natural_unit_k",           # lane b
        "natural_minus_unit_k",     # lane a
        "natural_boundary_10",      # lane b
        "natural_boundary_1000",    # lane a
        "natural_fraction_k",       # lane b
        "natural_large_k",          # lane a
        "natural_decimal_value",    # lane b
    ),
}


class _Stage6ExponentialEquationDiversityGenerator(_Stage6AlgebraDiversityBase):
    """Stage 6.10.4 / 6.10.5 / 6.10.6 exponential equations."""

    _stage_id = "6.10.4"

    @property
    def problem_types(self) -> List[str]:
        return self._lane_types(_STAGE6_EXP_EQUATION_TYPES[self._stage_id])

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 0.5, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type.startswith("log_"):
            question, answer, steps = self._logarithmic(problem_type, rng)
        elif problem_type.startswith("natural_"):
            question, answer, steps = self._natural(problem_type, rng)
        elif problem_type == "shifted_exponent":
            question, answer, steps = self._shifted_exponent(rng)
        elif problem_type == "scaled_exponent":
            question, answer, steps = self._scaled_exponent(rng)
        else:
            question, answer, steps = self._match_base(problem_type, rng)
        return self._finish(question, answer, steps, problem_type, difficulty)

    # -- b^x = v where v is not a power of b -> symbolic log -----------------

    def _logarithmic(self, problem_type, rng):
        if problem_type == "log_symbolic":
            base = rng.randint(2, 9)
            value = str(_draw_non_power(rng, base, 2, 99))
        elif problem_type == "log_boundary_two_digit":
            base = rng.randint(2, 12)
            value = str(_draw_non_power(rng, base, 10, 99))
        elif problem_type == "log_boundary_hundred":
            base = rng.randint(2, 30)
            value = str(_draw_non_power(rng, base, 100, 900, step=100))
        elif problem_type == "log_boundary_thousand":
            base = rng.randint(2, 12)
            value = str(_draw_non_power(rng, base, 100, 999))
        elif problem_type == "log_large_value":
            base = rng.randint(2, 12)
            value = str(_draw_non_power(rng, base, 1000, 9999))
        elif problem_type == "log_prime_value":
            base = rng.randint(2, 12)
            value = str(self._draw_prime(rng, base))
        elif problem_type == "log_fraction_target":
            base = rng.randint(2, 12)
            value = f"1/{_draw_non_power(rng, base, 2, 99)}"
        elif problem_type == "log_decimal_target":
            base = rng.randint(2, 12)
            tenths = rng.choice(_IRRATIONAL_TENTHS)
            value = f"{tenths // 10}.{tenths % 10}"
        else:  # pragma: no cover - guarded by `problem_types`
            raise ValueError(f"unknown logarithmic shape {problem_type!r}")

        answer = f"\\log_{{{base}}}{value}"
        return (
            f"Solve {problem_type.replace('_', '-')} ${base}^x={value}$",
            answer,
            (
                ReasoningStep(f"${base}^x={value}$", "setup"),
                ReasoningStep(f"$x={answer}$", "logarithm"),
            ),
        )

    @staticmethod
    def _draw_prime(rng, base: int) -> int:
        """A prime != base, so `log_base(prime)` is genuinely irrational."""
        index = rng.randrange(len(_PRIMES_BELOW_1000))
        for offset in range(len(_PRIMES_BELOW_1000)):
            prime = _PRIMES_BELOW_1000[(index + offset) % len(_PRIMES_BELOW_1000)]
            if prime != base:
                return prime
        raise ValueError(f"no prime below 1000 differs from {base}")

    # -- e^(kx) = v ----------------------------------------------------------

    def _natural(self, problem_type, rng):
        denominator = None
        coefficient = None
        if problem_type == "natural_unit_k":
            coefficient, value = 1, str(rng.randint(2, 999))
        elif problem_type == "natural_minus_unit_k":
            coefficient, value = -1, str(rng.randint(2, 999))
        elif problem_type == "natural_boundary_10":
            coefficient, value = 10, str(rng.randint(2, 999))
        elif problem_type == "natural_boundary_1000":
            coefficient, value = rng.randint(2, 99), str(rng.randint(1000, 9999))
        elif problem_type == "natural_large_k":
            coefficient, value = rng.randint(100, 999), str(rng.randint(2, 999))
        elif problem_type == "natural_fraction_k":
            denominator = rng.randint(2, 99)
            value = str(rng.randint(2, 999))
        elif problem_type == "natural_decimal_value":
            coefficient = rng.randint(2, 99)
            tenths = rng.choice(_NON_MULTIPLE_TENTHS)
            value = f"{tenths // 10}.{tenths % 10}"
        elif problem_type == "natural_log_symbolic":
            coefficient, value = rng.randint(2, 99), str(rng.randint(2, 99))
        else:  # pragma: no cover - guarded by `problem_types`
            raise ValueError(f"unknown natural-exponential shape {problem_type!r}")

        if denominator is not None:
            question_coefficient = trace_coefficient = f"(1/{denominator})x"
            answer = f"{denominator}\\ln({value})"
        elif coefficient == 1:
            question_coefficient = trace_coefficient = "x"
            answer = f"\\ln({value})"
        elif coefficient == -1:
            question_coefficient, trace_coefficient = "-x", f"{_MINUS}x"
            answer = f"-\\ln({value})"
        else:
            question_coefficient = trace_coefficient = f"{coefficient}x"
            answer = f"\\ln({value})/{coefficient}"

        setup = ReasoningStep(f"$e^{{{trace_coefficient}}}={value}$", "setup")
        traced_answer = _trace_num(answer)
        if trace_coefficient == "x":
            steps = (setup, ReasoningStep(f"$x={traced_answer}$", "natural_log"))
        else:
            steps = (
                setup,
                ReasoningStep(f"${trace_coefficient}=\\ln({value})$", "natural_log"),
                ReasoningStep(f"$x={traced_answer}$", "isolate"),
            )
        return (
            f"Solve {problem_type.replace('_', '-')} $e^{{{question_coefficient}}}={value}$",
            answer,
            steps,
        )

    # -- b^(x+c) = b^k and b^(m x) = b^k -------------------------------------

    def _shifted_exponent(self, rng):
        base, exponent = rng.choice(_INTEGER_SOLUTION_PAIRS)
        shift = rng.randint(1, 99)
        value = base ** exponent
        answer = str(exponent - shift)
        return (
            f"Solve shifted-exponent ${base}^{{x+{shift}}}={value}$",
            answer,
            (
                ReasoningStep(f"${value}={base}^{{{exponent}}}$", "express_as_power"),
                ReasoningStep(f"$x+{shift}={exponent}$", "match_exponents"),
                ReasoningStep(f"$x={_trace_num(answer)}$", "result"),
            ),
        )

    def _scaled_exponent(self, rng):
        multiplier, quotient = rng.choice(_SCALED_EXPONENT_SHAPES)
        base = rng.choice(_SCALED_EXPONENT_BASES[(multiplier, quotient)])
        exponent = multiplier * quotient
        value = base ** exponent
        return (
            f"Solve scaled-exponent ${base}^{{{multiplier}x}}={value}$",
            str(quotient),
            (
                ReasoningStep(f"${value}={base}^{{{exponent}}}$", "express_as_power"),
                ReasoningStep(f"${multiplier}x={exponent}$", "match_exponents"),
                ReasoningStep(f"$x={quotient}$", "result"),
            ),
        )

    # -- b^x = b^k -> integer solution ---------------------------------------

    def _match_base(self, problem_type, rng):
        if problem_type == "integer_solution":
            base, exponent = rng.choice(_INTEGER_SOLUTION_PAIRS)
        elif problem_type == "negative_solution":
            base, exponent = rng.choice(_NEGATIVE_SOLUTION_PAIRS)
        elif problem_type == "boundary_base10":
            base, exponent = rng.choice(_BASE_TEN_PAIRS)
        elif problem_type == "zero_solution":
            base, exponent = rng.randint(2, 999), 0
        elif problem_type == "unit_coefficient":
            base, exponent = rng.randint(2, 999), 1
        elif problem_type == "minus_unit_coefficient":
            base, exponent = rng.randint(2, 999), -1
        else:  # pragma: no cover - guarded by `problem_types`
            raise ValueError(f"unknown exponential-match shape {problem_type!r}")

        traced = _trace_num(exponent)
        if exponent >= 0:
            value = str(base ** exponent)
            express = ReasoningStep(f"${value}={base}^{{{exponent}}}$", "express_as_power")
        else:
            magnitude = base ** abs(exponent)
            value = f"1/{magnitude}"
            express = ReasoningStep(
                f"$\\frac{{1}}{{{magnitude}}}={base}^{{{traced}}}$", "express_as_power"
            )
        return (
            f"Solve {problem_type.replace('_', '-')} ${base}^x={value}$",
            str(exponent),
            (
                express,
                ReasoningStep(f"${base}^x={base}^{{{traced}}}$", "match_base"),
                ReasoningStep(f"$x={traced}$", "result"),
            ),
        )


def _register_stage6_exponent_diversity() -> None:
    for stage_id in ("6.9.1", "6.9.2", "6.9.3", "6.9.4"):
        for lane in ("a", "b"):
            suffix = stage_id.replace(".", "_")
            cls = type(
                f"Stage6ExponentDiversity{lane.upper()}{suffix}",
                (_Stage6ExponentDiversityGenerator,),
                {"_stage_id": stage_id, "_lane": lane},
            )
            GeneratorRegistry.register(f"exp_diversity_{lane}_{suffix}")(cls)
    for stage_id in ("6.10.4", "6.10.5", "6.10.6"):
        for lane in ("a", "b"):
            suffix = stage_id.replace(".", "_")
            cls = type(
                f"Stage6ExpEquationDiversity{lane.upper()}{suffix}",
                (_Stage6ExponentialEquationDiversityGenerator,),
                {"_stage_id": stage_id, "_lane": lane},
            )
            GeneratorRegistry.register(f"exp_equation_diversity_{lane}_{suffix}")(cls)


_register_stage6_exponent_diversity()


@GeneratorRegistry.register("exponent_rules_10b")
class ExponentRulesGenerator(ProblemGenerator):
    """
    Generator for exponent rule problems (Stage 10.2).

    Produces problems like:
    - "Simplify $(2^3)^2$" with answer "64" (or "2^6")
    - "Simplify $2^3 \\times 2^4$" with answer "128" (or "2^7")
    - "Simplify $\\frac{2^6}{2^2}$" with answer "16" (or "2^4")

    Generates by: pick values, compute using exponent rules.
    """

    @property
    def stage(self) -> str:
        return -2  # DEPRECATED: old Stage 10 moved out of active curriculum

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "power_of_power",
            "multiply_powers",
            "divide_powers",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate an exponent rules problem."""
        params = self.get_difficulty_params(difficulty)

        if problem_type is None:
            problem_type = random.choice(self.problem_types)

        rng = kwargs.get("_rng", random)

        if problem_type == "power_of_power":
            base = rng.randint(2, params["base_max"])
            exp1 = rng.randint(2, 4)
            exp2 = rng.randint(2, 4)
            result = base ** (exp1 * exp2)
            intermediate = base ** exp1

            problem_data = {
                "base": base,
                "exp1": exp1,
                "exp2": exp2,
                "result": result,
                "intermediate": intermediate,
                "problem_type": problem_type,
            }
            steps = self.generate_reasoning(problem_data)

            return Problem(
                question_template=f"{{{{SIMPLIFY}}}} $({base}^{{{exp1}}})^{{{exp2}}}$",
                steps=steps,
                answer=str(result),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                spin_slots={"SIMPLIFY": "SIMPLIFY"},
                numeric_answer=float(result),
                symbolic_answer=f"{base}^{{{exp1 * exp2}}}",
            )

        elif problem_type == "multiply_powers":
            base = rng.randint(2, params["base_max"])
            exp1 = rng.randint(2, 5)
            exp2 = rng.randint(2, 5)
            result = base ** (exp1 + exp2)

            problem_data = {
                "base": base,
                "exp1": exp1,
                "exp2": exp2,
                "result": result,
                "problem_type": problem_type,
            }
            steps = self.generate_reasoning(problem_data)

            return Problem(
                question_template=f"{{{{SIMPLIFY}}}} ${base}^{{{exp1}}} \\times {base}^{{{exp2}}}$",
                steps=steps,
                answer=str(result),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                spin_slots={"SIMPLIFY": "SIMPLIFY"},
                numeric_answer=float(result),
                symbolic_answer=f"{base}^{{{exp1 + exp2}}}",
            )

        else:  # divide_powers
            base = rng.randint(2, params["base_max"])
            exp1 = rng.randint(4, 7)
            exp2 = rng.randint(2, exp1 - 1)
            result = base ** (exp1 - exp2)

            problem_data = {
                "base": base,
                "exp1": exp1,
                "exp2": exp2,
                "result": result,
                "problem_type": problem_type,
            }
            steps = self.generate_reasoning(problem_data)

            return Problem(
                question_template=f"{{{{SIMPLIFY}}}} $\\frac{{{base}^{{{exp1}}}}}{{{base}^{{{exp2}}}}}$",
                steps=steps,
                answer=str(result),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                spin_slots={"SIMPLIFY": "SIMPLIFY"},
                numeric_answer=float(result),
                symbolic_answer=f"{base}^{{{exp1 - exp2}}}",
            )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "base_max": 5 + int(difficulty * 5),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        base = problem_data["base"]
        result = problem_data["result"]
        problem_type = problem_data["problem_type"]

        steps = []

        if problem_type == "power_of_power":
            exp1 = problem_data["exp1"]
            exp2 = problem_data["exp2"]
            intermediate = problem_data["intermediate"]

            steps.append(ReasoningStep(
                content=f"$({base}^{{{exp1}}})^{{{exp2}}}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"${base}^{{{exp1} \\times {exp2}}}$",
                operation="apply_rule",
                justification="(a^b)^c = a^(bc)",
            ))
            steps.append(ReasoningStep(
                content=f"$= {intermediate}^{{{exp2}}}$",
                operation="intermediate",
            ))
            steps.append(ReasoningStep(
                content=f"$= {result}$",
                operation="result",
            ))

        elif problem_type == "multiply_powers":
            exp1 = problem_data["exp1"]
            exp2 = problem_data["exp2"]

            steps.append(ReasoningStep(
                content=f"${base}^{{{exp1}}} \\times {base}^{{{exp2}}}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"${base}^{{{exp1 + exp2}}}$",
                operation="apply_rule",
                justification="a^b * a^c = a^(b+c)",
            ))
            steps.append(ReasoningStep(
                content=f"$= {result}$",
                operation="result",
            ))

        else:  # divide_powers
            exp1 = problem_data["exp1"]
            exp2 = problem_data["exp2"]

            steps.append(ReasoningStep(
                content=f"$\\frac{{{base}^{{{exp1}}}}}{{{base}^{{{exp2}}}}}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"${base}^{{{exp1 - exp2}}}$",
                operation="apply_rule",
                justification="a^b / a^c = a^(b-c)",
            ))
            steps.append(ReasoningStep(
                content=f"$= {result}$",
                operation="result",
            ))

        return tuple(steps)
