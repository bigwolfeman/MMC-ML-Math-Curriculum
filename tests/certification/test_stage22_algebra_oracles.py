from __future__ import annotations

import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators import olympiad_capstone  # noqa: F401
from olympiad_data.generators.algebra import olympiad_expansion  # noqa: F401
from olympiad_data.generators.base import Domain, Problem, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry


STAGE22_GENERATORS = {
    "22.1": "homogenize_then_inequality_22_1",
    "22.2": "normalize_uvw_symmetric_22_2",
    "22.3": "jensen_tangent_proof_22_3",
    "22.4": "sos_proof_assembly_22_4",
    "22.5": "equality_case_prove_reject_22_5",
    "22.6": "fe_existence_uniqueness_proof_22_6",
    "22.7": "fe_domain_specific_proof_22_7",
    "22.8": "fe_composition_orbit_proof_22_8",
    "22.9": "fe_parameter_classification_22_9",
    "22.10": "inequality_fe_mixed_bound_22_10",
    "22.11": "invalid_theorem_distractor_rejection_22_11",
    "22.12": "multi_branch_proof_assembly_22_12",
}


def _problem(*, stage: str, steps: tuple[str, ...], answer: str = "proof leaf assembled") -> Problem:
    return Problem(
        question_template="fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=answer,
        stage=stage,
        domain=Domain.ALGEBRA,
        problem_type="stage22_exact_fixture",
        difficulty=1.0,
        symbolic_answer=answer,
    )


def _oracle_statuses(report, check_id: str) -> list[str]:
    return [
        check.status.value
        for check in report.checks
        if check.backend == "python-algebra-oracle" and check.id == check_id
    ]


def _check_statuses(report, check_id: str) -> list[str]:
    return [check.status.value for check in report.checks if check.id == check_id]


def test_generated_stage22_proof_samples_expose_exactly_one_honest_c2_leaf():
    # Band-B family-22 rewrite (2026-07-19): stage 22 is an ALGEBRA PROOF-LEAF
    # on-ramp, not a multi-leaf assembly. Each substage is a single honestly
    # recomputed leaf (inequality_gap / affine_value / finite_table /
    # branch_coverage) with the computed value promoted into the answer. Under
    # the honest-C3 gate a single independently-recomputed leaf is C2, not C3
    # (documented C3->C2 reclassification, not a regression); the trace carries
    # no assemble:/lemma:/depends_on: framing so the C3 requirement never fires.
    for seed, (stage, name) in enumerate(STAGE22_GENERATORS.items()):
        problem_types = ("equality", "reject") if stage == "22.11" else ("core", "edge")
        for problem_type in problem_types:
            problem = GeneratorRegistry.get(name).generate(
                problem_type=problem_type,
                _rng=random.Random(seed),
            )

            report = build_certification_report(problem, required_level="C2")

            assert problem.stage == stage
            assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
            assert report.required_level is CertificationLevel.C2_PROOF_LEAF
            assert report.accepted, (name, problem_type, report.checks)

            verified_leaf_ids = [
                check_id
                for check_id in (
                    "algebra_inequality_gap",
                    "algebra_finite_table",
                    "algebra_affine_value",
                    "algebra_branch_coverage",
                )
                if _oracle_statuses(report, check_id) == ["verified"]
            ]
            assert len(verified_leaf_ids) == 1, (name, problem_type, report.checks)
            # the answer channel carries the recomputed value, not a status string
            assert problem.answer != "proof leaf assembled"


def test_generated_stage22_branch_leaf_is_policy_certified_c2():
    problem = GeneratorRegistry.get("multi_branch_proof_assembly_22_12").generate(_rng=random.Random(0))

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted
    assert report.required_level is CertificationLevel.C2_PROOF_LEAF
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert _oracle_statuses(report, "algebra_branch_coverage") == ["verified"]


