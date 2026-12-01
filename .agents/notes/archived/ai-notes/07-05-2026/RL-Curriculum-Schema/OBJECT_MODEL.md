# RL Rollout Object Model

Date: 2026-07-05

Status: implementation-facing design draft, no code implemented.

Related docs:

- `SPEC.md`: broad RL curriculum schema.
- `ROLLOUT_GRAPH.md`: rollout graph behavior and credit assignment.
- `PYTHON_DSL.md`: primary Python declaration authoring surface.
- `TELEMETRY_ADAPTATION.md`: outer-loop EMA state, logging, and adaptation.

## Purpose

Define the concrete object model for the rollout graph layer. This is the layer
that should be implemented first, before the broader math RL environment.

The implementation should start from the graph outward:

```text
RolloutGraphSpec
  -> CompiledRolloutGraph
  -> RolloutExecutor
  -> RolloutRecord
  -> CreditEvent
```

The math task compiler, typed action environment, and trainer integration can
then plug into this object model without changing the core graph semantics.

## Naming Note

The diagram style we want here is UML: object/class diagrams. Mermaid
`classDiagram` is enough for the repo docs.

## Object Graph Overview

```mermaid
classDiagram
  class RLCurriculumSpec {
    str schema_version
    str name
    DefaultsSpec defaults
    dict policies
    list rollouts
    list recipes
    CurriculumScheduleSpec curriculum
  }

  class RolloutGraphSpec {
    str id
    str start
    list phases
    CreditSpec credit
  }

  class PhaseSpec {
    str id
    PhaseKind kind
    dict inputs
  }

  class PolicyCallPhaseSpec {
    str policy
    str prompt_template
    PolicyMode mode
    dict output_schema
    str parser
    int max_tokens
    str next
  }

  class VerifierPhaseSpec {
    dict inputs
    list gates
    FailureSummarySpec failure_summary
    dict on
  }

  class TypedEnvPhaseSpec {
    str policy
    str state
    str action_space
    int max_steps
    list per_step_gates
    list terminal_gates
    str next
  }

  class TerminatePhaseSpec {
    TerminalStatus status
  }

  class CreditRouteSpec {
    str id
    PredicateSpec when
    RewardSpec reward
    CreditTargetSpec target
  }

  class RolloutExecutor {
    execute(task, graph, runtimes) RolloutRecord
  }

  class RolloutRecord {
    str rollout_id
    str recipe_id
    list phase_records
    TerminalStatus terminal_status
    list credit_events
  }

  RLCurriculumSpec --> RolloutGraphSpec
  RolloutGraphSpec --> PhaseSpec
  PhaseSpec <|-- PolicyCallPhaseSpec
  PhaseSpec <|-- VerifierPhaseSpec
  PhaseSpec <|-- TypedEnvPhaseSpec
  PhaseSpec <|-- TerminatePhaseSpec
  RolloutGraphSpec --> CreditRouteSpec
  RolloutExecutor --> RolloutRecord
```

## Type Aliases

These are strings at serialization/config boundaries but should be wrapped or
validated in Python. Python declarations may construct them directly through
builder objects.

```python
PolicyId = str        # "solver", "reflector"
PhaseId = str         # "attempt_1", "grade_1"
ArtifactName = str    # "answer", "completion_text"
ArtifactRef = str     # "attempt_1.answer", "source.problem"
GateId = str          # "answer_exact"
ParserId = str        # "math_answer_or_actions_v1"
PromptTemplateId = str
RecipeId = str
RolloutId = str
```

ID rules:

- Lowercase snake-ish identifiers: `^[a-z][a-z0-9_]*$`
- Recipe and rollout IDs may use dot namespaces: `rl.meta.reflect_retry.stage59`
- Artifact refs must be exactly `<phase_or_source>.<artifact_name>`
- No whitespace.
- No Python import paths in serialized config or IR.

## Enums

### `PolicyKind`

```python
class PolicyKind(str, Enum):
    MODEL = "model"
    EXTERNAL = "external"
```

### `ModelRef`

```python
class ModelRef(str, Enum):
    TRAINABLE = "trainable"
    REFERENCE = "reference"
```

Named frozen models can use the validated string form `frozen:<name>`.

### `PhaseKind`

