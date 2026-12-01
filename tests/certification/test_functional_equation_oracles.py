from __future__ import annotations

import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators import olympiad_capstone  # noqa: F401
from olympiad_data.generators.base import Domain, Problem, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry


def _problem(
    *,
    steps: tuple[str, ...],
    answer: str = "finite FE witness verified",
    stage: str = "fe-fixture",
    problem_type: str = "fe_semantics_fixture",
) -> Problem:
    return Problem(
        question_template="fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=answer,
        stage=stage,
        domain=Domain.ALGEBRA,
        problem_type=problem_type,
        difficulty=1.0,
        symbolic_answer=answer,
    )


def _statuses(report, check_id: str) -> list[str]:
    return [
        check.status.value
        for check in report.checks
        if check.backend == "python-fe-oracle" and check.id == check_id
    ]


def _positive_steps(*, boundary: str = "finite_witness_only") -> tuple[str, ...]:
    return (
        "given: finite FE candidate slice",
        "goal: verify candidate on declared finite witnesses",
        "signals: finite witness set with domain and codomain ledger",
        "recognize: strategy=compare_substitutions, cue=finite_fe_candidate_check",
        "domain: finite={0,1,2}",
        "codomain: finite={1,3,5}",
        "claim: P_domain finite domain/codomain ledger",
        (
            "prove_leaf: fe_candidate candidate=f(x)=2x+1 "
            f"equation=f(x+1)=f(x)+2 witness_set={{0,1}} boundary={boundary}"
        ),
        "substitute: x=0..1; depends={P_domain}",
        "check: finite witness candidate values agree",
        "answer: finite FE witness verified",
    )


def test_fe_candidate_domain_codomain_witness_leaf_reaches_c2():
    problem = _problem(steps=_positive_steps())

    report = build_certification_report(problem, required_level="C2")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert _statuses(report, "fe_semantics") == ["verified"]


def test_generated_stage14_telescoping_trace_exposes_fe_semantics_c2():
    problem = GeneratorRegistry.get("compare_substitutions_14_2").generate(
        _rng=random.Random(0)
    )

    report = build_certification_report(problem, required_level="C2")

    assert problem.stage == "14.2"
    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    # 2026-07-19 grammar rewrite: the retired prove_leaf: fe_candidate surface
    # (python-fe-oracle "fe_semantics") is replaced by the algebra oracle's
    # exact-recompute leaf, which independently reconstructs the answer.
    assert any(
        c.backend == "python-algebra-oracle" and c.id.startswith("fe_14_2") and c.status.value == "verified"
        for c in report.checks
    ), report.checks


def test_fe_semantics_binds_external_leaf_at_c2():
    # Honest-C3 reconciliation (2026-07-20): a SINGLE external fe_semantics leaf
    # is honestly C2, not C3 (C3 needs >=2 independently-recomputed leaves).
    # Dropped the forced assembly framing (recognize=proof_assembly / lemma /
    # depends_on / assemble / deps-check) that dressed one leaf as an assembly;
    # this fixture now asserts the honest single-leaf binding at C2.
    problem = _problem(
        stage="fe-c3-fixture",
        answer="assembled",
        steps=(
            "given: finite FE candidate slice",
            "goal: recompute checked FE semantic leaf",
            "signals: finite witness set with domain and codomain ledger",
            "legal_transform: finite FE substitutions checked exactly",
            "domain: finite={0,1,2}",
            "codomain: finite={1,3,5}",
            "claim: P_domain finite domain/codomain ledger",
            (
                "prove_leaf: fe_candidate candidate=f(x)=2x+1 "
                "equation=f(x+1)=f(x)+2 witness_set={0,1} boundary=finite_witness_only"
            ),
            "substitute: x=0..1; depends={P_domain}",
            "verified_by: L1 <- fe_semantics",
            "check: final fe_candidate satisfies finite witnesses",
            "answer: assembled",
        ),
    )

    report = build_certification_report(problem, required_level="C2")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert _statuses(report, "fe_semantics") == ["verified"]


