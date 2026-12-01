# RL Curriculum Schema Spec

Date: 2026-07-05

Status: design draft, no implementation.

## Goal

Design a compact reinforcement-learning curriculum architecture over the
existing olympiad data DSL. The system should compile existing generators, stage
bundles, trace obligations, and certification oracles into typed RL tasks without
adding RL-specific logic to the already large generator and curriculum files.

Core doctrine:

```text
Python declarative DSL -> typed IR -> compiler validation -> executor
YAML experiment config -> typed IR -> compiler validation -> executor
```

Python declarations are the primary surface for behavior: rollout graphs,
custom losses, gates, parsers, reducers, and adaptation actions. YAML is the
experiment-selection surface: source stages, registered rollout IDs, registered
loss IDs, hyperparameters, logging, and thresholds.

YAML must not become the behavior language.

The original narrow idea, now superseded, was:

```text
serialized recipe -> generator sample -> typed RL task -> gated transition -> reward -> certificate
```

That is still useful for simple proof-search RL, but it is not general enough.
The better abstraction is:

```text
source task -> rollout graph -> policy calls -> verifier gates -> reward routing -> certificates
```

The schema must support multiple policy roles, conditional phases, retries,
reflection, tool calls, reward masks, and different credit-assignment targets
without turning YAML into executable Python.

The model can act inside a typed math workspace, emit free-form text, or do
both, depending on the rollout graph. Free-form proof prose can be exported
after a successful typed rollout, but arbitrary prose should not receive proof
credit unless it is parsed into typed actions or checked by a declared verifier.

The rollout and credit-assignment layer is specified separately in
`ROLLOUT_GRAPH.md`. That document is the authority for phase contracts,
structured predicates, visibility rules, and reward masks.

The implementation-facing object model is specified in `OBJECT_MODEL.md`.

The Python declaration DSL is specified in `PYTHON_DSL.md`. That document is the
authority for how new rollout graphs, losses, gates, parsers, reducers, and
adaptation actions are authored.

The outer-loop telemetry, EMA state, logging, and declarative adaptation layer is
specified in `TELEMETRY_ADAPTATION.md`.

## Current Repo Surfaces To Reuse

- `configs/runs/*.yaml`: curriculum ordering, bundle pseudo-substages,
  `sample_stages`, `eval_stages`, mixed/sequential modes, lookback exclusions,
  completion gates.
- `src/olympiad_data/runs/schema.py`: validated run config objects and bundle
  handling.
- `src/olympiad_data/generators/registry.py`: generator lookup by stage, domain,
  and registry name.
- `src/olympiad_data/generators/base.py`: practical source `Problem` contract
  used by modern generators.
- `src/olympiad_data/traces/strategy.py`: existing strategy trace surface and
  solver-obligation extraction.
- `src/olympiad_data/traces/tools/obligations.py`: normalized verifier
  obligations.
- `src/olympiad_data/traces/tools/z3_backend.py`: lightweight exact/Z3-backed
  gates.
- `src/olympiad_data/certification/policy.py`: C0-C4 certification requirements
  by stage and problem type.
- `src/olympiad_data/certification/certifier.py`: fail-closed certification
  report builder.
- `src/olympiad_data/datasets/shard_manager.py`: certification-aware sampling
  and manifest/quarantine concepts.

Important caveat: `src/olympiad_data/core/types.py` has an older `Problem`
validator that only accepts stages 1-18. The RL compiler should initially use
`olympiad_data.generators.base.Problem` and treat a future `Problem` unification
as a separate refactor.

## Package Boundary

The later implementation should live in a separate package:

```text
src/olympiad_data/rl/
  __init__.py
  schema.py          # dataclasses / validation for typed IR
  compiler.py        # typed IR -> compiled graph/task artifacts
  rollout.py         # declarative rollout graph executor
  env.py             # Gym-like shell for one-step/typed-action recipes
  state.py           # MathState, ObjectStore, Branch, Obligation
  actions.py         # typed action definitions and parsing
  gates.py           # gate execution and fail-closed policy
  rewards.py         # reward aggregation
  credit.py          # masks and reward routing across phases/policies
  dsl/
    graph.py         # Python declarative rollout builder
    registry.py      # rollout/loss/gate/parser/reducer registries
    losses.py        # custom loss declarations
    telemetry.py     # telemetry profile declarations
  adapters/
    generators.py    # existing generator Problem -> RLTask seed
    traces.py        # existing trace steps -> hints / scripted solution
    certification.py # certification reports -> terminal gates
  verifiers/
    exact.py
    z3.py
    geometry.py
    lean.py
```

