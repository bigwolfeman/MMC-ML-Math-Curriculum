import pytest
from dataclasses import replace
import random

from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators import formalization_bridge  # noqa: F401
from olympiad_data.generators import mixed_assembly  # noqa: F401
from olympiad_data.generators import olympiad_capstone  # noqa: F401
from olympiad_data.generators.base import Problem, ReasoningStep
from olympiad_data.generators.geometry import synthesis_deep  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry


def _problem(*, steps: tuple[str, ...], answer: str = "assembled") -> Problem:
    return Problem(
        question_template="fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=answer,
        stage="proof-fixture",
        domain=Domain.ALGEBRA,
        problem_type="proof_graph_fixture",
        difficulty=1.0,
    )


def _check(report, check_id: str):
    return next(check for check in report.checks if check.id == check_id)


def _replace_step(problem: Problem, old: str, new: str) -> Problem:
    steps = []
    replaced = False
    for step in problem.steps:
        if step.content == old and not replaced:
            steps.append(replace(step, content=new))
            replaced = True
        else:
            steps.append(step)
    assert replaced, old
    return replace(problem, steps=tuple(steps), numeric_answer=None)


def test_geometry_coordinate_distance_leaf_reaches_c2():
    problem = GeneratorRegistry.get("geometry_leaf_verification_18_5").generate(
        _rng=random.Random(7)
    )

    report = build_certification_report(problem, required_level="C2")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert _check(report, "geometry_coordinate_distance").status.value == "verified"


def test_inversion_formula_leaf_reaches_c2():
    problem = GeneratorRegistry.get("inversion_circle_line_21_11").generate(
        problem_type="line_to_circle",
        _rng=random.Random(0),
    )

    report = build_certification_report(problem, required_level="C2")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    inversion_check = _check(report, "geometry_inversion_formula")
    assert inversion_check.status.value == "verified"
    assert inversion_check.kind == "exact_inversion_formula"


def test_inversion_formula_refutes_wrong_answer():
    original = GeneratorRegistry.get("inversion_circle_line_21_11").generate(
        problem_type="circle_through_center_to_line",
        _rng=random.Random(0),
    )
    problem = replace(original, answer="999", numeric_answer=None)

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert report.achieved_level is CertificationLevel.C0_SHAPE_VALID
    inversion_check = _check(report, "geometry_inversion_formula")
    assert inversion_check.status.value == "refuted"
    assert "answer='999'" in inversion_check.details[-1]


def test_structural_proof_assembly_does_not_promote_to_c3_without_leaf_certificates():
    problem = _problem(
        steps=(
            "given: preconditions={P0}; P0:a,b real",
            "goal: assemble final proof of target inequality",
            "signals: named leaves and dependency graph are present",
            "recognize: strategy=proof_assembly, cue=structural_graph_without_certificates",
            "claim: P0 a,b real",
            "lemma: L_expand square expansion leaf",
            "depends_on: L_expand <- {P0}",
            "lemma: L_nonneg square nonnegative leaf",
            "depends_on: L_nonneg <- {P0}",
            "assemble: target <- {L_expand,L_nonneg}",
            "check: deps={L_expand,L_nonneg}; branches_exhaustive=single",
            "answer: assembled",
        )
    )

    report = build_certification_report(problem, required_level="C3")

    assert not report.accepted
    assert report.achieved_level is CertificationLevel.C0_SHAPE_VALID
    missing = _check(report, "proof_leaf_certificates")
    assert missing.status.value == "unknown"
    assert missing.kind == "missing_leaf_certificates"


def test_proof_graph_oracle_rejects_dependency_cycles():
    problem = _problem(
        steps=(
            "given: preconditions={P0}; P0:a,b real",
            "goal: prove target inequality",
            "signals: verified leaves must all reach assembly",
            "recognize: strategy=proof_assembly, cue=verified_leaves_plus_dependency_graph",
            "claim: P0 a,b real",
            "lemma: L1 first leaf",
            "depends_on: L1 <- {L2}",
            "lemma: L2 second leaf",
            "depends_on: L2 <- {L1}",
            "assemble: target <- {L1,L2}",
            "check: deps={L1,L2}; branches_exhaustive=single",
            "answer: proof assembled",
        )
    )

    report = build_certification_report(problem, required_level="C3")

    assert not report.accepted
    graph_check = _check(report, "proof_dependency_graph")
    assert graph_check.status.value == "refuted"
    assert any("contains cycle" in detail for detail in graph_check.details)


