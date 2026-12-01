# Rollout Graph and Credit Assignment Spec

Date: 2026-07-05

Status: design draft, no implementation.

Parent spec: `Ai-notes/07-05-2026/RL-Curriculum-Schema/SPEC.md`

Implementation-facing object model:
`Ai-notes/07-05-2026/RL-Curriculum-Schema/OBJECT_MODEL.md`

Python declaration DSL:
`Ai-notes/07-05-2026/RL-Curriculum-Schema/PYTHON_DSL.md`

## Why This Exists

The RL curriculum schema cannot be centered on a single `env.step(action)` loop.
That is too narrow for multi-attempt, reflection, tool-use, verifier-in-the-loop,
or multi-policy training.

The core abstraction should be:

```text
Task -> RolloutGraph -> Phase executions -> Artifacts -> Gates -> Credit routes -> RolloutRecord
```

The graph must be declarative enough to compile into typed IR, but behavior
should be authored in Python declarations rather than complex YAML. YAML may
select registered graphs and supply parameters; it should not express unique
research control flow.

## Design Constraints

1. No arbitrary callback references in YAML experiment configs.
2. No string expressions as branch logic in typed IR.
3. All phase inputs and outputs must be typed artifacts.
4. Every generated token span must be attributable to one policy role and one
   phase.
5. Reward must route to explicit spans, not to "the episode" by default.
6. Hidden verifier data must not leak into later policy prompts unless a
   visibility rule explicitly exposes a sanitized artifact.
7. Unknown, unavailable, timeout, parser failure, or unsupported gate status is
   not success.
8. A rollout graph must compile to a finite static graph before execution.

## Core Concepts

### Policy Role

A policy role is a logical generator of tokens or typed actions. It is not
necessarily a separate model.

Examples:

- `solver`: attempts the math task.
- `reflector`: produces self-reflection or repair advice.
- `tool_selector`: chooses a formal tool or verifier call.
- `reference`: frozen model for KL.
- `verifier`: external non-trainable role.

Typed IR shape:

```yaml
policies:
  solver:
    kind: "model"
    model_ref: "trainable"
    update: true
    generation_profile: "math_solve_default"

  reflector:
    kind: "model"
    model_ref: "trainable"
    shares_weights_with: "solver"
    update: true
    generation_profile: "reflection_short"

  verifier:
    kind: "external"
    update: false
    backends: ["exact", "z3", "domain_oracle"]
```

Compile-time checks:

- Every `policy_call` phase names a known policy.
- `shares_weights_with` targets another model policy, not an external role.
- `update: false` policies cannot receive credit routes.
- External policies cannot generate trainable token spans.

### Phase

A phase is one node in a rollout graph.

Allowed initial phase kinds:

- `policy_call`
- `typed_env`
- `verifier`
- `state_update`
- `branch`
- `terminate`

Every phase has:

- `id`
- `kind`
- `inputs`
- `outputs`
- `next` or explicit branch targets

No phase may read global state implicitly. If it needs a value, the value must be
listed in `inputs`.

### Artifact

An artifact is a typed value produced by a phase.

Initial artifact types:

- `problem`
- `prompt`
- `completion_text`
- `token_span`
- `typed_action_sequence`
- `answer`
- `reflection_text`
- `gate_report`
- `failure_summary`
- `state_snapshot`
- `state_delta`
- `certificate`
- `rollout_status`

Artifact references use:

```text
phase_id.output_name
```

Examples:

- `attempt_1.answer`
- `grade_1.failure_summary`
- `reflect.completion_text`

### Visibility

Visibility is separate from artifact existence.

Artifact visibility classes:

- `public`: may be used in future prompts.
- `hidden`: may be used by verifier/reward logic only.
- `sanitized`: derived artifact safe for future prompts.
- `train_only`: visible to loss/credit code, not to model prompts.

Rule: verifier payloads, gold answers, and exact oracle internals are hidden by
default. A later policy phase can only see `public` or `sanitized` artifacts.

Example:

```yaml
visibility:
  grade_1.gate_report: "hidden"
  grade_1.failure_summary: "sanitized"
  source.answer: "hidden"
```

## Structured Predicate DSL

Do not use strings like this in typed IR:

```yaml
when: "grade_1.rejected and grade_2.verified"
```

Use a fixed structured predicate grammar. Python declarations may build this
grammar with overloaded operators such as `grade_1.rejected & grade_2.verified`,
but the compiled object must be structured IR:

```yaml
when:
  all:
    - phase_status: {phase: "grade_1", status: "rejected"}
    - phase_status: {phase: "grade_2", status: "verified"}
```

Allowed predicates:

```yaml
phase_status:
  phase: "grade_1"
  status: "verified"     # verified | rejected | unknown | timeout | error

gate_status:
  phase: "grade_1"
  gate: "answer_exact"
  status: "verified"

artifact_exists:
  ref: "reflect.completion_text"

obligations_closed:
  phase: "attempt_2"

max_steps_exceeded:
  phase: "attempt_2"
```

