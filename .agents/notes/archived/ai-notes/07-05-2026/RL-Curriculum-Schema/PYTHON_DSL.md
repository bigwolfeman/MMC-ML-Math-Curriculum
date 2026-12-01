# Python Declarative DSL

Date: 2026-07-05

Status: design draft, no implementation.

Related docs:

- `SPEC.md`: broad RL curriculum architecture.
- `ROLLOUT_GRAPH.md`: rollout graph behavior and credit assignment.
- `OBJECT_MODEL.md`: implementation-facing IR/object model.
- `TELEMETRY_ADAPTATION.md`: outer-loop telemetry and adaptation.

## Decision

Python declarations are the primary authoring surface for rollout behavior,
custom losses, credit assignment, reducers, gates, parsers, and adaptation
actions.

YAML is not the behavior language. YAML is an experiment config frontend that
selects and parameterizes registered Python declarations.

The architecture is:

```text
Python declarations ----\
                         -> typed IR/spec objects -> compiler validation -> executor
YAML experiment config --/
```

This keeps the useful parts of declarative design:

- graph inspectability,
- compiler validation,
- visibility enforcement,
- auditable rollout records,
- reproducible configs,
- standard logging,
- registry-based composition.

It avoids the bad part:

- YAML slowly becoming a weak programming language for research logic.

## Doctrine

Use declarative Python for behavior.

Use YAML for experiment configuration.

Use typed IR for safety and auditability.

More concretely:

- Python defines rollout graphs.
- Python defines custom losses.
- Python defines custom reducers and adaptation actions.
- Python defines parsers and gates.
- YAML chooses graph IDs, source stages, trainer algorithm, hyperparameters,
  logging sinks, and registered knobs.
- Both Python builders and YAML loaders compile into the same dataclass object
  model in `OBJECT_MODEL.md`.

## Package Additions

The implementation package should include declaration/builder modules:

```text
src/olympiad_data/rl/
  dsl/
    __init__.py
    graph.py        # RolloutBuilder, phase refs, predicates
    registry.py     # registries for rollouts/losses/gates/parsers/reducers
    losses.py       # LossFn protocol and decorators
    telemetry.py    # reducer/sink/action decorators
  schema.py         # typed IR dataclasses
  compiler.py       # IR validation/compilation
  rollout.py        # executor
  credit.py
  telemetry.py
```

## Registry Model

Python declarations register named objects.

```python
rollout_registry: Registry[RolloutFactory]
loss_registry: Registry[LossFactory]
gate_registry: Registry[GateBackendFactory]
parser_registry: Registry[ParserFactory]
reducer_registry: Registry[ReducerFactory]
adaptation_action_registry: Registry[AdaptationActionFactory]
```

Registry IDs are stable public API:

```text
reflect_retry_reward_v1
grpo_reflection_help_v1
answer_exact
math_answer_v1
ema
require_manual_review
```

YAML may reference registry IDs. YAML may not reference import paths.

## Rollout Builder API

The builder API should feel declarative but produce the same typed IR from
`OBJECT_MODEL.md`.

Example:

```python
from olympiad_data.rl.dsl import rollout


@rollout("reflect_retry_reward_v1")
def reflect_retry_reward(g):
    solver = g.policy("solver", model_ref="trainable")
    reflector = g.policy(
        "reflector",
        model_ref="trainable",
        shares_weights_with=solver,
    )

    attempt_1 = g.policy_call(
        "attempt_1",
        policy=solver,
        prompt="solve_initial",
        parser="math_answer_v1",
        inputs={"problem": g.source.problem},
        outputs={"completion_text": "completion_text", "answer": "answer"},
        max_tokens=512,
    )

    grade_1 = g.verify(
        "grade_1",
        inputs={"answer": attempt_1.answer, "task": g.source.task},
        gates=["answer_exact"],
        failure_summary="bounded_math_failure_v1",
    )

    stop_success = g.terminate("stop_success_no_update", status="no_update")

    reflect = g.policy_call(
        "reflect",
        policy=reflector,
        prompt="reflect_on_failure",
        parser="plain_text_nonempty_v1",
        inputs={
            "problem": g.source.problem,
            "previous_attempt": attempt_1.completion_text,
            "failure_summary": grade_1.failure_summary,
        },
        outputs={"completion_text": "reflection_text"},
        max_tokens=128,
    )

    attempt_2 = g.policy_call(
        "attempt_2",
        policy=solver,
        prompt="solve_with_reflection",
        parser="math_answer_v1",
        inputs={"problem": g.source.problem, "reflection": reflect.completion_text},
        outputs={"completion_text": "completion_text", "answer": "answer"},
        max_tokens=512,
    )

    grade_2 = g.verify(
        "grade_2",
        inputs={"answer": attempt_2.answer, "task": g.source.task},
        gates=["answer_exact"],
    )

    stop_retry_success = g.terminate("stop_retry_success", status="success")
    stop_failure = g.terminate("stop_failure", status="failed")
    stop_unknown = g.terminate("stop_unknown", status="unknown")
    stop_timeout = g.terminate("stop_timeout", status="timeout")
    stop_error = g.terminate("stop_error", status="error")

    grade_1.on(
        verified=stop_success,
        rejected=reflect,
        unknown=stop_unknown,
        timeout=stop_timeout,
        error=stop_error,
    )
    grade_2.on(
        verified=stop_retry_success,
        rejected=stop_failure,
        unknown=stop_unknown,
        timeout=stop_timeout,
        error=stop_error,
    )

    g.credit(
        "reflection_helped",
        when=grade_1.rejected & grade_2.verified,
        target=reflect.tokens,
        value=1.0,
        normalize="group",
    )
```

