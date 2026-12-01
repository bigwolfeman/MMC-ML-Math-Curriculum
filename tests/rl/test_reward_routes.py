from __future__ import annotations

from math import isfinite

import pytest

from olympiad_data.rl.reward_routes import (
    DEFAULT_REWARD_ROUTES,
    FailureSummaryUseSignal,
    NumericVerifierDistanceSignal,
    ProofCheckpointSignal,
    ReflectionUseSignal,
    RetryImprovementSignal,
    RewardRouteId,
    RewardSignalBundle,
    SyntaxQualitySignal,
    VerifierGateSignal,
    score_reward_route,
    score_reward_routes,
)
from olympiad_data.rl.schema import GateStatus, Visibility


def _gate(phase: str, status: GateStatus, *, visible_to_policy: bool = False) -> VerifierGateSignal:
    return VerifierGateSignal(
        phase=phase,
        gate="answer_exact",
        status=status,
        visible_to_policy=visible_to_policy,
    )


POSITIVE_CASES = {
    RewardRouteId.FINAL_ANSWER_EXACTNESS: RewardSignalBundle(
        gate_signals=(_gate("grade", GateStatus.VERIFIED),),
    ),
    RewardRouteId.RETRY_IMPROVEMENT: RewardSignalBundle(
        gate_signals=(
            _gate("grade_1", GateStatus.REFUTED),
            _gate("grade_2", GateStatus.VERIFIED),
        ),
        retry_improvement=(
            RetryImprovementSignal(initial_gate_phase="grade_1", retry_gate_phase="grade_2"),
        ),
    ),
    RewardRouteId.REFLECTION_USEFULNESS: RewardSignalBundle(
        gate_signals=(
            _gate("grade_1", GateStatus.REFUTED),
            _gate("grade_2", GateStatus.VERIFIED),
        ),
        reflection_use=(
            ReflectionUseSignal(
                reflection_phase="reflect",
                initial_gate_phase="grade_1",
                retry_gate_phase="grade_2",
                token_count=9,
            ),
        ),
    ),
    RewardRouteId.SYNTAX_QUALITY: RewardSignalBundle(
        syntax_quality=(
            SyntaxQualitySignal(
                phase="answer",
                parser="math_answer_v1",
                ok=True,
                required_artifacts_present=True,
            ),
        ),
    ),
    RewardRouteId.NUMERIC_VERIFIER_DISTANCE: RewardSignalBundle(
        numeric_distances=(
            NumericVerifierDistanceSignal(
                phase="grade",
                verifier="numeric_distance",
                absolute_error=0.05,
                tolerance=0.1,
                max_error=1.0,
            ),
        ),
    ),
    RewardRouteId.PROOF_PARTIAL_CREDIT: RewardSignalBundle(
        proof_checkpoints=(
            ProofCheckpointSignal(checkpoint_id="lemma_a", certified=True, weight=1.0),
            ProofCheckpointSignal(checkpoint_id="lemma_b", certified=True, weight=2.0),
        ),
    ),
    RewardRouteId.SANITIZED_FAILURE_SUMMARY_USE: RewardSignalBundle(
        failure_summary_use=(
            FailureSummaryUseSignal(
                phase="attempt_2",
                summary_visibility=Visibility.SANITIZED,
                sanitization_passed=True,
                required_terms=("sign error", "denominator"),
                action_text="I fixed the denominator and corrected the sign error before retrying.",
            ),
        ),
    ),
}


NEGATIVE_CASES = {
    RewardRouteId.FINAL_ANSWER_EXACTNESS: RewardSignalBundle(
        gate_signals=(_gate("grade", GateStatus.REFUTED),),
    ),
    RewardRouteId.RETRY_IMPROVEMENT: RewardSignalBundle(
        gate_signals=(
            _gate("grade_1", GateStatus.REFUTED),
            _gate("grade_2", GateStatus.REFUTED),
        ),
        retry_improvement=(
            RetryImprovementSignal(initial_gate_phase="grade_1", retry_gate_phase="grade_2"),
        ),
    ),
    RewardRouteId.REFLECTION_USEFULNESS: RewardSignalBundle(
        gate_signals=(
            _gate("grade_1", GateStatus.REFUTED),
            _gate("grade_2", GateStatus.VERIFIED),
        ),
        reflection_use=(
            ReflectionUseSignal(
                reflection_phase="reflect",
                initial_gate_phase="grade_1",
                retry_gate_phase="grade_2",
                token_count=0,
            ),
        ),
    ),
    RewardRouteId.SYNTAX_QUALITY: RewardSignalBundle(
        syntax_quality=(
            SyntaxQualitySignal(
                phase="answer",
                parser="math_answer_v1",
                ok=False,
                required_artifacts_present=False,
            ),
        ),
    ),
    RewardRouteId.NUMERIC_VERIFIER_DISTANCE: RewardSignalBundle(
        numeric_distances=(
            NumericVerifierDistanceSignal(
                phase="grade",
                verifier="numeric_distance",
                absolute_error=2.0,
                tolerance=0.1,
                max_error=1.0,
            ),
        ),
    ),
    RewardRouteId.PROOF_PARTIAL_CREDIT: RewardSignalBundle(
        proof_checkpoints=(
            ProofCheckpointSignal(checkpoint_id="lemma_a", certified=False, weight=1.0),
            ProofCheckpointSignal(checkpoint_id="lemma_b", certified=False, weight=2.0),
        ),
    ),
    RewardRouteId.SANITIZED_FAILURE_SUMMARY_USE: RewardSignalBundle(
        failure_summary_use=(
            FailureSummaryUseSignal(
                phase="attempt_2",
                summary_visibility=Visibility.SANITIZED,
                sanitization_passed=True,
                required_terms=("sign error", "denominator"),
                action_text="I will try a different computation.",
            ),
        ),
    ),
}