The large existing files should only gain tiny adapter exports if absolutely
necessary. RL logic should not be added to `stages.py`, large generator modules,
or existing oracles.

## Architecture Overview

Top-level YAML should select a registered Python rollout/loss/telemetry profile
and provide experiment parameters. It should not define unique research behavior.

Python declaration:

```python
@rollout("reflect_retry_reward_v1")
def reflect_retry_reward(g):
    solver = g.policy("solver", model_ref="trainable")
    reflector = g.policy("reflector", model_ref="trainable", shares_weights_with=solver)

    attempt_1 = g.policy_call(
        "attempt_1",
        policy=solver,
        prompt="solve_initial",
        parser="math_answer_v1",
        inputs={"problem": g.source.problem},
        outputs={"completion_text": "completion_text", "answer": "answer"},
    )
    grade_1 = g.verify(
        "grade_1",
        inputs={"answer": attempt_1.answer, "task": g.source.task},
        gates=["answer_exact"],
        failure_summary="bounded_math_failure_v1",
    )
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
    )
    attempt_2 = g.policy_call(
        "attempt_2",
        policy=solver,
        prompt="solve_with_reflection",
        parser="math_answer_v1",
        inputs={"problem": g.source.problem, "reflection": reflect.completion_text},
        outputs={"completion_text": "completion_text", "answer": "answer"},
    )
    grade_2 = g.verify(
        "grade_2",
        inputs={"answer": attempt_2.answer, "task": g.source.task},
        gates=["answer_exact"],
    )
    g.credit(
        "reflection_helped",
        when=grade_1.rejected & grade_2.verified,
        target=reflect.tokens,
        value=1.0,
        normalize="group",
    )
```

YAML selection:

```yaml
schema_version: 1
name: "stage59_reflect_retry_grpo"
description: "GRPO over Stage 59 reflection retry"

defaults:
  seed: 1234
  difficulty: 1.0
  require_certification: true
  min_source_certification: "C2_proof_leaf"
  terminal_certification: "C2_proof_leaf"
  on_unknown_gate: "reject"
  on_unavailable_backend: "reject"

rollout:
  id: "reflect_retry_reward_v1"
  params:
    first_attempt_max_tokens: 512
    reflection_max_tokens: 128

loss:
  id: "reflection_help_grpo_v1"
  params:
    route: "reflection_helped"

curriculum:
  mode: "sequential"
  completion:
    mode: "verified_success_rate"
    eval_episodes: 600
    min_success_rate: 0.95
    consecutive_evals: 3
    timeout_episodes: 50000
  review:
    current_pct: 0.70
    review_pct: 0.30
    preview_pct: 0.00

source:
  kind: "stage_bundle"
  sample_stages: ["59.2.1", "59.2.2", "59.2.3", "59.2.4"]
  eval_stages: ["59.5", "59.6"]

trainer:
  algorithm: "grpo"
  group_size: 8
  kl_beta: 0.001

telemetry:
  profile: "rl_default"
  sinks: ["wandb", "jsonl"]
```

## Source DSL

`source` decides where tasks come from.

Supported source kinds:

- `stage`: a single real stage or substage.
- `stage_bundle`: explicit member list, mirroring current run-config bundles.
- `run_config`: import `sample_stages` / `eval_stages` from an existing
  `configs/runs/*.yaml` file.
- `generator`: direct registry names from `GeneratorRegistry`.
- `manifest`: pre-generated certified samples or rollout fixtures.

Example:

```yaml
source:
  kind: "run_config"
  path: "configs/runs/stage58_62_verified_goal_bundled.yaml"
  include_bundles:
    - "bundle.58.verified_geometry_synthesis"
    - "bundle.61.verified_combinatorics"
```

The compiler should expand every source into concrete generator calls and record
the provenance:

```text
recipe_id, source_kind, stage_id, generator_name, problem_type, seed, attempt
```

## Policy Role DSL

The schema must not assume one policy call per episode. It should name logical
policy roles and let roles share weights, freeze updates, or receive different
reward masks.

```yaml
policies:
  solver:
    model_ref: "trainable"
    update: true
    shares_weights_with: null
    generation:
      temperature: 0.8
      top_p: 0.95
      max_tokens: 512

  reflector:
    model_ref: "trainable"
    update: true
    shares_weights_with: "solver"
    generation:
      temperature: 0.7
      top_p: 0.95
      max_tokens: 128

  verifier:
    kind: "external"
    update: false
    backends: ["exact", "z3", "domain_oracle"]
```

Policy roles are not necessarily separate neural networks. `solver` and
`reflector` may be the same model with different prompts and different reward
masks. The role boundary exists so credit assignment is explicit.

Allowed `model_ref` values for the first implementation:

- `trainable`: the active model.
- `reference`: frozen reference model for KL or comparison.
- `frozen:<name>`: configured frozen model.
- `external`: non-learned tool/verifier role.

## Rollout Graph DSL

The central abstraction should be a declarative rollout graph. A rollout graph
is a finite sequence/DAG of phases. Phases can call a policy, run a verifier,
branch on a gate, update typed state, or terminate.

```yaml
rollouts:
  - id: "reflect_retry_reward"
    type: "graph"
    start: "attempt_1"
    phases:
      - id: "attempt_1"
        kind: "policy_call"
        policy: "solver"
        prompt: "solve_initial"
        mode: "text_or_typed"
        max_steps: 32
        emits: ["attempt_text", "attempt_actions", "answer"]
        next: "grade_1"

      - id: "grade_1"
        kind: "verifier"
        consumes: "attempt_1"
        gates: ["answer_exact", "terminal"]
        on_verified: "stop_success_no_update"
        on_rejected: "reflect"

      - id: "reflect"
        kind: "policy_call"
        policy: "reflector"
        prompt: "reflect_on_failure"
        mode: "text"
        max_tokens: 128
        visible_inputs: ["problem", "attempt_1.output", "grade_1.failure_summary"]
        emits: ["reflection_text"]
        next: "attempt_2"

      - id: "attempt_2"
        kind: "policy_call"
        policy: "solver"
        prompt: "solve_with_reflection"
        mode: "text_or_typed"
        max_steps: 32
        visible_inputs: ["problem", "reflect.output"]
        emits: ["attempt_text", "attempt_actions", "answer"]
        next: "grade_2"

      - id: "grade_2"
        kind: "verifier"
        consumes: "attempt_2"
        gates: ["answer_exact", "terminal"]
        on_verified: "reward_reflection"
        on_rejected: "stop_failure"

    rewards:
      - id: "reward_reflection"
        when:
          all:
            - phase_status: {phase: "grade_1", status: "rejected"}
            - phase_status: {phase: "grade_2", status: "verified"}
        to_phase: "reflect"
        to_policy: "reflector"
        value: 1.0
        mask: "phase_tokens"

      - id: "stop_success_no_update"
        when:
          phase_status: {phase: "grade_1", status: "verified"}
        value: 0.0
        mask: "none"

      - id: "stop_failure"
        when:
          phase_status: {phase: "grade_2", status: "rejected"}
        value: 0.0
        mask: "none"
```

This represents Reflect-Retry-Reward without executable instructions. The
compiler only needs a fixed library of phase kinds and branch predicates.

Initial phase kinds:

- `policy_call`
- `typed_env_step`
- `verifier`
- `state_update`
- `branch`
- `terminate`

Initial branch predicates:

- `<phase>.verified`
- `<phase>.rejected`
- `<phase>.unknown`
- `<phase>.timeout`
- `all_obligations_closed`
- `max_steps_exceeded`

The schema should prohibit arbitrary predicates. Add new predicates by adding
named compiler primitives, not by embedding Python in YAML.

Final schema should use the structured predicate grammar in `ROLLOUT_GRAPH.md`,
not string expressions.

## Credit Assignment DSL

Credit assignment must be first-class. Some RL methods reward the final answer,
some reward only an intermediate reflection, some reward tool choice but not
tool output, and some use different masks for different policy roles.

