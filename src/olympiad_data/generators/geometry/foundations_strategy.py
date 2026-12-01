"""Stage 9 Euclidean foundation strategy generators."""

from __future__ import annotations

import random
from fractions import Fraction
from typing import List, Optional

from olympiad_data.core.symbol_spin import SCRATCH_ANGLE, SCRATCH_TRIANGLE
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.geometry.strategy_common import (
    ANGLE_BORDERS,
    POS_BORDERS,
    attach_radian_conversion,
    canonical_dsl as dsl,
    canonical_step as step,
    choose_angle_unit,
    fmt_degree,
    fmt_divisor,
    fmt_frac,
    fmt_int,
)
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "AngleChaseTriangleGenerator",
    "ParallelAngleChaseGenerator",
    "IsoscelesAngleChaseGenerator",
    "RightTriangleAltitudeGenerator",
    "SimilarTriangleRatioGenerator",
    "AreaRatioCommonHeightGenerator",
    "SpecialRightTriangleGenerator",
]


def _problem(
    *,
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    stage: str,
    problem_type: str,
    numeric_answer: float | None = None,
) -> Problem:
    problem = Problem(
        question_template=question,
        steps=steps,
        answer=answer,
        stage=stage,
        domain=Domain.GEOMETRY,
        problem_type=problem_type,
        difficulty=1.0,
        spin_slots={},
        numeric_answer=numeric_answer,
        symbolic_answer=answer,
    )
    return attach_radian_conversion(problem)


def _angle(rng: random.Random, low: int = 1, high: int = 178) -> int:
    candidates = [a for a in ANGLE_BORDERS if low <= a <= high]
    candidates.extend(rng.randint(low, high) for _ in range(6))
    return rng.choice(candidates)


def _pos(rng: random.Random) -> int:
    return rng.choice(POS_BORDERS + [rng.randint(3, 80) for _ in range(5)])


def _proof_state(*, given: str, goal: str, use: str, fact: str) -> tuple[ReasoningStep, ...]:
    return (
        dsl(f"given: {given}", "given"),
        dsl(f"goal: {goal}", "goal"),
        dsl(f"use: {use}", "use_theorem"),
        dsl(f"fact: {fact}", "fact"),
    )


def _angle_surface(rng: random.Random, problem_type: str, *values: int):
    unit = choose_angle_unit(rng, *values, problem_type=problem_type)
    return unit.fmt, unit.numeric


class _GeometryBase(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("angle_chase_triangle_9_1")
class AngleChaseTriangleGenerator(_GeometryBase):
    @property
    def stage(self) -> str:
        return "9.1"

    @property
    def problem_types(self) -> List[str]:
        return [
            "triangle_sum",
            "exterior_angle",
            "remote_from_exterior",
            "right_complement",
            "validate_triangle_sum",
            "reject_triangle_sum",
            "near_degenerate_angle",
            "equiangular_check",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "remote_from_exterior":
            a = _angle(rng, 1, 120)
            remote = _angle(rng, a + 1, 179)
            b = remote - a
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, a, b, remote)
            steps = (
                *_proof_state(
                    given=f"exterior_angle(C)={fmt_degree(remote)}, remote_angle(A)={fmt_degree(a)}",
                    goal="remote_angle(B)",
                    use="exterior_angle_theorem(ABC)",
                    fact="exterior_angle(C)=angle(A)+angle(B)",
                ),
                step("x+A=exterior(C)", "exterior_angle"),
                step(f"x+{fmt_degree(a)}={fmt_degree(remote)}", "substitute"),
                step(f"x={fmt_degree(remote)}−{fmt_degree(a)}", "isolate"),
                step(f"x={fmt_degree(b)}", "result"),
            )
            question = (
                f"In {SCRATCH_TRIANGLE}ABC, exterior angle at $C$ is ${fmt_degree(remote)}$ and one remote "
                f"interior angle is ${fmt_degree(a)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the other remote angle."
            )
            x = b
        elif problem_type == "right_complement":
            a = _angle(rng, 1, 89)
            b = 90 - a
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, a, b, 90)
            steps = (
                *_proof_state(
                    given=f"right_triangle(ABC), angle(C)={fmt_degree(90)}, angle(A)={fmt_degree(a)}",
                    goal="angle(B)",
                    use="triangle_angle_sum(ABC)",
                    fact=f"acute_angles_in_right_triangle_sum_to_{fmt_degree(90)}",
                ),
                step(f"A+B={fmt_degree(90)}", "right_triangle_sum"),
                step(f"{fmt_degree(a)}+B={fmt_degree(90)}", "substitute"),
                step(f"B={fmt_degree(90)}−{fmt_degree(a)}", "isolate"),
                step(f"B={fmt_degree(b)}", "result"),
            )
            question = f"In right {SCRATCH_TRIANGLE}ABC with ${SCRATCH_ANGLE}C={fmt_degree(90)}$ and ${SCRATCH_ANGLE}A={fmt_degree(a)}$, {{{{GEOMETRY_FIND_QUERY}}}} ${SCRATCH_ANGLE}B$."
            x = b
        elif problem_type == "validate_triangle_sum":
            a = _angle(rng, 1, 120)
            b = _angle(rng, 1, 179 - a)
            c = 180 - a - b
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, a, b, c, 180)
            steps = (
                *_proof_state(
                    given=f"angles({fmt_degree(a)},{fmt_degree(b)},{fmt_degree(c)})",
                    goal="valid_triangle_angles",
                    use="triangle_angle_sum_precondition",
                    fact=f"triangle angles must sum to {fmt_degree(180)}",
                ),
                step(f"{fmt_degree(a)}+{fmt_degree(b)}+{fmt_degree(c)}={fmt_degree(180)}", "sum_check"),
                step("all three angles are positive", "positivity_check"),
                step("angle triple is valid", "result"),
            )
            question = (
                f"Angles ${fmt_degree(a)}$, ${fmt_degree(b)}$, and ${fmt_degree(c)}$ are proposed for a triangle. "
                f"{{{{GEOMETRY_DETERMINE_QUERY}}}} whether they pass the angle-sum check."
            )
            return _problem(question=question, steps=steps, answer="valid triangle angles", stage=self.stage, problem_type=problem_type)
        elif problem_type == "reject_triangle_sum":
            a = _angle(rng, 30, 120)
            b = _angle(rng, 30, 120)
            c = 181 - a - b
            if c <= 0:
                c = 1
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, a, b, c, 180)
            steps = (
                *_proof_state(
                    given=f"claimed_triangle_angles({fmt_degree(a)},{fmt_degree(b)},{fmt_degree(c)})",
                    goal="accept_or_reject",
                    use="triangle_angle_sum_precondition",
                    fact=f"triangle angles must sum to {fmt_degree(180)}",
                ),
                step(f"sum={fmt_degree(a)}+{fmt_degree(b)}+{fmt_degree(c)}", "sum_check"),
                step(f"sum≠{fmt_degree(180)}", "precondition_fails"),
                step("reject triangle claim", "result"),
            )
            question = (
                f"A claimed triangle has angles ${fmt_degree(a)}$, ${fmt_degree(b)}$, and ${fmt_degree(c)}$. "
                f"{{{{GEOMETRY_DETERMINE_QUERY}}}} whether the claim is valid."
            )
            return _problem(question=question, steps=steps, answer="reject triangle claim", stage=self.stage, problem_type=problem_type)
        elif problem_type == "near_degenerate_angle":
            a = rng.choice([1, 2])
            b = rng.choice([177, 178])
            if a + b >= 180:
                b = 177
            c = 180 - a - b
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, a, b, c, 180)
            steps = (
                *_proof_state(
                    given=f"near_boundary_angles(A={fmt_degree(a)},B={fmt_degree(b)})",
                    goal="angle(C)",
                    use="triangle_angle_sum(ABC)",
                    fact="remaining angle stays positive before degeneracy",
                ),
                step(f"C={fmt_degree(180)}−A−B", "triangle_sum"),
                step(f"C={fmt_degree(180)}−{fmt_degree(a)}−{fmt_degree(b)}", "substitute"),
                step(f"C={fmt_degree(c)}", "result"),
            )
            question = (
                f"In a near-degenerate triangle, two angles are ${fmt_degree(a)}$ and ${fmt_degree(b)}$. "
                f"{{{{GEOMETRY_FIND_QUERY}}}} the tiny remaining angle."
            )
            x = c
        elif problem_type == "equiangular_check":
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, 1)
            steps = (
                *_proof_state(
                    given="angle(A)=angle(B)=angle(C)",
                    goal="each_angle",
                    use="triangle_angle_sum(ABC)",
                    fact=f"three equal angles split {fmt_degree(180)} equally",
                ),
                step(f"3x={fmt_degree(180)}", "equal_angles"),
                step(f"x={fmt_degree(180)}/3", "divide"),
                step(f"x={fmt_degree(60)}", "result"),
            )
            question = f"In {SCRATCH_TRIANGLE}ABC, all three angles are equal. {{{{GEOMETRY_FIND_QUERY}}}} each angle."
            x = 60
        elif problem_type == "exterior_angle":
            a = _angle(rng, 1, 120)
            b = _angle(rng, 1, 179 - a)
            x = a + b
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, a, b, x)
            steps = (
                *_proof_state(
                    given=f"remote_angles(A={fmt_degree(a)},B={fmt_degree(b)})",
                    goal="exterior_angle(C)=x",
                    use="exterior_angle_theorem(ABC)",
                    fact="exterior_angle(C)=angle(A)+angle(B)",
                ),
                step("x=A+B", "exterior_angle"),
                step(f"x={fmt_degree(a)}+{fmt_degree(b)}", "substitute"),
                step(f"x={fmt_degree(x)}", "result"),
            )
            question = (
                f"In {SCRATCH_TRIANGLE}ABC, exterior angle $x$ at $C$ has remote "
                f"interior angles ${fmt_degree(a)}$ and ${fmt_degree(b)}$. {{{{GEOMETRY_FIND_QUERY}}}} $x$."
            )
        else:
            a = _angle(rng, 1, 150)
            b = _angle(rng, 1, 179 - a)
            c = 180 - a - b
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, a, b, c, 180)
            steps = (
                *_proof_state(
                    given=f"angle(A)={fmt_degree(a)}, angle(B)={fmt_degree(b)}",
                    goal="angle(C)",
                    use="triangle_angle_sum(ABC)",
                    fact=f"angle(A)+angle(B)+angle(C)={fmt_degree(180)}",
                ),
                step(f"A+B+C={fmt_degree(180)}", "triangle_sum"),
                step(f"{fmt_degree(a)}+{fmt_degree(b)}+C={fmt_degree(180)}", "substitute"),
                step(f"C={fmt_degree(180)}−{fmt_degree(a)}−{fmt_degree(b)}", "isolate"),
                step(f"C={fmt_degree(c)}", "result"),
            )
            question = (
                f"In {SCRATCH_TRIANGLE}ABC, ${SCRATCH_ANGLE}A={fmt_degree(a)}$ and "
                f"${SCRATCH_ANGLE}B={fmt_degree(b)}$. {{{{GEOMETRY_FIND_QUERY}}}} ${SCRATCH_ANGLE}C$."
            )
            x = c
        return _problem(
            question=question,
            steps=steps,
            answer=fmt_degree(x),
            stage=self.stage,
            problem_type=problem_type,
            numeric_answer=numeric_angle(x),
        )


