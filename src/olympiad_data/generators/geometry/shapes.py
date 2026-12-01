"""
Shape area and perimeter generators for Stage 9 geometry.

This module provides generators for:
- Area calculation (rectangle, triangle, circle)
- Perimeter calculation (rectangle, triangle, square)

All problems use integer dimensions for clean answers.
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
from olympiad_data.core.symbol_spin import spin_pi, SCRATCH_TIMES, SCRATCH_DIV
from olympiad_data.core.digit_format import format_answer


@GeneratorRegistry.register("geometry_area")
class AreaGenerator(ProblemGenerator):
    """
    Generator for area calculation problems (Stage 9).

    Produces problems for:
    - Rectangle area: A = l * w
    - Triangle area: A = (1/2) * b * h
    - Circle area: A = pi * r^2 (with nice r values)

    Uses integer dimensions to produce clean or pi-multiple answers.

    Difficulty scaling:
    - 0.0-0.3: Rectangles with small dimensions (1-10)
    - 0.3-0.6: Mix of rectangles and triangles
    - 0.6-0.8: Triangles and circles
    - 0.8-1.0: All shapes with larger dimensions
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use staged geometry generators

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return ["rectangle_area", "triangle_area", "circle_area"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate an area calculation problem."""
        if problem_type is None:
            problem_type = self._select_problem_type(difficulty)

        if problem_type == "rectangle_area":
            return self._generate_rectangle_area(difficulty)
        elif problem_type == "triangle_area":
            return self._generate_triangle_area(difficulty)
        else:  # circle_area
            return self._generate_circle_area(difficulty)

    def _select_problem_type(self, difficulty: float) -> str:
        """Select problem type based on difficulty."""
        if difficulty < 0.3:
            return "rectangle_area"
        elif difficulty < 0.6:
            return random.choice(["rectangle_area", "triangle_area"])
        elif difficulty < 0.8:
            return random.choice(["triangle_area", "circle_area"])
        else:
            return random.choice(self.problem_types)

    def _generate_rectangle_area(self, difficulty: float) -> Problem:
        """Generate rectangle area problem: A = l * w."""
        params = self._get_params(difficulty)

        length = random.randint(params["min_dim"], params["max_dim"])
        width = random.randint(params["min_dim"], params["max_dim"])
        area = length * width

        problem_data = {"length": length, "width": width, "area": area}
        steps = self._rectangle_area_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{FIND_QUERY}}}} the area of a rectangle with length ${length}$ and width ${width}$.",
            steps=steps,
            answer=format_answer(area),
            stage=self.stage,
            domain=self.domain,
            problem_type="rectangle_area",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(area),
        )

    def _rectangle_area_reasoning(self, data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for rectangle area."""
        l, w, a = data["length"], data["width"], data["area"]

        return (
            ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} Rectangle area formula: $A = l {SCRATCH_TIMES} w$",
                operation="theorem",
                justification="area formula",
            ),
            ReasoningStep(
                content=f"$A = {l} {SCRATCH_TIMES} {w}$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"$A = {a}$",
                operation="compute",
            ),
        )

    def _generate_triangle_area(self, difficulty: float) -> Problem:
        """Generate triangle area problem: A = (1/2) * b * h."""
        params = self._get_params(difficulty)

        # Use even base or even height to get integer area
        base = random.randint(params["min_dim"], params["max_dim"])
        if base % 2 == 1:
            height = random.choice([h for h in range(params["min_dim"], params["max_dim"] + 1) if h % 2 == 0])
        else:
            height = random.randint(params["min_dim"], params["max_dim"])

        area = (base * height) // 2

        problem_data = {"base": base, "height": height, "area": area}
        steps = self._triangle_area_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{FIND_QUERY}}}} the area of a triangle with base ${base}$ and height ${height}$.",
            steps=steps,
            answer=format_answer(area),
            stage=self.stage,
            domain=self.domain,
            problem_type="triangle_area",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(area),
        )

    def _triangle_area_reasoning(self, data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for triangle area."""
        b, h, a = data["base"], data["height"], data["area"]
        product = b * h

        return (
            ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} Triangle area formula: $A = \\frac{{1}}{{2}} {SCRATCH_TIMES} b {SCRATCH_TIMES} h$",
                operation="theorem",
                justification="area formula",
            ),
            ReasoningStep(
                content=f"$A = \\frac{{1}}{{2}} {SCRATCH_TIMES} {b} {SCRATCH_TIMES} {h}$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"$A = \\frac{{1}}{{2}} {SCRATCH_TIMES} {product}$",
                operation="multiply",
            ),
            ReasoningStep(
                content=f"$A = {a}$",
                operation="compute",
            ),
        )

    def _generate_circle_area(self, difficulty: float) -> Problem:
        """Generate circle area problem: A = pi * r^2."""
        params = self._get_params(difficulty)

        # Use smaller radius for circles
        radius = random.randint(max(1, params["min_dim"] // 2), max(2, params["max_dim"] // 2))
        r_squared = radius * radius

        # Get pi symbol variant
        pi_sym = spin_pi()

        # Answer in terms of pi (use consistent symbol)
        answer = f"{r_squared}{pi_sym}"

        problem_data = {"radius": radius, "r_squared": r_squared, "pi_sym": pi_sym}
        steps = self._circle_area_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{FIND_QUERY}}}} the area of a circle with radius ${radius}$. Express your answer in terms of ${pi_sym}$.",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="circle_area",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(r_squared * math.pi),
            symbolic_answer=f"{r_squared}*pi",
        )

    def _circle_area_reasoning(self, data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for circle area."""
        r, r_sq = data["radius"], data["r_squared"]
        pi_sym = data.get("pi_sym", r"\pi")

        return (
            ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} Circle area formula: $A = {pi_sym} r^2$",
                operation="theorem",
                justification="area formula",
            ),
            ReasoningStep(
                content=f"$A = {pi_sym} {SCRATCH_TIMES} {r}^2$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"$A = {pi_sym} {SCRATCH_TIMES} {r_sq}$",
                operation="square",
            ),
            ReasoningStep(
                content=f"$A = {r_sq}{pi_sym}$",
                operation="result",
            ),
        )

    def _get_params(self, difficulty: float) -> Dict[str, int]:
        """Get dimension ranges based on difficulty."""
        if difficulty < 0.3:
            return {"min_dim": 2, "max_dim": 10}
        elif difficulty < 0.6:
            return {"min_dim": 3, "max_dim": 15}
        elif difficulty < 0.8:
            return {"min_dim": 4, "max_dim": 20}
        else:
            return {"min_dim": 5, "max_dim": 25}

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly - each shape type generates its own steps."""
        return ()


@GeneratorRegistry.register("geometry_perimeter")
class PerimeterGenerator(ProblemGenerator):
    """
    Generator for perimeter calculation problems (Stage 9).

    Produces problems for:
    - Rectangle perimeter: P = 2(l + w)
    - Square perimeter: P = 4s
    - Triangle perimeter: P = a + b + c

    Uses integer dimensions for clean answers.

    Difficulty scaling:
    - 0.0-0.3: Squares (simplest)
    - 0.3-0.6: Rectangles
    - 0.6-1.0: Triangles with various side lengths
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use staged geometry generators

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return ["rectangle_perimeter", "square_perimeter", "triangle_perimeter"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a perimeter calculation problem."""
        if problem_type is None:
            problem_type = self._select_problem_type(difficulty)

        if problem_type == "square_perimeter":
            return self._generate_square_perimeter(difficulty)
        elif problem_type == "rectangle_perimeter":
            return self._generate_rectangle_perimeter(difficulty)
        else:  # triangle_perimeter
            return self._generate_triangle_perimeter(difficulty)

    def _select_problem_type(self, difficulty: float) -> str:
        """Select problem type based on difficulty."""
        if difficulty < 0.3:
            return "square_perimeter"
        elif difficulty < 0.6:
            return random.choice(["square_perimeter", "rectangle_perimeter"])
        else:
            return random.choice(self.problem_types)

    def _generate_square_perimeter(self, difficulty: float) -> Problem:
        """Generate square perimeter problem: P = 4s."""
        params = self._get_params(difficulty)

        side = random.randint(params["min_dim"], params["max_dim"])
        perimeter = 4 * side

        steps = (
            ReasoningStep(
                content="{{BY_THEOREM}} Square perimeter formula: $P = 4s$",
                operation="theorem",
                justification="perimeter formula",
            ),
            ReasoningStep(
                content=f"$P = 4 {SCRATCH_TIMES} {side}$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"$P = {perimeter}$",
                operation="compute",
            ),
        )

        return Problem(
            question_template=f"{{{{FIND_QUERY}}}} the perimeter of a square with side length ${side}$.",
            steps=steps,
            answer=format_answer(perimeter),
            stage=self.stage,
            domain=self.domain,
            problem_type="square_perimeter",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(perimeter),
        )

    def _generate_rectangle_perimeter(self, difficulty: float) -> Problem:
        """Generate rectangle perimeter problem: P = 2(l + w)."""
        params = self._get_params(difficulty)

        length = random.randint(params["min_dim"], params["max_dim"])
        width = random.randint(params["min_dim"], params["max_dim"])
        semi_perimeter = length + width
        perimeter = 2 * semi_perimeter

        steps = (
            ReasoningStep(
                content="{{BY_THEOREM}} Rectangle perimeter formula: $P = 2(l + w)$",
                operation="theorem",
                justification="perimeter formula",
            ),
            ReasoningStep(
                content=f"$P = 2({length} + {width})$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"$P = 2 {SCRATCH_TIMES} {semi_perimeter}$",
                operation="add",
            ),
            ReasoningStep(
                content=f"$P = {perimeter}$",
                operation="compute",
            ),
        )

        return Problem(
            question_template=f"{{{{FIND_QUERY}}}} the perimeter of a rectangle with length ${length}$ and width ${width}$.",
            steps=steps,
            answer=format_answer(perimeter),
            stage=self.stage,
            domain=self.domain,
            problem_type="rectangle_perimeter",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(perimeter),
        )

    def _generate_triangle_perimeter(self, difficulty: float) -> Problem:
        """Generate triangle perimeter problem: P = a + b + c."""
        params = self._get_params(difficulty)

        # Generate valid triangle sides (triangle inequality)
        a = random.randint(params["min_dim"], params["max_dim"])
        b = random.randint(params["min_dim"], params["max_dim"])
        # c must satisfy: |a - b| < c < a + b
        c_min = abs(a - b) + 1
        c_max = min(a + b - 1, params["max_dim"])
        if c_min > c_max:
            c_min, c_max = params["min_dim"], params["max_dim"]
        c = random.randint(c_min, c_max)

        ab_sum = a + b
        perimeter = a + b + c

        steps = (
            ReasoningStep(
                content="{{BY_THEOREM}} Triangle perimeter: $P = a + b + c$",
                operation="theorem",
                justification="perimeter formula",
            ),
            ReasoningStep(
                content=f"$P = {a} + {b} + {c}$",
                operation="substitute",
            ),
            ReasoningStep(
                content=f"$P = {ab_sum} + {c}$",
                operation="add",
            ),
            ReasoningStep(
                content=f"$P = {perimeter}$",
                operation="compute",
            ),
        )

        return Problem(
            question_template=f"{{{{FIND_QUERY}}}} the perimeter of a triangle with sides ${a}$, ${b}$, and ${c}$.",
            steps=steps,
            answer=format_answer(perimeter),
            stage=self.stage,
            domain=self.domain,
            problem_type="triangle_perimeter",
            difficulty=difficulty,
            spin_slots={"FIND_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(perimeter),
        )

    def _get_params(self, difficulty: float) -> Dict[str, int]:
        """Get dimension ranges based on difficulty."""
        if difficulty < 0.3:
            return {"min_dim": 2, "max_dim": 10}
        elif difficulty < 0.6:
            return {"min_dim": 3, "max_dim": 20}
        else:
            return {"min_dim": 5, "max_dim": 30}

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Not used directly - each shape type generates its own steps."""
        return ()