```yaml
credit:
  algorithm: "grpo"
  group_size: 8
  kl:
    enabled: true
    reference_policy: "reference"
    beta: 0.001
  routes:
    - reward: "terminal_verified"
      to_phase: "solve"
      to_policy: "solver"
      mask: "all_generated"
    - reward: "reflection_helped"
      to_phase: "reflect"
      to_policy: "reflector"
      mask: "phase_tokens"
    - reward: "tool_validity"
      to_phase: "tool_select"
      mask: "selected_tool_tokens"
```

Mask names should be declarative and compiler-known:

- `none`
- `all_generated`
- `phase_tokens`
- `answer_tokens`
- `typed_action_tokens`
- `reflection_tokens`
- `selected_tool_tokens`

This is the key fix for multi-policy and multi-phase RL. The environment should
return a full rollout record, and the trainer decides which generated token spans
receive which rewards.

## Task DSL

`task` defines how a generated `Problem` becomes an RL task.

```yaml
task:
  state_template: "proof_workspace"
  extractors:
    - "problem_metadata"
    - "question_numbers"
    - "trace_given"
    - "trace_goal"
    - "trace_check_payloads"
    - "certification_report"
  objects:
    infer: true
    namespaces:
      number: true
      expression: true
      equation: true
      point: true
      set: true
      graph: true
      function_table: true
  obligations:
    - from: "trace_solver_obligations"
    - from: "domain_oracle_checks"
    - type: "answer_matches"
  scripted_solution:
    from: "trace_steps"
    use_as: ["behavior_clone_seed", "rollout_debug", "teacher_policy"]
```

The task compiler must not infer hidden math from arbitrary natural language.
It can use question text for object extraction only when the recipe names a
bounded parser/extractor. Otherwise the trace/check payloads are the safer
source of truth.

## Action DSL

Actions should be typed and symbolic. They should not be raw trace lines.

Initial action families:

```yaml
actions:
  policy: "typed"
  allowed:
    - "object.bind"
    - "expression.rewrite"
    - "equation.add_both_sides"
    - "equation.multiply_both_sides"
    - "equation.divide_by_nonzero"
    - "substitution.apply"
    - "case.split"
    - "case.close"
    - "branch.close_exhaustive"
    - "theorem.invoke"
    - "construction.add"
    - "gate.check"
    - "lemma.open"
    - "lemma.close"
    - "answer.submit"
  max_new_objects: 12
  max_open_branches: 6
```

Each action should compile into a normalized object:

```yaml
action:
  type: "equation.divide_by_nonzero"
  target: "eq_1"
  divisor: "expr_d"
  creates: "eq_2"
  gates:
    - type: "nonzero"
      object: "expr_d"
```

This makes the verifier path explicit and keeps trace generation as a renderer,
not the source of truth.

## Gate DSL

Gates are reusable checks. They must be fail-closed.

```yaml
gates:
  per_action:
    - "action_schema"
    - "object_exists"
    - "type_compatible"
    - "preconditions_hold"
  terminal:
    - "all_obligations_closed"
    - "answer_exact"
    - "branch_exhaustive"
    - "certification_at_least:C2_proof_leaf"
  backends:
    exact:
      enabled: true
    z3:
      enabled: true
      timeout_ms: 1000
    lean:
      enabled: false
      timeout_ms: 5000
```

Initial gate names:

- `action_schema`
- `object_exists`
- `type_compatible`
- `preconditions_hold`
- `no_hidden_division_by_zero`
- `branch_exhaustive`
- `answer_exact`
- `obligation_verified`
- `certification_at_least:<level>`
- `formal_artifact_valid`

Unknown, unavailable, or timed-out gates should not be treated as verified.
The recipe may choose `reject` or `zero_reward`, but it must be explicit.

## Reward DSL

Reward should be decomposed so failures are diagnosable.

```yaml
reward:
  components:
    valid_action: 0.02
    verified_gate: 0.08
    close_obligation: 0.20
    close_branch: 0.15
    terminal_verified: 1.00
    invalid_action: -0.20
    unverifiable_action: -0.10
    contradiction_refuted: -0.30
    dropped_branch: -0.50
  shaping:
    progress_metric: "open_obligation_count"
    discount_repeated_state: true
    proof_length_bonus:
      enabled: false
      after_terminal_only: true
      weight: 0.01
```

