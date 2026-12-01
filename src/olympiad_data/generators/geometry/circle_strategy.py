"""Stage 10 circle geometry strategy generators."""

from __future__ import annotations

import random
from fractions import Fraction
from typing import List, Optional

from olympiad_data.core.symbol_spin import SCRATCH_ANGLE
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.geometry.strategy_common import (
    ANGLE_BORDERS,
    DEGREES,
    POS_BORDERS,
    attach_radian_conversion,
    canonical_dsl as dsl,
    canonical_step as step,
    choose_angle_unit,
    fmt_degree,
    fmt_frac,
    fmt_int,
)
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "InscribedAngleGenerator",
    "CyclicQuadrilateralGenerator",
    "TangentChordAngleGenerator",
    "ChordIntersectionPowerGenerator",
    "SecantTangentPowerGenerator",
    "TangentLengthsEqualGenerator",
    "RadicalAxisPowerGenerator",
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


def _angle(rng: random.Random, *, even_arc: bool = False) -> int:
    pool = [a for a in ANGLE_BORDERS if 1 <= a <= 179]
    pool.extend(rng.randint(1, 179) for _ in range(5))
    value = rng.choice(pool)
    if even_arc and value % 2:
        value = value + 1 if value < 179 else value - 1
    return value


def _square_case(rng: random.Random) -> tuple[int, int, int]:
    return rng.choice([(1, 100, 10), (4, 25, 10), (9, 16, 12), (10, 1_000, 100), (100, 100, 100)])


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


class _CircleBase(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("inscribed_angle_10_1")
class InscribedAngleGenerator(_CircleBase):
    @property
    def stage(self) -> str:
        return "10.1"

    @property
    def problem_types(self) -> List[str]:
        return [
            "angle_from_arc",
            "arc_from_angle",
            "diameter_right_angle",
            "recover_major_arc",
            "validate_inscribed_angle",
            "reject_wrong_arc",
            "near_semicircle_angle",
            "same_arc_equal_angles",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "diameter_right_angle":
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, 1)
            steps = (
                *_proof_state(
                    given="diameter(AC), point_B_on_circle",
                    goal="angle(ABC)",
                    use="inscribed_angle_theorem",
                    fact=f"angle subtending a diameter is {fmt_degree(90)}",
                ),
                step(f"arc_AC={fmt_degree(180)}", "diameter_arc"),
                step("∠ABC=arc_AC/2", "inscribed_angle"),
                step(f"∠ABC={fmt_degree(90)}", "result"),
            )
            question = f"Chord $AC$ is a diameter and $B$ lies on the circle. {{{{GEOMETRY_FIND_QUERY}}}} inscribed ${SCRATCH_ANGLE}ABC$."
            return _problem(question=question, steps=steps, answer=fmt_degree(90), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(90))

        if problem_type == "recover_major_arc":
            minor = _angle(rng, even_arc=True)
            major = 360 - minor
            angle = major // 2
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, minor, major, angle, 360)
            steps = (
                *_proof_state(
                    given=f"inscribed_angle(ABC)={fmt_degree(angle)}, minor_arc_AC={fmt_degree(minor)}",
                    goal="major_arc_AC",
                    use="inscribed_angle_theorem",
                    fact="inscribed angle can intercept the opposite arc",
                ),
                step("major_arc=2∠ABC", "arc_from_angle"),
                step(f"major_arc=2×{fmt_degree(angle)}", "substitute"),
                step(f"major_arc={fmt_degree(major)}", "result"),
            )
            question = f"Inscribed ${SCRATCH_ANGLE}ABC={fmt_degree(angle)}$ opens onto the major arc $AC$. {{{{GEOMETRY_RECOVER_QUERY}}}} that arc."
            return _problem(question=question, steps=steps, answer=fmt_degree(major), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(major))

        if problem_type == "validate_inscribed_angle":
            arc = _angle(rng, even_arc=True)
            angle = arc // 2
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, arc, angle)
            steps = (
                *_proof_state(
                    given=f"arc_AC={fmt_degree(arc)}, angle(ABC)={fmt_degree(angle)}",
                    goal="accept_or_reject",
                    use="inscribed_angle_precondition",
                    fact="angle must equal half intercepted arc",
                ),
                step(f"arc_AC/2={fmt_degree(arc)}/2", "half_arc"),
                step(f"arc_AC/2={fmt_degree(angle)}", "check"),
                step("inscribed angle data valid", "result"),
            )
            question = f"Arc $AC$ measures ${fmt_degree(arc)}$ and inscribed ${SCRATCH_ANGLE}ABC={fmt_degree(angle)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether they match."
            return _problem(question=question, steps=steps, answer="valid inscribed angle", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_wrong_arc":
            arc = _angle(rng, even_arc=True)
            angle = arc // 2 + 1
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, arc, angle, arc // 2)
            steps = (
                *_proof_state(
                    given=f"claim(inscribed_angle), arc_AC={fmt_degree(arc)}, angle(ABC)={fmt_degree(angle)}",
                    goal="accept_or_reject",
                    use="inscribed_angle_precondition",
                    fact="angle must equal half intercepted arc",
                ),
                step(f"expected angle={fmt_degree(arc)}/2", "half_arc"),
                step(f"expected angle={fmt_degree(arc // 2)}≠{fmt_degree(angle)}", "precondition_fails"),
                step("reject inscribed-angle claim", "result"),
            )
            question = f"A diagram claims arc $AC={fmt_degree(arc)}$ subtends inscribed angle ${fmt_degree(angle)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            return _problem(question=question, steps=steps, answer="reject inscribed-angle claim", stage=self.stage, problem_type=problem_type)

        if problem_type == "near_semicircle_angle":
            arc = rng.choice([178, 180])
            angle = arc // 2
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, arc, angle)
            steps = (
                *_proof_state(
                    given=f"near_semicircle_arc={fmt_degree(arc)}",
                    goal="inscribed_angle",
                    use="inscribed_angle_theorem",
                    fact=f"angle is half the intercepted arc even near {fmt_degree(180)}",
                ),
                step("∠=arc/2", "inscribed_angle"),
                step(f"∠={fmt_degree(arc)}/2", "substitute"),
                step(f"∠={fmt_degree(angle)}", "result"),
            )
            question = f"An inscribed angle intercepts a near-semicircle arc of ${fmt_degree(arc)}$. {{{{GEOMETRY_FIND_QUERY}}}} the angle."
            return _problem(question=question, steps=steps, answer=fmt_degree(angle), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(angle))

        if problem_type == "same_arc_equal_angles":
            arc = _angle(rng, even_arc=True)
            angle = arc // 2
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, arc, angle)
            steps = (
                *_proof_state(
                    given=f"angles(ABC,ADC) intercept same arc_AC={fmt_degree(arc)}",
                    goal="angle(ADC)",
                    use="same_arc_inscribed_angles",
                    fact="inscribed angles intercepting same arc are equal",
                ),
                step("∠ABC=arc_AC/2", "first_angle"),
                step("∠ADC=arc_AC/2", "second_angle"),
                step(f"∠ADC={fmt_degree(angle)}", "result"),
            )
            question = f"Two inscribed angles intercept the same arc $AC={fmt_degree(arc)}$. If one is known, {{{{GEOMETRY_FIND_QUERY}}}} the other angle."
            return _problem(question=question, steps=steps, answer=fmt_degree(angle), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(angle))

        if problem_type == "arc_from_angle":
            angle = _angle(rng)
            arc = 2 * angle
            if arc >= 360:
                angle = 89
                arc = 178
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, angle, arc)
            steps = (
                *_proof_state(
                    given=f"inscribed_angle(ABC,arc_AC), angle(ABC)={fmt_degree(angle)}",
                    goal="arc_AC",
                    use="inscribed_angle_theorem",
                    fact="angle(ABC)=arc_AC/2",
                ),
                step("∠ABC=⌢AC/2", "inscribed_angle"),
                step(f"{fmt_degree(angle)}=⌢AC/2", "substitute"),
                step(f"⌢AC=2×{fmt_degree(angle)}", "isolate"),
                step(f"⌢AC={fmt_degree(arc)}", "result"),
            )
            question = f"Inscribed ${SCRATCH_ANGLE}ABC={fmt_degree(angle)}$ intercepts arc $AC$. {{{{GEOMETRY_FIND_QUERY}}}} arc $AC$."
            answer = fmt_degree(arc)
            numeric = numeric_angle(arc)
        else:
            arc = _angle(rng, even_arc=True)
            angle = arc // 2
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, arc, angle)
            steps = (
                *_proof_state(
                    given=f"inscribed_angle(ABC,arc_AC), arc_AC={fmt_degree(arc)}",
                    goal="angle(ABC)",
                    use="inscribed_angle_theorem",
                    fact="angle(ABC)=arc_AC/2",
                ),
                step("∠ABC=⌢AC/2", "inscribed_angle"),
                step(f"∠ABC={fmt_degree(arc)}/2", "substitute"),
                step(f"∠ABC={fmt_degree(angle)}", "result"),
            )
            question = f"Inscribed ${SCRATCH_ANGLE}ABC$ intercepts arc $AC={fmt_degree(arc)}$. {{{{GEOMETRY_FIND_QUERY}}}} ${SCRATCH_ANGLE}ABC$."
            answer = fmt_degree(angle)
            numeric = numeric_angle(angle)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("cyclic_quadrilateral_10_2")
