"""
Linear equation generators for Stage 5 (Algebra).

This module provides generators for:
- One-step linear equations (Stages 5.2, 5.3, 5.4)
- Two-step linear equations (Stage 5.5)

Substage mapping:
  5.2 — addition equations (x + b = c)
  5.3 — subtraction equations (x - b = c)
  5.4 — multiplication/division equations (ax = c, x/a = c)
  5.5 — two-step equations (ax + b = c, ax - b = c)

All problems generate by picking the answer first, then constructing
the equation to ensure integer solutions.
"""

import random
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.geometry.strategy_common import spin_question
from olympiad_data.core.digit_format import format_answer
from olympiad_data.language.query_templates import slots_in, solve_phrasings


# ---------------------------------------------------------------------------
# Stage ID → problem type mapping
# ---------------------------------------------------------------------------

_SUBSTAGE_TYPES: Dict[str, List[str]] = {
    "5.2": ["one_step_addition"],
    "5.3": ["one_step_subtraction"],
    "5.4": ["one_step_multiplication", "one_step_division"],
}

_TYPE_TO_SUBSTAGE: Dict[str, str] = {
    "one_step_addition": "5.2",
    "one_step_subtraction": "5.3",
    "one_step_multiplication": "5.4",
    "one_step_division": "5.4",
}


