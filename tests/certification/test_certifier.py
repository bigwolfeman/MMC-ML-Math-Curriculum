import importlib
import random
from dataclasses import replace

from olympiad_data.certification import (
    CertificationLevel,
    build_certification_report,
    certify_problem,
)
from olympiad_data.generators import GeneratorRegistry
from olympiad_data.generators.base import Domain, Problem, ReasoningStep


def _problem(
    *,
    steps: tuple[str, ...],
    answer: str = "42",
    numeric_answer: float | None = None,
    stage: int = 16,
    problem_type: str = "certification_fixture",
    domain: Domain = Domain.ALGEBRA,
) -> Problem:
    return Problem(
        question_template="fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=answer,
        stage=stage,
        domain=domain,
        problem_type=problem_type,
        difficulty=1.0,
        numeric_answer=numeric_answer,
    )


def test_numeric_answer_oracle_reaches_c1():
    problem = _problem(
        steps=(
            "given: value=42",
            "goal: check numeric answer",
            "signals: direct numeric fixture",
            "recognize: strategy=algebra_leaf_verification, cue=numeric_answer",
            "check: answer recomputed independently",
            "answer: 42",
        ),
        answer="42",
        numeric_answer=42.0,
        stage=12,
    )

    report = build_certification_report(problem, required_level="C1")

    assert report.accepted
    assert report.achieved_level is CertificationLevel.C1_ANSWER_ORACLE


def test_stage11_routes_through_geometry_trace_contract():
    for stage in ("11.1", "11.19"):
        problem = GeneratorRegistry.for_stage(stage)[0].generate(
            difficulty=1.0, _rng=random.Random(11001)
        )
        report = build_certification_report(
            problem, policy="olympiad_certified"
        )
        assert report.accepted, (stage, report.checks)
        trace_check = next(check for check in report.checks if check.id == "trace_shape")
        assert trace_check.backend == "geometry"


def test_stage11_geometry_contract_rejects_missing_use_step():
    problem = GeneratorRegistry.for_stage("11.1")[0].generate(
        difficulty=1.0, _rng=random.Random(11001)
    )
    broken = replace(
        problem,
        steps=tuple(
            step for step in problem.steps if not step.content.startswith("use:")
        ),
    )
    report = build_certification_report(broken, policy="olympiad_certified")
    assert not report.accepted
    assert any(check.id == "trace_shape" and check.status.value == "refuted"
               for check in report.checks)


def test_numeric_answer_oracle_rejects_wrong_answer():
    problem = _problem(
        steps=(
            "given: value=42",
            "goal: check numeric answer",
            "signals: direct numeric fixture",
            "recognize: strategy=algebra_leaf_verification, cue=numeric_answer",
            "check: answer recomputed independently",
            "answer: 41",
        ),
        answer="41",
        numeric_answer=42.0,
        stage=12,
    )

    report = build_certification_report(problem, required_level="C1")

    assert not report.accepted
    assert any(check.kind == "answer_oracle" for check in report.checks)


def test_numeric_answer_metadata_declines_non_numeric_answer_text():
    problem = _problem(
        steps=(
            "given: x==1 mod 2, x==3 mod 5",
            "goal: construct residue class if it exists",
            "signals: moduli are coprime",
            "recognize: strategy=crt_construction, cue=compatibility_gate",
            "construct: x==3 mod 10",
            "check: constructed residue satisfies both congruences",
        ),
        answer="3 mod 10",
        numeric_answer=3.0,
        stage=16,
        problem_type="modular_answer_fixture",
        domain=Domain.NUMBER_THEORY,
    )

    report = build_certification_report(problem, required_level="C2", use_z3=False)

    assert report.accepted, report.checks
    assert not any(check.kind == "answer_oracle" for check in report.checks)


def test_z3_backed_crt_leaf_reaches_c2():
    problem = _problem(
        steps=(
            "given: x==1 mod 6, x==7 mod 10",
            "goal: construct residue class if it exists",
            "signals: moduli share gcd 2",
            "recognize: strategy=crt_construction, cue=compatibility_gate",
            "construct: x=7+10t",
            "rewrite: 7+10t==1 mod 6",
            "check: residues agree modulo gcd",
        ),
        answer="compatible",
        stage=16,
        problem_type="non_coprime_crt_fixture",
    )

    report = build_certification_report(problem, required_level="C2")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert any(check.backend == "z3" and check.status.value == "verified" for check in report.checks)