def test_stage21_generated_geometry_leaves_reach_c2():
    cases = [
        ("directed_angles_21_1", "sum_mod_180", "geometry_directed_angle"),
        ("prove_cyclic_21_2", "equal_products", "geometry_cyclic_predicate"),
        ("prove_cyclic_21_2", "equal_angles", "geometry_cyclic_predicate"),
        ("prove_tangent_parallel_21_3", "parallel_boundary", "geometry_parallel_predicate"),
        ("prove_tangent_parallel_21_3", "tangent_boundary", "geometry_tangent_predicate"),
        ("auxiliary_point_21_4", "point_on_circle", "geometry_auxiliary_construction"),
        ("auxiliary_point_21_4", "point_on_line", "geometry_auxiliary_construction"),
        ("auxiliary_parallel_perpendicular_21_5", "perpendicular_foot", "geometry_auxiliary_construction"),
        ("auxiliary_parallel_perpendicular_21_5", "parallel_through_point", "geometry_auxiliary_construction"),
        ("miquel_configurations_21_7", "complete_quadrilateral", "theorem_preconditions"),
        ("miquel_configurations_21_7", "triangle_sides", "theorem_preconditions"),
        ("simson_pedal_21_8", "simson_line", "geometry_simson_coordinate"),
        ("homothety_scale_chain_21_12", "signed_external_center", "geometry_homothety_scale"),
        ("complex_plane_geometry_21_14", "rotation_image", "geometry_complex_plane"),
    ]

    for name, problem_type, check_id in cases:
        problem = GeneratorRegistry.get(name).generate(
            problem_type=problem_type,
            _rng=random.Random(0),
        )

        report = build_certification_report(problem, required_level="C2")

        assert report.accepted, (name, problem_type, report.checks)
        assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
        assert _check(report, check_id).status.value == "verified"


def test_stage21_directed_angle_refutes_wrong_final_angle():
    original = GeneratorRegistry.get("directed_angles_21_1").generate(
        problem_type="sum_mod_180",
        _rng=random.Random(0),
    )
    final = next(step.content for step in original.steps if step.content.startswith("check: final directed_angle(x)="))
    bad = _replace_step(original, final, "check: final directed_angle(x)=999°")

    report = build_certification_report(bad, required_level="C2")

    assert not report.accepted
    check = _check(report, "geometry_directed_angle")
    assert check.status.value == "refuted"
    assert any("expected" in detail for detail in check.details)


def test_stage21_tangent_refutes_wrong_power_product():
    original = GeneratorRegistry.get("prove_tangent_parallel_21_3").generate(
        problem_type="tangent_boundary",
        _rng=random.Random(0),
    )
    bad = _replace_step(
        original,
        "derive_property: equation=10^2=4*25",
        "derive_property: equation=10^2=4*24",
    )

    report = build_certification_report(bad, required_level="C2")

    assert not report.accepted
    check = _check(report, "geometry_tangent_predicate")
    assert check.status.value == "refuted"
    assert any("derive operands" in detail for detail in check.details)


def test_stage21_simson_refutes_missing_collinearity_target():
    original = GeneratorRegistry.get("simson_pedal_21_8").generate(
        problem_type="simson_line",
        _rng=random.Random(0),
    )
    bad = _replace_step(
        original,
        "check: final collinear(X,Y,Z)",
        "check: final not_collinear(X,Y,Z)",
    )

    report = build_certification_report(bad, required_level="C2")

    assert not report.accepted
    check = _check(report, "geometry_simson_coordinate")
    assert check.status.value == "refuted"
    assert "final Simson collinearity predicate is missing" in check.details


def test_stage21_miquel_refutes_missing_theorem_precondition():
    original = GeneratorRegistry.get("miquel_configurations_21_7").generate(
        problem_type="complete_quadrilateral",
        _rng=random.Random(0),
    )
    precondition = next(
        step.content
        for step in original.steps
        if step.content.startswith("precondition_check: theorem=miquel")
    )
    bad = _replace_step(
        original,
        precondition,
        precondition.replace(
            "known={base_circles_well_defined,distinct_intersections}",
            "known={base_circles_well_defined}",
        ),
    )

    report = build_certification_report(bad, required_level="C2")

    assert not report.accepted
    check = _check(report, "theorem_preconditions")
    assert check.status.value == "refuted"
    assert any("distinct_intersections" in detail for detail in check.details)