@GeneratorRegistry.register("linear_equation_one_step")
class OneStepLinearEquationGenerator(ProblemGenerator):
    """
    Generator for one-step linear equations (Stages 5.2 / 5.3 / 5.4).

    Produces problems like:
    - "Solve $x + 5 = 12$" with answer "7"   → stage 5.2
    - "Solve $x - 4 = 9$" with answer "13"   → stage 5.3
    - "Solve $3x = 15$" with answer "5"       → stage 5.4
    - "Solve \\frac{x}{4} = 3" with answer "12" → stage 5.4

    Accepts an optional ``stage_id`` in __init__ to restrict to a single
    substage.  When not provided all three substages are sampled uniformly.

    Generates by: pick x, then construct the equation.
    """

    def __init__(self, stage_id: Optional[str] = None) -> None:
        if stage_id is not None and stage_id not in _SUBSTAGE_TYPES:
            raise ValueError(
                f"stage_id must be one of {list(_SUBSTAGE_TYPES)}, got {stage_id!r}"
            )
        self._stage_id = stage_id

    @property
    def stage(self) -> int:
        return 5

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        if self._stage_id is not None:
            return list(_SUBSTAGE_TYPES[self._stage_id])
        return ["one_step_addition", "one_step_subtraction", "one_step_multiplication", "one_step_division"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a one-step linear equation problem."""
        rng = _rng if _rng is not None else random.Random()
        params = self.get_difficulty_params(difficulty)

        # Pick problem type if not specified
        if problem_type is None:
            problem_type = rng.choice(self.problem_types)

        # Derive the substage for this specific problem
        substage = _TYPE_TO_SUBSTAGE[problem_type]

        # Pick x first (the answer)
        x = rng.randint(params["x_min"], params["x_max"])

        # Generate the equation based on type
        if problem_type == "one_step_addition":
            # x + b = c
            b = rng.randint(params["coef_min"], params["coef_max"])
            c = x + b
            equation = f"x + {b:,} = {c:,}"
            operation_name = "subtract"
            operation_value = b

        elif problem_type == "one_step_subtraction":
            # x - b = c
            b = rng.randint(params["coef_min"], params["coef_max"])
            c = x - b
            equation = f"x - {b:,} = {c:,}"
            operation_name = "add"
            operation_value = b

        elif problem_type == "one_step_multiplication":
            # ax = c
            a = rng.randint(2, params["coef_max"])
            c = a * x
            equation = f"{a:,}x = {c:,}"
            operation_name = "divide_by"
            operation_value = a

        else:  # one_step_division
            # x/a = c, so x = a*c — generate c first then derive x
            a = rng.randint(2, params["coef_max"])
            c = rng.randint(1, params["x_max"] // a)
            x = a * c
            equation = f"\\frac{{x}}{{{a:,}}} = {c:,}"
            operation_name = "multiply_by"
            operation_value = a

        problem_data = {
            "x": x,
            "equation": equation,
            "problem_type": problem_type,
            "operation_name": operation_name,
            "operation_value": operation_value,
            "substage": substage,
        }
        steps = self.generate_reasoning(problem_data)

        # D-19: the marker used to be spliced bare and with no terminal
        # punctuation ("What value satisfies $x/2 = 9$"). `solve_phrasings`
        # pairs each complement-taking bank with its complement and terminates
        # every variant with "?" -- and the draw is the LAST rng event here, so
        # the equation is bit-identical whichever phrasing wins.
        question_template = spin_question(rng, *solve_phrasings(f"${equation}$"))

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=format_answer(x),
            stage=substage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots=slots_in(question_template),
            numeric_answer=float(x),
            symbolic_answer=f"x = {x:,}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for one-step linear equation."""
        x = problem_data["x"]
        equation = problem_data["equation"]
        problem_type = problem_data["problem_type"]
        operation_name = problem_data["operation_name"]
        operation_value = problem_data["operation_value"]

        steps = [
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} ${equation}$",
                operation="setup",
            ),
        ]

        # Add operation step based on type
        if problem_type == "one_step_addition":
            steps.append(ReasoningStep(
                content=f"$x = {x:,}$",
                operation="subtract",
            ))
        elif problem_type == "one_step_subtraction":
            steps.append(ReasoningStep(
                content=f"$x = {x:,}$",
                operation="add",
            ))
        elif problem_type == "one_step_multiplication":
            steps.append(ReasoningStep(
                content=f"$x = {x:,}$",
                operation="divide",
            ))
        else:  # division
            steps.append(ReasoningStep(
                content=f"$x = {x:,}$",
                operation="multiply",
            ))

        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} $x = {x:,}$",
            operation="result",
        ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to coefficient and value ranges."""
        if difficulty < 0.3:
            return {"x_min": 1, "x_max": 10, "coef_min": 1, "coef_max": 5}
        elif difficulty < 0.7:
            return {"x_min": 1, "x_max": 20, "coef_min": 2, "coef_max": 9}
        else:
            return {"x_min": 5, "x_max": 50, "coef_min": 5, "coef_max": 12}


@GeneratorRegistry.register("linear_equation_two_step")
class TwoStepLinearEquationGenerator(ProblemGenerator):
    """
    Generator for two-step linear equations (Stage 5.5).

    Produces problems like:
    - "Solve $2x + 3 = 11$" with answer "4"
    - "Solve $3x - 5 = 10$" with answer "5"

    Generates by: pick x, then construct ax + b = c.
    """

    @property
    def stage(self) -> int:
        return 5

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["two_step_add", "two_step_subtract"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a two-step linear equation problem."""
        rng = _rng if _rng is not None else random.Random()
        params = self.get_difficulty_params(difficulty)

        # Pick problem type if not specified
        if problem_type is None:
            problem_type = rng.choice(self.problem_types)

        # Pick x first (the answer)
        x = rng.randint(params["x_min"], params["x_max"])

        # Pick coefficient a
        a = rng.randint(params["a_min"], params["a_max"])

        # Generate ax + b = c or ax - b = c
        b = rng.randint(params["b_min"], params["b_max"])
        ax = a * x

        if problem_type == "two_step_add":
            c = ax + b
            equation = f"{a}x + {b:,} = {c:,}"
        else:  # two_step_subtract
            c = ax - b
            equation = f"{a}x - {b:,} = {c:,}"

        problem_data = {
            "x": x,
            "a": a,
            "b": b,
            "c": c,
            "ax": ax,
            "equation": equation,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        # D-19: the marker used to be spliced bare and with no terminal
        # punctuation ("What value satisfies $x/2 = 9$"). `solve_phrasings`
        # pairs each complement-taking bank with its complement and terminates
        # every variant with "?" -- and the draw is the LAST rng event here, so
        # the equation is bit-identical whichever phrasing wins.
        question_template = spin_question(rng, *solve_phrasings(f"${equation}$"))

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=format_answer(x),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots=slots_in(question_template),
            numeric_answer=float(x),
            symbolic_answer=f"x = {x:,}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for two-step linear equation."""
        x = problem_data["x"]
        a = problem_data["a"]
        b = problem_data["b"]
        c = problem_data["c"]
        ax = problem_data["ax"]
        problem_type = problem_data["problem_type"]

        op = "+" if problem_type == "two_step_add" else "-"

        steps = [
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} ${a}x {op} {b:,} = {c:,}$",
                operation="setup",
            ),
        ]

        # Step 1: Isolate the term with x
        if problem_type == "two_step_add":
            steps.append(ReasoningStep(
                content=f"${a}x = {ax:,}$",
                operation="subtract",
            ))
        else:
            steps.append(ReasoningStep(
                content=f"${a}x = {ax:,}$",
                operation="add",
            ))

        # Step 2: Divide by coefficient
        steps.append(ReasoningStep(
            content=f"$x = {x:,}$",
            operation="divide",
        ))

        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} $x = {x:,}$",
            operation="result",
        ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to coefficient and value ranges."""
        if difficulty < 0.3:
            return {"x_min": 1, "x_max": 10, "a_min": 2, "a_max": 5, "b_min": 1, "b_max": 10}
        elif difficulty < 0.7:
            return {"x_min": 1, "x_max": 15, "a_min": 2, "a_max": 9, "b_min": 1, "b_max": 20}
        else:
            return {"x_min": 5, "x_max": 25, "a_min": 3, "a_max": 12, "b_min": 5, "b_max": 30}

    def validate(self, problem: Problem) -> bool:
        """Validate the equation solution."""
        if problem.numeric_answer is None:
            return False
        return True


@GeneratorRegistry.register("linear_equation")
class LinearEquationGenerator(ProblemGenerator):
    """
    General linear equation generator (Stage 5).

    Combines one-step and two-step equations.
    Delegates to appropriate sub-generators based on difficulty.
    """

    def __init__(self):
        self._one_step = OneStepLinearEquationGenerator()
        self._two_step = TwoStepLinearEquationGenerator()

    @property
    def stage(self) -> int:
        return 5

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return self._one_step.problem_types + self._two_step.problem_types

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """Generate a linear equation problem."""
        rng = _rng if _rng is not None else random.Random()

        # Low difficulty: one-step, high difficulty: two-step
        if problem_type is not None:
            if problem_type in self._one_step.problem_types:
                return self._one_step.generate(problem_type, difficulty, _rng=rng)
            else:
                return self._two_step.generate(problem_type, difficulty, _rng=rng)

        # Random selection based on difficulty
        if rng.random() < 0.6 - difficulty * 0.4:
            return self._one_step.generate(difficulty=difficulty, _rng=rng)
        else:
            return self._two_step.generate(difficulty=difficulty, _rng=rng)

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Delegate to appropriate sub-generator."""
        # This is handled by sub-generators
        return ()
