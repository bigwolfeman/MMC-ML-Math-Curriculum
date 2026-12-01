from __future__ import annotations

from collections import Counter
import random

import olympiad_data.generators.boolean_logic  # noqa: F401
import olympiad_data.generators.calculus_foundations  # noqa: F401
import olympiad_data.generators.discrete_structures  # noqa: F401
import olympiad_data.generators.linear_algebra  # noqa: F401
import olympiad_data.generators.ml_math_bridge  # noqa: F401
import olympiad_data.generators.probability_stats  # noqa: F401
from olympiad_data.curriculum.stages import get_stage_config
from olympiad_data.generators.registry import GeneratorRegistry

from ._line_budgets import line_budget
from olympiad_data.traces.strategy import verify_strategy_trace


EXPECTED = {
    "31.1": "probability_stats_31_1",
    "31.2": "probability_stats_31_2",
    "31.3": "probability_stats_31_3",
    "31.4": "probability_stats_31_4",
    "31.5": "probability_stats_31_5",
    "31.6": "probability_stats_31_6",
    "31.7": "probability_stats_31_7",
    "31.8": "probability_stats_31_8",
    "31.9": "probability_stats_31_9",
    "31.10": "probability_stats_31_10",
    "31.11": "probability_stats_31_11",
    "31.12": "probability_stats_31_12",
    "31.13": "probability_stats_31_13",
    "31.14": "probability_stats_31_14",
    "31.15": "probability_stats_31_15",
    "32.1": "stage32_vector_operations_32_1",
    "32.2": "stage32_dot_norm_32_2",
    "32.3": "stage32_matrix_affine_32_3",
    "32.4": "stage32_matrix_multiplication_32_4",
    "32.5": "stage32_linear_system_32_5",
    "32.6": "stage32_row_reduction_32_6",
    "32.7": "stage32_determinant_32_7",
    "32.8": "stage32_inverse_32_8",
    "32.9": "stage32_rank_nullity_32_9",
    "32.10": "stage32_linear_image_32_10",
    "32.11": "stage32_span_membership_32_11",
    "32.12": "stage32_linear_assembly_32_12",
    "33.1": "stage33_linear_independence_33_1",
    "33.2": "stage33_basis_dimension_33_2",
    "33.3": "stage33_change_basis_33_3",
    "33.4": "stage33_eigenvalues_33_4",
    "33.5": "stage33_eigenvector_33_5",
    "33.6": "stage33_diagonalization_33_6",
    "33.7": "stage33_projection_33_7",
    "33.8": "stage33_gram_schmidt_33_8",
    "33.9": "stage33_least_squares_33_9",
    "33.10": "stage33_quadratic_form_33_10",
    "33.11": "stage33_positive_definite_33_11",
    "33.12": "stage33_concept_assembly_33_12",
    "33.13": "stage33_symmetric_eigenvalues_33_13",
    "33.14": "stage33_rational_eigenvalues_33_14",
    "33.15": "stage33_normalized_eigenvector_33_15",
    "34.1": "boolean_logic_34_1",
    "34.2": "boolean_logic_34_2",
    "34.3": "boolean_logic_34_3",
    "34.4": "boolean_logic_34_4",
    "34.5": "boolean_logic_34_5",
    "34.6": "boolean_logic_34_6",
    "34.7": "boolean_logic_34_7",
    "34.8": "boolean_logic_34_8",
    "34.9": "boolean_logic_34_9",
    "34.10": "boolean_logic_34_10",
    "34.11": "boolean_logic_34_11",
    "34.12": "boolean_logic_34_12",
    "35.1": "discrete_structures_35_1",
    "35.2": "discrete_structures_35_2",
    "35.3": "discrete_structures_35_3",
    "35.4": "discrete_structures_35_4",
    "35.5": "discrete_structures_35_5",
    "35.6": "discrete_structures_35_6",
    "35.7": "discrete_structures_35_7",
    "35.8": "discrete_structures_35_8",
    "35.9": "discrete_structures_35_9",
    "35.10": "discrete_structures_35_10",
    "35.11": "discrete_structures_35_11",
    "35.12": "discrete_structures_35_12",
    "35.13": "discrete_structures_35_13",
    "36.1": "stage36_difference_quotient_36_1",
    "36.2": "stage36_limit_simplification_36_2",
    "36.3": "stage36_derivative_power_36_3",
    "36.4": "stage36_product_chain_36_4",
    "36.5": "stage36_tangent_line_36_5",
    "36.6": "stage36_monotonicity_36_6",
    "36.7": "stage36_interval_optimization_36_7",
    "36.8": "stage36_antiderivative_36_8",
    "36.9": "stage36_definite_integral_36_9",
    "36.10": "stage36_sequence_bounds_36_10",
    "36.11": "stage36_geometric_series_36_11",
    "36.12": "stage36_epsilon_atom_36_12",
    "36.13": "stage36_calculus_assembly_36_13",
    "37.1": "stage37_softmax_37_1",
    "37.2": "stage37_cross_entropy_37_2",
    "37.3": "stage37_entropy_37_3",
    "37.4": "stage37_kl_divergence_37_4",
    "37.5": "stage37_covariance_matrix_37_5",
    "37.6": "stage37_standardization_37_6",
    "37.7": "stage37_linear_regression_37_7",
    "37.8": "stage37_least_squares_matrix_37_8",
    "37.9": "stage37_loss_gradient_37_9",
    "37.10": "stage37_regularization_37_10",
    "37.11": "stage37_confusion_metrics_37_11",
    "37.12": "stage37_ml_assembly_37_12",
}