Do not optimize for short traces until terminal correctness is stable. A length
bonus can create reward hacking if the verifier is incomplete.

## Trainer Algorithm DSL

The rollout schema should be algorithm-neutral. The same task source and rollout
graph should support multiple trainer algorithms when the required rollout
fields are present.

```yaml
trainer:
  algorithm: "grpo"
  group_size: 8
  generations_per_prompt: 8
  loss:
    normalize_advantages: "group"
    reward_routes_from: "credit.routes"
  kl:
    enabled: true
    beta: 0.001
    reference_policy: "reference"
```

Initial supported algorithm names:

- `grpo`
- `ppo`
- `rejection_sampling_sft`
- `dpo_from_rollouts`
- `behavior_clone_scripted`

The schema can validate algorithm requirements without knowing the trainer
implementation. For example, `grpo` requires grouped completions and scalar
reward routes; `behavior_clone_scripted` requires a scripted solution source;
Reflect-Retry-Reward requires at least two attempt phases and one reflection
phase.

## Curriculum DSL

RL curricula should mirror the run-config design but use RL-specific graduation
criteria.

```yaml
curriculum:
  mode: "sequential"
  stages:
    - recipe: "rl.58.geometry_exact_predicates"
      sample_weight: 1.0
      completion:
        mode: "verified_success_rate"
        eval_episodes: 600
        min_success_rate: 0.95
        consecutive_evals: 3
    - recipe: "rl.62.mixed_proof_assembly"
      sample_weight: 1.0
      completion:
        mode: "verified_success_rate"
        eval_episodes: 600
        min_success_rate: 0.90
        consecutive_evals: 4
  review:
    current_pct: 0.70
    review_pct: 0.30
    preview_pct: 0.00
    exclude_from_review: ["rl.format_only"]
```

Possible completion modes:

- `verified_success_rate`
- `mean_terminal_reward`
- `min_per_substage_success_rate`
- `fixed_episodes`
- `manual_gate`

For bundled recipes, `min_per_substage_success_rate` is important. Otherwise the
policy can pass by dominating a few easy substages while failing rare branches.

## Reflect-Retry-Reward Stress Test

The schema must be able to represent the training pattern from
`Reflect, Retry, Reward: Self-Improving LLMs via Reinforcement Learning` with a
Python-declared rollout graph and YAML experiment selection:

1. First attempt solves the task.
2. External verifier gives binary success/failure.
3. If the first attempt succeeds, no reflection reward is needed.
4. If the first attempt fails, the model emits a reflection.
5. The model retries with that reflection in context.
6. If the retry succeeds, reward only the reflection phase tokens.
7. If the retry fails, do not reward the reflection.

Minimal YAML selection:

```yaml
rollout:
  id: "reflect_retry_reward_v1"

loss:
  id: "reflection_help_grpo_v1"

source:
  kind: "stage_bundle"
  sample_stages: ["59.2.1", "59.2.2", "59.2.3", "59.2.4"]
  eval_stages: ["59.5", "59.6"]
```

The graph and loss behavior are declared in Python; see `PYTHON_DSL.md`.

This does not require multiple neural policies. `solver` and `reflector` can
share the same trainable model. The distinction is logical: different prompts,
different generated spans, different reward masks.

This stress test changes the design priority:

- `env.step(action)` is not the universal abstraction.
- `rollout.execute(task)` is the universal abstraction.
- A Gym-like typed-action env is one rollout phase type, not the whole RL system.

## Non-Obvious Current DSL Features To Exploit

1. Bundle pseudo-substages are already a solved abstraction.
   `StageSpec.sample_stages` and `eval_stages` let us grade a semantic cluster
   instead of one tiny substage at a time.

2. The certification stack already has a fail-closed shape.
   `build_certification_report` separates trace shape, numeric answer checks,
   solver obligations, domain oracles, and formal artifacts. RL can reuse those
   as terminal gates.

3. Trace obligations are normalized enough to become action gates.
   `VerificationObligation(kind, payload)` is almost the exact internal object
   an RL gate needs.