```python
class PhaseKind(str, Enum):
    POLICY_CALL = "policy_call"
    TYPED_ENV = "typed_env"
    VERIFIER = "verifier"
    STATE_UPDATE = "state_update"
    BRANCH = "branch"
    TERMINATE = "terminate"
```

Only `POLICY_CALL`, `VERIFIER`, and `TERMINATE` are required for the first
implementation slice.

### `PolicyMode`

```python
class PolicyMode(str, Enum):
    TEXT = "text"
    TYPED_ACTIONS = "typed_actions"
    TEXT_OR_TYPED = "text_or_typed"
```

### `ArtifactType`

```python
class ArtifactType(str, Enum):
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
```

### `Visibility`

```python
class Visibility(str, Enum):
    PUBLIC = "public"
    HIDDEN = "hidden"
    SANITIZED = "sanitized"
    TRAIN_ONLY = "train_only"
```

Default visibility:

- Policy outputs: `public`
- Token spans: `train_only`
- Verifier gate reports: `hidden`
- Verifier failure summaries: `sanitized` only when explicitly enabled
- Gold/source answers: `hidden`

### `PhaseStatus`

```python
class PhaseStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    VERIFIED = "verified"
    REJECTED = "rejected"
    UNKNOWN = "unknown"
    TIMEOUT = "timeout"
    ERROR = "error"
```

Notes:

- `COMPLETED` means the phase ran and emitted outputs, not that the math is
  correct.
- Verifier phases should use `VERIFIED`, `REJECTED`, `UNKNOWN`, `TIMEOUT`, or
  `ERROR`.
- Parser failure should become `REJECTED` or `ERROR` according to phase config.

### `TerminalStatus`

```python
class TerminalStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    NO_UPDATE = "no_update"
    UNKNOWN = "unknown"
    TIMEOUT = "timeout"
    ERROR = "error"
```

### `GateStatus`

```python
class GateStatus(str, Enum):
    VERIFIED = "verified"
    REFUTED = "refuted"
    UNKNOWN = "unknown"
    UNAVAILABLE = "unavailable"
    ERROR = "error"
    TIMEOUT = "timeout"
```

`GateStatus.VERIFIED` is the only success status.

### `CreditMask`

```python
class CreditMask(str, Enum):
    NONE = "none"
    ALL_GENERATED = "all_generated"
    PHASE_TOKENS = "phase_tokens"
    ANSWER_TOKENS = "answer_tokens"
    TYPED_ACTION_TOKENS = "typed_action_tokens"
    REFLECTION_TOKENS = "reflection_tokens"
    SELECTED_TOOL_TOKENS = "selected_tool_tokens"
```

## Config Objects

### `RLCurriculumSpec`

Top-level typed IR object. This can be produced by Python declarations, YAML
experiment config, or a combination of both.

```python
@dataclass(frozen=True, slots=True)
class RLCurriculumSpec:
    schema_version: int
    name: str
    description: str
    defaults: DefaultsSpec
    policies: dict[PolicyId, PolicyRoleSpec]
    rollouts: dict[RolloutId, RolloutGraphSpec]
    recipes: dict[RecipeId, RecipeSpec]
    curriculum: CurriculumScheduleSpec
```

Validation:

- `schema_version` must be supported.
- Names must be non-empty.
- Policy IDs unique.
- Rollout IDs unique.
- Recipe IDs unique.
- Every recipe references an existing rollout.

### `DefaultsSpec`

```python
@dataclass(frozen=True, slots=True)
class DefaultsSpec:
    seed: int
    difficulty: float
    require_certification: bool
    min_source_certification: str | None
    terminal_certification: str | None
    on_unknown_gate: str        # reject | zero_reward | error
    on_unavailable_backend: str # reject | zero_reward | error
```

For math data, default `difficulty` should be `1.0`; difficulty is deprecated as
a meaningful curriculum concept but may remain for compatibility.

### `PolicyRoleSpec`

```python
@dataclass(frozen=True, slots=True)
class PolicyRoleSpec:
    id: PolicyId
    kind: PolicyKind
    model_ref: str | None
    update: bool
    shares_weights_with: PolicyId | None
    generation_profile: str | None
    backends: tuple[str, ...] = ()
```

Validation:

- `kind=model` requires `model_ref`.
- `kind=external` must have `update=False`.
- `kind=external` cannot receive credit.
- `shares_weights_with` must name a `kind=model` role.
- If `update=False`, credit routes cannot target this role.

