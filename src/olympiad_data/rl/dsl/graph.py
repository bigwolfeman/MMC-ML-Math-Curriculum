"""Python declaration DSL for RL rollout graphs."""

from __future__ import annotations

import inspect
from dataclasses import dataclass
from typing import Any, Mapping

from olympiad_data.rl.compiler import RolloutGraphCompiler
from olympiad_data.rl.dsl.registry import rollout_registry
from olympiad_data.rl.schema import (
    AllPredicate,
    AnyPredicate,
    ArtifactRef,
    CreditMask,
    CreditRouteSpec,
    CreditSpec,
    CreditTargetSpec,
    FailureSummarySpec,
    NotPredicate,
    PhaseKind,
    PhaseStatus,
    PhaseStatusPredicate,
    PolicyCallPhaseSpec,
    PolicyKind,
    PolicyMode,
    PolicyRoleSpec,
    PredicateSpec,
    RewardSpec,
    RolloutGraphSpec,
    TerminatePhaseSpec,
    TerminalStatus,
    VerifierPhaseSpec,
    Visibility,
)


@dataclass(frozen=True, slots=True)
class PolicyHandle:
    id: str


@dataclass(frozen=True, slots=True)
class ArtifactHandle:
    ref: ArtifactRef
    phase: str | None = None
    policy: str | None = None
    mask: CreditMask | None = None


@dataclass(frozen=True, slots=True)
class PredicateHandle:
    spec: PredicateSpec

    def __and__(self, other: "PredicateHandle") -> "PredicateHandle":
        return PredicateHandle(AllPredicate((self.spec, _predicate(other))))

    def __or__(self, other: "PredicateHandle") -> "PredicateHandle":
        return PredicateHandle(AnyPredicate((self.spec, _predicate(other))))

    def __invert__(self) -> "PredicateHandle":
        return PredicateHandle(NotPredicate(self.spec))


class SourceRefs:
    """Symbolic source artifacts available to graph declarations."""

    problem = ArtifactHandle("source.problem")
    task = ArtifactHandle("source.task")
    answer = ArtifactHandle("source.answer")


class PhaseHandle:
    """Symbolic phase reference returned by builder methods."""

    def __init__(
        self,
        builder: "RolloutBuilder",
        phase_id: str,
        *,
        policy: str | None = None,
        output_names: tuple[str, ...] = (),
    ):
        self._builder = builder
        self.id = phase_id
        self.policy = policy
        self._output_names = frozenset(output_names)

    def __getattr__(self, name: str) -> ArtifactHandle:
        if name in self._output_names:
            return ArtifactHandle(f"{self.id}.{name}", phase=self.id, policy=self.policy)
        if name in {"completed", "verified", "rejected", "unknown", "timeout", "error"}:
            return PredicateHandle(PhaseStatusPredicate(self.id, PhaseStatus(name)))
        raise AttributeError(name)

    @property
    def tokens(self) -> ArtifactHandle:
        return ArtifactHandle(
            f"{self.id}.tokens",
            phase=self.id,
            policy=self.policy,
            mask=CreditMask.PHASE_TOKENS,
        )

    def on(self, **routes: "PhaseHandle") -> "PhaseHandle":
        self._builder.set_verifier_routes(self.id, routes)
        return self


