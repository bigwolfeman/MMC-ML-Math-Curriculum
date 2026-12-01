"""
Logarithm generators for Stage 10 (Advanced Mathematics).

This module provides generators for:
- Basic logarithms: log_b(a) = c (10.5)
- Logarithm properties: log(ab) = log a + log b (10.6)
- Natural logarithms and log base 10 (10.7)

All problems generate by picking the answer first, then constructing
the problem to ensure clean integer results.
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
from olympiad_data.core.symbol_spin import SCRATCH_MINUS, SCRATCH_TIMES


@GeneratorRegistry.register("logarithm_basic_10e")
class LogarithmBasicGenerator(ProblemGenerator):
    """
    Generator for basic logarithm problems (Stage 10.5).

    Produces problems like:
    - "Compute $\\log_2 8$" with answer "3"
    - "Compute $\\log_3 27$" with answer "3"
    - "Compute $\\log_5 25$" with answer "2"

    Generates by: pick base and result, compute argument = base^result.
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
            "log_small",
            "log_medium",
            "log_larger",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a basic logarithm problem."""
        params = self.get_difficulty_params(difficulty)

        if problem_type is None:
            problem_type = random.choice(self.problem_types)

        rng = kwargs.get("_rng", random)

        if problem_type == "log_small":
            base = rng.randint(2, 4)
            result = rng.randint(2, 4)
        elif problem_type == "log_medium":
            base = rng.randint(2, 5)
            result = rng.randint(2, 5)
        else:  # log_larger
            base = rng.randint(2, params["base_max"])
            result = rng.randint(2, 5)

        argument = base ** result

        problem_data = {
            "base": base,
            "argument": argument,
            "result": result,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{COMPUTE_LOG}}}} $\\log_{{{base}}} {argument}$",
            steps=steps,
            answer=str(result),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_LOG": "COMPUTE_LOG"},
            numeric_answer=float(result),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "base_max": 6 + int(difficulty * 4),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        base = problem_data["base"]
        argument = problem_data["argument"]
        result = problem_data["result"]

        steps = [
            ReasoningStep(
                content=f"$\\log_{{{base}}} {argument}$",
                operation="setup",
            ),
        ]

        steps.append(ReasoningStep(
            content=f"${base}^{{?}} = {argument}$",
            operation="convert_to_exponent",
            justification="\\log_b a = c \\iff b^c = a",
        ))

        steps.append(ReasoningStep(
            content=f"${base}^{{{result}}} = {argument}$",
            operation="find_exponent",
        ))

        steps.append(ReasoningStep(
            content=f"$= {result}$",
            operation="result",
        ))

        return tuple(steps)


# ---------------------------------------------------------------------------
# Stage 6.10.1 / 6.10.2 / 6.10.3 -- logarithms
# ---------------------------------------------------------------------------
#
# Every named case mapped to a 3-element `rng.choice` over hardcoded tuples, so
# the three substages shared one 41-instance lookup table and the `_b`
# registration reproduced `_a` byte-for-byte at every seed. The case name now
# selects the SHAPE (stated in the question, so the trace shape stays a function
# of the question) and the numbers are drawn.
#
# `_LOG_ARGUMENT_CEILING` caps the largest numeral a log argument may reach, per
# substage, following the declared `max_digits` intent of each config.

# Trace-only glyph; the question stays ASCII. Mirrors the constant in
# `algebra/exponents.py` -- the shared home for this would be
# `core/symbol_spin.py`, which this module does not own.
_MINUS = SCRATCH_MINUS
_TIMES = SCRATCH_TIMES


def _trace_num(value) -> str:
    return str(value).replace("-", _MINUS)


_LOG_ARGUMENT_CEILING = {"6.10.1": 10 ** 5, "6.10.2": 10 ** 5, "6.10.3": 10 ** 6}
_LOG_BASES = tuple(range(2, 13))
_MAX_LOG_EXPONENT = 9


def _power_table(ceiling: int):
    """`base -> (exponent, ...)` for every power of `base` inside `ceiling`."""
    return {
        base: tuple(
            exponent
            for exponent in range(0, _MAX_LOG_EXPONENT + 1)
            if base ** exponent <= ceiling
        )
        for base in _LOG_BASES
    }


def _sum_triples(table, ceiling: int, require_ordered: bool):
    """`(base, p, q)` where `base^(p+q)` still fits under `ceiling`."""
    triples = []
    for base, exponents in table.items():
        for left in exponents:
            for right in exponents:
                if require_ordered and right > left:
                    continue
                if base ** (left + right) <= ceiling:
                    triples.append((base, left, right))
    return tuple(triples)


def _power_rule_triples(table):
    """`(base, p, k)` for `log_base((base^p)^k)`.

    `p >= 2`: at `p == 1` the answer is `k`, which the question already prints as
    the outer exponent -- a verbatim copy carrying the 10-15x answer weight.
    """
    return tuple(
        (base, exponent, multiplier)
        for base, exponents in table.items()
        for exponent in exponents
        if exponent >= 2
        for multiplier in range(-9, 10)
        if multiplier != 0
    )


def _change_of_base_triples(table):
    """`(base, p, helper)` for `log_helper(base^p) / log_helper(base)`.

    `p >= 2`: at `p == 1` numerator and denominator are the same log and the
    instance is degenerate.
    """
    return tuple(
        (base, exponent, helper)
        for base, exponents in table.items()
        for exponent in exponents
        if exponent >= 2
        for helper in _LOG_BASES
        if helper != base
    )


def _log_equation_pairs(ceiling: int):
    """`(base, k)` for `log_base(x) = k`; the answer is `base^k`, so it is wide.

    `k == 2` on purpose. At `k == 1` the answer is the base, which the question
    prints -- a verbatim copy. At `k >= 3` the explicit multiplication rungs push
    past the four steps the tightest config this shape serves (6.10.1) allows.
    """
    return tuple(
        (base, 2) for base in range(2, 1000) if base * base <= ceiling
    )


def _reciprocal_powers(table):
    return tuple(
        (base, exponent)
        for base, exponents in table.items()
        for exponent in exponents
        if exponent >= 1
    )


def _boundary_powers(table, floor: int = 100):
    return tuple(
        (base, exponent)
        for base, exponents in table.items()
        for exponent in exponents
        if base ** exponent >= floor
    )


def _build_log_regimes():
    regimes = {}
    for stage_id, ceiling in _LOG_ARGUMENT_CEILING.items():
        table = _power_table(ceiling)
        regimes[stage_id] = {
            "ceiling": ceiling,
            "table": table,
            "product": _sum_triples(table, ceiling, require_ordered=False),
            "quotient": _sum_triples(table, ceiling, require_ordered=True),
            "power": _power_rule_triples(table),
            "change_of_base": _change_of_base_triples(table),
            "equation": _log_equation_pairs(ceiling),
            "reciprocal": _reciprocal_powers(table),
            "boundary": _boundary_powers(table),
        }
    return regimes


_STAGE6_LOG_REGIME = _build_log_regimes()

_AFFINE_COEFFICIENTS = tuple(
    coefficient for coefficient in range(-12, 13) if abs(coefficient) >= 2
)


class _Stage6LogDiversityGenerator(ProblemGenerator):
    """Stage 6.10.1-3 logarithm drills.

    `_lane` splits the eight shapes across the two registrations that serve each
    substage; before the split they were byte-identical at every seed and the
    second registration contributed zero instances. The stage still sees all
    eight shapes because `ShardManager` picks a generator per SAMPLE.
    """

    _stage_id = "6.10.1"
    _lane = "a"

    _ALL_TYPES = (
        "log_one",            # lane a
        "log_base",           # lane b
        "log_fraction",       # lane a
        "log_boundary_1000",  # lane b
        "product_rule",       # lane a
        "quotient_rule",      # lane b
        "power_rule",         # lane a
        "affine_domain",      # lane b
        "change_of_base",     # lane a
        "log_equation",       # lane b
    )

    @property
    def stage(self) -> str:
        return self._stage_id

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return list(self._ALL_TYPES[0 if self._lane == "a" else 1::2])

    @property
    def _regime(self) -> Dict[str, Any]:
        return _STAGE6_LOG_REGIME[self._stage_id]

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        steps = problem_data.get("steps")
        if steps is None:
            raise ValueError("Stage 6 log diversity reasoning requires precomputed steps")
        return tuple(steps)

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

    # -- lane a --------------------------------------------------------------

    def _build_log_one(self, rng, regime):
        base = rng.randint(2, 999)
        return (
            f"Evaluate log-one $\\log_{{{base}}}1$",
            "0",
            (
                ReasoningStep(f"$\\log_{{{base}}}1$", "setup"),
                ReasoningStep(f"${base}^{{0}}=1$", "exponent_form"),
                ReasoningStep("$= 0$", "result"),
            ),
        )

    def _build_log_fraction(self, rng, regime):
        base, exponent = rng.choice(regime["reciprocal"])
        value = base ** exponent
        answer = str(-exponent)
        return (
            f"Evaluate log-fraction $\\log_{{{base}}}\\frac{{1}}{{{value}}}$",
            answer,
            (
                ReasoningStep(f"$\\log_{{{base}}}\\frac{{1}}{{{value}}}$", "setup"),
                ReasoningStep(f"${value}={base}^{{{exponent}}}$", "factor_power"),
                ReasoningStep(
                    f"${base}^{{{_MINUS}{exponent}}}=\\frac{{1}}{{{value}}}$", "reciprocal"
                ),
                ReasoningStep(f"$= {_trace_num(answer)}$", "result"),
            ),
        )

    def _build_product_rule(self, rng, regime):
        base, left, right = rng.choice(regime["product"])
        first, second = base ** left, base ** right
        product = first * second
        answer = str(left + right)
        return (
            f"Simplify product-rule $\\log_{{{base}}}{first}+\\log_{{{base}}}{second}$",
            answer,
            (
                ReasoningStep(f"$\\log_{{{base}}}{first}+\\log_{{{base}}}{second}$", "setup"),
                ReasoningStep(
                    f"$\\log_{{{base}}}({first}\\cdot{second})=\\log_{{{base}}}{product}$",
                    "product",
                ),
                ReasoningStep(f"${base}^{{{left + right}}}={product}$", "exponent_form"),
                ReasoningStep(f"$= {answer}$", "result"),
            ),
        )

    def _build_power_rule(self, rng, regime):
        base, exponent, multiplier = rng.choice(regime["power"])
        value = base ** exponent
        answer = str(exponent * multiplier)
        return (
            f"Simplify power-rule $\\log_{{{base}}}({value}^{{{multiplier}}})$",
            answer,
            (
                ReasoningStep(f"$\\log_{{{base}}}({value}^{{{_trace_num(multiplier)}}})$", "setup"),
                ReasoningStep(
                    f"${_trace_num(multiplier)}\\log_{{{base}}}{value}$", "power"
                ),
                ReasoningStep(f"${base}^{{{exponent}}}={value}$", "exponent_form"),
                ReasoningStep(
                    f"$= {_trace_num(multiplier)}\\cdot{exponent}={_trace_num(answer)}$",
                    "result",
                ),
            ),
        )

    def _build_change_of_base(self, rng, regime):
        base, exponent, helper = rng.choice(regime["change_of_base"])
        value = base ** exponent
        answer = str(exponent)
        return (
            f"Simplify change-of-base "
            f"$\\frac{{\\log_{{{helper}}}{value}}}{{\\log_{{{helper}}}{base}}}$",
            answer,
            (
                ReasoningStep(
                    f"$\\frac{{\\log_{{{helper}}}{value}}}{{\\log_{{{helper}}}{base}}}$", "setup"
                ),
                ReasoningStep(f"$\\log_{{{base}}}{value}$", "change_of_base"),
                ReasoningStep(f"${base}^{{{exponent}}}={value}$", "exponent_form"),
                ReasoningStep(f"$= {answer}$", "result"),
            ),
        )

    # -- lane b --------------------------------------------------------------

    def _build_log_base(self, rng, regime):
        base = rng.randint(2, 999)
        return (
            f"Evaluate log-base $\\log_{{{base}}}{base}$",
            "1",
            (
                ReasoningStep(f"$\\log_{{{base}}}{base}$", "setup"),
                ReasoningStep(f"${base}^{{1}}={base}$", "exponent_form"),
                ReasoningStep("$= 1$", "result"),
            ),
        )

    def _build_log_boundary_1000(self, rng, regime):
        base, exponent = rng.choice(regime["boundary"])
        value = base ** exponent
        answer = str(exponent)
        return (
            f"Evaluate log-boundary-1000 $\\log_{{{base}}}{value}$",
            answer,
            (
                ReasoningStep(f"$\\log_{{{base}}}{value}$", "setup"),
                ReasoningStep(f"${base}^{{{exponent}}}={value}$", "exponent_form"),
                ReasoningStep(f"$= {answer}$", "result"),
            ),
        )

    def _build_quotient_rule(self, rng, regime):
        base, left, right = rng.choice(regime["quotient"])
        first, second = base ** left, base ** right
        ratio = base ** (left - right)
        answer = str(left - right)
        return (
            f"Simplify quotient-rule $\\log_{{{base}}}{first}-\\log_{{{base}}}{second}$",
            answer,
            (
                ReasoningStep(
                    f"$\\log_{{{base}}}{first}{_MINUS}\\log_{{{base}}}{second}$", "setup"
                ),
                ReasoningStep(
                    f"$\\log_{{{base}}}\\frac{{{first}}}{{{second}}}=\\log_{{{base}}}{ratio}$",
                    "quotient",
                ),
                ReasoningStep(f"${base}^{{{left - right}}}={ratio}$", "exponent_form"),
                ReasoningStep(f"$= {answer}$", "result"),
            ),
        )

    def _build_affine_domain(self, rng, regime):
        """`log_b(a x + c) = k`, generated answer-first so `x` is an integer."""
        base, exponent = rng.choice(regime["boundary"])
        target = base ** exponent
        coefficient = rng.choice(_AFFINE_COEFFICIENTS)
        root = rng.randint(-99, 99)
        constant = target - coefficient * root
        if constant == 0:  # the constant term must survive into the question
            constant = target
            root = 0
        sign = "+" if constant >= 0 else "-"
        answer = str(root)
        return (
            f"Solve affine-domain "
            f"$\\log_{{{base}}}({coefficient}x {sign} {abs(constant)}) = {exponent}$",
            answer,
            (
                ReasoningStep(
                    f"$\\log_{{{base}}}({_trace_num(coefficient)}x"
                    f"{'+' if constant >= 0 else _MINUS}{abs(constant)})={exponent}$",
                    "setup",
                ),
                ReasoningStep(
                    f"${_trace_num(coefficient)}x"
                    f"{'+' if constant >= 0 else _MINUS}{abs(constant)}={target}$",
                    "exponentiate",
                ),
                ReasoningStep(
                    f"${_trace_num(coefficient)}x={_trace_num(target - constant)}$", "isolate"
                ),
                ReasoningStep(f"$x={_trace_num(answer)}$", "result"),
            ),
        )


    def _build_log_equation(self, rng, regime):
        base, exponent = rng.choice(regime["equation"])
        answer = str(base ** exponent)
        rungs = tuple(
            ReasoningStep(f"${base ** rung}{_TIMES}{base}={base ** (rung + 1)}$", "multiply")
            for rung in range(1, exponent)
        )
        return (
            f"Solve log-equation $\\log_{{{base}}}x = {exponent}$",
            answer,
            (
                ReasoningStep(f"$\\log_{{{base}}}x={exponent}$", "setup"),
                ReasoningStep(f"$x={base}^{{{exponent}}}$", "exponentiate"),
                *rungs,
                ReasoningStep(f"$= {answer}$", "result"),
            ),
        )


def _register_stage6_log_diversity() -> None:
    for stage_id in ("6.10.1", "6.10.2", "6.10.3"):
        for lane in ("a", "b"):
            suffix = stage_id.replace(".", "_")
            cls = type(
                f"Stage6LogDiversity{lane.upper()}{suffix}",
                (_Stage6LogDiversityGenerator,),
                {"_stage_id": stage_id, "_lane": lane},
            )
            GeneratorRegistry.register(f"log_diversity_{lane}_{suffix}")(cls)


_register_stage6_log_diversity()


@GeneratorRegistry.register("logarithm_properties_10f")
class LogarithmPropertiesGenerator(ProblemGenerator):
    """
    Generator for logarithm property problems (Stage 10.6).

    Produces problems like:
    - "Simplify $\\log_2 4 + \\log_2 8$" with answer "5"
    - "Simplify $\\log_3 27 - \\log_3 3$" with answer "2"
    - "Simplify $\\log_2 (4 \\times 8)$" with answer "5"

    Generates by: pick values, compute using log properties.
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
            "log_add",
            "log_subtract",
            "log_product",
            "log_quotient",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a logarithm properties problem."""
        params = self.get_difficulty_params(difficulty)

        if problem_type is None:
            problem_type = random.choice(self.problem_types)

        rng = kwargs.get("_rng", random)
        base = rng.randint(2, params["base_max"])

        if problem_type == "log_add":
            a = base ** rng.randint(2, 4)
            b = base ** rng.randint(2, 4)
            result = rng.randint(2, 4) + rng.randint(2, 4)
            result_val = int(math.log(a, base) + math.log(b, base))

            problem_data = {
                "base": base,
                "a": a,
                "b": b,
                "result": result_val,
                "problem_type": problem_type,
            }
            steps = self.generate_reasoning(problem_data)

            return Problem(
                question_template=f"{{{{SIMPLIFY}}}} $\\log_{{{base}}} {a} + \\log_{{{base}}} {b}$",
                steps=steps,
                answer=str(result_val),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                spin_slots={"SIMPLIFY": "SIMPLIFY"},
                numeric_answer=float(result_val),
            )

        elif problem_type == "log_subtract":
            a = base ** rng.randint(3, 5)
            b = base ** rng.randint(2, 4)
            result_val = int(math.log(a, base) - math.log(b, base))

            problem_data = {
                "base": base,
                "a": a,
                "b": b,
                "result": result_val,
                "problem_type": problem_type,
            }
            steps = self.generate_reasoning(problem_data)

            return Problem(
                question_template=f"{{{{SIMPLIFY}}}} $\\log_{{{base}}} {a} - \\log_{{{base}}} {b}$",
                steps=steps,
                answer=str(result_val),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                spin_slots={"SIMPLIFY": "SIMPLIFY"},
                numeric_answer=float(result_val),
            )

        elif problem_type == "log_product":
            a = base ** rng.randint(2, 3)
            b = base ** rng.randint(2, 3)
            combined = a * b

            problem_data = {
                "base": base,
                "a": a,
                "b": b,
                "combined": combined,
                "problem_type": problem_type,
            }
            steps = self.generate_reasoning(problem_data)

            return Problem(
                question_template=f"{{{{SIMPLIFY}}}} $\\log_{{{base}}} ({a} \\times {b})$",
                steps=steps,
                answer=str(int(math.log(combined, base))),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                spin_slots={"SIMPLIFY": "SIMPLIFY"},
                numeric_answer=float(int(math.log(combined, base))),
            )

        else:  # log_quotient
            a = base ** rng.randint(3, 5)
            b = base ** rng.randint(2, 3)
            combined = a // b

            problem_data = {
                "base": base,
                "a": a,
                "b": b,
                "combined": combined,
                "problem_type": problem_type,
            }
            steps = self.generate_reasoning(problem_data)

            return Problem(
                question_template=f"{{{{SIMPLIFY}}}} $\\log_{{{base}}} (\\frac{{{a}}}{{{b}}})$",
                steps=steps,
                answer=str(int(math.log(combined, base))),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                spin_slots={"SIMPLIFY": "SIMPLIFY"},
                numeric_answer=float(int(math.log(combined, base))),
            )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "base_max": 4 + int(difficulty * 3),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        base = problem_data["base"]
        problem_type = problem_data["problem_type"]

        steps = []

        if problem_type == "log_add":
            a = problem_data["a"]
            b = problem_data["b"]
            result = problem_data["result"]

            steps.append(ReasoningStep(
                content=f"$\\log_{{{base}}} {a} + \\log_{{{base}}} {b}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"$\\log_{{{base}}} ({a} \\times {b})$",
                operation="apply_property",
                justification="\\log_b a + \\log_b c = \\log_b(a \\cdot c)",
            ))
            steps.append(ReasoningStep(
                content=f"$\\log_{{{base}}} {a * b}$",
                operation="multiply",
            ))
            log_a = int(math.log(a, base))
            log_b = int(math.log(b, base))
            steps.append(ReasoningStep(
                content=f"$= {log_a} + {log_b}$",
                operation="convert",
            ))
            steps.append(ReasoningStep(
                content=f"$= {result}$",
                operation="result",
            ))

        elif problem_type == "log_subtract":
            a = problem_data["a"]
            b = problem_data["b"]
            result = problem_data["result"]

            steps.append(ReasoningStep(
                content=f"$\\log_{{{base}}} {a} - \\log_{{{base}}} {b}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"$\\log_{{{base}}} (\\frac{{{a}}}{{{b}}})$",
                operation="apply_property",
                justification="\\log_b a - \\log_b c = \\log_b(a / c)",
            ))
            steps.append(ReasoningStep(
                content=f"$\\log_{{{base}}} {a // b}$",
                operation="divide",
            ))
            log_a = int(math.log(a, base))
            log_b = int(math.log(b, base))
            steps.append(ReasoningStep(
                content=f"$= {log_a} - {log_b}$",
                operation="convert",
            ))
            steps.append(ReasoningStep(
                content=f"$= {result}$",
                operation="result",
            ))

        elif problem_type == "log_product":
            a = problem_data["a"]
            b = problem_data["b"]
            combined = problem_data["combined"]

            steps.append(ReasoningStep(
                content=f"$\\log_{{{base}}} ({a} \\times {b})$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"$\\log_{{{base}}} {a} + \\log_{{{base}}} {b}$",
                operation="apply_property",
                justification="\\log_b(a \\cdot c) = \\log_b a + \\log_b c",
            ))
            log_a = int(math.log(a, base))
            log_b = int(math.log(b, base))
            steps.append(ReasoningStep(
                content=f"$= {log_a} + {log_b}$",
                operation="convert",
            ))
            steps.append(ReasoningStep(
                content=f"$= {log_a + log_b}$",
                operation="result",
            ))

        else:  # log_quotient
            a = problem_data["a"]
            b = problem_data["b"]
            combined = problem_data["combined"]

            steps.append(ReasoningStep(
                content=f"$\\log_{{{base}}} (\\frac{{{a}}}{{{b}}})$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"$\\log_{{{base}}} {a} - \\log_{{{base}}} {b}$",
                operation="apply_property",
            ))
            log_a = int(math.log(a, base))
            log_b = int(math.log(b, base))
            steps.append(ReasoningStep(
                content=f"$= {log_a} - {log_b}$",
                operation="convert",
            ))
            steps.append(ReasoningStep(
                content=f"$= {log_a - log_b}$",
                operation="result",
            ))

        return tuple(steps)


@GeneratorRegistry.register("logarithm_natural_10g")
class LogarithmNaturalGenerator(ProblemGenerator):
    """
    Generator for natural logarithm and log base 10 problems (Stage 10.7).

    Produces problems like:
    - "Compute $\\ln e^5$" with answer "5"
    - "Compute $\\log_{10} 1000$" with answer "3"
    - "Compute $\\ln 1$" with answer "0"

    Generates by: pick values that simplify nicely.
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
            "ln_exp",
            "ln_one",
            "log10_powers",
            "log10_special",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a natural log or log base 10 problem."""
        params = self.get_difficulty_params(difficulty)

        if problem_type is None:
            problem_type = random.choice(self.problem_types)

        rng = kwargs.get("_rng", random)

        if problem_type == "ln_exp":
            exp = rng.randint(2, params["exp_max"])
            result = exp

            problem_data = {
                "exp": exp,
                "result": result,
                "problem_type": problem_type,
            }
            steps = self.generate_reasoning(problem_data)

            return Problem(
                question_template=f"{{{{COMPUTE_LOG}}}} $\\ln e^{{{exp}}}$",
                steps=steps,
                answer=str(result),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                spin_slots={"COMPUTE_LOG": "COMPUTE_LOG"},
                numeric_answer=float(result),
            )

        elif problem_type == "ln_one":
            result = 0

            problem_data = {
                "result": result,
                "problem_type": problem_type,
            }
            steps = self.generate_reasoning(problem_data)

            return Problem(
                question_template=f"{{{{COMPUTE_LOG}}}} $\\ln 1$",
                steps=steps,
                answer=str(result),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                spin_slots={"COMPUTE_LOG": "COMPUTE_LOG"},
                numeric_answer=float(result),
            )

        elif problem_type == "log10_powers":
            exp = rng.randint(2, params["exp_max"])
            result = exp

            problem_data = {
                "base": 10,
                "argument": 10 ** exp,
                "result": result,
                "problem_type": problem_type,
            }
            steps = self.generate_reasoning(problem_data)

            return Problem(
                question_template=f"{{{{COMPUTER_LOG}}}} $\\log_{{10}} {10 ** exp}$",
                steps=steps,
                answer=str(result),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                spin_slots={"COMPUTE_LOG": "COMPUTE_LOG"},
                numeric_answer=float(result),
            )

        else:  # log10_special
            result = rng.choice([0, 1])
            if result == 0:
                argument = 1
            else:
                argument = 10

            problem_data = {
                "base": 10,
                "argument": argument,
                "result": result,
                "problem_type": problem_type,
            }
            steps = self.generate_reasoning(problem_data)

            return Problem(
                question_template=f"{{{{COMPUTE_LOG}}}} $\\log_{{10}} {argument}$",
                steps=steps,
                answer=str(result),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                spin_slots={"COMPUTE_LOG": "COMPUTE_LOG"},
                numeric_answer=float(result),
            )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "exp_max": 3 + int(difficulty * 4),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        result = problem_data["result"]
        problem_type = problem_data["problem_type"]

        steps = []

        if problem_type == "ln_exp":
            exp = problem_data["exp"]

            steps.append(ReasoningStep(
                content=f"$\\ln e^{{{exp}}}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"${exp} \\cdot \\ln e$",
                operation="apply_property",
                justification="\\ln(a^b) = b \\cdot \\ln a",
            ))
            steps.append(ReasoningStep(
                content=f"${exp} \\cdot 1$",
                operation="simplify",
                justification="\\ln e = 1",
            ))
            steps.append(ReasoningStep(
                content=f"$= {result}$",
                operation="result",
            ))

        elif problem_type == "ln_one":
            steps.append(ReasoningStep(
                content=f"$\\ln 1$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"$= 0$",
                operation="result",
                justification="\\ln 1 = 0",
            ))

        elif problem_type == "log10_powers":
            argument = problem_data["argument"]

            steps.append(ReasoningStep(
                content=f"$\\log_{{10}} {argument}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"$10^{{{result}}} = {argument}$",
                operation="convert",
            ))
            steps.append(ReasoningStep(
                content=f"$= {result}$",
                operation="result",
            ))

        else:  # log10_special
            argument = problem_data["argument"]

            steps.append(ReasoningStep(
                content=f"$\\log_{{10}} {argument}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"$= {result}$",
                operation="result",
            ))

        return tuple(steps)