@GeneratorRegistry.register("parallel_angle_chase_9_2")
class ParallelAngleChaseGenerator(_GeometryBase):
    @property
    def stage(self) -> str:
        return "9.2"

    @property
    def problem_types(self) -> List[str]:
        return [
            "corresponding",
            "same_side",
            "alternate_interior",
            "alternate_exterior",
            "converse_parallel_check",
            "reject_parallel_claim",
            "vertical_then_corresponding",
            "near_right_same_side",
            "perpendicular_transversal",
            "same_side_converse",
            "reject_same_side_sum",
            "construct_parallel_copy",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        theta = _angle(rng)
        if problem_type == "perpendicular_transversal":
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, 1)
            steps = (
                *_proof_state(
                    given="line(t) perpendicular l, l∥m",
                    goal="angle_between(t,m)",
                    use="perpendicular_to_parallel_lines",
                    fact="a transversal perpendicular to one parallel is perpendicular to the other",
                ),
                step("t⊥l", "precondition"),
                step("l∥m", "parallel_transfer"),
                step("t⊥m", "result"),
            )
            question = f"A transversal is perpendicular to $l$, and $l\\parallel m$. {{{{GEOMETRY_DETERMINE_QUERY}}}} its angle with $m$."
            return _problem(question=question, steps=steps, answer=fmt_degree(90), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(90))
        elif problem_type == "same_side_converse":
            x = 180 - theta
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, theta, x, 180)
            steps = (
                *_proof_state(
                    given=f"same_side_angles({fmt_degree(theta)},{fmt_degree(x)})",
                    goal="parallel(l,m)",
                    use="same_side_interior_converse",
                    fact="supplementary same-side interior angles imply parallel lines",
                ),
                step(f"{fmt_degree(theta)}+{fmt_degree(x)}={fmt_degree(180)}", "supplementary_check"),
                step("same-side converse applies", "converse"),
                step("l∥m", "result"),
            )
            question = f"Same-side interior angles are ${fmt_degree(theta)}$ and ${fmt_degree(x)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the lines are parallel."
            return _problem(question=question, steps=steps, answer="parallel", stage=self.stage, problem_type=problem_type)
        elif problem_type == "reject_same_side_sum":
            x = 180 - theta
            bad = x - 1 if x > 1 else x + 1
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, theta, bad, 180)
            steps = (
                *_proof_state(
                    given=f"claim(parallel), same_side_angles({fmt_degree(theta)},{fmt_degree(bad)})",
                    goal="accept_or_reject",
                    use="same_side_interior_precondition",
                    fact="same-side interior angles must be supplementary",
                ),
                step(f"{fmt_degree(theta)}+{fmt_degree(bad)}≠{fmt_degree(180)}", "sum_check"),
                step("supplementary precondition fails", "reject"),
                step("reject parallel claim", "result"),
            )
            question = f"Same-side interior angles are ${fmt_degree(theta)}$ and ${fmt_degree(bad)}$ in a claimed parallel diagram. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            return _problem(question=question, steps=steps, answer="reject parallel claim", stage=self.stage, problem_type=problem_type)
        elif problem_type == "construct_parallel_copy":
            x = theta
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, theta)
            steps = (
                *_proof_state(
                    given=f"construct angle copy {fmt_degree(theta)} at line m",
                    goal="line through point parallel to l",
                    use="corresponding_angles_converse",
                    fact="copying a corresponding angle constructs a parallel",
                ),
                step("construct equal corresponding angle", "construct"),
                step(f"new angle={fmt_degree(theta)}", "angle_copy"),
                step("new line ∥ l", "result"),
            )
            question = f"Copy an angle of ${fmt_degree(theta)}$ as a corresponding angle through a point. {{{{GEOMETRY_DETERMINE_QUERY}}}} the constructed line."
            return _problem(question=question, steps=steps, answer="parallel line", stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(x))
        elif problem_type == "alternate_interior":
            x = theta
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, theta)
            steps = (
                *_proof_state(
                    given=f"parallel(l,m), alternate_interior(angle1={fmt_degree(theta)},angle2)",
                    goal="angle2",
                    use="alternate_interior_angles",
                    fact="alternate_interior_angles_are_equal",
                ),
                step("l∥m⇒∠1=∠2", "alternate_interior"),
                step(f"∠2={fmt_degree(theta)}", "result"),
            )
            question = f"Lines $l$ and $m$ are parallel. Alternate interior ${SCRATCH_ANGLE}1={fmt_degree(theta)}$. {{{{GEOMETRY_FIND_QUERY}}}} ${SCRATCH_ANGLE}2$."
        elif problem_type == "alternate_exterior":
            x = theta
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, theta)
            steps = (
                *_proof_state(
                    given=f"parallel(l,m), alternate_exterior(angle1={fmt_degree(theta)},angle2)",
                    goal="angle2",
                    use="alternate_exterior_angles",
                    fact="alternate_exterior_angles_are_equal",
                ),
                step("l∥m⇒∠1=∠2", "alternate_exterior"),
                step(f"∠2={fmt_degree(theta)}", "result"),
            )
            question = f"Parallel lines cut by a transversal have alternate exterior ${SCRATCH_ANGLE}1={fmt_degree(theta)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} ${SCRATCH_ANGLE}2$."
        elif problem_type == "converse_parallel_check":
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, theta)
            steps = (
                *_proof_state(
                    given=f"corresponding(angle1={fmt_degree(theta)},angle2={fmt_degree(theta)})",
                    goal="parallel(l,m)",
                    use="corresponding_angles_converse",
                    fact="equal corresponding angles imply parallel lines",
                ),
                step("∠1=∠2", "angle_check"),
                step("corresponding angles equal", "converse"),
                step("l∥m", "result"),
            )
            question = (
                f"Two corresponding angles made by a transversal both measure ${fmt_degree(theta)}$. "
                f"{{{{GEOMETRY_DETERMINE_QUERY}}}} whether the two lines are parallel."
            )
            return _problem(question=question, steps=steps, answer="parallel", stage=self.stage, problem_type=problem_type)
        elif problem_type == "reject_parallel_claim":
            other = theta + 1 if theta < 179 else theta - 1
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, theta, other)
            steps = (
                *_proof_state(
                    given=f"claim(parallel(l,m)), corresponding({fmt_degree(theta)},{fmt_degree(other)})",
                    goal="accept_or_reject",
                    use="parallel_angle_precondition",
                    fact="corresponding angles must be equal for parallel lines",
                ),
                step(f"{fmt_degree(theta)}≠{fmt_degree(other)}", "angle_check"),
                step("corresponding precondition fails", "reject"),
                step("reject parallel claim", "result"),
            )
            question = (
                f"A diagram claims $l\\parallel m$, but a pair of corresponding angles are ${fmt_degree(theta)}$ "
                f"and ${fmt_degree(other)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            )
            return _problem(question=question, steps=steps, answer="reject parallel claim", stage=self.stage, problem_type=problem_type)
        elif problem_type == "vertical_then_corresponding":
            x = theta
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, theta)
            steps = (
                *_proof_state(
                    given=f"parallel(l,m), vertical(angle1,angle3), angle1={fmt_degree(theta)}",
                    goal="corresponding_angle_on_m",
                    use="vertical_angles and corresponding_angles",
                    fact="vertical angles equal, then corresponding angles equal",
                ),
                step("∠3=∠1", "vertical_angles"),
                step("∠3 corresponds to ∠2", "corresponding"),
                step(f"∠2={fmt_degree(theta)}", "result"),
            )
            question = f"With $l\\parallel m$, ${SCRATCH_ANGLE}1={fmt_degree(theta)}$ is vertical to ${SCRATCH_ANGLE}3$, and ${SCRATCH_ANGLE}3$ corresponds to ${SCRATCH_ANGLE}2$. {{{{GEOMETRY_FIND_QUERY}}}} ${SCRATCH_ANGLE}2$."
        elif problem_type == "near_right_same_side":
            theta = rng.choice([89, 90, 91])
            x = 180 - theta
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, theta, x, 180)
            steps = (
                *_proof_state(
                    given=f"parallel(l,m), same_side(angle1={fmt_degree(theta)},angle2)",
                    goal="angle2",
                    use="same_side_interior_angles",
                    fact=f"same_side_interior_angles_sum_to_{fmt_degree(180)}",
                ),
                step(f"∠1+∠2={fmt_degree(180)}", "same_side"),
                step(f"{fmt_degree(theta)}+∠2={fmt_degree(180)}", "substitute"),
                step(f"∠2={fmt_degree(x)}", "result"),
            )
            question = f"Parallel lines give a near-right same-side interior angle ${fmt_degree(theta)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} its partner."
        elif problem_type == "same_side":
            x = 180 - theta
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, theta, x, 180)
            steps = (
                *_proof_state(
                    given=f"parallel(l,m), same_side(angle1={fmt_degree(theta)},angle2)",
                    goal="angle2",
                    use="same_side_interior_angles",
                    fact=f"same_side_interior_angles_sum_to_{fmt_degree(180)}",
                ),
                step(f"l∥m⇒∠1+∠2={fmt_degree(180)}", "same_side"),
                step(f"{fmt_degree(theta)}+∠2={fmt_degree(180)}", "substitute"),
                step(f"∠2={fmt_degree(180)}−{fmt_degree(theta)}", "isolate"),
                step(f"∠2={fmt_degree(x)}", "result"),
            )
            question = f"With $l\\parallel m$, same-side interior ${SCRATCH_ANGLE}1={fmt_degree(theta)}$. {{{{GEOMETRY_FIND_QUERY}}}} ${SCRATCH_ANGLE}2$."
        else:
            x = theta
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, theta)
            steps = (
                *_proof_state(
                    given=f"parallel(l,m), corresponding(angle1={fmt_degree(theta)},angle2)",
                    goal="angle2",
                    use="corresponding_angles",
                    fact="corresponding_angles_are_equal",
                ),
                step("l∥m⇒∠1=∠2", "corresponding"),
                step(f"∠2={fmt_degree(theta)}", "result"),
            )
            question = f"With $l\\parallel m$, corresponding ${SCRATCH_ANGLE}1={fmt_degree(theta)}$. {{{{GEOMETRY_FIND_QUERY}}}} ${SCRATCH_ANGLE}2$."
        return _problem(question=question, steps=steps, answer=fmt_degree(x), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(x))


