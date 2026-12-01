"""Typed IR objects for verifier-gated RL rollout graphs."""

from __future__ import annotations

from dataclasses import dataclass, field
try:
    from enum import StrEnum
except ImportError:
    from strenum import StrEnum  # type: ignore[no-redef]
from typing import Any, Literal, Mapping, TypeAlias


PolicyId: TypeAlias = str
PhaseId: TypeAlias = str
ArtifactName: TypeAlias = str
ArtifactRef: TypeAlias = str
GateId: TypeAlias = str
ParserId: TypeAlias = str
PromptTemplateId: TypeAlias = str
RecipeId: TypeAlias = str
RolloutGraphId: TypeAlias = str


class PolicyKind(StrEnum):
    MODEL = "model"
    EXTERNAL = "external"


class PhaseKind(StrEnum):
    POLICY_CALL = "policy_call"
    TYPED_ENV = "typed_env"
    VERIFIER = "verifier"
    STATE_UPDATE = "state_update"
    BRANCH = "branch"
    TERMINATE = "terminate"


class PolicyMode(StrEnum):
    TEXT = "text"
    TYPED_ACTIONS = "typed_actions"
    TEXT_OR_TYPED = "text_or_typed"


class ArtifactType(StrEnum):
    PROBLEM = "problem"
    PROMPT = "prompt"
    COMPLETION_TEXT = "completion_text"
    TOKEN_SPAN = "token_span"
    TYPED_ACTION_SEQUENCE = "typed_action_sequence"
    ANSWER = "answer"
    REFLECTION_TEXT = "reflection_text"
    GATE_REPORT = "gate_report"
    FAILURE_SUMMARY = "failure_summary"
    STATE_SNAPSHOT = "state_snapshot"
    STATE_DELTA = "state_delta"
    CERTIFICATE = "certificate"
    ROLLOUT_STATUS = "rollout_status"
    TASK = "task"


class Visibility(StrEnum):
    PUBLIC = "public"
    HIDDEN = "hidden"
    SANITIZED = "sanitized"
    TRAIN_ONLY = "train_only"


class PhaseStatus(StrEnum):
    PENDING = "pending"
    COMPLETED = "completed"
    VERIFIED = "verified"
    REJECTED = "rejected"
    UNKNOWN = "unknown"
    TIMEOUT = "timeout"
    ERROR = "error"


class TerminalStatus(StrEnum):
    SUCCESS = "success"
    FAILED = "failed"
    NO_UPDATE = "no_update"
    UNKNOWN = "unknown"
    TIMEOUT = "timeout"
    ERROR = "error"


class GateStatus(StrEnum):
    VERIFIED = "verified"
    REFUTED = "refuted"
    UNKNOWN = "unknown"
    UNAVAILABLE = "unavailable"
    ERROR = "error"
    TIMEOUT = "timeout"


class CreditMask(StrEnum):
    NONE = "none"
    ALL_GENERATED = "all_generated"
    PHASE_TOKENS = "phase_tokens"
    ANSWER_TOKENS = "answer_tokens"
    TYPED_ACTION_TOKENS = "typed_action_tokens"
    REFLECTION_TOKENS = "reflection_tokens"
    SELECTED_TOOL_TOKENS = "selected_tool_tokens"


class ValidationError(ValueError):
    """Raised when an RL typed-IR object fails compile-time validation."""


@dataclass(frozen=True, slots=True)
class PolicyRoleSpec:
    id: PolicyId
    kind: PolicyKind
    model_ref: str | None
    update: bool
    shares_weights_with: PolicyId | None = None
    generation_profile: str | None = None
    backends: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class FailureSummarySpec:
    template: str
    expose: Visibility = Visibility.SANITIZED


@dataclass(frozen=True, slots=True)
class PolicyCallPhaseSpec:
    id: PhaseId
    kind: Literal[PhaseKind.POLICY_CALL]
    policy: PolicyId
    prompt_template: PromptTemplateId
    mode: PolicyMode
    inputs: Mapping[str, ArtifactRef]
    output_schema: Mapping[ArtifactName, str]
    parser: ParserId
    max_tokens: int
    on_parse_error: PhaseStatus
    next: PhaseId


@dataclass(frozen=True, slots=True)
class VerifierPhaseSpec:
    id: PhaseId
    kind: Literal[PhaseKind.VERIFIER]
    inputs: Mapping[str, ArtifactRef]
    gates: tuple[GateId, ...]
    on: Mapping[PhaseStatus, PhaseId]
    failure_summary: FailureSummarySpec | None = None


@dataclass(frozen=True, slots=True)
class TerminatePhaseSpec:
    id: PhaseId
    kind: Literal[PhaseKind.TERMINATE]
    status: TerminalStatus


PhaseSpec: TypeAlias = PolicyCallPhaseSpec | VerifierPhaseSpec | TerminatePhaseSpec


@dataclass(frozen=True, slots=True)
class AllPredicate:
    terms: tuple["PredicateSpec", ...]


@dataclass(frozen=True, slots=True)
class AnyPredicate:
    terms: tuple["PredicateSpec", ...]


@dataclass(frozen=True, slots=True)
class NotPredicate:
    term: "PredicateSpec"