Boolean combinators:

```yaml
all: [ ... ]
any: [ ... ]
not: { ... }
```

Compile-time checks:

- Referenced phases must exist.
- Referenced gates must be emitted by the target phase.
- Predicate status values must be from a fixed enum.
- Predicates cannot call functions or compare arbitrary values.

## Phase Contracts

### `policy_call`

Purpose: call a model role and produce token spans plus parsed outputs.

Typed IR shape:

```yaml
- id: "attempt_1"
  kind: "policy_call"
  policy: "solver"
  prompt_template: "solve_initial"
  mode: "text"              # text | typed_actions | text_or_typed
  inputs:
    problem: "source.problem"
  output_schema:
    completion_text: "completion_text"
    answer: "answer"
    actions: "typed_action_sequence?"
  parser: "math_answer_v1"
  max_tokens: 512
  on_parse_error: "rejected"
  next: "grade_1"
```

Output requirements:

- Always emits a `token_span` for generated tokens.
- Emits parsed artifacts only if parser succeeds.
- Parser failure is a phase status, not an exception swallowed as success.

### `typed_env`

Purpose: run a bounded typed-action environment as one rollout phase.

Typed IR shape:

```yaml
- id: "solve_typed"
  kind: "typed_env"
  policy: "solver"
  state: "task.initial_state"
  action_space: "inequality_leaf_v1"
  max_steps: 32
  per_step_gates: ["action_schema", "object_exists", "preconditions_hold"]
  terminal_gates: ["all_obligations_closed", "answer_exact"]
  outputs:
    actions: "typed_action_sequence"
    answer: "answer"
    state: "state_snapshot"
  next: "grade"
```

`typed_env` is not the universal RL interface. It is one phase type inside a
larger rollout graph.

### `verifier`

Purpose: evaluate artifacts with declared gates.

Typed IR shape:

```yaml
- id: "grade_1"
  kind: "verifier"
  consumes: "attempt_1"
  inputs:
    answer: "attempt_1.answer"
    task: "source.task"
  gates:
    - "answer_exact"
    - "certification_at_least:C2_proof_leaf"
  failure_summary:
    enabled: true
    template: "bounded_math_failure_v1"
    expose: "sanitized"
  on:
    verified: "stop_success_no_update"
    rejected: "reflect"
    unknown: "stop_unknown"
    timeout: "stop_timeout"
```

Verifier outputs:

- `gate_report`: hidden by default.
- `status`: `verified`, `rejected`, `unknown`, `timeout`, or `error`.
- `failure_summary`: optional sanitized artifact.

Verifier must fail closed:

- Missing artifact: `error`.
- Unsupported gate: `error`.
- Backend unavailable: `unknown` or `error`, never `verified`.
- Timeout: `timeout`, never `verified`.

### `state_update`

Purpose: perform a declarative non-policy transformation over artifacts.

Allowed transformations must be compiler-known.

Example:

```yaml
- id: "make_retry_context"
  kind: "state_update"
  transform: "append_context"
  inputs:
    problem: "source.problem"
    reflection: "reflect.completion_text"
  outputs:
    retry_context: "prompt_context"
  next: "attempt_2"
```

No Python function paths in serialized IR. Custom transforms should be registered
Python declarations that compile to stable IDs.

### `branch`

Purpose: route control with structured predicates.

Example:

```yaml
- id: "route_after_grade"
  kind: "branch"
  cases:
    - when:
        phase_status: {phase: "grade_1", status: "verified"}
      next: "stop_success_no_update"
    - when:
        phase_status: {phase: "grade_1", status: "rejected"}
      next: "reflect"
  default: "stop_error"
```

### `terminate`

Purpose: end a rollout with a named terminal status.

```yaml
- id: "stop_failure"
  kind: "terminate"
  status: "failed"
```

Terminal statuses:

- `success`
- `failed`
- `no_update`
- `unknown`
- `timeout`
- `error`

## Credit Route Contract

A credit route maps a reward event to generated token spans or typed action
spans.

Typed IR shape:

```yaml
credit:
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

Allowed masks:

- `none`
- `all_generated`
- `phase_tokens`
- `answer_tokens`
- `typed_action_tokens`
- `reflection_tokens`
- `selected_tool_tokens`

Compile-time checks:

- Target policy must be trainable.
- Target phase must generate a compatible span.
- `mask` must be compatible with the phase output type.
- Credit routes cannot target hidden verifier artifacts.
- Every nonzero reward route must have a structured `when` predicate.

Runtime output:

```yaml
credit_events:
  - route: "reflection_helped"
    value: 1.0
    policy: "reflector"
    phase: "reflect"
    token_span: [128, 172]