def test_required_z3_unavailable_rejects_c2(monkeypatch):
    # In-process z3 blocking only reaches the in-process backend; the isolated
    # worker would import the real z3 in its own interpreter. Disable isolation
    # so this test exercises the require_z3 + unavailable rejection path.
    # (test_z3_isolation.py covers the isolated worker's own UNAVAILABLE path.)
    monkeypatch.setenv("OLYMPIAD_Z3_ISOLATION", "0")
    real_import_module = importlib.import_module

    def import_without_z3(name, package=None):
        if name == "z3":
            raise ImportError("blocked z3 import for test")
        return real_import_module(name, package)

    monkeypatch.setattr(importlib, "import_module", import_without_z3)
    problem = _problem(
        steps=(
            "given: x==1 mod 6, x==7 mod 10",
            "goal: construct residue class if it exists",
            "signals: moduli share gcd 2",
            "recognize: strategy=crt_construction, cue=compatibility_gate",
            "construct: x=7+10t",
            "rewrite: 7+10t==1 mod 6",
            "check: residues agree modulo gcd",
        ),
        answer="compatible",
        stage=16,
        problem_type="non_coprime_crt_fixture",
    )

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert any(check.status.value == "unavailable" for check in report.checks)


def test_refuted_oracle_blocks_verified_solver_promotion():
    problem = _problem(
        steps=(
            "given: f(0)=1, f(1)=3, f(0)=1",
            "goal: evaluate finite table",
            "signals: finite function table",
            "recognize: strategy=finite_domain_table, cue=table_lookup",
            "check: table is single-valued",
            "answer: 999",
        ),
        answer="999",
        numeric_answer=3.0,
        stage=14,
        problem_type="finite_table_wrong_answer_fixture",
    )

    report = build_certification_report(problem, required_level="C2")

    assert not report.accepted
    assert any(check.status.value == "verified" for check in report.checks)
    assert any(check.status.value == "refuted" for check in report.checks)


# GateFix (2026-07-20): C4 is retired -- a self-attested formal artifact grants
# no tier (AuditD hole #3). 28.15's only proof content was that artifact, so its
# honest independently-earned tier is C1, and its required level is reclassified
# to C1 (policy.py). It is a REDESIGN CANDIDATE for a real proof-leaf tier.
def test_stage28_15_policy_accepts_at_honest_c1_after_c4_retired():
    name = GeneratorRegistry.for_stage("28.15", instantiate=False)[0]
    problem = GeneratorRegistry.get(name).generate(seed=0)

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted, report.checks
    assert report.required_level is CertificationLevel.C1_ANSWER_ORACLE
    assert report.achieved_level is CertificationLevel.C1_ANSWER_ORACLE
    # The self-attested artifact is recorded but grants no tier.
    artifact = next(c for c in report.checks if c.id == "formal_artifact_0")
    assert artifact.status.value == "unknown"


def test_explicit_minimum_cannot_weaken_selected_policy():
    name = GeneratorRegistry.for_stage("28.15", instantiate=False)[0]
    problem = GeneratorRegistry.get(name).generate(seed=0)

    report = build_certification_report(
        problem,
        required_level="C0",
        policy="olympiad_certified",
    )

    assert report.accepted, report.checks
    # An explicit C0 minimum cannot weaken the policy floor (still C1).
    assert report.required_level is CertificationLevel.C1_ANSWER_ORACLE
    assert report.achieved_level is CertificationLevel.C1_ANSWER_ORACLE


def test_certify_problem_accepts_stage28_15_at_honest_tier():
    name = GeneratorRegistry.for_stage("28.15", instantiate=False)[0]
    problem = GeneratorRegistry.get(name).generate(seed=0)

    certified = certify_problem(problem, policy="olympiad_certified")

    assert certified.report.accepted
    assert certified.report.achieved_level is CertificationLevel.C1_ANSWER_ORACLE
