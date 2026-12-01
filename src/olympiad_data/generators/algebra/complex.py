"""Complex-number arithmetic generators.

All three are QUARANTINED on the stage ``-2`` sentinel -- registered, but not
named by any curriculum stage, so nothing here reaches training data today:

- ``complex_basic_10n``    -- ``(a+bi) +/- (c+di)``, modulus, conjugate
- ``complex_multiply_10o`` -- ``(a+bi)(c+di)`` by FOIL with ``i^2 = -1``
- ``complex_divide_10p``   -- ``(a+bi)/(c+di)`` by conjugate rationalization

D-17 (2026-08-01) kept all three rather than deleting them, on evidence. Swept
every live (stage != -2) generator for complex arithmetic:

- ``complex_plane_notation_bridge_11_18`` teaches modulus and conjugate, and
  multiplication ONLY by the fixed multipliers ``i`` / ``-i``.
- ``verified_goal_73_1`` / ``73_4`` / ``73_7`` do general multiplication and
  conjugate-division, but only fused inside an expression tree at band 73.

So the isolated drills -- general ``(a+bi)(c+di)`` FOIL, general
``(a+bi)/(c+di)`` rationalization, and plain two-term addition/subtraction --
exist NOWHERE live, and band 73 has no earlier on-ramp to them. That is a
genuine gap, not a duplicate, which is what earns these three a repair instead
of a delete.

Their ``{{COMPUTE}}`` slot (unregistered -- the spinner left it in the string
verbatim) is now ``{{COMPUTE_QUERY}}``. **Slot-clean, not graduation-ready**:
they predate the canonical trace DSL (``given:``/``goal:``/``use:``/``check:``)
and have no certification oracle.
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


def _format_complex(a: int, b: int) -> str:
    """Format a+bi in standard form."""
    if b == 0:
        return str(a)
    elif a == 0:
        if b == 1:
            return "i"
        elif b == -1:
            return "-i"
        else:
            return f"{b}i"
    else:
        if b == 1:
            return f"{a} + i"
        elif b == -1:
            return f"{a} - i"
        elif b > 0:
            return f"{a} + {b}i"
        else:
            return f"{a} - {abs(b)}i"


@GeneratorRegistry.register("complex_basic_10n")
class ComplexBasicGenerator(ProblemGenerator):
    """
    Generator for basic complex number problems (Stage 10.14).

    Produces problems like:
    - "Compute $(3+2i) + (1+4i)$" with answer "4+6i"
    - "Compute $(5+3i) - (2+i)$" with answer "3+2i"

    Generates by: pick real and imaginary parts, compute sum/difference.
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
            "complex_add",
            "complex_sub",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a basic complex number problem."""
        params = self.get_difficulty_params(difficulty)

        # D-18: `_rng` MUST be resolved BEFORE the lane is drawn. Drawing the
        # lane from the global `random` module made `generate(_rng=Random(s))`
        # non-reproducible -- the same seed picked a different problem_type on
        # every run, so every audit and the shard writer were sampling a
        # distribution they could not replay.
        rng = kwargs.get("_rng", random)

        if problem_type is None:
            problem_type = rng.choice(self.problem_types)

        a1 = rng.randint(params["a_min"], params["a_max"])
        b1 = rng.randint(params["b_min"], params["b_max"])
        a2 = rng.randint(params["a_min"], params["a_max"])
        b2 = rng.randint(params["b_min"], params["b_max"])

        if problem_type == "complex_add":
            a_res = a1 + a2
            b_res = b1 + b2
            op = "+"
            z1 = _format_complex(a1, b1)
            z2 = _format_complex(a2, b2)
        else:
            a_res = a1 - a2
            b_res = b1 - b2
            op = "-"
            z1 = _format_complex(a1, b1)
            z2 = _format_complex(a2, b2)

        answer = _format_complex(a_res, b_res)

        problem_data = {
            "a1": a1,
            "b1": b1,
            "a2": a2,
            "b2": b2,
            "a_res": a_res,
            "b_res": b_res,
            "op": op,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        question = f"{{{{COMPUTE_QUERY}}}} $({z1}) {op} ({z2})$"

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(a_res),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "a_min": 1,
            "a_max": 3 + int(difficulty * 4),
            "b_min": 1,
            "b_max": 2 + int(difficulty * 3),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        a1 = problem_data["a1"]
        b1 = problem_data["b1"]
        a2 = problem_data["a2"]
        b2 = problem_data["b2"]
        a_res = problem_data["a_res"]
        b_res = problem_data["b_res"]
        op = problem_data["op"]
        problem_type = problem_data["problem_type"]

        z1 = _format_complex(a1, b1)
        z2 = _format_complex(a2, b2)

        steps = [
            ReasoningStep(
                content=f"$({z1}) {op} ({z2})$",
                operation="setup",
            ),
        ]

        steps.append(ReasoningStep(
            content=f"$({a1} {op} {a2}) + ({b1} {op} {b2})i$",
            operation="separate",
        ))

        steps.append(ReasoningStep(
            content=f"$= {a_res} + {b_res}i$",
            operation="combine",
        ))

        steps.append(ReasoningStep(
            content=f"$= {_format_complex(a_res, b_res)}$",
            operation="result",
        ))

        return tuple(steps)


@GeneratorRegistry.register("complex_multiply_10o")
class ComplexMultiplyGenerator(ProblemGenerator):
    """
    Generator for complex multiplication problems (Stage 10.15).

    Produces problems like:
    - "Compute $(3+2i)(1+4i)$" with answer "-5+14i"
    - "Compute $(2+i)(2-i)$" with answer "5"

    Generates by: pick values, compute product.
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
            "complex_mult",
            "complex_conjugate",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a complex multiplication problem."""
        params = self.get_difficulty_params(difficulty)

        # D-18: `_rng` MUST be resolved BEFORE the lane is drawn. Drawing the
        # lane from the global `random` module made `generate(_rng=Random(s))`
        # non-reproducible -- the same seed picked a different problem_type on
        # every run, so every audit and the shard writer were sampling a
        # distribution they could not replay.
        rng = kwargs.get("_rng", random)

        if problem_type is None:
            problem_type = rng.choice(self.problem_types)

        if problem_type == "complex_conjugate":
            a = rng.randint(params["a_min"], params["a_max"])
            b = rng.randint(1, params["b_max"])
            a1, b1 = a, b
            a2, b2 = a, -b
        else:
            a1 = rng.randint(params["a_min"], params["a_max"])
            b1 = rng.randint(params["b_min"], params["b_max"])
            a2 = rng.randint(params["a_min"], params["a_max"])
            b2 = rng.randint(params["b_min"], params["b_max"])

        a_res = a1 * a2 - b1 * b2
        b_res = a1 * b2 + a2 * b1

        answer = _format_complex(a_res, b_res)

        problem_data = {
            "a1": a1,
            "b1": b1,
            "a2": a2,
            "b2": b2,
            "a_res": a_res,
            "b_res": b_res,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        z1 = _format_complex(a1, b1)
        z2 = _format_complex(a2, b2)

        question = f"{{{{COMPUTE_QUERY}}}} $({z1}) \\times ({z2})$"

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(a_res),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "a_min": 1,
            "a_max": 2 + int(difficulty * 3),
            "b_min": 1,
            "b_max": 2 + int(difficulty * 2),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        a1 = problem_data["a1"]
        b1 = problem_data["b1"]
        a2 = problem_data["a2"]
        b2 = problem_data["b2"]
        a_res = problem_data["a_res"]
        b_res = problem_data["b_res"]
        problem_type = problem_data["problem_type"]

        z1 = _format_complex(a1, b1)
        z2 = _format_complex(a2, b2)

        steps = [
            ReasoningStep(
                content=f"$({z1}) \\times ({z2})$",
                operation="setup",
            ),
        ]

        steps.append(ReasoningStep(
            content=f"${a1}\\times{a2} + {a1}\\times({b2}i) + ({b1}i)\\times{a2} + ({b1}i)\\times({b2}i)$",
            operation="distribute",
            justification="FOIL",
        ))

        steps.append(ReasoningStep(
            content=f"${a1*a2} + {a1*b2}i + {a2*b1}i + ({b1*b2}i^2)$",
            operation="expand",
        ))

        if b1 * b2 != 0:
            steps.append(ReasoningStep(
                content=f"${a1*a2} + ({a1*b2 + a2*b1})i + ({b1*b2})(-1)$",
                operation="simplify",
                justification="i^2 = -1",
            ))

        steps.append(ReasoningStep(
            content=f"$= {a_res} + {b_res}i$",
            operation="combine",
        ))

        steps.append(ReasoningStep(
            content=f"$= {_format_complex(a_res, b_res)}$",
            operation="result",
        ))

        return tuple(steps)


@GeneratorRegistry.register("complex_divide_10p")
class ComplexDivideGenerator(ProblemGenerator):
    """
    Generator for complex division problems (Stage 10.16).

    Produces problems like:
    - "Compute $\\frac{5+10i}{2+i}$" with answer "4+2i"

    Generates by: pick numerator and denominator, rationalize.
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
            "complex_div",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a complex division problem."""
        params = self.get_difficulty_params(difficulty)

        # D-18: `_rng` MUST be resolved BEFORE the lane is drawn. Drawing the
        # lane from the global `random` module made `generate(_rng=Random(s))`
        # non-reproducible -- the same seed picked a different problem_type on
        # every run, so every audit and the shard writer were sampling a
        # distribution they could not replay.
        rng = kwargs.get("_rng", random)

        if problem_type is None:
            problem_type = rng.choice(self.problem_types)

        a2 = rng.randint(params["a_min"], params["a_max"])
        b2 = rng.randint(params["b_min"], params["b_max"])

        a1 = a2 * rng.randint(1, 3) + b2 * rng.randint(0, 2)
        b1 = a2 * rng.randint(0, 2) + b2 * rng.randint(1, 3)

        denom = a2 * a2 + b2 * b2
        a_res = (a1 * a2 + b1 * b2) // denom
        b_res = (b1 * a2 - a1 * b2) // denom

        answer = _format_complex(a_res, b_res)

        problem_data = {
            "a1": a1,
            "b1": b1,
            "a2": a2,
            "b2": b2,
            "denom": denom,
            "a_res": a_res,
            "b_res": b_res,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        z1 = _format_complex(a1, b1)
        z2 = _format_complex(a2, b2)
        z2_conj = _format_complex(a2, -b2)

        question = f"{{{{COMPUTE_QUERY}}}} $\\frac{{{z1}}}{{{z2}}}$"

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(a_res),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "a_min": 1,
            "a_max": 2 + int(difficulty * 2),
            "b_min": 1,
            "b_max": 2 + int(difficulty * 2),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        a1 = problem_data["a1"]
        b1 = problem_data["b1"]
        a2 = problem_data["a2"]
        b2 = problem_data["b2"]
        denom = problem_data["denom"]
        a_res = problem_data["a_res"]
        b_res = problem_data["b_res"]

        z1 = _format_complex(a1, b1)
        z2 = _format_complex(a2, b2)
        z2_conj = _format_complex(a2, -b2)

        steps = [
            ReasoningStep(
                content=f"$\\frac{{{z1}}}{{{z2}}}$",
                operation="setup",
            ),
        ]

        steps.append(ReasoningStep(
                content=f"$\\frac{{{z1} \\times {z2_conj}}}{{{z2} \\times {z2_conj}}}$",
                operation="rationalize",
                justification="multiply by conjugate",
        ))

        num = f"({a1})({a2}) + ({a1})({-b2}i) + ({b1}i)({a2}) + ({b1}i)({-b2}i)"
        steps.append(ReasoningStep(
            content=f"$\\frac{{{num}}}{{{a2}^2 + {b2}^2}}$",
                operation="multiply",
        ))

        steps.append(ReasoningStep(
            content=f"$\\frac{{{a1*a2 + b1*b2} + ({b1*a2 - a1*b2})i}}{{{denom}}}$",
            operation="simplify",
        ))

        steps.append(ReasoningStep(
            content=f"$= {_format_complex(a_res, b_res)}$",
            operation="result",
        ))

        return tuple(steps)