def test_fe_candidate_bad_value_is_refuted():
    problem = _problem(
        steps=(
            "given: finite FE candidate slice",
            "goal: verify candidate on declared finite witnesses",
            "signals: finite witness set with domain and codomain ledger",
            "recognize: strategy=compare_substitutions, cue=finite_fe_candidate_check",
            "domain: finite={0,1,2}",
            "codomain: finite={0,1,2}",
            "claim: P_domain finite domain/codomain ledger",
            (
                "prove_leaf: fe_candidate candidate=f(x)=x "
                "equation=f(x+1)=f(x)+2 witness_set={0,1} boundary=finite_witness_only"
            ),
            "substitute: x=0..1; depends={P_domain}",
            "check: finite witness candidate values agree",
            "answer: finite FE witness verified",
        )
    )

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert _statuses(report, "fe_semantics") == ["refuted"]


def test_fe_candidate_illegal_substitution_is_refuted():
    problem = _problem(
        steps=(
            "given: finite FE candidate slice",
            "goal: verify candidate on declared finite witnesses",
            "signals: finite witness set with domain and codomain ledger",
            "recognize: strategy=compare_substitutions, cue=finite_fe_candidate_check",
            "domain: finite={0,1,2}",
            "codomain: finite={1,3,5,7}",
            "claim: P_domain finite domain/codomain ledger",
            (
                "prove_leaf: fe_candidate candidate=f(x)=2x+1 "
                "equation=f(x+1)=f(x)+2 witness_set={0,1,2} boundary=finite_witness_only"
            ),
            "substitute: x=0..2; depends={P_domain}",
            "check: finite witness candidate values agree",
            "answer: finite FE witness verified",
        )
    )

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert _statuses(report, "fe_semantics") == ["refuted"]


def test_fe_candidate_missing_boundary_marker_stays_uncertified():
    problem = _problem(
        steps=(
            "given: finite FE candidate slice",
            "goal: verify candidate on declared finite witnesses",
            "signals: finite witness set with domain and codomain ledger",
            "recognize: strategy=compare_substitutions, cue=finite_fe_candidate_check",
            "domain: finite={0,1,2}",
            "codomain: finite={1,3,5}",
            "claim: P_domain finite domain/codomain ledger",
            "prove_leaf: fe_candidate candidate=f(x)=2x+1 equation=f(x+1)=f(x)+2 witness_set={0,1}",
            "substitute: x=0..1; depends={P_domain}",
            "check: finite witness candidate values agree",
            "answer: finite FE witness verified",
        )
    )

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert _statuses(report, "fe_semantics") == ["unknown"]


def test_fe_property_injective_finite_table_reaches_c2():
    problem = _problem(
        answer="injective certified",
        steps=(
            "given: finite FE property table",
            "goal: certify injective property before use",
            "signals: finite table exposes every input and output",
            "recognize: strategy=injective_surjective, cue=finite_property_table",
            "prove_leaf: fe_property id=P_inj property=injective domain=finite={0,1,2} codomain=finite={1,3,5} table={0->1,1->3,2->5}",
            "use_property: property=injective source=P_inj",
            "check: injective property has no duplicate output",
            "answer: injective certified",
        ),
    )

    report = build_certification_report(problem, required_level="C2")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert _statuses(report, "fe_property_semantics") == ["verified"]


def test_fe_property_surjective_finite_table_reaches_c2():
    problem = _problem(
        answer="surjective certified",
        steps=(
            "given: finite FE property table",
            "goal: certify surjective property before use",
            "signals: finite table image covers codomain",
            "recognize: strategy=injective_surjective, cue=finite_property_table",
            "prove_leaf: fe_property id=P_sur property=surjective domain=finite={0,1,2} codomain=finite={4,5} table={0->4,1->5,2->4}",
            "use_property: property=surjective source=P_sur",
            "check: surjective property image equals codomain",
            "answer: surjective certified",
        ),
    )

    report = build_certification_report(problem, required_level="C2")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert _statuses(report, "fe_property_semantics") == ["verified"]