class RolloutBuilder:
    """Build a rollout graph spec using symbolic Python declarations."""

    def __init__(self, rollout_id: str):
        self.rollout_id = rollout_id
        self.source = SourceRefs()
        self._policies: dict[str, PolicyRoleSpec] = {}
        self._phases: dict[str, Any] = {}
        self._credit_routes: list[CreditRouteSpec] = []
        self._start: str | None = None

    def policy(
        self,
        policy_id: str,
        *,
        model_ref: str = "trainable",
        update: bool = True,
        shares_weights_with: PolicyHandle | str | None = None,
        generation_profile: str | None = None,
    ) -> PolicyHandle:
        if policy_id in self._policies:
            raise ValueError(f"policy {policy_id!r} already declared")
        shared = shares_weights_with.id if isinstance(shares_weights_with, PolicyHandle) else shares_weights_with
        self._policies[policy_id] = PolicyRoleSpec(
            id=policy_id,
            kind=PolicyKind.MODEL,
            model_ref=model_ref,
            update=update,
            shares_weights_with=shared,
            generation_profile=generation_profile,
        )
        return PolicyHandle(policy_id)

    def policy_call(
        self,
        phase_id: str,
        *,
        policy: PolicyHandle,
        prompt: str,
        parser: str,
        inputs: Mapping[str, ArtifactHandle],
        outputs: Mapping[str, str],
        max_tokens: int = 512,
        mode: PolicyMode | str = PolicyMode.TEXT,
        on_parse_error: PhaseStatus | str = PhaseStatus.REJECTED,
        next: PhaseHandle | str | None = None,
    ) -> PhaseHandle:
        self._require_new_phase(phase_id)
        if self._start is None:
            self._start = phase_id
        next_id = _phase_id(next) if next is not None else "__unset__"
        phase = PolicyCallPhaseSpec(
            id=phase_id,
            kind=PhaseKind.POLICY_CALL,
            policy=policy.id,
            prompt_template=prompt,
            mode=PolicyMode(mode),
            inputs={name: _artifact_ref(ref) for name, ref in inputs.items()},
            output_schema=dict(outputs),
            parser=parser,
            max_tokens=max_tokens,
            on_parse_error=PhaseStatus(on_parse_error),
            next=next_id,
        )
        self._phases[phase_id] = phase
        return PhaseHandle(
            self,
            phase_id,
            policy=policy.id,
            output_names=tuple(outputs),
        )

    def verify(
        self,
        phase_id: str,
        *,
        inputs: Mapping[str, ArtifactHandle],
        gates: tuple[str, ...] | list[str],
        failure_summary: str | None = None,
    ) -> PhaseHandle:
        self._require_new_phase(phase_id)
        phase = VerifierPhaseSpec(
            id=phase_id,
            kind=PhaseKind.VERIFIER,
            inputs={name: _artifact_ref(ref) for name, ref in inputs.items()},
            gates=tuple(gates),
            on={},
            failure_summary=(
                FailureSummarySpec(template=failure_summary, expose=Visibility.SANITIZED)
                if failure_summary is not None
                else None
            ),
        )
        self._phases[phase_id] = phase
        names = ("gate_report",) + (("failure_summary",) if failure_summary is not None else ())
        return PhaseHandle(self, phase_id, output_names=names)

    def terminate(self, phase_id: str, *, status: TerminalStatus | str) -> PhaseHandle:
        self._require_new_phase(phase_id)
        self._phases[phase_id] = TerminatePhaseSpec(
            id=phase_id,
            kind=PhaseKind.TERMINATE,
            status=TerminalStatus(status),
        )
        return PhaseHandle(self, phase_id)

    def connect(self, source: PhaseHandle, target: PhaseHandle) -> None:
        phase = self._phases[source.id]
        if not isinstance(phase, PolicyCallPhaseSpec):
            raise ValueError(f"connect source {source.id!r} is not a policy_call phase")
        self._phases[source.id] = PolicyCallPhaseSpec(
            id=phase.id,
            kind=phase.kind,
            policy=phase.policy,
            prompt_template=phase.prompt_template,
            mode=phase.mode,
            inputs=phase.inputs,
            output_schema=phase.output_schema,
            parser=phase.parser,
            max_tokens=phase.max_tokens,
            on_parse_error=phase.on_parse_error,
            next=target.id,
        )

    def set_verifier_routes(self, phase_id: str, routes: Mapping[str, PhaseHandle]) -> None:
        phase = self._phases.get(phase_id)
        if not isinstance(phase, VerifierPhaseSpec):
            raise ValueError(f"phase {phase_id!r} is not a verifier phase")
        parsed: dict[PhaseStatus, str] = {}
        for name, target in routes.items():
            parsed[PhaseStatus(name)] = target.id
        self._phases[phase_id] = VerifierPhaseSpec(
            id=phase.id,
            kind=phase.kind,
            inputs=phase.inputs,
            gates=phase.gates,
            on=parsed,
            failure_summary=phase.failure_summary,
        )

    def credit(
        self,
        route_id: str,
        *,
        when: PredicateHandle,
        target: ArtifactHandle,
        value: float,
        normalize: str | None = None,
    ) -> None:
        if target.policy is None or target.phase is None or target.mask is None:
            raise ValueError(f"credit target {target.ref!r} is not a generated token span")
        self._credit_routes.append(
            CreditRouteSpec(
                id=route_id,
                when=_predicate(when),
                reward=RewardSpec(value=value, normalize=normalize),
                target=CreditTargetSpec(
                    policy=target.policy,
                    phase=target.phase,
                    mask=target.mask,
                ),
            )
        )

    def build(
        self,
        *,
        algorithm: str = "grpo",
        group_size: int | None = None,
        registered_gates: frozenset[str] | None = None,
        registered_parsers: frozenset[str] | None = None,
    ):
        self._patch_unset_policy_nexts()
        if self._start is None:
            raise ValueError("rollout graph must declare at least one phase")
        spec = RolloutGraphSpec(
            id=self.rollout_id,
            start=self._start,
            policies=dict(self._policies),
            phases=dict(self._phases),
            credit=CreditSpec(
                algorithm=algorithm,
                routes=tuple(self._credit_routes),
                group_size=group_size,
            ),
        )
        return RolloutGraphCompiler(
            registered_gates=registered_gates,
            registered_parsers=registered_parsers,
        ).compile(spec)

    def _patch_unset_policy_nexts(self) -> None:
        phase_ids = list(self._phases)
        for index, phase_id in enumerate(phase_ids):
            phase = self._phases[phase_id]
            if not isinstance(phase, PolicyCallPhaseSpec) or phase.next != "__unset__":
                continue
            if index + 1 >= len(phase_ids):
                raise ValueError(f"policy phase {phase.id!r} has no next phase")
            self._phases[phase_id] = PolicyCallPhaseSpec(
                id=phase.id,
                kind=phase.kind,
                policy=phase.policy,
                prompt_template=phase.prompt_template,
                mode=phase.mode,
                inputs=phase.inputs,
                output_schema=phase.output_schema,
                parser=phase.parser,
                max_tokens=phase.max_tokens,
                on_parse_error=phase.on_parse_error,
                next=phase_ids[index + 1],
            )

    def _require_new_phase(self, phase_id: str) -> None:
        if phase_id in self._phases:
            raise ValueError(f"phase {phase_id!r} already declared")


