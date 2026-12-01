"""
Angle-related generators for Stage 9 geometry.

This module provides generators for:
- Angle sum in triangles and polygons
- Complementary and supplementary angles

All use integer angle measures for clean answers.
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
from olympiad_data.core.symbol_spin import spin_degree, spin_angle, SCRATCH_TIMES, SCRATCH_DIV
from olympiad_data.core.digit_format import format_answer


def format_angle_deg(value: int, deg_sym: str = r"^\circ") -> str:
    """Format an angle value with degree symbol variant."""
    return f"{value}{deg_sym}"


@GeneratorRegistry.register("angle_sum")
class AngleSumGenerator(ProblemGenerator):
    """
    Generator for angle sum problems (Stage 9).

    Produces problems involving:
    - Triangle angle sum (180 degrees)
    - Quadrilateral angle sum (360 degrees)
    - General polygon angle sum ((n-2) * 180)

    Uses integer angle values for clean answers.

    Difficulty scaling:
    - 0.0-0.3: Triangle angle sum, find one angle
    - 0.3-0.6: Triangle with expressions, quadrilaterals
    - 0.6-1.0: General polygons
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use staged geometry generators

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return ["triangle_angle_sum", "quadrilateral_angle_sum", "polygon_angle_sum"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate an angle sum problem."""
        if problem_type is None:
            problem_type = self._select_problem_type(difficulty)

        if problem_type == "triangle_angle_sum":
            return self._generate_triangle_angle_sum(difficulty)
        elif problem_type == "quadrilateral_angle_sum":
            return self._generate_quadrilateral_angle_sum(difficulty)
        else:  # polygon_angle_sum
            return self._generate_polygon_angle_sum(difficulty)

    def _select_problem_type(self, difficulty: float) -> str:
        """Select problem type based on difficulty."""
        if difficulty < 0.4:
            return "triangle_angle_sum"
        elif difficulty < 0.7:
            return random.choice(["triangle_angle_sum", "quadrilateral_angle_sum"])
        else:
            return random.choice(self.problem_types)

    def _generate_triangle_angle_sum(self, difficulty: float) -> Problem:
        """Generate triangle angle sum problem."""
        # Generate two known angles that leave room for a third
        if difficulty < 0.3:
            # Simple case: nice angles
            angle1 = random.choice([30, 40, 45, 50, 60])
            angle2 = random.choice([30, 40, 45, 50, 60, 70, 80])
        else:
            angle1 = random.randint(20, 80)
            angle2 = random.randint(20, 130 - angle1)

        angle3 = 180 - angle1 - angle2

        sum_known = angle1 + angle2

        # Get degree symbol variant for consistent use in this problem
        deg = spin_degree()
        angle_sym = spin_angle()

        steps = (
            ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} Triangle angle sum: angles add to $180{deg}$",
                operation="theorem",
                justification="Triangle Angle Sum Theorem",
            ),
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} Known angles: ${angle1}{deg}$ and ${angle2}{deg}$",
                operation="identify",
            ),
            ReasoningStep(
                content=f"${angle1}{deg} + {angle2}{deg} + x = 180{deg}$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"${sum_known}{deg} + x = 180{deg}$",
                operation="add",
            ),
            ReasoningStep(
                content=f"$x = 180{deg} - {sum_known}{deg}$",
                operation="isolate",
            ),
            ReasoningStep(
                content=f"$x = {angle3}{deg}$",
                operation="result",
            ),
        )

        return Problem(
            question_template=(
                f"In triangle $ABC$, ${angle_sym}A = {angle1}{deg}$ and ${angle_sym}B = {angle2}{deg}$. "
                f"{{{{FIND_QUERY}}}} ${angle_sym}C$."
            ),
            steps=steps,
            answer=format_answer(angle3),
            stage=self.stage,
            domain=self.domain,
            problem_type="triangle_angle_sum",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(angle3),
        )

    def _generate_quadrilateral_angle_sum(self, difficulty: float) -> Problem:
        """Generate quadrilateral angle sum problem."""
        # Generate three known angles
        angle1 = random.randint(60, 120)
        angle2 = random.randint(60, 120)
        angle3 = random.randint(60, 180 - max(0, angle1 + angle2 - 180))

        angle4 = 360 - angle1 - angle2 - angle3

        # Ensure all angles are valid
        if angle4 <= 0 or angle4 >= 180:
            # Reset to safe values
            angle1, angle2, angle3 = 90, 90, 90
            angle4 = 90

        sum_known = angle1 + angle2 + angle3

        # Get degree symbol variant for consistent use in this problem
        deg = spin_degree()
        angle_sym = spin_angle()

        steps = (
            ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} Quadrilateral angle sum: angles add to $360{deg}$",
                operation="theorem",
                justification="Quadrilateral Angle Sum",
            ),
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} Known angles: ${angle1}{deg}$, ${angle2}{deg}$, ${angle3}{deg}$",
                operation="identify",
            ),
            ReasoningStep(
                content=f"${angle1}{deg} + {angle2}{deg} + {angle3}{deg} + x = 360{deg}$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"${sum_known}{deg} + x = 360{deg}$",
                operation="add",
            ),
            ReasoningStep(
                content=f"$x = 360{deg} - {sum_known}{deg}$",
                operation="isolate",
            ),
            ReasoningStep(
                content=f"$x = {angle4}{deg}$",
                operation="result",
            ),
        )

        return Problem(
            question_template=(
                f"In quadrilateral $ABCD$, ${angle_sym}A = {angle1}{deg}$, ${angle_sym}B = {angle2}{deg}$, "
                f"and ${angle_sym}C = {angle3}{deg}$. {{{{FIND_QUERY}}}} ${angle_sym}D$."
            ),
            steps=steps,
            answer=format_answer(angle4),
            stage=self.stage,
            domain=self.domain,
            problem_type="quadrilateral_angle_sum",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(angle4),
        )

    def _generate_polygon_angle_sum(self, difficulty: float) -> Problem:
        """Generate polygon angle sum problem (find sum or one angle)."""
        # Choose number of sides
        n = random.choice([5, 6, 7, 8])

        polygon_names = {5: "pentagon", 6: "hexagon", 7: "heptagon", 8: "octagon"}
        polygon_name = polygon_names[n]

        angle_sum = (n - 2) * 180

        # Get degree symbol variant for consistent use in this problem
        deg = spin_degree()

        if random.choice([True, False]):
            # Find the sum
            n_minus_2 = n - 2

            steps = (
                ReasoningStep(
                    content=f"{{{{BY_THEOREM}}}} Polygon angle sum: $S = (n-2) {SCRATCH_TIMES} 180{deg}$",
                    operation="theorem",
                    justification="Polygon Interior Angle Sum",
                ),
                ReasoningStep(
                    content=f"{{{{OBSERVE}}}} A {polygon_name} has $n = {n}$ sides",
                    operation="identify",
                ),
                ReasoningStep(
                    content=f"$S = ({n} - 2) {SCRATCH_TIMES} 180{deg}$",
                    operation="substitute",
                ),
                ReasoningStep(
                    content=f"$S = {n_minus_2} {SCRATCH_TIMES} 180{deg}$",
                    operation="subtract",
                ),
                ReasoningStep(
                    content=f"$S = {angle_sum}{deg}$",
                    operation="result",
                ),
            )

            return Problem(
                question_template=f"{{{{FIND_QUERY}}}} the sum of the interior angles of a {polygon_name}.",
                steps=steps,
                answer=format_answer(angle_sum),
                stage=self.stage,
                domain=self.domain,
                problem_type="polygon_angle_sum",
                difficulty=difficulty,
                spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
                numeric_answer=float(angle_sum),
            )
        else:
            # Find each angle of regular polygon
            each_angle = angle_sum // n

            steps = (
                ReasoningStep(
                    content=f"{{{{BY_THEOREM}}}} Polygon angle sum: $S = (n-2) {SCRATCH_TIMES} 180{deg}$",
                    operation="theorem",
                    justification="Polygon Interior Angle Sum",
                ),
                ReasoningStep(
                    content=f"{{{{OBSERVE}}}} A regular {polygon_name} has $n = {n}$ equal sides and angles",
                    operation="identify",
                ),
                ReasoningStep(
                    content=f"$S = ({n} - 2) {SCRATCH_TIMES} 180{deg} = {angle_sum}{deg}$",
                    operation="compute_sum",
                ),
                ReasoningStep(
                    content=f"{{{{OBSERVE}}}} Each angle $= \\frac{{S}}{{n}} = \\frac{{{angle_sum}{deg}}}{{{n}}}$",
                    operation="divide",
                ),
                ReasoningStep(
                    content=f"$= {each_angle}{deg}$",
                    operation="result",
                ),
            )

            return Problem(
                question_template=f"{{{{FIND_QUERY}}}} the measure of each interior angle of a regular {polygon_name}.",
                steps=steps,
                answer=format_answer(each_angle),
                stage=self.stage,
                domain=self.domain,
                problem_type="polygon_angle_sum",
                difficulty=difficulty,
                spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
                numeric_answer=float(each_angle),
            )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly."""
        return ()


@GeneratorRegistry.register("complementary_supplementary")
class ComplementarySupplementaryGenerator(ProblemGenerator):
    """
    Generator for complementary and supplementary angle problems (Stage 9).

    Produces problems involving:
    - Complementary angles (sum to 90 degrees)
    - Supplementary angles (sum to 180 degrees)

    Uses integer angle values for clean answers.

    Difficulty scaling:
    - 0.0-0.3: Simple complementary/supplementary
    - 0.3-0.6: Algebraic expressions for angles
    - 0.6-1.0: Combined problems
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use staged geometry generators

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return ["complementary", "supplementary", "complementary_algebraic", "supplementary_algebraic"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a complementary/supplementary angle problem."""
        if problem_type is None:
            problem_type = self._select_problem_type(difficulty)

        if problem_type == "complementary":
            return self._generate_complementary(difficulty)
        elif problem_type == "supplementary":
            return self._generate_supplementary(difficulty)
        elif problem_type == "complementary_algebraic":
            return self._generate_complementary_algebraic(difficulty)
        else:  # supplementary_algebraic
            return self._generate_supplementary_algebraic(difficulty)

    def _select_problem_type(self, difficulty: float) -> str:
        """Select problem type based on difficulty."""
        if difficulty < 0.4:
            return random.choice(["complementary", "supplementary"])
        else:
            return random.choice(self.problem_types)

    def _generate_complementary(self, difficulty: float) -> Problem:
        """Generate simple complementary angles problem."""
        angle1 = random.randint(10, 80)
        angle2 = 90 - angle1

        deg = spin_degree()

        steps = (
            ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} Complementary angles sum to $90{deg}$",
                operation="theorem",
                justification="complementary angles",
            ),
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} One angle is ${angle1}{deg}$",
                operation="identify",
            ),
            ReasoningStep(
                content=f"$x + {angle1}{deg} = 90{deg}$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"$x = 90{deg} - {angle1}{deg}$",
                operation="isolate",
            ),
            ReasoningStep(
                content=f"$x = {angle2}{deg}$",
                operation="result",
            ),
        )

        return Problem(
            question_template=f"Two angles are complementary. If one angle measures ${angle1}{deg}$, {{{{FIND_QUERY}}}} the other angle.",
            steps=steps,
            answer=format_answer(angle2),
            stage=self.stage,
            domain=self.domain,
            problem_type="complementary",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(angle2),
        )

    def _generate_supplementary(self, difficulty: float) -> Problem:
        """Generate simple supplementary angles problem."""
        angle1 = random.randint(20, 160)
        angle2 = 180 - angle1

        deg = spin_degree()

        steps = (
            ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} Supplementary angles sum to $180{deg}$",
                operation="theorem",
                justification="supplementary angles",
            ),
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} One angle is ${angle1}{deg}$",
                operation="identify",
            ),
            ReasoningStep(
                content=f"$x + {angle1}{deg} = 180{deg}$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"$x = 180{deg} - {angle1}{deg}$",
                operation="isolate",
            ),
            ReasoningStep(
                content=f"$x = {angle2}{deg}$",
                operation="result",
            ),
        )

        return Problem(
            question_template=f"Two angles are supplementary. If one angle measures ${angle1}{deg}$, {{{{FIND_QUERY}}}} the other angle.",
            steps=steps,
            answer=format_answer(angle2),
            stage=self.stage,
            domain=self.domain,
            problem_type="supplementary",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(angle2),
        )

    def _generate_complementary_algebraic(self, difficulty: float) -> Problem:
        """Generate complementary angles with algebraic expression."""
        # Angle 1 = x, Angle 2 = ax + b, sum = 90
        # Choose x that gives nice values
        x = random.randint(10, 30)
        a = random.choice([2, 3])
        b = random.randint(0, 20)

        # Verify: x + (ax + b) = 90 => (1+a)x + b = 90
        # x = (90 - b) / (1 + a)
        # Let's work backwards: choose x, compute what the other angle should be
        angle2 = 90 - x  # This is ax + b
        # So ax + b = angle2, meaning a*x + b = angle2
        # We need to ensure this works out
        # Let's just pick a=2 and compute b
        a = 2
        # 2x + b = 90 - x => b = 90 - 3x
        b = 90 - 3 * x

        if b < 0:
            # Retry with smaller x
            x = 15
            b = 90 - 3 * x  # b = 90 - 45 = 45

        angle1 = x
        angle2 = a * x + b

        # Solve: x + (2x + b) = 90
        # 3x + b = 90
        # 3x = 90 - b
        # x = (90 - b) / 3

        deg = spin_degree()

        steps = (
            ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} Complementary angles sum to $90{deg}$",
                operation="theorem",
                justification="complementary angles",
            ),
            ReasoningStep(
                content=f"$x + ({a}x + {b}) = 90$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"${1+a}x + {b} = 90$",
                operation="combine",
            ),
            ReasoningStep(
                content=f"${1+a}x = {90 - b}$",
                operation="isolate",
            ),
            ReasoningStep(
                content=f"$x = {(90 - b) // (1 + a)}$",
                operation="divide",
            ),
            ReasoningStep(
                content=f"{{{{THEREFORE}}}} The first angle is ${x}{deg}$",
                operation="result",
            ),
        )

        return Problem(
            question_template=(
                f"Two complementary angles measure $x{deg}$ and $({a}x + {b}){deg}$. "
                f"{{{{FIND_QUERY}}}} $x$."
            ),
            steps=steps,
            answer=format_answer(x),
            stage=self.stage,
            domain=self.domain,
            problem_type="complementary_algebraic",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(x),
        )

    def _generate_supplementary_algebraic(self, difficulty: float) -> Problem:
        """Generate supplementary angles with algebraic expression."""
        # Similar approach: x + (ax + b) = 180
        x = random.randint(20, 50)
        a = random.choice([2, 3])
        # ax + b = 180 - x
        b = 180 - x - a * x
        b = 180 - (1 + a) * x

        if b < 0:
            x = 30
            a = 2
            b = 180 - 3 * 30  # b = 90

        angle1 = x
        angle2 = a * x + b

        deg = spin_degree()

        steps = (
            ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} Supplementary angles sum to $180{deg}$",
                operation="theorem",
                justification="supplementary angles",
            ),
            ReasoningStep(
                content=f"$x + ({a}x + {b}) = 180$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"${1+a}x + {b} = 180$",
                operation="combine",
            ),
            ReasoningStep(
                content=f"${1+a}x = {180 - b}$",
                operation="isolate",
            ),
            ReasoningStep(
                content=f"$x = {(180 - b) // (1 + a)}$",
                operation="divide",
            ),
            ReasoningStep(
                content=f"{{{{THEREFORE}}}} The first angle is ${x}{deg}$",
                operation="result",
            ),
        )

        return Problem(
            question_template=(
                f"Two supplementary angles measure $x{deg}$ and $({a}x + {b}){deg}$. "
                f"{{{{FIND_QUERY}}}} $x$."
            ),
            steps=steps,
            answer=format_answer(x),
            stage=self.stage,
            domain=self.domain,
            problem_type="supplementary_algebraic",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(x),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly."""
        return ()