def test_stage21_homothety_refutes_wrong_composite_scale():
    original = GeneratorRegistry.get("homothety_scale_chain_21_12").generate(
        problem_type="two_step_chain",
        _rng=random.Random(0),
    )
    final = next(step.content for step in original.steps if step.content.startswith("check: final composite_scale="))
    bad = _replace_step(original, final, "check: final composite_scale=0")

    report = build_certification_report(bad, required_level="C2")

    assert not report.accepted
    check = _check(report, "geometry_homothety_scale")
    assert check.status.value == "refuted"
    assert any("expected" in detail for detail in check.details)


def test_generated_stage19_9_cyclic_reaches_c2_with_honest_angle_leaf():
    # 2026-07-19 trace-grammar rewrite: 19.9 is now an honest single-leaf C2
    # cyclic-angle problem. It does NOT pre-state angle_C in the given (which
    # would leak the answer); the oracle recomputes angle_C = 180 - angle_A and
    # the answer is that computed opposite angle. (Was a gamed C3 with a
    # singleton branch_exhaustive: modulus=1 leaf, demoted by the honest-C3
    # policy — a documented C3->C2 reclassification.)
    problem = GeneratorRegistry.get("proof_olympiad_geometry_19_9").generate(_rng=random.Random(19))

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    angle_check = _check(report, "geometry_cyclic_angle_relation")
    assert angle_check.status.value == "verified"
    # answer is the computed opposite angle, not the constant "proof assembled"
    assert problem.answer.isdigit()
    assert int(problem.answer) + int(_given_angle_a(problem)) == 180


def _given_angle_a(problem) -> str:
    import re

    given = next(s.content for s in problem.steps if s.content.startswith("given:"))
    return re.search(r"angle_A=(\d[\d,]*)", given).group(1).replace(",", "")


@pytest.mark.xfail(
    reason="19.13 (capstone) and 21.15 (family 21) are gamed-C3 assemblies demoted "
    "to C2 by the honest-C3 policy; they reach genuine C3 only after their family "
    "rewrite (band_B families 21 / capstone) lands.",
    strict=False,
)
def test_geometry_multi_lemma_assemblies_reach_c3_after_family_rewrite():
    for name in ("geometry_short_proof_assembly_19_13", "geometry_multi_lemma_assembly_21_15"):
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(19))
        report = build_certification_report(problem, policy="olympiad_certified")
        assert report.accepted, (name, report.checks)
        assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY
        assert _check(report, "geometry_cyclic_angle_relation").status.value == "verified"


def test_stage21_geometry_multi_lemma_assembly_refutes_wrong_angle_sum():
    original = GeneratorRegistry.get("geometry_multi_lemma_assembly_21_15").generate(
        _rng=random.Random(21),
    )
    derive = next(
        step.content
        for step in original.steps
        if step.content.startswith("derive_property: cyclic_opposite_angles")
    )
    bad = _replace_step(original, derive, derive.rsplit("=", 1)[0] + "=179")

    report = build_certification_report(bad, policy="olympiad_certified")

    assert not report.accepted
    angle_check = _check(report, "geometry_cyclic_angle_relation")
    assert angle_check.status.value == "refuted"
    assert any("expected 180" in detail for detail in angle_check.details)


def test_stage19_geometry_assembly_refutes_wrong_cyclic_angle_sum():
    original = GeneratorRegistry.get("proof_olympiad_geometry_19_9").generate(
        _rng=random.Random(19),
    )
    derive = next(
        step.content
        for step in original.steps
        if step.content.startswith("derive_property: cyclic_opposite_angles")
    )
    bad = _replace_step(original, derive, derive.rsplit("=", 1)[0] + "=179")

    report = build_certification_report(bad, policy="olympiad_certified")

    assert not report.accepted
    angle_check = _check(report, "geometry_cyclic_angle_relation")
    assert angle_check.status.value == "refuted"
    assert any("expected 180" in detail for detail in angle_check.details)