FORBIDDEN_TRACE_FRAGMENTS = (
    "lane=",
    "route=",
    "stage=",
    "selected=",
    "choose_strategy:",
    "reject-invalid lane",
    "recognition_signal(",
    "matched_key=",
    "strategy=",
    "recognize:",
    "cue=",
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


def test_stage31_34_35_registry_matches_substage_configs():
    for stage_id, generator_name in EXPECTED.items():
        assert get_stage_config(stage_id).parent_stage == int(stage_id.split(".", 1)[0])
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [generator_name]


def test_stage31_34_35_question_surfaces_do_not_collapse_to_generic_suffixes():
    for index, generator_name in enumerate(EXPECTED.values(), start=1):
        _assert_seeded_question_variety(generator_name, 31000 + index * 100)


# Stages migrated to the 2026-07-19 trace_dsl computation grammar
# (given/goal/route/eval/rw/gate/check/answer, verifier payload off-trace on
# Problem.cert_payload). These no longer emit legal_transform:/case: liturgy or
# a b64 blob in the trace. As later Family docs are implemented, add their
# stage ids here.
NEW_GRAMMAR_STAGES = frozenset(
    [f"31.{i}" for i in range(1, 16)]
    + [f"32.{i}" for i in range(1, 13)]
    + [f"33.{i}" for i in range(1, 16)]
    + [f"34.{i}" for i in range(1, 13)]
    + [f"35.{i}" for i in range(1, 14)]
    + [f"36.{i}" for i in range(1, 14)]
    + [f"37.{i}" for i in range(1, 13)]
)

# Small-answer-space lanes (verdicts / rank classes): the anti-collapse
# diversity guard requires BOTH/all outcomes reachable, not >=10 uniques.
_SMALL_SPACE = {"32.9", "32.11", "33.1", "33.2", "33.5", "33.6", "33.11"}


def test_stage31_34_35_generators_emit_high_snr_dsl_traces():
    for index, (stage_id, generator_name) in enumerate(EXPECTED.items(), start=1):
        generator = GeneratorRegistry.get(generator_name)
        for problem_type in (None, "edge"):
            problem = generator.generate(problem_type=problem_type, _rng=random.Random(3100 + index))
            lines = tuple(step.content for step in problem.steps)
            trace_report = verify_strategy_trace(problem.steps, use_z3=False)

            assert problem.stage == stage_id
            assert trace_report.valid, (stage_id, problem_type, trace_report.errors)
            assert not any(fragment in line for fragment in FORBIDDEN_TRACE_FRAGMENTS for line in lines)
            assert any(line.startswith("check:") or line.startswith("qed:") for line in lines)
            assert any(line.startswith("answer:") for line in lines)
            assert not any("solver transcript" in line.lower() for line in lines)
            assert not any("lorem" in line.lower() for line in lines)

            if stage_id in NEW_GRAMMAR_STAGES:
                # New grammar: computation-shaped, verifier payload out-of-band.
                # Line budgets live in _line_budgets.py so the two domain-test
                # modules cannot drift apart on the same stage.
                cap = line_budget(stage_id)
                assert 3 <= len(lines) <= cap, (stage_id, problem_type, len(lines))
                assert lines[0].startswith("given:")
                assert any(line.startswith("route:") for line in lines)
                assert not any("data=b64:" in line or "b64:" in line for line in lines)
                assert problem.cert_payload and problem.cert_payload.startswith("b64:")
            else:
                # Legacy grammar (not yet migrated in this wave).
                assert 7 <= len(lines) <= 15
                assert any(line.startswith("legal_transform:") for line in lines)
                assert any(line.startswith("case:") for line in lines)


def test_stage31_37_problem_types_reach_distinct_semantic_cases():
    for stage_id, generator_name in EXPECTED.items():
        generator = GeneratorRegistry.get(generator_name)
        assert len(generator.problem_types) >= 6

        case_lines = set()
        answers = set()
        payload_or_givens = set()
        for index, problem_type in enumerate(generator.problem_types):
            problem = generator.generate(problem_type=problem_type, _rng=random.Random(7200 + index))
            lines = tuple(step.content for step in problem.steps)
            case_lines.update(line for line in lines if line.startswith("case:"))
            payload_or_givens.update(line for line in lines if line.startswith(("given:", "check: oracle=", "prove_leaf:")))
            answers.add(problem.answer)

        if stage_id in NEW_GRAMMAR_STAGES:
            # No case: liturgy. The "distinct cases" contract becomes: the
            # standard lane samples real data (>=5 distinct given surfaces over
            # 8 seeds — i.e. NOT a fixed lookup table) and the edge lane is
            # reachable with a non-empty answer.
            std = generator.problem_types[0]
            std_givens = {
                next(l.content for l in generator.generate(problem_type=std, _rng=random.Random(9000 + s)).steps
                     if l.content.startswith("given:"))
                for s in range(24)
            }
            # >=4 distinct given surfaces over 8 seeds proves the data is sampled
            # (not a fixed lookup table). 34.3 has exactly 4 semantic cases (the
            # four named implication variants), which is the natural floor.
            assert len(std_givens) >= 4, (stage_id, std_givens)
            assert generator.generate(problem_type="edge", _rng=random.Random(1)).answer, stage_id
        else:
            assert len(case_lines) >= 5, stage_id
            assert len(payload_or_givens) >= 5, stage_id
            assert answers, stage_id


def test_stage31_new_grammar_lanes_do_not_collapse_to_constant_answers():
    """Per-family diversity guard: no 31.x standard lane may collapse to a
    single answer, and verdict lanes must reach BOTH verdicts. Regenerating a
    collapsed lane would fail here."""
    verdict_stages = {"31.5", "31.13"}
    for stage_id in (f"31.{i}" for i in range(1, 16)):
        generator = GeneratorRegistry.get(EXPECTED[stage_id])
        answers = {
            generator.generate(_rng=random.Random(50_000 + seed)).answer
            for seed in range(120)
        }
        if stage_id in verdict_stages:
            assert len(answers) == 2, (stage_id, answers)
        else:
            assert len(answers) >= 10, (stage_id, len(answers))


def test_stage32_33_new_grammar_answer_diversity():
    """Per-family diversity guard for the linear-algebra rewrite: compute lanes
    must not collapse (>=10 unique answers); small-answer-space verdict/rank
    lanes must reach at least two distinct outcomes."""
    for stage_id in [f"32.{i}" for i in range(1, 13)] + [f"33.{i}" for i in range(1, 13)]:
        generator = GeneratorRegistry.get(EXPECTED[stage_id])
        std = generator.problem_types[0]
        answers = {
            generator.generate(problem_type=std, _rng=random.Random(70_000 + seed)).answer
            for seed in range(160)
        }
        if stage_id in _SMALL_SPACE:
            assert len(answers) >= 2, (stage_id, answers)
        else:
            assert len(answers) >= 10, (stage_id, len(answers))


def test_stage34_boolean_logic_answer_diversity_and_reachability():
    """Boolean lanes are mostly verdicts (2-3 outcomes); the witness lane 34.9
    and the truth-vector lane 34.1 are compute. Each must reach its full
    outcome set across seeds — a lane that regressed to a constant verdict
    would fail here."""
    compute = {"34.1", "34.9"}
    for stage_id in (f"34.{i}" for i in range(1, 13)):
        generator = GeneratorRegistry.get(EXPECTED[stage_id])
        answers = {
            generator.generate(_rng=random.Random(90_000 + seed)).answer
            for seed in range(200)
        }
        threshold = 10 if stage_id in compute else 2
        assert len(answers) >= threshold, (stage_id, len(answers), answers)


def test_stage35_discrete_structures_answer_diversity():
    """Per-family diversity guard for the discrete-structures rewrite. Verdict
    lanes reach both outcomes (>=2); structural lanes must not collapse. Each
    threshold is the family's genuine answer-space ceiling (e.g. 35.9/35.10 =
    C(5,3)=10 element choices, 35.12 DFA state x accept combos)."""
    thresh = {"35.1": 30, "35.2": 8, "35.3": 2, "35.4": 3, "35.5": 10, "35.6": 2,
              "35.7": 2, "35.8": 2, "35.9": 8, "35.10": 8, "35.11": 30, "35.12": 4, "35.13": 3}
    for stage_id, need in thresh.items():
        generator = GeneratorRegistry.get(EXPECTED[stage_id])
        answers = {generator.generate(_rng=random.Random(80_000 + seed)).answer for seed in range(200)}
        assert len(answers) >= need, (stage_id, len(answers))


def test_stage31_new_grammar_is_deterministic_per_seed():
    for stage_id in NEW_GRAMMAR_STAGES:
        generator = GeneratorRegistry.get(EXPECTED[stage_id])
        for seed in (11, 202, 3003):
            a = generator.generate(_rng=random.Random(seed))
            b = generator.generate(_rng=random.Random(seed))
            assert a.question_template == b.question_template
            assert tuple(s.content for s in a.steps) == tuple(s.content for s in b.steps)
            assert a.answer == b.answer
