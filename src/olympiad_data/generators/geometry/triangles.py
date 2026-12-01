"""
Triangle-related generators for Stage 9 geometry.

This module provides generators for:
- Pythagorean theorem problems (using clean triples)
- Similar triangles (proportional sides)

Uses Pythagorean triples: (3,4,5), (5,12,13), (8,15,17), (7,24,25)
and their multiples for clean integer answers.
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
from olympiad_data.core.symbol_spin import SCRATCH_TIMES, SCRATCH_DIV
from olympiad_data.core.digit_format import format_answer


# Pythagorean triples for clean answers
PYTHAGOREAN_TRIPLES = [
    (3, 4, 5),
    (5, 12, 13),
    (8, 15, 17),
    (7, 24, 25),
    (20, 21, 29),
    (9, 40, 41),
]


@GeneratorRegistry.register("pythagorean_theorem")
class PythagoreanTheoremGenerator(ProblemGenerator):
    """
    Generator for Pythagorean theorem problems (Stage 9).

    Produces problems using clean Pythagorean triples:
    - Find hypotenuse given two legs
    - Find leg given hypotenuse and other leg

    Uses triples like (3,4,5), (5,12,13), (8,15,17) and their
    integer multiples for clean answers.

    Difficulty scaling:
    - 0.0-0.3: Basic triples, find hypotenuse
    - 0.3-0.6: Basic triples, find any side
    - 0.6-0.8: Scaled triples (multiples)
    - 0.8-1.0: Larger scaled triples, find leg
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use staged geometry generators

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return ["find_hypotenuse", "find_leg"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a Pythagorean theorem problem."""
        if problem_type is None:
            problem_type = self._select_problem_type(difficulty)

        # Select a triple and scale it
        params = self._get_params(difficulty)
        triple = random.choice(params["triples"])
        scale = random.randint(params["scale_min"], params["scale_max"])

        a, b, c = triple[0] * scale, triple[1] * scale, triple[2] * scale

        if problem_type == "find_hypotenuse":
            return self._generate_find_hypotenuse(a, b, c, difficulty)
        else:  # find_leg
            return self._generate_find_leg(a, b, c, difficulty)

    def _select_problem_type(self, difficulty: float) -> str:
        """Select problem type based on difficulty."""
        if difficulty < 0.4:
            return "find_hypotenuse"
        else:
            return random.choice(self.problem_types)

    def _generate_find_hypotenuse(
        self, a: int, b: int, c: int, difficulty: float
    ) -> Problem:
        """Generate problem: find c given a, b."""
        a_sq = a * a
        b_sq = b * b
        c_sq = c * c

        steps = (
            ReasoningStep(
                content="{{BY_THEOREM}} Pythagorean Theorem: $a^2 + b^2 = c^2$",
                operation="theorem",
                justification="Pythagorean Theorem",
            ),
            ReasoningStep(
                content=f"${a}^2 + {b}^2 = c^2$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"${a_sq} + {b_sq} = c^2$",
                operation="square",
            ),
            ReasoningStep(
                content=f"${c_sq} = c^2$",
                operation="add",
            ),
            ReasoningStep(
                content=f"$c = \\sqrt{{{c_sq}}}$",
                operation="sqrt",
            ),
            ReasoningStep(
                content=f"$c = {c}$",
                operation="result",
            ),
        )

        return Problem(
            question_template=f"{{{{FIND_QUERY}}}} the hypotenuse of a right triangle with legs ${a}$ and ${b}$.",
            steps=steps,
            answer=format_answer(c),
            stage=self.stage,
            domain=self.domain,
            problem_type="find_hypotenuse",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(c),
        )

    def _generate_find_leg(
        self, a: int, b: int, c: int, difficulty: float
    ) -> Problem:
        """Generate problem: find one leg given hypotenuse and other leg."""
        # Randomly decide which leg to find
        find_a = random.choice([True, False])

        if find_a:
            known_leg, unknown_leg = b, a
        else:
            known_leg, unknown_leg = a, b

        c_sq = c * c
        known_sq = known_leg * known_leg
        unknown_sq = unknown_leg * unknown_leg

        steps = (
            ReasoningStep(
                content="{{BY_THEOREM}} Pythagorean Theorem: $a^2 + b^2 = c^2$",
                operation="theorem",
                justification="Pythagorean Theorem",
            ),
            ReasoningStep(
                content="$x^2 = c^2 - b^2$",
                operation="rearrange",
                justification="isolate unknown",
            ),
            ReasoningStep(
                content=f"$x^2 + {known_leg}^2 = {c}^2$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"$x^2 + {known_sq} = {c_sq}$",
                operation="square",
            ),
            ReasoningStep(
                content=f"$x^2 = {c_sq} - {known_sq}$",
                operation="isolate",
            ),
            ReasoningStep(
                content=f"$x^2 = {unknown_sq}$",
                operation="subtract",
            ),
            ReasoningStep(
                content=f"$x = \\sqrt{{{unknown_sq}}}$",
                operation="sqrt",
            ),
            ReasoningStep(
                content=f"$x = {unknown_leg}$",
                operation="result",
            ),
        )

        return Problem(
            question_template=f"{{{{FIND_QUERY}}}} the missing leg of a right triangle with hypotenuse ${c}$ and one leg ${known_leg}$.",
            steps=steps,
            answer=format_answer(unknown_leg),
            stage=self.stage,
            domain=self.domain,
            problem_type="find_leg",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(unknown_leg),
        )

    def _get_params(self, difficulty: float) -> Dict[str, Any]:
        """Get triple selection and scaling based on difficulty."""
        if difficulty < 0.3:
            return {
                "triples": PYTHAGOREAN_TRIPLES[:2],  # (3,4,5), (5,12,13)
                "scale_min": 1,
                "scale_max": 1,
            }
        elif difficulty < 0.6:
            return {
                "triples": PYTHAGOREAN_TRIPLES[:3],
                "scale_min": 1,
                "scale_max": 2,
            }
        elif difficulty < 0.8:
            return {
                "triples": PYTHAGOREAN_TRIPLES[:4],
                "scale_min": 1,
                "scale_max": 3,
            }
        else:
            return {
                "triples": PYTHAGOREAN_TRIPLES,
                "scale_min": 2,
                "scale_max": 4,
            }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly - problem type handlers generate steps."""
        return ()


@GeneratorRegistry.register("similar_triangles")
class SimilarTrianglesGenerator(ProblemGenerator):
    """
    Generator for similar triangles problems (Stage 9).

    Produces problems involving:
    - Finding unknown side using proportions
    - Scale factor calculations

    Uses integer scale factors for clean answers.

    Difficulty scaling:
    - 0.0-0.3: Simple 2x or 3x scaling
    - 0.3-0.6: Various integer scales
    - 0.6-0.8: Find scale factor, then side
    - 0.8-1.0: More complex proportions
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use staged geometry generators

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return ["find_side", "find_scale_factor"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a similar triangles problem."""
        if problem_type is None:
            problem_type = self._select_problem_type(difficulty)

        if problem_type == "find_side":
            return self._generate_find_side(difficulty)
        else:  # find_scale_factor
            return self._generate_find_scale_factor(difficulty)

    def _select_problem_type(self, difficulty: float) -> str:
        """Select problem type based on difficulty."""
        if difficulty < 0.5:
            return "find_side"
        else:
            return random.choice(self.problem_types)

    def _generate_find_side(self, difficulty: float) -> Problem:
        """Generate problem: find unknown side using similar triangles."""
        params = self._get_params(difficulty)

        # Generate small triangle sides
        a1 = random.randint(params["side_min"], params["side_max"])
        b1 = random.randint(params["side_min"], params["side_max"])
        c1 = random.randint(params["side_min"], params["side_max"])

        # Scale factor for similar triangle
        k = random.randint(params["scale_min"], params["scale_max"])

        # Large triangle sides (one will be unknown)
        a2, b2, c2 = a1 * k, b1 * k, c1 * k

        # Choose which side is unknown
        unknown_idx = random.randint(0, 2)
        small_sides = [a1, b1, c1]
        large_sides = [a2, b2, c2]

        known_small = small_sides[0]
        known_large = large_sides[0]
        unknown_small = small_sides[unknown_idx] if unknown_idx != 0 else small_sides[1]
        unknown_large = large_sides[unknown_idx] if unknown_idx != 0 else large_sides[1]

        steps = (
            ReasoningStep(
                content="{{BY_THEOREM}} Similar triangles have proportional sides",
                operation="theorem",
                justification="similar triangles property",
            ),
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} Corresponding sides: ${known_small}$ and ${known_large}$",
                operation="identify",
            ),
            ReasoningStep(
                content=f"$\\frac{{{unknown_small}}}{{{unknown_large}}} = \\frac{{{known_small}}}{{{known_large}}}$",
                operation="setup_proportion",
            ),
            ReasoningStep(
                content=f"$\\frac{{{unknown_small}}}{{x}} = \\frac{{{known_small}}}{{{known_large}}}$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"$x = \\frac{{{unknown_small} {SCRATCH_TIMES} {known_large}}}{{{known_small}}}$",
                operation="cross_multiply",
            ),
            ReasoningStep(
                content=f"$x = \\frac{{{unknown_small * known_large}}}{{{known_small}}}$",
                operation="multiply",
            ),
            ReasoningStep(
                content=f"$x = {unknown_large}$",
                operation="result",
            ),
        )

        return Problem(
            question_template=(
                f"Triangles $ABC$ and $DEF$ are similar. "
                f"If $AB = {known_small}$, $DE = {known_large}$, and $BC = {unknown_small}$, "
                f"{{{{FIND_QUERY}}}} the length of $EF$."
            ),
            steps=steps,
            answer=format_answer(unknown_large),
            stage=self.stage,
            domain=self.domain,
            problem_type="find_side",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(unknown_large),
        )

    def _generate_find_scale_factor(self, difficulty: float) -> Problem:
        """Generate problem: find scale factor between similar triangles."""
        params = self._get_params(difficulty)

        # Generate small triangle side
        small_side = random.randint(params["side_min"], params["side_max"])

        # Scale factor
        k = random.randint(params["scale_min"], params["scale_max"])

        # Large triangle corresponding side
        large_side = small_side * k

        steps = (
            ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} Scale factor $k = \\frac{{larger}}{{smaller}}$",
                operation="theorem",
                justification="scale factor definition",
            ),
            ReasoningStep(
                content=f"$k = \\frac{{{large_side}}}{{{small_side}}}$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"$k = {k}$",
                operation="result",
            ),
        )

        return Problem(
            question_template=(
                f"Triangles $PQR$ and $STU$ are similar. "
                f"If $PQ = {small_side}$ corresponds to $ST = {large_side}$, "
                f"{{{{FIND_QUERY}}}} the scale factor from $\\triangle PQR$ to $\\triangle STU$."
            ),
            steps=steps,
            answer=format_answer(k),
            stage=self.stage,
            domain=self.domain,
            problem_type="find_scale_factor",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(k),
        )

    def _get_params(self, difficulty: float) -> Dict[str, Any]:
        """Get parameters based on difficulty."""
        if difficulty < 0.3:
            return {"side_min": 2, "side_max": 6, "scale_min": 2, "scale_max": 3}
        elif difficulty < 0.6:
            return {"side_min": 3, "side_max": 10, "scale_min": 2, "scale_max": 4}
        elif difficulty < 0.8:
            return {"side_min": 4, "side_max": 12, "scale_min": 2, "scale_max": 5}
        else:
            return {"side_min": 5, "side_max": 15, "scale_min": 3, "scale_max": 6}

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly - problem type handlers generate steps."""
        return ()