The Python expression:

```python
grade_1.rejected & grade_2.verified
```

must not become an arbitrary runtime lambda. It should build a typed
`PredicateSpec` tree exactly like:

```yaml
all:
  - phase_status: {phase: "grade_1", status: "rejected"}
  - phase_status: {phase: "grade_2", status: "verified"}
```

## Builder Object Rules

Builder methods return symbolic references, not runtime values.

```python
attempt_1.answer              # ArtifactRef("attempt_1.answer")
grade_1.verified              # PredicateSpec(...)
reflect.tokens                # CreditTarget-compatible token span ref
g.source.problem              # ArtifactRef("source.problem")
```

No builder property should inspect actual rollout data. Builders produce static
IR only.

The builder should reject:

- duplicate phase IDs,
- duplicate policy IDs,
- Python booleans in `when=`,
- raw strings where artifact refs are required,
- routing to non-phase objects,
- credit targets that are not generated spans.

## YAML As Experiment Selection

YAML should look like this:

```yaml
name: "stage59_reflect_retry_grpo"

rollout:
  id: "reflect_retry_reward_v1"
  params:
    first_attempt_max_tokens: 512
    reflection_max_tokens: 128

source:
  kind: "stage_bundle"
  sample_stages: ["59.2.1", "59.2.2", "59.2.3", "59.2.4"]
  eval_stages: ["59.5", "59.6"]

trainer:
  algorithm: "grpo"
  group_size: 8
  kl_beta: 0.001

loss:
  id: "reflection_help_grpo_v1"
  params:
    route: "reflection_helped"

telemetry:
  profile: "rl_default"
  sinks:
    - "wandb"
    - "jsonl"
```

YAML should not define phase graphs for unique research behavior. It can define
simple standard graphs only if they are generated by a registered Python
factory, such as:

```yaml
rollout:
  id: "typed_single_attempt_v1"
```

## Custom Loss Functions

Loss functions should be Python, not YAML.

```python
from olympiad_data.rl.dsl import loss


@loss("reflection_help_grpo_v1")
def reflection_help_grpo(batch, params):
    route = params.get("route", "reflection_helped")
    selected = batch.credit_events(route=route)
    return batch.grpo_loss(
        token_spans=selected.token_spans,
        rewards=selected.values,
        group_by="prompt",
    )
```

YAML can select this loss and set parameters. The function itself is tested
Python code.

## Custom Gates And Parsers

```python
from olympiad_data.rl.dsl import gate, parser


@gate("answer_exact")
def answer_exact(inputs):
    ...


@parser("math_answer_v1")
def math_answer_v1(text, output_schema):
    ...
```

These decorators register implementations. The compiled graph records only the
stable IDs.

## Telemetry Declarations

Standard telemetry profiles can be Python declarations too.

```python
from olympiad_data.rl.dsl import telemetry_profile


@telemetry_profile("rl_default")
def rl_default(t):
    t.emit("rollout_terminal")
    t.emit("phase_status")
    t.emit("gate_status")
    t.emit("credit_event")
    t.reducer.ema(
        "ema_success_by_recipe",
        event="rollout_terminal",
        key_by=["recipe_id"],
        value=t.terminal_success(),
        alpha=0.02,
        min_count=50,
    )
    t.sink("wandb", prefix="rl/")
    t.sink("jsonl", path="data/rl_rollouts/{run_id}.jsonl")
```

YAML selects `profile: rl_default` and may override simple params.

## Typed IR Remains The Audit Surface

Even when authored in Python, every declaration compiles to serializable typed
IR:

```text
RolloutGraphSpec
CreditSpec
TelemetrySpec
LossSpec
```

The compiled IR should be dumped into run artifacts and wandb config so the run
is reproducible without guessing which Python builder produced what.

Required run artifact:

```text
compiled_rl_spec.json
```

This artifact contains:

- graph topology,
- policies,
- phase specs,
- artifact refs,
- visibility rules,
- credit routes,
- selected loss ID and params,
- telemetry profile ID and expanded reducer/sink specs,
- source config,
- git commit.

## What Still Belongs In YAML

- source stage lists,
- run names,
- trainer hyperparameters,
- model/checkpoint IDs,
- registered rollout ID,
- registered loss ID,
- registered telemetry profile ID,
- logging sink selection,
- simple numeric thresholds,
- seeds,
- eval cadence.

## What Must Not Belong In YAML

- custom loss math,
- custom phase semantics,
- parser code,
- gate code,
- adaptation action code,
- arbitrary branch expressions,
- Python import paths,
- shell commands,
- hidden artifact access.

## First Implementation Slice

Implement the Python DSL before broad YAML support:

1. Registry class.
2. `@rollout` decorator.
3. `RolloutBuilder` with:
   - `policy`
   - `policy_call`
   - `verify`
   - `terminate`
   - `credit`
4. Symbolic artifact refs.
5. Symbolic predicates with `&`, `|`, and `~`.
6. Compilation to `RolloutGraphSpec`.
7. The Reflect-Retry-Reward graph above.
8. Tests that compiled graph matches expected IR.

Only after this should YAML selection be added.

