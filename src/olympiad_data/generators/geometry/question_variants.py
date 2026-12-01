"""Question-template variants and active generator for geometry theorem recognition."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.geometry.strategy_common import canonical_dsl as dsl
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "TheoremRecognitionGenerator",
    "TheoremQuestionVariant",
    "all_theorem_question_templates",
    "all_theorem_question_variants",
    "templates_for_theorem",
    "theorem_keys",
    "variants_for_theorem",
]


@dataclass(frozen=True)
class TheoremQuestionVariant:
    """A clean prompt template for recognizing a geometry theorem."""

    theorem_key: str
    theorem_name: str
    trace_given: str
    trace_use: str
    trace_fact: str
    template: str


THEOREM_RECOGNITION_VARIANTS: tuple[TheoremQuestionVariant, ...] = (
    TheoremQuestionVariant(
        theorem_key="cyclic_quadrilateral_opposite_angles",
        theorem_name="cyclic quadrilateral opposite angles",
        trace_given="quadrilateral(ABCD),opposite_angles_supplementary",
        trace_use="converse_cyclic_quadrilateral",
        trace_fact="angle(A)+angle(C)=180°,angle(B)+angle(D)=180°",
        template=(
            "In quadrilateral $ABCD$, opposite angle sums are "
            "$\\angle A+\\angle C=180^\\circ$ and "
            "$\\angle B+\\angle D=180^\\circ$. "
            "{{GEOMETRY_DETERMINE_QUERY}} the circle theorem this condition recognizes."
        ),
    ),
    TheoremQuestionVariant(
        theorem_key="cyclic_quadrilateral_opposite_angles",
        theorem_name="cyclic quadrilateral opposite angles",
        trace_given="quadrilateral(ABCD),opposite_angles_supplementary",
        trace_use="converse_cyclic_quadrilateral",
        trace_fact="opposite_angles_supplementary",
        template=(
            "A quadrilateral has one pair of opposite angles supplementary. "
            "{{GEOMETRY_DETERMINE_QUERY}} which theorem certifies that the four "
            "vertices can lie on one circle."
        ),
    ),
    TheoremQuestionVariant(
        theorem_key="radical_axis_equal_powers",
        theorem_name="radical axis by equal powers",
        trace_given="Pow_omega1(P)=Pow_omega2(P)",
        trace_use="radical_axis_equal_power",
        trace_fact="equal_powers_locus=line",
        template=(
            "Point $P$ has equal powers with respect to two circles, "
            "$\\operatorname{Pow}_{\\omega_1}(P)=\\operatorname{Pow}_{\\omega_2}(P)$. "
            "{{GEOMETRY_DETERMINE_QUERY}} the theorem or locus being recognized."
        ),
    ),
    TheoremQuestionVariant(
        theorem_key="radical_axis_equal_powers",
        theorem_name="radical axis by equal powers",
        trace_given="Pow_omega1(P)=Pow_omega2(P)",
        trace_use="radical_axis_equal_power",
        trace_fact="equal_powers_locus=radical_axis",
        template=(
            "For two circles, all points whose powers to the circles are equal "
            "lie on the same line. {{GEOMETRY_DETERMINE_QUERY}} this line."
        ),
    ),
    TheoremQuestionVariant(
        theorem_key="intersecting_chords_power",
        theorem_name="intersecting chords theorem",
        trace_given="chords_intersect(AB,CD,P)",
        trace_use="intersecting_chords_power",
        trace_fact="PA*PB=PC*PD",
        template=(
            "Two chords $AB$ and $CD$ intersect at $P$ inside a circle, and the "
            "products $PA\\cdot PB$ and $PC\\cdot PD$ are compared. "
            "{{GEOMETRY_DETERMINE_QUERY}} the theorem that relates those products."
        ),
    ),
    TheoremQuestionVariant(
        theorem_key="intersecting_chords_power",
        theorem_name="intersecting chords theorem",
        trace_given="chords_intersect(AB,CD,P)",
        trace_use="intersecting_chords_power",
        trace_fact="interior_power_product",
        template=(
            "Inside a circle, segments from an intersection point to the chord "
            "endpoints appear as $PA,PB,PC,PD$. {{GEOMETRY_DETERMINE_QUERY}} "
            "the power-of-a-point variant that applies."
        ),
    ),
    TheoremQuestionVariant(
        theorem_key="ceva_concurrency",
        theorem_name="Ceva concurrency",
        trace_given="cevian(AD),cevian(BE),cevian(CF),concurrent",
        trace_use="ceva",
        trace_fact="(BD/DC)(CE/EA)(AF/FB)=1",
        template=(
            "In triangle $ABC$, points $D,E,F$ lie on the opposite sidelines and "
            "the cevians $AD,BE,CF$ are concurrent. "
            "{{GEOMETRY_DETERMINE_QUERY}} the ratio theorem being signaled."
        ),
    ),
    TheoremQuestionVariant(
        theorem_key="ceva_concurrency",
        theorem_name="Ceva concurrency",
        trace_given="cevian(AD),cevian(BE),cevian(CF),concurrent",
        trace_use="ceva",
        trace_fact="side_ratio_product=1",
        template=(
            "A triangle has three cevians meeting at one point, with side ratios "
            "$BD/DC$, $CE/EA$, and $AF/FB$. "
            "{{GEOMETRY_DETERMINE_QUERY}} which theorem tests the product of these ratios."
        ),
    ),
    TheoremQuestionVariant(
        theorem_key="menelaus_collinearity",
        theorem_name="Menelaus collinearity",
        trace_given="transversal(D,E,F),collinear(D,E,F)",
        trace_use="menelaus",
        trace_fact="directed_side_ratio_product=-1",
        template=(
            "A transversal meets the sidelines of triangle $ABC$ at $D,E,F$, and "
            "$D,E,F$ are collinear. {{GEOMETRY_DETERMINE_QUERY}} the theorem "
            "that links the three directed side ratios."
        ),
    ),
    TheoremQuestionVariant(
        theorem_key="menelaus_collinearity",
        theorem_name="Menelaus collinearity",
        trace_given="sideline_points(D,E,F),collinear(D,E,F)",
        trace_use="menelaus",
        trace_fact="Menelaus_ratio_condition",
        template=(
            "In triangle $ABC$, three points on the sidelines are known to be "
            "collinear. {{GEOMETRY_DETERMINE_QUERY}} which theorem should be "
            "recognized before using the ratios $BD/DC$, $CE/EA$, and $AF/FB$."
        ),
    ),
    TheoremQuestionVariant(
        theorem_key="similarity",
        theorem_name="triangle similarity",
        trace_given="angle(A)=angle(D),angle(B)=angle(E)",
        trace_use="AA_similarity_then_side_ratio",
        trace_fact="AA=>triangle_similarity",
        template=(
            "Two triangles have two matching angles equal. "
            "{{GEOMETRY_DETERMINE_QUERY}} the theorem that lets corresponding "
            "side lengths be compared by one scale factor."
        ),
    ),
    TheoremQuestionVariant(
        theorem_key="similarity",
        theorem_name="triangle similarity",
        trace_given="angle(A)=angle(D),angle(B)=angle(E)",
        trace_use="AA_similarity_then_side_ratio",
        trace_fact="corresponding_sides_proportional",
        template=(
            "Triangles $ABC$ and $DEF$ satisfy $\\angle A=\\angle D$ and "
            "$\\angle B=\\angle E$. {{GEOMETRY_DETERMINE_QUERY}} the "
            "recognition principle for their side ratios."
        ),
    ),
    TheoremQuestionVariant(
        theorem_key="angle_bisector_ratio",
        theorem_name="angle bisector theorem",
        trace_given="angle_bisector(AD),D_on_BC",
        trace_use="angle_bisector_theorem",
        trace_fact="BD/DC=AB/AC",
        template=(
            "In triangle $ABC$, angle bisector $AD$ meets $BC$ at $D$. "
            "{{GEOMETRY_DETERMINE_QUERY}} the theorem relating $BD/DC$ to "
            "$AB/AC$."
        ),
    ),
    TheoremQuestionVariant(
        theorem_key="angle_bisector_ratio",
        theorem_name="angle bisector theorem",
        trace_given="angle_bisector(AD),D_on_BC",
        trace_use="angle_bisector_theorem",
        trace_fact="side_split_matches_adjacent_sides",
        template=(
            "A segment from vertex $A$ bisects $\\angle A$ and hits side $BC$. "
            "{{GEOMETRY_DETERMINE_QUERY}} the ratio theorem for the two pieces "
            "of $BC$."
        ),
    ),
)


def all_theorem_question_variants() -> tuple[TheoremQuestionVariant, ...]:
    """Return every theorem-recognition variant record."""

    return THEOREM_RECOGNITION_VARIANTS


def all_theorem_question_templates() -> tuple[str, ...]:
    """Return every theorem-recognition question template string."""

    return tuple(variant.template for variant in THEOREM_RECOGNITION_VARIANTS)


def theorem_keys() -> tuple[str, ...]:
    """Return theorem keys in first-seen catalog order."""

    return tuple(dict.fromkeys(variant.theorem_key for variant in THEOREM_RECOGNITION_VARIANTS))


def variants_for_theorem(theorem_key: str) -> tuple[TheoremQuestionVariant, ...]:
    """Return variant records for one theorem key."""

    return tuple(
        variant
        for variant in THEOREM_RECOGNITION_VARIANTS
        if variant.theorem_key == theorem_key
    )


def templates_for_theorem(theorem_key: str) -> tuple[str, ...]:
    """Return template strings for one theorem key."""

    return tuple(variant.template for variant in variants_for_theorem(theorem_key))


def _problem(*, variant: TheoremQuestionVariant) -> Problem:
    return Problem(
        question_template=variant.template,
        steps=(
            dsl(f"given: {variant.trace_given}", "given"),
            dsl("goal: recognized_geometry_theorem", "goal"),
            dsl(f"use: {variant.trace_use}", "use_theorem"),
            dsl(f"fact: {variant.trace_fact}", "fact"),
            dsl(f"solve: {variant.theorem_name}", "solve"),
            dsl("check: predicates_matched", "check"),
        ),
        answer=variant.theorem_name,
        stage="11.14",
        domain=Domain.GEOMETRY,
        problem_type=variant.theorem_key,
        difficulty=1.0,
        spin_slots={},
        symbolic_answer=variant.theorem_name,
    )


@GeneratorRegistry.register("theorem_recognition_11_14")
class TheoremRecognitionGenerator(ProblemGenerator):
    """Recognize the geometry theorem signaled by a configuration."""

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def stage(self) -> str:
        return "11.14"

    @property
    def problem_types(self) -> List[str]:
        return list(theorem_keys())

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        key = problem_type or rng.choice(self.problem_types)
        variants = variants_for_theorem(key)
        if not variants:
            raise ValueError(f"unknown theorem-recognition problem type: {key}")
        return _problem(variant=rng.choice(variants))

    def generate_reasoning(self, problem_data):
        return ()