### `RolloutGraphSpec`

```python
@dataclass(frozen=True, slots=True)
class RolloutGraphSpec:
    id: RolloutId
    start: PhaseId
    phases: dict[PhaseId, PhaseSpec]
    credit: CreditSpec
```

Validation:

- `start` exists.
- Phase IDs unique.
- All `next` targets exist.
- At least one terminal phase exists.
- Every non-terminal path reaches a terminal phase.
- Cycles banned for v1.
- All artifact refs in phase inputs refer to `source`, `task`, or a previous
  reachable phase output.

## Phase Config Objects

Use a tagged union keyed by `kind`.

### Base `PhaseSpec`

```python
@dataclass(frozen=True, slots=True)
class PhaseSpec:
    id: PhaseId
    kind: PhaseKind
    inputs: dict[str, ArtifactRef]
```

`PhaseSpec` should not be instantiated directly. It is the conceptual base for
variant-specific specs.

### `PolicyCallPhaseSpec`

```python
@dataclass(frozen=True, slots=True)
class PolicyCallPhaseSpec:
    id: PhaseId
    kind: Literal[PhaseKind.POLICY_CALL]
    policy: PolicyId
    prompt_template: PromptTemplateId
    mode: PolicyMode
    inputs: dict[str, ArtifactRef]
    output_schema: dict[ArtifactName, ArtifactTypeSpec]
    parser: ParserId
    max_tokens: int
    on_parse_error: PhaseStatus
    next: PhaseId
```

`ArtifactTypeSpec` is a compact string:

- `"answer"`: required answer artifact.
- `"typed_action_sequence?"`: optional typed action sequence.
- `"completion_text"`: required text artifact.

Validation:

- `policy` names a `kind=model` policy.
- `max_tokens > 0`.
- `on_parse_error` is `rejected` or `error`.
- `output_schema` includes `completion_text`.
- Phase always also emits a train-only token span, even if not listed.
- All inputs used in prompt must be `public` or `sanitized`.

Runtime behavior:

1. Build prompt from `prompt_template` and input artifacts.
2. Call policy runtime.
3. Store completion text and token span.
4. Run parser.
5. If parser succeeds, store parsed artifacts.
6. If parser fails, set status according to `on_parse_error`.

### `VerifierPhaseSpec`

```python
@dataclass(frozen=True, slots=True)
class VerifierPhaseSpec:
    id: PhaseId
    kind: Literal[PhaseKind.VERIFIER]
    inputs: dict[str, ArtifactRef]
    gates: tuple[GateId, ...]
    failure_summary: FailureSummarySpec | None
    on: dict[PhaseStatus, PhaseId]
```

Validation:

- At least one gate.
- Every gate is registered.
- `on` contains handlers for `verified`, `rejected`, `unknown`, `timeout`, and
  `error`, or has a default handler.
- Verifier output `gate_report` is hidden.
- `failure_summary` can only expose sanitized output.

Runtime behavior:

1. Resolve input artifacts.
2. Run gates.
3. Aggregate gate statuses:
   - all verified -> phase `verified`
   - any refuted -> phase `rejected`
   - any timeout -> phase `timeout`
   - any unavailable/unknown -> phase `unknown`
   - any malformed/missing -> phase `error`
4. Store hidden gate report.
5. Optionally store sanitized failure summary.
6. Route to `on[status]`.

### `TypedEnvPhaseSpec`

```python
@dataclass(frozen=True, slots=True)
class TypedEnvPhaseSpec:
    id: PhaseId
    kind: Literal[PhaseKind.TYPED_ENV]
    policy: PolicyId
    state: ArtifactRef
    action_space: str
    max_steps: int
    per_step_gates: tuple[GateId, ...]
    terminal_gates: tuple[GateId, ...]
    outputs: dict[ArtifactName, ArtifactTypeSpec]
    next: PhaseId
```

This can wait until after the fake-policy Reflect-Retry-Reward fixture.

Validation:

- `policy` names a model policy.
- `action_space` is registered.
- `max_steps > 0`.
- All gates registered.

### `BranchPhaseSpec`

