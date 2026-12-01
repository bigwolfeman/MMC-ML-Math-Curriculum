"""Deterministic reward shaping routes for RL rollout gates."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
try:
    from enum import StrEnum
except ImportError:
    from strenum import StrEnum  # type: ignore[no-redef]
from math import isfinite
from typing import Callable, Mapping, Sequence

from olympiad_data.rl.schema import GateReport, GateStatus, Visibility


class RewardRouteId(StrEnum):
    FINAL_ANSWER_EXACTNESS = "final_answer_exactness"
    RETRY_IMPROVEMENT = "retry_improvement"
    REFLECTION_USEFULNESS = "reflection_usefulness"
    SYNTAX_QUALITY = "syntax_quality"
    NUMERIC_VERIFIER_DISTANCE = "numeric_verifier_distance"
    PROOF_PARTIAL_CREDIT = "proof_partial_credit"
    SANITIZED_FAILURE_SUMMARY_USE = "sanitized_failure_summary_use"


@dataclass(frozen=True, slots=True)
class RewardBounds:
    minimum: float = 0.0
    maximum: float = 1.0

    def clamp(self, value: float) -> float:
        if not isfinite(value):
            raise ValueError(f"reward value must be finite, got {value!r}")
        if self.minimum > self.maximum:
            raise ValueError("reward minimum cannot exceed maximum")
        return min(self.maximum, max(self.minimum, value))


@dataclass(frozen=True, slots=True)
class RewardRouteScore:
    route: RewardRouteId
    value: float
    bounds: RewardBounds

    @property
    def fired(self) -> bool:
        return self.value > self.bounds.minimum


@dataclass(frozen=True, slots=True)
class VerifierGateSignal:
    """Verifier-owned gate status; not a policy prompt artifact."""

    phase: str
    gate: str
    status: GateStatus
    visible_to_policy: bool = False


@dataclass(frozen=True, slots=True)
class RetryImprovementSignal:
    initial_gate_phase: str
    retry_gate_phase: str
    gate: str = "answer_exact"
    visible_to_policy: bool = False


@dataclass(frozen=True, slots=True)
class ReflectionUseSignal:
    reflection_phase: str
    initial_gate_phase: str
    retry_gate_phase: str
    token_count: int
    gate: str = "answer_exact"
    visible_to_policy: bool = False


@dataclass(frozen=True, slots=True)
class SyntaxQualitySignal:
    phase: str
    parser: str
    ok: bool
    required_artifacts_present: bool = True
    visible_to_policy: bool = False


@dataclass(frozen=True, slots=True)
class NumericVerifierDistanceSignal:
    """Verifier-owned distance from the target, without exposing the target."""

    phase: str
    verifier: str
    absolute_error: float
    tolerance: float
    max_error: float
    applicable: bool = True
    visible_to_policy: bool = False


@dataclass(frozen=True, slots=True)
class ProofCheckpointSignal:
    checkpoint_id: str
    certified: bool
    weight: float = 1.0
    visible_to_policy: bool = False


@dataclass(frozen=True, slots=True)
class FailureSummaryUseSignal:
    phase: str
    summary_visibility: Visibility
    sanitization_passed: bool
    required_terms: tuple[str, ...]
    action_text: str


@dataclass(frozen=True, slots=True)
class RewardSignalBundle:
    gate_signals: tuple[VerifierGateSignal, ...] = ()
    retry_improvement: tuple[RetryImprovementSignal, ...] = ()
    reflection_use: tuple[ReflectionUseSignal, ...] = ()
    syntax_quality: tuple[SyntaxQualitySignal, ...] = ()
    numeric_distances: tuple[NumericVerifierDistanceSignal, ...] = ()
    proof_checkpoints: tuple[ProofCheckpointSignal, ...] = ()
    failure_summary_use: tuple[FailureSummaryUseSignal, ...] = ()

    @classmethod
    def from_gate_reports(
        cls,
        reports: Sequence[GateReport],
        *,
        visible_to_policy: bool = False,
    ) -> "RewardSignalBundle":
        return cls(
            gate_signals=tuple(
                VerifierGateSignal(
                    phase=report.phase,
                    gate=check.gate,
                    status=check.status,
                    visible_to_policy=visible_to_policy,
                )
                for report in reports
                for check in report.checks
            )
        )

    def gate_status(self, *, phase: str, gate: str) -> GateStatus | None:
        for signal in self.gate_signals:
            if signal.visible_to_policy:
                continue
            if signal.phase == phase and signal.gate == gate:
                return signal.status
        return None

    def any_gate_verified(self, *, gate: str) -> bool:
        return any(
            signal.gate == gate
            and signal.status is GateStatus.VERIFIED
            and not signal.visible_to_policy
            for signal in self.gate_signals
        )


RouteScorer = Callable[[RewardSignalBundle], float]


@dataclass(frozen=True, slots=True)
class RewardRoute:
    route_id: RewardRouteId
    scorer: RouteScorer
    bounds: RewardBounds = field(default_factory=RewardBounds)

    def score(self, bundle: RewardSignalBundle) -> RewardRouteScore:
        value = self.bounds.clamp(self.scorer(bundle))
        return RewardRouteScore(route=self.route_id, value=value, bounds=self.bounds)


def score_reward_routes(
    bundle: RewardSignalBundle,
    routes: Sequence[RewardRoute] | None = None,
) -> tuple[RewardRouteScore, ...]:
    selected = DEFAULT_REWARD_ROUTES if routes is None else tuple(routes)
    return tuple(route.score(bundle) for route in selected)


def score_reward_route(route_id: RewardRouteId | str, bundle: RewardSignalBundle) -> RewardRouteScore:
    route_key = RewardRouteId(route_id)
    route = DEFAULT_REWARD_ROUTE_MAP[route_key]
    return route.score(bundle)


def default_reward_route_map() -> Mapping[RewardRouteId, RewardRoute]:
    return DEFAULT_REWARD_ROUTE_MAP


def _score_final_answer_exactness(bundle: RewardSignalBundle) -> float:
    return 1.0 if bundle.any_gate_verified(gate="answer_exact") else 0.0


def _score_retry_improvement(bundle: RewardSignalBundle) -> float:
    for signal in bundle.retry_improvement:
        if signal.visible_to_policy:
            continue
        initial = bundle.gate_status(phase=signal.initial_gate_phase, gate=signal.gate)
        retry = bundle.gate_status(phase=signal.retry_gate_phase, gate=signal.gate)
        if initial is GateStatus.REFUTED and retry is GateStatus.VERIFIED:
            return 1.0
    return 0.0


def _score_reflection_usefulness(bundle: RewardSignalBundle) -> float:
    for signal in bundle.reflection_use:
        if signal.visible_to_policy or signal.token_count <= 0:
            continue
        initial = bundle.gate_status(phase=signal.initial_gate_phase, gate=signal.gate)
        retry = bundle.gate_status(phase=signal.retry_gate_phase, gate=signal.gate)
        if initial is GateStatus.REFUTED and retry is GateStatus.VERIFIED:
            return 1.0
    return 0.0


def _score_syntax_quality(bundle: RewardSignalBundle) -> float:
    usable = [signal for signal in bundle.syntax_quality if not signal.visible_to_policy]
    if not usable:
        return 0.0
    passed = sum(1 for signal in usable if signal.ok and signal.required_artifacts_present)
    return passed / len(usable)


def _score_numeric_verifier_distance(bundle: RewardSignalBundle) -> float:
    scores: list[float] = []
    for signal in bundle.numeric_distances:
        if signal.visible_to_policy or not signal.applicable:
            continue
        if not all(isfinite(value) for value in (signal.absolute_error, signal.tolerance, signal.max_error)):
            continue
        if signal.absolute_error < 0.0 or signal.tolerance < 0.0 or signal.max_error <= signal.tolerance:
            continue
        if signal.absolute_error <= signal.tolerance:
            scores.append(1.0)
            continue
        remaining = signal.max_error - signal.tolerance
        scores.append(max(0.0, 1.0 - ((signal.absolute_error - signal.tolerance) / remaining)))
    if not scores:
        return 0.0
    return sum(scores) / len(scores)


def _score_proof_partial_credit(bundle: RewardSignalBundle) -> float:
    usable = [
        signal
        for signal in bundle.proof_checkpoints
        if not signal.visible_to_policy and isfinite(signal.weight) and signal.weight > 0.0
    ]
    total = sum(signal.weight for signal in usable)
    if total <= 0.0:
        return 0.0
    certified = sum(signal.weight for signal in usable if signal.certified)
    return certified / total


def _score_sanitized_failure_summary_use(bundle: RewardSignalBundle) -> float:
    scores: list[float] = []
    for signal in bundle.failure_summary_use:
        if signal.summary_visibility is not Visibility.SANITIZED or not signal.sanitization_passed:
            continue
        required_terms = tuple(
            normalized for term in signal.required_terms if (normalized := _normalize_term(term))
        )
        if not required_terms:
            continue
        action_terms = _token_set(signal.action_text)
        matched = sum(1 for term in required_terms if term in action_terms)
        scores.append(matched / len(required_terms))
    if not scores:
        return 0.0
    return sum(scores) / len(scores)


def _normalize_term(term: str) -> str:
    return " ".join(_TERM_RE.findall(term.casefold()))


def _token_set(text: str) -> frozenset[str]:
    words = tuple(_TERM_RE.findall(text.casefold()))
    terms = set(words)
    terms.update(" ".join(words[index : index + 2]) for index in range(max(0, len(words) - 1)))
    terms.update(" ".join(words[index : index + 3]) for index in range(max(0, len(words) - 2)))
    return frozenset(term for term in terms if term)


_TERM_RE = re.compile(r"[a-z0-9_]+")


DEFAULT_REWARD_ROUTES: tuple[RewardRoute, ...] = (
    RewardRoute(RewardRouteId.FINAL_ANSWER_EXACTNESS, _score_final_answer_exactness),
    RewardRoute(RewardRouteId.RETRY_IMPROVEMENT, _score_retry_improvement),
    RewardRoute(RewardRouteId.REFLECTION_USEFULNESS, _score_reflection_usefulness),
    RewardRoute(RewardRouteId.SYNTAX_QUALITY, _score_syntax_quality),
    RewardRoute(RewardRouteId.NUMERIC_VERIFIER_DISTANCE, _score_numeric_verifier_distance),
    RewardRoute(RewardRouteId.PROOF_PARTIAL_CREDIT, _score_proof_partial_credit),
    RewardRoute(RewardRouteId.SANITIZED_FAILURE_SUMMARY_USE, _score_sanitized_failure_summary_use),
)

DEFAULT_REWARD_ROUTE_MAP: Mapping[RewardRouteId, RewardRoute] = {
    route.route_id: route for route in DEFAULT_REWARD_ROUTES
}


__all__ = [
    "DEFAULT_REWARD_ROUTE_MAP",
    "DEFAULT_REWARD_ROUTES",
    "FailureSummaryUseSignal",
    "NumericVerifierDistanceSignal",
    "ProofCheckpointSignal",
    "ReflectionUseSignal",
    "RetryImprovementSignal",
    "RewardBounds",
    "RewardRoute",
    "RewardRouteId",
    "RewardRouteScore",
    "RewardSignalBundle",
    "SyntaxQualitySignal",
    "VerifierGateSignal",
    "default_reward_route_map",
    "score_reward_route",
    "score_reward_routes",
]
