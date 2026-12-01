from __future__ import annotations

from collections import Counter
import random

import olympiad_data.generators.calculus_foundations  # noqa: F401
import olympiad_data.generators.linear_algebra  # noqa: F401
import olympiad_data.generators.ml_math_bridge  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace

from ._line_budgets import line_budget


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


def _surface_suffix(question: str) -> str:
    words = question.strip().split()
    return " ".join(words[-6:])


def _assert_seeded_question_variety(generator_name: str, base_seed: int) -> None:
    generator = GeneratorRegistry.get(generator_name)
    questions = tuple(
        generator.generate(_rng=random.Random(base_seed + seed)).question_template
        for seed in range(12)
    )
    suffix_counts = Counter(_surface_suffix(question) for question in questions)

    assert len(set(questions)) >= 5
    assert suffix_counts.most_common(1)[0][1] <= 6


def test_owned_domain_question_surfaces_do_not_collapse_to_generic_suffixes():
    for index, name in enumerate(LINEAR_NAMES + CALCULUS_NAMES + ML_NAMES, start=1):
        _assert_seeded_question_variety(name, 32000 + index * 100)


# stage32/33 migrated to the 2026-07-19 trace_dsl computation grammar; 36/37
# remain on the legacy given:family= / verified_by: surface for now.
_NEW_GRAMMAR_NAMES = frozenset(LINEAR_NAMES + CALCULUS_NAMES + ML_NAMES)


def test_owned_domain_generators_emit_valid_compact_strategy_dsl():
    for seed, name in enumerate(LINEAR_NAMES + CALCULUS_NAMES + ML_NAMES):
        generator = GeneratorRegistry.get(name)
        for problem_type in (None, "edge"):
            problem = generator.generate(problem_type=problem_type, _rng=random.Random(seed))
            report = verify_strategy_trace(problem.steps)
            lines = tuple(step.content for step in problem.steps)

            assert report.valid, (name, problem.problem_type, report.errors)
            blocked_markers = ("TO" + "DO", "FIX" + "ME")
            assert not any(marker in line for line in lines for marker in blocked_markers)

            if name in _NEW_GRAMMAR_NAMES:
                # New grammar: no family= given, no in-trace b64, a route:
                # tactic line, verifier payload out-of-band. Line budgets live
                # in _line_budgets.py so this module and the 31/34/35 one
                # cannot drift apart on the same stage.
                cap = line_budget(name)
                assert 3 <= len(lines) <= cap, (name, problem.problem_type, len(lines))
                assert lines[0].startswith("given:")
                assert any(line.startswith("route:") for line in lines)
                assert not any("b64:" in line for line in lines)
                assert problem.cert_payload and problem.cert_payload.startswith("b64:")
            else:
                assert 9 <= len(lines) <= 12
                assert lines[0].startswith("given: family=")
                assert any(line.startswith("verified_by:") for line in lines)


def test_linear_algebra_edge_generators_are_explicit_rejections():
    # New grammar uses the brace-free "rejected:<reason>" answer convention.
    cases = {
        "stage32_matrix_multiplication_32_4": "rejected:incompatible_dimensions",
        "stage32_linear_system_32_5": {"rejected:inconsistent_system", "rejected:nonunique_system"},
        "stage32_inverse_32_8": "rejected:singular_matrix",
    }
    for name, expected in cases.items():
        problem = GeneratorRegistry.get(name).generate(problem_type="edge", _rng=random.Random(0))
        if isinstance(expected, set):
            assert problem.answer in expected, (name, problem.answer)
        else:
            assert problem.answer == expected, (name, problem.answer)


def test_ml_edge_generators_are_explicit_rejections():
    cases = {
        "stage37_kl_divergence_37_4": "rejected:undefined_kl",
        "stage37_standardization_37_6": "rejected:sigma_zero",
        "stage37_linear_regression_37_7": "rejected:denominator_zero",
        "stage37_confusion_metrics_37_11": "rejected:metric_denominator_zero",
    }
    for name, expected in cases.items():
        problem = GeneratorRegistry.get(name).generate(problem_type="edge", _rng=random.Random(0))
        assert problem.answer == expected