@GeneratorRegistry.register("isosceles_angle_chase_9_3")
class IsoscelesAngleChaseGenerator(_GeometryBase):
    @property
    def stage(self) -> str:
        return "9.3"

    @property
    def problem_types(self) -> List[str]:
        return [
            "base_from_vertex",
            "vertex_from_base",
            "apex_from_exterior",
            "base_from_other_base",
            "validate_isosceles_angles",
            "reject_isosceles_angles",
            "equilateral_boundary",
            "near_flat_vertex",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "apex_from_exterior":
            base = _angle(rng, 1, 89)
            exterior = 180 - base
            vertex = 180 - 2 * base
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, base, exterior, vertex, 180)
            steps = (
                *_proof_state(
                    given=f"isosceles(ABC,AB=AC), exterior_at_B={fmt_degree(exterior)}",
                    goal="angle(A)",
                    use="linear_pair and isosceles_base_angles",
                    fact="interior base angle is supplement of exterior angle",
                ),
                step(f"B={fmt_degree(180)}−{fmt_degree(exterior)}={fmt_degree(base)}", "linear_pair"),
                step("B=C", "base_angles"),
                step(f"A={fmt_degree(180)}−2({fmt_degree(base)})", "triangle_sum"),
                step(f"A={fmt_degree(vertex)}", "result"),
            )
            question = f"In isosceles {SCRATCH_TRIANGLE}ABC with $AB=AC$, exterior angle at $B$ is ${fmt_degree(exterior)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} ${SCRATCH_ANGLE}A$."
            answer = vertex
        elif problem_type == "base_from_other_base":
            base = _angle(rng, 1, 89)
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, base)
            steps = (
                *_proof_state(
                    given=f"isosceles(ABC,AB=AC), angle(C)={fmt_degree(base)}",
                    goal="angle(B)",
                    use="isosceles_base_angles",
                    fact="opposite equal sides have equal angles",
                ),
                step("AB=AC⇒B=C", "equal_sides"),
                step(f"C={fmt_degree(base)}", "substitute"),
                step("B=C", "base_match"),
                step(f"B={fmt_degree(base)}", "result"),
            )
            question = f"In isosceles {SCRATCH_TRIANGLE}ABC, $AB=AC$ and ${SCRATCH_ANGLE}C={fmt_degree(base)}$. {{{{GEOMETRY_FIND_QUERY}}}} ${SCRATCH_ANGLE}B$."
            answer = base
        elif problem_type == "validate_isosceles_angles":
            base = _angle(rng, 1, 89)
            vertex = 180 - 2 * base
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, base, vertex, 180)
            steps = (
                *_proof_state(
                    given=f"claimed_isosceles(AB=AC), angles(A={fmt_degree(vertex)},B={fmt_degree(base)},C={fmt_degree(base)})",
                    goal="accept_or_reject",
                    use="isosceles_angle_precondition",
                    fact=f"base angles must be equal and angles sum to {fmt_degree(180)}",
                ),
                step("B=C", "base_angle_check"),
                step(f"A+B+C={fmt_degree(vertex)}+{fmt_degree(base)}+{fmt_degree(base)}={fmt_degree(180)}", "sum_check"),
                step("equal bases and sum both pass", "precondition_check"),
                step("isosceles angle data valid", "result"),
            )
            question = f"A triangle with $AB=AC$ has angles ${fmt_degree(vertex)}$, ${fmt_degree(base)}$, ${fmt_degree(base)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether this is consistent."
            return _problem(question=question, steps=steps, answer="consistent isosceles angles", stage=self.stage, problem_type=problem_type)
        elif problem_type == "reject_isosceles_angles":
            base = _angle(rng, 2, 88)
            bad = base + 1
            vertex = 180 - base - bad
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, base, bad)
            steps = (
                *_proof_state(
                    given=f"claim(AB=AC), angles(B={fmt_degree(base)},C={fmt_degree(bad)})",
                    goal="accept_or_reject",
                    use="isosceles_base_angle_precondition",
                    fact="AB=AC requires angle(B)=angle(C)",
                ),
                step(f"B={fmt_degree(base)}, C={fmt_degree(bad)}", "compare_bases"),
                step("B≠C", "precondition_fails"),
                step("equal-side claim contradicts base angles", "check"),
                step("reject isosceles claim", "result"),
            )
            question = f"A triangle is claimed to have $AB=AC$, but base angles are ${fmt_degree(base)}$ and ${fmt_degree(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            return _problem(question=question, steps=steps, answer="reject isosceles claim", stage=self.stage, problem_type=problem_type, numeric_answer=float(vertex))
        elif problem_type == "equilateral_boundary":
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, 1)
            steps = (
                *_proof_state(
                    given="AB=BC=CA",
                    goal="each_angle",
                    use="equilateral_triangle_angles",
                    fact="equilateral is isosceles at every vertex",
                ),
                step("A=B=C", "equal_sides"),
                step(f"3A={fmt_degree(180)}", "triangle_sum"),
                step(f"A={fmt_degree(180)}/3", "divide"),
                step(f"A=B=C={fmt_degree(60)}", "result"),
            )
            question = f"Triangle $ABC$ has all three sides equal. {{{{GEOMETRY_FIND_QUERY}}}} each angle."
            answer = 60
        elif problem_type == "near_flat_vertex":
            vertex = rng.choice([2, 4])
            base = (180 - vertex) // 2
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, vertex, base, 180)
            steps = (
                *_proof_state(
                    given=f"isosceles(ABC,AB=AC), angle(A)={fmt_degree(vertex)}",
                    goal="large_base_angles",
                    use="isosceles_base_angles and triangle_angle_sum(ABC)",
                    fact="small vertex angle forces two large equal base angles",
                ),
                step("B=C", "base_angles"),
                step(f"2B={fmt_degree(180)}−{fmt_degree(vertex)}", "combine"),
                step(f"B=({fmt_degree(180)}−{fmt_degree(vertex)})/2", "divide"),
                step(f"B=C={fmt_degree(base)}", "result"),
            )
            question = f"An isosceles triangle has a near-flat apex angle ${fmt_degree(vertex)}$. {{{{GEOMETRY_FIND_QUERY}}}} the equal base angles."
            answer = base
        elif problem_type == "vertex_from_base":
            base = _angle(rng, 1, 89)
            vertex = 180 - 2 * base
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, base, vertex, 180)
            steps = (
                *_proof_state(
                    given=f"isosceles(ABC,AB=AC), angle(B)={fmt_degree(base)}",
                    goal="angle(A)",
                    use="isosceles_base_angles and triangle_angle_sum(ABC)",
                    fact="angle(B)=angle(C)",
                ),
                step("AB=AC⇒B=C", "equal_sides"),
                step(f"A+{fmt_degree(base)}+{fmt_degree(base)}={fmt_degree(180)}", "triangle_sum"),
                step(f"A={fmt_degree(180)}−2({fmt_degree(base)})", "isolate"),
                step(f"A={fmt_degree(vertex)}", "result"),
            )
            question = f"In isosceles {SCRATCH_TRIANGLE}ABC with $AB=AC$, ${SCRATCH_ANGLE}B={fmt_degree(base)}$. {{{{GEOMETRY_FIND_QUERY}}}} ${SCRATCH_ANGLE}A$."
            answer = vertex
        else:
            vertex = _angle(rng, 2, 178)
            if vertex % 2 == 1:
                vertex -= 1
            base = (180 - vertex) // 2
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, vertex, base, 180)
            steps = (
                *_proof_state(
                    given=f"isosceles(ABC,AB=AC), angle(A)={fmt_degree(vertex)}",
                    goal="angle(B), angle(C)",
                    use="isosceles_base_angles and triangle_angle_sum(ABC)",
                    fact="angle(B)=angle(C)",
                ),
                step("AB=AC⇒B=C", "equal_sides"),
                step(f"{fmt_degree(vertex)}+B+C={fmt_degree(180)}", "triangle_sum"),
                step(f"2B={fmt_degree(180)}−{fmt_degree(vertex)}", "combine"),
                step(f"B=C={fmt_degree(base)}", "result"),
            )
            question = f"In isosceles {SCRATCH_TRIANGLE}ABC with $AB=AC$, ${SCRATCH_ANGLE}A={fmt_degree(vertex)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the base angles."
            answer = base
        return _problem(question=question, steps=steps, answer=fmt_degree(answer), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(answer))


