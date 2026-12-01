from __future__ import annotations

import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.certification.oracles import verified_check
from olympiad_data.certification.oracles import proof_graph
from olympiad_data.core.types import Domain
from olympiad_data.generators import olympiad_capstone  # noqa: F401
from olympiad_data.generators.base import Problem, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace


def _problem(
    *,
    steps: tuple[str, ...],
    answer: str = "assembled",
    domain: Domain = Domain.COMPETITION,
    stage: str = "proof-c3-fixture",
) -> Problem:
    return Problem(
        question_template="fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=answer,
        stage=stage,
        domain=domain,
        problem_type="proof_assembly_c3_fixture",
        difficulty=1.0,
    )


def _check(report, check_id: str):
    return next(check for check in report.checks if check.id == check_id)


def test_generated_stage18_formal_atoms_reach_certified_levels_where_supported():
    # Honest levels under the genuine-multi-leaf C3 policy (maintainer ruling
    # 2026-07-19). 18.8/18.16 previously reached C3 only via a decorative
    # branch leaf glued onto a single real leaf; under the honest rule they are
    # single-computation leaves = C2. They are REDESIGN TARGETS: rewrite as
    # genuine two-leaf assemblies to earn C3 (family_18 exemplars).
    expected_levels = {
        "18.3": CertificationLevel.C2_PROOF_LEAF,
        "18.4": CertificationLevel.C2_PROOF_LEAF,
        "18.5": CertificationLevel.C2_PROOF_LEAF,
        "18.7": CertificationLevel.C2_PROOF_LEAF,
        "18.8": CertificationLevel.C2_PROOF_LEAF,
        "18.10": CertificationLevel.C2_PROOF_LEAF,
        "18.11": CertificationLevel.C2_PROOF_LEAF,
        "18.12": CertificationLevel.C2_PROOF_LEAF,
        "18.13": CertificationLevel.C2_PROOF_LEAF,
        "18.14": CertificationLevel.C2_PROOF_LEAF,
        "18.16": CertificationLevel.C2_PROOF_LEAF,
    }

    for stage, expected_level in expected_levels.items():
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(18))

        report = build_certification_report(problem, policy="olympiad_certified")

        assert report.accepted, (stage, report.checks)
        assert report.achieved_level is expected_level


def test_generated_stage19_short_assemblies_reach_c3_where_supported():
    # Honest levels under the genuine-multi-leaf C3 policy (maintainer ruling
    # 2026-07-19). Only stages with >=2 independently-recomputed leaves earn
    # C3: 19.5 (distance+CRT), 19.7 (mod-4 case leaf + QR refutation leaf),
    # 19.8 (two parity-branch coverages), 19.16 (capstone residue+angle). The
    # rest were single real leaves propped by a decorative parity branch and are
    # honestly C2 -- REDESIGN TARGETS for genuine two-leaf assemblies
    # (family_19 exemplars). All remain ACCEPTED (stage 19 is not force-C3).
    expected_levels = {
        "19.1": CertificationLevel.C2_PROOF_LEAF,
        "19.2": CertificationLevel.C2_PROOF_LEAF,
        "19.3": CertificationLevel.C2_PROOF_LEAF,
        "19.4": CertificationLevel.C2_PROOF_LEAF,
        "19.5": CertificationLevel.C3_PROOF_ASSEMBLY,
        "19.6": CertificationLevel.C2_PROOF_LEAF,
        "19.7": CertificationLevel.C3_PROOF_ASSEMBLY,
        # GateFix (2026-07-20): 19.8 was two parity branch coverages, BOTH
        # decorative (nothing in the DAG consumes either split) with no
        # independent recompute leaf. Under the honest-C3 gate a branch counts
        # only when load-bearing, so 19.8 has zero genuine leaves and no C2
        # solver leaf -> honest tier C1 (answer oracle only). REDESIGN CANDIDATE:
        # route the case split into a consuming leaf to earn a real tier.
        "19.8": CertificationLevel.C1_ANSWER_ORACLE,
        "19.9": CertificationLevel.C2_PROOF_LEAF,
        "19.10": CertificationLevel.C2_PROOF_LEAF,
        "19.11": CertificationLevel.C2_PROOF_LEAF,
        "19.12": CertificationLevel.C2_PROOF_LEAF,
        "19.13": CertificationLevel.C2_PROOF_LEAF,
        "19.14": CertificationLevel.C2_PROOF_LEAF,
        "19.15": CertificationLevel.C2_PROOF_LEAF,
        "19.16": CertificationLevel.C3_PROOF_ASSEMBLY,
        "19.17": CertificationLevel.C2_PROOF_LEAF,
        "19.18": CertificationLevel.C2_PROOF_LEAF,
    }

    for stage, expected_level in expected_levels.items():
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(19))

        report = build_certification_report(problem, policy="olympiad_certified")

        assert report.accepted, (stage, report.checks)
        assert report.achieved_level is expected_level


