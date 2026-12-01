"""Stage 11 geometry synthesis and coordinate-vector bridge generators."""

from __future__ import annotations

import random
from fractions import Fraction
from typing import List, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.geometry.strategy_common import (
    BORDERS,
    canonical_dsl as dsl,
    canonical_step as step,
    fmt_frac,
    fmt_int,
    fmt_point,
    signed,
    spin_question,
)
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "CevaRatioGenerator",
    "MenelausRatioGenerator",
    "CentroidMedianRatioGenerator",
    "CoordinateLineIntersectionGenerator",
    "AffineSectionRatioGenerator",
    "ReflectionRotationGenerator",
    "ShoelaceAreaGenerator",
    "PtolemyCyclicGenerator",
    "StewartMedianGenerator",
    "MassPointsGenerator",
    "HomothetyScaleGenerator",
    "InversionPowerGenerator",
    "AngleBisectorRatioGenerator",
    "AuxiliaryConstructionDiscoveryGenerator",
    "ComplexRadianRotationBridgeGenerator",
]

GEOMETRY_QUERY_SPIN_SLOTS = {
    "GEOMETRY_FIND_QUERY": "GEOMETRY_FIND_QUERY",
    "GEOMETRY_DETERMINE_QUERY": "GEOMETRY_DETERMINE_QUERY",
    "GEOMETRY_RECOVER_QUERY": "GEOMETRY_RECOVER_QUERY",
}


def _problem(
    *,
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    stage: str,
    problem_type: str,
    numeric_answer: float | None = None,
) -> Problem:
    return Problem(
        question_template=question,
        steps=steps,
        answer=answer,
        stage=stage,
        domain=Domain.GEOMETRY,
        problem_type=problem_type,
        difficulty=1.0,
        spin_slots={
            slot: bank
            for slot, bank in GEOMETRY_QUERY_SPIN_SLOTS.items()
            if f"{{{{{slot}}}}}" in question
        },
        numeric_answer=numeric_answer,
        symbolic_answer=answer,
    )


def _ratio(rng: random.Random) -> Fraction:
    return rng.choice([Fraction(1), Fraction(2), Fraction(1, 2), Fraction(3, 2), Fraction(2, 3), Fraction(99, 100), Fraction(100, 99)])


def _coord(rng: random.Random) -> int:
    return rng.choice(BORDERS + [rng.randint(-60, 60) for _ in range(6)])


def _fmt_pi_multiple(value: Fraction | int) -> str:
    value = Fraction(value)
    if value == 0:
        return "0"
    if value == 1:
        return "π"
    if value == -1:
        return "−π"
    if value.denominator == 1:
        return f"{fmt_int(value.numerator)}π"
    if value.numerator == 1:
        return f"π/{fmt_int(value.denominator)}"
    if value.numerator == -1:
        return f"−π/{fmt_int(value.denominator)}"
    return f"{fmt_int(value.numerator)}π/{fmt_int(value.denominator)}"


def _fmt_complex(real: int, imag: int) -> str:
    if imag == 0:
        return fmt_int(real)
    if real == 0:
        if imag == 1:
            return "i"
        if imag == -1:
            return "−i"
        return f"{fmt_int(imag)}i"
    sign = "+" if imag > 0 else "−"
    magnitude = abs(imag)
    imag_part = "i" if magnitude == 1 else f"{fmt_int(magnitude)}i"
    return f"{fmt_int(real)}{sign}{imag_part}"


