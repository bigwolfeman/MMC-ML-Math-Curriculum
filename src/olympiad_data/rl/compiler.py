"""Compiler and validation for RL rollout graph IR."""

from __future__ import annotations

import re
from collections import deque
from typing import Mapping

from olympiad_data.rl.schema import (
    AllPredicate,
    AnyPredicate,
    ArtifactExistsPredicate,
    ArtifactRef,
    CompiledRolloutGraph,
    CreditMask,
    GateStatusPredicate,
    PhaseId,
    PhaseKind,
    PhaseSpec,
    PhaseStatus,
    PhaseStatusPredicate,
    PolicyCallPhaseSpec,
    PolicyKind,
    PredicateSpec,
    RolloutGraphSpec,
    TerminatePhaseSpec,
    ValidationError,
    VerifierPhaseSpec,
    Visibility,
)


_ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")


class RolloutGraphCompiler:
    """Validate and compile a rollout graph spec into derived lookup tables."""

    def __init__(
        self,
        *,
        registered_gates: frozenset[str] | None = None,
        registered_parsers: frozenset[str] | None = None,
    ):
        self.registered_gates = registered_gates
        self.registered_parsers = registered_parsers

    def compile(self, spec: RolloutGraphSpec) -> CompiledRolloutGraph:
        self._validate_ids(spec)
        self._validate_policies(spec)
        self._validate_phase_contracts(spec)
        self._validate_graph(spec)
        visibility = self._artifact_visibility(spec)
        phase_order = self._phase_order(spec)
        self._validate_artifact_refs(spec, visibility, phase_order)
        self._validate_credit(spec, visibility)
        return CompiledRolloutGraph(
            spec=spec,
            phase_order=tuple(phase_order),
            verifier_phases=frozenset(
                phase_id
                for phase_id, phase in spec.phases.items()
                if phase.kind is PhaseKind.VERIFIER
            ),
            policy_phases=frozenset(
                phase_id
                for phase_id, phase in spec.phases.items()
                if phase.kind is PhaseKind.POLICY_CALL
            ),
            terminal_phases=frozenset(
                phase_id
                for phase_id, phase in spec.phases.items()
                if phase.kind is PhaseKind.TERMINATE
            ),
            artifact_visibility=visibility,
        )

    def _validate_ids(self, spec: RolloutGraphSpec) -> None:
        for policy_id in spec.policies:
            _require_id(policy_id, "policy")
        for phase_id in spec.phases:
            _require_id(phase_id, "phase")
        for route in spec.credit.routes:
            _require_id(route.id, "credit route")

    def _validate_policies(self, spec: RolloutGraphSpec) -> None:
        for policy in spec.policies.values():
            if policy.kind is PolicyKind.MODEL and not policy.model_ref:
                raise ValidationError(f"model policy {policy.id!r} requires model_ref")
            if policy.kind is PolicyKind.EXTERNAL and policy.update:
                raise ValidationError(f"external policy {policy.id!r} cannot update")
            if policy.shares_weights_with is not None:
                target = spec.policies.get(policy.shares_weights_with)
                if target is None:
                    raise ValidationError(
                        f"policy {policy.id!r} shares weights with unknown policy "
                        f"{policy.shares_weights_with!r}"
                    )
                if target.kind is not PolicyKind.MODEL:
                    raise ValidationError(
                        f"policy {policy.id!r} cannot share weights with external policy "
                        f"{target.id!r}"
                    )

    def _validate_phase_contracts(self, spec: RolloutGraphSpec) -> None:
        if spec.start not in spec.phases:
            raise ValidationError(f"start phase {spec.start!r} does not exist")
        if not isinstance(spec.phases[spec.start], PolicyCallPhaseSpec):
            raise ValidationError(f"start phase {spec.start!r} must be a policy_call phase")
        for phase in spec.phases.values():
            if isinstance(phase, PolicyCallPhaseSpec):
                self._validate_policy_phase(spec, phase)
            elif isinstance(phase, VerifierPhaseSpec):
                self._validate_verifier_phase(spec, phase)
            elif isinstance(phase, TerminatePhaseSpec):
                continue
            else:
                raise ValidationError(f"unsupported phase spec {phase!r}")

    def _validate_policy_phase(self, spec: RolloutGraphSpec, phase: PolicyCallPhaseSpec) -> None:
        policy = spec.policies.get(phase.policy)
        if policy is None:
            raise ValidationError(f"phase {phase.id!r} uses unknown policy {phase.policy!r}")
        if policy.kind is not PolicyKind.MODEL:
            raise ValidationError(f"phase {phase.id!r} uses non-model policy {phase.policy!r}")
        if phase.max_tokens < 1:
            raise ValidationError(f"phase {phase.id!r} requires max_tokens >= 1")
        if self.registered_parsers is not None and phase.parser not in self.registered_parsers:
            raise ValidationError(f"phase {phase.id!r} uses unknown parser {phase.parser!r}")
        if phase.on_parse_error not in {PhaseStatus.REJECTED, PhaseStatus.ERROR}:
            raise ValidationError(
                f"phase {phase.id!r} on_parse_error must be rejected or error"
            )
        if "completion_text" not in set(phase.output_schema):
            raise ValidationError(f"phase {phase.id!r} must emit completion_text")
        if phase.next not in spec.phases:
            raise ValidationError(f"phase {phase.id!r} next target {phase.next!r} missing")

    def _validate_verifier_phase(self, spec: RolloutGraphSpec, phase: VerifierPhaseSpec) -> None:
        if not phase.gates:
            raise ValidationError(f"verifier phase {phase.id!r} requires at least one gate")
        if "answer_exact" in phase.gates and "source.answer" in set(phase.inputs.values()):
            raise ValidationError(
                f"verifier phase {phase.id!r} cannot use source.answer "
                "with answer_exact"
            )
        if self.registered_gates is not None:
            for gate in phase.gates:
                if gate not in self.registered_gates:
                    raise ValidationError(f"verifier phase {phase.id!r} uses unknown gate {gate!r}")
        required = {
            PhaseStatus.VERIFIED,
            PhaseStatus.REJECTED,
            PhaseStatus.UNKNOWN,
            PhaseStatus.TIMEOUT,
            PhaseStatus.ERROR,
        }
        missing = required.difference(phase.on)
        if missing:
            names = ", ".join(sorted(status.value for status in missing))
            raise ValidationError(f"verifier phase {phase.id!r} missing on handlers: {names}")
        for target in phase.on.values():
            if target not in spec.phases:
                raise ValidationError(f"verifier phase {phase.id!r} target {target!r} missing")
        if phase.failure_summary is not None and phase.failure_summary.expose is not Visibility.SANITIZED:
            raise ValidationError(
                f"verifier phase {phase.id!r} failure summaries must be sanitized"
            )

    def _validate_graph(self, spec: RolloutGraphSpec) -> None:
        if not any(isinstance(phase, TerminatePhaseSpec) for phase in spec.phases.values()):
            raise ValidationError("rollout graph requires at least one terminate phase")
        visited: set[PhaseId] = set()
        visiting: set[PhaseId] = set()

        def dfs(phase_id: PhaseId) -> None:
            if phase_id in visiting:
                raise ValidationError(f"cycle detected at phase {phase_id!r}")
            if phase_id in visited:
                return
            visiting.add(phase_id)
            phase = spec.phases[phase_id]
            for target in self._successors(phase):
                dfs(target)
            visiting.remove(phase_id)
            visited.add(phase_id)

        dfs(spec.start)
        unreachable = sorted(set(spec.phases).difference(visited))
        if unreachable:
            preview = ", ".join(repr(phase_id) for phase_id in unreachable[:5])
            raise ValidationError(f"unreachable phase(s): {preview}")
        for phase_id in visited:
            if self._path_reaches_terminal(spec, phase_id):
                continue
            raise ValidationError(f"phase {phase_id!r} cannot reach a terminal phase")

    def _path_reaches_terminal(self, spec: RolloutGraphSpec, start: PhaseId) -> bool:
        queue: deque[PhaseId] = deque([start])
        seen: set[PhaseId] = set()
        while queue:
            phase_id = queue.popleft()
            if phase_id in seen:
                continue
            seen.add(phase_id)
            phase = spec.phases[phase_id]
            if isinstance(phase, TerminatePhaseSpec):
                return True
            queue.extend(self._successors(phase))
        return False

    def _successors(self, phase: PhaseSpec) -> tuple[PhaseId, ...]:
        if isinstance(phase, PolicyCallPhaseSpec):
            return (phase.next,)
        if isinstance(phase, VerifierPhaseSpec):
            return tuple(phase.on.values())
        return ()

    def _phase_order(self, spec: RolloutGraphSpec) -> list[PhaseId]:
        order: list[PhaseId] = []
        seen: set[PhaseId] = set()
        queue: deque[PhaseId] = deque([spec.start])
        while queue:
            phase_id = queue.popleft()
            if phase_id in seen:
                continue
            seen.add(phase_id)
            order.append(phase_id)
            queue.extend(self._successors(spec.phases[phase_id]))
        return order

    def _artifact_visibility(self, spec: RolloutGraphSpec) -> dict[ArtifactRef, Visibility]:
        visibility: dict[ArtifactRef, Visibility] = {
            "source.problem": Visibility.PUBLIC,
            "source.answer": Visibility.HIDDEN,
            "source.task": Visibility.HIDDEN,
            "task.initial_state": Visibility.HIDDEN,
        }
        for phase in spec.phases.values():
            if isinstance(phase, PolicyCallPhaseSpec):
                for name, type_name in phase.output_schema.items():
                    ref = f"{phase.id}.{name}"
                    if type_name.endswith("?"):
                        type_name = type_name[:-1]
                    visibility[ref] = (
                        Visibility.PUBLIC
                        if type_name != "token_span"
                        else Visibility.TRAIN_ONLY
                    )
                visibility[f"{phase.id}.tokens"] = Visibility.TRAIN_ONLY
            elif isinstance(phase, VerifierPhaseSpec):
                visibility[f"{phase.id}.gate_report"] = Visibility.HIDDEN
                if phase.failure_summary is not None:
                    visibility[f"{phase.id}.failure_summary"] = Visibility.SANITIZED
        return visibility

    def _validate_artifact_refs(
        self,
        spec: RolloutGraphSpec,
        visibility: Mapping[ArtifactRef, Visibility],
        phase_order: list[PhaseId],
    ) -> None:
        phase_index = {phase_id: index for index, phase_id in enumerate(phase_order)}
        for phase in spec.phases.values():
            if isinstance(phase, PolicyCallPhaseSpec):
                for ref in phase.inputs.values():
                    self._require_ref(ref, visibility)
                    self._require_not_forward_ref(phase.id, ref, phase_index)
                    if visibility[ref] not in {Visibility.PUBLIC, Visibility.SANITIZED}:
                        raise ValidationError(
                            f"policy phase {phase.id!r} cannot read {visibility[ref].value} "
                            f"artifact {ref!r}"
                        )
            elif isinstance(phase, VerifierPhaseSpec):
                for ref in phase.inputs.values():
                    self._require_ref(ref, visibility)
                    self._require_not_forward_ref(phase.id, ref, phase_index)

    def _require_ref(
        self,
        ref: ArtifactRef,
        visibility: Mapping[ArtifactRef, Visibility],
    ) -> None:
        if ref not in visibility:
            raise ValidationError(f"unknown artifact ref {ref!r}")

    def _require_not_forward_ref(
        self,
        phase_id: PhaseId,
        ref: ArtifactRef,
        phase_index: Mapping[PhaseId, int],
    ) -> None:
        producer = ref.split(".", 1)[0]
        if producer in {"source", "task"}:
            return
        if producer not in phase_index:
            raise ValidationError(f"artifact ref {ref!r} has unknown producer {producer!r}")
        if producer == phase_id:
            raise ValidationError(f"phase {phase_id!r} cannot consume its own output {ref!r}")
        if phase_index[producer] > phase_index[phase_id]:
            raise ValidationError(f"phase {phase_id!r} cannot consume future artifact {ref!r}")

    def _validate_credit(
        self,
        spec: RolloutGraphSpec,
        visibility: Mapping[ArtifactRef, Visibility],
    ) -> None:
        if not spec.credit.routes:
            raise ValidationError("rollout graph requires at least one credit route")
        for route in spec.credit.routes:
            policy = spec.policies.get(route.target.policy)
            if policy is None:
                raise ValidationError(
                    f"credit route {route.id!r} targets unknown policy {route.target.policy!r}"
                )
            if not policy.update:
                raise ValidationError(
                    f"credit route {route.id!r} targets non-trainable policy "
                    f"{route.target.policy!r}"
                )
            target_phase = spec.phases.get(route.target.phase)
            if not isinstance(target_phase, PolicyCallPhaseSpec):
                raise ValidationError(
                    f"credit route {route.id!r} targets non-policy phase "
                    f"{route.target.phase!r}"
                )
            if target_phase.policy != route.target.policy:
                raise ValidationError(
                    f"credit route {route.id!r} targets policy {route.target.policy!r} "
                    f"but phase {target_phase.id!r} uses {target_phase.policy!r}"
                )
            if route.target.mask is CreditMask.NONE and route.reward.value != 0:
                raise ValidationError(f"credit route {route.id!r} has nonzero reward with none mask")
            self._validate_predicate(spec, route.when, visibility)
            if route.reward.value != 0 and not self._predicate_is_verifier_backed(spec, route.when):
                raise ValidationError(
                    f"credit route {route.id!r} must be backed by a verifier predicate"
                )

    def _validate_predicate(
        self,
        spec: RolloutGraphSpec,
        predicate: PredicateSpec,
        visibility: Mapping[ArtifactRef, Visibility],
        depth: int = 0,
    ) -> None:
        if depth > 8:
            raise ValidationError("predicate nesting exceeds max depth 8")
        if isinstance(predicate, (AllPredicate, AnyPredicate)):
            if not predicate.terms:
                raise ValidationError("boolean predicate requires at least one term")
            for term in predicate.terms:
                self._validate_predicate(spec, term, visibility, depth + 1)
        elif isinstance(predicate, PhaseStatusPredicate):
            if predicate.phase not in spec.phases:
                raise ValidationError(f"predicate references unknown phase {predicate.phase!r}")
        elif isinstance(predicate, GateStatusPredicate):
            phase = spec.phases.get(predicate.phase)
            if not isinstance(phase, VerifierPhaseSpec):
                raise ValidationError(
                    f"gate predicate references non-verifier phase {predicate.phase!r}"
                )
            if predicate.gate not in phase.gates:
                raise ValidationError(
                    f"gate predicate references gate {predicate.gate!r} not emitted by "
                    f"phase {predicate.phase!r}"
                )
        elif isinstance(predicate, ArtifactExistsPredicate):
            self._require_ref(predicate.ref, visibility)
        else:
            term = getattr(predicate, "term", None)
            if term is None:
                raise ValidationError(f"unsupported predicate {predicate!r}")
            self._validate_predicate(spec, term, visibility, depth + 1)

    def _predicate_is_verifier_backed(
        self,
        spec: RolloutGraphSpec,
        predicate: PredicateSpec,
    ) -> bool:
        if isinstance(predicate, (AllPredicate, AnyPredicate)):
            return any(self._predicate_is_verifier_backed(spec, term) for term in predicate.terms)
        if isinstance(predicate, PhaseStatusPredicate):
            return isinstance(spec.phases.get(predicate.phase), VerifierPhaseSpec)
        if isinstance(predicate, GateStatusPredicate):
            return isinstance(spec.phases.get(predicate.phase), VerifierPhaseSpec)
        term = getattr(predicate, "term", None)
        if term is not None:
            return self._predicate_is_verifier_backed(spec, term)
        return False


def _require_id(value: str, kind: str) -> None:
    if not _ID_RE.fullmatch(value):
        raise ValidationError(f"{kind} id {value!r} must match {_ID_RE.pattern}")
