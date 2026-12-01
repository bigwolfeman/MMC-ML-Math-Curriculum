# Telemetry, EMA State, and Declarative Adaptation

Date: 2026-07-05

Status: design draft, no implementation.

Related docs:

- `SPEC.md`: broad RL curriculum schema.
- `ROLLOUT_GRAPH.md`: rollout graph behavior and credit assignment.
- `OBJECT_MODEL.md`: implementation-facing rollout object model.
- `PYTHON_DSL.md`: primary Python declaration authoring surface.

## Purpose

Add the outer-loop dynamical system around rollout execution:

```text
RolloutRecord -> TelemetryEvent -> Reducers -> AdaptiveState -> AdaptationRules -> next sampling/training decisions
```

This is where EMA-style state belongs. The rollout graph is the fast symbolic
state machine. Telemetry/adaptation is the slower outer loop that tracks
performance, reward density, failure modes, verifier health, and curriculum
mixing.

## Design Constraint

Do not add arbitrary YAML hooks.

The safe replacement is Python-declared telemetry profiles plus YAML selection:

```text
Python profile declaration -> typed telemetry spec -> compiler validation
YAML profile selection ----/
```

Python declarations define event sources, reducers, sinks, and adaptation
actions. YAML may select registered profile IDs and override simple parameters.
YAML must not name Python callbacks, module paths, lambdas, shell commands, or
arbitrary expressions.

## Conceptual Model

```mermaid
flowchart LR
  R[RolloutRecord] --> E[Event Extractors]
  E --> Q[TelemetryEvent Stream]
  Q --> L[Logging Sinks]
  Q --> M[Metric Reducers]
  M --> S[AdaptiveState]
  S --> A[Adaptation Rules]
  A --> C[Curriculum/Sampler Knobs]
```

From a DSA perspective, this is an event-sourced reducer system. The durable log
is append-only; the adaptive state is a cache that can be rebuilt from events.

## Telemetry Event Object

```python
@dataclass(frozen=True, slots=True)
class TelemetryEvent:
    event_id: str
    timestamp_ms: int
    run_id: str
    rollout_id: str
    recipe_id: str
    source_stage: str | None
    problem_type: str | None
    event_type: TelemetryEventType
    payload: Mapping[str, object]
```

Initial event types:

```python
class TelemetryEventType(str, Enum):
    ROLLOUT_TERMINAL = "rollout_terminal"
    PHASE_STATUS = "phase_status"
    GATE_STATUS = "gate_status"
    CREDIT_EVENT = "credit_event"
    PARSER_FAILURE = "parser_failure"
    VERIFIER_FAILURE = "verifier_failure"
    LATENCY = "latency"
    TOKEN_USAGE = "token_usage"
    ADAPTATION_DECISION = "adaptation_decision"
```

Payloads must be JSON-serializable. Hidden artifact values must not be placed in
telemetry payloads.

## Event Sources

Event sources are known extractors from `RolloutRecord`.

```yaml
telemetry:
  emit:
    - "rollout_terminal"
    - "phase_status"
    - "gate_status"
    - "credit_event"
    - "parser_failure"
    - "verifier_failure"
    - "latency"
    - "token_usage"
```

Initial event source definitions:

- `rollout_terminal`: one event per rollout with terminal status.
- `phase_status`: one event per phase execution.
- `gate_status`: one event per gate check.
- `credit_event`: one event per credit route firing.
- `parser_failure`: emitted for parser rejected/error phase statuses.
- `verifier_failure`: emitted for verifier unknown/timeout/error statuses.
- `latency`: phase and rollout timing.
- `token_usage`: generated token counts by policy and phase.

## Reducer Object Model

Reducers consume telemetry events and update adaptive state variables.

```python
@dataclass(frozen=True, slots=True)
class ReducerSpec:
    id: str
    kind: ReducerKind
    event: TelemetryEventType
    key_by: tuple[str, ...]
    value: MetricValueSpec
    params: Mapping[str, object]
```

Reducer kinds:

```python
class ReducerKind(str, Enum):
    COUNT = "count"
    RATE = "rate"
    EMA = "ema"
    HISTOGRAM = "histogram"
    LAST_VALUE = "last_value"
    QUANTILE = "quantile"
```

### EMA Reducer

```yaml
reducers:
  - id: "ema_success_by_recipe"
    kind: "ema"
    event: "rollout_terminal"
    key_by: ["recipe_id"]
    value:
      field: "terminal_success"
      true_when: ["success"]
    params:
      alpha: 0.02
      initial: 0.0
      min_count: 50
```

Update:

```text
ema_next = alpha * value + (1 - alpha) * ema_prev
```

Use EMA only for bounded numeric values. For sparse events, require `min_count`
before adaptation rules can act on the state.