4. Strategy trace prefixes can become render targets.
   Existing `given:`, `goal:`, `case:`, `check:`, `lemma:`, `depends_on:`,
   `assemble:`, and `answer:` lines can render successful rollouts into the
   same high-SNR trace style without letting free-form trace strings drive state.

5. Certified shard generation already has manifest and quarantine ideas.
   RL rollout collection should mirror this: accepted rollout manifest,
   rejected rollout diagnostics, and bounded retry limits.

6. Generator config modules already encode operand shapes, weights, friendly
   denominator pools, trace-length gates, and boundary controls. Those are
   useful as source-distribution controls for RL tasks.

7. `eval_stages` can differ from `sample_stages`.
   This is useful for OOD-ish RL evaluation: train on standard generators, eval
   on reject/boundary/edge substages or held-out generator families.

## Footguns

- Do not grade arbitrary natural-language proof text. Use typed actions and
  render text afterward.
- Do not treat `UNKNOWN`, `UNAVAILABLE`, timeout, or parser failure as progress.
- Do not infer mathematical objects from spun question prose unless the recipe
  names a bounded extractor.
- Do not couple recipes to generator internals beyond the public `Problem`
  surface and trace/check payloads.
- Do not let YAML execute Python or call arbitrary functions.
- Do not over-reward step validity. A policy can learn to take many safe useless
  actions unless progress is tied to closed obligations.
- Do not use source traces with too much trace diversity as RL action targets.
  The trace renderer should stay predictable; diversity belongs mostly in
  source tasks and objects.
- Do not call C2/C3 rollout certification C4. Lean/kernel checks must be a
  separate explicit gate.
- Do not hard-code one policy call per episode. Useful RL methods may require
  retries, reflection, tool calls, critic calls, or multi-phase reward routing.
- Do not assume multiple policy roles imply multiple model weights. A role can
  be a prompt, visibility, and reward-mask boundary over the same trainable
  model.
- Do not allow arbitrary branch expressions or Python callbacks in YAML. Add
  named phase kinds and named predicates instead.
- Do not reward reflection/prose merely because the second answer is correct if
  the retry had hidden oracle data. Phase visibility must be explicit.

## Minimum Pilot

The first pilot should not attempt all math domains or all rollout graphs.

Pilot recipe set for typed-action RL:

1. `rl.58.geometry_exact_predicates`
   - Source: `58.1`, `58.2.1`, `58.2.2`, `58.2.3`, `58.2.4`
   - Actions: bind objects, check gate, close leaf, submit answer
   - Gates: exact geometry / verified-goal payload / answer exact

2. `rl.59.inequality_equality_cases`
   - Source: `59.2.1`-`59.2.4`, `59.3`
   - Actions: bind variables, assert equality case, check bounded obligation,
     submit answer
   - Gates: bounded equality/counterexample search, domain legality

3. `rl.61.combinatorics_finite_gates`
   - Source: `61.2.1`-`61.2.4`, `61.3`, `61.4`
   - Actions: bind finite universe, split/count, check partition/count gate,
     submit answer
   - Gates: finite partition, graph feasibility, exact count

Acceptance gates for the pilot:

- Python DSL compilation validates duplicate IDs, bad refs, unknown gates,
  invalid credit targets, and hidden-artifact prompt access.
- YAML selection validation rejects unknown registered rollout/loss/profile IDs
  and invalid source stage lists.
- Known scripted solutions compiled from existing traces reach terminal reward.
- Deliberately invalid actions fail:
  - division by zero
  - dropped branch
  - wrong final answer
  - unsupported gate
  - unavailable backend when policy says reject
- Rollout manifest records source provenance, actions, gate results, reward
  components, terminal certificate, and rejection reason.
- A successful rollout can render back to the existing high-SNR trace skeleton.

Second pilot for multi-phase RL:

- Implement `reflect_retry_reward` over one finite domain first, preferably
  Stage 59 or 61.
- Use the same model role for `solver` and `reflector`, but route reward only
  to `reflect`.
- Verifier output visible to reflection should be a bounded failure summary,
  not oracle payloads or gold answers.