def test_assembly_with_unchecked_leaf_does_not_reach_c3():
    problem = _problem(
        steps=(
            "given: preconditions={P0}; A=(0,0), B=(3,4)",
            "goal: assemble claimed geometry leaf",
            "signals: checker-owned leaf plus dependency graph",
            "recognize: strategy=proof_assembly, cue=verified_leaves_plus_dependency_graph",
            "claim: P0 exact coordinate givens expose AB^2=3^2+4^2",
            "lemma: L_dist squared-distance leaf is recomputable",
            "depends_on: L_dist <- {P0}",
            "assemble: target <- {L_dist}",
            "check: AB^2=25",
            "check: deps={L_dist}; branches_exhaustive=single",
            "answer: 25",
        ),
        answer="25",
        domain=Domain.GEOMETRY,
    )

    report = build_certification_report(problem, required_level="C3")

    assert not report.accepted
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    leaf_check = _check(report, "proof_leaf_certificates")
    assert leaf_check.status.value == "unknown"
    assert any("missing explicit certificates" in detail for detail in leaf_check.details)


def _solver_certified_steps(*, bad_solver_ref: bool = False) -> tuple[str, ...]:
    graph_ref = "solver_99:simple_graph_degree" if bad_solver_ref else "solver_1:simple_graph_degree"
    return (
        "given: x==1 mod 2 and x==1 mod 4",
        "given: vertices=4, degree=2",
        "goal: assemble verified leaves into the target proof",
        "signals: solver-owned leaves plus dependency graph",
        "recognize: strategy=proof_assembly, cue=verified_solver_leaves_plus_dependency_graph",
        "claim: P0 input constraints",
        "lemma: L_crt CRT compatibility leaf",
        "depends_on: L_crt <- {P0}",
        "verified_by: L_crt <- solver_0:crt_compatibility",
        "lemma: L_graph graph existence leaf",
        "depends_on: L_graph <- {P0}",
        f"verified_by: L_graph <- {graph_ref}",
        "assemble: target <- {L_crt,L_graph}",
        "check: deps={L_crt,L_graph}; branches_exhaustive=single",
        "answer: assembled",
    )


def test_decorative_parallel_branches_do_not_reach_c3():
    # GateFix (2026-07-20), AuditD hole #1: two parallel branch coverages hung
    # off the premise P0 with nothing in the DAG consuming either split are
    # decorative -- structurally identical to the fake (append two unrelated
    # ``branch_exhaustive`` lines to any answer). A branch counts as a genuine
    # independently-recomputed leaf ONLY when it is load-bearing (some node
    # depends_on it). Neither branch here is, so the assembly has zero genuine
    # leaves and must NOT reach C3.
    problem = _problem(
        steps=(
            "given: n integer; branches are modulo 2 and modulo 3",
            "goal: assemble branch coverage leaves into the target proof",
            "signals: exact branch-coverage leaves plus dependency graph",
            "recognize: strategy=proof_assembly, cue=verified_branch_leaves_plus_dependency_graph",
            "claim: P0 integer input constraints",
            "lemma: L_parity parity branches cover all cases",
            "depends_on: L_parity <- {P0}",
            "verified_by: L_parity <- branch_exhaustive:modulus=2,residues={0,1}",
            "lemma: L_mod3 mod-three branches cover all cases",
            "depends_on: L_mod3 <- {P0}",
            "verified_by: L_mod3 <- branch_exhaustive:modulus=3,residues={0,1,2}",
            "assemble: target <- {L_parity,L_mod3}",
            "check: deps={L_parity,L_mod3}; branches_exhaustive=single",
            "answer: assembled",
        )
    )

    report = build_certification_report(problem, required_level="C3")

    assert not report.accepted
    assert report.achieved_level is not CertificationLevel.C3_PROOF_ASSEMBLY
    leaf_check = _check(report, "proof_leaf_certificates")
    assert leaf_check.status.value == "unknown"
    assert leaf_check.kind == "insufficient_genuine_leaves"
    assert any("genuine independently-recomputed leaves=[]" in d for d in leaf_check.details)