def test_fe_property_duplicate_output_refutes_injective_claim():
    problem = _problem(
        steps=(
            "given: finite FE property table",
            "goal: reject duplicate output for injective property",
            "signals: finite table exposes duplicate output",
            "recognize: strategy=injective_surjective, cue=finite_property_table",
            "prove_leaf: fe_property id=P_inj property=injective domain=finite={0,1,2} codomain=finite={1,3,5} table={0->1,1->1,2->5}",
            "use_property: property=injective source=P_inj",
            "check: injective property has no duplicate output",
            "answer: finite FE witness verified",
        ),
    )

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert _statuses(report, "fe_property_semantics") == ["refuted"]


def test_fe_property_missing_codomain_value_refutes_surjective_claim():
    problem = _problem(
        steps=(
            "given: finite FE property table",
            "goal: reject missing codomain output for surjective property",
            "signals: finite table image misses a codomain value",
            "recognize: strategy=injective_surjective, cue=finite_property_table",
            "prove_leaf: fe_property id=P_sur property=surjective domain=finite={0,1,2} codomain=finite={4,5,6} table={0->4,1->5,2->4}",
            "use_property: property=surjective source=P_sur",
            "check: surjective property image equals codomain",
            "answer: finite FE witness verified",
        ),
    )

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert _statuses(report, "fe_property_semantics") == ["refuted"]


def test_fe_property_status_certified_without_semantics_is_refuted():
    problem = _problem(
        steps=(
            "given: finite FE property table",
            "goal: reject fake property certification",
            "signals: status text alone is not a semantic check",
            "recognize: strategy=injective_surjective, cue=finite_property_table",
            "prove_leaf: fe_property property=injective status=certified",
            "use_property: property=injective source=P_inj",
            "check: injective property has no duplicate output",
            "answer: finite FE witness verified",
        ),
    )

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert _statuses(report, "fe_property_semantics") == ["refuted"]


def test_fe_dependency_legality_refutes_unsupported_surjectivity_use():
    problem = _problem(
        steps=(
            "given: finite FE candidate slice",
            "goal: verify candidate on declared finite witnesses",
            "signals: finite witness set with domain and codomain ledger",
            "recognize: strategy=compare_substitutions, cue=finite_fe_candidate_check",
            "domain: finite={0,1,2}",
            "codomain: finite={1,3,5}",
            "claim: P_domain finite domain/codomain ledger",
            (
                "prove_leaf: fe_candidate candidate=f(x)=2x+1 "
                "equation=f(x+1)=f(x)+2 witness_set={0,1} boundary=finite_witness_only"
            ),
            "substitute: x=0..1; depends={P_domain}",
            "derive_property: surjective(f) used before certified leaf",
            "check: finite witness candidate values agree",
            "answer: finite FE witness verified",
        )
    )

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert _statuses(report, "fe_dependency_legality") == ["refuted"]


def test_generated_stage24_3_finite_domain_fe_assembly_reaches_c2():
    # Honest-C3 reconciliation (2026-07-20): 28.3 is a GENUINELY single-leaf FE
    # proof -- the fe_semantics leaf already verifies the candidate over the full
    # finite domain (boundary=exhaustive_finite_domain), so the former L2 branch
    # was redundant/decorative. C3 requires >=2 independently-recomputed leaves;
    # a single honest leaf is C2 (maintainer FINAL policy). Was a fake-C3 assertion.
    problem = GeneratorRegistry.get("fe_proof_assembly_28_3").generate(
        _rng=random.Random(24)
    )

    report = build_certification_report(problem, required_level="C2")

    assert problem.stage == "28.3"
    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert _statuses(report, "fe_semantics") == ["verified"]