@pytest.mark.parametrize("route_id", tuple(RewardRouteId))
def test_reward_route_fires_for_positive_signal(route_id: RewardRouteId):
    score = score_reward_route(route_id, POSITIVE_CASES[route_id])

    assert score.route is route_id
    assert score.fired
    assert 0.0 < score.value <= 1.0
    assert isfinite(score.value)


@pytest.mark.parametrize("route_id", tuple(RewardRouteId))
def test_reward_route_does_not_fire_for_negative_signal(route_id: RewardRouteId):
    score = score_reward_route(route_id, NEGATIVE_CASES[route_id])

    assert score.route is route_id
    assert not score.fired
    assert score.value == 0.0
    assert isfinite(score.value)


def test_default_reward_routes_return_distinguishable_bounded_counts():
    scores = score_reward_routes(
        RewardSignalBundle(
            gate_signals=(
                _gate("grade", GateStatus.VERIFIED),
                _gate("grade_1", GateStatus.REFUTED),
                _gate("grade_2", GateStatus.VERIFIED),
            ),
            retry_improvement=(
                RetryImprovementSignal(initial_gate_phase="grade_1", retry_gate_phase="grade_2"),
            ),
            reflection_use=(
                ReflectionUseSignal(
                    reflection_phase="reflect",
                    initial_gate_phase="grade_1",
                    retry_gate_phase="grade_2",
                    token_count=4,
                ),
            ),
            syntax_quality=(
                SyntaxQualitySignal(phase="answer", parser="math_answer_v1", ok=True),
                SyntaxQualitySignal(phase="reflect", parser="plain_text_nonempty_v1", ok=False),
            ),
            numeric_distances=(
                NumericVerifierDistanceSignal(
                    phase="grade",
                    verifier="numeric_distance",
                    absolute_error=0.55,
                    tolerance=0.05,
                    max_error=1.05,
                ),
            ),
            proof_checkpoints=(
                ProofCheckpointSignal(checkpoint_id="lemma_a", certified=True, weight=1.0),
                ProofCheckpointSignal(checkpoint_id="lemma_b", certified=False, weight=1.0),
            ),
            failure_summary_use=(
                FailureSummaryUseSignal(
                    phase="attempt_2",
                    summary_visibility=Visibility.SANITIZED,
                    sanitization_passed=True,
                    required_terms=("missing case", "bound"),
                    action_text="The missing case is handled, but I did not discuss the inequality.",
                ),
            ),
        )
    )

    assert len(scores) == len(DEFAULT_REWARD_ROUTES)
    by_route = {score.route: score.value for score in scores}
    assert by_route[RewardRouteId.FINAL_ANSWER_EXACTNESS] == 1.0
    assert by_route[RewardRouteId.RETRY_IMPROVEMENT] == 1.0
    assert by_route[RewardRouteId.REFLECTION_USEFULNESS] == 1.0
    assert by_route[RewardRouteId.SYNTAX_QUALITY] == 0.5
    assert by_route[RewardRouteId.NUMERIC_VERIFIER_DISTANCE] == 0.5
    assert by_route[RewardRouteId.PROOF_PARTIAL_CREDIT] == 0.5
    assert by_route[RewardRouteId.SANITIZED_FAILURE_SUMMARY_USE] == 0.5
    assert all(0.0 <= value <= 1.0 and isfinite(value) for value in by_route.values())


def test_gate_routes_ignore_policy_visible_gate_statuses():
    bundle = RewardSignalBundle(
        gate_signals=(
            _gate("grade", GateStatus.VERIFIED, visible_to_policy=True),
            _gate("grade_1", GateStatus.REFUTED, visible_to_policy=True),
            _gate("grade_2", GateStatus.VERIFIED, visible_to_policy=True),
        ),
        retry_improvement=(
            RetryImprovementSignal(initial_gate_phase="grade_1", retry_gate_phase="grade_2"),
        ),
        reflection_use=(
            ReflectionUseSignal(
                reflection_phase="reflect",
                initial_gate_phase="grade_1",
                retry_gate_phase="grade_2",
                token_count=4,
            ),
        ),
    )

    assert score_reward_route(RewardRouteId.FINAL_ANSWER_EXACTNESS, bundle).value == 0.0
    assert score_reward_route(RewardRouteId.RETRY_IMPROVEMENT, bundle).value == 0.0
    assert score_reward_route(RewardRouteId.REFLECTION_USEFULNESS, bundle).value == 0.0


def test_failure_summary_route_requires_sanitized_visible_summary():
    bundle = RewardSignalBundle(
        failure_summary_use=(
            FailureSummaryUseSignal(
                phase="attempt_2",
                summary_visibility=Visibility.HIDDEN,
                sanitization_passed=True,
                required_terms=("sign error",),
                action_text="I corrected the sign error.",
            ),
            FailureSummaryUseSignal(
                phase="attempt_2",
                summary_visibility=Visibility.SANITIZED,
                sanitization_passed=False,
                required_terms=("denominator",),
                action_text="I corrected the denominator.",
            ),
        ),
    )

    assert score_reward_route(RewardRouteId.SANITIZED_FAILURE_SUMMARY_USE, bundle).value == 0.0