def test_stage24_imo_lite_full_trace_self_attested_artifact_grants_no_c4():
    # GateFix (2026-07-20), AuditD hole #3: C4 is retired. 28.15's formal
    # artifact self-attests verified with matching hashes but is never kernel
    # re-checked here, so it grants no tier. The trace's only proof content was
    # that artifact -> honest tier C1.
    problem = GeneratorRegistry.get("imo_lite_full_trace_28_15").generate(
        _rng=random.Random(24)
    )

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C1_ANSWER_ORACLE
    artifact = _check(report, "formal_artifact_0")
    assert artifact.status.value == "unknown"
    assert artifact.backend == "lean4"
    assert "grants no certification tier" in artifact.message


def test_generated_stage24_case_split_is_honest_c2_not_decorative_c3():
    # GateFix (2026-07-20), AuditD hole #1: 28.9 is two parallel branch coverages
    # (mod 2 and mod k) both hung off P0 with nothing consuming either split --
    # the decorative-branch pattern. Under the honest-C3 gate it earns no genuine
    # branch leaf, so it is C2 (its trace/answer leaf), not C3. Reclassified in
    # policy (28.9 -> C2, carved out of structural C3 escalation). REDESIGN
    # CANDIDATE: route a case split into a consuming leaf to earn a real C3.
    problem = GeneratorRegistry.get("case_split_heavy_proof_28_9").generate(
        _rng=random.Random(24)
    )

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted, report.checks
    assert report.required_level is CertificationLevel.C2_PROOF_LEAF
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    # The branches no longer certify as genuine C3 leaves.
    leaf_check = _check(report, "proof_leaf_certificates")
    assert leaf_check.status.value == "unknown"
    assert leaf_check.kind == "insufficient_genuine_leaves"


def test_external_report_check_reference_promotes_when_report_check_is_verified():
    # 2026-07-19 honest-C3 reconcile: C3 requires >=2 genuine leaves (the maintainer's
    # FINAL policy). A single external-report leaf is C2, not C3. This fixture is
    # now a genuine two-leaf assembly — the external geometry_coordinate_distance
    # leaf (L_dist) plus a load-bearing mod-2 branch coverage (L_cases, which
    # L_dist depends on) — so it honestly reaches C3 and still exercises the
    # external-report-check binding mechanism.
    problem = _problem(
        domain=Domain.GEOMETRY,
        answer="25",
        steps=(
            "given: A=(0,0), B=(3,4)",
            "goal: verify and assemble squared distance leaf",
            "signals: checker-owned leaf plus dependency graph",
            "recognize: strategy=proof_assembly, cue=verified_leaves_plus_dependency_graph",
            "claim: L_dist=AB^2=3^2+4^2",
            "lemma: L_cases residue parity classes cover integers",
            "depends_on: L_dist <- {L_cases}",
            "verified_by: L_cases <- branch_exhaustive:modulus=2,residues={0,1}",
            "verified_by: L_dist <- geometry_coordinate_distance",
            "assemble: target <- {L_dist,L_cases}",
            "check: AB^2=25",
            "check: deps={L_dist,L_cases}; branches_exhaustive=single",
            "answer: 25",
        ),
    )

    report = build_certification_report(problem, required_level="C3")

    assert report.accepted
    assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY
    assert _check(report, "geometry_coordinate_distance").status.value == "verified"
    assert _check(report, "geometry_coordinate_distance").details == (
        "certifies_leaf=L_dist",
    )
    leaf_check = _check(report, "proof_leaf_certificates")
    assert leaf_check.status.value == "verified"
    assert leaf_check.details == (
        "L_cases->branch_exhaustive:2",
        "L_dist->geometry_coordinate_distance",
    )


