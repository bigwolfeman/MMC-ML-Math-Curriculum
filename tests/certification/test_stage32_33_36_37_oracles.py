from __future__ import annotations

import random
from dataclasses import replace

import olympiad_data.generators.calculus_foundations  # noqa: F401
import olympiad_data.generators.linear_algebra  # noqa: F401
import olympiad_data.generators.ml_math_bridge  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators.base import Domain, Problem, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry

LINEAR_NAMES = tuple(
    f"stage32_{name}_{index}"
    for name, index in (
        ("vector_operations", "32_1"),
        ("dot_norm", "32_2"),
        ("matrix_affine", "32_3"),
        ("matrix_multiplication", "32_4"),
        ("linear_system", "32_5"),
        ("row_reduction", "32_6"),
        ("determinant", "32_7"),
        ("inverse", "32_8"),
        ("rank_nullity", "32_9"),
        ("linear_image", "32_10"),
        ("span_membership", "32_11"),
        ("linear_assembly", "32_12"),
    )
) + tuple(
    f"stage33_{name}_{index}"
    for name, index in (
        ("linear_independence", "33_1"),
        ("basis_dimension", "33_2"),
        ("change_basis", "33_3"),
        ("eigenvalues", "33_4"),
        ("eigenvector", "33_5"),
        ("diagonalization", "33_6"),
        ("projection", "33_7"),
        ("gram_schmidt", "33_8"),
        ("least_squares", "33_9"),
        ("quadratic_form", "33_10"),
        ("positive_definite", "33_11"),
        ("concept_assembly", "33_12"),
        ("symmetric_eigenvalues", "33_13"),
        ("rational_eigenvalues", "33_14"),
        ("normalized_eigenvector", "33_15"),
    )
)

CALCULUS_NAMES = tuple(
    f"stage36_{name}_{index}"
    for name, index in (
        ("difference_quotient", "36_1"),
        ("limit_simplification", "36_2"),
        ("derivative_power", "36_3"),
        ("product_chain", "36_4"),
        ("tangent_line", "36_5"),
        ("monotonicity", "36_6"),
        ("interval_optimization", "36_7"),
        ("antiderivative", "36_8"),
        ("definite_integral", "36_9"),
        ("sequence_bounds", "36_10"),
        ("geometric_series", "36_11"),
        ("epsilon_atom", "36_12"),
        ("calculus_assembly", "36_13"),
    )
)

ML_NAMES = tuple(
    f"stage37_{name}_{index}"
    for name, index in (
        ("softmax", "37_1"),
        ("cross_entropy", "37_2"),
        ("entropy", "37_3"),
        ("kl_divergence", "37_4"),
        ("covariance_matrix", "37_5"),
        ("standardization", "37_6"),
        ("linear_regression", "37_7"),
        ("least_squares_matrix", "37_8"),
        ("loss_gradient", "37_9"),
        ("regularization", "37_10"),
        ("confusion_metrics", "37_11"),
        ("ml_assembly", "37_12"),
    )
)


def _statuses(report, check_id: str) -> list[str]:
    return [check.status.value for check in report.checks if check.id == check_id]


def test_stage32_33_linear_algebra_generators_policy_certify_c2():
    for seed, name in enumerate(LINEAR_NAMES):
        generator = GeneratorRegistry.get(name)
        for problem_type in (None, "edge"):
            problem = generator.generate(problem_type=problem_type, _rng=random.Random(seed))
            report = build_certification_report(problem, policy="olympiad_certified")

            assert report.accepted, (name, problem.problem_type, report.checks)
            assert report.required_level is CertificationLevel.C2_PROOF_LEAF
            # The 32.12/33.12 assembly lanes emit a lemma-dependency graph and
            # escalate to C3; the pure computational lanes certify at C2.
            expected = (
                {CertificationLevel.C2_PROOF_LEAF, CertificationLevel.C3_PROOF_ASSEMBLY}
                if name.endswith(("assembly_32_12", "assembly_33_12"))
                else {CertificationLevel.C2_PROOF_LEAF}
            )
            assert report.achieved_level in expected, (name, report.achieved_level)