```python
@dataclass(frozen=True, slots=True)
class BranchCaseSpec:
    when: PredicateSpec
    next: PhaseId

@dataclass(frozen=True, slots=True)
class BranchPhaseSpec:
    id: PhaseId
    kind: Literal[PhaseKind.BRANCH]
    cases: tuple[BranchCaseSpec, ...]
    default: PhaseId
```

Branch phases are optional for v1 because verifier phases can route on status.

### `TerminatePhaseSpec`

```python
@dataclass(frozen=True, slots=True)
class TerminatePhaseSpec:
    id: PhaseId
    kind: Literal[PhaseKind.TERMINATE]
    status: TerminalStatus
```

## Predicate Objects

Use a recursive tagged union. Do not implement string parsing.

```python
PredicateSpec = (
    AllPredicate
    | AnyPredicate
    | NotPredicate
    | PhaseStatusPredicate
    | GateStatusPredicate
    | ArtifactExistsPredicate
    | ObligationsClosedPredicate
    | MaxStepsExceededPredicate
)
```

### Boolean Predicates

```python
@dataclass(frozen=True, slots=True)
class AllPredicate:
    all: tuple[PredicateSpec, ...]

@dataclass(frozen=True, slots=True)
class AnyPredicate:
    any: tuple[PredicateSpec, ...]

@dataclass(frozen=True, slots=True)
class NotPredicate:
    not_: PredicateSpec
```

Validation:

- `all` and `any` must be non-empty.
- Recursion depth should be bounded, e.g. max depth 8.

### Leaf Predicates

```python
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

@dataclass(frozen=True, slots=True)
class ObligationsClosedPredicate:
    phase: PhaseId

@dataclass(frozen=True, slots=True)
class MaxStepsExceededPredicate:
    phase: PhaseId
```

Validation:

- Referenced phases must exist.
- Referenced gates must be emitted by the referenced verifier phase.
- Referenced artifacts must be in the static output schema or source/task
  schema.

## Credit Objects

### `CreditSpec`

```python
@dataclass(frozen=True, slots=True)
class CreditSpec:
    algorithm: str
    group_size: int | None
    routes: tuple[CreditRouteSpec, ...]
```

### `CreditRouteSpec`

```python
@dataclass(frozen=True, slots=True)
class CreditRouteSpec:
    id: str
    when: PredicateSpec
    reward: RewardSpec
    target: CreditTargetSpec
```

### `RewardSpec`

```python
@dataclass(frozen=True, slots=True)
class RewardSpec:
    value: float
    normalize: str | None  # none | group
```

### `CreditTargetSpec`

```python
@dataclass(frozen=True, slots=True)
class CreditTargetSpec:
    policy: PolicyId
    phase: PhaseId
    mask: CreditMask
```

Validation:

- Target policy exists and is trainable.
- Target phase is a policy-generating phase.
- Target phase uses target policy.
- Mask is compatible with phase mode and outputs.
- Nonzero reward requires verifier-backed predicate.

Verifier-backed predicate means the predicate tree contains at least one
`PhaseStatusPredicate` or `GateStatusPredicate` referencing a verifier phase.

## Runtime Objects

### `Artifact`

```python
@dataclass(frozen=True, slots=True)
class Artifact:
    ref: ArtifactRef
    type: ArtifactType
    visibility: Visibility
    value: object
    produced_by: PhaseId | Literal["source", "task"]
```

Hidden artifacts may exist in the store but must not be passed into prompt
templates.

### `TokenSpan`

```python
@dataclass(frozen=True, slots=True)
class TokenSpan:
    policy: PolicyId
    phase: PhaseId
    start: int
    end: int
    mask_tags: frozenset[CreditMask]
```

`start` and `end` are local to the generated sequence passed to the trainer. The
trainer adapter can later translate these into batch tensor offsets.

### `GateCheck`

```python
@dataclass(frozen=True, slots=True)
class GateCheck:
    gate: GateId
    backend: str
    status: GateStatus
    message: str
    details: tuple[str, ...] = ()
```

### `GateReport`

```python
@dataclass(frozen=True, slots=True)
class GateReport:
    phase: PhaseId
    checks: tuple[GateCheck, ...]

    @property
    def aggregate_status(self) -> PhaseStatus: ...
```

Aggregation must be deterministic and fail-closed.

### `PhaseExecutionRecord`