class CyclicQuadrilateralGenerator(_CircleBase):
    @property
    def stage(self) -> str:
        return "10.2"

    @property
    def problem_types(self) -> List[str]:
        return [
            "opposite_angle",
            "validate_supplementary",
            "reject_noncyclic_angles",
            "recover_missing_angle",
            "recover_angle_a",
            "validate_pair_bd",
            "reject_pair_bd",
            "converse_cyclic_check",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        a = _angle(rng)
        c = 180 - a
        if problem_type == "recover_angle_a":
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, a, c, 180)
            steps = (
                *_proof_state(
                    given=f"cyclic(ABCD), angle(C)={fmt_degree(c)}",
                    goal="angle(A)",
                    use="cyclic_opposite_angles",
                    fact=f"angle(A)+angle(C)={fmt_degree(180)}",
                ),
                step(f"A+C={fmt_degree(180)}", "cyclic_opposite"),
                step(f"A+{fmt_degree(c)}={fmt_degree(180)}", "substitute"),
                step(f"A={fmt_degree(180)}−{fmt_degree(c)}", "isolate"),
                step(f"A={fmt_degree(a)}", "result"),
            )
            question = f"In cyclic $ABCD$, opposite angle ${SCRATCH_ANGLE}C={fmt_degree(c)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} ${SCRATCH_ANGLE}A$."
            return _problem(question=question, steps=steps, answer=fmt_degree(a), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(a))

        if problem_type == "validate_pair_bd":
            b = _angle(rng)
            d = 180 - b
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, b, d, 180)
            steps = (
                *_proof_state(
                    given=f"cyclic(ABCD), angle(B)={fmt_degree(b)}, angle(D)={fmt_degree(d)}",
                    goal="opposite_pair_check",
                    use="cyclic_quadrilateral_precondition",
                    fact="each opposite pair is supplementary",
                ),
                step(f"B+D={fmt_degree(b)}+{fmt_degree(d)}", "angle_sum"),
                step(f"B+D={fmt_degree(180)}", "supplementary"),
                step("B,D pair valid", "check"),
                step("cyclic pair passes", "result"),
            )
            question = f"Opposite angles $B,D$ in a claimed cyclic quadrilateral are ${fmt_degree(b)}$ and ${fmt_degree(d)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the pair."
            return _problem(question=question, steps=steps, answer="valid opposite pair", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_pair_bd":
            b = _angle(rng)
            d = 180 - b
            bad_d = d + 1 if d < 179 else d - 1
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, b, bad_d, 180)
            steps = (
                *_proof_state(
                    given=f"claim(cyclic), angle(B)={fmt_degree(b)}, angle(D)={fmt_degree(bad_d)}",
                    goal="accept_or_reject",
                    use="cyclic_quadrilateral_precondition",
                    fact=f"opposite angles must sum to {fmt_degree(180)}",
                ),
                step(f"B+D={fmt_degree(b)}+{fmt_degree(bad_d)}", "angle_sum"),
                step(f"B+D≠{fmt_degree(180)}", "precondition_fails"),
                step("opposite pair invalid", "reject"),
                step("reject cyclic claim", "result"),
            )
            question = f"A cyclic claim gives opposite angles $B={fmt_degree(b)}$ and $D={fmt_degree(bad_d)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            return _problem(question=question, steps=steps, answer="reject cyclic claim", stage=self.stage, problem_type=problem_type)

        if problem_type == "converse_cyclic_check":
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, a, c, 180)
            steps = (
                *_proof_state(
                    given=f"opposite_angles(A={fmt_degree(a)}, C={fmt_degree(c)})",
                    goal="cyclic_converse",
                    use="converse_cyclic_quadrilateral",
                    fact="a quadrilateral with supplementary opposite angles is cyclic",
                ),
                step(f"A+C={fmt_degree(a)}+{fmt_degree(c)}", "angle_sum"),
                step(f"A+C={fmt_degree(180)}", "supplementary"),
                step("converse theorem applies", "converse"),
                step("ABCD cyclic", "result"),
            )
            question = f"A quadrilateral has opposite angles ${fmt_degree(a)}$ and ${fmt_degree(c)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the cyclic converse applies."
            return _problem(question=question, steps=steps, answer="cyclic by converse", stage=self.stage, problem_type=problem_type)

        if problem_type == "validate_supplementary":
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, a, c, 180)
            steps = (
                *_proof_state(
                    given=f"opposite_angles(A={fmt_degree(a)}, C={fmt_degree(c)})",
                    goal="cyclic_possible",
                    use="cyclic_quadrilateral_precondition",
                    fact="opposite_angles_supplementary",
                ),
                step(f"A+C={fmt_degree(a)}+{fmt_degree(c)}", "angle_sum"),
                step(f"A+C={fmt_degree(180)}", "supplementary"),
                step("cyclic condition satisfied", "check"),
                step("quadrilateral can be cyclic", "result"),
            )
            question = (
                f"A quadrilateral has opposite angles ${SCRATCH_ANGLE}A={fmt_degree(a)}$ and "
                f"${SCRATCH_ANGLE}C={fmt_degree(c)}$. {{{{GEOMETRY_FIND_QUERY}}}} whether this passes the cyclic angle test."
            )
            return _problem(question=question, steps=steps, answer="cyclic possible", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_noncyclic_angles":
            bad_c = c + 10 if c <= 169 else c - 10
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, a, bad_c, a + bad_c, 180)
            steps = (
                *_proof_state(
                    given=f"claim(cyclic(ABCD)), angle(A)={fmt_degree(a)}, angle(C)={fmt_degree(bad_c)}",
                    goal="accept_or_reject",
                    use="cyclic_quadrilateral_precondition",
                    fact=f"opposite cyclic angles sum to {fmt_degree(180)}",
                ),
                step(f"A+C={fmt_degree(a)}+{fmt_degree(bad_c)}", "angle_sum"),
                step(f"A+C={fmt_degree(a + bad_c)}≠{fmt_degree(180)}", "precondition_fails"),
                step("cyclic claim invalid", "reject"),
                step("reject", "result"),
            )
            question = (
                f"A quadrilateral is claimed cyclic, but opposite angles are ${fmt_degree(a)}$ and "
                f"${fmt_degree(bad_c)}$. {{{{GEOMETRY_FIND_QUERY}}}} whether the claim is valid."
            )
            return _problem(question=question, steps=steps, answer="reject cyclic claim", stage=self.stage, problem_type=problem_type)

        if problem_type == "recover_missing_angle":
            b = _angle(rng)
            d = 180 - b
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, b, d, 180)
            steps = (
                *_proof_state(
                    given=f"cyclic(ABCD), angle(B)={fmt_degree(b)}",
                    goal="angle(D)",
                    use="cyclic_opposite_angles",
                    fact=f"angle(B)+angle(D)={fmt_degree(180)}",
                ),
                step("case opposite pair B,D", "case_split"),
                step(f"B+D={fmt_degree(180)}; {fmt_degree(b)}+D={fmt_degree(180)}", "substitute"),
                step(f"D={fmt_degree(180)}−{fmt_degree(b)}", "isolate"),
                step(f"D={fmt_degree(d)}", "result"),
            )
            question = f"In cyclic $ABCD$, opposite angle ${SCRATCH_ANGLE}B={fmt_degree(b)}$. {{{{GEOMETRY_FIND_QUERY}}}} ${SCRATCH_ANGLE}D$."
            return _problem(question=question, steps=steps, answer=fmt_degree(d), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(d))

        fmt_degree, numeric_angle = _angle_surface(rng, problem_type, a, c, 180)
        steps = (
            *_proof_state(
                given=f"cyclic(ABCD), angle(A)={fmt_degree(a)}",
                goal="angle(C)",
                use="cyclic_opposite_angles",
                fact=f"angle(A)+angle(C)={fmt_degree(180)}",
            ),
            step(f"A+C={fmt_degree(180)}", "cyclic_opposite"),
            step(f"{fmt_degree(a)}+C={fmt_degree(180)}", "substitute"),
            step(f"C={fmt_degree(180)}−{fmt_degree(a)}", "isolate"),
            step(f"C={fmt_degree(c)}", "result"),
        )
        question = f"In cyclic quadrilateral $ABCD$, ${SCRATCH_ANGLE}A={fmt_degree(a)}$. {{{{GEOMETRY_FIND_QUERY}}}} opposite ${SCRATCH_ANGLE}C$."
        return _problem(question=question, steps=steps, answer=fmt_degree(c), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(c))