class _SynthesisBase(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("ceva_ratio_11_1")
class CevaRatioGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.1"

    @property
    def problem_types(self) -> List[str]:
        return [
            "ceva_missing_ratio",
            "ceva_check_valid",
            "ceva_reject_product",
            "ceva_area_chain",
            "ceva_recover_first_ratio",
            "ceva_directed_extension_branch",
            "ceva_unit_ratio_boundary",
            "ceva_reject_sideline_precondition",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        r1 = _ratio(rng)
        r2 = _ratio(rng)
        x = Fraction(1, 1) / (r1 * r2)
        if problem_type == "ceva_recover_first_ratio":
            steps = (
                dsl("given: concurrent(AD,BE,CF)", "given"),
                dsl("goal: BD/DC", "goal"),
                dsl("use: ceva_rearranged", "use_theorem"),
                step("(BD/DC)(CE/EA)(AF/FB)=1", "ceva"),
                step(f"y·{fmt_frac(r2)}·{fmt_frac(x)}=1", "substitute"),
                step(f"y={fmt_frac(r1)}", "solve"),
                step(f"BD/DC={fmt_frac(r1)}", "result"),
            )
            question = spin_question(
                rng,
                f"In triangle $ABC$, cevians are concurrent with $CE/EA={fmt_frac(r2)}$ and $AF/FB={fmt_frac(x)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $BD/DC$.",
                f"{{{{IN_TRIANGLE_ABC}}}} three concurrent cevians give $CE/EA={fmt_frac(r2)}$ and $AF/FB={fmt_frac(x)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the remaining ratio $BD/DC$.",
                f"Concurrent cevians of triangle $ABC$ satisfy $CE/EA={fmt_frac(r2)}$ and $AF/FB={fmt_frac(x)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $BD/DC$.",
            )
            return _problem(question=question, steps=steps, answer=fmt_frac(r1), stage=self.stage, problem_type=problem_type, numeric_answer=float(r1))

        if problem_type == "ceva_directed_extension_branch":
            steps = (
                dsl("given: directed cevian ratios with one extension", "given"),
                dsl("goal: AF/FB magnitude", "goal"),
                dsl("use: directed_ceva_case", "use_theorem"),
                step("case: one ratio is directed on a sideline extension", "case_split"),
                step("(BD/DC)(CE/EA)(AF/FB)=1 in magnitudes", "directed_ratio"),
                step(f"({fmt_frac(r1)})({fmt_frac(r2)})x=1", "substitute"),
                step(f"x={fmt_frac(x)}", "result"),
            )
            question = spin_question(
                rng,
                f"A directed Ceva setup has one cevian meeting a side extension, with $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$. {{{{GEOMETRY_FIND_QUERY}}}} $AF/FB$.",
                f"In a directed Ceva configuration where one cevian meets a sideline extension, $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$. {{{{GEOMETRY_FIND_QUERY}}}} the magnitude of $AF/FB$.",
                f"One cevian of a concurrent triple meets an extension of its sideline; $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$. {{{{GEOMETRY_FIND_QUERY}}}} $AF/FB$.",
            )
            return _problem(question=question, steps=steps, answer=fmt_frac(x), stage=self.stage, problem_type=problem_type, numeric_answer=float(x))

        if problem_type == "ceva_unit_ratio_boundary":
            steps = (
                dsl("given: concurrent medians as cevians", "given"),
                dsl("goal: boundary ratio", "goal"),
                dsl("use: ceva_boundary_case", "use_theorem"),
                step("BD/DC=1 and CE/EA=1", "unit_ratios"),
                step("1·1·AF/FB=1", "ceva"),
                step("AF/FB=1", "solve"),
                step("all three cevians are medians", "result"),
            )
            question = spin_question(
                rng,
                "Three concurrent cevians in triangle $ABC$ have $BD=DC$ and $CE=EA$. {{GEOMETRY_RECOVER_QUERY}} $AF/FB$.",
                "{{IN_TRIANGLE_ABC}} concurrent cevians satisfy $BD=DC$ and $CE=EA$. {{GEOMETRY_RECOVER_QUERY}} $AF/FB$.",
                "In triangle $ABC$, two of three concurrent cevians are medians, so $BD=DC$ and $CE=EA$. {{GEOMETRY_RECOVER_QUERY}} $AF/FB$.",
            )
            return _problem(question=question, steps=steps, answer="1", stage=self.stage, problem_type=problem_type, numeric_answer=1.0)

        if problem_type == "ceva_reject_sideline_precondition":
            steps = (
                dsl("given: claimed concurrent cevians", "given"),
                dsl("goal: validate_ceva_precondition", "goal"),
                dsl("use: ceva_precondition", "use_theorem"),
                step("point D is not on sideline BC", "sideline_check"),
                step("BD/DC is undefined for Ceva", "precondition_fails"),
                step("Ceva product test forbidden", "reject"),
                step("reject Ceva setup", "result"),
            )
            question = spin_question(
                rng,
                "A claimed Ceva setup uses a point $D$ not on sideline $BC$. {{GEOMETRY_DETERMINE_QUERY}} whether the product test may be applied.",
                "In a claimed Ceva configuration, point $D$ does not lie on sideline $BC$. {{GEOMETRY_DETERMINE_QUERY}} whether the ratio product test is permitted.",
                "A Ceva product test is proposed even though $D$ is off sideline $BC$. {{GEOMETRY_DETERMINE_QUERY}} whether the precondition holds.",
            )
            return _problem(question=question, steps=steps, answer="reject Ceva setup", stage=self.stage, problem_type=problem_type)

        if problem_type == "ceva_check_valid":
            steps = (
                dsl("given: three cevians with side ratios", "given"),
                dsl("goal: concurrence_check", "goal"),
                dsl("use: ceva_precondition", "use_theorem"),
                step(f"product=({fmt_frac(r1)})({fmt_frac(r2)})({fmt_frac(x)})", "multiply_ratios"),
                step("product=1", "ceva_condition"),
                step("concurrent branch valid", "check"),
                step("accept concurrence", "result"),
            )
            question = spin_question(
                rng,
                f"Cevians in triangle $ABC$ cut side ratios $BD/DC={fmt_frac(r1)}$, $CE/EA={fmt_frac(r2)}$, and $AF/FB={fmt_frac(x)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether Ceva's condition is met.",
                f"{{{{IN_TRIANGLE_ABC}}}} the cevian side ratios are $BD/DC={fmt_frac(r1)}$, $CE/EA={fmt_frac(r2)}$, and $AF/FB={fmt_frac(x)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the three cevians concur.",
                f"Three cevians of triangle $ABC$ give $BD/DC={fmt_frac(r1)}$, $CE/EA={fmt_frac(r2)}$, $AF/FB={fmt_frac(x)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether Ceva's product condition holds.",
            )
            return _problem(question=question, steps=steps, answer="concurrent", stage=self.stage, problem_type=problem_type)

        if problem_type == "ceva_reject_product":
            bad = x + 1
            steps = (
                dsl("given: claimed concurrent cevians", "given"),
                dsl("goal: accept_or_reject", "goal"),
                dsl("use: ceva_precondition", "use_theorem"),
                step(f"product=({fmt_frac(r1)})({fmt_frac(r2)})({fmt_frac(bad)})", "multiply_ratios"),
                step(f"product={fmt_frac(r1 * r2 * bad)}≠1", "precondition_fails"),
                step("concurrence claim invalid", "reject"),
                step("reject", "result"),
            )
            question = spin_question(
                rng,
                f"Three cevians are claimed concurrent with ratios $BD/DC={fmt_frac(r1)}$, $CE/EA={fmt_frac(r2)}$, $AF/FB={fmt_frac(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim.",
                f"{{{{IN_TRIANGLE_ABC}}}} a concurrence claim uses $BD/DC={fmt_frac(r1)}$, $CE/EA={fmt_frac(r2)}$, $AF/FB={fmt_frac(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether it holds.",
                f"A triple of cevians with $BD/DC={fmt_frac(r1)}$, $CE/EA={fmt_frac(r2)}$, $AF/FB={fmt_frac(bad)}$ is asserted concurrent. {{{{GEOMETRY_DETERMINE_QUERY}}}} the assertion.",
            )
            return _problem(question=question, steps=steps, answer="reject concurrence", stage=self.stage, problem_type=problem_type)

        if problem_type == "ceva_area_chain":
            steps = (
                dsl("given: concurrent cevians and area ratios", "given"),
                dsl("goal: AF/FB", "goal"),
                dsl("use: area_form_ceva", "use_theorem"),
                step("BD/DC=[ABD]/[ACD]", "common_height"),
                step("CE/EA=[BCE]/[BAE]", "common_height"),
                step(f"({fmt_frac(r1)})({fmt_frac(r2)})x=1", "area_chain"),
                step(f"x={fmt_frac(x)}", "result"),
            )
            question = spin_question(
                rng,
                f"Using area ratios from concurrent cevians, $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $AF/FB$.",
                f"Area ratios along concurrent cevians of triangle $ABC$ give $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $AF/FB$.",
                f"From the area form of Ceva with $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $AF/FB$.",
            )
            return _problem(question=question, steps=steps, answer=fmt_frac(x), stage=self.stage, problem_type=problem_type, numeric_answer=float(x))

        steps = (
            dsl("given: concurrent(AD,BE,CF)", "given"),
            dsl("goal: AF/FB", "goal"),
            dsl("use: ceva(ABC)", "use_theorem"),
            step("(BD/DC)(CE/EA)(AF/FB)=1", "ceva"),
            step(f"({fmt_frac(r1)})({fmt_frac(r2)})x=1", "substitute"),
            step(f"{fmt_frac(r1 * r2)}x=1", "multiply"),
            step(f"x={fmt_frac(x)}", "result"),
        )
        question = spin_question(
            rng,
            f"In triangle $ABC$, cevians are concurrent. If $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $AF/FB$.",
            f"{{{{IN_TRIANGLE_ABC}}}} three cevians concur. {{{{GIVEN_IF}}}} $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $AF/FB$.",
            f"The cevians $AD,BE,CF$ of triangle $ABC$ are concurrent with $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $AF/FB$.",
        )
        return _problem(question=question, steps=steps, answer=fmt_frac(x), stage=self.stage, problem_type=problem_type, numeric_answer=float(x))


@GeneratorRegistry.register("menelaus_ratio_11_2")
class MenelausRatioGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.2"

    @property
    def problem_types(self) -> List[str]:
        return [
            "menelaus_missing_ratio",
            "menelaus_check_valid",
            "menelaus_reject_product",
            "extension_branch",
            "menelaus_recover_first_ratio",
            "menelaus_directed_sign_branch",
            "menelaus_unit_boundary",
            "menelaus_reject_noncollinear_precondition",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        r1 = _ratio(rng)
        r2 = _ratio(rng)
        x = Fraction(1, 1) / (r1 * r2)
        if problem_type == "menelaus_recover_first_ratio":
            steps = (
                dsl("given: collinear(D,E,F)", "given"),
                dsl("goal: BD/DC", "goal"),
                dsl("use: menelaus_rearranged", "use_theorem"),
                step("(BD/DC)(CE/EA)(AF/FB)=1", "menelaus_magnitude"),
                step(f"y·{fmt_frac(r2)}·{fmt_frac(x)}=1", "substitute"),
                step(f"y={fmt_frac(r1)}", "solve"),
                step(f"BD/DC={fmt_frac(r1)}", "result"),
            )
            question = spin_question(
                rng,
                f"Points $D,E,F$ are collinear with $CE/EA={fmt_frac(r2)}$ and $AF/FB={fmt_frac(x)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $BD/DC$.",
                f"{{{{IN_TRIANGLE_ABC}}}} points $D,E,F$ lie on one transversal line, with $CE/EA={fmt_frac(r2)}$ and $AF/FB={fmt_frac(x)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $BD/DC$.",
                f"A transversal meets the sidelines of triangle $ABC$ at collinear points $D,E,F$, where $CE/EA={fmt_frac(r2)}$ and $AF/FB={fmt_frac(x)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $BD/DC$.",
            )
            return _problem(question=question, steps=steps, answer=fmt_frac(r1), stage=self.stage, problem_type=problem_type, numeric_answer=float(r1))

        if problem_type == "menelaus_directed_sign_branch":
            steps = (
                dsl("given: directed Menelaus ratios", "given"),
                dsl("goal: AF/FB magnitude", "goal"),
                dsl("use: menelaus_directed_case", "use_theorem"),
                step("case: one point lies on an extension", "case_split"),
                step("directed product is −1, magnitude product is 1", "negative_branch"),
                step(f"({fmt_frac(r1)})({fmt_frac(r2)})x=1", "substitute"),
                step(f"x={fmt_frac(x)}", "result"),
            )
            question = spin_question(
                rng,
                f"A Menelaus transversal uses directed ratios with one exterior point. If $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$, {{{{GEOMETRY_FIND_QUERY}}}} $AF/FB$ in magnitude.",
                f"One point of a Menelaus transversal lies outside its segment, so ratios carry direction. {{{{GIVEN_IF}}}} $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$, {{{{GEOMETRY_FIND_QUERY}}}} the magnitude of $AF/FB$.",
                f"A Menelaus line crosses one sideline extension, so its ratios carry sign. With $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$, {{{{GEOMETRY_FIND_QUERY}}}} $AF/FB$ in magnitude.",
            )
            return _problem(question=question, steps=steps, answer=fmt_frac(x), stage=self.stage, problem_type=problem_type, numeric_answer=float(x))

        if problem_type == "menelaus_unit_boundary":
            steps = (
                dsl("given: Menelaus boundary ratio case", "given"),
                dsl("goal: third ratio", "goal"),
                dsl("use: menelaus_boundary_case", "use_theorem"),
                step("BD/DC=1 and CE/EA=1", "unit_ratios"),
                step("1·1·AF/FB=1", "menelaus_magnitude"),
                step("AF/FB=1", "solve"),
                step("boundary ratio accepted", "result"),
            )
            question = spin_question(
                rng,
                "A Menelaus line has $BD=DC$ and $CE=EA$ in magnitude. {{GEOMETRY_RECOVER_QUERY}} $AF/FB$.",
                "{{IN_TRIANGLE_ABC}} a Menelaus transversal has $BD=DC$ and $CE=EA$ in magnitude. {{GEOMETRY_RECOVER_QUERY}} $AF/FB$.",
                "A transversal cuts triangle $ABC$ so that $BD=DC$ and $CE=EA$ in magnitude. {{GEOMETRY_RECOVER_QUERY}} $AF/FB$.",
            )
            return _problem(question=question, steps=steps, answer="1", stage=self.stage, problem_type=problem_type, numeric_answer=1.0)

        if problem_type == "menelaus_reject_noncollinear_precondition":
            steps = (
                dsl("given: claimed Menelaus configuration", "given"),
                dsl("goal: validate_collinearity", "goal"),
                dsl("use: menelaus_precondition", "use_theorem"),
                step("D,E,F are not collinear", "collinearity_check"),
                step("transversal precondition fails", "precondition_fails"),
                step("Menelaus product test forbidden", "reject"),
                step("reject Menelaus setup", "result"),
            )
            question = spin_question(
                rng,
                "Points $D,E,F$ are not collinear but a Menelaus product is proposed. {{GEOMETRY_DETERMINE_QUERY}} whether the theorem applies.",
                "A Menelaus product is proposed for points $D,E,F$ that are not collinear. {{GEOMETRY_DETERMINE_QUERY}} whether the theorem applies.",
                "$D,E,F$ fail to lie on one common line, yet a Menelaus product is claimed. {{GEOMETRY_DETERMINE_QUERY}} whether the theorem applies.",
            )
            return _problem(question=question, steps=steps, answer="reject Menelaus setup", stage=self.stage, problem_type=problem_type)

        if problem_type == "menelaus_check_valid":
            steps = (
                dsl("given: transversal through triangle sides", "given"),
                dsl("goal: collinearity_check", "goal"),
                dsl("use: menelaus_precondition", "use_theorem"),
                step(f"product=({fmt_frac(r1)})({fmt_frac(r2)})({fmt_frac(x)})", "multiply_ratios"),
                step("product=1", "menelaus_magnitude"),
                step("collinear branch valid", "check"),
                step("accept collinearity", "result"),
            )
            question = spin_question(
                rng,
                f"A transversal cuts side ratios $BD/DC={fmt_frac(r1)}$, $CE/EA={fmt_frac(r2)}$, and $AF/FB={fmt_frac(x)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether Menelaus magnitude holds.",
                f"{{{{IN_TRIANGLE_ABC}}}} a transversal produces side ratios $BD/DC={fmt_frac(r1)}$, $CE/EA={fmt_frac(r2)}$, and $AF/FB={fmt_frac(x)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the Menelaus magnitude condition holds.",
                f"Side ratios $BD/DC={fmt_frac(r1)}$, $CE/EA={fmt_frac(r2)}$, and $AF/FB={fmt_frac(x)}$ arise from a transversal on triangle $ABC$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether Menelaus's magnitude relation is satisfied.",
            )
            return _problem(question=question, steps=steps, answer="collinear", stage=self.stage, problem_type=problem_type)

        if problem_type == "menelaus_reject_product":
            bad = x + 1
            steps = (
                dsl("given: claimed collinear(D,E,F)", "given"),
                dsl("goal: accept_or_reject", "goal"),
                dsl("use: menelaus_precondition", "use_theorem"),
                step(f"product=({fmt_frac(r1)})({fmt_frac(r2)})({fmt_frac(bad)})", "multiply_ratios"),
                step(f"product={fmt_frac(r1 * r2 * bad)}≠1", "precondition_fails"),
                step("line claim invalid", "reject"),
                step("reject", "result"),
            )
            question = spin_question(
                rng,
                f"Points $D,E,F$ are claimed collinear with $BD/DC={fmt_frac(r1)}$, $CE/EA={fmt_frac(r2)}$, $AF/FB={fmt_frac(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim.",
                f"{{{{IN_TRIANGLE_ABC}}}} a Menelaus collinearity claim uses $BD/DC={fmt_frac(r1)}$, $CE/EA={fmt_frac(r2)}$, and $AF/FB={fmt_frac(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether it holds.",
                f"A transversal is asserted through $D,E,F$ with ratios $BD/DC={fmt_frac(r1)}$, $CE/EA={fmt_frac(r2)}$, $AF/FB={fmt_frac(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the assertion.",
            )
            return _problem(question=question, steps=steps, answer="reject collinearity", stage=self.stage, problem_type=problem_type)

        if problem_type == "extension_branch":
            steps = (
                dsl("given: transversal meets an extended side", "given"),
                dsl("goal: AF/FB magnitude", "goal"),
                dsl("use: menelaus_extension_case", "use_theorem"),
                step("case: one point lies on side extension", "case_split"),
                step("(BD/DC)(CE/EA)(AF/FB)=1", "menelaus_magnitude"),
                step(f"({fmt_frac(r1)})({fmt_frac(r2)})x=1", "substitute"),
                step(f"x={fmt_frac(x)}", "result"),
            )
            question = spin_question(
                rng,
                f"A line crosses two sides of $ABC$ and the extension of the third. If $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $AF/FB$.",
                f"A transversal meets two sides of triangle $ABC$ and the extension of the remaining side. {{{{GIVEN_IF}}}} $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $AF/FB$.",
                f"One side of triangle $ABC$ is extended to meet a transversal that also crosses the other two sides, with $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $AF/FB$.",
            )
            return _problem(question=question, steps=steps, answer=fmt_frac(x), stage=self.stage, problem_type=problem_type, numeric_answer=float(x))

        steps = (
            dsl("given: collinear(D,E,F)", "given"),
            dsl("goal: AF/FB", "goal"),
            dsl("use: menelaus(ABC)", "use_theorem"),
            step("(BD/DC)(CE/EA)(AF/FB)=1", "menelaus_magnitude"),
            step(f"({fmt_frac(r1)})({fmt_frac(r2)})x=1", "substitute"),
            step(f"{fmt_frac(r1 * r2)}x=1", "multiply"),
            step(f"x={fmt_frac(x)}", "result"),
        )
        question = spin_question(
            rng,
            f"A line meets the sidelines of triangle $ABC$. If $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $AF/FB$.",
            f"{{{{IN_TRIANGLE_ABC}}}} a transversal meets all three sidelines. {{{{GIVEN_IF}}}} $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $AF/FB$.",
            f"A transversal crosses each sideline of triangle $ABC$, giving $BD/DC={fmt_frac(r1)}$ and $CE/EA={fmt_frac(r2)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $AF/FB$.",
        )
        return _problem(question=question, steps=steps, answer=fmt_frac(x), stage=self.stage, problem_type=problem_type, numeric_answer=float(x))


@GeneratorRegistry.register("centroid_median_ratio_11_3")
class CentroidMedianRatioGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.3"

    @property
    def problem_types(self) -> List[str]:
        return [
            "centroid_from_median",
            "median_from_centroid",
            "centroid_valid_check",
            "reject_wrong_ratio_direction",
            "recover_short_segment",
            "recover_vertex_segment",
            "recover_full_median_from_short",
            "reject_off_median_point",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        median = rng.choice([9, 10, 99, 100, 999, 1_000, rng.randint(6, 80)])
        if problem_type == "recover_vertex_segment":
            gm = rng.choice([3, 5, 33, 50, 99, 100])
            ag = 2 * gm
            steps = (
                dsl("given: centroid(G)", "given"),
                dsl("goal: AG", "goal"),
                dsl("use: centroid_median_ratio", "use_theorem"),
                step("AG:GM=2:1", "centroid"),
                step("AG=2·GM", "ratio_direction"),
                step(f"AG=2·{fmt_int(gm)}", "substitute"),
                step(f"AG={fmt_int(ag)}", "result"),
            )
            question = spin_question(
                rng,
                f"Centroid $G$ lies on median $AM$ with $GM={fmt_int(gm)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $AG$.",
                f"{{{{IN_TRIANGLE_ABC}}}} the centroid $G$ lies on median $AM$, and $GM={fmt_int(gm)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $AG$.",
                f"On median $AM$ of triangle $ABC$, centroid $G$ leaves $GM={fmt_int(gm)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the vertex segment $AG$.",
            )
            answer = fmt_int(ag)
            numeric = float(ag)
        elif problem_type == "recover_full_median_from_short":
            gm = rng.choice([3, 5, 33, 50, 99, 100])
            median_value = 3 * gm
            steps = (
                dsl("given: centroid(G)", "given"),
                dsl("goal: AM", "goal"),
                dsl("use: centroid_median_ratio", "use_theorem"),
                step("case: shorter segment is GM", "case_split"),
                step("GM=AM/3", "ratio"),
                step(f"AM=3·{fmt_int(gm)}", "substitute"),
                step(f"AM={fmt_int(median_value)}", "result"),
            )
            question = spin_question(
                rng,
                f"On median $AM$, centroid $G$ leaves the short segment $GM={fmt_int(gm)}$. {{{{GEOMETRY_FIND_QUERY}}}} $AM$.",
                f"{{{{IN_TRIANGLE_ABC}}}} centroid $G$ divides median $AM$ so that the short segment $GM={fmt_int(gm)}$. {{{{GEOMETRY_FIND_QUERY}}}} $AM$.",
                f"The centroid $G$ splits median $AM$ into a short piece $GM={fmt_int(gm)}$ and a long piece $AG$. {{{{GEOMETRY_FIND_QUERY}}}} the full median $AM$.",
            )
            answer = fmt_int(median_value)
            numeric = float(median_value)
        elif problem_type == "reject_off_median_point":
            ag = rng.choice([6, 10, 66, 100, 1_000])
            steps = (
                dsl("given: claimed centroid G", "given"),
                dsl("goal: validate_centroid_location", "goal"),
                dsl("use: centroid_precondition", "use_theorem"),
                step("G is not on a median", "off_median"),
                step(f"AG={fmt_int(ag)} is irrelevant without collinearity", "precondition_fails"),
                step("centroid ratio cannot be applied", "reject"),
                step("reject centroid claim", "result"),
            )
            question = spin_question(
                rng,
                f"A point $G$ has $AG={fmt_int(ag)}$ but is not on any median of $ABC$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the centroid claim.",
                f"Although $AG={fmt_int(ag)}$, point $G$ does not lie on any median of triangle $ABC$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the centroid claim.",
                f"$G$ is claimed to be a centroid with $AG={fmt_int(ag)}$, yet it lies off every median of $ABC$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the claim holds.",
            )
            answer = "reject centroid claim"
            numeric = None
        elif problem_type == "centroid_valid_check":
            gm = rng.choice([3, 5, 33, 50, 99, 100])
            ag = 2 * gm
            steps = (
                dsl("given: G lies on median AM", "given"),
                dsl("goal: validate_centroid", "goal"),
                dsl("use: centroid_precondition", "use_theorem"),
                step(f"AG={fmt_int(ag)}, GM={fmt_int(gm)}", "segment_data"),
                step("AG:GM=2:1", "centroid_ratio"),
                step("ratio direction A-G-M valid", "check"),
                step("accept centroid", "result"),
            )
            question = spin_question(
                rng,
                f"Point $G$ lies on median $AM$ with $AG={fmt_int(ag)}$ and $GM={fmt_int(gm)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether $G$ is the centroid.",
                f"{{{{IN_TRIANGLE_ABC}}}} point $G$ lies on median $AM$ with $AG={fmt_int(ag)}$ and $GM={fmt_int(gm)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether $G$ is the centroid.",
                f"On median $AM$, a point $G$ satisfies $AG={fmt_int(ag)}$ and $GM={fmt_int(gm)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether this identifies the centroid.",
            )
            answer = "valid centroid"
            numeric = None
        elif problem_type == "reject_wrong_ratio_direction":
            gm = rng.choice([3, 5, 33, 50, 99, 100])
            ag = 2 * gm
            steps = (
                dsl("given: claimed centroid G on median AM", "given"),
                dsl("goal: accept_or_reject", "goal"),
                dsl("use: centroid_precondition", "use_theorem"),
                step(f"AG={fmt_int(gm)}, GM={fmt_int(ag)}", "segment_data"),
                step("AG:GM=1:2", "wrong_direction"),
                step("centroid requires AG:GM=2:1 from vertex", "precondition_fails"),
                step("reject centroid claim", "result"),
            )
            question = spin_question(
                rng,
                f"A point $G$ on median $AM$ has $AG={fmt_int(gm)}$ and $GM={fmt_int(ag)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the centroid claim.",
                f"On median $AM$, a claimed centroid $G$ has $AG={fmt_int(gm)}$ and $GM={fmt_int(ag)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether this is valid.",
                f"A point $G$ with $AG={fmt_int(gm)}$ and $GM={fmt_int(ag)}$ on median $AM$ is proposed as the centroid. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim.",
            )
            answer = "reject centroid claim"
            numeric = None
        elif problem_type == "recover_short_segment":
            ag = rng.choice([6, 10, 66, 100, 1_000])
            gm = Fraction(ag, 2)
            steps = (
                dsl("given: centroid(G)", "given"),
                dsl("goal: GM", "goal"),
                dsl("use: centroid_median_ratio", "use_theorem"),
                step("AG:GM=2:1", "centroid"),
                step("GM=AG/2", "ratio_direction"),
                step(f"GM={fmt_int(ag)}/2", "substitute"),
                step(f"GM={fmt_frac(gm)}", "result"),
            )
            question = spin_question(
                rng,
                f"Centroid $G$ lies on median $AM$ and $AG={fmt_int(ag)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $GM$.",
                f"{{{{IN_TRIANGLE_ABC}}}} centroid $G$ lies on median $AM$ with $AG={fmt_int(ag)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $GM$.",
                f"On median $AM$, the centroid $G$ satisfies $AG={fmt_int(ag)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the remaining segment $GM$.",
            )
            answer = fmt_frac(gm)
            numeric = float(gm)
        elif problem_type == "median_from_centroid":
            ag = Fraction(2 * median, 3)
            steps = (
                dsl("given: centroid(G)", "given"),
                dsl("goal: AG", "goal"),
                dsl("use: centroid_median_ratio", "use_theorem"),
                step("AG:GM=2:1", "centroid"),
                step("AG/AM=2/3", "ratio"),
                step(f"AG=(2/3)({fmt_int(median)})", "substitute"),
                step(f"AG={fmt_frac(ag)}", "result"),
            )
            question = spin_question(
                rng,
                f"Centroid $G$ lies on median $AM={fmt_int(median)}$. {{{{GEOMETRY_FIND_QUERY}}}} $AG$.",
                f"{{{{IN_TRIANGLE_ABC}}}} the centroid $G$ lies on median $AM={fmt_int(median)}$. {{{{GEOMETRY_FIND_QUERY}}}} $AG$.",
                f"Median $AM={fmt_int(median)}$ of triangle $ABC$ passes through centroid $G$. {{{{GEOMETRY_FIND_QUERY}}}} the vertex segment $AG$.",
            )
            answer = fmt_frac(ag)
            numeric = float(ag)
        else:
            ag = rng.choice([6, 10, 100, 1_000])
            median_value = Fraction(3 * ag, 2)
            steps = (
                dsl("given: centroid(G)", "given"),
                dsl("goal: AM", "goal"),
                dsl("use: centroid_median_ratio", "use_theorem"),
                step("AG:GM=2:1", "centroid"),
                step("AG/AM=2/3", "ratio"),
                step(f"{fmt_int(ag)}/AM=2/3", "substitute"),
                step(f"AM={fmt_frac(median_value)}", "result"),
            )
            question = spin_question(
                rng,
                f"Centroid $G$ lies on median $AM$ with $AG={fmt_int(ag)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} $AM$.",
                f"{{{{IN_TRIANGLE_ABC}}}} the centroid $G$ lies on median $AM$, and $AG={fmt_int(ag)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} $AM$.",
                f"On median $AM$, centroid $G$ satisfies $AG={fmt_int(ag)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the full length $AM$.",
            )
            answer = fmt_frac(median_value)
            numeric = float(median_value)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("coordinate_line_intersection_11_4")
class CoordinateLineIntersectionGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.4"

    @property
    def problem_types(self) -> List[str]:
        return [
            "intersection",
            "parallel_reject",
            "vertical_horizontal_intersection",
            "same_line_infinite_reject",
            "x_axis_intercept",
            "y_axis_intercept",
            "coordinate_validation",
            "origin_boundary_case",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        x0 = _coord(rng)
        y0 = _coord(rng)
        if problem_type == "vertical_horizontal_intersection":
            steps = (
                dsl("given: vertical line and horizontal line", "given"),
                dsl("goal: coordinate intersection", "goal"),
                dsl("use: perpendicular_coordinate_lines", "use_theorem"),
                step(f"vertical line x={fmt_int(x0)}", "vertical_line"),
                step(f"horizontal line y={fmt_int(y0)}", "horizontal_line"),
                step("one x constraint and one y constraint", "coordinate_branch"),
                step(f"intersection=({fmt_int(x0)}, {fmt_int(y0)})", "result"),
                dsl("check: unique_intersection", "check"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the intersection of the vertical line $x={fmt_int(x0)}$ and horizontal line $y={fmt_int(y0)}$."
            return _problem(question=question, steps=steps, answer=fmt_point(x0, y0), stage=self.stage, problem_type=problem_type)

        if problem_type == "parallel_reject":
            m = rng.choice([1, -1, 2, -2, Fraction(1, 2), Fraction(-1, 2)])
            b1 = Fraction(y0) - Fraction(m) * x0
            b2 = b1 + rng.choice([1, 10, 99])
            steps = (
                dsl("given: two coordinate lines", "given"),
                dsl("goal: validate_intersection", "goal"),
                dsl("use: parallel_line_precondition", "use_theorem"),
                step(f"line slopes are both {fmt_frac(m)}", "slope_check"),
                step(f"intercepts differ: {fmt_frac(b1)} and {fmt_frac(b2)}", "intercept_check"),
                step("parallel distinct lines have no intersection", "precondition_fails"),
                step("reject unique point", "reject"),
                dsl("check: no_solution_branch", "check"),
            )
            question = f"Lines $y={fmt_frac(m)}x {signed(b1)}$ and $y={fmt_frac(m)}x {signed(b2)}$ are proposed to meet. {{{{GEOMETRY_DETERMINE_QUERY}}}} the intersection claim."
            return _problem(question=question, steps=steps, answer="reject unique intersection", stage=self.stage, problem_type=problem_type)

        if problem_type == "same_line_infinite_reject":
            m = rng.choice([1, -1, 2, -2, Fraction(1, 2), Fraction(-1, 2)])
            b = Fraction(y0) - Fraction(m) * x0
            steps = (
                dsl("given: duplicate coordinate lines", "given"),
                dsl("goal: validate_unique_intersection", "goal"),
                dsl("use: coincident_line_precondition", "use_theorem"),
                step(f"both equations are y={fmt_frac(m)}x {signed(b)}", "same_line"),
                step("infinitely many common points", "infinite_branch"),
                step("unique intersection precondition fails", "precondition_fails"),
                step("reject unique point", "reject"),
                dsl("check: coincident_branch", "check"),
            )
            question = f"Two identical lines $y={fmt_frac(m)}x {signed(b)}$ are claimed to have one intersection. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim."
            return _problem(question=question, steps=steps, answer="reject unique intersection", stage=self.stage, problem_type=problem_type)

        if problem_type == "x_axis_intercept":
            m = rng.choice([1, -1, 2, -2, Fraction(1, 2), Fraction(-1, 2)])
            x_intercept = x0 if x0 != 0 else rng.choice([9, 10, 99])
            b = -Fraction(m) * x_intercept
            steps = (
                dsl("given: line and x-axis", "given"),
                dsl("goal: x_axis_intersection", "goal"),
                dsl("use: coordinate_axis_intercept", "use_theorem"),
                step("set y=0 on the x-axis", "axis_branch"),
                step(f"0={fmt_frac(m)}x {signed(b)}", "substitute"),
                step(f"x={fmt_frac(x_intercept)}", "solve"),
                step(f"intersection=({fmt_frac(x_intercept)}, 0)", "result"),
                dsl("check: y_zero", "check"),
            )
            question = f"{{{{GEOMETRY_RECOVER_QUERY}}}} the $x$-axis intercept of $y={fmt_frac(m)}x {signed(b)}$."
            return _problem(question=question, steps=steps, answer=f"({fmt_frac(x_intercept)}, 0)", stage=self.stage, problem_type=problem_type)

        if problem_type == "y_axis_intercept":
            m = rng.choice([1, -1, 2, -2, Fraction(1, 2), Fraction(-1, 2)])
            b = Fraction(y0)
            steps = (
                dsl("given: line and y-axis", "given"),
                dsl("goal: y_axis_intersection", "goal"),
                dsl("use: coordinate_axis_intercept", "use_theorem"),
                step("set x=0 on the y-axis", "axis_branch"),
                step(f"y={fmt_frac(m)}·0 {signed(b)}", "substitute"),
                step(f"y={fmt_frac(b)}", "solve"),
                step(f"intersection=(0, {fmt_frac(b)})", "result"),
                dsl("check: x_zero", "check"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the $y$-axis intercept of $y={fmt_frac(m)}x {signed(b)}$."
            return _problem(question=question, steps=steps, answer=f"(0, {fmt_frac(b)})", stage=self.stage, problem_type=problem_type)

        if problem_type == "coordinate_validation":
            m1 = rng.choice([1, -1, 2, -2, Fraction(1, 2), Fraction(-1, 2)])
            m2 = rng.choice([v for v in [1, -1, 2, -2, Fraction(1, 2), Fraction(-1, 2)] if v != m1])
            b1 = Fraction(y0) - Fraction(m1) * x0
            b2 = Fraction(y0) - Fraction(m2) * x0
            steps = (
                dsl("given: candidate coordinate point", "given"),
                dsl("goal: validate_intersection", "goal"),
                dsl("use: substitution_check", "use_theorem"),
                step(f"candidate P=({fmt_int(x0)}, {fmt_int(y0)})", "coordinate_candidate"),
                step(f"P satisfies y={fmt_frac(m1)}x {signed(b1)}", "line_1_check"),
                step(f"P satisfies y={fmt_frac(m2)}x {signed(b2)}", "line_2_check"),
                step("accept coordinate intersection", "result"),
                dsl("check: both_equations_true", "check"),
            )
            question = f"Point ${fmt_point(x0, y0)}$ is proposed as the intersection of two lines. {{{{GEOMETRY_DETERMINE_QUERY}}}} the coordinate check."
            return _problem(question=question, steps=steps, answer="valid intersection", stage=self.stage, problem_type=problem_type)

        if problem_type == "origin_boundary_case":
            m1 = rng.choice([1, -1, 2, -2])
            m2 = -m1
            steps = (
                dsl("given: two lines through origin", "given"),
                dsl("goal: boundary intersection", "goal"),
                dsl("use: origin_coordinate_case", "use_theorem"),
                step("both intercepts are 0", "zero_intercepts"),
                step(f"y={fmt_int(m1)}x and y={fmt_int(m2)}x", "line_pair"),
                step("0 is common x and common y", "boundary"),
                step("intersection=(0, 0)", "result"),
                dsl("check: origin_branch", "check"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the boundary intersection of $y={fmt_int(m1)}x$ and $y={fmt_int(m2)}x$."
            return _problem(question=question, steps=steps, answer="(0, 0)", stage=self.stage, problem_type=problem_type, numeric_answer=0.0)

        m1 = rng.choice([1, -1, 2, -2, Fraction(1, 2), Fraction(-1, 2)])
        m2 = rng.choice([v for v in [1, -1, 2, -2, Fraction(1, 2), Fraction(-1, 2)] if v != m1])
        b1 = Fraction(y0) - Fraction(m1) * x0
        b2 = Fraction(y0) - Fraction(m2) * x0
        delta_m = Fraction(m1) - Fraction(m2)
        delta_b = b2 - b1
        steps = (
            dsl("given: line(L1), line(L2)", "given"),
            dsl("goal: intersection(L1,L2)", "goal"),
            dsl("use: equal_y_at_intersection", "use_theorem"),
            step(f"y={fmt_frac(m1)}x {signed(b1)}", "line_1"),
            step(f"y={fmt_frac(m2)}x {signed(b2)}", "line_2"),
            step(f"{fmt_frac(m1)}x {signed(b1)}={fmt_frac(m2)}x {signed(b2)}", "intersect"),
            step(f"{fmt_frac(delta_m)}x={fmt_frac(delta_b)}", "combine"),
            step(f"x={fmt_int(x0)}, y={fmt_int(y0)}", "result"),
        )
        question = f"{{{{GEOMETRY_FIND_QUERY}}}} the intersection of $y={fmt_frac(m1)}x {signed(b1)}$ and $y={fmt_frac(m2)}x {signed(b2)}$."
        answer = fmt_point(x0, y0)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("affine_section_ratio_11_5")
class AffineSectionRatioGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.5"

    @property
    def problem_types(self) -> List[str]:
        return ["internal_section"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        m = rng.choice([1, 2, 3, 9, 10, 99])
        n = rng.choice([1, 2, 3, 9, 10, 99])
        # Present the division ratio in lowest terms: "9:3"/"3:3" are unlearnable
        # surface noise (no human writes an unreduced ratio). The section formula
        # is ratio-invariant, so reducing changes neither the RNG stream nor the
        # answer B — only the displayed ratio and its substitution line.
        ratio = Fraction(m, n)
        m, n = ratio.numerator, ratio.denominator
        ax, ay = _coord(rng), _coord(rng)
        px, py = _coord(rng), _coord(rng)
        bx = Fraction((m + n) * px - n * ax, m)
        by = Fraction((m + n) * py - n * ay, m)
        steps = (
            dsl("given: P divides AB internally", "given"),
            dsl("goal: B", "goal"),
            dsl("use: section_formula", "use_theorem"),
            step("AP:PB=m:n", "section_ratio"),
            step("P=(nA+mB)/(m+n)", "section_formula"),
            step(f"P=({fmt_int(n)}A+{fmt_int(m)}B)/{fmt_int(m+n)}", "substitute_ratio"),
            step(f"B=({fmt_frac(bx)}, {fmt_frac(by)})", "result"),
        )
        p_pt = fmt_point(px, py)
        a_pt = fmt_point(ax, ay)
        ratio_str = f"{fmt_int(m)}:{fmt_int(n)}"
        if m == n:  # reduced 1:1 -> P is the midpoint; give it its natural framing
            question = spin_question(
                rng,
                f"Point $P={p_pt}$ is the midpoint of $AB$. {{{{GIVEN_IF}}}} $A={a_pt}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $B$.",
                f"$P={p_pt}$ bisects segment $AB$. {{{{GIVEN_IF}}}} $A={a_pt}$, {{{{GEOMETRY_RECOVER_QUERY}}}} the other endpoint $B$.",
                f"Segment $AB$ has midpoint $P={p_pt}$ and endpoint $A={a_pt}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $B$.",
            )
        else:
            question = spin_question(
                rng,
                f"Point $P={p_pt}$ divides $AB$ with $AP:PB={ratio_str}$. {{{{GIVEN_IF}}}} $A={a_pt}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $B$.",
                f"Segment $AB$ has $A={a_pt}$ and is divided by $P={p_pt}$ in the ratio $AP:PB={ratio_str}$. {{{{GEOMETRY_RECOVER_QUERY}}}} endpoint $B$.",
                f"On segment $AB$, point $P={p_pt}$ satisfies $AP:PB={ratio_str}$ with $A={a_pt}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $B$.",
                f"A point $P={p_pt}$ partitions $AB$ so that $AP:PB={ratio_str}$. {{{{GIVEN_IF}}}} $A={a_pt}$, {{{{GEOMETRY_RECOVER_QUERY}}}} the other endpoint $B$.",
            )
        answer = f"({fmt_frac(bx)}, {fmt_frac(by)})"
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type="internal_section")


@GeneratorRegistry.register("reflection_rotation_11_6")
class ReflectionRotationGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.6"

    @property
    def problem_types(self) -> List[str]:
        return [
            "reflect_x",
            "reflect_y",
            "reflect_y_eq_x",
            "rotate_90",
            "rotate_negative_90",
            "rotate_180",
            "rotate_270",
            "rotate_360",
            "complex_unit_rotation",
            "root_of_unity_trace",
            "directed_angle_mod_2pi",
            "inverse_rotation",
            "reject_nonorigin_rotation",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        x, y = _coord(rng), _coord(rng)
        if problem_type == "reflect_y_eq_x":
            out = (y, x)
            rule = "(x,y)→(y,x)"
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the reflection of $P={fmt_point(x, y)}$ across $y=x$."
            branch = "orientation swap across diagonal"
        elif problem_type == "reflect_y":
            out = (-x, y)
            rule = "(x,y)→(−x,y)"
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the reflection of $P={fmt_point(x, y)}$ across the $y$-axis."
            branch = "negative x orientation"
        elif problem_type == "rotate_90":
            out = (-y, x)
            rule = "(x,y)→(−y,x)"
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the image of $P={fmt_point(x, y)}$ after a $90°$ counterclockwise rotation about the origin."
            branch = "positive orientation rotation"
        elif problem_type == "rotate_negative_90":
            out = (y, -x)
            rule = "(x,y)→(y,−x)"
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the image of $P={fmt_point(x, y)}$ after a $90°$ clockwise rotation about the origin."
            branch = "negative orientation rotation"
        elif problem_type == "rotate_180":
            out = (-x, -y)
            rule = "(x,y)→(−x,−y)"
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the image of $P={fmt_point(x, y)}$ after a $180°$ rotation about the origin."
            branch = "orientation reversal"
        elif problem_type == "rotate_270":
            out = (y, -x)
            rule = "rot_3π/2:(x,y)→(y,−x)"
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the image of $P={fmt_point(x, y)}$ after $rot=3π/2$ about the origin."
            branch = "rot_3π/2"
        elif problem_type == "rotate_360":
            out = (x, y)
            rule = "rot_2π:(x,y)→(x,y)"
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the image of $P={fmt_point(x, y)}$ after $rot=2π$ about the origin."
            branch = "rot_2π"
        elif problem_type == "complex_unit_rotation":
            z, angle, rot, out_z = rng.choice(
                [
                    ("1", "π/2", "i", "i"),
                    ("i", "π/2", "i", "−1"),
                    ("−1", "π/2", "i", "−i"),
                    ("1", "π", "−1", "−1"),
                    ("1", "3π/2", "−i", "−i"),
                ]
            )
            steps = (
                dsl("given: z,rot", "given"),
                dsl("goal: w", "goal"),
                dsl("use: unit_complex_rotation", "use_theorem"),
                step(f"z={z};angle={angle};rot={rot}", "unit_rotation"),
                step(f"w=z·rot={out_z}", "result"),
            )
            question = f"For $z={z}$ and unit $rot={rot}$ from angle ${angle}$, {{{{GEOMETRY_FIND_QUERY}}}} $w=z·rot$."
            return _problem(question=question, steps=steps, answer=out_z, stage=self.stage, problem_type=problem_type)
        elif problem_type == "root_of_unity_trace":
            n, k, root, out_z = rng.choice(
                [
                    (4, 2, "i", "−1"),
                    (4, 3, "i", "−i"),
                    (2, 4, "−1", "1"),
                    (2, 5, "−1", "−1"),
                ]
            )
            steps = (
                dsl("given: root,n", "given"),
                dsl("goal: root^k", "goal"),
                dsl("use: roots_of_unity", "use_theorem"),
                step(f"n={fmt_int(n)};k={fmt_int(k)};root={root}", "root_seed"),
                step(f"root^{fmt_int(k)}={out_z}", "result"),
            )
            question = f"Let $root={root}$ with $root^{fmt_int(n)}=1$. For $n={fmt_int(n)},k={fmt_int(k)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $root^k$."
            return _problem(question=question, steps=steps, answer=out_z, stage=self.stage, problem_type=problem_type)
        elif problem_type == "directed_angle_mod_2pi":
            theta, delta, total, reduced = rng.choice(
                [
                    ("7π/4", "π/2", "9π/4", "π/4"),
                    ("11π/6", "π/3", "13π/6", "π/6"),
                    ("5π/3", "2π/3", "7π/3", "π/3"),
                    ("3π/2", "π", "5π/2", "π/2"),
                    ("π/6", "−π/2", "−π/3", "5π/3"),
                    ("0", "−π/6", "−π/6", "11π/6"),
                ]
            )
            steps = (
                dsl("given: directed angle", "given"),
                dsl("goal: mod_2π", "goal"),
                dsl("use: directed_angle_mod", "use_theorem"),
                step(f"t={theta}+{delta}={total}", "add_angles"),
                step(f"{total} mod_2π={reduced}", "result"),
            )
            question = f"A directed angle has start ${theta}$ and add ${delta}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $mod_2π$."
            return _problem(question=question, steps=steps, answer=reduced, stage=self.stage, problem_type=problem_type)
        elif problem_type == "inverse_rotation":
            out = (y, -x)
            rule = "inverse of (x,y)→(−y,x) is (x,y)→(y,−x)"
            question = f"{{{{GEOMETRY_RECOVER_QUERY}}}} the preimage of $P'={fmt_point(x, y)}$ under a $90°$ counterclockwise rotation."
            branch = "inverse map branch"
        elif problem_type == "reject_nonorigin_rotation":
            out = (x, y)
            rule = "origin rule cannot use non-origin center"
            question = f"A rotation is centered at $C={fmt_point(1, 1)}$, but the origin rule is proposed for $P={fmt_point(x, y)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the rule."
            branch = "precondition reject non-origin center"
        else:
            out = (x, -y)
            rule = "(x,y)→(x,−y)"
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} the reflection of $P={fmt_point(x, y)}$ across the $x$-axis."
            branch = "negative y orientation"
        steps = (
            dsl("given: point(P)", "given"),
            dsl("goal: image(P)", "goal"),
            dsl("use: coordinate_transform", "use_theorem"),
            step(branch, "case_split"),
            step(rule if problem_type == "reject_nonorigin_rotation" else f"({fmt_int(x)}, {fmt_int(y)})→({fmt_int(out[0])}, {fmt_int(out[1])})", "result"),
        )
        answer = "reject origin rule" if problem_type == "reject_nonorigin_rotation" else fmt_point(out[0], out[1])
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("complex_radian_rotation_bridge_11_16")
class ComplexRadianRotationBridgeGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.16"

    @property
    def problem_types(self) -> List[str]:
        return [
            "complex_mul_i",
            "complex_mul_neg_i",
            "root_angle",
            "root_wrap_index",
            "directed_mod_2pi",
            "unit_rotation_seed",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "complex_mul_i":
            x, y = rng.choice([(1, 0), (0, 1), (3, 4), (9, -10), (99, 100)])
            out = (-y, x)
            answer = _fmt_complex(out[0], out[1])
            steps = (
                dsl("given: z=x+yi", "given"),
                dsl("goal: iz", "goal"),
                dsl("use: mul_i_rot", "use_theorem"),
                dsl("fact: i(x+yi)=−y+xi", "fact"),
                step(f"z={_fmt_complex(x, y)}", "read_point"),
                step(f"iz={_fmt_complex(out[0], out[1])}", "multiply"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} $iz$ for $z={_fmt_complex(x, y)}$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "complex_mul_neg_i":
            x, y = rng.choice([(1, 0), (0, 1), (3, 4), (9, -10), (99, 100)])
            out = (y, -x)
            answer = _fmt_complex(out[0], out[1])
            steps = (
                dsl("given: z=x+yi", "given"),
                dsl("goal: −iz", "goal"),
                dsl("use: mul_neg_i_rot", "use_theorem"),
                dsl("fact: −i(x+yi)=y−xi", "fact"),
                step(f"z={_fmt_complex(x, y)}", "read_point"),
                step(f"−iz={_fmt_complex(out[0], out[1])}", "multiply"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} $−iz$ for $z={_fmt_complex(x, y)}$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "root_angle":
            n, k = rng.choice([(3, 1), (4, 1), (4, 2), (6, 1), (6, 5), (8, 3)])
            angle = Fraction(2 * k, n)
            answer = _fmt_pi_multiple(angle)
            steps = (
                dsl("given: root(n,k)", "given"),
                dsl("goal: arg(w_k)", "goal"),
                dsl("use: root_angle", "use_theorem"),
                dsl("fact: t=2πk/n", "fact"),
                step(f"t=2π·{fmt_int(k)}/{fmt_int(n)}", "substitute"),
                step(f"t={answer}", "result"),
            )
            question = spin_question(
                rng,
                f"{{{{GEOMETRY_FIND_QUERY}}}} $arg(w_k)$ for $n={fmt_int(n)}$, $k={fmt_int(k)}$.",
                f"For the $n={fmt_int(n)}$ roots of unity, {{{{GEOMETRY_FIND_QUERY}}}} the argument $arg(w_k)$ of the $k={fmt_int(k)}$ root.",
                f"Let $w_k$ be the $k={fmt_int(k)}$ of the $n={fmt_int(n)}$ roots of unity. {{{{GEOMETRY_FIND_QUERY}}}} $arg(w_k)$.",
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "root_wrap_index":
            n, k = rng.choice([(4, 5), (5, 7), (6, 8), (8, 11), (10, 19)])
            reduced = k % n
            angle = Fraction(2 * reduced, n)
            answer = _fmt_pi_multiple(angle)
            steps = (
                dsl("given: root(n,k)", "given"),
                dsl("goal: arg(w_k)", "goal"),
                dsl("use: k_mod_n", "use_theorem"),
                dsl("fact: w_k=w_{kmodn}", "fact"),
                step(f"k≡{fmt_int(reduced)} mod {fmt_int(n)}", "reduce"),
                step(f"t=2π·{fmt_int(reduced)}/{fmt_int(n)}", "substitute"),
                step(f"t={answer}", "result"),
            )
            question = spin_question(
                rng,
                f"{{{{GEOMETRY_RECOVER_QUERY}}}} $arg(w_k)$ for $n={fmt_int(n)}$, $k={fmt_int(k)}$.",
                f"Among the $n={fmt_int(n)}$ roots of unity, index $k={fmt_int(k)}$ wraps past $n$. {{{{GEOMETRY_RECOVER_QUERY}}}} $arg(w_k)$.",
                f"With $n={fmt_int(n)}$ and wrapped index $k={fmt_int(k)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} the argument $arg(w_k)$.",
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "directed_mod_2pi":
            raw = rng.choice([Fraction(13, 6), Fraction(-1, 6), Fraction(17, 4), Fraction(-7, 4), Fraction(9, 2)])
            normalized = Fraction(raw.numerator % (2 * raw.denominator), raw.denominator)
            answer = _fmt_pi_multiple(normalized)
            steps = (
                dsl("given: t_rad", "given"),
                dsl("goal: u_mod_2π", "goal"),
                dsl("use: directed_mod_2π", "use_theorem"),
                dsl("fact: u=t_mod_2π", "fact"),
                step(f"t={_fmt_pi_multiple(raw)}", "read_angle"),
                step(f"u={answer}", "reduce"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} $u$ mod $2π$ for directed angle $t={_fmt_pi_multiple(raw)}$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "unit_rotation_seed":
            t, answer = rng.choice([(Fraction(0), "1"), (Fraction(1, 2), "i"), (Fraction(1), "−1"), (Fraction(3, 2), "−i")])
            steps = (
                dsl("given: unit_rot(t)", "given"),
                dsl("goal: e^{it}", "goal"),
                dsl("use: unit_axis_values", "use_theorem"),
                dsl("fact: e^{it}=cos(t)+i·sin(t)", "fact"),
                step(f"t={_fmt_pi_multiple(t)}", "read_angle"),
                step(f"e^{{it}}={answer}", "result"),
            )
            question = f"{{{{GEOMETRY_FIND_QUERY}}}} $e^{{it}}$ for $t={_fmt_pi_multiple(t)}$."
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type {problem_type!r}; expected {self.problem_types!r}")


@GeneratorRegistry.register("shoelace_area_11_7")
class ShoelaceAreaGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.7"

    @property
    def problem_types(self) -> List[str]:
        return ["triangle_area", "oriented_area", "recover_height", "reject_collinear_area"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        x1, y1 = _coord(rng), _coord(rng)
        base = rng.choice([9, 10, 99, 100, 999, 1_000, rng.randint(3, 80)])
        height = rng.choice([9, 10, 99, 100, rng.randint(3, 80)])
        pts = [(x1, y1), (x1 + base, y1), (x1, y1 + height)]
        s1 = pts[0][0] * pts[1][1] + pts[1][0] * pts[2][1] + pts[2][0] * pts[0][1]
        s2 = pts[0][1] * pts[1][0] + pts[1][1] * pts[2][0] + pts[2][1] * pts[0][0]
        area = Fraction(abs(s1 - s2), 2)
        if problem_type == "oriented_area":
            oriented = Fraction(s1 - s2, 2)
            steps = (
                dsl("given: ordered vertices(A,B,C)", "given"),
                dsl("goal: oriented_area(ABC)", "goal"),
                dsl("use: signed_shoelace", "use_theorem"),
                step("2A=Σxᵢyᵢ₊₁−Σyᵢxᵢ₊₁", "signed_shoelace"),
                step(f"Σxᵢyᵢ₊₁={fmt_int(s1)}", "forward_sum"),
                step(f"Σyᵢxᵢ₊₁={fmt_int(s2)}", "backward_sum"),
                step(f"A=({fmt_int(s1)}−{fmt_int(s2)})/2={fmt_frac(oriented)}", "result"),
            )
            question = spin_question(
                rng,
                f"{{{{GEOMETRY_DETERMINE_QUERY}}}} the oriented area of ordered triangle ${fmt_point(*pts[0])}$, ${fmt_point(*pts[1])}$, ${fmt_point(*pts[2])}$.",
                f"Vertices $A={fmt_point(*pts[0])}$, $B={fmt_point(*pts[1])}$, $C={fmt_point(*pts[2])}$ are listed in order. {{{{GEOMETRY_DETERMINE_QUERY}}}} the oriented (signed) area of $ABC$.",
                f"Triangle $ABC$ has ordered vertices $A={fmt_point(*pts[0])}$, $B={fmt_point(*pts[1])}$, $C={fmt_point(*pts[2])}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the signed area for this orientation.",
            )
            return _problem(question=question, steps=steps, answer=fmt_frac(oriented), stage=self.stage, problem_type=problem_type, numeric_answer=float(oriented))

        if problem_type == "recover_height":
            steps = (
                dsl("given: coordinate triangle with horizontal base", "given"),
                dsl("goal: height", "goal"),
                dsl("use: area_base_height", "use_theorem"),
                step(f"base=|{fmt_int(x1 + base)}−{fmt_int(x1)}|={fmt_int(base)}", "base_length"),
                step(f"area={fmt_frac(area)}", "given_area"),
                step("height=2A/base", "solve_height"),
                step(f"height=2·{fmt_frac(area)}/{fmt_int(base)}={fmt_int(height)}", "result"),
            )
            question = spin_question(
                rng,
                f"A coordinate triangle has base from ${fmt_point(x1, y1)}$ to ${fmt_point(x1 + base, y1)}$ and area ${fmt_frac(area)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} its height.",
                f"{{{{GIVEN_IF}}}} a coordinate triangle has base from ${fmt_point(x1, y1)}$ to ${fmt_point(x1 + base, y1)}$ and area ${fmt_frac(area)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} its height.",
                f"A triangle's base runs from ${fmt_point(x1, y1)}$ to ${fmt_point(x1 + base, y1)}$ and its area is ${fmt_frac(area)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the height to that base.",
            )
            return _problem(question=question, steps=steps, answer=fmt_int(height), stage=self.stage, problem_type=problem_type, numeric_answer=float(height))

        if problem_type == "reject_collinear_area":
            collinear = [(x1, y1), (x1 + base, y1), (x1 + 2 * base, y1)]
            steps = (
                dsl("given: candidate triangle vertices", "given"),
                dsl("goal: validate_positive_area", "goal"),
                dsl("use: shoelace_precondition", "use_theorem"),
                step("all y-coordinates equal", "collinear_check"),
                step("shoelace difference=0", "zero_area"),
                step("positive triangle area precondition fails", "precondition_fails"),
                step("reject nondegenerate triangle", "result"),
            )
            question = spin_question(
                rng,
                f"Points ${fmt_point(*collinear[0])}$, ${fmt_point(*collinear[1])}$, and ${fmt_point(*collinear[2])}$ are proposed as a triangle. {{{{GEOMETRY_DETERMINE_QUERY}}}} the area claim.",
                f"A triangle is claimed with vertices ${fmt_point(*collinear[0])}$, ${fmt_point(*collinear[1])}$, and ${fmt_point(*collinear[2])}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether these points actually form one.",
                f"Someone proposes a triangle with vertices ${fmt_point(*collinear[0])}$, ${fmt_point(*collinear[1])}$, ${fmt_point(*collinear[2])}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the area claim for this configuration.",
            )
            return _problem(question=question, steps=steps, answer="reject nondegenerate triangle", stage=self.stage, problem_type=problem_type)

        steps = (
            dsl("given: vertices(A,B,C)", "given"),
            dsl("goal: area(ABC)", "goal"),
            dsl("use: shoelace", "use_theorem"),
            step("2A=|Σxᵢyᵢ₊₁−Σyᵢxᵢ₊₁|", "shoelace"),
            step(f"Σxᵢyᵢ₊₁={fmt_int(s1)}", "forward_sum"),
            step(f"Σyᵢxᵢ₊₁={fmt_int(s2)}", "backward_sum"),
            step(f"A=|{fmt_int(s1)}−{fmt_int(s2)}|/2={fmt_frac(area)}", "result"),
        )
        question = spin_question(
            rng,
            f"{{{{GEOMETRY_FIND_QUERY}}}} the area of triangle with vertices ${fmt_point(*pts[0])}$, ${fmt_point(*pts[1])}$, ${fmt_point(*pts[2])}$.",
            f"Triangle $ABC$ has vertices $A={fmt_point(*pts[0])}$, $B={fmt_point(*pts[1])}$, $C={fmt_point(*pts[2])}$. {{{{GEOMETRY_FIND_QUERY}}}} its area.",
            f"A triangle has vertices ${fmt_point(*pts[0])}$, ${fmt_point(*pts[1])}$, and ${fmt_point(*pts[2])}$. {{{{GEOMETRY_FIND_QUERY}}}} the enclosed area.",
        )
        return _problem(question=question, steps=steps, answer=fmt_frac(area), stage=self.stage, problem_type=problem_type, numeric_answer=float(area))


@GeneratorRegistry.register("ptolemy_cyclic_11_8")
class PtolemyCyclicGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.8"

    @property
    def problem_types(self) -> List[str]:
        return [
            "missing_diagonal",
            "rectangle_diagonal",
            "validate_ptolemy",
            "reject_noncyclic_claim",
            "recover_side",
            "recover_other_diagonal",
            "square_ptolemy_check",
            "reject_missing_cyclic_precondition",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "recover_other_diagonal":
            ab, bc, cd, da, ac, bd = rng.choice([
                (39, 52, 56, 33, 65, 60),
                (7, 24, 20, 15, 25, 20),
                (60, 80, 96, 28, 100, 80),
                (600, 800, 960, 280, 1_000, 800),
            ])
            numerator = ab * cd + bc * da
            steps = (
                dsl("given: cyclic(ABCD)", "given"),
                dsl("goal: AC", "goal"),
                dsl("use: ptolemy_rearranged", "use_theorem"),
                step("AC=(AB·CD+BC·DA)/BD", "rearrange"),
                step(f"AC=({fmt_int(ab)}·{fmt_int(cd)}+{fmt_int(bc)}·{fmt_int(da)})/{fmt_int(bd)}", "substitute"),
                step(f"AC={fmt_int(numerator)}/{fmt_int(bd)}", "multiply"),
                step(f"AC={fmt_int(ac)}", "result"),
            )
            question = spin_question(
                rng,
                f"In cyclic $ABCD$, $AB={fmt_int(ab)}$, $BC={fmt_int(bc)}$, $CD={fmt_int(cd)}$, $DA={fmt_int(da)}$, and $BD={fmt_int(bd)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $AC$.",
                f"Quadrilateral $ABCD$ is cyclic with $AB={fmt_int(ab)}$, $BC={fmt_int(bc)}$, $CD={fmt_int(cd)}$, $DA={fmt_int(da)}$, and diagonal $BD={fmt_int(bd)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the other diagonal $AC$.",
                f"$ABCD$ is inscribed in a circle, with sides $AB={fmt_int(ab)}$, $BC={fmt_int(bc)}$, $CD={fmt_int(cd)}$, $DA={fmt_int(da)}$ and diagonal $BD={fmt_int(bd)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $AC$.",
            )
            answer = fmt_int(ac)
            numeric = float(ac)
        elif problem_type == "square_ptolemy_check":
            side, diag = rng.choice([(5, 5), (10, 10), (99, 99), (100, 100)])
            steps = (
                dsl("given: square(ABCD), cyclic(ABCD)", "given"),
                dsl("goal: validate_diagonal_relation", "goal"),
                dsl("use: ptolemy_square_case", "use_theorem"),
                dsl("fact: square diagonals are equal", "fact"),
                step("AC·BD=AB·CD+BC·DA", "ptolemy"),
                step(f"d²={fmt_int(side)}²+{fmt_int(side)}²", "square_case"),
                step("diagonal relation accepted", "result"),
            )
            question = spin_question(
                rng,
                f"Square $ABCD$ has side ${fmt_int(side)}$ and equal diagonals. {{{{GEOMETRY_DETERMINE_QUERY}}}} the Ptolemy relation for this case.",
                f"{{{{GIVEN_IF}}}} square $ABCD$ has side length ${fmt_int(side)}$ and its diagonals are equal, {{{{GEOMETRY_DETERMINE_QUERY}}}} the Ptolemy relation this forces.",
                f"A square $ABCD$ with side ${fmt_int(side)}$ has two equal diagonals. {{{{GEOMETRY_DETERMINE_QUERY}}}} what Ptolemy's relation gives in this case.",
            )
            answer = "valid square Ptolemy case"
            numeric = float(diag)
        elif problem_type == "reject_missing_cyclic_precondition":
            ab, bc, cd, da, ac, bd = rng.choice([
                (39, 52, 56, 33, 65, 60),
                (7, 24, 20, 15, 25, 20),
                (60, 80, 96, 28, 100, 80),
                (600, 800, 960, 280, 1_000, 800),
            ])
            steps = (
                dsl("given: quadrilateral side and diagonal lengths", "given"),
                dsl("goal: validate_ptolemy_use", "goal"),
                dsl("use: ptolemy_precondition", "use_theorem"),
                step("cyclic(ABCD) is not given or derived", "missing_precondition"),
                step(f"lengths {fmt_int(ab)},{fmt_int(bc)},{fmt_int(cd)},{fmt_int(da)},{fmt_int(ac)},{fmt_int(bd)} are insufficient alone", "data_check"),
                step("Ptolemy theorem forbidden", "reject"),
                step("reject Ptolemy use", "result"),
            )
            question = spin_question(
                rng,
                f"A quadrilateral has sides ${fmt_int(ab)},{fmt_int(bc)},{fmt_int(cd)},{fmt_int(da)}$ and diagonals ${fmt_int(ac)},{fmt_int(bd)}$, but no cyclic condition. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether Ptolemy may be used.",
                f"A quadrilateral's sides ${fmt_int(ab)},{fmt_int(bc)},{fmt_int(cd)},{fmt_int(da)}$ and diagonals ${fmt_int(ac)},{fmt_int(bd)}$ are given, with no cyclic condition stated. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether Ptolemy's theorem applies.",
                f"Sides ${fmt_int(ab)},{fmt_int(bc)},{fmt_int(cd)},{fmt_int(da)}$ and diagonals ${fmt_int(ac)},{fmt_int(bd)}$ are known for a quadrilateral not established as cyclic. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether Ptolemy may be used.",
            )
            answer = "reject Ptolemy use"
            numeric = None
        elif problem_type == "validate_ptolemy":
            ab, bc, cd, da, ac, bd = rng.choice([
                (39, 52, 56, 33, 65, 60),
                (7, 24, 20, 15, 25, 20),
                (60, 80, 96, 28, 100, 80),
                (600, 800, 960, 280, 1_000, 800),
            ])
            lhs = ac * bd
            rhs = ab * cd + bc * da
            steps = (
                dsl("given: cyclic quadrilateral candidate", "given"),
                dsl("goal: validate_ptolemy_relation", "goal"),
                dsl("use: ptolemy_precondition", "use_theorem"),
                step(f"AC·BD={fmt_int(ac)}·{fmt_int(bd)}={fmt_int(lhs)}", "diagonal_product"),
                step(f"AB·CD+BC·DA={fmt_int(rhs)}", "side_product_sum"),
                step("products equal", "check"),
                step("accept cyclic metric data", "result"),
            )
            question = spin_question(
                rng,
                f"A quadrilateral has sides ${fmt_int(ab)},{fmt_int(bc)},{fmt_int(cd)},{fmt_int(da)}$ and diagonals ${fmt_int(ac)},{fmt_int(bd)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether Ptolemy is satisfied.",
                f"{{{{GIVEN_IF}}}} a quadrilateral has sides ${fmt_int(ab)},{fmt_int(bc)},{fmt_int(cd)},{fmt_int(da)}$ and diagonals ${fmt_int(ac)},{fmt_int(bd)}$, {{{{GEOMETRY_DETERMINE_QUERY}}}} whether Ptolemy's relation is satisfied.",
                f"A quadrilateral with sides ${fmt_int(ab)},{fmt_int(bc)},{fmt_int(cd)},{fmt_int(da)}$ and diagonals ${fmt_int(ac)},{fmt_int(bd)}$ is proposed as cyclic. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether Ptolemy's equality holds.",
            )
            answer = "valid Ptolemy data"
            numeric = None
        elif problem_type == "reject_noncyclic_claim":
            ab, bc, cd, da, ac, bd = rng.choice([
                (39, 52, 56, 33, 65, 60),
                (7, 24, 20, 15, 25, 20),
                (60, 80, 96, 28, 100, 80),
                (600, 800, 960, 280, 1_000, 800),
            ])
            bad_bd = bd + 1
            lhs = ac * bad_bd
            rhs = ab * cd + bc * da
            steps = (
                dsl("given: claimed cyclic quadrilateral", "given"),
                dsl("goal: accept_or_reject", "goal"),
                dsl("use: ptolemy_precondition", "use_theorem"),
                step(f"AC·BD={fmt_int(ac)}·{fmt_int(bad_bd)}={fmt_int(lhs)}", "diagonal_product"),
                step(f"AB·CD+BC·DA={fmt_int(rhs)}", "side_product_sum"),
                step("products unequal", "precondition_fails"),
                step("reject cyclic claim", "result"),
            )
            question = spin_question(
                rng,
                f"A quadrilateral is claimed cyclic with sides ${fmt_int(ab)},{fmt_int(bc)},{fmt_int(cd)},{fmt_int(da)}$ and diagonals ${fmt_int(ac)},{fmt_int(bad_bd)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim.",
                f"A quadrilateral with sides ${fmt_int(ab)},{fmt_int(bc)},{fmt_int(cd)},{fmt_int(da)}$ and diagonals ${fmt_int(ac)},{fmt_int(bad_bd)}$ is asserted to be cyclic. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the assertion holds.",
                f"Someone claims $ABCD$ is cyclic given sides ${fmt_int(ab)},{fmt_int(bc)},{fmt_int(cd)},{fmt_int(da)}$ and diagonals ${fmt_int(ac)},{fmt_int(bad_bd)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim.",
            )
            answer = "reject cyclic claim"
            numeric = None
        elif problem_type == "recover_side":
            ab, bc, cd, da, ac, bd = rng.choice([
                (39, 52, 56, 33, 65, 60),
                (7, 24, 20, 15, 25, 20),
                (60, 80, 96, 28, 100, 80),
                (600, 800, 960, 280, 1_000, 800),
            ])
            steps = (
                dsl("given: cyclic(ABCD)", "given"),
                dsl("goal: CD", "goal"),
                dsl("use: ptolemy_rearranged", "use_theorem"),
                step("AB·CD=AC·BD−BC·DA", "rearrange"),
                step(f"{fmt_int(ab)}·CD={fmt_int(ac)}·{fmt_int(bd)}−{fmt_int(bc)}·{fmt_int(da)}", "substitute"),
                step(f"{fmt_int(ab)}·CD={fmt_int(ab * cd)}", "multiply"),
                step(f"CD={fmt_int(cd)}", "result"),
            )
            question = spin_question(
                rng,
                f"In cyclic $ABCD$, $AB={fmt_int(ab)}$, $BC={fmt_int(bc)}$, $DA={fmt_int(da)}$, $AC={fmt_int(ac)}$, and $BD={fmt_int(bd)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $CD$.",
                f"Quadrilateral $ABCD$ is inscribed in a circle, with $AB={fmt_int(ab)}$, $BC={fmt_int(bc)}$, $DA={fmt_int(da)}$, and diagonals $AC={fmt_int(ac)}$, $BD={fmt_int(bd)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the missing side $CD$.",
                f"$ABCD$ is cyclic with three known sides $AB={fmt_int(ab)}$, $BC={fmt_int(bc)}$, $DA={fmt_int(da)}$ and diagonals $AC={fmt_int(ac)}$, $BD={fmt_int(bd)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $CD$.",
            )
            answer = fmt_int(cd)
            numeric = float(cd)
        elif problem_type == "rectangle_diagonal":
            a, b, d = rng.choice([(3, 4, 5), (9, 40, 41), (60, 80, 100), (600, 800, 1_000)])
            steps = (
                dsl("given: rectangle(ABCD), cyclic(ABCD)", "given"),
                dsl("goal: BD", "goal"),
                dsl("use: ptolemy(ABCD)", "use_theorem"),
                dsl("fact: rectangles_are_cyclic", "fact"),
                step("AC·BD=AB·CD+BC·DA", "ptolemy"),
                step(f"{fmt_int(d)}·BD={fmt_int(a)}·{fmt_int(a)}+{fmt_int(b)}·{fmt_int(b)}", "rectangle_sides"),
                step(f"{fmt_int(d)}·BD={fmt_int(a * a + b * b)}", "multiply"),
                step(f"BD={fmt_int(d)}", "result"),
            )
            question = spin_question(
                rng,
                f"Rectangle $ABCD$ is cyclic with $AB={fmt_int(a)}$, $BC={fmt_int(b)}$, and $AC={fmt_int(d)}$. {{{{GEOMETRY_FIND_QUERY}}}} diagonal $BD$.",
                f"{{{{GIVEN_IF}}}} rectangle $ABCD$ (which is cyclic) has $AB={fmt_int(a)}$, $BC={fmt_int(b)}$, and diagonal $AC={fmt_int(d)}$, {{{{GEOMETRY_FIND_QUERY}}}} the other diagonal $BD$.",
                f"Cyclic rectangle $ABCD$ has sides $AB={fmt_int(a)}$, $BC={fmt_int(b)}$, and diagonal $AC={fmt_int(d)}$. {{{{GEOMETRY_FIND_QUERY}}}} $BD$.",
            )
            answer = fmt_int(d)
            numeric = float(d)
        else:
            ab, bc, cd, da, ac, bd = rng.choice([
                (39, 52, 56, 33, 65, 60),
                (7, 24, 20, 15, 25, 20),
                (60, 80, 96, 28, 100, 80),
                (600, 800, 960, 280, 1_000, 800),
            ])
            numerator = ab * cd + bc * da
            steps = (
                dsl("given: cyclic(ABCD)", "given"),
                dsl("goal: BD", "goal"),
                dsl("use: ptolemy(ABCD)", "use_theorem"),
                step("AC·BD=AB·CD+BC·DA", "ptolemy"),
                step(f"{fmt_int(ac)}·BD={fmt_int(ab)}·{fmt_int(cd)}+{fmt_int(bc)}·{fmt_int(da)}", "substitute"),
                step(f"{fmt_int(ac)}·BD={fmt_int(numerator)}", "multiply"),
                step(f"BD={fmt_int(bd)}", "result"),
            )
            question = spin_question(
                rng,
                f"In cyclic quadrilateral $ABCD$, $AC={fmt_int(ac)}$, $AB={fmt_int(ab)}$, $BC={fmt_int(bc)}$, $CD={fmt_int(cd)}$, and $DA={fmt_int(da)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} $BD$.",
                f"$ABCD$ is inscribed in a circle with diagonal $AC={fmt_int(ac)}$ and sides $AB={fmt_int(ab)}$, $BC={fmt_int(bc)}$, $CD={fmt_int(cd)}$, $DA={fmt_int(da)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} $BD$.",
                f"For cyclic quadrilateral $ABCD$ with $AC={fmt_int(ac)}$, $AB={fmt_int(ab)}$, $BC={fmt_int(bc)}$, $CD={fmt_int(cd)}$, $DA={fmt_int(da)}$, {{{{GEOMETRY_DETERMINE_QUERY}}}} the remaining diagonal $BD$.",
            )
            answer = fmt_int(bd)
            numeric = float(bd)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("stewart_median_11_9")
class StewartMedianGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.9"

    @property
    def problem_types(self) -> List[str]:
        return [
            "isosceles_median",
            "altitude_construction",
            "recover_base",
            "reject_nonmedian_claim",
            "validate_median_formula",
            "recover_equal_side",
            "reject_impossible_median",
            "midpoint_precondition_branch",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        side, base, median = rng.choice([(13, 10, 12), (25, 14, 24), (50, 28, 48), (500, 280, 480), (1_000, 560, 960)])
        value = 2 * side * side + 2 * side * side - base * base
        if problem_type == "validate_median_formula":
            steps = (
                dsl("given: AB=AC and M midpoint of BC", "given"),
                dsl("goal: validate_median_length", "goal"),
                dsl("use: median_formula_precondition", "use_theorem"),
                step(f"m²=(2·{fmt_int(side)}²+2·{fmt_int(side)}²−{fmt_int(base)}²)/4", "substitute"),
                step(f"m²={fmt_int(median * median)}", "simplify"),
                step(f"m={fmt_int(median)}", "check"),
                step("accept median length", "result"),
            )
            question = spin_question(
                rng,
                f"In isosceles $ABC$, $AB=AC={fmt_int(side)}$, $BC={fmt_int(base)}$, and $M$ is the midpoint. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether $AM={fmt_int(median)}$ is valid.",
                f"{{{{IN_TRIANGLE_ABC}}}} $AB=AC={fmt_int(side)}$ and $BC={fmt_int(base)}$, with $M$ the midpoint of $BC$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the median $AM={fmt_int(median)}$ is valid.",
                f"Isosceles triangle $ABC$ has $AB=AC={fmt_int(side)}$ and base $BC={fmt_int(base)}$, with $M$ its midpoint. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether $AM={fmt_int(median)}$ can be correct.",
            )
            return _problem(question=question, steps=steps, answer="valid median length", stage=self.stage, problem_type=problem_type)

        if problem_type == "recover_equal_side":
            half = base // 2
            steps = (
                dsl("given: isosceles median to base", "given"),
                dsl("goal: equal side", "goal"),
                dsl("use: right_triangle_from_median", "use_theorem"),
                step("AM is perpendicular to BC", "construct_altitude"),
                step(f"BM={fmt_int(half)}", "midpoint"),
                step(f"AB²={fmt_int(median)}²+{fmt_int(half)}²", "pythagorean"),
                step(f"AB={fmt_int(side)}", "result"),
            )
            question = spin_question(
                rng,
                f"An isosceles triangle has base ${fmt_int(base)}$ and median-altitude ${fmt_int(median)}$ to that base. {{{{GEOMETRY_RECOVER_QUERY}}}} the equal side length.",
                f"{{{{GIVEN_IF}}}} an isosceles triangle has base ${fmt_int(base)}$ and the median to that base measures ${fmt_int(median)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} the length of the equal sides.",
                f"A triangle is isosceles with base ${fmt_int(base)}$, and the median-altitude to the base is ${fmt_int(median)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} each equal side.",
            )
            return _problem(question=question, steps=steps, answer=fmt_int(side), stage=self.stage, problem_type=problem_type, numeric_answer=float(side))

        if problem_type == "reject_impossible_median":
            bad = median + side
            steps = (
                dsl("given: claimed isosceles median", "given"),
                dsl("goal: validate_possible_length", "goal"),
                dsl("use: median_length_precondition", "use_theorem"),
                step(f"claimed AM={fmt_int(bad)} but side AB={fmt_int(side)}", "length_check"),
                step("median-altitude would exceed hypotenuse", "precondition_fails"),
                step("right-triangle branch impossible", "reject"),
                step("reject median length", "result"),
            )
            question = spin_question(
                rng,
                f"In isosceles $ABC$, $AB=AC={fmt_int(side)}$ but a median to the base is claimed to be ${fmt_int(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim.",
                f"{{{{IN_TRIANGLE_ABC}}}} $AB=AC={fmt_int(side)}$, and someone claims the median to the base equals ${fmt_int(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether this is possible.",
                f"Isosceles $ABC$ has equal sides ${fmt_int(side)}$, and a median-altitude of ${fmt_int(bad)}$ to the base is asserted. {{{{GEOMETRY_DETERMINE_QUERY}}}} the assertion.",
            )
            return _problem(question=question, steps=steps, answer="reject median length", stage=self.stage, problem_type=problem_type)

        if problem_type == "midpoint_precondition_branch":
            steps = (
                dsl("given: segment AM from vertex A to BC", "given"),
                dsl("goal: validate_median_formula_use", "goal"),
                dsl("use: median_precondition", "use_theorem"),
                step("case: M must be midpoint of BC", "case_split"),
                step(f"BC={fmt_int(base)} so midpoint requires BM=MC={fmt_int(base // 2)}", "midpoint_check"),
                step("precondition verified before Stewart median form", "precondition"),
                step("median formula allowed", "result"),
            )
            question = spin_question(
                rng,
                f"Before using the median formula in $ABC$ with $BC={fmt_int(base)}$, {{{{GEOMETRY_DETERMINE_QUERY}}}} the required condition on $M$.",
                f"{{{{IN_TRIANGLE_ABC}}}} $BC={fmt_int(base)}$, and the median formula is about to be applied at point $M$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the precondition $M$ must satisfy.",
                f"To use the median formula for triangle $ABC$ with $BC={fmt_int(base)}$, {{{{GEOMETRY_DETERMINE_QUERY}}}} what condition point $M$ must meet first.",
            )
            return _problem(question=question, steps=steps, answer="M is midpoint of BC", stage=self.stage, problem_type=problem_type)

        if problem_type == "altitude_construction":
            half = base // 2
            steps = (
                dsl("given: AB=AC and M midpoint of BC", "given"),
                dsl("goal: AM", "goal"),
                dsl("use: altitude_from_isosceles_median", "use_theorem"),
                step("construct AM⊥BC", "construct_altitude"),
                step(f"BM=BC/2={fmt_int(half)}", "midpoint"),
                step(f"AM²={fmt_int(side)}²−{fmt_int(half)}²", "pythagorean"),
                step(f"AM={fmt_int(median)}", "result"),
            )
            question = spin_question(
                rng,
                f"In isosceles $ABC$, $AB=AC={fmt_int(side)}$ and $BC={fmt_int(base)}$. Drop median-altitude $AM$. {{{{GEOMETRY_FIND_QUERY}}}} $AM$.",
                f"{{{{IN_TRIANGLE_ABC}}}} $AB=AC={fmt_int(side)}$ and $BC={fmt_int(base)}$. Dropping the median-altitude $AM$, {{{{GEOMETRY_FIND_QUERY}}}} its length.",
                f"Isosceles triangle $ABC$ has $AB=AC={fmt_int(side)}$ and base $BC={fmt_int(base)}$. {{{{GEOMETRY_FIND_QUERY}}}} the median-altitude $AM$ from $A$.",
            )
            return _problem(question=question, steps=steps, answer=fmt_int(median), stage=self.stage, problem_type=problem_type, numeric_answer=float(median))

        if problem_type == "recover_base":
            steps = (
                dsl("given: isosceles sides and median length", "given"),
                dsl("goal: BC", "goal"),
                dsl("use: median_formula_rearranged", "use_theorem"),
                step("m²=(4s²−a²)/4", "median_formula"),
                step(f"{fmt_int(median)}²=(4·{fmt_int(side)}²−a²)/4", "substitute"),
                step(f"a²=4({fmt_int(side)}²−{fmt_int(median)}²)", "solve"),
                step(f"BC={fmt_int(base)}", "result"),
            )
            question = spin_question(
                rng,
                f"An isosceles triangle has equal sides ${fmt_int(side)}$ and median to the base ${fmt_int(median)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the base.",
                f"{{{{GIVEN_IF}}}} an isosceles triangle has equal sides ${fmt_int(side)}$ and its median to the base is ${fmt_int(median)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} the base length.",
                f"A triangle's equal sides measure ${fmt_int(side)}$ and the median to its base measures ${fmt_int(median)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the base $BC$.",
            )
            return _problem(question=question, steps=steps, answer=fmt_int(base), stage=self.stage, problem_type=problem_type, numeric_answer=float(base))

        if problem_type == "reject_nonmedian_claim":
            off = base // 2 + 1
            steps = (
                dsl("given: claimed median point M on BC", "given"),
                dsl("goal: validate_median_formula", "goal"),
                dsl("use: median_precondition", "use_theorem"),
                step(f"BM={fmt_int(off)}, MC={fmt_int(base - off)}", "split_check"),
                step("BM≠MC", "precondition_fails"),
                step("Stewart median form forbidden", "reject"),
                step("reject median claim", "result"),
            )
            question = spin_question(
                rng,
                f"In $ABC$, a point $M$ on $BC={fmt_int(base)}$ has $BM={fmt_int(off)}$ and $MC={fmt_int(base - off)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether $AM$ is a median.",
                f"{{{{IN_TRIANGLE_ABC}}}} a point $M$ on side $BC={fmt_int(base)}$ splits it into $BM={fmt_int(off)}$ and $MC={fmt_int(base - off)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether $AM$ qualifies as a median.",
                f"On side $BC={fmt_int(base)}$ of triangle $ABC$, a point $M$ gives $BM={fmt_int(off)}$ and $MC={fmt_int(base - off)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether segment $AM$ is a median.",
            )
            return _problem(question=question, steps=steps, answer="reject median claim", stage=self.stage, problem_type=problem_type)

        steps = (
            dsl("given: AB=AC", "given"),
            dsl("goal: AM", "goal"),
            dsl("use: median_formula", "use_theorem"),
            step("m²=(2b²+2c²−a²)/4", "median_formula"),
            step(f"m²=(2·{fmt_int(side)}²+2·{fmt_int(side)}²−{fmt_int(base)}²)/4", "substitute"),
            step(f"m²={fmt_int(value)}/4={fmt_int(median * median)}", "simplify"),
            step(f"m={fmt_int(median)}", "result"),
        )
        question = spin_question(
            rng,
            f"In triangle $ABC$, $AB=AC={fmt_int(side)}$ and $BC={fmt_int(base)}$. {{{{GEOMETRY_FIND_QUERY}}}} median $AM$ to $BC$.",
            f"{{{{IN_TRIANGLE_ABC}}}} $AB=AC={fmt_int(side)}$ and $BC={fmt_int(base)}$. {{{{GEOMETRY_FIND_QUERY}}}} the median $AM$ drawn to $BC$.",
            f"Triangle $ABC$ has $AB=AC={fmt_int(side)}$ and base $BC={fmt_int(base)}$. {{{{GEOMETRY_FIND_QUERY}}}} median $AM$.",
        )
        return _problem(question=question, steps=steps, answer=fmt_int(median), stage=self.stage, problem_type=problem_type, numeric_answer=float(median))


@GeneratorRegistry.register("mass_points_11_10")
class MassPointsGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.10"

    @property
    def problem_types(self) -> List[str]:
        return [
            "cevian_split",
            "recover_masses",
            "balance_check",
            "reject_zero_mass",
            "normalize_masses",
            "recover_side_ratio",
            "reject_unbalanced_ratio",
            "equal_mass_boundary",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        ma, mb, mc = rng.choice([
            (1, 1, 1),
            (2, 3, 5),
            (3, 2, 6),
            (99, 100, 99),
            (100, 99, 100),
        ])
        bd_dc = Fraction(mc, mb)
        ce_ea = Fraction(ma, mc)
        ap_pd = Fraction(mb + mc, ma)
        if problem_type == "normalize_masses":
            scale = rng.choice([2, 3, 10])
            steps = (
                dsl("given: proportional mass assignment", "given"),
                dsl("goal: normalized masses", "goal"),
                dsl("use: mass_points_scale_invariance", "use_theorem"),
                step(f"raw masses={fmt_int(scale * ma)}:{fmt_int(scale * mb)}:{fmt_int(scale * mc)}", "raw_masses"),
                step(f"divide by common scale {fmt_int(scale)}", "normalize"),
                step(f"normalized={fmt_int(ma)}:{fmt_int(mb)}:{fmt_int(mc)}", "result"),
                step("ratios unchanged", "check"),
            )
            question = spin_question(
                rng,
                f"A mass-points setup gives raw masses ${fmt_int(scale * ma)}:{fmt_int(scale * mb)}:{fmt_int(scale * mc)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the normalized mass ratio.",
                f"{{{{GIVEN_IF}}}} a mass-points setup has raw masses ${fmt_int(scale * ma)}:{fmt_int(scale * mb)}:{fmt_int(scale * mc)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} the normalized ratio.",
                f"Raw masses ${fmt_int(scale * ma)}:{fmt_int(scale * mb)}:{fmt_int(scale * mc)}$ are assigned in a mass-points setup. {{{{GEOMETRY_RECOVER_QUERY}}}} their normalized ratio.",
            )
            return _problem(question=question, steps=steps, answer=f"{fmt_int(ma)}:{fmt_int(mb)}:{fmt_int(mc)}", stage=self.stage, problem_type=problem_type)

        if problem_type == "recover_side_ratio":
            steps = (
                dsl("given: vertex masses", "given"),
                dsl("goal: BD/DC", "goal"),
                dsl("use: mass_points_balance", "use_theorem"),
                step(f"m_B={fmt_int(mb)}, m_C={fmt_int(mc)}", "masses"),
                step("BD/DC=m_C/m_B", "balance_BC"),
                step(f"BD/DC={fmt_int(mc)}÷{fmt_int(mb)}", "substitute"),
                step(f"BD/DC={fmt_frac(bd_dc)}", "result"),
            )
            question = spin_question(
                rng,
                f"Masses at $B,C$ are $m_B={fmt_int(mb)}$ and $m_C={fmt_int(mc)}$. {{{{GEOMETRY_FIND_QUERY}}}} $BD/DC$.",
                f"{{{{GIVEN_IF}}}} masses $m_B={fmt_int(mb)}$ and $m_C={fmt_int(mc)}$ are placed at $B$ and $C$, {{{{GEOMETRY_FIND_QUERY}}}} $BD/DC$.",
                f"A mass-points setup assigns $m_B={fmt_int(mb)}$ and $m_C={fmt_int(mc)}$. {{{{GEOMETRY_FIND_QUERY}}}} the ratio $BD/DC$.",
            )
            return _problem(question=question, steps=steps, answer=fmt_frac(bd_dc), stage=self.stage, problem_type=problem_type, numeric_answer=float(bd_dc))

        if problem_type == "reject_unbalanced_ratio":
            bad = bd_dc + 1
            steps = (
                dsl("given: claimed mass-points side ratio", "given"),
                dsl("goal: validate_balance", "goal"),
                dsl("use: mass_points_precondition", "use_theorem"),
                step(f"required BD/DC=m_C/m_B={fmt_frac(bd_dc)}", "required_ratio"),
                step(f"claimed BD/DC={fmt_frac(bad)}", "claimed_ratio"),
                step("balance equation fails", "precondition_fails"),
                step("reject side ratio", "result"),
            )
            question = spin_question(
                rng,
                f"Masses imply $BD/DC={fmt_frac(bd_dc)}$, but a setup claims ${fmt_frac(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the mass-points claim.",
                f"The assigned masses require $BD/DC={fmt_frac(bd_dc)}$, yet a setup asserts $BD/DC={fmt_frac(bad)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the claim balances.",
                f"A mass-points claim gives $BD/DC={fmt_frac(bad)}$ where the masses actually require ${fmt_frac(bd_dc)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim.",
            )
            return _problem(question=question, steps=steps, answer="reject side ratio", stage=self.stage, problem_type=problem_type)

        if problem_type == "equal_mass_boundary":
            steps = (
                dsl("given: equal masses at triangle vertices", "given"),
                dsl("goal: centroid boundary split", "goal"),
                dsl("use: mass_points_boundary_case", "use_theorem"),
                step("m_A=m_B=m_C=1", "equal_masses"),
                step("BD/DC=1 and CE/EA=1", "boundary_ratios"),
                step("all cevians are medians", "construct"),
                step("P is centroid", "result"),
            )
            question = spin_question(
                rng,
                "Equal masses are placed at $A,B,C$. {{GEOMETRY_DETERMINE_QUERY}} the mass-points boundary configuration.",
                "{{IN_TRIANGLE_ABC}} equal masses are placed at each vertex $A,B,C$. {{GEOMETRY_DETERMINE_QUERY}} the resulting mass-points boundary configuration.",
                "A mass-points setup assigns the same mass to $A$, $B$, and $C$. {{GEOMETRY_DETERMINE_QUERY}} what boundary configuration this produces.",
            )
            return _problem(question=question, steps=steps, answer="centroid median split", stage=self.stage, problem_type=problem_type)

        if problem_type == "recover_masses":
            steps = (
                dsl("given: two cevian side ratios", "given"),
                dsl("goal: mass ratio", "goal"),
                dsl("use: mass_points_balance", "use_theorem"),
                step(f"BD/DC=m_C/m_B={fmt_frac(bd_dc)}", "balance_BC"),
                step(f"CE/EA=m_A/m_C={fmt_frac(ce_ea)}", "balance_CA"),
                step(f"m_A:m_B:m_C={fmt_int(ma)}:{fmt_int(mb)}:{fmt_int(mc)}", "assign_masses"),
                step("mass assignment valid", "result"),
            )
            question = spin_question(
                rng,
                f"For cevians meeting at $P$, $BD/DC={fmt_frac(bd_dc)}$ and $CE/EA={fmt_frac(ce_ea)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} a compatible mass ratio.",
                f"{{{{IN_TRIANGLE_ABC}}}} cevians meeting at point $P$ satisfy $BD/DC={fmt_frac(bd_dc)}$ and $CE/EA={fmt_frac(ce_ea)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} a mass ratio compatible with these ratios.",
                f"Two cevians concurrent at $P$ give $BD/DC={fmt_frac(bd_dc)}$ and $CE/EA={fmt_frac(ce_ea)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} vertex masses consistent with this data.",
            )
            return _problem(question=question, steps=steps, answer=f"{fmt_int(ma)}:{fmt_int(mb)}:{fmt_int(mc)}", stage=self.stage, problem_type=problem_type)

        if problem_type == "balance_check":
            steps = (
                dsl("given: assigned vertex masses", "given"),
                dsl("goal: AP/PD", "goal"),
                dsl("use: mass_points_case_split", "use_theorem"),
                step(f"m_D=m_B+m_C={fmt_int(mb + mc)}", "merge_masses"),
                step(f"AP/PD=m_D/m_A", "cevian_balance"),
                step(f"AP/PD={fmt_int(mb + mc)}÷{fmt_int(ma)}", "substitute"),
                step(f"AP/PD={fmt_frac(ap_pd)}", "result"),
            )
            question = spin_question(
                rng,
                f"Masses at $A,B,C$ are ${fmt_int(ma)}:{fmt_int(mb)}:{fmt_int(mc)}$. On cevian $AD$, {{{{GEOMETRY_FIND_QUERY}}}} $AP/PD$.",
                f"{{{{IN_TRIANGLE_ABC}}}} masses ${fmt_int(ma)}:{fmt_int(mb)}:{fmt_int(mc)}$ are assigned to $A,B,C$. {{{{GEOMETRY_FIND_QUERY}}}} $AP/PD$ along cevian $AD$.",
                f"Vertex masses ${fmt_int(ma)}:{fmt_int(mb)}:{fmt_int(mc)}$ are placed at $A,B,C$. {{{{GEOMETRY_FIND_QUERY}}}} the ratio $AP/PD$ on cevian $AD$.",
            )
            return _problem(question=question, steps=steps, answer=fmt_frac(ap_pd), stage=self.stage, problem_type=problem_type, numeric_answer=float(ap_pd))

        if problem_type == "reject_zero_mass":
            steps = (
                dsl("given: proposed masses include zero", "given"),
                dsl("goal: validate_mass_points", "goal"),
                dsl("use: mass_points_precondition", "use_theorem"),
                step("m_A=0", "zero_mass"),
                step("division by m_A would be undefined", "precondition_fails"),
                step("mass-points ratio forbidden", "reject"),
                step("reject mass assignment", "result"),
            )
            question = spin_question(
                rng,
                f"A mass-points setup proposes $m_A=0$, $m_B={fmt_int(mb)}$, $m_C={fmt_int(mc)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether it is usable.",
                f"Masses $m_A=0$, $m_B={fmt_int(mb)}$, $m_C={fmt_int(mc)}$ are proposed for a mass-points argument. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether this assignment can be used.",
                f"A mass assignment gives $m_A=0$ alongside $m_B={fmt_int(mb)}$ and $m_C={fmt_int(mc)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether it is valid.",
            )
            return _problem(question=question, steps=steps, answer="reject mass assignment", stage=self.stage, problem_type=problem_type)

        steps = (
            dsl("given: cevians(AD,BE)", "given"),
            dsl("goal: AP/PD", "goal"),
            dsl("use: mass_points", "use_theorem"),
            step(f"m_A:m_B:m_C={fmt_int(ma)}:{fmt_int(mb)}:{fmt_int(mc)}", "assign_masses"),
            step(f"BD/DC=m_C/m_B={fmt_frac(bd_dc)}", "side_ratio"),
            step(f"CE/EA=m_A/m_C={fmt_frac(ce_ea)}", "side_ratio"),
            step(f"AP/PD=(m_B+m_C)/m_A={fmt_frac(ap_pd)}", "result"),
        )
        question = spin_question(
            rng,
            f"In triangle $ABC$, cevians $AD$ and $BE$ meet at $P$. If $BD/DC={fmt_frac(bd_dc)}$ and $CE/EA={fmt_frac(ce_ea)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $AP/PD$.",
            f"{{{{IN_TRIANGLE_ABC}}}} cevians $AD$ and $BE$ meet at point $P$, with $BD/DC={fmt_frac(bd_dc)}$ and $CE/EA={fmt_frac(ce_ea)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $AP/PD$.",
            f"Cevians $AD$ and $BE$ of triangle $ABC$ concur at $P$. {{{{GIVEN_IF}}}} $BD/DC={fmt_frac(bd_dc)}$ and $CE/EA={fmt_frac(ce_ea)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $AP/PD$.",
        )
        return _problem(question=question, steps=steps, answer=fmt_frac(ap_pd), stage=self.stage, problem_type=problem_type, numeric_answer=float(ap_pd))


@GeneratorRegistry.register("homothety_scale_11_11")
class HomothetyScaleGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.11"

    @property
    def problem_types(self) -> List[str]:
        return [
            "image_distance",
            "preimage_distance",
            "inverse_scale",
            "negative_orientation",
            "reject_zero_radius",
            "identity_scale",
            "compose_scales",
            "reject_unmatched_centers",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        small_r, big_r, pre = rng.choice([
            (1, 1, 100),
            (2, 3, 100),
            (3, 2, 99),
            (99, 100, 99),
            (100, 99, 100),
            (10, 100, 1_000),
        ])
        k = Fraction(big_r, small_r)
        image = k * pre
        if problem_type == "identity_scale":
            steps = (
                dsl("given: homothety(O) with equal radii", "given"),
                dsl("goal: image_distance", "goal"),
                dsl("use: identity_homothety_case", "use_theorem"),
                step("case: R=r so k=1", "case_split"),
                step(f"OX'=1·OX", "identity_scale"),
                step(f"OX'=1·{fmt_int(pre)}", "substitute"),
                step(f"OX'={fmt_int(pre)}", "result"),
            )
            question = spin_question(
                rng,
                f"A homothety centered at $O$ sends a circle to an equal-radius circle, so $k=1$. If $OX={fmt_int(pre)}$, {{{{GEOMETRY_FIND_QUERY}}}} $OX'$.",
                f"A homothety centered at $O$ maps one circle to another of the same radius, giving $k=1$. {{{{GIVEN_IF}}}} $OX={fmt_int(pre)}$, {{{{GEOMETRY_FIND_QUERY}}}} $OX'$.",
                f"Since the two circles in a homothety centered at $O$ share a radius, $k=1$. With $OX={fmt_int(pre)}$, {{{{GEOMETRY_FIND_QUERY}}}} $OX'$.",
            )
            answer = fmt_int(pre)
            numeric = float(pre)
        elif problem_type == "compose_scales":
            k2 = rng.choice([Fraction(2), Fraction(3, 2), Fraction(99, 100), Fraction(100, 99)])
            composed = k * k2
            image2 = composed * pre
            steps = (
                dsl("given: two homotheties with same center", "given"),
                dsl("goal: final distance", "goal"),
                dsl("use: homothety_scale_composition", "use_theorem"),
                step(f"k1={fmt_frac(k)}, k2={fmt_frac(k2)}", "scales"),
                step(f"k_total=k1·k2={fmt_frac(composed)}", "compose"),
                step(f"OX''={fmt_frac(composed)}·{fmt_int(pre)}", "scale_distance"),
                step(f"OX''={fmt_frac(image2)}", "result"),
            )
            question = spin_question(
                rng,
                f"Two homotheties centered at $O$ have scales ${fmt_frac(k)}$ and ${fmt_frac(k2)}$. If $OX={fmt_int(pre)}$, {{{{GEOMETRY_FIND_QUERY}}}} $OX''$.",
                f"{{{{GIVEN_IF}}}} two homotheties share center $O$ with scales ${fmt_frac(k)}$ and ${fmt_frac(k2)}$, and $OX={fmt_int(pre)}$, {{{{GEOMETRY_FIND_QUERY}}}} $OX''$.",
                f"A pair of homotheties centered at $O$ apply scales ${fmt_frac(k)}$ then ${fmt_frac(k2)}$ to a point with $OX={fmt_int(pre)}$. {{{{GEOMETRY_FIND_QUERY}}}} the final distance $OX''$.",
            )
            answer = fmt_frac(image2)
            numeric = float(image2)
        elif problem_type == "reject_unmatched_centers":
            steps = (
                dsl("given: proposed composition of homotheties", "given"),
                dsl("goal: validate_single_scale", "goal"),
                dsl("use: homothety_composition_precondition", "use_theorem"),
                step("centers O and P are distinct", "center_check"),
                step("single center scale formula does not apply", "precondition_fails"),
                step("composition branch must be handled separately", "reject"),
                step("reject single-scale shortcut", "result"),
            )
            question = spin_question(
                rng,
                f"Two homotheties have different centers $O$ and $P$ but are treated as one scale from $O$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the shortcut.",
                f"A composition treats two homotheties with distinct centers $O$ and $P$ as a single scale about $O$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether that shortcut is valid.",
                f"Two homotheties centered at $O$ and $P$ respectively are combined as though they shared one center. {{{{GEOMETRY_DETERMINE_QUERY}}}} the shortcut.",
            )
            answer = "reject single-scale shortcut"
            numeric = None
        elif problem_type == "inverse_scale":
            inverse = Fraction(small_r, big_r)
            steps = (
                dsl("given: homothety(O) maps small circle to big circle", "given"),
                dsl("goal: inverse_scale", "goal"),
                dsl("use: homothety_inverse", "use_theorem"),
                step(f"k={fmt_int(big_r)}/{fmt_int(small_r)}={fmt_frac(k)}", "forward_scale"),
                step("inverse scale=1/k", "inverse_map"),
                step(f"1/k={fmt_frac(inverse)}", "substitute"),
                step(f"k_inverse={fmt_frac(inverse)}", "result"),
            )
            question = spin_question(
                rng,
                f"A homothety centered at $O$ scales radius ${fmt_int(small_r)}$ to ${fmt_int(big_r)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the inverse scale factor.",
                f"{{{{GIVEN_IF}}}} a homothety centered at $O$ sends radius ${fmt_int(small_r)}$ to ${fmt_int(big_r)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} its inverse scale factor.",
                f"A homothety at center $O$ maps radius ${fmt_int(small_r)}$ into radius ${fmt_int(big_r)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the scale factor of the inverse map.",
            )
            answer = fmt_frac(inverse)
            numeric = float(inverse)
        elif problem_type == "negative_orientation":
            negative_image = -image
            steps = (
                dsl("given: homothety(O) with opposite ray image", "given"),
                dsl("goal: signed_OX'", "goal"),
                dsl("use: negative_homothety_scale", "use_theorem"),
                step(f"k=−{fmt_int(big_r)}/{fmt_int(small_r)}=−{fmt_frac(k)}", "negative_scale"),
                step("negative scale reverses orientation through O", "orientation_branch"),
                step(f"OX'=k·OX=−{fmt_frac(k)}·{fmt_int(pre)}", "scale_distance"),
                step(f"signed OX'={fmt_frac(negative_image)}", "result"),
            )
            question = spin_question(
                rng,
                f"A homothety centered at $O$ has negative scale $-{fmt_frac(k)}$ and directed $OX={fmt_int(pre)}$. {{{{GEOMETRY_FIND_QUERY}}}} directed $OX'$.",
                f"{{{{GIVEN_IF}}}} a homothety centered at $O$ carries negative scale $-{fmt_frac(k)}$ and directed distance $OX={fmt_int(pre)}$, {{{{GEOMETRY_FIND_QUERY}}}} the directed image $OX'$.",
                f"A homothety at $O$ with negative scale $-{fmt_frac(k)}$ acts on a point with directed $OX={fmt_int(pre)}$. {{{{GEOMETRY_FIND_QUERY}}}} the directed result $OX'$.",
            )
            answer = fmt_frac(negative_image)
            numeric = float(negative_image)
        elif problem_type == "reject_zero_radius":
            steps = (
                dsl("given: proposed homothety between circles", "given"),
                dsl("goal: validate_scale", "goal"),
                dsl("use: homothety_precondition", "use_theorem"),
                step("source radius r=0", "zero_radius"),
                step("k=R/r would divide by zero", "precondition_fails"),
                step("circle homothety scale undefined", "reject"),
                step("reject homothety data", "result"),
            )
            question = spin_question(
                rng,
                f"A proposed homothety sends a circle of radius $0$ to radius ${fmt_int(big_r)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the scale is defined.",
                f"A homothety is proposed mapping a radius-$0$ circle to one of radius ${fmt_int(big_r)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether its scale factor is well defined.",
                f"Consider a claimed homothety from a degenerate circle (radius $0$) to radius ${fmt_int(big_r)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the scale exists.",
            )
            answer = "reject homothety data"
            numeric = None
        elif problem_type == "preimage_distance":
            steps = (
                dsl("given: homothety(O)", "given"),
                dsl("goal: OX", "goal"),
                dsl("use: homothety_scale", "use_theorem"),
                step("k=R/r", "homothety_scale"),
                step(f"k=R/r={fmt_int(big_r)}/{fmt_int(small_r)}={fmt_frac(k)}", "substitute"),
                step(f"OX'=k·OX={fmt_frac(image)}", "image_relation"),
                step(f"OX={fmt_frac(image)}·{fmt_int(small_r)}/{fmt_int(big_r)}={fmt_int(pre)}", "result"),
            )
            question = spin_question(
                rng,
                f"A homothety centered at $O$ sends radius ${fmt_int(small_r)}$ to radius ${fmt_int(big_r)}$. If $OX'={fmt_frac(image)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $OX$.",
                f"{{{{GIVEN_IF}}}} a homothety centered at $O$ sends radius ${fmt_int(small_r)}$ to radius ${fmt_int(big_r)}$, and the image distance is $OX'={fmt_frac(image)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} the original distance $OX$.",
                f"A homothety at center $O$ maps radius ${fmt_int(small_r)}$ to radius ${fmt_int(big_r)}$, with image $OX'={fmt_frac(image)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the preimage distance $OX$.",
            )
            answer = fmt_int(pre)
            numeric = float(pre)
        else:
            steps = (
                dsl("given: homothety(O)", "given"),
                dsl("goal: OX'", "goal"),
                dsl("use: homothety_scale", "use_theorem"),
                step("k=R/r", "homothety_scale"),
                step(f"k=R/r={fmt_int(big_r)}/{fmt_int(small_r)}={fmt_frac(k)}", "substitute"),
                step(f"OX'=k·OX={fmt_frac(k)}·{fmt_int(pre)}", "scale_distance"),
                step(f"OX'={fmt_frac(image)}", "result"),
            )
            question = spin_question(
                rng,
                f"A homothety centered at $O$ sends radius ${fmt_int(small_r)}$ to radius ${fmt_int(big_r)}$. If $OX={fmt_int(pre)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $OX'$.",
                f"{{{{GIVEN_IF}}}} a homothety centered at $O$ sends radius ${fmt_int(small_r)}$ to radius ${fmt_int(big_r)}$, and $OX={fmt_int(pre)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $OX'$.",
                f"A homothety at center $O$ maps radius ${fmt_int(small_r)}$ to radius ${fmt_int(big_r)}$. Given $OX={fmt_int(pre)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} the image distance $OX'$.",
            )
            answer = fmt_frac(image)
            numeric = float(image)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("inversion_power_11_12")
class InversionPowerGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.12"

    @property
    def problem_types(self) -> List[str]:
        return [
            "image_distance",
            "radius_from_pair",
            "fixed_point",
            "reject_zero_center",
            "radius_variant",
            "recover_preimage",
            "inside_outside_case",
            "reject_negative_radius",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        radius, op, image = rng.choice([(10, 4, 25), (30, 9, 100), (100, 25, 400), (100, 100, 100), (1_000, 100, 10_000)])
        if problem_type == "recover_preimage":
            steps = (
                dsl("given: inversion(O,R), image distance", "given"),
                dsl("goal: OP", "goal"),
                dsl("use: inversion_power", "use_theorem"),
                step("OP·OP'=R²", "inversion"),
                step(f"OP·{fmt_int(image)}={fmt_int(radius)}²", "substitute"),
                step(f"OP={fmt_int(radius * radius)}/{fmt_int(image)}", "divide"),
                step(f"OP={fmt_int(op)}", "result"),
            )
            question = spin_question(
                rng,
                f"Under inversion radius $R={fmt_int(radius)}$, the image distance is $OP'={fmt_int(image)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $OP$.",
                f"{{{{GIVEN_IF}}}} an inversion has radius $R={fmt_int(radius)}$ and the image distance is $OP'={fmt_int(image)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} the original distance $OP$.",
                f"An inversion of radius $R={fmt_int(radius)}$ sends a point to image distance $OP'={fmt_int(image)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the preimage distance $OP$.",
            )
            answer = fmt_int(op)
            numeric = float(op)
        elif problem_type == "inside_outside_case":
            relation = "inside" if op < radius else "on"
            target = "outside" if op < radius else "fixed"
            steps = (
                dsl("given: inversion(O,R)", "given"),
                dsl("goal: classify_image_distance", "goal"),
                dsl("use: inversion_inside_outside_case", "use_theorem"),
                step(f"case: P is {relation} the inversion circle", "case_split"),
                step(f"OP={fmt_int(op)}, R={fmt_int(radius)}", "compare_radius"),
                step(f"OP'={fmt_int(image)}", "inversion_power"),
                step(f"P' is {target}", "result"),
            )
            question = spin_question(
                rng,
                f"For inversion radius ${fmt_int(radius)}$, point $P$ has $OP={fmt_int(op)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether its image is inside, outside, or fixed.",
                f"{{{{GIVEN_IF}}}} an inversion has radius ${fmt_int(radius)}$ and point $P$ satisfies $OP={fmt_int(op)}$, {{{{GEOMETRY_DETERMINE_QUERY}}}} whether $P'$ lands inside, outside, or on the circle.",
                f"Point $P$ has $OP={fmt_int(op)}$ under an inversion of radius ${fmt_int(radius)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the location of its image relative to the circle.",
            )
            answer = f"P' is {target}"
            numeric = None
        elif problem_type == "reject_negative_radius":
            steps = (
                dsl("given: proposed inversion radius", "given"),
                dsl("goal: validate_inversion", "goal"),
                dsl("use: inversion_precondition", "use_theorem"),
                step(f"R=−{fmt_int(radius)}", "negative_radius"),
                step("inversion radius must be positive", "precondition_fails"),
                step("power radius branch invalid", "reject"),
                step("reject inversion radius", "result"),
            )
            question = spin_question(
                rng,
                f"An inversion is proposed with radius $-{fmt_int(radius)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the radius is valid.",
                f"A proposed inversion uses radius $-{fmt_int(radius)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether such a radius is admissible.",
                f"Someone defines an inversion with radius $-{fmt_int(radius)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the definition is valid.",
            )
            answer = "reject inversion radius"
            numeric = None
        elif problem_type == "fixed_point":
            steps = (
                dsl("given: inversion(O,R), OP=R", "given"),
                dsl("goal: image(P)", "goal"),
                dsl("use: inversion_fixed_point", "use_theorem"),
                step("OP·OP'=R²", "inversion"),
                step(f"{fmt_int(radius)}·OP'={fmt_int(radius)}²", "substitute"),
                step(f"OP'={fmt_int(radius)}=OP", "fixed_point"),
                step("P'=P", "result"),
            )
            question = spin_question(
                rng,
                f"In inversion centered at $O$ with radius ${fmt_int(radius)}$, point $P$ satisfies $OP={fmt_int(radius)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the image of $P$.",
                f"{{{{GIVEN_IF}}}} an inversion centered at $O$ has radius ${fmt_int(radius)}$ and $OP={fmt_int(radius)}$, {{{{GEOMETRY_DETERMINE_QUERY}}}} where the image $P'$ lands.",
                f"An inversion at center $O$ with radius ${fmt_int(radius)}$ acts on a point $P$ where $OP={fmt_int(radius)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the image of $P$.",
            )
            answer = "P'=P"
            numeric = None
        elif problem_type == "reject_zero_center":
            steps = (
                dsl("given: inversion(O,R), P=O", "given"),
                dsl("goal: validate_image", "goal"),
                dsl("use: inversion_precondition", "use_theorem"),
                step("OP=0", "zero_distance"),
                step("OP·OP'=R² has no finite OP'", "precondition_fails"),
                step("center has no inverse point", "reject"),
                step("reject inversion image", "result"),
            )
            question = spin_question(
                rng,
                f"An inversion centered at $O$ has radius ${fmt_int(radius)}$, and $P=O$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether $P'$ is finite.",
                f"{{{{GIVEN_IF}}}} an inversion is centered at $O$ with radius ${fmt_int(radius)}$ and $P$ coincides with $O$, {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the image $P'$ is finite.",
                f"Point $P$ coincides with the center $O$ of an inversion of radius ${fmt_int(radius)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether $P'$ exists as a finite point.",
            )
            answer = "reject inversion image"
            numeric = None
        elif problem_type == "radius_variant":
            new_radius = rng.choice([20, 60, 200, 1_000])
            new_op = rng.choice([4, 10, 25, 100])
            new_image = Fraction(new_radius * new_radius, new_op)
            steps = (
                dsl("given: inversion radius variant", "given"),
                dsl("goal: OP'", "goal"),
                dsl("use: inversion_power", "use_theorem"),
                step("OP·OP'=R²", "inversion"),
                step(f"{fmt_int(new_op)}·OP'={fmt_int(new_radius)}²", "substitute"),
                step(f"OP'={fmt_int(new_radius * new_radius)}/{fmt_int(new_op)}", "divide"),
                step(f"OP'={fmt_frac(new_image)}", "result"),
            )
            question = spin_question(
                rng,
                f"For inversion radius $R={fmt_int(new_radius)}$ and $OP={fmt_int(new_op)}$, {{{{GEOMETRY_FIND_QUERY}}}} $OP'$.",
                f"{{{{GIVEN_IF}}}} an inversion has radius $R={fmt_int(new_radius)}$ and $OP={fmt_int(new_op)}$, {{{{GEOMETRY_FIND_QUERY}}}} the image distance $OP'$.",
                f"An inversion of radius $R={fmt_int(new_radius)}$ acts on a point with $OP={fmt_int(new_op)}$. {{{{GEOMETRY_FIND_QUERY}}}} $OP'$.",
            )
            answer = fmt_frac(new_image)
            numeric = float(new_image)
        elif problem_type == "radius_from_pair":
            steps = (
                dsl("given: inverse(P)=P'", "given"),
                dsl("goal: R", "goal"),
                dsl("use: inversion_power", "use_theorem"),
                step("OP·OP'=R²", "inversion"),
                step(f"{fmt_int(op)}·{fmt_int(image)}=R²", "substitute"),
                step(f"R²={fmt_int(radius * radius)}", "multiply"),
                step(f"R={fmt_int(radius)}", "result"),
            )
            question = spin_question(
                rng,
                f"Under inversion centered at $O$, $P$ maps to $P'$. If $OP={fmt_int(op)}$ and $OP'={fmt_int(image)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} radius $R$.",
                f"{{{{GIVEN_IF}}}} an inversion centered at $O$ maps $P$ to $P'$ with $OP={fmt_int(op)}$ and $OP'={fmt_int(image)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} the radius $R$.",
                f"An inversion centered at $O$ sends $P$ to $P'$, where $OP={fmt_int(op)}$ and $OP'={fmt_int(image)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} its radius $R$.",
            )
            answer = fmt_int(radius)
            numeric = float(radius)
        else:
            steps = (
                dsl("given: inverse(P)=P'", "given"),
                dsl("goal: OP'", "goal"),
                dsl("use: inversion_power", "use_theorem"),
                step("OP·OP'=R²", "inversion"),
                step(f"{fmt_int(op)}·OP'={fmt_int(radius)}²", "substitute"),
                step(f"{fmt_int(op)}·OP'={fmt_int(radius * radius)}", "square"),
                step(f"OP'={fmt_int(image)}", "result"),
            )
            question = spin_question(
                rng,
                f"An inversion centered at $O$ has radius $R={fmt_int(radius)}$. If $OP={fmt_int(op)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $OP'$.",
                f"{{{{GIVEN_IF}}}} an inversion centered at $O$ has radius $R={fmt_int(radius)}$ and $OP={fmt_int(op)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} the image distance $OP'$.",
                f"An inversion at center $O$ with radius $R={fmt_int(radius)}$ acts on a point where $OP={fmt_int(op)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $OP'$.",
            )
            answer = fmt_int(image)
            numeric = float(image)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("angle_bisector_ratio_11_13")
class AngleBisectorRatioGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.13"

    @property
    def problem_types(self) -> List[str]:
        return [
            "split_side",
            "recover_total",
            "bisector_valid_check",
            "reject_ratio_mismatch",
            "recover_side_ratio",
            "construct_bisector",
            "external_bisector_branch",
            "reject_zero_side",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        m, n, q = rng.choice([(1, 1, 100), (2, 3, 99), (3, 2, 100), (99, 100, 10), (100, 99, 10), (9, 10, 100)])
        ab = m * q
        ac = n * q
        bc = (m + n) * q
        bd = ab
        dc = ac
        if problem_type == "recover_side_ratio":
            steps = (
                dsl("given: angle_bisector(AD)", "given"),
                dsl("goal: AB/AC", "goal"),
                dsl("use: angle_bisector_theorem", "use_theorem"),
                step(f"BD/DC={fmt_int(bd)}/{fmt_int(dc)}", "split_ratio"),
                step("AB/AC=BD/DC", "bisector_ratio"),
                step(f"AB/AC={fmt_int(m)}/{fmt_int(n)}", "reduce"),
                step(f"AB:AC={fmt_int(m)}:{fmt_int(n)}", "result"),
            )
            question = spin_question(
                rng,
                f"Angle bisector $AD$ cuts $BC$ with $BD={fmt_int(bd)}$ and $DC={fmt_int(dc)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $AB:AC$.",
                f"{{{{GIVEN_IF}}}} angle bisector $AD$ divides $BC$ into $BD={fmt_int(bd)}$ and $DC={fmt_int(dc)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} the side ratio $AB:AC$.",
                f"$AD$ bisects angle $A$ and meets $BC$ so that $BD={fmt_int(bd)}$ and $DC={fmt_int(dc)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $AB:AC$.",
            )
            return _problem(question=question, steps=steps, answer=f"{fmt_int(m)}:{fmt_int(n)}", stage=self.stage, problem_type=problem_type)

        if problem_type == "construct_bisector":
            steps = (
                dsl("given: target side split ratio", "given"),
                dsl("goal: construct AD", "goal"),
                dsl("use: angle_bisector_converse", "use_theorem"),
                step(f"target BD:DC={fmt_int(m)}:{fmt_int(n)}", "target_ratio"),
                step(f"AB:AC={fmt_int(m)}:{fmt_int(n)}", "side_ratio"),
                step("ratios match, construct angle bisector", "construct"),
                step("AD bisects angle A", "result"),
            )
            question = spin_question(
                rng,
                f"In $ABC$, $AB:AC={fmt_int(m)}:{fmt_int(n)}$ and $D$ should split $BC$ the same way. {{{{GEOMETRY_DETERMINE_QUERY}}}} the construction from $A$.",
                f"{{{{IN_TRIANGLE_ABC}}}} $AB:AC={fmt_int(m)}:{fmt_int(n)}$, and point $D$ must split $BC$ in this same ratio. {{{{GEOMETRY_DETERMINE_QUERY}}}} what construction from $A$ achieves this.",
                f"Triangle $ABC$ has $AB:AC={fmt_int(m)}:{fmt_int(n)}$, and $D$ on $BC$ must match that ratio. {{{{GEOMETRY_DETERMINE_QUERY}}}} the construction needed from vertex $A$.",
            )
            return _problem(question=question, steps=steps, answer="construct angle bisector AD", stage=self.stage, problem_type=problem_type)

        if problem_type == "external_bisector_branch":
            steps = (
                dsl("given: external angle bisector at A", "given"),
                dsl("goal: directed side ratio", "goal"),
                dsl("use: external_angle_bisector_theorem", "use_theorem"),
                step("case: D lies on extension of BC", "case_split"),
                step(f"directed BD/DC=−AB/AC", "negative_branch"),
                step(f"|BD/DC|={fmt_int(m)}/{fmt_int(n)}", "magnitude"),
                step(f"directed ratio=−{fmt_int(m)}/{fmt_int(n)}", "result"),
            )
            question = spin_question(
                rng,
                f"An external angle bisector from $A$ meets the extension of $BC$ and $AB:AC={fmt_int(m)}:{fmt_int(n)}$. {{{{GEOMETRY_FIND_QUERY}}}} the directed ratio $BD/DC$.",
                f"{{{{GIVEN_IF}}}} the external bisector of angle $A$ meets the extension of $BC$, and $AB:AC={fmt_int(m)}:{fmt_int(n)}$, {{{{GEOMETRY_FIND_QUERY}}}} the directed ratio $BD/DC$.",
                f"The external angle bisector at $A$ crosses line $BC$ beyond the segment, with $AB:AC={fmt_int(m)}:{fmt_int(n)}$. {{{{GEOMETRY_FIND_QUERY}}}} the directed ratio $BD/DC$.",
            )
            return _problem(question=question, steps=steps, answer=f"−{fmt_int(m)}/{fmt_int(n)}", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_zero_side":
            steps = (
                dsl("given: claimed angle-bisector ratio", "given"),
                dsl("goal: validate_side_lengths", "goal"),
                dsl("use: angle_bisector_precondition", "use_theorem"),
                step("AC=0", "zero_side"),
                step("AB/AC is undefined", "precondition_fails"),
                step("angle-bisector ratio forbidden", "reject"),
                step("reject side data", "result"),
            )
            question = spin_question(
                rng,
                f"A claimed angle-bisector setup has $AB={fmt_int(ab)}$ and $AC=0$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the ratio theorem applies.",
                f"An angle-bisector configuration claims $AB={fmt_int(ab)}$ while $AC=0$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the ratio theorem can be applied.",
                f"Suppose $AB={fmt_int(ab)}$ but side $AC$ degenerates to $0$ in a claimed bisector setup. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the theorem still applies.",
            )
            return _problem(question=question, steps=steps, answer="reject side data", stage=self.stage, problem_type=problem_type)

        if problem_type == "recover_total":
            steps = (
                dsl("given: angle_bisector(AD), ratio and one scale", "given"),
                dsl("goal: BC", "goal"),
                dsl("use: angle_bisector_theorem", "use_theorem"),
                step(f"BD:DC=AB:AC={fmt_int(m)}:{fmt_int(n)}", "ratio"),
                step(f"q={fmt_int(q)}", "scale"),
                step(f"BC=({fmt_int(m)}+{fmt_int(n)})q", "total"),
                step(f"BC={fmt_int(bc)}", "result"),
            )
            question = spin_question(
                rng,
                f"An angle bisector cuts $BC$ in ratio ${fmt_int(m)}:{fmt_int(n)}$ with scale $q={fmt_int(q)}$. {{{{GEOMETRY_FIND_QUERY}}}} $BC$.",
                f"{{{{GIVEN_IF}}}} an angle bisector splits $BC$ in ratio ${fmt_int(m)}:{fmt_int(n)}$ with scale factor $q={fmt_int(q)}$, {{{{GEOMETRY_FIND_QUERY}}}} the full length $BC$.",
                f"An angle bisector divides side $BC$ in the ratio ${fmt_int(m)}:{fmt_int(n)}$, and the unit scale is $q={fmt_int(q)}$. {{{{GEOMETRY_FIND_QUERY}}}} $BC$.",
            )
            return _problem(question=question, steps=steps, answer=fmt_int(bc), stage=self.stage, problem_type=problem_type, numeric_answer=float(bc))

        if problem_type == "bisector_valid_check":
            steps = (
                dsl("given: candidate angle_bisector split", "given"),
                dsl("goal: validate split", "goal"),
                dsl("use: angle_bisector_precondition", "use_theorem"),
                step(f"BD/DC={fmt_int(bd)}/{fmt_int(dc)}={fmt_int(m)}/{fmt_int(n)}", "split_ratio"),
                step(f"AB/AC={fmt_int(ab)}/{fmt_int(ac)}={fmt_int(m)}/{fmt_int(n)}", "side_ratio"),
                step("ratios equal", "check"),
                step("accept angle bisector", "result"),
            )
            question = spin_question(
                rng,
                f"$AD$ cuts $BC$ into $BD={fmt_int(bd)}$, $DC={fmt_int(dc)}$ while $AB={fmt_int(ab)}$, $AC={fmt_int(ac)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the split matches an angle bisector.",
                f"{{{{IN_TRIANGLE_ABC}}}} $AB={fmt_int(ab)}$, $AC={fmt_int(ac)}$, and a segment $AD$ splits $BC$ into $BD={fmt_int(bd)}$, $DC={fmt_int(dc)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether $AD$ could be the angle bisector from $A$.",
                f"Segment $AD$ divides $BC$ into $BD={fmt_int(bd)}$ and $DC={fmt_int(dc)}$, with $AB={fmt_int(ab)}$ and $AC={fmt_int(ac)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether this split is consistent with an angle bisector.",
            )
            return _problem(question=question, steps=steps, answer="valid split", stage=self.stage, problem_type=problem_type)

        if problem_type == "reject_ratio_mismatch":
            bad = bd + q
            steps = (
                dsl("given: claimed angle_bisector split", "given"),
                dsl("goal: accept_or_reject", "goal"),
                dsl("use: angle_bisector_precondition", "use_theorem"),
                step(f"BD/DC={fmt_int(bad)}/{fmt_int(dc)}", "split_ratio"),
                step(f"AB/AC={fmt_int(ab)}/{fmt_int(ac)}", "side_ratio"),
                step("ratios unequal", "precondition_fails"),
                step("reject split", "result"),
            )
            question = spin_question(
                rng,
                f"A claimed angle bisector has $AB={fmt_int(ab)}$, $AC={fmt_int(ac)}$, $BD={fmt_int(bad)}$, and $DC={fmt_int(dc)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim.",
                f"$AD$ is asserted to bisect angle $A$ where $AB={fmt_int(ab)}$, $AC={fmt_int(ac)}$, $BD={fmt_int(bad)}$, and $DC={fmt_int(dc)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} whether the assertion holds.",
                f"With $AB={fmt_int(ab)}$, $AC={fmt_int(ac)}$, and $D$ splitting $BC$ into $BD={fmt_int(bad)}$, $DC={fmt_int(dc)}$, $AD$ is claimed to be an angle bisector. {{{{GEOMETRY_DETERMINE_QUERY}}}} the claim.",
            )
            return _problem(question=question, steps=steps, answer="reject split", stage=self.stage, problem_type=problem_type)

        steps = (
            dsl("given: angle_bisector(AD)", "given"),
            dsl("goal: BD,DC", "goal"),
            dsl("use: angle_bisector_theorem", "use_theorem"),
            step("BD/DC=AB/AC", "angle_bisector"),
            step(f"BD/DC={fmt_int(ab)}/{fmt_int(ac)}={fmt_int(m)}/{fmt_int(n)}", "substitute"),
            step(f"BC=BD+DC=({fmt_int(m)}+{fmt_int(n)})q={fmt_int(bc)}", "total"),
            step(f"BD={fmt_int(bd)}, DC={fmt_int(dc)}", "result"),
        )
        question = spin_question(
            rng,
            f"In triangle $ABC$, angle bisector $AD$ hits $BC$. If $AB={fmt_int(ab)}$, $AC={fmt_int(ac)}$, and $BC={fmt_int(bc)}$, {{{{GEOMETRY_RECOVER_QUERY}}}} $BD,DC$.",
            f"{{{{IN_TRIANGLE_ABC}}}} angle bisector $AD$ meets $BC$, with $AB={fmt_int(ab)}$, $AC={fmt_int(ac)}$, and $BC={fmt_int(bc)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} the segments $BD$ and $DC$.",
            f"Angle bisector $AD$ of triangle $ABC$ hits side $BC$, given $AB={fmt_int(ab)}$, $AC={fmt_int(ac)}$, $BC={fmt_int(bc)}$. {{{{GEOMETRY_RECOVER_QUERY}}}} $BD,DC$.",
        )
        answer = f"{fmt_int(bd)}, {fmt_int(dc)}"
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("auxiliary_construction_discovery_11_15")
class AuxiliaryConstructionDiscoveryGenerator(_SynthesisBase):
    @property
    def stage(self) -> str:
        return "11.15"

    @property
    def problem_types(self) -> List[str]:
        return [
            "median_parallel_witness",
            "angle_chase_parallel_witness",
            "circumcircle_witness",
            "altitude_witness",
            "reject_wrong_construction",
            "perpendicular_bisector_witness",
            "angle_bisector_witness",
            "reject_unneeded_circle",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "perpendicular_bisector_witness":
            length = rng.choice([9, 10, 99, 100, 999, 1_000])
            steps = (
                dsl("given: auxiliary(construct(perpendicular_bisector_BC))", "given"),
                dsl("goal: expose_equal_distances", "goal"),
                dsl("use: auxiliary_construction_witness", "use_theorem"),
                dsl("fact: constructed(line through midpoint of BC perpendicular BC)", "fact"),
                dsl("check: witness_preserves_equidistant_predicate", "check"),
                step(f"construct(perpendicular bisector) ⇒ PB=PC={fmt_int(length)}", "result"),
            )
            question = spin_question(
                rng,
                f"A proof needs a point equidistant from $B$ and $C$. If the distance is ${fmt_int(length)}$, {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction.",
                f"{{{{GIVEN_IF}}}} a proof needs a point equidistant from $B$ and $C$ at distance ${fmt_int(length)}$, {{{{GEOMETRY_DETERMINE_QUERY}}}} which auxiliary construction supplies it.",
                f"A synthesis argument requires a point with equal distance ${fmt_int(length)}$ to both $B$ and $C$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction that produces it.",
            )
            answer = "construct perpendicular bisector of BC"
        elif problem_type == "angle_bisector_witness":
            ratio = rng.choice([Fraction(1), Fraction(2, 3), Fraction(3, 2), Fraction(99, 100)])
            steps = (
                dsl("given: auxiliary(construct(angle_bisector_AD))", "given"),
                dsl("goal: expose_side_ratio", "goal"),
                dsl("use: auxiliary_construction_witness", "use_theorem"),
                dsl("fact: constructed(AD bisects angle A)", "fact"),
                dsl("check: witness_preserves_angle_bisector_predicate", "check"),
                step(f"construct(angle bisector AD) ⇒ BD/DC=AB/AC={fmt_frac(ratio)}", "result"),
            )
            question = spin_question(
                rng,
                f"A synthesis proof needs the angle-bisector side ratio $BD/DC={fmt_frac(ratio)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction.",
                f"{{{{GIVEN_IF}}}} a synthesis proof needs the side ratio $BD/DC={fmt_frac(ratio)}$ that an angle bisector gives, {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction to use.",
                f"A proof step requires the ratio $BD/DC={fmt_frac(ratio)}$ that follows from bisecting angle $A$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction needed.",
            )
            answer = "construct angle bisector from A"
        elif problem_type == "reject_unneeded_circle":
            steps = (
                dsl("given: proposed auxiliary(construct(circumcircle_ABC))", "given"),
                dsl("goal: validate_auxiliary_witness", "goal"),
                dsl("use: auxiliary_construction_precondition", "use_theorem"),
                dsl("fact: target predicate requires parallel angle transfer", "fact"),
                dsl("check: circle_witness_does_not_preserve_parallel_predicate", "precondition_fails"),
                step("reject circle construction for this branch", "result"),
            )
            question = spin_question(
                rng,
                "A proof needs a parallel angle transfer, but the proposed auxiliary step constructs the circumcircle of $ABC$. {{GEOMETRY_DETERMINE_QUERY}} the construction.",
                "A parallel angle transfer is required, yet the proposed auxiliary step is the circumcircle of $ABC$. {{GEOMETRY_DETERMINE_QUERY}} whether this construction serves the goal.",
                "The goal calls for a parallel-line angle transfer, but circumcircle$(ABC)$ is offered as the auxiliary construction. {{GEOMETRY_DETERMINE_QUERY}} the construction.",
            )
            answer = "reject unneeded circle construction"
        elif problem_type == "circumcircle_witness":
            angle = rng.choice([30, 45, 60, 90, 99, 100])
            steps = (
                dsl("given: auxiliary(construct(circumcircle_ABC)), angle data", "given"),
                dsl("goal: expose_cyclic_angle", "goal"),
                dsl("use: auxiliary_construction_witness", "use_theorem"),
                dsl("fact: constructed(circle through A,B,C)", "fact"),
                dsl("check: witness_preserves_cyclic_predicate", "check"),
                step(f"construct(circumcircle ABC) ⇒ equal inscribed angles={fmt_int(angle)}°", "result"),
            )
            question = spin_question(
                rng,
                f"A synthesis proof needs a cyclic angle relation from triangle $ABC$ with angle ${fmt_int(angle)}°$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction.",
                f"{{{{IN_TRIANGLE_ABC}}}} angle ${fmt_int(angle)}°$ is known, and a proof needs a cyclic angle relation. {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction that exposes it.",
                f"A synthesis argument needs an inscribed-angle relation in triangle $ABC$, where one angle is ${fmt_int(angle)}°$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction to use.",
            )
            answer = "construct circumcircle of ABC"
        elif problem_type == "altitude_witness":
            length = rng.choice([9, 10, 99, 100, 999, 1_000])
            steps = (
                dsl("given: auxiliary(construct(altitude_A_to_BC)), area target", "given"),
                dsl("goal: expose_height", "goal"),
                dsl("use: auxiliary_construction_witness", "use_theorem"),
                dsl("fact: constructed(H on BC with AH perpendicular BC)", "fact"),
                dsl("check: witness_preserves_perpendicular_predicate", "check"),
                step(f"construct(altitude AH) ⇒ height AH={fmt_int(length)}", "result"),
            )
            question = spin_question(
                rng,
                f"A proof needs the height from $A$ to side $BC$ to compute area. If the height is ${fmt_int(length)}$, {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction.",
                f"{{{{GIVEN_IF}}}} a proof needs the height from $A$ to $BC$ (equal to ${fmt_int(length)}$) to compute an area, {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction that provides it.",
                f"To compute an area, a proof needs the perpendicular height ${fmt_int(length)}$ from $A$ down to $BC$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction required.",
            )
            answer = "construct altitude from A to BC"
        elif problem_type == "reject_wrong_construction":
            steps = (
                dsl("given: proposed auxiliary(construct(random_point_P))", "given"),
                dsl("goal: validate_auxiliary_witness", "goal"),
                dsl("use: auxiliary_construction_precondition", "use_theorem"),
                dsl("fact: target predicate requires midpoint or parallel", "fact"),
                dsl("check: random_point_preserves_no_required_predicate", "precondition_fails"),
                step("reject construction; no usable witness", "result"),
            )
            question = spin_question(
                rng,
                "A proof needs a midpoint or a parallel line, but the proposed auxiliary step constructs an arbitrary point $P$. {{GEOMETRY_DETERMINE_QUERY}} the construction.",
                "The proof requires either a midpoint or a parallel line, yet an arbitrary point $P$ is proposed as the auxiliary construction. {{GEOMETRY_DETERMINE_QUERY}} whether it serves the goal.",
                "An arbitrary point $P$ is offered as the auxiliary construction, though the proof calls for a midpoint or a parallel line. {{GEOMETRY_DETERMINE_QUERY}} the construction.",
            )
            answer = "reject wrong construction"
        elif problem_type == "angle_chase_parallel_witness":
            angle = rng.choice([30, 45, 60, 90, 99, 100])
            steps = (
                dsl("given: auxiliary(construct(line_l_through_A_parallel_BC)), angle(ABC)=x", "given"),
                dsl("goal: transfer_angle_to_parallel_line", "goal"),
                dsl("use: auxiliary_construction_witness", "use_theorem"),
                dsl("fact: constructed(line_l through A parallel BC)", "fact"),
                dsl("check: witness_preserves_parallel_angle_predicate", "check"),
                step(f"construct(line_l through A parallel BC) ⇒ angle(line_l,AB)=angle(ABC)={fmt_int(angle)}°", "result"),
            )
            question = spin_question(
                rng,
                f"An angle chase in triangle $ABC$ needs a parallel through $A$ to reuse $\\angle ABC={fmt_int(angle)}°$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction.",
                f"{{{{IN_TRIANGLE_ABC}}}} an angle chase needs to transfer $\\angle ABC={fmt_int(angle)}°$ through a line parallel to $BC$ at $A$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction.",
                f"To reuse $\\angle ABC={fmt_int(angle)}°$ elsewhere in the figure, an angle chase needs a parallel through vertex $A$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction.",
            )
            answer = "construct line through A parallel BC"
        else:
            length = rng.choice([9, 10, 99, 100, 999, 1_000])
            steps = (
                dsl("given: auxiliary(construct(midpoint_M_on_BC)), BC known", "given"),
                dsl("goal: expose_median_AM", "goal"),
                dsl("use: auxiliary_construction_witness", "use_theorem"),
                dsl("fact: constructed(M on BC with BM=MC)", "fact"),
                dsl("check: witness_preserves_midpoint_predicate", "check"),
                step(f"construct(M on BC with BM=MC) ⇒ BM=MC={fmt_int(length)}", "result"),
            )
            question = spin_question(
                rng,
                f"A synthesis proof in triangle $ABC$ needs median $AM$ but only side $BC$ is named. If each half should be ${fmt_int(length)}$, {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction.",
                f"{{{{IN_TRIANGLE_ABC}}}} only side $BC$ is named, yet the proof needs median $AM$, with each half equal to ${fmt_int(length)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction.",
                f"A proof references median $AM$ of triangle $ABC$, though only $BC$ is given; each half should measure ${fmt_int(length)}$. {{{{GEOMETRY_DETERMINE_QUERY}}}} the auxiliary construction.",
            )
            answer = "construct midpoint M on BC"
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)