def rollout(rollout_id: str):
    """Register a rollout graph declaration function."""

    def decorator(func):
        rollout_registry.register(rollout_id, func)
        return func

    return decorator


def build_rollout_graph(
    rollout_id: str,
    *,
    registered_gates: frozenset[str] | None = None,
    registered_parsers: frozenset[str] | None = None,
    algorithm: str = "grpo",
    group_size: int | None = None,
    **params: Any,
):
    func = rollout_registry.get(rollout_id)
    builder = RolloutBuilder(rollout_id)
    signature = inspect.signature(func)
    if len(signature.parameters) == 1:
        func(builder)
    else:
        func(builder, **params)
    return builder.build(
        algorithm=algorithm,
        group_size=group_size,
        registered_gates=registered_gates,
        registered_parsers=registered_parsers,
    )


def _artifact_ref(value: ArtifactHandle) -> ArtifactRef:
    if not isinstance(value, ArtifactHandle):
        raise TypeError(f"expected ArtifactHandle, got {type(value).__name__}")
    return value.ref


def _phase_id(value: PhaseHandle | str) -> str:
    if isinstance(value, PhaseHandle):
        return value.id
    if isinstance(value, str):
        return value
    raise TypeError(f"expected PhaseHandle or str, got {type(value).__name__}")


def _predicate(value: PredicateHandle) -> PredicateSpec:
    if not isinstance(value, PredicateHandle):
        raise TypeError(f"expected PredicateHandle, got {type(value).__name__}")
    return value.spec
