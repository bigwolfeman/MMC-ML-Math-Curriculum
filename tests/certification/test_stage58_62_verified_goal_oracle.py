from __future__ import annotations

from dataclasses import replace
import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry


def _problem(steps: tuple[str, ...]) -> Problem:
    return Problem(
        question_template="fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer="assembled",
        stage="62.5",
        domain=Domain.COMPETITION,
        problem_type="verified_goal_62_5_proof_assembly",
        difficulty=1.0,
    )


def test_stage58_62_verified_goal_payload_binds_proof_assembly_leaf():
    problem = GeneratorRegistry.get("verified_goal_62_5").generate(_rng=random.Random(625))

    report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)

    assert report.accepted
    assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY
    leaf_check = next(check for check in report.checks if check.id == "proof_leaf_certificates")
    assert leaf_check.status.value == "verified"
    # Honest C3: both load-bearing leaves are independently bound to the
    # verified_mixed_assembly_exact recompute (>=2 genuine leaves + valid DAG).
    details = " ".join(leaf_check.details)
    assert "L1->verified_mixed_assembly_exact" in details
    assert "L2->verified_mixed_assembly_exact" in details


def test_stage58_62_proof_assembly_without_payload_does_not_reach_c3():
    problem = _problem(
        (
            "given: family=fixture; leaf_output=1, downstream_input=1",
            "goal: assemble fixture",
            "signals: exact objects, edge gates, and answer binding are explicit",
            "legal_transform: verified_goal finite_leaf declared",
            "claim: P0 structured finite data are declared",
            "prove_leaf: L_mix verified_goal family=fixture",
            "verified_by: L_mix <- verified_mixed_assembly_exact",
            "lemma: L_mix exact verified leaf is recomputable",
            "depends_on: L_mix <- {P0}",
            "assemble: target <- {L_mix}",
            "check: deps={L_mix}; branches_exhaustive=single",
            "answer: assembled",
        )
    )

    report = build_certification_report(problem, required_level="C3", use_z3=False)

    assert not report.accepted
    assert report.achieved_level is CertificationLevel.C0_SHAPE_VALID
    assert any(check.id == "verified_goal" and check.status.value == "unknown" for check in report.checks)
    assert any(check.id == "proof_leaf_certificates" and check.status.value == "unknown" for check in report.checks)


def test_stage58_62_visible_answer_tampering_is_refuted():
    problem = GeneratorRegistry.get("verified_goal_59_2_1").generate(_rng=random.Random(5921))
    tampered = replace(problem, answer="wrong")

    report = build_certification_report(tampered, policy="olympiad_certified", use_z3=False)

    assert not report.accepted
    assert any(
        check.id == "verified_inequality_exact" and check.status.value == "refuted"
        for check in report.checks
    )
