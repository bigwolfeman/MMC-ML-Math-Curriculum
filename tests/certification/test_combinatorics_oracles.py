from dataclasses import replace
import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry


def _generated(name: str, *, seed: int, problem_type: str | None = None):
    generator = GeneratorRegistry.get(name)
    return generator.generate(problem_type=problem_type, _rng=random.Random(seed))


def _problem(
    *,
    steps: tuple[str, ...],
    answer: str,
    problem_type: str,
    stage: str = "combinatorics-fixture",
) -> Problem:
    return Problem(
        question_template="combinatorics fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=answer,
        stage=stage,
        domain=Domain.COMBINATORICS,
        problem_type=problem_type,
        difficulty=1.0,
        numeric_answer=float(answer.replace(",", "")),
    )


def _exact_count_check(report):
    return next(check for check in report.checks if check.kind == "combinatorics_exact_count")


def test_stage15_fixed_point_count_reaches_c2():
    problem = _generated(
        "complement_counting_15_1",
        seed=0,
        problem_type="at_least_one_fixed_point",
    )

    report = build_certification_report(problem, required_level="C2")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert any(
        check.kind == "combinatorics_exact_count" and check.status.value == "verified"
        for check in report.checks
    )


def test_stage20_burnside_count_reaches_c2():
    problem = _generated("burnside_fixed_point_20_2", seed=0)

    report = build_certification_report(problem, required_level="C2")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert any("cycle_orbit_colorings" in check.message for check in report.checks)


def test_stage15_decision_problems_reach_c2():
    # 2026-07-20 rewrite: duplicate_residue became a computed count; the genuine
    # decision lanes are parity/domino/checker.
    for name, problem_type in (
        ("invariant_strategy_15_5", "domino_coloring_obstruction"),
        ("invariant_strategy_15_5", "parity_reachability"),
        ("invariant_strategy_15_5", "checker_jump_color"),
    ):
        problem = _generated(name, seed=0, problem_type=problem_type)

        report = build_certification_report(problem, required_level="C2")

        assert report.accepted, report.checks
        assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
        assert any(
            check.kind == "combinatorics_decision" and check.status.value == "verified"
            for check in report.checks
        )


def test_stage15_duplicate_residue_is_now_a_computed_count():
    problem = _generated("pigeonhole_15_7", seed=0, problem_type="duplicate_residue")

    report = build_certification_report(problem, required_level="C2")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    assert any(
        check.kind == "combinatorics_exact_count" and check.status.value == "verified"
        for check in report.checks
    )


def test_subset_count_check_binds_semantic_leaf_id():
    problem = _generated("aime_combinatorics_19_4", seed=0)

    report = build_certification_report(problem, required_level="C2")

    check = _exact_count_check(report)
    assert check.status.value == "verified"
    assert "certifies_leaf=L_count" in check.details


def test_regular_graph_count_check_binds_semantic_leaf_id():
    problem = _generated(
        "combinatorics_proof_assembly_28_6",
        seed=0,
        problem_type="core",
    )

    report = build_certification_report(problem, required_level="C2")

    check = _exact_count_check(report)
    assert check.status.value == "verified"
    assert "certifies_leaf=L1" in check.details


def test_exact_count_does_not_bind_from_verified_by_alone():
    problem = _problem(
        steps=(
            "given: set_size=4, forced_elements=1",
            "goal: fixture",
            "signals: fixture",
            "recognize: strategy=proof_assembly, cue=fixture",
            "claim: P0 one marked element is forced",
            "lemma: L_count placeholder leaf",
            "depends_on: L_count <- {P0}",
            "count_total: subsets=8",
            "verified_by: L_count <- combinatorics_exact_count",
            "assemble: target <- {L_count}",
            "check: deps={L_count}; branches_exhaustive=single",
            "answer: 8",
        ),
        answer="8",
        problem_type="subsets_containing_marked_element",
    )

    report = build_certification_report(problem, required_level="C2")

    check = _exact_count_check(report)
    assert check.status.value == "verified"
    assert "certifies_leaf=L_count" not in check.details


def test_wrong_combinatorics_count_is_refuted():
    problem = _generated(
        "complement_counting_15_1",
        seed=0,
        problem_type="at_least_one_fixed_point",
    )
    wrong = replace(problem, answer=str(int(problem.answer.replace(",", "")) + 1))

    report = build_certification_report(wrong, required_level="C2")

    assert not report.accepted
    assert any(
        check.kind == "combinatorics_exact_count" and check.status.value == "refuted"
        for check in report.checks
    )


def test_odd_regular_graph_degree_leaf_is_refuted():
    # 2026-07-19 rewrite: 15.16 states {n} vertices / each degree {d} as concrete
    # word data. An odd degree sum is INFEASIBLE (no simple graph); claiming a
    # numeric edge count for it must be refuted (the oracle recomputes feasibility
    # from the honest data, no silent degree mutation).
    gen = GeneratorRegistry.get("degree_feasibility_15_16")
    infeasible = next(
        (gen.generate(_rng=random.Random(seed)) for seed in range(300) if gen.generate(_rng=random.Random(seed)).answer == "infeasible"),
        None,
    )
    assert infeasible is not None, "no infeasible (odd degree sum) 15.16 sample found"

    wrong = replace(infeasible, answer="1", symbolic_answer="1")
    report = build_certification_report(wrong, required_level="C2")

    assert not report.accepted
    assert any(
        check.backend == "python" and check.status.value == "refuted"
        for check in report.checks
    )


def test_combinatorics_proof_assembly_binds_exact_leaves_for_c3():
    problem = _generated("combinatorics_multi_lemma_assembly_20_15", seed=0)

    report = build_certification_report(problem, required_level="C3")

    assert report.accepted, report.checks
    assert report.required_level is CertificationLevel.C3_PROOF_ASSEMBLY
    assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY
    assert any(
        check.kind == "combinatorics_exact_count"
        and "certifies_leaf=L2" in check.details
        for check in report.checks
    )
    assert any(
        check.kind == "combinatorics_interval_cardinality"
        and "certifies_leaf=L1" in check.details
        for check in report.checks
    )