```

## Reflect-Retry-Reward Fully Specified

This is the first stress test because it needs conditional phases and masked
credit assignment, but no arbitrary code.

```yaml
rollouts:
  - id: "reflect_retry_reward_v1"
    start: "attempt_1"
    phases:
      - id: "attempt_1"
        kind: "policy_call"
        policy: "solver"
        prompt_template: "solve_initial"
        mode: "text_or_typed"
        inputs:
          problem: "source.problem"
        output_schema:
          completion_text: "completion_text"
          answer: "answer"
          actions: "typed_action_sequence?"
        parser: "math_answer_or_actions_v1"
        max_tokens: 512
        on_parse_error: "rejected"
        next: "grade_1"

      - id: "grade_1"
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

      - id: "reflect"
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
        next: "attempt_2"

      - id: "attempt_2"
        kind: "policy_call"
        policy: "solver"
        prompt_template: "solve_with_reflection"
        mode: "text_or_typed"
        inputs:
          problem: "source.problem"
          reflection: "reflect.completion_text"
        output_schema:
          completion_text: "completion_text"
          answer: "answer"
          actions: "typed_action_sequence?"
        parser: "math_answer_or_actions_v1"
        max_tokens: 512
        on_parse_error: "rejected"
        next: "grade_2"

      - id: "grade_2"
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

      - id: "stop_success_no_update"
        kind: "terminate"
        status: "no_update"

      - id: "stop_retry_success"
        kind: "terminate"
        status: "success"

      - id: "stop_failure"
        kind: "terminate"
        status: "failed"

      - id: "stop_unknown"
        kind: "terminate"
        status: "unknown"

      - id: "stop_timeout"
        kind: "terminate"
        status: "timeout"

      - id: "stop_error"
        kind: "terminate"
        status: "error"

    credit:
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

Key behavior:

- First-attempt success gives terminal `no_update`, not positive reflection
  reward.
- Retry success after failure rewards only the reflection phase.
- Failed retry gives no positive reward.
- Reflection sees a sanitized failure summary, not hidden verifier payloads.
- The same model can back both `solver` and `reflector`; credit still targets
  only the reflection token span.

## Rollout Record

Every execution should emit a record that can be audited offline.

Required fields:

```yaml
rollout_id: "uuid"
recipe_id: "rl.meta.reflect_retry.stage59"
source:
  stage_id: "59.2.4"
  problem_type: "verified_inequality_59_2_4"
  seed: 123
phases:
  - id: "attempt_1"
    kind: "policy_call"
    policy: "solver"
    status: "completed"
    output_refs: ["attempt_1.completion_text", "attempt_1.answer"]
    token_span: [0, 84]
  - id: "grade_1"
    kind: "verifier"
    status: "rejected"
    gate_summary:
      answer_exact: "refuted"
  - id: "reflect"
    kind: "policy_call"
    policy: "reflector"
    status: "completed"
    token_span: [85, 118]
  - id: "grade_2"
    kind: "verifier"
    status: "verified"
terminal_status: "success"
credit_events:
  - route: "reflection_helped"
    policy: "reflector"
    phase: "reflect"
    value: 1.0
    token_span: [85, 118]
hidden_artifacts:
  present: true
  exported: false
```

The record is the audit surface. If a reward was assigned, the record must show
which gate justified it and which tokens received it.

## Compile-Time Validation

A rollout graph is invalid if:

- It has no start phase.
- A `next` target does not exist.
- A branch case references an unknown phase or gate.
- A policy phase references an unknown policy.
- A verifier phase references an unknown gate.
- A credit route targets a non-trainable policy.
- A credit route targets a phase with no generated span.
- A later prompt input references a hidden artifact.
- A cycle exists without an explicit bounded `max_iterations`.
- A terminal path can be reached with nonzero reward but no verifier-backed
  predicate.

Cycles should be banned for the first implementation. If retries beyond one are
needed later, add a bounded loop primitive with an explicit max count.

## Runtime Validation

The executor must fail closed:

- Missing phase output: terminate `error`.
- Parser failure: phase status `rejected` or `error`, according to config.
- Verifier timeout: phase status `timeout`.
- Backend unavailable: phase status `unknown` or `error`.
- Hidden artifact requested by prompt: terminate `error`.
- Credit route predicate cannot be evaluated: no reward and record an error.

## Minimum Implementation Slice

Implement this before the broader RL curriculum:

1. Schema validator for `PolicyRole`, `Phase`, `StructuredPredicate`, and
   `CreditRoute`.
2. Rollout executor with only:
   - `policy_call` using fake/scripted policies,
   - `verifier` using a tiny exact answer checker,
   - `terminate`,
   - structured predicates,
   - credit route emission.
3. One scripted Reflect-Retry-Reward fixture:
   - first attempt wrong,
   - reflection emitted,
   - second attempt correct,
   - reward assigned only to reflection token span.
4. Negative fixtures:
   - first attempt correct -> no reflection reward,
   - retry wrong -> no reward,
   - hidden oracle artifact requested -> error,
   - unknown predicate phase -> schema rejection,
   - credit route targets frozen policy -> schema rejection.

Only after that should the typed math environment and full stage recipes be
layered in.