### Rate Reducer

```yaml
  - id: "parser_failure_rate_by_recipe"
    kind: "rate"
    event: "phase_status"
    key_by: ["recipe_id", "phase_id"]
    value:
      numerator_when:
        phase_status: ["error", "rejected"]
      denominator: "all"
    params:
      window: 1000
```

### Histogram Reducer

```yaml
  - id: "gate_rejection_histogram"
    kind: "histogram"
    event: "gate_status"
    key_by: ["recipe_id", "gate_id", "gate_status"]
    value:
      field: "count"
    params:
      window: 5000
```

## Adaptive State

The adaptive state is a map from reducer key to current reducer value.

```python
@dataclass(frozen=True, slots=True)
class AdaptiveMetricKey:
    reducer_id: str
    labels: tuple[tuple[str, str], ...]

@dataclass(frozen=True, slots=True)
class AdaptiveMetricValue:
    value: float | int | Mapping[str, int]
    count: int
    updated_at_ms: int
```

The state is derived, not authoritative. The authoritative record is the
append-only telemetry event log plus reducer config.

## Adaptation Rules

Adaptation rules read adaptive state and produce bounded decisions.

```python
@dataclass(frozen=True, slots=True)
class AdaptationRuleSpec:
    id: str
    when: MetricPredicateSpec
    action: AdaptationActionSpec
    cooldown_events: int
```

Allowed action kinds:

```python
class AdaptationActionKind(str, Enum):
    SET_RECIPE_WEIGHT = "set_recipe_weight"
    SCALE_RECIPE_WEIGHT = "scale_recipe_weight"
    HOLD_RECIPE = "hold_recipe"
    ADVANCE_CURRICULUM = "advance_curriculum"
    INCREASE_EVAL_SAMPLES = "increase_eval_samples"
    DISABLE_RECIPE = "disable_recipe"
    REQUIRE_MANUAL_REVIEW = "require_manual_review"
```

No arbitrary action names in v1.

Example:

```yaml
adaptation:
  rules:
    - id: "hold_bad_parser_recipe"
      when:
        metric:
          reducer: "parser_failure_rate_by_recipe"
          labels: {recipe_id: "*"}
          op: ">"
          value: 0.10
          min_count: 200
      action:
        kind: "hold_recipe"
        recipe: "$labels.recipe_id"
        reason: "parser failure rate too high"
      cooldown_events: 1000
```

Metric predicates are deliberately limited:

- `metric`
- `all`
- `any`
- `not`

Metric comparison ops:

- `<`
- `<=`
- `>`
- `>=`
- `==`

No arithmetic expressions in v1. If a metric needs a ratio or difference, define
a reducer for that ratio.

## Logging Sinks

Logging sinks receive telemetry events and/or reducer snapshots.

```python
@dataclass(frozen=True, slots=True)
class LoggingSinkSpec:
    id: str
    kind: LoggingSinkKind
    events: tuple[TelemetryEventType, ...]
    params: Mapping[str, object]
```

Sink kinds:

```python
class LoggingSinkKind(str, Enum):
    JSONL = "jsonl"
    WANDB = "wandb"
    SQLITE = "sqlite"
    STDOUT = "stdout"
```

YAML example:

```yaml
telemetry:
  sinks:
    - id: "rollout_jsonl"
      kind: "jsonl"
      events: ["rollout_terminal", "credit_event", "verifier_failure"]
      params:
        path: "data/rl_rollouts/{run_id}.jsonl"

    - id: "wandb_metrics"
      kind: "wandb"
      events: ["rollout_terminal", "gate_status", "credit_event"]
      params:
        prefix: "rl/"
        log_every_events: 100
```

For ML runs, wandb should receive:

- full frozen config,
- reducer definitions,
- adaptation rule definitions,
- source git commit,
- model config,
- tokenizer/config IDs,
- rollout graph ID,
- recipe ID.

No sink may export hidden artifact values unless a debug flag is explicitly set
and the sink is local-only. Default is no hidden export.

## Serialized Config Shape

The following YAML is a serialized config shape for standard telemetry profiles
and simple overrides. For custom reducers, sinks, or adaptation actions, author
the behavior in Python and expose it through a registered profile.