def test_stage36_calculus_generators_policy_certify_c2():
    for seed, name in enumerate(CALCULUS_NAMES):
        generator = GeneratorRegistry.get(name)
        for problem_type in (None, "edge"):
            problem = generator.generate(problem_type=problem_type, _rng=random.Random(seed))
            report = build_certification_report(problem, policy="olympiad_certified")

            assert report.accepted, (name, problem.problem_type, report.checks)
            assert report.required_level is CertificationLevel.C2_PROOF_LEAF
            # 36.13 is a genuine 2-leaf assembly (honest C3 policy) and escalates
            # to C3; the computational lanes certify at C2.
            expected = (
                {CertificationLevel.C2_PROOF_LEAF, CertificationLevel.C3_PROOF_ASSEMBLY}
                if name.endswith("assembly_36_13")
                else {CertificationLevel.C2_PROOF_LEAF}
            )
            assert report.achieved_level in expected, (name, report.achieved_level)


def test_stage37_ml_math_generators_policy_certify_c2():
    for seed, name in enumerate(ML_NAMES):
        generator = GeneratorRegistry.get(name)
        for problem_type in (None, "edge"):
            problem = generator.generate(problem_type=problem_type, _rng=random.Random(seed))
            report = build_certification_report(problem, policy="olympiad_certified")

            assert report.accepted, (name, problem.problem_type, report.checks)
            assert report.required_level is CertificationLevel.C2_PROOF_LEAF
            # 37.12 is a genuine 2-leaf assembly (honest C3) and escalates to C3.
            expected = (
                {CertificationLevel.C2_PROOF_LEAF, CertificationLevel.C3_PROOF_ASSEMBLY}
                if name.endswith("ml_assembly_37_12")
                else {CertificationLevel.C2_PROOF_LEAF}
            )
            assert report.achieved_level in expected, (name, report.achieved_level)


def test_linear_algebra_oracle_refutes_tampered_answer():
    problem = GeneratorRegistry.get("stage32_determinant_32_7").generate(_rng=random.Random(0))
    tampered = replace(problem, answer="999")

    report = build_certification_report(tampered, policy="olympiad_certified")

    assert not report.accepted
    # New grammar: the oracle keys its check on the payload family name.
    assert _statuses(report, "determinant") == ["refuted"]


def test_calculus_oracle_refutes_tampered_derivative():
    problem = GeneratorRegistry.get("stage36_derivative_power_36_3").generate(_rng=random.Random(0))
    tampered = replace(problem, answer="bad", symbolic_answer="bad")

    report = build_certification_report(tampered, policy="olympiad_certified")

    assert not report.accepted
    # New grammar: oracle keys its check on the payload family name.
    assert _statuses(report, "derivative_polynomial") == ["refuted"]


def test_ml_math_oracle_refutes_tampered_confusion_metric():
    # problem_type=None now samples a random case (data diversity), so pin the
    # base case explicitly — the generator's first problem_type is the base case.
    generator = GeneratorRegistry.get("stage37_confusion_metrics_37_11")
    problem = generator.generate(problem_type=generator.problem_types[0], _rng=random.Random(0))
    tampered = replace(problem, answer="accuracy=1,precision=1,recall=1,f1=1")

    report = build_certification_report(tampered, policy="olympiad_certified")

    assert not report.accepted
    assert _statuses(report, "confusion_metrics") == ["refuted"]


def test_calculus_difference_quotient_denominator_zero_is_rejected_explicitly():
    problem = Problem(
        question_template="fixture",
        steps=(
            ReasoningStep("given: family=difference_quotient; p=('0', '1'); x0='1'; h='0'"),
            ReasoningStep("goal: certify zero-denominator rejection"),
            ReasoningStep("signals: symbolic_polynomial_or_exact_fraction check=calculus_difference_quotient"),
            ReasoningStep("recognize: strategy=algebra_leaf_verification, cue=calculus_difference_quotient"),
            ReasoningStep("claim: P0 finite symbolic case is declared"),
            ReasoningStep("prove_leaf: L_calc calculus_difference_quotient answer=rejected: denominator_zero"),
            ReasoningStep("verified_by: L_calc <- calculus_difference_quotient"),
            ReasoningStep("check: denominator h is nonzero before division"),
            ReasoningStep("answer: rejected: denominator_zero"),
        ),
        answer="rejected: denominator_zero",
        stage="36.1",
        domain=Domain.ALGEBRA,
        problem_type="stage36_difference_quotient_edge",
        difficulty=1.0,
        symbolic_answer="rejected: denominator_zero",
    )

    report = build_certification_report(problem, policy="olympiad_certified")

    assert report.accepted, report.checks
    assert _statuses(report, "calculus_difference_quotient") == ["verified"]