```python
@dataclass(frozen=True, slots=True)
class PhaseExecutionRecord:
    id: PhaseId
    kind: PhaseKind
    policy: PolicyId | None
    status: PhaseStatus
    input_refs: tuple[ArtifactRef, ...]
    output_refs: tuple[ArtifactRef, ...]
    token_span: TokenSpan | None
    gate_report_ref: ArtifactRef | None
    next_phase: PhaseId | None
    error: str | None
```

### `CreditEvent`

```python
@dataclass(frozen=True, slots=True)
class CreditEvent:
    route: str
    value: float
    policy: PolicyId
    phase: PhaseId
    mask: CreditMask
    token_span: TokenSpan | None
```

If `mask=none`, `token_span` must be `None`.

### `RolloutRecord`

```python
@dataclass(frozen=True, slots=True)
class RolloutRecord:
    rollout_id: str
    recipe_id: RecipeId
    rollout_graph_id: RolloutId
    source_provenance: SourceProvenance
    terminal_status: TerminalStatus
    phases: tuple[PhaseExecutionRecord, ...]
    credit_events: tuple[CreditEvent, ...]
    exported_artifacts: tuple[Artifact, ...]
    hidden_artifact_count: int
```

Do not export hidden artifact values in normal manifests. Export only counts or
redacted summaries.

## Runtime Interfaces

### `PolicyRuntime`

```python
class PolicyRuntime(Protocol):
    def generate(
        self,
        *,
        policy_id: PolicyId,
        prompt: str,
        max_tokens: int,
        generation_profile: str | None,
    ) -> PolicyOutput: ...
```

`PolicyOutput`:

```python
@dataclass(frozen=True, slots=True)
class PolicyOutput:
    text: str
    token_ids: tuple[int, ...] | None
    token_span: TokenSpan
```

For the first fake-policy implementation, `token_ids` can be `None`, but
`token_span` must still be present.

### `Parser`

```python
class Parser(Protocol):
    def parse(self, text: str, output_schema: dict[str, ArtifactTypeSpec]) -> ParseResult: ...
```

Parser failure is data:

```python
@dataclass(frozen=True, slots=True)
class ParseResult:
    ok: bool
    artifacts: tuple[Artifact, ...]
    error: str | None
```

### `GateBackend`

```python
class GateBackend(Protocol):
    def check(self, gate: GateId, inputs: dict[str, Artifact]) -> GateCheck: ...
```

### `PromptRenderer`

```python
class PromptRenderer(Protocol):
    def render(
        self,
        template_id: PromptTemplateId,
        inputs: dict[str, Artifact],
    ) -> str: ...
```

Prompt renderer must reject hidden or train-only inputs.

## Compiler Pipeline

`RolloutGraphCompiler.compile(spec, policies, registries)` should:

1. Accept dataclass specs from the Python DSL builder or YAML loader.
2. Validate IDs and enum values.
3. Build phase map.
4. Validate graph connectivity.
5. Validate no cycles for v1.
6. Validate all artifact refs.
7. Validate phase-specific contracts.
8. Validate predicate references.
9. Validate credit routes.
10. Produce `CompiledRolloutGraph`.

`CompiledRolloutGraph` can include derived tables:

```python
@dataclass(frozen=True, slots=True)
class CompiledRolloutGraph:
    spec: RolloutGraphSpec
    phase_order: tuple[PhaseId, ...]
    reachable_outputs: dict[PhaseId, frozenset[ArtifactRef]]
    verifier_phases: frozenset[PhaseId]
    policy_phases: frozenset[PhaseId]
    terminal_phases: frozenset[PhaseId]
```

## Execution Pipeline

`RolloutExecutor.execute(task, graph)` should:

1. Create artifact store with `source.*` and `task.*` artifacts.
2. Set `current_phase = graph.start`.
3. Execute phases until a terminate phase or hard error.
4. Store artifacts with visibility metadata.
5. Record every phase execution.
6. Evaluate credit routes after terminal status.
7. Emit `RolloutRecord`.

Hard runtime errors:

- Missing input artifact.
- Hidden artifact passed to prompt renderer.
- Policy runtime missing for model policy.
- Parser ID missing.
- Gate backend missing.
- Predicate evaluation references missing phase result.

Hard errors terminate with `TerminalStatus.ERROR` and no positive credit events.

## Reflect-Retry-Reward Object Instance

This should be the first object-level fixture.