def test_generated_stage22_leaves_are_policy_certified_c2():
    # honest single-leaf tier (see the exactly-one-leaf test above)
    for seed, (stage, name) in enumerate(STAGE22_GENERATORS.items()):
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(seed))

        report = build_certification_report(problem, policy="olympiad_certified")

        assert report.accepted, (name, report.checks)
        assert report.required_level is CertificationLevel.C2_PROOF_LEAF
        assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF


def test_stage22_exact_inequality_gap_leaf_reaches_c2():
    problem = _problem(
        stage="22.4",
        steps=(
            "given: a=5, b=2, domain=positive",
            "goal: assemble exact inequality proof leaf",
            "signals: expansion_then_nonnegative_leaf",
            "recognize: strategy=proof_assembly, cue=exact_inequality_gap",
            "claim: P0 exact positive domain ledger",
            "prove_leaf: inequality_gap value=(a-b)^2=9 equality=a!=b",
            "lemma: L1 nonnegative square leaf is exact",
            "depends_on: L1 <- {P0}",
            "assemble: target <- {L1}",
            "check: deps={L1}; exact inequality leaf recomputed",
            "answer: proof leaf assembled",
        ),
    )

    report = build_certification_report(problem, required_level="C2")

    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert not report.accepted
    assert _oracle_statuses(report, "algebra_inequality_gap") == ["verified"]


def test_stage22_exact_inequality_gap_leaf_refutes_bad_gap():
    problem = _problem(
        stage="22.4",
        steps=(
            "given: a=5, b=2, domain=positive",
            "goal: assemble exact inequality proof leaf",
            "signals: expansion_then_nonnegative_leaf",
            "recognize: strategy=proof_assembly, cue=exact_inequality_gap",
            "claim: P0 exact positive domain ledger",
            "prove_leaf: inequality_gap value=(a-b)^2=10 equality=a!=b",
            "lemma: L1 nonnegative square leaf is exact",
            "depends_on: L1 <- {P0}",
            "assemble: target <- {L1}",
            "check: deps={L1}; exact inequality leaf recomputed",
            "answer: proof leaf assembled",
        ),
    )

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert _oracle_statuses(report, "algebra_inequality_gap") == ["refuted"]


def test_exact_inequality_gap_leaf_refutes_bad_equality_witness():
    problem = _problem(
        stage="28.2",
        steps=(
            "given: a=5, b=2, domain=positive",
            "goal: assemble exact inequality proof leaf",
            "signals: expansion_then_nonnegative_leaf",
            "recognize: strategy=proof_assembly, cue=exact_inequality_gap",
            "claim: P0 exact positive domain ledger",
            "prove_leaf: inequality_gap value=(a-b)^2=9 equality=a=b",
            "lemma: L1 nonnegative square leaf is exact",
            "depends_on: L1 <- {P0}",
            "verified_by: L1 <- algebra_inequality_gap",
            "assemble: target <- {L1}",
            "check: deps={L1}; exact inequality leaf recomputed",
            "answer: proof leaf assembled",
        ),
    )

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert _oracle_statuses(report, "algebra_inequality_gap") == ["refuted"]


def test_exact_inequality_gap_leaf_without_domain_stays_unknown():
    problem = _problem(
        stage="28.2",
        steps=(
            "given: a=5, b=2",
            "goal: assemble exact inequality proof leaf",
            "signals: expansion_then_nonnegative_leaf",
            "recognize: strategy=proof_assembly, cue=exact_inequality_gap",
            "claim: P0 positive domain ledger is missing",
            "prove_leaf: inequality_gap value=(a-b)^2=9 equality=a!=b",
            "lemma: L1 nonnegative square leaf is exact",
            "depends_on: L1 <- {P0}",
            "verified_by: L1 <- algebra_inequality_gap",
            "assemble: target <- {L1}",
            "check: deps={L1}; exact inequality leaf recomputed",
            "answer: proof leaf assembled",
        ),
    )

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert _oracle_statuses(report, "algebra_inequality_gap") == ["unknown"]