- Acceptance gate: a scripted fake policy can produce one failed first attempt,
  one useful reflection, one successful retry, and the rollout record assigns
  nonzero reward only to reflection tokens.

## Independent Subagent Design Comparison

Subagent: `Sagan the 2nd`

Scope: read-only inspection of current repo DSL surfaces, with emphasis on
non-obvious reuse.

### Where The Designs Agree

Both designs converge on the same backbone:

- RL should be a thin overlay on the existing stage/run/generator/certification
  DSL, not a new generator system.
- Existing run bundles should be reused for curriculum nodes.
- `sample_stages` and `eval_stages` should remain separate so training and eval
  distributions can differ.
- Certified generation should be required for RL source tasks.
- Certification reports should become hidden reward/gate metadata.
- Existing trace obligations are the best available lightweight verification
  substrate.
- Non-certified shard paths that emit fallback/error samples are unacceptable
  for RL reward data.
- Stage IDs must remain strings; dotted substages must not be treated as floats.

Sagan also emphasized two points worth adopting:

- Include shard-level knobs in the RL curriculum schema: `shard_size`,
  `max_certification_attempts`, `certification_policy`, and
  `min_certification_level`.
- Preserve optional current/review/preview/adaptive/NLP mixing concepts from the
  existing sampler, but keep NLP mass explicitly opt-in for RL.

### Main Disagreement

Sagan proposed `action.type: text_solution`, with reward components for answer,
trace shape, proof leaf, proof graph, and brevity.

That may be useful later as a compatibility mode, but it should not be the first
environment. Text-solution actions are too close to arbitrary proof-prose
grading. They risk rewarding trace-shape compliance while hiding whether each
mathematical transition was legal.

Decision:

- Primary mode: `action.policy: typed`
- Optional later mode: `action.policy: text_solution`
- Text mode must require a typed post-parser and must not receive proof-leaf
  reward from trace shape alone.

The typed-action design makes the verifier path explicit:

```text
action object -> precondition gates -> state transition -> obligation closure
```

The text-solution design can remain a later bridge:

```text
text rollout -> trace parser -> typed action candidates -> same gates
```

### Adopted Schema Additions From Sagan

Add this optional block under `defaults` or per recipe:

```yaml
shard:
  enabled: true
  shard_size: 2048
  require_certification: true
  certification_policy: "olympiad_certified"
  min_certification_level: "C2_proof_leaf"
  max_certification_attempts: 8
  write_manifest: true
  quarantine_rejections: true
```

Add this optional block under `curriculum.review`:

```yaml
review:
  current_pct: 0.70
  review_pct: 0.30
  preview_pct: 0.00
  adaptive: false
  nlp_weight: 0.00
```

Add task-level generation filters:

```yaml
generation:
  difficulty: 1.0
  require_trace_prefixes: ["given:", "goal:", "check:"]
  require_strategy_keys: []
  reject_problem_types: []
  holdout_problem_types: []
```

Note: `difficulty_schedule` exists in the current run schema, but live runtime
scheduling was not verified during this design pass. Treat it as future intent,
not an already proven active knob.

### Open Design Choice

The first pilot can use either:

1. Stage 59 inequalities.
   - Cleaner Z3/bounded obligations.
   - Good for proving the typed action and reward gates.

2. Stage 61 combinatorics.
   - Finite-state, easy to brute-force.
   - Good for branch/exhaustiveness reward.

3. Stage 58 geometry.
   - Most strategically important long term.
   - Harder object/state design; better as the second or third pilot unless
     geometry is the immediate priority.

Recommended first pilot: Stage 59 or 61, then Stage 58 once the transition
kernel is proven.

## Refactor Implications

This schema intentionally avoids requiring a large refactor now. However, it
will make the later refactor clearer:

- `stages.py` should eventually split stage metadata by domain/band.
- `Problem` should be unified so modern string substages and stages above 18 do
  not rely on the generator-local dataclass.
- Existing large generator modules should gradually expose small declarative
  specs instead of embedding all sampling and trace logic in one file.
- Oracles should move toward a common `check(payload) -> CertificationCheck`
  contract so RL gates and data certification share the same backend wrappers.

The RL schema should be implemented as a consumer of current contracts first,
not as a forcing function for those refactors.
