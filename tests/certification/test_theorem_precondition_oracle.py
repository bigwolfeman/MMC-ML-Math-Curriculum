from __future__ import annotations

import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators import olympiad_capstone  # noqa: F401
from olympiad_data.generators.base import Problem, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry


def _problem(steps: tuple[str, ...]) -> Problem:
    return Problem(
        question_template="fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer="proof state normalized",
        stage="theorem-precondition-fixture",
        domain=Domain.COMPETITION,
        problem_type="theorem_precondition_fixture",
        difficulty=1.0,
    )


def _check(report, check_id: str):
    return next(check for check in report.checks if check.id == check_id)


def test_theorem_precondition_subset_certifies_c2():
    problem = _problem(
        (
            "given: cyclic=true; nondegenerate=true",
            "goal: certify theorem preconditions",
            "recognize: strategy=lemma_dependency_graph, cue=theorem_precondition_fixture",
            "precondition_check: theorem=cyclic_opposite_angles required={cyclic,nondegenerate} known={cyclic,nondegenerate}",
            "check: theorem preconditions are exact",
        )
    )

    report = build_certification_report(problem, required_level="C2")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    check = _check(report, "theorem_preconditions")
    assert check.status.value == "verified"


def test_theorem_precondition_missing_required_atom_is_refuted():
    problem = _problem(
        (
            "given: cyclic=true",
            "goal: certify theorem preconditions",
            "recognize: strategy=lemma_dependency_graph, cue=theorem_precondition_fixture",
            "precondition_check: theorem=cyclic_opposite_angles required={cyclic,nondegenerate} known={cyclic}",
            "check: theorem preconditions are exact",
        )
    )

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert report.achieved_level is CertificationLevel.C0_SHAPE_VALID
    check = _check(report, "theorem_preconditions")
    assert check.status.value == "refuted"
    assert any("nondegenerate" in detail for detail in check.details)


def test_generated_stage19_repair_trace_is_policy_certified_c2():
    problem = GeneratorRegistry.get("distractor_repair_19_17").generate(
        _rng=random.Random(19)
    )

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted, report.checks
    assert report.required_level is CertificationLevel.C2_PROOF_LEAF
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert _check(report, "theorem_dependency_repair").status.value == "verified"
    assert _check(report, "theorem_distractor_rejection").status.value == "verified"


def test_generated_stage24_theorem_distractor_check_binds_semantic_leaf():
    problem = GeneratorRegistry.get("theorem_distractor_rejection_proof_28_12").generate(
        _rng=random.Random(24)
    )

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted, report.checks
    check = _check(report, "theorem_distractor_rejection")
    assert check.status.value == "verified"
    assert "certifies_leaf=L1" in check.details


def test_generated_stage24_theorem_repair_assembly_is_policy_certified_c2():
    # Honest-C3 reconciliation (2026-07-20): 28.13 is a GENUINELY single-leaf
    # proof -- one theorem application after a derived nondegeneracy repair,
    # verified by the single theorem_dependency_repair oracle. C3 requires >=2
    # independently-recomputed leaves; a single honest leaf is C2 (maintainer FINAL).
    # Generator dropped the forced assemble: liturgy; certifies at honest C2.
    problem = GeneratorRegistry.get("proof_repair_missing_lemma_28_13").generate(
        _rng=random.Random(24)
    )

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted, report.checks
    assert report.required_level is CertificationLevel.C2_PROOF_LEAF
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    theorem_check = _check(report, "theorem_dependency_repair")
    assert theorem_check.status.value == "verified"
    assert "certifies_leaf=L1" in theorem_check.details


def test_theorem_repair_leaf_swap_is_rejected_by_bound_external_check():
    problem = _problem(
        (
            "given: preconditions={P0}; cyclic=true; nondegenerate initially absent",
            "goal: insert the missing lemma before applying the theorem",
            "recognize: strategy=proof_assembly, cue=verified_theorem_repair_leaf",
            "claim: P0 cyclic predicate is declared for the quadrilateral",
            "claim: R_non inserted_lemma supplies={nondegenerate}",
            "precondition_check: id=PC_repaired theorem=cyclic_opposite_angles required={cyclic,nondegenerate} known={cyclic} repair_leaf=R_non",
            "apply_theorem: theorem=cyclic_opposite_angles check=PC_repaired",
            "lemma: L_real theorem use after inserted nondegeneracy lemma",
            "depends_on: L_real <- {P0,R_non}",
            "lemma: L_fake unrelated assembled leaf",
            "depends_on: L_fake <- {P0}",
            "verified_by: L_real <- theorem_dependency_repair",
            "verified_by: L_fake <- theorem_dependency_repair",
            "assemble: target <- {L_real,L_fake}",
            "check: deps={L_real,L_fake}; branches_exhaustive=single",
            "answer: missing lemma repaired",
        )
    )

    report = build_certification_report(problem, required_level="C3")

    assert not report.accepted
    theorem_check = _check(report, "theorem_dependency_repair")
    assert theorem_check.status.value == "verified"
    assert "certifies_leaf=L_real" in theorem_check.details
    leaf_check = _check(report, "proof_leaf_certificates")
    assert leaf_check.status.value == "refuted"
    assert any("binds leaf ids ['L_real']" in detail for detail in leaf_check.details)


def test_theorem_distractor_leaf_swap_is_rejected_by_bound_external_check():
    problem = _problem(
        (
            "given: preconditions={P0}; cyclic=true; nondegenerate=true; side_lengths=false",
            "goal: assemble the theorem-distractor rejection proof leaf",
            "recognize: strategy=proof_assembly, cue=verified_theorem_distractor_leaf",
            "claim: P0 cyclic and nondegenerate geometry predicates are declared",
            "reject: id=RJ_bad theorem=ptolemy required={cyclic,side_lengths} known={cyclic} missing_preconditions={side_lengths}",
            "precondition_check: id=PC_accept theorem=cyclic_opposite_angles required={cyclic,nondegenerate} known={cyclic,nondegenerate} role=accepted",
            "apply_theorem: theorem=cyclic_opposite_angles check=PC_accept",
            "lemma: L_real accepted theorem is legal and distractor is rejected",
            "depends_on: L_real <- {P0}",
            "lemma: L_fake unrelated assembled leaf",
            "depends_on: L_fake <- {P0}",
            "verified_by: L_real <- theorem_distractor_rejection",
            "verified_by: L_fake <- theorem_distractor_rejection",
            "assemble: target <- {L_real,L_fake}",
            "check: deps={L_real,L_fake}; branches_exhaustive=single",
            "answer: theorem distractor rejected",
        )
    )

    report = build_certification_report(problem, required_level="C3")

    assert not report.accepted
    theorem_check = _check(report, "theorem_distractor_rejection")
    assert theorem_check.status.value == "verified"
    assert "certifies_leaf=L_real" in theorem_check.details
    leaf_check = _check(report, "proof_leaf_certificates")
    assert leaf_check.status.value == "refuted"
    assert any("binds leaf ids ['L_real']" in detail for detail in leaf_check.details)