def test_stage22_exact_fe_finite_table_leaf_reaches_c2():
    problem = _problem(
        stage="22.8",
        steps=(
            "given: f(0)=1, f(1)=2, f(2)=0, domain={0,1,2}",
            "goal: assemble exact FE finite-table proof leaf",
            "signals: orbit_dependency",
            "recognize: strategy=proof_assembly, cue=exact_finite_table",
            "claim: P0 finite table has one value per input",
            "prove_leaf: finite_table target=f^4(0) value=1",
            "lemma: L1 finite orbit leaf is exact",
            "depends_on: L1 <- {P0}",
            "assemble: target <- {L1}",
            "check: deps={L1}; finite table iterate recomputed",
            "answer: proof leaf assembled",
        ),
    )

    report = build_certification_report(problem, required_level="C2")

    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert not report.accepted
    assert _oracle_statuses(report, "algebra_finite_table") == ["verified"]


def test_stage22_exact_fe_affine_leaf_reaches_c2():
    problem = _problem(
        stage="22.6",
        steps=(
            "given: candidate affine function on integers",
            "goal: assemble exact FE affine proof leaf",
            "signals: candidate_and_uniqueness",
            "recognize: strategy=proof_assembly, cue=exact_affine_value",
            "claim: P0 candidate parameters are fixed",
            "prove_leaf: affine_value f(x)=2x+3 target=4 value=11",
            "lemma: L1 affine candidate value is exact",
            "depends_on: L1 <- {P0}",
            "assemble: target <- {L1}",
            "check: deps={L1}; affine value recomputed",
            "answer: proof leaf assembled",
        ),
    )

    report = build_certification_report(problem, required_level="C2")

    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert not report.accepted
    assert _oracle_statuses(report, "algebra_affine_value") == ["verified"]


def test_stage22_exact_branch_coverage_leaf_reaches_c2():
    problem = _problem(
        stage="22.12",
        steps=(
            "given: parameter k is split by residues modulo 3",
            "goal: assemble exact multi-branch proof leaf",
            "signals: branch_exhaustive_then_assemble",
            "recognize: strategy=proof_assembly, cue=exact_branch_coverage",
            "claim: P0 residue classes define all branches",
            "branch: k mod 3 cases",
            "branch_exhaustive: modulus=3 residues={0,1,2}",
            "prove_leaf: branch_coverage modulus=3 residues={0,1,2}",
            "lemma: L1 branch coverage leaf is exact",
            "depends_on: L1 <- {P0}",
            "assemble: target <- {L1}",
            "check: deps={L1}; branches are exactly exhausted",
            "answer: proof leaf assembled",
        ),
    )

    report = build_certification_report(problem, required_level="C2")

    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert not report.accepted
    assert _oracle_statuses(report, "algebra_branch_coverage") == ["verified"]


def test_generated_stage24_algebra_and_inequality_slices_are_policy_certified_c2():
    # Honest-C3 reconciliation (2026-07-20): 28.1 (affine value) and 28.2
    # (inequality gap) are GENUINELY single-computation leaves. C3 requires >=2
    # independently-recomputed leaves; a single honest leaf is C2 (maintainer FINAL).
    # Generators dropped the forced assemble: liturgy (which made
    # _requires_proof_assembly_level demand an unreachable C3 -> uncertifiable);
    # they now certify at honest C2 off the single algebra oracle recompute.
    cases = (
        ("28.1", "algebra_proof_assembly_28_1", "algebra_affine_value"),
        ("28.2", "inequality_proof_assembly_28_2", "algebra_inequality_gap"),
    )
    for seed, (stage, name, check_id) in enumerate(cases):
        for problem_type in ("core", "edge"):
            problem = GeneratorRegistry.get(name).generate(
                problem_type=problem_type,
                _rng=random.Random(seed),
            )

            report = build_certification_report(problem, policy="olympiad_certified")

            assert problem.stage == stage
            assert report.accepted, (name, problem_type, report.checks)
            assert report.required_level is CertificationLevel.C2_PROOF_LEAF
            assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
            assert _oracle_statuses(report, check_id) == ["verified"]