```yaml
policies:
  solver:
    kind: "model"
    model_ref: "trainable"
    update: true
  reflector:
    kind: "model"
    model_ref: "trainable"
    shares_weights_with: "solver"
    update: true

rollouts:
  reflect_retry_reward_v1:
    start: "attempt_1"
    phases:
      attempt_1:
        kind: "policy_call"
        policy: "solver"
        prompt_template: "solve_initial"
        mode: "text"
        inputs:
          problem: "source.problem"
        output_schema:
          completion_text: "completion_text"
          answer: "answer"
        parser: "math_answer_v1"
        max_tokens: 512
        on_parse_error: "rejected"
        next: "grade_1"

      grade_1:
        kind: "verifier"
        inputs:
          answer: "attempt_1.answer"
          task: "source.task"
        gates: ["answer_exact"]
        failure_summary:
          enabled: true
          template: "bounded_math_failure_v1"
          expose: "sanitized"
        on:
          verified: "stop_success_no_update"
          rejected: "reflect"
          unknown: "stop_unknown"
          timeout: "stop_timeout"
          error: "stop_error"

      reflect:
        kind: "policy_call"
        policy: "reflector"
        prompt_template: "reflect_on_failure"
        mode: "text"
        inputs:
          problem: "source.problem"
          previous_attempt: "attempt_1.completion_text"
          failure_summary: "grade_1.failure_summary"
        output_schema:
          completion_text: "reflection_text"
        parser: "plain_text_nonempty_v1"
        max_tokens: 128
        on_parse_error: "rejected"
        next: "attempt_2"

      attempt_2:
        kind: "policy_call"
        policy: "solver"
        prompt_template: "solve_with_reflection"
        mode: "text"
        inputs:
          problem: "source.problem"
          reflection: "reflect.completion_text"
        output_schema:
          completion_text: "completion_text"
          answer: "answer"
        parser: "math_answer_v1"
        max_tokens: 512
        on_parse_error: "rejected"
        next: "grade_2"

      grade_2:
        kind: "verifier"
        inputs:
          answer: "attempt_2.answer"
          task: "source.task"
        gates: ["answer_exact"]
        on:
          verified: "stop_retry_success"
          rejected: "stop_failure"
          unknown: "stop_unknown"
          timeout: "stop_timeout"
          error: "stop_error"

      stop_success_no_update:
        kind: "terminate"
        status: "no_update"

      stop_retry_success:
        kind: "terminate"
        status: "success"

      stop_failure:
        kind: "terminate"
        status: "failed"

      stop_unknown:
        kind: "terminate"
        status: "unknown"

      stop_timeout:
        kind: "terminate"
        status: "timeout"

      stop_error:
        kind: "terminate"
        status: "error"

    credit:
      algorithm: "grpo"
      group_size: 8
      routes:
        - id: "reflection_helped"
          when:
            all:
              - phase_status: {phase: "grade_1", status: "rejected"}
              - phase_status: {phase: "grade_2", status: "verified"}
          reward:
            value: 1.0
            normalize: "group"
          target:
            policy: "reflector"
            phase: "reflect"
            mask: "phase_tokens"
```

Expected behavior:

- If `grade_1` verifies, terminal status is `no_update`; no positive credit.
- If `grade_1` rejects and `grade_2` verifies, terminal status is `success`;
  one credit event targets the `reflect` token span.
- If `grade_1` rejects and `grade_2` rejects, terminal status is `failed`; no
  positive credit.
- If `reflect` parser fails, terminal status is `error` or `failed` depending
  on later routing; no positive credit.

## Required Tests For First Implementation

Schema validation tests:

- Unknown policy in phase rejects.
- Unknown `next` phase rejects.
- Cycle rejects.
- Hidden artifact used by policy prompt rejects.
- Credit route to frozen policy rejects.
- Credit route to verifier phase rejects.
- String predicate rejects.
- Unknown gate rejects.

Runtime tests with fake policies:

- First attempt correct -> `NO_UPDATE`, zero credit events.
- First wrong, retry correct -> `SUCCESS`, one reflection credit event.
- First wrong, retry wrong -> `FAILED`, zero credit events.
- Parser failure on attempt -> configured rejected/error status.
- Verifier timeout -> `TIMEOUT`, zero positive credit.
- Hidden source answer is not exported in rollout manifest.

No test should only assert object shape. Each test must assert the actual
contract it claims to protect.