```yaml
telemetry:
  emit:
    - "rollout_terminal"
    - "phase_status"
    - "gate_status"
    - "credit_event"
    - "parser_failure"
    - "verifier_failure"
    - "latency"
    - "token_usage"

  reducers:
    - id: "ema_success_by_recipe"
      kind: "ema"
      event: "rollout_terminal"
      key_by: ["recipe_id"]
      value:
        field: "terminal_status"
        true_when: ["success"]
      params:
        alpha: 0.02
        initial: 0.0
        min_count: 50

    - id: "ema_reflection_help_by_recipe"
      kind: "ema"
      event: "credit_event"
      key_by: ["recipe_id", "route"]
      value:
        field: "value"
      params:
        alpha: 0.02
        initial: 0.0
        min_count: 50

    - id: "verifier_unknown_rate"
      kind: "rate"
      event: "gate_status"
      key_by: ["recipe_id", "gate_id"]
      value:
        numerator_when:
          gate_status: ["unknown", "unavailable", "timeout", "error"]
        denominator: "all"
      params:
        window: 1000

  adaptation:
    enabled: true
    rules:
      - id: "manual_review_on_verifier_health"
        when:
          metric:
            reducer: "verifier_unknown_rate"
            labels: {recipe_id: "*", gate_id: "*"}
            op: ">"
            value: 0.02
            min_count: 200
        action:
          kind: "require_manual_review"
          reason: "verifier unknown/timeout/error rate above threshold"
        cooldown_events: 1000

      - id: "advance_when_success_stable"
        when:
          metric:
            reducer: "ema_success_by_recipe"
            labels: {recipe_id: "$current_recipe"}
            op: ">="
            value: 0.95
            min_count: 600
        action:
          kind: "advance_curriculum"
          recipe: "$current_recipe"
        cooldown_events: 600

  sinks:
    - id: "rollout_jsonl"
      kind: "jsonl"
      events: ["rollout_terminal", "credit_event", "verifier_failure"]
      params:
        path: "data/rl_rollouts/{run_id}.jsonl"

    - id: "wandb_metrics"
      kind: "wandb"
      events: ["rollout_terminal", "gate_status", "credit_event"]
      params:
        prefix: "rl/"
        log_every_events: 100
```

## Hookability Without Arbitrary YAML Hooks

The extension point should be Python registries, not YAML callbacks.

Registries:

- `EventExtractorRegistry`
- `ReducerRegistry`
- `LoggingSinkRegistry`
- `AdaptationActionRegistry`

YAML may reference only registered IDs or profile IDs. Adding new behavior
requires adding a Python implementation and schema validation, not writing
executable YAML.

This is still configurable from YAML in the useful sense:

- choose which events to emit,
- choose which metrics to maintain,
- choose which sinks receive which events,
- choose which bounded adaptive actions are allowed,
- tune reducer params and thresholds.

It is not hookable in the dangerous sense:

- no arbitrary code execution,
- no Python import paths,
- no shell commands,
- no eval-like expressions,
- no hidden access to artifacts.

## Implementation Interfaces

### `TelemetryExtractor`

```python
class TelemetryExtractor(Protocol):
    def extract(self, record: RolloutRecord) -> Iterable[TelemetryEvent]: ...
```

### `Reducer`

```python
class Reducer(Protocol):
    def update(
        self,
        state: AdaptiveState,
        event: TelemetryEvent,
        spec: ReducerSpec,
    ) -> AdaptiveState: ...
```

### `LoggingSink`

```python
class LoggingSink(Protocol):
    def write(self, events: Sequence[TelemetryEvent]) -> None: ...
    def flush(self) -> None: ...
```

### `AdaptationAction`

```python
class AdaptationAction(Protocol):
    def apply(
        self,
        state: AdaptiveState,
        context: AdaptationContext,
        spec: AdaptationActionSpec,
    ) -> AdaptationDecision: ...
```

### `TelemetryEngine`

```python
class TelemetryEngine:
    def process_rollout(self, record: RolloutRecord) -> tuple[AdaptiveState, tuple[AdaptationDecision, ...]]:
        ...
```

## Relationship To Dynamical Systems

This is the outer-loop state update:

```text
events_t = extract(rollout_record_t)
adaptive_state_{t+1} = reducers(adaptive_state_t, events_t)
curriculum_knobs_{t+1} = adaptation(adaptive_state_{t+1}, curriculum_knobs_t)
```

Rollout graph execution is the fast state machine. Telemetry/adaptation is the
slower EMA/reducer system over rollout histories.

## First Implementation Slice

Implement only:

- event extraction from `RolloutRecord`,
- JSONL sink,
- EMA reducer,
- rate reducer,
- one `require_manual_review` action,
- one `advance_curriculum` action that emits a decision but does not mutate the
  trainer yet,
- tests with synthetic rollout records.

Acceptance tests:

- Hidden artifacts are never exported.
- EMA updates match hand-computed values.
- Rate reducer windowing matches hand-computed values.
- Verifier unknown-rate rule emits `require_manual_review`.
- Stable success EMA emits `advance_curriculum`.
- Unknown event type rejects at schema validation.
- Unknown sink kind rejects at schema validation.
- YAML cannot name an arbitrary Python function.
