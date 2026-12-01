from __future__ import annotations

import random
from dataclasses import replace

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators.algebra import olympiad_expansion  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry


def _oracle_verified(report, prefix: str) -> bool:
    return any(
        check.backend == "python-algebra-oracle"
        and check.id.startswith(prefix)
        and check.status.value == "verified"
        for check in report.checks
    )


def test_stage12_symbolic_algebra_oracles_reach_c1_or_better():
    # 2026-07-19 rewrite: 12.11 (taxonomy) and 12.15 (move count) recompute from
    # the given/goal surface via _check_stage12_expansion (id algebra_12_*).
    cases = [("root_taxonomy_degeneracy_12_11", "12.11"), ("algebraic_invariants_12_15", "12.15")]
    for name, stage in cases:
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(0))
        report = build_certification_report(problem, required_level="C1")

        assert problem.stage == stage
        assert report.accepted, report.checks
        assert report.achieved_level in {
            CertificationLevel.C1_ANSWER_ORACLE,
            CertificationLevel.C2_PROOF_LEAF,
        }
        assert _oracle_verified(report, "algebra_12_")


def test_stage12_strategy_oracles_reach_c2():
    # 12.1-12.8 (strategy_advanced) + 12.15 recompute independently to C2.
    stage12 = {
        "12.1": "hidden_factorization_12_1",
        "12.2": "substitution_choice_12_2",
        "12.3": "vieta_transform_12_3",
        "12.4": "symmetric_expression_12_4",
        "12.5": "parameter_cases_12_5",
        "12.6": "rationalization_conjugates_12_6",
        "12.7": "polynomial_root_constraints_12_7",
        "12.8": "identity_construction_12_8",
        "12.15": "algebraic_invariants_12_15",
    }

    for seed, (stage, name) in enumerate(stage12.items(), start=1200):
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(seed))
        report = build_certification_report(problem, required_level="C2")

        assert problem.stage == stage
        assert report.accepted, (name, report.checks)
        assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
        assert _oracle_verified(report, "algebra_12_")


def test_stage12_exact_leaf_oracle_refutes_wrong_answer():
    problem = GeneratorRegistry.get("hidden_factorization_12_1").generate(
        problem_type="hidden_factorization",
        _rng=random.Random(11),
    )
    wrong = replace(problem, answer="{999}", symbolic_answer="{999}")

    report = build_certification_report(wrong, required_level="C2")

    assert not report.accepted
    assert any(
        check.backend == "python-algebra-oracle"
        and check.id.startswith("algebra_12_")
        and check.status.value == "refuted"
        for check in report.checks
    )


def test_stage12_recompute_oracle_refutes_wrong_root_set():
    problem = GeneratorRegistry.get("polynomial_root_constraints_12_7").generate(
        problem_type="factor_theorem_chain",
        _rng=random.Random(13),
    )
    tampered = replace(problem, answer="{7,8,9}", symbolic_answer="{7,8,9}")

    report = build_certification_report(tampered, required_level="C2")

    assert not report.accepted
    assert any(
        check.backend == "python-algebra-oracle"
        and check.id.startswith("algebra_12_7")
        and check.status.value == "refuted"
        for check in report.checks
    )


def test_stage13_inequality_strategy_oracles_reach_c2():
    stage13 = {
        "13.1": "am_gm_direct_13_1",
        "13.2": "cauchy_engel_13_2",
        "13.3": "rearrangement_ordering_13_3",
        "13.4": "monotonic_bound_13_4",
        "13.5": "equality_case_tracking_13_5",
        "13.6": "symmetric_reduction_13_6",
        "13.7": "interval_splitting_13_7",
        "13.8": "prove_extremum_13_8",
    }

    for seed, (stage, name) in enumerate(stage13.items()):
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(seed))
        report = build_certification_report(problem, required_level="C2")

        assert problem.stage == stage
        assert report.accepted, (name, report.checks)
        assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
        assert _oracle_verified(report, "ineq_")


def test_stage14_functional_equation_oracles_reach_c2():
    stage14 = {
        "14.1": "plug_identity_values_14_1",
        "14.2": "compare_substitutions_14_2",
        "14.3": "injective_surjective_14_3",
        "14.4": "parity_additivity_14_4",
        "14.5": "constrained_cauchy_14_5",
        "14.6": "finite_domain_table_14_6",
        "14.7": "branch_constraints_14_7",
        "14.8": "prove_uniqueness_14_8",
    }

    for seed, (stage, name) in enumerate(stage14.items(), start=20):
        problem = GeneratorRegistry.get(name).generate(_rng=random.Random(seed))
        report = build_certification_report(problem, required_level="C2")

        assert problem.stage == stage
        assert report.accepted, (name, report.checks)
        assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
        assert _oracle_verified(report, "fe_")


def test_stage14_finite_table_oracle_refutes_wrong_answer():
    problem = GeneratorRegistry.get("finite_domain_table_14_6").generate(
        problem_type="compose_two_tables",
        _rng=random.Random(7),
    )
    wrong = replace(problem, answer="99", numeric_answer=99.0, symbolic_answer="99")

    report = build_certification_report(wrong, required_level="C2")

    assert any(
        check.backend == "python-algebra-oracle"
        and check.id == "fe_14_6_compose_two_tables"
        and check.status.value == "refuted"
        for check in report.checks
    )


def test_stage14_piecewise_oracle_rejects_wrong_answer():
    problem = GeneratorRegistry.get("branch_constraints_14_7").generate(
        problem_type="piecewise_branch_value",
        _rng=random.Random(2),
    )
    wrong = replace(problem, answer="99", numeric_answer=99.0, symbolic_answer="99")

    report = build_certification_report(wrong, required_level="C2")

    assert not report.accepted
    assert any(
        check.backend == "python-algebra-oracle"
        and check.id == "fe_14_7_piecewise_branch_value"
        and check.status.value == "refuted"
        for check in report.checks
    )


def test_functional_equation_expansion_candidate_reaches_c2():
    problem = GeneratorRegistry.get("surjective_preimage_picking_14_10").generate(
        _rng=random.Random(0)
    )

    report = build_certification_report(problem, required_level="C2")

    assert report.accepted, report.checks
    assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
    # 2026-07-19 rewrite: 14.10 preimage picking now certifies via the algebra
    # oracle's exact recompute (table preimage), not the retired fe_semantics leaf.
    assert any(
        check.backend == "python-algebra-oracle"
        and check.id.startswith("fe_14_10")
        and check.status.value == "verified"
        for check in report.checks
    ), report.checks
