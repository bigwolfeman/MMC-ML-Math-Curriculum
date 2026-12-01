"""Stage 21 advanced geometry synthesis generators."""

from __future__ import annotations

import random
from fractions import Fraction
from typing import List, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.geometry.strategy_common import dsl, fmt_degree, fmt_frac, fmt_int, step
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "DirectedAnglesGenerator",
    "ProveCyclicGenerator",
    "ProveTangentParallelGenerator",
    "AuxiliaryPointGenerator",
    "AuxiliaryParallelPerpendicularGenerator",
    "SpiralSimilarityGenerator",
    "MiquelConfigurationsGenerator",
    "SimsonPedalGenerator",
    "EulerNinePointOrthocenterGenerator",
    "IncenterExcenterGenerator",
    "InversionCircleLineGenerator",
    "HomothetyScaleChainGenerator",
    "BarycentricMassSynthesisGenerator",
    "ComplexPlaneGeometryGenerator",
    "GeometryMultiLemmaAssemblyGenerator",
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
    return Problem(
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


#: Theorems whose derivation reasons with directed angles. Measured on
#: 2026-09-04 over 20 draws per stage: every theorem is all-or-nothing --
#: these carry an angle in every derivation, the rest (midpoints, inversion
#: radii, homothety scales, power of a point, Euler-line ratios, mass points,
#: Simson lines, spiral-similarity SCALE) in none. The convention line in
#: ``_req`` is emitted for these and nothing else.
_ANGLE_THEOREMS = frozenset({
    "area_inradius_formula",
    "complex_argument_angle",
    "converse_corresponding_angles",
    "converse_same_chord_cyclic",
    "cyclic_opposite_angles",
    "directed_angle_arithmetic",
    "excenter_angle_formula",
    "excentral_supplement_formula",
    "incenter_angle_formula",
    "miquel_complete_quadrilateral",
    "miquel_triangle_configuration",
    "nine_point_circle_radius",
    "parallel_postulate_construction",
    "perpendicular_foot_construction",
    "spiral_similarity_angle",
})


def _req(
    rng: random.Random,
    *,
    given: str,
    goal: str,
    construct: str,
    nondegenerate: str,
    precondition: str,
    use: str,
) -> tuple[ReasoningStep, ...]:
    del rng
    # Canonical tactic-routing line (replaces the old ``signals:`` narration +
    # ``legal_transform:`` liturgy). ``route:`` is accepted by the strategy
    # validator and carries the theorem gate as pure key=value symbol; the
    # geometry oracle keys off given/derive_property/check lines, never this one.
    gate = (
        f"route: theorem_gate use={use}; "
        f"precondition={precondition}; nondegenerate={nondegenerate}"
    )
    # 2026-09-04: the directed-angle convention used to be declared on every
    # stage of the band, byte-identical, including tangent-secant power,
    # midpoints, inversion radii and homothety scales -- problems with no
    # angle in them. A convention that governs nothing in the derivation is
    # ceremony. It is stated only when the theorem being gated is about angles.
    normalize = (
        (dsl("normalize: convention=directed_angle_mod_180", "normalize"),)
        if use in _ANGLE_THEOREMS else ()
    )
    return (
        dsl(f"given: {given}", "given"),
        dsl(f"goal: {goal}", "goal"),
        dsl(gate, "route"),
        *normalize,
        dsl(f"construct: {construct}", "construct"),
        dsl(f"check: nondegenerate({nondegenerate})", "check"),
        dsl(f"precondition_check: {precondition}=true", "precondition_check"),
        dsl(f"use_theorem: {use}", "use_theorem"),
    )


def _geo_question(rng: random.Random, *, task: str, data: str, gate: str) -> str:
    return rng.choice(
        (
            "{task}. Data: {data}.",
            "{task}; first verify {gate}. Data: {data}.",
            "Use the checked geometry lane to {task}. Inputs: {data}.",
            "After the nondegenerate gate, {task}. Given {data}.",
            "Construct the needed witness and {task}. Facts: {data}.",
            "Close the theorem-precondition leaf for {task}. Facts: {data}.",
            "Handle the boundary checks, then {task}. Data: {data}.",
            "Choose a valid auxiliary construction to {task}. Inputs: {data}.",
            "Verify incidence/angle legality before you {task}. Facts: {data}.",
            "Run the compact synthesis trace to {task}. Given {data}.",
        )
    ).format(task=task, data=data, gate=gate)


def _angle(rng: random.Random) -> int:
    return rng.choice([1, 2, 30, 45, 60, 89, 90, 91, 100, 120, 150, 178, 179])


def _pos(rng: random.Random) -> int:
    return rng.choice([1, 2, 9, 10, 25, 49, 50, 99, 100, 101, 999, 1_000])


def _nonzero_ratio(rng: random.Random) -> Fraction:
    return rng.choice([Fraction(-2, 3), Fraction(-1), Fraction(-99, 100), Fraction(1, 2), Fraction(99, 100), Fraction(3, 2)])


class _DeepGeometryBase(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("directed_angles_21_1")
class DirectedAnglesGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.1"

    @property
    def problem_types(self) -> List[str]:
        return ["sum_mod_180", "difference_mod_180"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        a = _angle(rng)
        b = rng.choice([1, 2, 89, 90, 91, 179])
        if problem_type == "difference_mod_180":
            x = (a - b) % 180
            relation = f"x=({fmt_degree(a)}-{fmt_degree(b)}) mod 180"
            question = _geo_question(
                rng,
                task="find the directed angle difference x",
                data=f"angle(l,m)={fmt_degree(a)}, angle(n,p)={fmt_degree(b)}",
                gate="angles mod 180",
            )
        else:
            x = (a + b) % 180
            relation = f"x=({fmt_degree(a)}+{fmt_degree(b)}) mod 180"
            question = _geo_question(
                rng,
                task="find the directed angle sum x",
                data=f"angle(l,m)={fmt_degree(a)}, angle(n,p)={fmt_degree(b)}",
                gate="angles mod 180",
            )
        steps = (
            *_req(rng,
                given=f"angle(l,m)={fmt_degree(a)}, angle(n,p)={fmt_degree(b)}",
                goal="directed_angle(x)",
                construct="oriented_lines(l,m,n,p); witness=transversal_t",
                nondegenerate="distinct_lines(l,m,n,p)",
                precondition="angles_taken_mod_180",
                use="directed_angle_arithmetic",
            ),
            dsl(f"derive_property: equation={relation}", "equation"),
            dsl(f"check: final directed_angle(x)={fmt_degree(x)}", "check"),
        )
        return _problem(question=question, steps=steps, answer=fmt_degree(x), stage=self.stage, problem_type=problem_type, numeric_answer=float(x))


@GeneratorRegistry.register("prove_cyclic_21_2")
class ProveCyclicGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.2"

    @property
    def problem_types(self) -> List[str]:
        return ["equal_angles", "equal_products"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "equal_products":
            pa, pb, pc = rng.choice([(2, 50, 10), (9, 100, 30), (10, 10, 10), (99, 100, 900)])
            pd = Fraction(pa * pb, pc)
            power = pa * pb  # load-bearing scalar: the common power PA*PB=PC*PD
            steps = (
                *_req(rng,
                    given=f"intersecting_lines(AB,CD,P), PA={fmt_int(pa)}, PB={fmt_int(pb)}, PC={fmt_int(pc)}, PD={fmt_frac(pd)}",
                    goal="cyclic(A,B,C,D)",
                    construct="circle(ABC); witness=O_ABC",
                    nondegenerate="not_collinear(A,B,C), P notin {A,B,C,D}",
                    precondition=f"equal_powers PA*PB=PC*PD={fmt_int(power)}",
                    use="converse_intersecting_chords",
                ),
                dsl(f"derive_property: equation={fmt_int(pa)}*{fmt_int(pb)}={fmt_int(pc)}*{fmt_frac(pd)}", "equation"),
                dsl(f"derive_property: power=PA*PB={fmt_int(pa)}*{fmt_int(pb)}={fmt_int(power)}", "fact"),
                dsl("check: final cyclic(A,B,C,D)", "check"),
            )
            question = _geo_question(
                rng,
                task="prove A,B,C,D are cyclic and report the common power PA*PB",
                data=f"PA={fmt_int(pa)}, PB={fmt_int(pb)}, PC={fmt_int(pc)}, PD={fmt_frac(pd)}",
                gate="intersecting-chords converse",
            )
            answer = fmt_int(power)
            numeric = float(power)
        else:
            angle = _angle(rng)
            arc = 2 * angle  # arc AD subtends central angle 2*inscribed once cyclic
            steps = (
                *_req(rng,
                    given=f"angle(ABD)=angle(ACD)={fmt_degree(angle)}",
                    goal="cyclic(A,B,C,D)",
                    construct="circle(BCD); witness=O_BCD",
                    nondegenerate="not_collinear(B,C,D), A notin line(CD)",
                    precondition="equal_directed_angles_subtend_same_chord_AD",
                    use="converse_same_chord_cyclic",
                ),
                dsl(f"derive_property: angle(ABD)=angle(ACD)={fmt_degree(angle)}", "fact"),
                dsl(f"derive_property: arc_AD=2*{fmt_degree(angle)}={fmt_degree(arc)}", "equation"),
                dsl("check: final cyclic(A,B,C,D)", "check"),
            )
            question = _geo_question(
                rng,
                task="prove A,B,C,D are cyclic and report central arc_AD=2*angle(ABD)",
                data=f"angle(ABD)=angle(ACD)={fmt_degree(angle)}",
                gate="same-chord converse",
            )
            answer = fmt_degree(arc)
            numeric = float(arc)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("prove_tangent_parallel_21_3")
class ProveTangentParallelGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.3"

    @property
    def problem_types(self) -> List[str]:
        return ["tangent_boundary", "parallel_boundary"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "parallel_boundary":
            theta = rng.choice([1, 2, 90, 178, 179])
            co_interior = 180 - theta  # same-side interior angle for parallels
            steps = (
                *_req(rng,
                    given=f"angle(l,t)=angle(m,t)={fmt_degree(theta)}",
                    goal="parallel(l,m)",
                    construct="transversal(t); witness=point_X_on_l,point_Y_on_m",
                    nondegenerate="distinct_lines(l,m), t notparallel l",
                    precondition="corresponding_directed_angles_equal",
                    use="converse_corresponding_angles",
                ),
                dsl(f"derive_property: angle(l,t)-angle(m,t)=0° mod 180", "fact"),
                dsl(f"derive_property: co_interior=180°-{fmt_degree(theta)}={fmt_degree(co_interior)}", "equation"),
                dsl("check: final parallel(l,m)", "check"),
            )
            question = _geo_question(
                rng,
                task="prove l parallel m and report the same-side interior angle 180-theta",
                data=f"angle(l,t)=angle(m,t)={fmt_degree(theta)}",
                gate="parallel converse",
            )
            answer = fmt_degree(co_interior)
            numeric = float(co_interior)
        else:
            pb, pc = rng.choice([(1, 100), (9, 100), (16, 25), (4, 25), (25, 100), (100, 400)])
            tangent = int((pb * pc) ** 0.5)  # PA=sqrt(PB*PC), tangent length
            steps = (
                *_req(rng,
                    given=f"secant(PBC), ordered=P-B-C, B!=C, PA={fmt_int(tangent)}, PB={fmt_int(pb)}, PC={fmt_int(pc)}",
                    goal="tangent(PA,circle)",
                    construct="circle(O,B,C); witness=O",
                    nondegenerate="circle_radius_positive, P outside circle, 0<PB<PC, B!=C",
                    precondition=f"tangent_secant_boundary PA^2=PB*PC={fmt_int(pb * pc)} with PB<PC and B!=C",
                    use="converse_tangent_secant_power",
                ),
                dsl(f"derive_property: equation={fmt_int(tangent)}^2={fmt_int(pb)}*{fmt_int(pc)}", "equation"),
                dsl(f"derive_property: ordered_secant_check 0<{fmt_int(pb)}<{fmt_int(pc)} and B!=C", "fact"),
                dsl(f"derive_property: PA=sqrt(PB*PC)={fmt_int(tangent)}", "equation"),
                dsl("check: final tangent(PA,circle)", "check"),
            )
            question = _geo_question(
                rng,
                task="prove PA is tangent from the secant boundary and report PA",
                data=f"PB={fmt_int(pb)}, PC={fmt_int(pc)}",
                gate="tangent-secant power",
            )
            answer = fmt_int(tangent)
            numeric = float(tangent)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("auxiliary_point_21_4")
class AuxiliaryPointGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.4"

    @property
    def problem_types(self) -> List[str]:
        return ["point_on_line", "point_on_circle"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        length = _pos(rng)
        if problem_type == "point_on_circle":
            diameter = 2 * length  # radius R=diameter/2 is the load-bearing computed scalar
            steps = (
                *_req(rng,
                    given=f"circle(O), diameter={fmt_int(diameter)}",
                    goal="construct X on circle",
                    construct=f"point X with OX=diameter/2; witness=ray_OX",
                    nondegenerate="diameter>0, ray_OX exists",
                    precondition="distance_to_center_equals_radius",
                    use="circle_membership_definition",
                ),
                dsl(f"derive_property: R=diameter/2={fmt_int(diameter)}/2={fmt_int(length)}", "equation"),
                dsl(f"derive_property: OX=R={fmt_int(length)}", "fact"),
                dsl("check: final X in circle(O,R)", "check"),
            )
            question = _geo_question(
                rng,
                task="construct a witness point X on the circle and report its radius R=diameter/2",
                data=f"diameter={fmt_int(diameter)}",
                gate="circle membership",
            )
            answer = fmt_int(length)
        else:
            steps = (
                *_req(rng,
                    given=f"line(AB), AX:XB=1:1, AB={fmt_int(2 * length)}",
                    goal="construct midpoint X",
                    construct=f"X∈line(AB), AX=AB/2; witness=segment_AB",
                    nondegenerate="A!=B, not_collinear_auxiliary_failure=false",
                    precondition="X lies between A and B",
                    use="midpoint_definition",
                ),
                dsl(f"derive_property: AX=XB=AB/2={fmt_int(2 * length)}/2={fmt_int(length)}", "equation"),
                dsl("check: final midpoint(X,AB)", "check"),
            )
            question = _geo_question(
                rng,
                task="construct midpoint X of AB and report AX=AB/2",
                data=f"AB={fmt_int(2 * length)}",
                gate="line membership",
            )
            answer = fmt_int(length)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=float(length))


@GeneratorRegistry.register("auxiliary_parallel_perpendicular_21_5")
class AuxiliaryParallelPerpendicularGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.5"

    @property
    def problem_types(self) -> List[str]:
        return ["parallel_through_point", "perpendicular_foot"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        theta = rng.choice([1, 2, 45, 89, 90, 91, 178])
        if problem_type == "perpendicular_foot":
            orient = (theta + 90) % 180  # PH is 90° from l, so (l-angle+90) mod 180 from t
            steps = (
                *_req(rng,
                    given=f"point(P), line(l), angle(PH,l)=90°, angle(l,t)={fmt_degree(theta)}",
                    goal="construct foot H",
                    construct="H on l with PH perpendicular l; witness=altitude_from_P",
                    nondegenerate="P notin l, line(l) defined",
                    precondition="unique_perpendicular_to_line_through_point",
                    use="perpendicular_foot_construction",
                ),
                dsl("derive_property: angle(PH,l)=90°", "fact"),
                dsl(f"derive_property: angle(PH,t)=({fmt_degree(theta)}+90°) mod 180={fmt_degree(orient)}", "equation"),
                dsl("check: final perpendicular(PH,l) and H in l", "check"),
            )
            question = _geo_question(
                rng,
                task="construct the perpendicular foot H from P to l and report angle(PH,t)",
                data=f"angle(PH,l)=90°, angle(l,t)={fmt_degree(theta)}",
                gate="unique perpendicular",
            )
            answer = fmt_degree(orient)
            numeric = float(orient)
        else:
            co_interior = 180 - theta  # same-side interior angle of the parallel pair
            steps = (
                *_req(rng,
                    given=f"point(P), line(l), angle(l,t)={fmt_degree(theta)}",
                    goal="construct parallel(m,l) with P in m",
                    construct="line m with P in m and parallel(m,l); witness=copied_angle_at_P",
                    nondegenerate="P notin l, line(l) defined",
                    precondition="copied_corresponding_angle_matches_l",
                    use="parallel_postulate_construction",
                ),
                dsl(f"derive_property: angle(m,t)={fmt_degree(theta)}=angle(l,t)", "fact"),
                dsl(f"derive_property: co_interior=180°-{fmt_degree(theta)}={fmt_degree(co_interior)}", "equation"),
                dsl("check: final parallel(m,l)", "check"),
            )
            question = _geo_question(
                rng,
                task="construct through P a line m parallel to l and report the same-side interior angle",
                data=f"angle(l,t)={fmt_degree(theta)}",
                gate="copied corresponding angle",
            )
            answer = fmt_degree(co_interior)
            numeric = float(co_interior)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("spiral_similarity_21_6")
class SpiralSimilarityGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.6"

    @property
    def problem_types(self) -> List[str]:
        return ["scale_from_sides", "angle_from_pairs"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        ab = _pos(rng)
        cd = rng.choice([ab, 2 * ab, 99, 100, 1_000])
        k = Fraction(cd, ab)
        theta = _angle(rng)
        if problem_type == "angle_from_pairs":
            steps = (
                *_req(rng,
                    given=f"oriented_segments(AB,CD), angle(AB,CD)={fmt_degree(theta)}",
                    goal="spiral_angle",
                    construct="center S with SA/SB=SC/SD; witness=intersection_of_circles",
                    nondegenerate="AB>0, CD>0, A!=B, C!=D",
                    precondition="segments_not_zero_for_spiral_similarity",
                    use="spiral_similarity_angle",
                ),
                dsl(f"derive_property: directed_angle(AB,CD)={fmt_degree(theta)}", "fact"),
                dsl(f"check: final spiral_angle={fmt_degree(theta)}", "check"),
            )
            answer = fmt_degree(theta)
            numeric = float(theta)
            question = _geo_question(
                rng,
                task="find the spiral similarity angle",
                data=f"directed_angle(AB,CD)={fmt_degree(theta)}",
                gate="nonzero corresponding segments",
            )
        else:
            steps = (
                *_req(rng,
                    given=f"AB={fmt_int(ab)}, CD={fmt_int(cd)}",
                    goal="spiral_scale k",
                    construct="center S of spiral similarity; witness=intersection_of_circumcircles",
                    nondegenerate="AB>0, CD>0, not_collinear(A,B,S)",
                    precondition="corresponding_segments_identified",
                    use="spiral_similarity_scale",
                ),
                dsl(f"derive_property: equation=k=CD/AB={fmt_int(cd)}/{fmt_int(ab)}={fmt_frac(k)}", "equation"),
                dsl(f"check: final scale={fmt_frac(k)}", "check"),
            )
            answer = fmt_frac(k)
            numeric = float(k)
            question = _geo_question(
                rng,
                task="find the spiral similarity scale",
                data=f"AB={fmt_int(ab)}, CD={fmt_int(cd)}",
                gate="corresponding segment identification",
            )
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("miquel_configurations_21_7")
class MiquelConfigurationsGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.7"

    @property
    def problem_types(self) -> List[str]:
        return ["complete_quadrilateral", "triangle_sides"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        # Directed configuration angle sampled beyond [0,180) so the shared-chord
        # normalization mod 180 is a genuine reduction, not an echo of the given.
        angle = rng.choice([1, 2, 30, 45, 89, 100, 179, 190, 200, 225, 260, 270, 350])
        reduced = angle % 180
        if problem_type == "triangle_sides":
            given = f"D in BC, E in CA, F in AB, angle(DME)={fmt_degree(angle)}"
            construct = "Miquel point M of triangles AEF,BFD,CDE; witness=circle(AEF)∩circle(BFD)"
            use = "miquel_triangle_configuration"
            final = "M in circle(CDE)"
            question = _geo_question(
                rng,
                task="construct the triangle-side Miquel point and verify membership",
                data=given,
                gate="base circles well-defined",
            )
        else:
            given = f"four_lines(l1,l2,l3,l4), angle(l1,l2)={fmt_degree(angle)}"
            construct = "Miquel point M; witness=circle(P12,P23,P34)∩circle(P12,P14,P34)"
            use = "miquel_complete_quadrilateral"
            final = "M on vertex_circles(P12,P23,P34,P14)"
            question = _geo_question(
                rng,
                task="construct the complete-quadrilateral Miquel point",
                data=given,
                gate="distinct intersections",
            )
        setup = _req(
            rng,
            given=given,
            goal="miquel_point_membership",
            construct=construct,
            nondegenerate="no_three_base_points_collinear_on_same_circle, distinct_intersections",
            precondition="base_circles_well_defined",
            use=use,
        )
        if problem_type == "triangle_sides":
            precondition_witness = (
                "derive_property: base_circles=circle(AEF),circle(BFD),circle(CDE); "
                "triples_noncollinear_on_distinct_sides=true"
            )
            precondition_check = (
                f"precondition_check: theorem={use} "
                "required={base_circles_well_defined,distinct_intersections} "
                "known={base_circles_well_defined,distinct_intersections} "
                "by=constructed_base_circles_and_M"
            )
        else:
            precondition_witness = (
                "derive_property: pairwise_intersections=P12,P13,P14,P23,P24,P34; "
                "circles(P12,P23,P34),(P12,P14,P34)=well_defined"
            )
            precondition_check = (
                f"precondition_check: theorem={use} "
                "required={base_circles_well_defined,distinct_intersections} "
                "known={base_circles_well_defined,distinct_intersections} "
                "by=pairwise_intersections_and_constructed_base_circles"
            )
        steps = (
            *setup[:6],
            dsl(precondition_witness, "fact"),
            dsl(precondition_check, "precondition_check"),
            *setup[7:],
            dsl("derive_property: shared_chord_angles_match_mod_180", "fact"),
            dsl(f"derive_property: miquel_angle={fmt_int(angle)}° mod 180={fmt_degree(reduced)}", "equation"),
            dsl(f"check: final {final}", "check"),
        )
        return _problem(question=question, steps=steps, answer=fmt_degree(reduced), stage=self.stage, problem_type=problem_type, numeric_answer=float(reduced))


@GeneratorRegistry.register("simson_pedal_21_8")
class SimsonPedalGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.8"

    @property
    def problem_types(self) -> List[str]:
        return ["simson_line", "pedal_collinearity_boundary", "anti_simson_projection", "directed_feet_order"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        # Sampled right-triangle pedal model (fixes the previously frozen coords):
        # A=(0,0) right angle, B=(b,0), C=(0,c). BC is a diameter of the
        # circumcircle (center=(b/2,c/2)), so P=(b,c) (the antipode of A) always
        # lies on the circumcircle. The pedal feet are Z=B (foot on AB), Y=C
        # (foot on AC) and X = orthogonal projection of P onto BC. All three are
        # collinear on line BC. The load-bearing computed scalar is the foot X.
        if problem_type == "pedal_collinearity_boundary":
            b, c = rng.choice([(1, 2), (2, 1), (1, 3), (3, 1), (1, 4), (4, 1), (1, 1), (1, 5)])
        else:
            b, c = rng.choice(
                [(2, 2), (2, 4), (4, 2), (3, 3), (3, 4), (4, 3), (2, 6), (6, 2),
                 (2, 3), (3, 2), (5, 5), (4, 6), (6, 4), (3, 6), (6, 3), (4, 4)]
            )
        s = b * b + c * c
        x0 = Fraction(b ** 3, s)  # foot of perpendicular from P onto BC
        x1 = Fraction(c ** 3, s)
        answer = f"({fmt_frac(x0)},{fmt_frac(x1)})"
        foot_line = (
            f"derive_property: foot_X=(b³/S,c³/S)=({fmt_int(b)}³/{fmt_int(s)},"
            f"{fmt_int(c)}³/{fmt_int(s)})=({fmt_frac(x0)},{fmt_frac(x1)})"
        )
        if problem_type == "directed_feet_order":
            final = "ordered_collinear(Z,X,Y)"
            construct = "ordered feet Z=B,X on BC,Y=C; witness=directed_projection_order"
            use = "directed_simson_line"
            task = "track the directed foot order, project P onto BC, and report foot X"
        elif problem_type == "anti_simson_projection":
            final = "simson_line(X,Y,Z)"
            construct = "pedal feet Z=B,X on BC,Y=C via directed perpendiculars; witness=oriented_projection_lines"
            use = "directed_simson_line"
            task = "construct the directed pedal feet on the Simson line and report foot X"
        else:  # simson_line and pedal_collinearity_boundary
            final = "collinear(X,Y,Z)"
            construct = "feet Z=B,X on BC,Y=C from P; witness=coordinate_perpendiculars"
            use = "simson_line_theorem"
            task = "construct the pedal feet, project P onto BC, and report foot X"
        given = f"A=(0,0), B=({fmt_int(b)},0), C=(0,{fmt_int(c)}), P=({fmt_int(b)},{fmt_int(c)})"
        nondegenerate = f"not_collinear(A,B,C), P on circumcircle center=(b/2,c/2), S=b²+c²={fmt_int(s)}"
        steps = (
            *_req(rng,
                given=given,
                goal="prove_pedal_feet_collinear",
                construct=construct,
                nondegenerate=nondegenerate,
                precondition="P∈circumcircle, feet=perpendicular_projections",
                use=use,
            ),
            dsl(f"derive_property: feet Z=B=({fmt_int(b)},0), Y=C=(0,{fmt_int(c)}) on the axes", "fact"),
            dsl(foot_line, "equation"),
            dsl(f"derive_property: {fmt_int(c)}x+{fmt_int(b)}y={fmt_int(b * c)} carries Z,X,Y", "fact"),
            dsl(f"check: final {final}", "check"),
        )
        question = _geo_question(
            rng,
            task=task,
            data=given,
            gate="P on circumcircle",
        )
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("euler_ninepoint_orthocenter_21_9")
class EulerNinePointOrthocenterGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.9"

    @property
    def problem_types(self) -> List[str]:
        return ["euler_line_ratio", "nine_point_radius", "orthocenter_midpoint", "centroid_segment"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        value = _pos(rng)
        if problem_type == "orthocenter_midpoint":
            radius = value
            answer = fmt_int(radius)
            numeric = float(radius)
            steps = (
                *_req(rng,
                    given=f"OH={fmt_int(2 * value)}, midpoint N of O,H",
                    goal="ON",
                    construct="N midpoint of O and H; witness=midpoint_segment",
                    nondegenerate="not_collinear(A,B,C), O,H defined",
                    precondition="Euler line endpoints O,H are distinct",
                    use="midpoint_on_euler_line",
                ),
                dsl(f"derive_property: equation=ON=OH/2={fmt_int(radius)}", "equation"),
                dsl(f"check: final ON={fmt_int(radius)}", "check"),
            )
            question = _geo_question(
                rng,
                task="find the Euler-line midpoint distance ON",
                data=f"OH={fmt_int(2 * value)}",
                gate="O,H and midpoint N defined",
            )
        elif problem_type == "centroid_segment":
            gh = 2 * value
            answer = fmt_int(gh)
            numeric = float(gh)
            steps = (
                *_req(rng,
                    given=f"centroid G, circumcenter O, orthocenter H, OG={fmt_int(value)}",
                    goal="GH",
                    construct="Euler line O-G-H; witness=centroid_ratio",
                    nondegenerate="not_collinear(A,B,C), O,G,H defined",
                    precondition="G∈segment(OH), OG:GH=1:2",
                    use="euler_line_centroid_ratio",
                ),
                dsl(f"derive_property: equation=GH=2*OG={fmt_int(gh)}", "equation"),
                dsl(f"check: final GH={fmt_int(gh)}", "check"),
            )
            question = _geo_question(
                rng,
                task="find GH from the Euler-line centroid ratio",
                data=f"OG={fmt_int(value)}",
                gate="Euler line ratio",
            )
        elif problem_type == "nine_point_radius":
            radius = Fraction(value, 2)
            steps = (
                *_req(rng,
                    given=f"circumradius R={fmt_int(value)}, orthocenter H",
                    goal="nine_point_radius",
                    construct="nine_point_center N midpoint of O and H; witness=midpoint_OH",
                    nondegenerate="not_collinear(A,B,C), triangle_not_right_degenerate",
                    precondition="O,H defined for nondegenerate triangle",
                    use="nine_point_circle_radius",
                ),
                dsl(f"derive_property: equation=r9=R/2={fmt_frac(radius)}", "equation"),
                dsl(f"check: final nine_point_radius={fmt_frac(radius)}", "check"),
            )
            answer = fmt_frac(radius)
            numeric = float(radius)
            question = _geo_question(
                rng,
                task="find the nine-point circle radius",
                data=f"circumradius R={fmt_int(value)}",
                gate="orthocenter and circumcenter defined",
            )
        else:
            oh = 3 * value
            steps = (
                *_req(rng,
                    given=f"centroid G, circumcenter O, orthocenter H, OG={fmt_int(value)}",
                    goal="OH",
                    construct="Euler line O-G-H; witness=centroid_medians_and_altitudes",
                    nondegenerate="not_collinear(A,B,C), O,G,H defined",
                    precondition="G lies between O and H on Euler line",
                    use="euler_line_ratio",
                ),
                dsl(f"derive_property: equation=OG:GH=1:2, OH=3*OG={fmt_int(oh)}", "equation"),
                dsl(f"check: final OH={fmt_int(oh)}", "check"),
            )
            answer = fmt_int(oh)
            numeric = float(oh)
            question = _geo_question(
                rng,
                task="find OH on the Euler line",
                data=f"OG={fmt_int(value)}",
                gate="Euler line ratio",
            )
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("incenter_excenter_21_10")
class IncenterExcenterGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.10"

    @property
    def problem_types(self) -> List[str]:
        return ["incenter_angle", "excenter_angle", "inradius_area", "excentral_supplement"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        a = rng.choice([2, 30, 60, 100, 178])
        if problem_type == "inradius_area":
            side_a, side_b, side_c, s, area, r = rng.choice(
                [
                    (3, 4, 5, 6, 6, 1),
                    (5, 12, 13, 15, 30, 2),
                    (6, 8, 10, 12, 24, 2),
                    (7, 24, 25, 28, 84, 3),
                    (8, 15, 17, 20, 60, 3),
                    (9, 12, 15, 18, 54, 3),
                    (10, 24, 26, 30, 120, 4),
                    (20, 21, 29, 35, 210, 6),
                ]
            )
            answer = fmt_int(area)
            steps = (
                *_req(rng,
                    given=(
                        f"triangle(ABC), side_lengths=({fmt_int(side_a)},{fmt_int(side_b)},{fmt_int(side_c)}), "
                        f"semiperimeter={fmt_int(s)}, inradius={fmt_int(r)}"
                    ),
                    goal="area(ABC)",
                    construct="incenter I and incircle tangency feet; witness=radius_to_sides",
                    nondegenerate="strict_triangle_inequalities, area_positive, semiperimeter_positive",
                    precondition="incircle_exists_for_strict_sides",
                    use="area_inradius_formula",
                ),
                dsl(
                    f"derive_property: equation=s=({fmt_int(side_a)}+{fmt_int(side_b)}+{fmt_int(side_c)})/2={fmt_int(s)}",
                    "equation",
                ),
                dsl(f"derive_property: equation=area_by_heron={fmt_int(area)}; r=area/s={fmt_int(r)}", "equation"),
                dsl(f"derive_property: equation=area=rs={fmt_int(r)}*{fmt_int(s)}={fmt_int(area)}", "equation"),
                dsl(f"check: final area={fmt_int(area)}", "check"),
            )
            question = _geo_question(
                rng,
                task="compute the area from the inradius formula",
                data=(
                    f"sides=({fmt_int(side_a)},{fmt_int(side_b)},{fmt_int(side_c)}), "
                    f"r={fmt_int(r)}, s={fmt_int(s)}"
                ),
                gate="strict triangle sides",
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=float(area))
        if problem_type == "excentral_supplement":
            x = Fraction(90) - Fraction(a, 2)
            supplement = 180 - x
            theorem = "excentral_supplement_formula"
            goal = "supplement_angle(BI_C C)"
            equation = f"x=180°-(90°-A/2)={fmt_frac(supplement)}°"
            x = supplement
            question = _geo_question(
                rng,
                task="find the supplement of the excenter angle",
                data=f"angle(A)={fmt_degree(a)}",
                gate="external angle bisectors defined",
            )
        elif problem_type == "excenter_angle":
            x = Fraction(90) - Fraction(a, 2)
            theorem = "excenter_angle_formula"
            goal = "angle(BI_C C)"
            equation = f"x=90°-A/2=90°-{fmt_degree(a)}/2={fmt_frac(x)}°"
            question = _geo_question(
                rng,
                task="find the excenter angle",
                data=f"angle(A)={fmt_degree(a)}",
                gate="angle bisectors defined",
            )
        else:
            x = Fraction(90) + Fraction(a, 2)
            theorem = "incenter_angle_formula"
            goal = "angle(BIC)"
            equation = f"x=90°+A/2=90°+{fmt_degree(a)}/2={fmt_frac(x)}°"
            question = _geo_question(
                rng,
                task="find angle BIC at the incenter",
                data=f"angle(A)={fmt_degree(a)}",
                gate="angle bisectors defined",
            )
        answer = f"{fmt_frac(x)}°"
        steps = (
            *_req(rng,
                given=f"triangle(ABC), angle(A)={fmt_degree(a)}, angle_bisectors",
                goal=goal,
                construct="incenter/excenter I=∩(angle_bisectors); witness=bisectors_BC",
                nondegenerate="not_collinear(A,B,C), 0°<A<180°",
                precondition="angle_bisectors_defined",
                use=theorem,
            ),
            dsl(f"derive_property: equation={equation}", "equation"),
            dsl(f"check: final {goal}={answer}", "check"),
        )
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=float(x))


@GeneratorRegistry.register("inversion_circle_line_21_11")
class InversionCircleLineGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.11"

    @property
    def problem_types(self) -> List[str]:
        return ["line_to_circle", "circle_through_center_to_line", "circle_not_through_center_to_circle"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        radius, distance = rng.choice([(10, 5), (100, 50), (100, 100), (1_000, 500)])
        image_distance = Fraction(radius * radius, 2 * distance)
        if problem_type == "circle_not_through_center_to_circle":
            circle_radius = rng.choice([1, 2, 5, 10])
            center_distance = rng.choice([10, 20, 50, 100])
            if center_distance <= circle_radius:
                center_distance = 2 * circle_radius + 10
            image_radius = Fraction(radius * radius * circle_radius, center_distance * center_distance - circle_radius * circle_radius)
            steps = (
                *_req(rng,
                    given=(
                        f"inversion(O,R={fmt_int(radius)}), circle C center distance "
                        f"{fmt_int(center_distance)} and radius {fmt_int(circle_radius)}"
                    ),
                    goal="image_circle_radius",
                    construct="image_circle(C') from inverse_endpoints_on_OC; witness=diameter_endpoints",
                    nondegenerate="R>0, O notin circle(C), center_distance>circle_radius",
                    precondition="circle_avoids_inversion_center",
                    use="inversion_circle_not_through_center_to_circle",
                ),
                dsl(
                    "derive_property: "
                    f"equation=r'=R^2*r/(d^2-r^2)="
                    f"{fmt_int(radius)}^2*{fmt_int(circle_radius)}/"
                    f"({fmt_int(center_distance)}^2-{fmt_int(circle_radius)}^2)={fmt_frac(image_radius)}",
                    "equation",
                ),
                dsl(f"check: final image_circle_radius={fmt_frac(image_radius)}", "check"),
            )
            question = _geo_question(
                rng,
                task="find the image radius of a circle avoiding the inversion center",
                data=(
                    f"R={fmt_int(radius)}, center distance={fmt_int(center_distance)}, "
                    f"circle radius={fmt_int(circle_radius)}"
                ),
                gate="circle avoids inversion center",
            )
            answer = fmt_frac(image_radius)
            image_distance = image_radius
        elif problem_type == "circle_through_center_to_line":
            steps = (
                *_req(rng,
                    given=f"inversion(O,R={fmt_int(radius)}), circle C with O in C and center distance {fmt_int(distance)}",
                    goal="image_line_distance",
                    construct="image line l with O notin l; witness=inverse_pair_on_C",
                    nondegenerate="R>0, O in circle and radius_positive",
                    precondition="circle_through_inversion_center_excluding_O",
                    use="inversion_circle_through_center_to_line",
                ),
                dsl(f"derive_property: equation=dist(O,l)=R^2/(2d)={fmt_frac(image_distance)}", "equation"),
                dsl(f"check: final image_line_distance={fmt_frac(image_distance)}", "check"),
            )
            question = _geo_question(
                rng,
                task="find the image line distance under inversion",
                data=f"R={fmt_int(radius)}, center distance={fmt_int(distance)}",
                gate="circle through inversion center",
            )
            answer = fmt_frac(image_distance)
        else:
            steps = (
                *_req(rng,
                    given=f"inversion(O,R={fmt_int(radius)}), line l with dist(O,l)={fmt_int(distance)}",
                    goal="image_circle_radius",
                    construct="image circle C with O in C; witness=foot H and inverse H'",
                    nondegenerate="R>0, O notin line(l)",
                    precondition="line_distance_positive",
                    use="inversion_line_to_circle",
                ),
                dsl(f"derive_property: equation=r_image=R^2/(2d)={fmt_frac(image_distance)}", "equation"),
                dsl(f"check: final image_circle_radius={fmt_frac(image_distance)}", "check"),
            )
            question = _geo_question(
                rng,
                task="find the image circle radius under inversion",
                data=f"R={fmt_int(radius)}, dist(O,l)={fmt_int(distance)}",
                gate="line avoids inversion center",
            )
            answer = fmt_frac(image_distance)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=float(image_distance))


@GeneratorRegistry.register("homothety_scale_chain_21_12")
class HomothetyScaleChainGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.12"

    @property
    def problem_types(self) -> List[str]:
        return ["two_step_chain", "signed_external_center"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        k1 = _nonzero_ratio(rng)
        k2 = _nonzero_ratio(rng) if problem_type == "signed_external_center" else rng.choice([Fraction(1, 2), Fraction(2), Fraction(99, 100), Fraction(100, 99)])
        k = k1 * k2
        steps = (
            *_req(rng,
                given=f"homothety h1 scale={fmt_frac(k1)}, homothety h2 scale={fmt_frac(k2)}",
                goal="composite_scale",
                construct="centers O1,O2 with signed rays; witness=oriented_line_O1O2",
                nondegenerate="centers_defined, source_radius_positive",
                precondition="signed_ratio convention fixed before composition",
                use="homothety_scale_composition",
            ),
            dsl(f"derive_property: equation=signed_ratio k={fmt_frac(k1)}*{fmt_frac(k2)}={fmt_frac(k)}", "equation"),
            dsl(f"check: final composite_scale={fmt_frac(k)}", "check"),
        )
        question = _geo_question(
            rng,
            task="find the composite homothety scale",
            data=f"k1={fmt_frac(k1)}, k2={fmt_frac(k2)}",
            gate="signed-ratio convention",
        )
        return _problem(question=question, steps=steps, answer=fmt_frac(k), stage=self.stage, problem_type=problem_type, numeric_answer=float(k))


@GeneratorRegistry.register("barycentric_mass_synthesis_21_13")
class BarycentricMassSynthesisGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.13"

    @property
    def problem_types(self) -> List[str]:
        return ["cevian_ratio", "signed_barycentric"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        ma, mb, mc = rng.choice([(1, 1, 1), (2, 3, 5), (99, 100, 101), (100, 99, 1)])
        if problem_type == "signed_barycentric":
            signed_ratio = Fraction(-mb, mc)
            steps = (
                *_req(rng,
                    given=f"barycentric P=(0:{fmt_int(mb)}:{fmt_int(-mc)}) on line BC",
                    goal="signed_ratio BP/PC",
                    construct="point P on line BC; witness=signed_section",
                    nondegenerate="B!=C, mb≠0, mc≠0",
                    precondition="oriented_line_BC fixes signed ratios",
                    use="barycentric_signed_section",
                ),
                dsl(f"derive_property: equation=signed_ratio BP/PC={fmt_frac(signed_ratio)}", "equation"),
                dsl(f"check: final signed_ratio={fmt_frac(signed_ratio)}", "check"),
            )
            answer = fmt_frac(signed_ratio)
            numeric = float(signed_ratio)
            question = _geo_question(
                rng,
                task="find signed ratio BP/PC from barycentrics",
                data=f"P=(0:{fmt_int(mb)}:{fmt_int(-mc)})",
                gate="oriented line BC",
            )
        else:
            ratio = Fraction(mb + mc, ma)
            steps = (
                *_req(rng,
                    given=f"masses A:B:C={fmt_int(ma)}:{fmt_int(mb)}:{fmt_int(mc)}",
                    goal="AP/PD",
                    construct="cevian AD with P in AD; witness=balanced_side_D",
                    nondegenerate="not_collinear(A,B,C), masses_positive",
                    precondition="mass_points_side_ratios_consistent",
                    use="mass_points_cevian_synthesis",
                ),
                dsl(f"derive_property: equation=AP/PD=(mB+mC)/mA={fmt_frac(ratio)}", "equation"),
                dsl(f"check: final AP/PD={fmt_frac(ratio)}", "check"),
            )
            answer = fmt_frac(ratio)
            numeric = float(ratio)
            question = _geo_question(
                rng,
                task="find AP/PD by mass points",
                data=f"masses A:B:C={fmt_int(ma)}:{fmt_int(mb)}:{fmt_int(mc)}",
                gate="side ratios consistent",
            )
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("complex_plane_geometry_21_14")
class ComplexPlaneGeometryGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.14"

    @property
    def problem_types(self) -> List[str]:
        return ["unit_circle_angle", "rotation_image"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "rotation_image":
            x, y = rng.choice([(1, 0), (0, 1), (9, 10), (99, -100), (1_000, 999)])
            out = (-y, x)
            steps = (
                *_req(rng,
                    given=f"z={fmt_int(x)}+{fmt_int(y)}i, rotation by i",
                    goal="image iz",
                    construct="complex plane axes; witness=unit_i",
                    nondegenerate="scale_axis_nonzero",
                    precondition="multiplication_by_i_is_90_degree_rotation",
                    use="complex_rotation_model",
                ),
                dsl(f"derive_property: equation=i({fmt_int(x)}+{fmt_int(y)}i)={fmt_int(out[0])}+{fmt_int(out[1])}i", "equation"),
                dsl(f"check: final image=({fmt_int(out[0])},{fmt_int(out[1])})", "check"),
            )
            answer = f"({fmt_int(out[0])},{fmt_int(out[1])})"
            question = _geo_question(
                rng,
                task="rotate z by multiplying by i",
                data=f"z={fmt_int(x)}+{fmt_int(y)}i",
                gate="complex-plane axes",
            )
            numeric = None
        else:
            theta = _angle(rng)
            steps = (
                *_req(rng,
                    given=f"a,b on unit circle, arg(b/a)={fmt_degree(theta)}",
                    goal="angle(AOB)",
                    construct="unit circle centered O; witness=complex_points_a_b",
                    nondegenerate="a!=0, b!=0, a!=b unless theta=0",
                    precondition="points_on_unit_circle",
                    use="complex_argument_angle",
                ),
                dsl(f"derive_property: equation=angle(AOB)=arg(b/a)={fmt_degree(theta)}", "equation"),
                dsl(f"check: final angle(AOB)={fmt_degree(theta)}", "check"),
            )
            answer = fmt_degree(theta)
            question = _geo_question(
                rng,
                task="find directed central angle AOB",
                data=f"arg(b/a)={fmt_degree(theta)}",
                gate="points on unit circle",
            )
            numeric = float(theta)
        return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("geometry_multi_lemma_assembly_21_15")
class GeometryMultiLemmaAssemblyGenerator(_DeepGeometryBase):
    @property
    def stage(self) -> str:
        return "21.15"

    @property
    def problem_types(self) -> List[str]:
        return ["cyclic_then_tangent_angle", "parallel_then_cyclic_angle"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        theta = rng.choice([1, 2, 45, 90, 100, 178])
        opposite = 180 - theta  # computed opposite angle: the load-bearing scalar
        # Honest single-leaf cyclic opposite-angle relation (mirrors stage 19.9):
        # angle_C is NOT stated in the question or given -- the model computes it
        # from angle_A alone. The old lemma:/depends_on:/assemble: framing was a
        # spurious single-leaf "assembly" (decorative L_gate) whose answer
        # collapsed to the constant "assembled"; dropped per the honest-C3 policy
        # so the required level stays base C2 and the answer carries angle_C.
        # One theorem for both lanes: the question states the same data and the same task
        # in both, so a lane-specific theorem name was a hidden choice (Q-DSL W3). The lane
        # stays a problem_type (tool lanes are keyed by it); it no longer changes the trace.
        theorem = "cyclic_opposite_angles"
        steps = (
            dsl(f"given: preconditions={{P0}}; P0:ABCD cyclic; angle_A={fmt_degree(theta)}", "given"),
            dsl("goal: opposite_angle angle_C", "goal"),
            dsl(f"route: theorem_gate use={theorem}; precondition=cyclic_ABCD; nondegenerate=convex_cyclic_quad", "route"),
            dsl("normalize: convention=directed_angle_mod_180", "normalize"),
            dsl("precondition_check: single_nondegenerate_cyclic_angle_case=true", "precondition_check"),
            dsl(f"use_theorem: {theorem}", "use_theorem"),
            dsl(f"derive_property: angle_C=180°-angle_A=180°-{fmt_degree(theta)}={fmt_degree(opposite)}", "equation"),
            dsl(f"derive_property: cyclic_opposite_angles angle_A+angle_C={fmt_int(theta)}+{fmt_int(opposite)}=180", "derive_property"),
            dsl("check: final cyclic_opposite_angles=180", "check"),
            dsl(f"answer: {fmt_int(opposite)}", "answer"),
        )
        question = _geo_question(
            rng,
            task="find the opposite angle angle_C of the cyclic quadrilateral",
            data=f"ABCD cyclic, angle_A={fmt_degree(theta)}",
            gate="cyclic opposite-angle relation",
        )
        return _problem(question=question, steps=steps, answer=fmt_int(opposite), stage=self.stage, problem_type=problem_type, numeric_answer=float(opposite))