@GeneratorRegistry.register("right_triangle_altitude_9_4")
class RightTriangleAltitudeGenerator(_GeometryBase):
    @property
    def stage(self) -> str:
        return "9.4"

    @property
    def problem_types(self) -> List[str]:
        return [
            "altitude_geometric_mean",
            "leg_projection",
            "recover_hypotenuse_segment",
            "validate_altitude",
            "reject_altitude_claim",
            "solve_other_leg_projection",
            "equal_segment_boundary",
            "near_boundary_projection",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "recover_hypotenuse_segment":
            p, q, h = rng.choice([(9, 16, 12), (25, 100, 50), (100, 100, 100), (1, 100, 10)])
            steps = (
                *_proof_state(
                    given=f"right_triangle_altitude, altitude={fmt_int(h)}, segment_p={fmt_int(p)}",
                    goal="other_segment",
                    use="right_triangle_altitude_geometric_mean",
                    fact="h^2=pq",
                ),
                step("h²=pq", "geometric_mean"),
                step(f"{fmt_int(h)}²={fmt_int(p)}q", "substitute"),
                step(f"q={fmt_int(h * h)}÷{fmt_int(p)}", "isolate"),
                step(f"q={fmt_int(q)}", "result"),
            )
            question = f"A right-triangle altitude to the hypotenuse is ${fmt_int(h)}$ and one hypotenuse segment is ${fmt_int(p)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the other segment."
            answer = fmt_int(q)
            numeric = float(q)
        elif problem_type == "validate_altitude":
            p, q, h = rng.choice([(9, 16, 12), (25, 100, 50), (100, 100, 100)])
            steps = (
                *_proof_state(
                    given=f"claimed_altitude={fmt_int(h)}, hypotenuse_segments({fmt_int(p)},{fmt_int(q)})",
                    goal="accept_or_reject",
                    use="right_triangle_altitude_precondition",
                    fact="altitude^2=segment_product",
                ),
                step(f"h²={fmt_int(h * h)}", "square_altitude"),
                step(f"pq={fmt_int(p)}×{fmt_int(q)}={fmt_int(p * q)}", "segment_product"),
                step("h²=pq", "check"),
                step("altitude claim valid", "result"),
            )
            question = f"Hypotenuse segments are ${fmt_int(p)}$ and ${fmt_int(q)}$; a proposed altitude is ${fmt_int(h)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether it fits."
            return _problem(question=question, steps=steps, answer="valid altitude", stage=self.stage, problem_type=problem_type)
        elif problem_type == "reject_altitude_claim":
            p, q, h = rng.choice([(9, 16, 12), (25, 100, 50), (1, 100, 10)])
            bad = h + 1
            steps = (
                *_proof_state(
                    given=f"claimed_altitude={fmt_int(bad)}, hypotenuse_segments({fmt_int(p)},{fmt_int(q)})",
                    goal="accept_or_reject",
                    use="right_triangle_altitude_precondition",
                    fact="altitude^2 must equal segment_product",
                ),
                step(f"claimed h²={fmt_int(bad * bad)}", "square_altitude"),
                step(f"pq={fmt_int(p * q)}", "segment_product"),
                step("claimed h²≠pq", "precondition_fails"),
                step("reject altitude claim", "result"),
            )
            question = (
                f"Segments ${fmt_int(p)}$ and ${fmt_int(q)}$ are cut by a right-triangle altitude. "
                f"{{{{GEOMETRY_DETERMINE_QUERY}}}} whether altitude ${fmt_int(bad)}$ is possible."
            )
            return _problem(question=question, steps=steps, answer="reject altitude claim", stage=self.stage, problem_type=problem_type)
        elif problem_type == "solve_other_leg_projection":
            p, q, x = rng.choice([(9, 16, 20), (16, 9, 15), (75, 25, 50), (300, 100, 200)])
            c = p + q
            x2 = c * q
            steps = (
                *_proof_state(
                    given=f"right_triangle_altitude, hypotenuse_segments({fmt_int(p)},{fmt_int(q)})",
                    goal="leg_adjacent_to_second_segment",
                    use="right_triangle_leg_projection",
                    fact="leg^2=hypotenuse*adjacent_projection",
                ),
                step("b²=c·q", "projection"),
                step(f"b²={fmt_int(c)}×{fmt_int(q)}", "substitute"),
                step(f"b²={fmt_int(x2)}", "multiply"),
                step(f"b={fmt_int(x)}", "result"),
            )
            question = f"Right triangle altitude cuts the hypotenuse into ${fmt_int(p)}$ and ${fmt_int(q)}$. {{{{GEOMETRY_FIND_QUERY}}}} the leg adjacent to the second segment."
            answer = fmt_int(x)
            numeric = float(x)
        elif problem_type == "equal_segment_boundary":
            p = rng.choice([1, 25, 100])
            h = p
            steps = (
                *_proof_state(
                    given=f"right_triangle_altitude, equal_hypotenuse_segments({fmt_int(p)},{fmt_int(p)})",
                    goal="altitude",
                    use="right_triangle_altitude_geometric_mean",
                    fact="h^2=p^2 when segments are equal",
                ),
                step("h²=p·p", "geometric_mean"),
                step(f"h²={fmt_int(p)}²", "substitute"),
                step(f"h=√({fmt_int(p)}²)", "square_root"),
                step(f"h={fmt_int(h)}", "result"),
            )
            question = f"The altitude to a right triangle's hypotenuse bisects it into two segments of ${fmt_int(p)}$. {{{{GEOMETRY_FIND_QUERY}}}} the altitude."
            answer = fmt_int(h)
            numeric = float(h)
        elif problem_type == "near_boundary_projection":
            p, q, h = (1, 100, 10)
            steps = (
                *_proof_state(
                    given=f"right_triangle_altitude, hypotenuse_segments({fmt_int(p)},{fmt_int(q)})",
                    goal="altitude",
                    use="right_triangle_altitude_geometric_mean",
                    fact="boundary segment one still uses h^2=pq",
                ),
                step("h²=pq", "geometric_mean"),
                step(f"h²={fmt_int(p)}×{fmt_int(q)}", "substitute"),
                step(f"h²={fmt_int(p * q)}", "multiply"),
                step(f"h={fmt_int(h)}", "result"),
            )
            question = f"A right-triangle altitude creates a unit hypotenuse segment and a ${fmt_int(q)}$ segment. {{{{GEOMETRY_FIND_QUERY}}}} the altitude."
            answer = fmt_int(h)
            numeric = float(h)
        elif problem_type == "leg_projection":
            p, q, x = rng.choice([(9, 16, 15), (25, 75, 50), (100, 300, 200), (250, 750, 500)])
            c = p + q
            x2 = c * p
            steps = (
                *_proof_state(
                    given=f"right_triangle_altitude, hypotenuse_segments({fmt_int(p)},{fmt_int(q)})",
                    goal="adjacent_leg",
                    use="right_triangle_leg_projection",
                    fact="leg^2=hypotenuse*adjacent_projection",
                ),
                step("a²=c·p", "projection"),
                step(f"a²={fmt_int(c)}×{fmt_int(p)}", "substitute"),
                step(f"a²={fmt_int(x2)}", "multiply"),
                step(f"a={fmt_int(x)}", "result"),
            )
            question = f"Right triangle altitude splits hypotenuse into ${fmt_int(p)}$ and ${fmt_int(q)}$. {{{{GEOMETRY_FIND_QUERY}}}} the leg adjacent to ${fmt_int(p)}$."
            answer = fmt_int(x)
            numeric = float(x)
        else:
            p, q, h = rng.choice([(9, 16, 12), (25, 100, 50), (100, 100, 100), (1, 100, 10), (10, 1_000, 100)])
            steps = (
                *_proof_state(
                    given=f"right_triangle_altitude, hypotenuse_segments({fmt_int(p)},{fmt_int(q)})",
                    goal="altitude",
                    use="right_triangle_altitude_geometric_mean",
                    fact="altitude^2=segment_product",
                ),
                step("h²=pq", "geometric_mean"),
                step(f"h²={fmt_int(p)}×{fmt_int(q)}", "substitute"),
                step(f"h²={fmt_int(p * q)}", "multiply"),
                step(f"h={fmt_int(h)}", "result"),
            )
            question = f"Right triangle altitude splits hypotenuse into ${fmt_int(p)}$ and ${fmt_int(q)}$. {{{{GEOMETRY_FIND_QUERY}}}} the altitude."
            answer = fmt_int(h)
            numeric = float(h)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("similar_triangle_ratio_9_5")
class SimilarTriangleRatioGenerator(_GeometryBase):
    @property
    def stage(self) -> str:
        return "9.5"

    @property
    def problem_types(self) -> List[str]:
        return [
            "side_scale",
            "aa_scale",
            "parallel_auxiliary_scale",
            "reject_correspondence",
            "solve_scale_from_sides",
            "recover_reference_side",
            "validate_similarity_ratios",
            "construct_midline_similarity",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        ratio = rng.choice([Fraction(1), Fraction(2), Fraction(3, 2), Fraction(2, 3), Fraction(99, 100), Fraction(100, 99)])
        small = _pos(rng)
        known = ratio.denominator * small
        target = ratio.numerator * small
        if problem_type == "solve_scale_from_sides":
            # Force the displayed sides to carry a common factor (small>=2) so the
            # substitute fraction is genuinely unreduced and the "reduce" step does
            # real work; small=1 would make substitute==reduce (an unlearnable dup).
            sm = small if small >= 2 else 2
            tgt = ratio.numerator * sm
            kn = ratio.denominator * sm
            steps = (
                *_proof_state(
                    given=f"similar(ABC,DEF), BC={fmt_int(tgt)}, EF={fmt_int(kn)}",
                    goal="scale",
                    use="similar_triangle_side_ratio",
                    fact="scale is a corresponding-side quotient",
                ),
                step("scale=BC/EF", "side_ratio"),
                step(f"scale={fmt_int(tgt)}/{fmt_int(kn)}", "substitute"),
                step(f"scale={fmt_frac(ratio)}", "reduce"),
                step("corresponding ratios fixed", "result"),
            )
            question = f"Similar triangles have corresponding sides $BC={fmt_int(tgt)}$ and $EF={fmt_int(kn)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the scale factor."
            return _problem(question=question, steps=steps, answer=fmt_frac(ratio), stage=self.stage, problem_type=problem_type)

        if problem_type == "recover_reference_side":
            steps = (
                *_proof_state(
                    given=f"similar(ABC,DEF), scale={fmt_frac(ratio)}, BC={fmt_int(target)}",
                    goal="EF",
                    use="similar_triangle_side_ratio",
                    fact="BC/EF=scale",
                ),
                step(f"{fmt_int(target)}/x={fmt_frac(ratio)}", "setup"),
                step(f"x={fmt_int(target)}÷{fmt_divisor(ratio)}", "isolate"),
                step(f"x={fmt_int(known)}", "result"),
                step("reference side recovered", "check"),
            )
            question = f"If $ABC\\sim DEF$ has scale ${fmt_frac(ratio)}$ and $BC={fmt_int(target)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $EF$."
            return _problem(question=question, steps=steps, answer=fmt_int(known), stage=self.stage, problem_type=problem_type, numeric_answer=float(known))

        if problem_type == "validate_similarity_ratios":
            steps = (
                *_proof_state(
                    given=f"AB/DE={fmt_frac(ratio)}, BC/EF={fmt_frac(ratio)}",
                    goal="ratio_consistency",
                    use="similar_triangle_precondition",
                    fact="corresponding ratios must agree",
                ),
                step(f"AB/DE={fmt_frac(ratio)}", "first_ratio"),
                step(f"BC/EF={fmt_frac(ratio)}", "second_ratio"),
                step("ratios equal", "equality_check"),
                step("similarity ratios consistent", "result"),
            )
            question = f"Two corresponding side ratios in proposed similar triangles both equal ${fmt_frac(ratio)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} consistency. Answer consistent ratios or inconsistent ratios."
            return _problem(question=question, steps=steps, answer="consistent ratios", stage=self.stage, problem_type=problem_type)

        if problem_type == "construct_midline_similarity":
            de = small
            bc = 2 * small
            steps = (
                *_proof_state(
                    given=f"construct midline DE∥BC, DE={fmt_int(de)}",
                    goal="BC",
                    use="midline_similarity",
                    fact="midline triangle has scale 1/2",
                ),
                step("construct DE through side midpoints", "construct"),
                step("DE/BC=1/2", "midline_ratio"),
                step(f"{fmt_int(de)}/x=1/2", "substitute"),
                step(f"x={fmt_int(bc)}", "result"),
            )
            question = f"In $ABC$, $DE$ is the midline parallel to $BC$ and $DE={fmt_int(de)}$. {{{{GEOMETRY_FIND_QUERY}}}} $BC$."
            return _problem(question=question, steps=steps, answer=fmt_int(bc), stage=self.stage, problem_type=problem_type, numeric_answer=float(bc))

        if problem_type == "reject_correspondence":
            bad = target + ratio.denominator
            steps = (
                *_proof_state(
                    given=f"claim(ABC~DEF), AB/DE={fmt_frac(ratio)}, BC/EF={fmt_frac(Fraction(bad, known))}",
                    goal="validate_correspondence",
                    use="similar_triangle_precondition",
                    fact="matching_side_ratios_must_be_equal",
                ),
                step(f"AB/DE={fmt_frac(ratio)}", "ratio_1"),
                step(f"BC/EF={fmt_int(bad)}/{fmt_int(known)}", "ratio_2"),
                step(f"{fmt_frac(ratio)}≠{fmt_frac(Fraction(bad, known))}", "reject"),
                step("correspondence invalid", "result"),
            )
            question = (
                f"A proposed similarity sends $AB\\leftrightarrow DE$ and $BC\\leftrightarrow EF$. "
                f"If $AB/DE={fmt_frac(ratio)}$, $BC={fmt_int(bad)}$, and $EF={fmt_int(known)}$, "
                f"{{{{GEOMETRY_DETERMINE_QUERY}}}} whether the correspondence is valid. "
                f"Answer accept correspondence or reject correspondence."
            )
            return _problem(question=question, steps=steps, answer="reject correspondence", stage=self.stage, problem_type=problem_type)

        if problem_type == "parallel_auxiliary_scale":
            de = ratio.numerator * small
            bc = ratio.denominator * small
            steps = (
                *_proof_state(
                    given=f"construct(DE∥BC), AD/AB={fmt_frac(ratio)}, DE={fmt_int(de)}",
                    goal="BC",
                    use="parallel_line_similarity",
                    fact="DE∥BC gives triangle ADE similar triangle ABC",
                ),
                step("construct DE∥BC⇒△ADE∼△ABC", "construct_parallel"),
                step(f"AD/AB=DE/BC={fmt_frac(ratio)}", "proportion"),
                step(f"{fmt_int(de)}/x={fmt_frac(ratio)}", "setup"),
                step(f"x={fmt_int(de)}÷{fmt_divisor(ratio)}={fmt_int(bc)}", "result"),
            )
            question = (
                f"In ${SCRATCH_TRIANGLE}ABC$, draw $DE\\parallel BC$. If $AD/AB={fmt_frac(ratio)}$ "
                f"and $DE={fmt_int(de)}$, {{{{GEOMETRY_FIND_QUERY}}}} $BC$."
            )
            return _problem(question=question, steps=steps, answer=fmt_int(bc), stage=self.stage, problem_type=problem_type, numeric_answer=float(bc))

        if problem_type == "aa_scale":
            steps = (
                *_proof_state(
                    given=f"angle(A)=angle(D), angle(B)=angle(E), EF={fmt_int(known)}",
                    goal="BC",
                    use="AA_similarity_then_side_ratio",
                    fact="two_equal_angles imply similar triangles",
                ),
                step("∠A=∠D and ∠B=∠E", "angle_precondition"),
                step("△ABC∼△DEF", "aa_similarity"),
                step(f"x/{fmt_int(known)}={fmt_frac(ratio)}", "side_ratio"),
                step(f"x={fmt_frac(ratio)}×{fmt_int(known)}={fmt_int(target)}", "result"),
            )
            question = (
                f"Triangles have ${SCRATCH_ANGLE}A={SCRATCH_ANGLE}D$ and ${SCRATCH_ANGLE}B={SCRATCH_ANGLE}E$. "
                f"If the similarity scale is ${fmt_frac(ratio)}$ and $EF={fmt_int(known)}$, "
                f"{{{{GEOMETRY_RECOVER_QUERY}}}} $BC$."
            )
            return _problem(question=question, steps=steps, answer=fmt_int(target), stage=self.stage, problem_type=problem_type, numeric_answer=float(target))

        steps = (
            *_proof_state(
                given=f"similar(ABC,DEF), scale={fmt_frac(ratio)}, EF={fmt_int(known)}",
                goal="BC",
                use="similar_triangle_side_ratio",
                fact="corresponding_sides_are_proportional",
            ),
            step("△ABC∼△DEF⇒AB/DE=BC/EF", "similarity"),
            step(f"AB/DE={fmt_int(ratio.numerator)}/{fmt_int(ratio.denominator)}", "scale"),
            step(f"x/{fmt_int(known)}={fmt_frac(ratio)}", "setup"),
            step(f"x={fmt_frac(ratio)}×{fmt_int(known)}={fmt_int(target)}", "result"),
        )
        question = f"If ${SCRATCH_TRIANGLE}ABC\\sim {SCRATCH_TRIANGLE}DEF$ with scale ${fmt_frac(ratio)}$ and $EF={fmt_int(known)}$, {{{{GEOMETRY_FIND_QUERY}}}} $BC$."
        return _problem(question=question, steps=steps, answer=fmt_int(target), stage=self.stage, problem_type=problem_type, numeric_answer=float(target))


@GeneratorRegistry.register("area_ratio_common_height_9_6")
class AreaRatioCommonHeightGenerator(_GeometryBase):
    @property
    def stage(self) -> str:
        return "9.6"

    @property
    def problem_types(self) -> List[str]:
        return [
            "common_height",
            "recover_base_ratio",
            "find_other_area",
            "common_base_height_ratio",
            "validate_common_height",
            "reject_height_mismatch",
            "total_area_partition",
            "equal_base_boundary",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        ratio = rng.choice([Fraction(1), Fraction(2), Fraction(1, 2), Fraction(3, 5), Fraction(99, 100), Fraction(100, 99)])
        area2 = ratio.denominator * rng.choice([10, 25, 50, 100, 999])
        area1 = ratio * area2
        if problem_type == "recover_base_ratio":
            unit = _pos(rng)
            base2 = ratio.denominator * unit
            base1 = ratio.numerator * unit
            steps = (
                *_proof_state(
                    given=f"triangles_share_height, area_ratio={fmt_frac(ratio)}, BC={fmt_int(base2)}",
                    goal="AB",
                    use="area_ratio_common_height",
                    fact="base_ratio equals area_ratio when heights match",
                ),
                step("[ABD]/[CBD]=AB/BC", "common_height"),
                step(f"{fmt_frac(ratio)}=AB/{fmt_int(base2)}", "substitute"),
                step(f"AB={fmt_frac(ratio)}×{fmt_int(base2)}", "isolate"),
                step(f"AB={fmt_int(base1)}", "result"),
            )
            question = (
                f"Two triangles share a height. Their areas are in ratio ${fmt_frac(ratio)}$, and the second base is "
                f"${fmt_int(base2)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the first base."
            )
            return _problem(question=question, steps=steps, answer=fmt_int(base1), stage=self.stage, problem_type=problem_type, numeric_answer=float(base1))

        if problem_type == "find_other_area":
            steps = (
                *_proof_state(
                    given=f"triangles_share_height(ABD,CBD), AB/BC={fmt_frac(ratio)}, area(ABD)={fmt_frac(area1)}",
                    goal="area(CBD)",
                    use="area_ratio_common_height",
                    fact="[ABD]/[CBD]=AB/BC",
                ),
                step(f"{fmt_frac(area1)}/x={fmt_frac(ratio)}", "area_ratio"),
                step(f"x={fmt_frac(area1)}÷{fmt_divisor(ratio)}", "isolate"),
                step(f"x={fmt_frac(area1)}×{fmt_int(ratio.denominator)}/{fmt_int(ratio.numerator)}", "invert_ratio"),
                step(f"x={fmt_int(area2)}", "result"),
            )
            question = (
                f"Triangles $ABD$ and $CBD$ share their altitude to $AC$. If $AB/BC={fmt_frac(ratio)}$ and "
                f"$[ABD]={fmt_frac(area1)}$, {{{{GEOMETRY_FIND_QUERY}}}} $[CBD]$."
            )
            return _problem(question=question, steps=steps, answer=fmt_int(area2), stage=self.stage, problem_type=problem_type, numeric_answer=float(area2))

        if problem_type == "common_base_height_ratio":
            height_ratio = ratio
            steps = (
                *_proof_state(
                    given=f"triangles_share_base, height_ratio={fmt_frac(height_ratio)}, area_2={fmt_int(area2)}",
                    goal="area_1",
                    use="area_ratio_common_base",
                    fact="areas_with_common_base_have_height_ratio",
                ),
                step("[1]/[2]=h₁/h₂", "common_base"),
                step(f"[1]/{fmt_int(area2)}={fmt_frac(height_ratio)}", "substitute"),
                step(f"[1]={fmt_frac(height_ratio)}×{fmt_int(area2)}", "isolate"),
                step(f"[1]={fmt_frac(area1)}", "result"),
            )
            question = f"Two triangles share a base. Their heights have ratio ${fmt_frac(height_ratio)}$, and the second area is ${fmt_int(area2)}$. {{{{GEOMETRY_FIND_QUERY}}}} the first area."
            return _problem(question=question, steps=steps, answer=fmt_frac(area1), stage=self.stage, problem_type=problem_type, numeric_answer=float(area1))

        if problem_type == "validate_common_height":
            steps = (
                *_proof_state(
                    given=f"AB/BC={fmt_frac(ratio)}, area(ABD)/area(CBD)={fmt_frac(ratio)}",
                    goal="common_height_consistency",
                    use="area_ratio_common_height_converse_check",
                    fact="matching area and base ratios are consistent with equal heights",
                ),
                step(f"[ABD]/[CBD]={fmt_frac(ratio)}", "area_ratio"),
                step(f"AB/BC={fmt_frac(ratio)}", "base_ratio"),
                step("ratios match", "check"),
                step("common-height claim consistent", "result"),
            )
            question = (
                f"A pair of triangles has base ratio ${fmt_frac(ratio)}$ and area ratio ${fmt_frac(ratio)}$. "
                f"{{{{GEOMETRY_DETERMINE_QUERY}}}} whether equal heights are consistent."
            )
            return _problem(question=question, steps=steps, answer="consistent equal heights", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_height_mismatch":
            bad_area1 = area1 + 1
            steps = (
                *_proof_state(
                    given=f"claim(common_height), AB/BC={fmt_frac(ratio)}, areas=({fmt_frac(bad_area1)},{fmt_int(area2)})",
                    goal="accept_or_reject",
                    use="area_ratio_common_height_precondition",
                    fact="common-height area ratio must equal base ratio",
                ),
                step(f"area ratio={fmt_frac(bad_area1)}/{fmt_int(area2)}", "area_ratio"),
                step(f"base ratio={fmt_frac(ratio)}", "base_ratio"),
                step("ratios unequal", "precondition_fails"),
                step("reject common-height claim", "result"),
            )
            question = (
                f"A diagram claims two triangles share a height. Their base ratio is ${fmt_frac(ratio)}$, but their "
                f"areas are ${fmt_frac(bad_area1)}$ and ${fmt_int(area2)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            )
            return _problem(question=question, steps=steps, answer="reject common-height claim", stage=self.stage, problem_type=problem_type)

        if problem_type == "total_area_partition":
            m, n = rng.choice([(3, 5), (5, 8), (99, 100), (100, 99)])
            unit = rng.choice([10, 25, 50])
            total = (m + n) * unit
            part = m * unit
            steps = (
                *_proof_state(
                    given=f"common_height_partition, base_ratio={m}:{n}, total_area={fmt_int(total)}",
                    goal="first_area",
                    use="area_ratio_common_height",
                    fact="area shares follow base shares",
                ),
                step(f"first share={fmt_int(m)}/({fmt_int(m)}+{fmt_int(n)})", "partition_ratio"),
                step(f"[first]={fmt_int(total)}×{fmt_int(m)}/{fmt_int(m + n)}", "substitute"),
                step(f"[first]={fmt_int(m + n)}×{fmt_int(unit)}×{fmt_int(m)}/{fmt_int(m + n)}", "cancel_total"),
                step(f"[first]={fmt_int(part)}", "result"),
            )
            question = f"A triangle is split by a cevian into bases in ratio ${fmt_int(m)}:{fmt_int(n)}$ and total area ${fmt_int(total)}$. {{{{GEOMETRY_FIND_QUERY}}}} the first subarea."
            return _problem(question=question, steps=steps, answer=fmt_int(part), stage=self.stage, problem_type=problem_type, numeric_answer=float(part))

        if problem_type == "equal_base_boundary":
            area = rng.choice([10, 100, 999])
            steps = (
                *_proof_state(
                    given=f"triangles_share_height, AB=BC, area(CBD)={fmt_int(area)}",
                    goal="area(ABD)",
                    use="area_ratio_common_height",
                    fact="equal bases with equal heights give equal areas",
                ),
                step("[ABD]/[CBD]=AB/BC", "common_height"),
                step("AB/BC=1", "equal_bases"),
                step(f"[ABD]/{fmt_int(area)}=1", "substitute"),
                step(f"[ABD]={fmt_int(area)}", "result"),
            )
            question = f"Two triangles share a height and have equal bases $AB=BC$. If $[CBD]={fmt_int(area)}$, {{{{GEOMETRY_FIND_QUERY}}}} $[ABD]$."
            return _problem(question=question, steps=steps, answer=fmt_int(area), stage=self.stage, problem_type=problem_type, numeric_answer=float(area))

        steps = (
            *_proof_state(
                given=f"triangles_share_height(ABD,CBD), AB/BC={fmt_frac(ratio)}, area(CBD)={fmt_int(area2)}",
                goal="area(ABD)",
                use="area_ratio_common_height",
                fact="areas_with_common_height_have_base_ratio",
            ),
            step("[ABD]/[CBD]=AB/BC", "common_height"),
            step(f"[ABD]/{fmt_int(area2)}={fmt_frac(ratio)}", "substitute"),
            step(f"[ABD]={fmt_frac(ratio)}×{fmt_int(area2)}", "isolate"),
            step(f"[ABD]={fmt_frac(area1)}", "result"),
        )
        question = f"Triangles $ABD$ and $CBD$ share altitude to $AC$. If $AB/BC={fmt_frac(ratio)}$ and $[CBD]={fmt_int(area2)}$, {{{{GEOMETRY_FIND_QUERY}}}} $[ABD]$."
        return _problem(question=question, steps=steps, answer=fmt_frac(area1), stage=self.stage, problem_type=problem_type, numeric_answer=float(area1))


@GeneratorRegistry.register("special_right_triangle_9_7")
class SpecialRightTriangleGenerator(_GeometryBase):
    @property
    def stage(self) -> str:
        return "9.7"

    @property
    def problem_types(self) -> List[str]:
        return [
            "fortyfive",
            "fortyfive_leg_from_hypotenuse",
            "fortyfive_perimeter",
            "thirty_sixty",
            "thirty_sixty_short_from_hypotenuse",
            "thirty_sixty_long_from_short",
            "thirty_sixty_short_from_long",
            "reject_non_special_angles",
            "construct_equilateral_altitude",
            "validate_special_ratio",
            "reject_hypotenuse_claim",
            "unit_short_boundary",
            "scale_ratio_table",
            "inverse_scale_triangle",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        s = _pos(rng)
        if problem_type == "construct_equilateral_altitude":
            steps = (
                *_proof_state(
                    given=f"equilateral_triangle side={fmt_int(2 * s)}",
                    goal="altitude",
                    use="30-60-90 altitude construction",
                    fact="altitude splits equilateral triangle into two 30-60-90 triangles",
                ),
                step("construct altitude to base", "construct"),
                step(f"short_leg={fmt_int(s)}", "half_base"),
                step(f"altitude={fmt_int(s)}√3", "result"),
            )
            question = f"An equilateral triangle has side ${fmt_int(2 * s)}$. Drop an altitude. {{{{GEOMETRY_FIND_QUERY}}}} the altitude."
            answer = f"{fmt_int(s)}√3"
            numeric = None
        elif problem_type == "validate_special_ratio":
            steps = (
                *_proof_state(
                    given=f"30-60-90 sides({fmt_int(s)}, {fmt_int(s)}√3, {fmt_int(2 * s)})",
                    goal="ratio_check",
                    use="thirty_sixty_ninety_ratio",
                    fact="side_ratio must be s:s√3:2s",
                ),
                step("s:s√3:2s", "ratio"),
                step(f"{fmt_int(s)}:{fmt_int(s)}√3:{fmt_int(2 * s)}", "substitute"),
                step("ratio valid", "result"),
            )
            question = f"A triangle has angles $30°$, $60°$, $90°$ and sides ${fmt_int(s)}$, ${fmt_int(s)}√3$, ${fmt_int(2 * s)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the ratio."
            return _problem(question=question, steps=steps, answer="valid special-right ratio", stage=self.stage, problem_type=problem_type)
        elif problem_type == "reject_hypotenuse_claim":
            bad = 2 * s + 1
            steps = (
                *_proof_state(
                    given=f"30-60-90 short_leg={fmt_int(s)}, claimed_hypotenuse={fmt_int(bad)}",
                    goal="accept_or_reject",
                    use="thirty_sixty_ninety_precondition",
                    fact="hypotenuse must equal twice the short leg",
                ),
                step(f"expected hypotenuse=2×{fmt_int(s)}", "expected"),
                step(f"{fmt_int(2 * s)}≠{fmt_int(bad)}", "precondition_fails"),
                step("reject hypotenuse claim", "result"),
            )
            question = f"In a $30°$-$60°$-$90°$ triangle, short leg is ${fmt_int(s)}$ but hypotenuse is claimed ${fmt_int(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            return _problem(question=question, steps=steps, answer="reject hypotenuse claim", stage=self.stage, problem_type=problem_type)
        elif problem_type == "unit_short_boundary":
            s = 1
            steps = (
                *_proof_state(
                    given="30-60-90 short_leg=1",
                    goal="all_sides",
                    use="thirty_sixty_ninety_ratio",
                    fact="unit short leg gives boundary ratio 1:√3:2",
                ),
                step("s:s√3:2s", "ratio"),
                step("s=1", "substitute"),
                step("sides=1,√3,2", "result"),
            )
            question = "A $30°$-$60°$-$90°$ triangle has unit short leg. {{GEOMETRY_FIND_QUERY}} all side lengths."
            answer = "1, √3, 2"
            numeric = None
        elif problem_type == "scale_ratio_table":
            steps = (
                *_proof_state(
                    given=f"45-45-90 scale={fmt_int(s)}",
                    goal="side_ratio_table",
                    use="fortyfive_fortyfive_ninety_ratio",
                    fact="multiplying the primitive ratio preserves the invariant",
                ),
                step("primitive ratio=1:1:√2", "invariant_ratio"),
                step(f"scale by {fmt_int(s)}", "scale"),
                step(f"sides={fmt_int(s)}:{fmt_int(s)}:{fmt_int(s)}√2", "result"),
            )
            question = f"Scale the primitive $45°$-$45°$-$90°$ ratio by ${fmt_int(s)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the side table."
            answer = f"{fmt_int(s)}, {fmt_int(s)}, {fmt_int(s)}√2"
            numeric = None
        elif problem_type == "inverse_scale_triangle":
            steps = (
                *_proof_state(
                    given=f"45-45-90 hypotenuse={fmt_int(s)}√2",
                    goal="scale",
                    use="fortyfive_fortyfive_ninety_ratio",
                    fact="hypotenuse divided by √2 recovers the scale",
                ),
                step(f"scale√2={fmt_int(s)}√2", "inverse_map"),
                step(f"scale={fmt_int(s)}", "cancel"),
                step("legs equal the scale", "result"),
            )
            question = f"A $45°$-$45°$-$90°$ triangle has hypotenuse ${fmt_int(s)}√2$. {{{{GEOMETRY_RECOVER_QUERY}}}} its scale."
            answer = fmt_int(s)
            numeric = float(s)
        elif problem_type == "fortyfive_leg_from_hypotenuse":
            steps = (
                *_proof_state(
                    given=f"triangle_type(45-45-90), hypotenuse={fmt_int(s)}√2",
                    goal="leg",
                    use="fortyfive_fortyfive_ninety_ratio",
                    fact="side_ratio=s:s:s√2",
                ),
                step(f"hypotenuse=s√2={fmt_int(s)}√2", "ratio"),
                step(f"s={fmt_int(s)}", "cancel_sqrt2"),
                step(f"leg={fmt_int(s)}", "result"),
            )
            question = f"In a $45°$-$45°$-$90°$ triangle, the hypotenuse is ${fmt_int(s)}√2$. {{{{GEOMETRY_RECOVER_QUERY}}}} a leg."
            answer = fmt_int(s)
            numeric = float(s)
        elif problem_type == "fortyfive_perimeter":
            steps = (
                *_proof_state(
                    given=f"triangle_type(45-45-90), leg={fmt_int(s)}",
                    goal="perimeter",
                    use="fortyfive_fortyfive_ninety_ratio",
                    fact="side_lengths=s,s,s√2",
                ),
                step(f"sides={fmt_int(s)},{fmt_int(s)},{fmt_int(s)}√2", "ratio"),
                step(f"P={fmt_int(s)}+{fmt_int(s)}+{fmt_int(s)}√2", "sum"),
                step(f"P={fmt_int(2 * s)}+{fmt_int(s)}√2", "result"),
            )
            question = f"A $45°$-$45°$-$90°$ triangle has leg ${fmt_int(s)}$. {{{{GEOMETRY_FIND_QUERY}}}} its exact perimeter."
            answer = f"{fmt_int(2 * s)}+{fmt_int(s)}√2"
            numeric = None
        elif problem_type == "thirty_sixty_short_from_hypotenuse":
            hyp = 2 * s
            steps = (
                *_proof_state(
                    given=f"triangle_type(30-60-90), hypotenuse={fmt_int(hyp)}",
                    goal="short_leg",
                    use="thirty_sixty_ninety_ratio",
                    fact="hypotenuse=2*short_leg",
                ),
                step("c=2s", "ratio"),
                step(f"{fmt_int(hyp)}=2s", "substitute"),
                step(f"s={fmt_int(s)}", "result"),
            )
            question = f"In a $30°$-$60°$-$90°$ triangle, the hypotenuse is ${fmt_int(hyp)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the short leg."
            answer = fmt_int(s)
            numeric = float(s)
        elif problem_type == "thirty_sixty_long_from_short":
            steps = (
                *_proof_state(
                    given=f"triangle_type(30-60-90), short_leg={fmt_int(s)}",
                    goal="long_leg",
                    use="thirty_sixty_ninety_ratio",
                    fact="long_leg=short_leg*√3",
                ),
                step("long=s√3", "ratio"),
                step(f"s={fmt_int(s)}", "substitute"),
                step(f"long={fmt_int(s)}√3", "result"),
            )
            question = f"A $30°$-$60°$-$90°$ triangle has short leg ${fmt_int(s)}$. {{{{GEOMETRY_FIND_QUERY}}}} the long leg."
            answer = f"{fmt_int(s)}√3"
            numeric = None
        elif problem_type == "thirty_sixty_short_from_long":
            steps = (
                *_proof_state(
                    given=f"triangle_type(30-60-90), long_leg={fmt_int(s)}√3",
                    goal="short_leg",
                    use="thirty_sixty_ninety_ratio",
                    fact="long_leg=short_leg*√3",
                ),
                step(f"{fmt_int(s)}√3=x√3", "ratio"),
                step(f"x={fmt_int(s)}", "cancel_sqrt3"),
                step(f"short_leg={fmt_int(s)}", "result"),
            )
            question = f"In a $30°$-$60°$-$90°$ triangle, the long leg is ${fmt_int(s)}√3$. {{{{GEOMETRY_RECOVER_QUERY}}}} the short leg."
            answer = fmt_int(s)
            numeric = float(s)
        elif problem_type == "reject_non_special_angles":
            steps = (
                *_proof_state(
                    given="triangle_angles(30°,45°,105°)",
                    goal="special_right_ratio_applicable",
                    use="special_right_triangle_precondition",
                    fact="45-45-90 or 30-60-90 requires a 90° angle",
                ),
                step("no angle is 90°", "precondition"),
                step("special right ratio forbidden", "reject"),
                step("reject special-right shortcut", "result"),
            )
            question = "A triangle has angles $30°$, $45°$, and $105°$. {{GEOMETRY_DETERMINE_QUERY}} whether a special-right side ratio applies."
            return _problem(question=question, steps=steps, answer="reject special-right shortcut", stage=self.stage, problem_type=problem_type)
        elif problem_type == "thirty_sixty":
            steps = (
                *_proof_state(
                    given=f"triangle_type(30-60-90), short_leg={fmt_int(s)}",
                    goal="hypotenuse",
                    use="thirty_sixty_ninety_ratio",
                    fact="side_ratio=s:s√3:2s",
                ),
                step("30°-60°-90°⇒s:s√3:2s", "ratio"),
                step(f"s={fmt_int(s)}", "substitute"),
                step(f"c=2s=2×{fmt_int(s)}", "hypotenuse"),
                step(f"c={fmt_int(2 * s)}", "result"),
            )
            question = f"In a $30°$-$60°$-$90°$ triangle, the short leg is ${fmt_int(s)}$. {{{{GEOMETRY_FIND_QUERY}}}} the hypotenuse."
            answer = fmt_int(2 * s)
            numeric = float(2 * s)
        else:
            steps = (
                *_proof_state(
                    given=f"triangle_type(45-45-90), leg={fmt_int(s)}",
                    goal="hypotenuse",
                    use="fortyfive_fortyfive_ninety_ratio",
                    fact="side_ratio=s:s:s√2",
                ),
                step("45°-45°-90°⇒s:s:s√2", "ratio"),
                step(f"s={fmt_int(s)}", "substitute"),
                step(f"c=s√2={fmt_int(s)}√2", "result"),
            )
            question = f"In a $45°$-$45°$-$90°$ triangle, a leg is ${fmt_int(s)}$. {{{{GEOMETRY_FIND_QUERY}}}} the hypotenuse."
            answer = f"{fmt_int(s)}√2"
            numeric = None
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)