@dataclass(frozen=True, slots=True)
class PhaseStatusPredicate:
    phase: PhaseId
    status: PhaseStatus


@dataclass(frozen=True, slots=True)
class GateStatusPredicate:
    phase: PhaseId
    gate: GateId
    status: GateStatus


@dataclass(frozen=True, slots=True)
class ArtifactExistsPredicate:
    ref: ArtifactRef


PredicateSpec: TypeAlias = (
    AllPredicate
    | AnyPredicate
    | NotPredicate
    | PhaseStatusPredicate
    | GateStatusPredicate
    | ArtifactExistsPredicate
)


@dataclass(frozen=True, slots=True)
class RewardSpec:
    value: float
    normalize: str | None = None


@dataclass(frozen=True, slots=True)
class CreditTargetSpec:
    policy: PolicyId
    phase: PhaseId
    mask: CreditMask


@dataclass(frozen=True, slots=True)
class CreditRouteSpec:
    id: str
    when: PredicateSpec
    reward: RewardSpec
    target: CreditTargetSpec


@dataclass(frozen=True, slots=True)
class CreditSpec:
    algorithm: str
    routes: tuple[CreditRouteSpec, ...]
    group_size: int | None = None


@dataclass(frozen=True, slots=True)
class RolloutGraphSpec:
    id: RolloutGraphId
    start: PhaseId
    policies: Mapping[PolicyId, PolicyRoleSpec]
    phases: Mapping[PhaseId, PhaseSpec]
    credit: CreditSpec


@dataclass(frozen=True, slots=True)
class CompiledRolloutGraph:
    spec: RolloutGraphSpec
    phase_order: tuple[PhaseId, ...]
    verifier_phases: frozenset[PhaseId]
    policy_phases: frozenset[PhaseId]
    terminal_phases: frozenset[PhaseId]
    artifact_visibility: Mapping[ArtifactRef, Visibility]


@dataclass(frozen=True, slots=True)
class TokenSpan:
    policy: PolicyId
    phase: PhaseId
    start: int
    end: int
    mask_tags: frozenset[CreditMask] = frozenset()


@dataclass(frozen=True, slots=True)
class TokenLogprobTrace:
    """Train-only token/logprob evidence captured at rollout time."""

    policy_id: PolicyId
    phase_id: PhaseId
    prompt_token_ids: tuple[int, ...]
    completion_token_ids: tuple[int, ...]
    completion_logprobs: tuple[float, ...]
    model_fingerprint: str
    tokenizer_fingerprint: str
    generation_config_hash: str


@dataclass(frozen=True, slots=True)
class Artifact:
    ref: ArtifactRef
    type: ArtifactType
    visibility: Visibility
    value: Any
    produced_by: PhaseId | Literal["source", "task"]


@dataclass(frozen=True, slots=True)
class GateCheck:
    gate: GateId
    backend: str
    status: GateStatus
    message: str
    details: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class GateReport:
    phase: PhaseId
    checks: tuple[GateCheck, ...]

    @property
    def aggregate_status(self) -> PhaseStatus:
        if not self.checks:
            return PhaseStatus.ERROR
        statuses = {check.status for check in self.checks}
        if statuses == {GateStatus.VERIFIED}:
            return PhaseStatus.VERIFIED
        if GateStatus.REFUTED in statuses:
            return PhaseStatus.REJECTED
        if GateStatus.TIMEOUT in statuses:
            return PhaseStatus.TIMEOUT
        if GateStatus.ERROR in statuses:
            return PhaseStatus.ERROR
        return PhaseStatus.UNKNOWN


@dataclass(frozen=True, slots=True)
class PhaseExecutionRecord:
    id: PhaseId
    kind: PhaseKind
    policy: PolicyId | None
    status: PhaseStatus
    input_refs: tuple[ArtifactRef, ...]
    output_refs: tuple[ArtifactRef, ...]
    token_span: TokenSpan | None = None
    prompt_token_ids: tuple[int, ...] = field(default_factory=tuple, repr=False, compare=False)
    completion_token_ids: tuple[int, ...] = field(default_factory=tuple, repr=False, compare=False)
    train_trace: TokenLogprobTrace | None = field(default=None, repr=False, compare=False)
    gate_report_ref: ArtifactRef | None = None
    gate_checks: tuple[GateCheck, ...] = ()
    next_phase: PhaseId | None = None
    error: str | None = None


@dataclass(frozen=True, slots=True)
class CreditEvent:
    route: str
    value: float
    policy: PolicyId
    phase: PhaseId
    mask: CreditMask
    token_span: TokenSpan | None


@dataclass(frozen=True, slots=True)
class SourceProvenance:
    recipe_id: RecipeId
    stage_id: str | None = None
    problem_type: str | None = None
    seed: int | None = None


@dataclass(frozen=True, slots=True)
class RolloutRecord:
    rollout_id: str
    recipe_id: RecipeId
    rollout_graph_id: RolloutGraphId
    source_provenance: SourceProvenance
    terminal_status: TerminalStatus
    phases: tuple[PhaseExecutionRecord, ...]
    credit_events: tuple[CreditEvent, ...]
    exported_artifacts: tuple[Artifact, ...]
    hidden_artifact_count: int
    sensitive_values: tuple[str, ...] = field(default=(), repr=False, compare=False)