def test_external_report_check_reference_rejects_leaf_id_swap_when_bound():
    problem = _problem(
        domain=Domain.GEOMETRY,
        answer="25",
        steps=(
            "given: A=(0,0), B=(3,4)",
            "goal: reject spending a valid geometry certificate on a different leaf",
            "signals: checker-owned leaf plus dependency graph",
            "recognize: strategy=proof_assembly, cue=verified_leaves_plus_dependency_graph",
            "claim: L_dist=AB^2=3^2+4^2",
            "lemma: L_fake unrelated assembled leaf",
            "verified_by: L_fake <- geometry_coordinate_distance",
            "assemble: target <- {L_fake}",
            "check: AB^2=25",
            "check: deps={L_fake}; branches_exhaustive=single",
            "answer: 25",
        ),
    )

    report = build_certification_report(problem, required_level="C3")

    assert not report.accepted
    assert _check(report, "geometry_coordinate_distance").status.value == "verified"
    leaf_check = _check(report, "proof_leaf_certificates")
    assert leaf_check.status.value == "refuted"
    assert any("binds leaf ids ['L_dist']" in detail for detail in leaf_check.details)


def test_unbound_external_report_check_object_does_not_promote_leaf():
    problem = _problem(
        domain=Domain.COMPETITION,
        steps=(
            "given: P0",
            "goal: reject bare external check ids",
            "signals: checker-owned leaves plus dependency graph",
            "recognize: strategy=proof_assembly, cue=verified_leaves_plus_dependency_graph",
            "claim: P0 input",
            "lemma: L1 first claimed leaf",
            "depends_on: L1 <- {P0}",
            "verified_by: L1 <- external_count_check",
            "lemma: L2 second claimed leaf",
            "depends_on: L2 <- {P0}",
            "verified_by: L2 <- external_count_check",
            "assemble: target <- {L1,L2}",
            "check: deps={L1,L2}; branches_exhaustive=single",
            "answer: assembled",
        ),
    )
    trace_report = verify_strategy_trace(problem.steps)

    result = proof_graph.certify_with_external_checks(
        problem,
        trace_report,
        verified_checks=(
            verified_check(
                id="external_count_check",
                backend="fixture",
                kind="fixture",
                message="verified but unbound",
            ),
        ),
    )

    leaf_check = _check(result, "proof_leaf_certificates")
    assert leaf_check.status.value == "refuted"
    assert any("does not bind a certified leaf id" in detail for detail in leaf_check.details)


def test_external_report_check_reference_does_not_promote_without_verified_check():
    problem = _problem(
        domain=Domain.GEOMETRY,
        answer="assembled",
        steps=(
            "given: unchecked geometry setup",
            "goal: assemble claimed external leaf",
            "signals: checker-owned leaf plus dependency graph",
            "recognize: strategy=proof_assembly, cue=verified_leaves_plus_dependency_graph",
            "claim: L_fake claimed leaf",
            "verified_by: L_fake <- nonexistent_exact_check",
            "assemble: target <- {L_fake}",
            "check: deps={L_fake}; branches_exhaustive=single",
            "answer: assembled",
        ),
    )

    report = build_certification_report(problem, required_level="C3")

    assert not report.accepted
    leaf_check = _check(report, "proof_leaf_certificates")
    assert leaf_check.status.value == "unknown"
    assert any("not verified before proof assembly" in detail for detail in leaf_check.details)


def test_bad_solver_leaf_certificate_refutes_proof_assembly():
    problem = _problem(steps=_solver_certified_steps(bad_solver_ref=True))

    report = build_certification_report(problem, required_level="C3", use_z3=True)

    assert not report.accepted
    assert report.achieved_level is CertificationLevel.C0_SHAPE_VALID
    leaf_check = _check(report, "proof_leaf_certificates")
    assert leaf_check.status.value == "refuted"
    assert any("references missing solver_99" in detail for detail in leaf_check.details)