@GeneratorRegistry.register("tangent_chord_angle_10_3")
class TangentChordAngleGenerator(_CircleBase):
    @property
    def stage(self) -> str:
        return "10.3"

    @property
    def problem_types(self) -> List[str]:
        return [
            "angle_from_arc",
            "arc_from_angle",
            "minor_arc_from_tangent",
            "validate_tangent_chord",
            "reject_wrong_tangent_angle",
            "near_diameter_tangent",
            "opposite_arc_angle",
            "recover_chord_arc_pair",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "minor_arc_from_tangent":
            # Tangent-chord angle must be ACUTE so arc = 2·angle <= 178 is a genuine MINOR
            # arc. An obtuse angle intercepts the MAJOR arc (handled by opposite_arc_angle),
            # so emitting 2·angle > 180 under a "minor arc" question was a wrong label.
            angle = _angle(rng)
            if angle >= 90:
                angle = rng.randint(1, 89)
            arc = 2 * angle
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, angle, arc)
            steps = (
                *_proof_state(
                    given=f"tangent_chord_angle={fmt_degree(angle)}",
                    goal="minor_arc",
                    use="tangent_chord_theorem",
                    fact="tangent-chord angle is half intercepted arc",
                ),
                step("arc=2·angle", "reverse_theorem"),
                step(f"arc=2×{fmt_degree(angle)}", "substitute"),
                step(f"arc={fmt_degree(arc)}", "result"),
            )
            question = f"A tangent-chord angle is ${fmt_degree(angle)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} its intercepted minor arc."
            return _problem(question=question, steps=steps, answer=fmt_degree(arc), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(arc))

        if problem_type == "validate_tangent_chord":
            arc = _angle(rng, even_arc=True)
            angle = arc // 2
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, angle, arc)
            steps = (
                *_proof_state(
                    given=f"tangent_chord_angle={fmt_degree(angle)}, arc={fmt_degree(arc)}",
                    goal="accept_or_reject",
                    use="tangent_chord_precondition",
                    fact="angle must be half intercepted arc",
                ),
                step(f"arc/2={fmt_degree(arc)}/2", "half_arc"),
                step(f"arc/2={fmt_degree(angle)}", "check"),
                step("tangent-chord data valid", "result"),
            )
            question = f"A tangent-chord angle is ${fmt_degree(angle)}$ and its arc is ${fmt_degree(arc)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether this is consistent."
            return _problem(question=question, steps=steps, answer="valid tangent-chord data", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_wrong_tangent_angle":
            arc = _angle(rng, even_arc=True)
            wrong = arc // 2 + 1
            fmt_degree, _numeric_angle = _angle_surface(rng, problem_type, arc, arc // 2, wrong)
            steps = (
                *_proof_state(
                    given=f"claim(tangent_chord), arc={fmt_degree(arc)}, angle={fmt_degree(wrong)}",
                    goal="accept_or_reject",
                    use="tangent_chord_precondition",
                    fact="angle must equal half the intercepted arc",
                ),
                step(f"expected angle={fmt_degree(arc)}/2", "half_arc"),
                step(f"expected angle={fmt_degree(arc // 2)}≠{fmt_degree(wrong)}", "precondition_fails"),
                step("reject tangent-chord claim", "result"),
            )
            question = f"A tangent and chord intercept arc ${fmt_degree(arc)}$, but the angle is claimed to be ${fmt_degree(wrong)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            return _problem(question=question, steps=steps, answer="reject tangent-chord claim", stage=self.stage, problem_type=problem_type)

        if problem_type == "near_diameter_tangent":
            arc = rng.choice([178, 180])
            angle = arc // 2
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, arc, angle)
            # For arc=180 the radian surface renders arc→π and arc/2→"π/2", which
            # collides with the result angle=90→"π/2" (no reducible intermediate).
            # Fall back to degrees so the substitute (180°/2) and result (90°) stay
            # distinct without changing the math.
            if f"angle={fmt_degree(arc)}/2" == f"angle={fmt_degree(angle)}":
                fmt_degree, numeric_angle = DEGREES.fmt, DEGREES.numeric
            steps = (
                *_proof_state(
                    given=f"tangent_chord_arc={fmt_degree(arc)}",
                    goal="tangent_chord_angle",
                    use="tangent_chord_theorem",
                    fact="half-arc rule also covers near-diameter arcs",
                ),
                step("angle=arc/2", "tangent_chord"),
                step(f"angle={fmt_degree(arc)}/2", "substitute"),
                step(f"angle={fmt_degree(angle)}", "result"),
            )
            question = f"A tangent-chord angle intercepts a near-diameter arc of ${fmt_degree(arc)}$. {{{{GEOMETRY_FIND_QUERY}}}} the angle."
            return _problem(question=question, steps=steps, answer=fmt_degree(angle), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(angle))

        if problem_type == "opposite_arc_angle":
            minor = _angle(rng, even_arc=True)
            major = 360 - minor
            angle = major // 2
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, minor, major, angle, 360)
            steps = (
                *_proof_state(
                    given=f"tangent_chord, opposite_arc={fmt_degree(major)}",
                    goal="obtuse_tangent_chord_angle",
                    use="tangent_chord_theorem",
                    fact="angle may intercept the opposite arc",
                ),
                step("angle=opposite_arc/2", "opposite_arc"),
                step(f"angle={fmt_degree(major)}/2", "substitute"),
                step(f"angle={fmt_degree(angle)}", "result"),
            )
            question = f"A tangent-chord angle opens toward the opposite arc of ${fmt_degree(major)}$. {{{{GEOMETRY_FIND_QUERY}}}} the angle."
            return _problem(question=question, steps=steps, answer=fmt_degree(angle), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(angle))

        if problem_type == "recover_chord_arc_pair":
            arc = _angle(rng, even_arc=True)
            angle = arc // 2
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, angle, arc)
            steps = (
                *_proof_state(
                    given=f"tangent_at_A, chord_AB, angle={fmt_degree(angle)}",
                    goal="arc_AB",
                    use="tangent_chord_theorem",
                    fact="intercepted arc is twice tangent-chord angle",
                ),
                step("arc_AB=2·angle", "reverse_theorem"),
                step(f"arc_AB=2×{fmt_degree(angle)}", "substitute"),
                step(f"arc_AB={fmt_degree(arc)}", "result"),
            )
            question = f"At $A$, a tangent makes ${fmt_degree(angle)}$ with chord $AB$. {{{{GEOMETRY_RECOVER_QUERY}}}} arc $AB$."
            return _problem(question=question, steps=steps, answer=fmt_degree(arc), stage=self.stage, problem_type=problem_type, numeric_answer=numeric_angle(arc))

        if problem_type == "arc_from_angle":
            angle = _angle(rng)
            arc = 2 * angle
            if arc >= 360:
                angle = 89
                arc = 178
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, angle, arc)
            steps = (
                *_proof_state(
                    given=f"tangent_chord(tAB,arc_AB), angle(tAB)={fmt_degree(angle)}",
                    goal="arc_AB",
                    use="tangent_chord_theorem",
                    fact="angle(tAB)=arc_AB/2",
                ),
                step("∠tAB=⌢AB/2", "tangent_chord"),
                step(f"{fmt_degree(angle)}=⌢AB/2", "substitute"),
                step(f"⌢AB=2×{fmt_degree(angle)}", "isolate"),
                step(f"⌢AB={fmt_degree(arc)}", "result"),
            )
            question = f"A tangent at $A$ makes angle ${fmt_degree(angle)}$ with chord $AB$. {{{{GEOMETRY_FIND_QUERY}}}} intercepted arc $AB$."
            answer = fmt_degree(arc)
            numeric = numeric_angle(arc)
        else:
            arc = _angle(rng, even_arc=True)
            angle = arc // 2
            fmt_degree, numeric_angle = _angle_surface(rng, problem_type, arc, angle)
            steps = (
                *_proof_state(
                    given=f"tangent_chord(tAB,arc_AB), arc_AB={fmt_degree(arc)}",
                    goal="angle(tAB)",
                    use="tangent_chord_theorem",
                    fact="angle(tAB)=arc_AB/2",
                ),
                step("∠tAB=⌢AB/2", "tangent_chord"),
                step(f"∠tAB={fmt_degree(arc)}/2", "substitute"),
                step(f"∠tAB={fmt_degree(angle)}", "result"),
            )
            question = f"A tangent at $A$ and chord $AB$ intercept arc $AB={fmt_degree(arc)}$. {{{{GEOMETRY_FIND_QUERY}}}} the tangent-chord angle."
            answer = fmt_degree(angle)
            numeric = numeric_angle(angle)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("chord_intersection_power_10_4")
