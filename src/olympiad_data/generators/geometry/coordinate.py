"""
Coordinate geometry generators for Stage 9.

This module provides generators for:
- Distance formula: d = sqrt((x2-x1)^2 + (y2-y1)^2)
- Midpoint formula: M = ((x1+x2)/2, (y1+y2)/2)
- Slope formula: m = (y2-y1)/(x2-x1)

All use integer coordinates with Pythagorean-triple-based distances
for clean answers.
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
from olympiad_data.core.digit_format import format_answer


# Pythagorean triples for clean distance answers
PYTHAGOREAN_TRIPLES = [
    (3, 4, 5),
    (5, 12, 13),
    (8, 15, 17),
    (7, 24, 25),
    (6, 8, 10),  # 2*(3,4,5)
    (9, 12, 15),  # 3*(3,4,5)
]


@GeneratorRegistry.register("distance_formula")
class DistanceFormulaGenerator(ProblemGenerator):
    """
    Generator for distance formula problems (Stage 9).

    Produces problems using the distance formula:
    d = sqrt((x2-x1)^2 + (y2-y1)^2)

    Uses Pythagorean triples to ensure integer distances.

    Difficulty scaling:
    - 0.0-0.3: Small coordinates, basic triples
    - 0.3-0.6: Larger coordinates, various quadrants
    - 0.6-1.0: Negative coordinates, larger triples
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use staged geometry generators

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return ["distance_two_points"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a distance formula problem."""
        params = self._get_params(difficulty)

        # Select a Pythagorean triple for dx, dy, distance
        triple = random.choice(params["triples"])
        dx, dy, distance = triple

        # Randomly swap dx and dy
        if random.choice([True, False]):
            dx, dy = dy, dx

        # Generate starting point
        x1 = random.randint(params["coord_min"], params["coord_max"])
        y1 = random.randint(params["coord_min"], params["coord_max"])

        # Randomly choose direction for endpoint
        x2 = x1 + random.choice([1, -1]) * dx
        y2 = y1 + random.choice([1, -1]) * dy

        # Calculate intermediate values
        delta_x = x2 - x1
        delta_y = y2 - y1
        delta_x_sq = delta_x * delta_x
        delta_y_sq = delta_y * delta_y
        sum_sq = delta_x_sq + delta_y_sq

        steps = (
            ReasoningStep(
                content="{{BY_THEOREM}} Distance formula: $d = \\sqrt{(x_2-x_1)^2 + (y_2-y_1)^2}$",
                operation="theorem",
                justification="distance formula",
            ),
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} Points: $({x1}, {y1})$ and $({x2}, {y2})$",
                operation="identify",
            ),
            ReasoningStep(
                content=f"$d = \\sqrt{{({x2}-{x1})^2 + ({y2}-{y1})^2}}$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"$d = \\sqrt{{({delta_x})^2 + ({delta_y})^2}}$",
                operation="subtract",
            ),
            ReasoningStep(
                content=f"$d = \\sqrt{{{delta_x_sq} + {delta_y_sq}}}$",
                operation="square",
            ),
            ReasoningStep(
                content=f"$d = \\sqrt{{{sum_sq}}}$",
                operation="add",
            ),
            ReasoningStep(
                content=f"$d = {distance}$",
                operation="result",
            ),
        )

        return Problem(
            question_template=f"{{{{FIND_QUERY}}}} the distance between points $({x1}, {y1})$ and $({x2}, {y2})$.",
            steps=steps,
            answer=format_answer(distance),
            stage=self.stage,
            domain=self.domain,
            problem_type="distance_two_points",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(distance),
        )

    def _get_params(self, difficulty: float) -> Dict[str, Any]:
        """Get parameters based on difficulty."""
        if difficulty < 0.3:
            return {
                "triples": PYTHAGOREAN_TRIPLES[:2],
                "coord_min": 0,
                "coord_max": 5,
            }
        elif difficulty < 0.6:
            return {
                "triples": PYTHAGOREAN_TRIPLES[:4],
                "coord_min": -5,
                "coord_max": 10,
            }
        else:
            return {
                "triples": PYTHAGOREAN_TRIPLES,
                "coord_min": -10,
                "coord_max": 15,
            }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly."""
        return ()


@GeneratorRegistry.register("midpoint_formula")
class MidpointGenerator(ProblemGenerator):
    """
    Generator for midpoint formula problems (Stage 9).

    Produces problems using the midpoint formula:
    M = ((x1+x2)/2, (y1+y2)/2)

    Uses even coordinate sums for integer midpoint coordinates.

    Difficulty scaling:
    - 0.0-0.3: Small positive coordinates
    - 0.3-0.6: Mixed positive/negative coordinates
    - 0.6-1.0: Larger range, all quadrants
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use staged geometry generators

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return ["find_midpoint", "find_endpoint"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a midpoint formula problem."""
        if problem_type is None:
            problem_type = self._select_problem_type(difficulty)

        if problem_type == "find_midpoint":
            return self._generate_find_midpoint(difficulty)
        else:  # find_endpoint
            return self._generate_find_endpoint(difficulty)

    def _select_problem_type(self, difficulty: float) -> str:
        """Select problem type based on difficulty."""
        if difficulty < 0.5:
            return "find_midpoint"
        else:
            return random.choice(self.problem_types)

    def _generate_find_midpoint(self, difficulty: float) -> Problem:
        """Generate problem: find midpoint of two points."""
        params = self._get_params(difficulty)

        # Generate coordinates with even sums for integer midpoints
        x1 = random.randint(params["coord_min"], params["coord_max"])
        y1 = random.randint(params["coord_min"], params["coord_max"])

        # Ensure x1 + x2 and y1 + y2 are even
        x2_parity = x1 % 2
        y2_parity = y1 % 2
        x2_options = [x for x in range(params["coord_min"], params["coord_max"] + 1) if x % 2 == x2_parity]
        y2_options = [y for y in range(params["coord_min"], params["coord_max"] + 1) if y % 2 == y2_parity]

        x2 = random.choice(x2_options) if x2_options else x1
        y2 = random.choice(y2_options) if y2_options else y1

        # Calculate midpoint
        mx = (x1 + x2) // 2
        my = (y1 + y2) // 2

        sum_x = x1 + x2
        sum_y = y1 + y2

        steps = (
            ReasoningStep(
                content="{{BY_THEOREM}} Midpoint formula: $M = \\left(\\frac{x_1+x_2}{2}, \\frac{y_1+y_2}{2}\\right)$",
                operation="theorem",
                justification="midpoint formula",
            ),
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} Points: $({x1}, {y1})$ and $({x2}, {y2})$",
                operation="identify",
            ),
            ReasoningStep(
                content=f"$M = \\left(\\frac{{{x1}+{x2}}}{{2}}, \\frac{{{y1}+{y2}}}{{2}}\\right)$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"$M = \\left(\\frac{{{sum_x}}}{{2}}, \\frac{{{sum_y}}}{{2}}\\right)$",
                operation="add",
            ),
            ReasoningStep(
                content=f"$M = ({mx}, {my})$",
                operation="result",
            ),
        )

        return Problem(
            question_template=f"{{{{FIND_QUERY}}}} the midpoint of the segment with endpoints $({x1}, {y1})$ and $({x2}, {y2})$.",
            steps=steps,
            answer=f"({mx}, {my})",
            stage=self.stage,
            domain=self.domain,
            problem_type="find_midpoint",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=None,  # Midpoint is a coordinate pair
            symbolic_answer=f"({mx}, {my})",
        )

    def _generate_find_endpoint(self, difficulty: float) -> Problem:
        """Generate problem: find endpoint given one endpoint and midpoint."""
        params = self._get_params(difficulty)

        # Start with midpoint and one endpoint
        mx = random.randint(params["coord_min"], params["coord_max"])
        my = random.randint(params["coord_min"], params["coord_max"])

        x1 = random.randint(params["coord_min"], params["coord_max"])
        y1 = random.randint(params["coord_min"], params["coord_max"])

        # Calculate x2, y2 from midpoint formula: mx = (x1+x2)/2 => x2 = 2*mx - x1
        x2 = 2 * mx - x1
        y2 = 2 * my - y1

        steps = (
            ReasoningStep(
                content="{{BY_THEOREM}} Midpoint formula: $M = \\left(\\frac{x_1+x_2}{2}, \\frac{y_1+y_2}{2}\\right)$",
                operation="theorem",
                justification="midpoint formula",
            ),
            ReasoningStep(
                content="{{OBSERVE}} Solving for $(x_2, y_2)$: $x_2 = 2m_x - x_1$, $y_2 = 2m_y - y_1$",
                operation="rearrange",
            ),
            ReasoningStep(
                content=f"$x_2 = 2({mx}) - {x1}$",
                operation="substitute_x",
            ),
            ReasoningStep(
                content=f"$x_2 = {2*mx} - {x1} = {x2}$",
                operation="compute_x",
            ),
            ReasoningStep(
                content=f"$y_2 = 2({my}) - {y1}$",
                operation="substitute_y",
            ),
            ReasoningStep(
                content=f"$y_2 = {2*my} - {y1} = {y2}$",
                operation="compute_y",
            ),
            ReasoningStep(
                content=f"{{{{THEREFORE}}}} The other endpoint is $({x2}, {y2})$",
                operation="result",
            ),
        )

        return Problem(
            question_template=(
                f"The midpoint of segment $\\overline{{AB}}$ is $({mx}, {my})$. "
                f"If $A = ({x1}, {y1})$, {{{{FIND_QUERY}}}} the coordinates of $B$."
            ),
            steps=steps,
            answer=f"({x2}, {y2})",
            stage=self.stage,
            domain=self.domain,
            problem_type="find_endpoint",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=None,
            symbolic_answer=f"({x2}, {y2})",
        )

    def _get_params(self, difficulty: float) -> Dict[str, Any]:
        """Get parameters based on difficulty."""
        if difficulty < 0.3:
            return {"coord_min": 0, "coord_max": 10}
        elif difficulty < 0.6:
            return {"coord_min": -5, "coord_max": 15}
        else:
            return {"coord_min": -10, "coord_max": 20}

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly."""
        return ()


@GeneratorRegistry.register("slope_formula")
class SlopeGenerator(ProblemGenerator):
    """
    Generator for slope formula problems (Stage 9).

    Produces problems using the slope formula:
    m = (y2 - y1) / (x2 - x1)

    Uses integer coordinates that produce clean slope values.

    Difficulty scaling:
    - 0.0-0.3: Simple integer slopes (1, 2, -1, -2)
    - 0.3-0.6: Fractional slopes with small denominators
    - 0.6-1.0: Various slopes including zero and undefined
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use staged geometry generators

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return ["find_slope", "slope_from_equation"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a slope formula problem."""
        if problem_type is None:
            problem_type = "find_slope"  # Most common type

        return self._generate_find_slope(difficulty)

    def _generate_find_slope(self, difficulty: float) -> Problem:
        """Generate problem: find slope given two points."""
        params = self._get_params(difficulty)

        # Generate coordinates ensuring clean slope
        x1 = random.randint(params["coord_min"], params["coord_max"])
        y1 = random.randint(params["coord_min"], params["coord_max"])

        # Choose a clean slope
        if difficulty < 0.3:
            # Integer slopes
            m = random.choice([1, 2, -1, -2, 3, -3])
            dx = random.randint(1, 4)
            dy = m * dx
        elif difficulty < 0.6:
            # Simple fractions
            dy = random.choice([1, 2, 3, -1, -2, -3])
            dx = random.choice([2, 3, 4])
            # Simplify if needed
            g = math.gcd(abs(dy), dx)
            dy, dx = dy // g, dx // g
        else:
            # Various slopes
            slope_type = random.choice(["integer", "fraction", "zero"])
            if slope_type == "integer":
                m = random.choice([1, 2, 3, 4, -1, -2, -3, -4])
                dx = random.randint(1, 5)
                dy = m * dx
            elif slope_type == "fraction":
                dy = random.choice([1, 2, 3, 5, -1, -2, -3, -5])
                dx = random.choice([2, 3, 4, 5])
                g = math.gcd(abs(dy), dx)
                dy, dx = dy // g, dx // g
            else:  # zero slope
                dy = 0
                dx = random.randint(1, 5)

        x2 = x1 + dx
        y2 = y1 + dy

        delta_x = x2 - x1
        delta_y = y2 - y1

        # Format slope answer
        if delta_y == 0:
            slope_answer = "0"
            slope_display = "0"
        elif delta_y % delta_x == 0:
            slope_val = delta_y // delta_x
            slope_answer = str(slope_val)
            slope_display = str(slope_val)
        else:
            g = math.gcd(abs(delta_y), abs(delta_x))
            num = delta_y // g
            den = delta_x // g
            if den < 0:
                num, den = -num, -den
            slope_answer = f"{num}/{den}"
            slope_display = f"\\frac{{{num}}}{{{den}}}"

        steps = (
            ReasoningStep(
                content="{{BY_THEOREM}} Slope formula: $m = \\frac{y_2 - y_1}{x_2 - x_1}$",
                operation="theorem",
                justification="slope formula",
            ),
            ReasoningStep(
                content=f"{{{{OBSERVE}}}} Points: $({x1}, {y1})$ and $({x2}, {y2})$",
                operation="identify",
            ),
            ReasoningStep(
                content=f"$m = \\frac{{{y2} - {y1}}}{{{x2} - {x1}}}$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"$m = \\frac{{{delta_y}}}{{{delta_x}}}$",
                operation="subtract",
            ),
            ReasoningStep(
                content=f"$m = {slope_display}$",
                operation="result",
            ),
        )

        return Problem(
            question_template=f"{{{{FIND_QUERY}}}} the slope of the line passing through points $({x1}, {y1})$ and $({x2}, {y2})$.",
            steps=steps,
            answer=slope_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="find_slope",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(delta_y / delta_x) if delta_x != 0 else None,
        )

    def _get_params(self, difficulty: float) -> Dict[str, Any]:
        """Get parameters based on difficulty."""
        if difficulty < 0.3:
            return {"coord_min": 0, "coord_max": 8}
        elif difficulty < 0.6:
            return {"coord_min": -5, "coord_max": 10}
        else:
            return {"coord_min": -10, "coord_max": 15}

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly."""
        return ()