class ChordIntersectionPowerGenerator(_CircleBase):
    @property
    def stage(self) -> str:
        return "10.4"

    @property
    def problem_types(self) -> List[str]:
        return [
            "intersecting_chords",
            "solve_first_segment",
            "validate_chord_product",
            "reject_chord_product",
            "equal_chord_halves",
            "fractional_segment",
            "recover_product",
            "near_boundary_chord",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        a = rng.choice([1, 2, 4, 5, 10, 25, 100])
        b = rng.choice(POS_BORDERS)
        c = rng.choice([1, 2, 4, 5, 10, 25, 100])
        product = a * b
        if product % c:
            c = 1
        x = Fraction(product, c)
        if problem_type == "solve_first_segment":
            steps = (
                *_proof_state(
                    given=f"chords_intersect(AB,CD,P), PB={fmt_int(b)}, PC={fmt_int(c)}, PD={fmt_frac(x)}",
                    goal="PA",
                    use="intersecting_chords_power",
                    fact="PA*PB=PC*PD",
                ),
                step("PA·PB=PC·PD", "intersecting_chords"),
                step(f"y×{fmt_int(b)}={fmt_int(c)}×{fmt_frac(x)}", "substitute"),
                step(f"{fmt_int(b)}y={fmt_int(product)}", "multiply"),
                step(f"y={fmt_int(a)}", "result"),
            )
            question = f"Two chords meet at $P$. If $PB={fmt_int(b)}$, $PC={fmt_int(c)}$, and $PD={fmt_frac(x)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $PA$."
            return _problem(question=question, steps=steps, answer=fmt_int(a), stage=self.stage, problem_type=problem_type, numeric_answer=float(a))

        if problem_type == "validate_chord_product":
            steps = (
                *_proof_state(
                    given=f"PA={fmt_int(a)}, PB={fmt_int(b)}, PC={fmt_int(c)}, PD={fmt_frac(x)}",
                    goal="accept_or_reject",
                    use="intersecting_chords_precondition",
                    fact="products of chord segments must match",
                ),
                step(f"PA·PB={fmt_int(a)}×{fmt_int(b)}", "first_product"),
                step(f"PC·PD={fmt_int(c)}×{fmt_frac(x)}", "second_product"),
                step(f"both products equal {fmt_int(product)}", "check"),
                step("chord data valid", "result"),
            )
            question = f"Intersecting chord segments are ${fmt_int(a)}$, ${fmt_int(b)}$, ${fmt_int(c)}$, and ${fmt_frac(x)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether they fit."
            return _problem(question=question, steps=steps, answer="valid chord products", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_chord_product":
            bad = x + 1
            steps = (
                *_proof_state(
                    given=f"claimed_chords, PA={fmt_int(a)}, PB={fmt_int(b)}, PC={fmt_int(c)}, PD={fmt_frac(bad)}",
                    goal="accept_or_reject",
                    use="intersecting_chords_precondition",
                    fact="PA*PB must equal PC*PD",
                ),
                step(f"PA·PB={fmt_int(product)}", "first_product"),
                step(f"PC·PD={fmt_int(c)}×{fmt_frac(bad)}", "second_product"),
                step("products unequal", "precondition_fails"),
                step("reject chord configuration", "result"),
            )
            question = f"A proposed chord intersection has $PA={fmt_int(a)}$, $PB={fmt_int(b)}$, $PC={fmt_int(c)}$, $PD={fmt_frac(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            return _problem(question=question, steps=steps, answer="reject chord configuration", stage=self.stage, problem_type=problem_type)

        if problem_type == "equal_chord_halves":
            s = rng.choice([1, 10, 100])
            steps = (
                *_proof_state(
                    given=f"chords_intersect, PA=PB=PC={fmt_int(s)}",
                    goal="PD",
                    use="intersecting_chords_power",
                    fact="equal three segments force the fourth equal",
                ),
                step("PA·PB=PC·PD", "intersecting_chords"),
                step(f"{fmt_int(s)}×{fmt_int(s)}={fmt_int(s)}×PD", "substitute"),
                step(f"PD={fmt_int(s)}", "cancel"),
                step("balanced chord halves", "result"),
            )
            question = f"Intersecting chords have three adjacent segments all equal to ${fmt_int(s)}$. {{{{GEOMETRY_FIND_QUERY}}}} the fourth segment."
            return _problem(question=question, steps=steps, answer=fmt_int(s), stage=self.stage, problem_type=problem_type, numeric_answer=float(s))

        if problem_type == "fractional_segment":
            a, b, c = rng.choice([(3, 5, 2), (5, 7, 4), (9, 10, 4)])
            x = Fraction(a * b, c)
            steps = (
                *_proof_state(
                    given=f"chords_intersect, PA={fmt_int(a)}, PB={fmt_int(b)}, PC={fmt_int(c)}",
                    goal="fractional_PD",
                    use="intersecting_chords_power",
                    fact="PA*PB=PC*PD may give a fraction",
                ),
                step("PA·PB=PC·PD", "intersecting_chords"),
                step(f"{fmt_int(a)}×{fmt_int(b)}={fmt_int(c)}×x", "substitute"),
                step(f"{fmt_int(c)}×x={fmt_int(a * b)}", "evaluate"),
                step(f"x={fmt_frac(x)}", "result"),
            )
            question = f"Chords meet with $PA={fmt_int(a)}$, $PB={fmt_int(b)}$, and $PC={fmt_int(c)}$. {{{{GEOMETRY_FIND_QUERY}}}} fractional $PD$."
            return _problem(question=question, steps=steps, answer=fmt_frac(x), stage=self.stage, problem_type=problem_type, numeric_answer=float(x))

        if problem_type == "recover_product":
            steps = (
                *_proof_state(
                    given=f"chords_intersect, PA={fmt_int(a)}, PB={fmt_int(b)}",
                    goal="power_product",
                    use="intersecting_chords_power",
                    fact="each chord product gives the same point power",
                ),
                step("power=PA·PB", "power_product"),
                step(f"power={fmt_int(a)}×{fmt_int(b)}", "substitute"),
                step(f"power={fmt_int(product)}", "multiply"),
                step("PC·PD has same product", "result"),
            )
            question = f"At an interior point $P$, chord segments $PA={fmt_int(a)}$ and $PB={fmt_int(b)}$. {{{{GEOMETRY_FIND_QUERY}}}} the matching product on any other chord."
            return _problem(question=question, steps=steps, answer=fmt_int(product), stage=self.stage, problem_type=problem_type, numeric_answer=float(product))

        if problem_type == "near_boundary_chord":
            a, b, c = 1, rng.choice([99, 100, 1_000]), 1
            x = Fraction(a * b, c)
            steps = (
                *_proof_state(
                    given=f"chords_intersect, PA=1, PB={fmt_int(b)}, PC=1",
                    goal="PD",
                    use="intersecting_chords_power",
                    fact="unit segment boundary keeps the product law",
                ),
                step("PA·PB=PC·PD", "intersecting_chords"),
                step(f"1×{fmt_int(b)}=1×PD", "substitute"),
                step(f"PD={fmt_int(b)}", "cancel_units"),
                step("boundary case valid", "result"),
            )
            question = f"Intersecting chords include unit segments $PA=1$ and $PC=1$, with $PB={fmt_int(b)}$. {{{{GEOMETRY_FIND_QUERY}}}} $PD$."
            return _problem(question=question, steps=steps, answer=fmt_int(b), stage=self.stage, problem_type=problem_type, numeric_answer=float(x))

        steps = (
            *_proof_state(
                given=f"chords_intersect(AB,CD,P), PA={fmt_int(a)}, PB={fmt_int(b)}, PC={fmt_int(c)}",
                goal="PD",
                use="intersecting_chords_power",
                fact="PA*PB=PC*PD",
            ),
            step("PA·PB=PC·PD", "intersecting_chords"),
            step(f"{fmt_int(a)}×{fmt_int(b)}={fmt_int(c)}×x", "substitute"),
            step(f"{fmt_int(product)}={fmt_int(c)}x", "multiply"),
            step(f"x={fmt_frac(x)}", "result"),
        )
        question = f"Chords $AB$ and $CD$ meet at $P$. If $PA={fmt_int(a)}$, $PB={fmt_int(b)}$, and $PC={fmt_int(c)}$, {{{{GEOMETRY_FIND_QUERY}}}} $PD$."
        return _problem(question=question, steps=steps, answer=fmt_frac(x), stage=self.stage, problem_type=problem_type, numeric_answer=float(x))


@GeneratorRegistry.register("secant_tangent_power_10_5")
class SecantTangentPowerGenerator(_CircleBase):
    @property
    def stage(self) -> str:
        return "10.5"

    @property
    def problem_types(self) -> List[str]:
        return [
            "tangent_from_secant",
            "secant_from_tangent",
            "recover_near_segment",
            "validate_secant_tangent",
            "reject_bad_tangent",
            "unit_near_segment",
            "whole_from_fractional_power",
            "compare_two_secants",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        e, whole, tangent = _square_case(rng)
        if problem_type == "recover_near_segment":
            steps = (
                *_proof_state(
                    given=f"tangent_secant(P,T,A,B), PT={fmt_int(tangent)}, PB={fmt_int(whole)}",
                    goal="PA",
                    use="secant_tangent_power",
                    fact="PT^2=PA*PB",
                ),
                step("PT²=PA·PB", "secant_tangent"),
                step(f"{fmt_int(tangent)}²=x×{fmt_int(whole)}", "substitute"),
                step(f"x={fmt_int(tangent * tangent)}÷{fmt_int(whole)}", "isolate"),
                step(f"x={fmt_int(e)}", "result"),
            )
            question = f"From $P$, tangent $PT={fmt_int(tangent)}$ and whole secant $PB={fmt_int(whole)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} near segment $PA$."
            answer = fmt_int(e)
            numeric = float(e)
        elif problem_type == "validate_secant_tangent":
            steps = (
                *_proof_state(
                    given=f"PT={fmt_int(tangent)}, PA={fmt_int(e)}, PB={fmt_int(whole)}",
                    goal="accept_or_reject",
                    use="secant_tangent_precondition",
                    fact="tangent square must equal near*whole secant",
                ),
                step(f"PT²={fmt_int(tangent * tangent)}", "square_tangent"),
                step(f"PA·PB={fmt_int(e)}×{fmt_int(whole)}", "secant_product"),
                step("products equal", "check"),
                step("configuration valid", "result"),
            )
            question = f"Given $PT={fmt_int(tangent)}$, $PA={fmt_int(e)}$, and $PB={fmt_int(whole)}$, {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the tangent-secant data fit."
            answer = "valid tangent-secant data"
            numeric = None
        elif problem_type == "reject_bad_tangent":
            bad = tangent + 1
            steps = (
                *_proof_state(
                    given=f"claimed_tangent_secant, PT={fmt_int(bad)}, PA={fmt_int(e)}, PB={fmt_int(whole)}",
                    goal="accept_or_reject",
                    use="secant_tangent_precondition",
                    fact="PT^2 must equal PA*PB",
                ),
                step(f"claimed PT²={fmt_int(bad * bad)}", "square_tangent"),
                step(f"PA·PB={fmt_int(e * whole)}", "secant_product"),
                step("claimed PT²≠PA·PB", "precondition_fails"),
                step("reject tangent length", "result"),
            )
            question = f"A tangent from $P$ is claimed to be ${fmt_int(bad)}$ while $PA={fmt_int(e)}$ and $PB={fmt_int(whole)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            answer = "reject tangent length"
            numeric = None
        elif problem_type == "unit_near_segment":
            e, whole, tangent = 1, 100, 10
            steps = (
                *_proof_state(
                    given="tangent_secant, PA=1, PB=100",
                    goal="PT",
                    use="secant_tangent_power",
                    fact="unit near segment gives PT^2=whole secant",
                ),
                step("PT²=PA·PB", "secant_tangent"),
                step("PT²=1×100", "substitute"),
                step("PT²=100", "multiply"),
                step("PT=10", "result"),
            )
            question = "A tangent-secant setup has near segment $PA=1$ and whole secant $PB=100$. {{GEOMETRY_FIND_QUERY}} $PT$."
            answer = "10"
            numeric = 10.0
        elif problem_type == "whole_from_fractional_power":
            e, tangent = 4, 10
            whole = Fraction(tangent * tangent, e)
            steps = (
                *_proof_state(
                    given=f"tangent_secant, PT={fmt_int(tangent)}, PA={fmt_int(e)}",
                    goal="PB",
                    use="secant_tangent_power",
                    fact="whole secant may be recovered by division",
                ),
                step("PT²=PA·PB", "secant_tangent"),
                step(f"{fmt_int(tangent * tangent)}={fmt_int(e)}×PB", "substitute"),
                step(f"PB={fmt_int(tangent * tangent)}/{fmt_int(e)}", "divide"),
                step(f"PB={fmt_frac(whole)}", "result"),
            )
            question = f"Tangent $PT={fmt_int(tangent)}$ and near secant $PA={fmt_int(e)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} whole secant $PB$."
            answer = fmt_frac(whole)
            numeric = float(whole)
        elif problem_type == "compare_two_secants":
            steps = (
                *_proof_state(
                    given=f"two_secants_from_P, first_product={fmt_int(e)}*{fmt_int(whole)}",
                    goal="second_secant_product",
                    use="power_of_point_secants",
                    fact="two secants from same point have equal near*whole products",
                ),
                step("PA·PB=PC·PD", "two_secants"),
                step(f"PC·PD={fmt_int(e)}×{fmt_int(whole)}", "substitute"),
                step(f"PC·PD={fmt_int(e * whole)}", "multiply"),
                step("equal power product", "result"),
            )
            question = f"Two secants leave point $P$. One has near-whole product ${fmt_int(e)}\\cdot{fmt_int(whole)}$. {{{{GEOMETRY_FIND_QUERY}}}} the other product."
            answer = fmt_int(e * whole)
            numeric = float(e * whole)
        elif problem_type == "secant_from_tangent":
            steps = (
                *_proof_state(
                    given=f"tangent_secant(P,T,A,B), PT={fmt_int(tangent)}, PA={fmt_int(e)}",
                    goal="PB",
                    use="secant_tangent_power",
                    fact="PT^2=PA*PB",
                ),
                step("PT²=PA·PB", "secant_tangent"),
                step(f"{fmt_int(tangent)}²={fmt_int(e)}×PB", "substitute"),
                step(f"{fmt_int(tangent * tangent)}={fmt_int(e)}PB", "square"),
                step(f"PB={fmt_int(whole)}", "result"),
            )
            question = f"From $P$, tangent $PT={fmt_int(tangent)}$ and secant near segment $PA={fmt_int(e)}$. {{{{GEOMETRY_FIND_QUERY}}}} whole secant $PB$."
            answer = fmt_int(whole)
            numeric = float(whole)
        else:
            steps = (
                *_proof_state(
                    given=f"tangent_secant(P,T,A,B), PA={fmt_int(e)}, PB={fmt_int(whole)}",
                    goal="PT",
                    use="secant_tangent_power",
                    fact="PT^2=PA*PB",
                ),
                step("PT²=PA·PB", "secant_tangent"),
                step(f"PT²={fmt_int(e)}×{fmt_int(whole)}", "substitute"),
                step(f"PT²={fmt_int(e * whole)}", "multiply"),
                step(f"PT={fmt_int(tangent)}", "result"),
            )
            question = f"From $P$, secant has $PA={fmt_int(e)}$ and whole $PB={fmt_int(whole)}$. {{{{GEOMETRY_FIND_QUERY}}}} tangent $PT$."
            answer = fmt_int(tangent)
            numeric = float(tangent)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("tangent_lengths_equal_10_6")
class TangentLengthsEqualGenerator(_CircleBase):
    @property
    def stage(self) -> str:
        return "10.6"

    @property
    def problem_types(self) -> List[str]:
        return [
            "equal_tangents",
            "recover_base",
            "construct_radius_check",
            "reject_secant_pair",
            "recover_tangent_from_perimeter",
            "validate_equal_tangents",
            "reject_different_points",
            "equal_tangent_boundary",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        t = rng.choice(POS_BORDERS + [rng.randint(3, 80) for _ in range(5)])
        base = rng.choice(POS_BORDERS)
        perimeter = 2 * t + base
        if problem_type == "recover_tangent_from_perimeter":
            steps = (
                *_proof_state(
                    given=f"tangents_from_point(P,A,B), AB={fmt_int(base)}, perimeter={fmt_int(perimeter)}",
                    goal="PA",
                    use="equal_tangents_theorem",
                    fact="PA=PB",
                ),
                step("PA=PB=x", "equal_tangents"),
                step(f"2x+{fmt_int(base)}={fmt_int(perimeter)}", "perimeter"),
                step(f"2x={fmt_int(perimeter - base)}", "isolate"),
                step(f"x={fmt_int(t)}", "result"),
            )
            question = f"Triangle $PAB$ is formed by two tangents from $P$ with base $AB={fmt_int(base)}$ and perimeter ${fmt_int(perimeter)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $PA$."
            return _problem(question=question, steps=steps, answer=fmt_int(t), stage=self.stage, problem_type=problem_type, numeric_answer=float(t))

        if problem_type == "validate_equal_tangents":
            steps = (
                *_proof_state(
                    given=f"tangents_from_point(P,A,B), PA={fmt_int(t)}, PB={fmt_int(t)}",
                    goal="accept_or_reject",
                    use="equal_tangents_precondition",
                    fact="two tangents from the same external point have equal lengths",
                ),
                step("PA and PB share external point P", "precondition"),
                step(f"PA=PB={fmt_int(t)}", "equality_check"),
                step("equal tangent data valid", "check"),
                step("accept tangent pair", "result"),
            )
            question = f"Segments $PA$ and $PB$ are tangents from the same point and both measure ${fmt_int(t)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the data."
            return _problem(question=question, steps=steps, answer="valid tangent pair", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_different_points":
            other = t + 1
            steps = (
                *_proof_state(
                    given=f"tangent(PA), tangent(QB), PA={fmt_int(t)}, QB={fmt_int(other)}",
                    goal="equal_tangent_applicable",
                    use="equal_tangents_precondition",
                    fact="segments must be tangents from the same external point",
                ),
                step("PA and QB start at different points", "precondition"),
                step("equal-tangents theorem forbidden", "reject"),
                step(f"{fmt_int(t)} need not equal {fmt_int(other)}", "check"),
                step("reject equality claim", "result"),
            )
            question = f"$PA$ and $QB$ are tangents from different external points, with lengths ${fmt_int(t)}$ and ${fmt_int(other)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} equality."
            return _problem(question=question, steps=steps, answer="reject equality claim", stage=self.stage, problem_type=problem_type)

        if problem_type == "equal_tangent_boundary":
            t = rng.choice([1, 100, 1_000])
            steps = (
                *_proof_state(
                    given=f"tangents_from_point(P,A,B), PA={fmt_int(t)}",
                    goal="PB",
                    use="equal_tangents_theorem",
                    fact="boundary magnitudes still satisfy PA=PB",
                ),
                step("PA=PB", "equal_tangents"),
                step(f"PA={fmt_int(t)}", "substitute"),
                step(f"PB={fmt_int(t)}", "result"),
                step("boundary case checked", "check"),
            )
            question = f"Two tangents from $P$ include $PA={fmt_int(t)}$. {{{{GEOMETRY_FIND_QUERY}}}} the matching tangent length $PB$."
            return _problem(question=question, steps=steps, answer=fmt_int(t), stage=self.stage, problem_type=problem_type, numeric_answer=float(t))

        if problem_type == "recover_base":
            steps = (
                *_proof_state(
                    given=f"tangents_from_point(P,A,B), PA={fmt_int(t)}, perimeter={fmt_int(perimeter)}",
                    goal="AB",
                    use="equal_tangents_theorem",
                    fact="PA=PB",
                ),
                step("PA=PB", "equal_tangents"),
                step(f"AB=perimeter−PA−PB", "subtract_tangents"),
                step(f"AB={fmt_int(perimeter)}−{fmt_int(t)}−{fmt_int(t)}", "substitute"),
                step(f"AB={fmt_int(base)}", "result"),
            )
            question = (
                f"From $P$, two tangents touch at $A,B$ and $PA={fmt_int(t)}$. "
                f"If triangle perimeter $PAB$ is ${fmt_int(perimeter)}$, {{{{GEOMETRY_FIND_QUERY}}}} $AB$."
            )
            return _problem(question=question, steps=steps, answer=fmt_int(base), stage=self.stage, problem_type=problem_type, numeric_answer=float(base))

        if problem_type == "construct_radius_check":
            steps = (
                *_proof_state(
                    given=f"tangent(PA), tangent(PB), PA={fmt_int(t)}",
                    goal="PB",
                    use="radius_to_tangent_congruence",
                    fact="OA⊥PA and OB⊥PB create right triangles",
                ),
                step("construct OA and OB", "construct_radii"),
                step("OA=OB and OP common", "right_triangle_equality"),
                step("△OPA≅△OPB", "congruence"),
                step(f"PB=PA={fmt_int(t)}", "result"),
            )
            question = (
                f"Tangents $PA$ and $PB$ touch the same circle. After drawing radii $OA,OB$, "
                f"$PA={fmt_int(t)}$. {{{{GEOMETRY_FIND_QUERY}}}} $PB$."
            )
            return _problem(question=question, steps=steps, answer=fmt_int(t), stage=self.stage, problem_type=problem_type, numeric_answer=float(t))

        if problem_type == "reject_secant_pair":
            secant = t + base
            steps = (
                *_proof_state(
                    given=f"one_tangent(PA), one_secant(PB), PA={fmt_int(t)}, PB={fmt_int(secant)}",
                    goal="equal_tangent_applicable",
                    use="equal_tangents_precondition",
                    fact="both segments must be tangents from the same point",
                ),
                step("PB is secant, not tangent", "precondition"),
                step("equal_tangents theorem forbidden", "reject"),
                step(f"PA={fmt_int(t)} does not force PB={fmt_int(t)}", "check"),
                step("reject equality claim", "result"),
            )
            question = (
                f"From $P$, $PA$ is tangent but $PB$ is a secant of length ${fmt_int(secant)}$. "
                f"With $PA={fmt_int(t)}$, {{{{GEOMETRY_FIND_QUERY}}}} whether $PA=PB$ follows."
            )
            return _problem(question=question, steps=steps, answer="reject equality claim", stage=self.stage, problem_type=problem_type)

        steps = (
            *_proof_state(
                given=f"tangents_from_point(P,A,B), PA={fmt_int(t)}, AB={fmt_int(base)}",
                goal="PA+PB+AB",
                use="equal_tangents_theorem",
                fact="PA=PB",
            ),
            step("PA=PB", "equal_tangents"),
            step(f"PA=PB={fmt_int(t)}", "substitute"),
            step(f"PA+PB+AB={fmt_int(t)}+{fmt_int(t)}+{fmt_int(base)}", "perimeter"),
            step(f"PA+PB+AB={fmt_int(perimeter)}", "result"),
        )
        question = f"Tangents from $P$ touch a circle at $A,B$. If $PA={fmt_int(t)}$ and $AB={fmt_int(base)}$, {{{{GEOMETRY_FIND_QUERY}}}} $PA+PB+AB$."
        return _problem(question=question, steps=steps, answer=fmt_int(perimeter), stage=self.stage, problem_type=problem_type, numeric_answer=float(perimeter))


@GeneratorRegistry.register("radical_axis_power_10_7")
class RadicalAxisPowerGenerator(_CircleBase):
    @property
    def stage(self) -> str:
        return "10.7"

    @property
    def problem_types(self) -> List[str]:
        return [
            "equal_powers",
            "recover_first_factor",
            "validate_equal_powers",
            "reject_equal_power_claim",
            "construct_radical_axis",
            "fractional_power_segment",
            "unit_power_boundary",
            "same_point_two_secants",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        a = rng.choice([1, 2, 4, 5, 10, 25, 100])
        b = rng.choice(POS_BORDERS)
        product = a * b
        c = rng.choice([1, 2, 4, 5, 10, 25, 100])
        if product % c:
            c = 1
        x = Fraction(product, c)
        if problem_type == "recover_first_factor":
            steps = (
                *_proof_state(
                    given=f"equal_powers, power_1=y*{fmt_int(b)}, power_2={fmt_int(c)}*{fmt_frac(x)}",
                    goal="y",
                    use="radical_axis_equal_power",
                    fact="power_1(P)=power_2(P)",
                ),
                step("y·b=c·x", "equal_power"),
                step(f"y×{fmt_int(b)}={fmt_int(c)}×{fmt_frac(x)}", "substitute"),
                step(f"{fmt_int(b)}y={fmt_int(product)}", "multiply"),
                step(f"y={fmt_int(a)}", "result"),
            )
            question = f"Point $P$ lies on a radical axis: $y\\cdot{fmt_int(b)}={fmt_int(c)}\\cdot{fmt_frac(x)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $y$."
            return _problem(question=question, steps=steps, answer=fmt_int(a), stage=self.stage, problem_type=problem_type, numeric_answer=float(a))

        if problem_type == "validate_equal_powers":
            steps = (
                *_proof_state(
                    given=f"power_1={fmt_int(a)}*{fmt_int(b)}, power_2={fmt_int(c)}*{fmt_frac(x)}",
                    goal="radical_axis_membership",
                    use="radical_axis_equal_power",
                    fact="equal powers characterize the radical axis",
                ),
                step(f"power_1={fmt_int(a)}×{fmt_int(b)}", "first_power"),
                step(f"power_2={fmt_int(c)}×{fmt_frac(x)}", "second_power"),
                step(f"both powers equal {fmt_int(product)}", "check"),
                step("P lies on radical axis", "result"),
            )
            question = f"Two circle powers at $P$ are ${fmt_int(a)}\\cdot{fmt_int(b)}$ and ${fmt_int(c)}\\cdot{fmt_frac(x)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether $P$ lies on the radical axis."
            return _problem(question=question, steps=steps, answer="on radical axis", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_equal_power_claim":
            bad = x + 1
            steps = (
                *_proof_state(
                    given=f"claim(radical_axis), power_1={fmt_int(product)}, power_2={fmt_int(c)}*{fmt_frac(bad)}",
                    goal="accept_or_reject",
                    use="radical_axis_precondition",
                    fact="powers must be equal",
                ),
                step(f"power_1={fmt_int(product)}", "first_power"),
                step(f"power_2={fmt_int(c)}×{fmt_frac(bad)}", "second_power"),
                step("powers unequal", "precondition_fails"),
                step("reject radical-axis claim", "result"),
            )
            question = f"A point is claimed on a radical axis, but its powers are ${fmt_int(product)}$ and ${fmt_int(c)}\\cdot{fmt_frac(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            return _problem(question=question, steps=steps, answer="reject radical-axis claim", stage=self.stage, problem_type=problem_type)

        if problem_type == "construct_radical_axis":
            steps = (
                *_proof_state(
                    given=f"two_circles, points_P_Q_with_equal_power={fmt_int(product)}",
                    goal="radical_axis_line",
                    use="radical_axis_construction",
                    fact="two equal-power points determine the radical axis",
                ),
                step("power(P,c1)=power(P,c2)", "point_P_check"),
                step("power(Q,c1)=power(Q,c2)", "point_Q_check"),
                step("construct line PQ", "construct"),
                step("line PQ is radical axis", "result"),
            )
            question = f"Two points $P,Q$ have equal powers to two circles. {{{{GEOMETRY_DETERMINE_QUERY}}}} the radical axis construction."
            return _problem(question=question, steps=steps, answer="line PQ", stage=self.stage, problem_type=problem_type)

        if problem_type == "fractional_power_segment":
            a, b, c = 3, 5, 2
            product = a * b
            x = Fraction(product, c)
            steps = (
                *_proof_state(
                    given=f"equal_powers, power_1={fmt_int(a)}*{fmt_int(b)}, power_2={fmt_int(c)}*x",
                    goal="fractional_x",
                    use="radical_axis_equal_power",
                    fact="equal powers may force a fractional segment",
                ),
                step("power_1=power_2", "equal_power"),
                step(f"{fmt_int(a)}×{fmt_int(b)}={fmt_int(c)}×x", "substitute"),
                step(f"{fmt_int(c)}×x={fmt_int(product)}", "evaluate"),
                step(f"x={fmt_frac(x)}", "result"),
            )
            question = f"Equal powers give ${fmt_int(a)}\\cdot{fmt_int(b)}={fmt_int(c)}x$. {{{{GEOMETRY_FIND_QUERY}}}} fractional $x$."
            return _problem(question=question, steps=steps, answer=fmt_frac(x), stage=self.stage, problem_type=problem_type, numeric_answer=float(x))

        if problem_type == "unit_power_boundary":
            b = rng.choice([99, 100, 1_000])
            steps = (
                *_proof_state(
                    given=f"equal_powers, power_1=1*{fmt_int(b)}, power_2=1*x",
                    goal="x",
                    use="radical_axis_equal_power",
                    fact="unit factors preserve the power value",
                ),
                step("1·b=1·x", "equal_power"),
                step(f"1×{fmt_int(b)}=1×x", "substitute"),
                step(f"x={fmt_int(b)}", "cancel_units"),
                step("boundary equality valid", "result"),
            )
            question = f"Equal powers have unit factors: $1\\cdot{fmt_int(b)}=1\\cdot x$. {{{{GEOMETRY_FIND_QUERY}}}} $x$."
            return _problem(question=question, steps=steps, answer=fmt_int(b), stage=self.stage, problem_type=problem_type, numeric_answer=float(b))

        if problem_type == "same_point_two_secants":
            steps = (
                *_proof_state(
                    given=f"point_P, secant_products({fmt_int(a)}*{fmt_int(b)}, {fmt_int(c)}*x)",
                    goal="x",
                    use="power_of_point_equal_secants",
                    fact="secant products from same point equal the same power",
                ),
                step("PA·PB=PC·PD", "same_point_power"),
                step(f"{fmt_int(a)}×{fmt_int(b)}={fmt_int(c)}×x", "substitute"),
                step(f"{fmt_int(product)}={fmt_int(c)}x", "multiply"),
                step(f"x={fmt_frac(x)}", "result"),
            )
            question = f"From the same point $P$, two secants have products ${fmt_int(a)}\\cdot{fmt_int(b)}$ and ${fmt_int(c)}x$. {{{{GEOMETRY_FIND_QUERY}}}} $x$."
            return _problem(question=question, steps=steps, answer=fmt_frac(x), stage=self.stage, problem_type=problem_type, numeric_answer=float(x))

        steps = (
            *_proof_state(
                given=f"equal_powers(P,circle_1,circle_2), power_1={fmt_int(a)}*{fmt_int(b)}, power_2={fmt_int(c)}*x",
                goal="x",
                use="radical_axis_equal_power",
                fact="power_1(P)=power_2(P)",
            ),
            step("Π₁(P)=Π₂(P)", "equal_power"),
            step(f"{fmt_int(a)}×{fmt_int(b)}={fmt_int(c)}×x", "substitute"),
            step(f"{fmt_int(product)}={fmt_int(c)}x", "multiply"),
            step(f"x={fmt_frac(x)}", "result"),
        )
        question = f"Point $P$ has equal powers to two circles. If one power is ${fmt_int(a)}\\cdot{fmt_int(b)}$ and the other is ${fmt_int(c)}x$, {{{{GEOMETRY_FIND_QUERY}}}} $x$."
        return _problem(question=question, steps=steps, answer=fmt_frac(x), stage=self.stage, problem_type=problem_type, numeric_answer=float(x))
