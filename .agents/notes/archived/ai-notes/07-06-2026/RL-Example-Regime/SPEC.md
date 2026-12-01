# RL Example Regime Spec

Date: 2026-07-06

## Purpose

Build a deliverable RL training regime that teaches the model to handle richer
problem statements while preserving clean verifier-grounded reward.

This is not another topic-coverage pass. The goal is to turn existing verified
curriculum generators, starting with Stage 5, into RL tasks with:

- example-style problem surfaces;
- benign distractors in the public question;
- hidden verifier targets;
- first-attempt, reflection, and retry phases;
- credit assigned to the reflection only when it helps a failed first attempt
  become a successful retry.

The working regime name should be:

```text
stage5_example_reflect_retry
```

Avoid `realistic` in code/config names. Use `example`, `contextual`,
`distractor`, `reflect_retry`, and `stage5` naming instead.

## Non-Negotiables

1. No answer leakage.
   Public prompt artifacts must not contain the hidden answer or any equivalent
   direct echo.

2. Distractors go in questions, not traces.
   The public problem may include extra quantities, alternate descriptions, or
   irrelevant-but-benign context. Trace/credit targets stay predictable and
   high-SNR.

3. Reflection is conditional.
   If the first attempt succeeds, terminate. Do not force a critique on easy
   wins.

4. Reflection reward is causal.
   Reward reflection tokens only when:
   - first answer fails;
   - retry answer succeeds;
   - the retry used the reflection in context.

5. Binary answer reward is not enough.
   The final answer verifier decides correctness, but the training signal should
   be maskable by phase: first attempt, reflection, retry, or all generated
   tokens depending on the configured loss route.

6. No self-judge reward.
   The model can generate reflections, but it cannot grade them. Reward comes
   from external verifier outcome deltas.

7. Keep the DSL declarative at the regime level.
   YAML selects registered Python behaviors. Prompt adaptation, distractor
   insertion, parsing, and credit rules are Python objects.

## Paper Anchor

The closest prior-art shape is Reflect, Retry, Reward:

- initial attempt;
- if failed, generate self-reflection;
- retry with reflection in context;
- if retry succeeds, reward reflection tokens.

We should borrow the reward topology, not the whole implementation. Our
advantage is that most tasks are synthetic and verifier-backed, so we can
control answer leakage, branch balance, and distractor families more tightly.

## First Deliverable

### Config

```text
configs/rl/stage5_example_reflect_retry.yaml
```

### Registered Selection

```text
name: stage5_example_reflect_retry
rollout.id: example_reflect_retry_v1
loss.id: grpo_reflection_credit_v1
telemetry.id: example_reflect_retry_health_v1
source.kind: stage_bundle
source.sample_stages: ["5.1", "5.2", "5.3", ...]
source.eval_stages: held-out Stage 5 substages or seed-disjoint Stage 5 mix
source.require_certification: true
```

Exact substage list should be derived from current Stage 5 registry at
implementation time. The first pass should include:

- expression evaluation;
- one-variable linear equations;
- two-sided equations;
- formula substitution/rearrangement;
- slope/line basics;
- function evaluation/inverse basics if already verified enough for RL.

Do not include fragile proof-language Stage 5 variants until the answer parser
and verifier path are proven.

## Objects

### `ExamplePromptAdapter`

Input: compiled `RolloutTask` with public question and hidden answer.

Output: adapted public question plus prompt metadata.

Responsibilities:

- wrap a direct curriculum question in one of several example-style shells;
- inject benign distractors from a finite typed distractor library;
- preserve the underlying solvable task exactly;
- record distractor metadata as public provenance, not hidden target data;
- reject adapted prompts that echo the answer.

Example public shapes:

```text
A worksheet has these notes: ...
Only one line is needed for the requested value. Find ...
```

```text
In a worked example, the teacher wrote ...
The extra measurement is not needed. Solve ...
```

```text
Compare the two statements below and answer only the requested algebra question:
...
```

The exact wording must be spun, but the trace target should remain canonical.

### `DistractorPolicy`

Finite registered policy that creates benign distractors by type.

Stage 5 distractor types:

- `extra_number`: unused integer/decimal/fraction in safe magnitude range;
- `extra_variable`: variable not present in the target equation;
- `alternate_unit`: irrelevant unit phrase;
- `nearby_equation`: another equation clearly labelled as not the target;
- `context_fact`: non-mathematical sentence with a number;
- `format_noise`: table/list/bullet surface without changing target.

Rules:

- distractors must be semantically inert;
- no distractor may create another plausible answer to the same instruction;
- no hidden answer echo;
- no adversarial ambiguity in the first regime;
- bounded length so context does not swamp the math.

### `AttemptParser`

Parses model answer attempts.

Stage 5 parser should support:

- integer;
- signed integer;
- fraction;
- decimal;
- `x = value`;
- line equation where relevant;
- symbolic expression where relevant.

Parser output:

```text
parsed_answer
parse_status
parse_error_code
normalized_answer
```

Parser failures are verifier failures, not reward-model decisions.

### `HiddenAnswerVerifier`

External verifier with task-type dispatch.

For first deliverable:

- exact numeric equivalence;
- linear equation solution equivalence;
- expression equivalence where safe;
- slope/line equivalence only for selected known forms.

If a task cannot be safely verified, do not include it in this regime.

### `ReflectRetryRollout`

Phases:

1. `attempt_0`
   - policy call;
   - public prompt only;
   - parse and verify.

2. `stop_success`
   - if `attempt_0` verified;
   - emit terminal success;
   - no reflection.

3. `reflect`
   - only if `attempt_0` failed;
   - model sees public prompt, its first answer, and a compact failure signal;
   - hidden answer is never shown;
   - reflection tokens are train-only and maskable.

4. `attempt_1`
   - model sees public prompt plus reflection;
   - parse and verify retry.

5. `stop_retry_success` or `stop_retry_failed`
   - terminal outcome;
   - emits credit events according to delta.

### `FailureSignal`

The reflection prompt should not reveal the answer. It may reveal:

- parse failure;
- wrong final answer;
- wrong form;
- algebraic verifier mismatch;
- domain violation;
- missing answer.

It must not reveal:

- correct answer;
- corrected equation;
- target subexpression;
- verifier trace that solves the problem.

### `ReflectionCreditRoute`

Credit rules:

```text
if attempt_0.failed and attempt_1.verified:
    reward reflect tokens
```

Optional secondary routes, off by default:

```text
if attempt_0.failed and attempt_1.verified:
    small reward retry answer tokens

if attempt_0.failed and attempt_1.failed:
    no reward, optional negative terminal telemetry only

if attempt_0.verified:
    no reflection phase, optional direct-answer reward route for separate ablation
```

The default regime should reward reflection tokens only. That is the cleanest
test of whether reflection learns useful correction behavior.

## Prompt Contract

### Attempt 0 Prompt

Public only.

Must include:

- adapted question;
- answer format instruction;
- no trace request;
- no hidden answer.

Should avoid:

- "think step by step";
- "show your work";
- verbose proof requests;
- anything that broadens the target distribution unnecessarily.

### Reflection Prompt

Input:

- original public question;
- model's first answer;
- compact failure signal.

Target:

- concise self-correction note;
- identify likely mistake class;
- no final answer unless unavoidable. Prefer reflection as diagnostic, not
  answer-writing.

Example shape:

```text
The previous answer was not accepted: wrong final answer.
Write a brief correction note that would help a retry avoid the mistake.
```

### Attempt 1 Prompt

Input:

- original public question;
- reflection note.

Target:

- answer only, same answer parser as attempt 0.

## Data And Visibility

Public artifacts:

- adapted problem text;
- first completion text;
- retry completion text;
- terminal status;
- non-sensitive distractor metadata;
- verifier status labels without answer details.

Hidden artifacts:

- answer;
- raw generator `Problem`;
- verifier report with answer-bearing details;
- source certification report if it can reveal answer.

Train-only artifacts:

- prompt token ids;
- completion token ids;
- old logprobs;
- reflection token span;
- retry token span.

Reports must not export train-only names or answer-bearing hidden values.

## Branch Balance

This regime is useless if every first attempt succeeds or every first attempt
fails. Implementation needs branch-control tools:

1. `scripted_policy` tests with forced branch coverage.
2. Optional sampled policy temperature for pilots.
3. Task difficulty filters to target first-attempt success rate bands.
4. Telemetry for:
   - first-attempt success rate;
   - retry success rate conditional on first failure;
   - reflection-help rate;
   - parser failure rate;
   - no-credit rate.

Initial desired band:

```text
attempt_0_success_rate: 20% - 70%
retry_success_given_failure: 10% - 60%
reflection_credit_rate: 5% - 50%
```

These are pilot bands, not final curriculum gates.

## Stage 5 Prompt/Distractor Families

### Linear Equation

Task examples:

- solve `ax + b = c`;
- solve `ax + b = cx + d`;
- solve with negative coefficients;
- solve with fractions/decimals where parser is ready.

Distractors:

- extra equation labelled "practice";
- unused measurement;
- irrelevant variable assignment;
- nearby number in context.

Verifier:

- substitute normalized answer into equation;
- exact rational comparison.

### Expression Evaluation

Task examples:

- evaluate linear/quadratic expression at given value;
- two-variable expression;
- signed values;
- decimals/fractions only after parser tests.

Distractors:

- extra variable not used;
- extra expression labelled as example;
- irrelevant context quantity.

Verifier:

- exact arithmetic or symbolic evaluation.

### Formula Rearrangement

Task examples:

- solve formula for target variable;
- substitute after rearrangement;
- simple literal equations.

Distractors:

- unrelated formula in same context;
- extra variable definition;
- unit phrase.

Verifier:

- symbolic equivalence where safe;
- otherwise curated exact forms only.

### Slope And Lines

Task examples:

- slope from two points;
- slope-intercept form;
- point-slope to slope-intercept.

Distractors:

- third point clearly labelled unused;
- irrelevant y-intercept from another line;
- extra coordinate pair in example.

Verifier:

- numeric slope equivalence;
- line equivalence via normalized `Ax + By + C = 0` when ready.

## YAML Sketch

This is illustrative, not final syntax:

```yaml
schema_version: 1

run:
  bundle:
    schema_version: 1
    name: stage5_example_reflect_retry
    run_id: stage5-example-reflect-retry-smoke-001
    selection:
      schema_version: 1
      name: stage5_example_reflect_retry_selection
      rollout:
        id: example_reflect_retry_v1
      loss:
        id: grpo_reflection_credit_v1
      telemetry:
        id: example_reflect_retry_health_v1
      source:
        kind: stage_bundle
        sample_stages: ["5.1", "5.2", "5.3"]
        eval_stages: ["5.4"]
        require_certification: true
        certification_policy: curriculum_certified
        use_z3: true
    counts:
      sample: 8
      eval: 4
    output_root: outputs/rl
    seed: 5505

prompt_adapter:
  id: stage5_example_prompt_v1
  distractor_policy: stage5_benign_distractors_v1
  max_distractors: 2
  max_public_chars: 900
  reject_answer_echo: true

rollout:
  first_attempt:
    max_new_tokens: 32
    answer_only: true
  reflection:
    max_new_tokens: 96
    visible_failure_signal: compact
  retry:
    max_new_tokens: 32
    answer_only: true

credit:
  reward_reflection_on_retry_success: 1.0
  reward_retry_answer_on_retry_success: 0.0
  reward_direct_success: 0.0
```

## Implementation Plan

### Phase 1: Schema And Registries

Add:

- `PromptAdapterRegistry`;
- `DistractorPolicyRegistry`;
- `AnswerParserRegistry` if not already sufficiently separable;
- registered `example_reflect_retry_v1` rollout graph;
- registered `stage5_example_prompt_v1`;
- registered `stage5_benign_distractors_v1`.

Acceptance:

- YAML can select the adapter/policy by id;
- YAML cannot include executable behavior;
- unknown ids fail loudly.

### Phase 2: Prompt Adapter

Implement Stage 5 prompt adaptation.

Acceptance:

- deterministic under seed;
- varied public shells;
- no answer echo;
- public prompt includes target task;
- distractor metadata logged.

Tests:

- multiple seeds produce different shells;
- hidden answer rejected if leaked;
- distractors do not alter expected answer.

### Phase 3: Reflect-Retry Rollout

Implement phase graph and branch predicates.

Acceptance:

- first success terminates before reflection;
- first failure triggers reflection;
- retry sees reflection;
- retry verifier controls final terminal state;
- train-only spans exist for reflection tokens.

Tests:

- scripted first success branch;
- scripted fail-then-success branch;
- scripted fail-then-fail branch;
- parser failure branch.

### Phase 4: Credit And Loss Plumbing

Add reflection credit route.

Acceptance:

- reflection tokens credited only on fail-then-success;
- no credit on direct first success in default config;
- no credit on fail-then-fail;
- old logprobs captured for reflection phase.

Tests:

- credit event span points to `reflect`;
- report does not export reflection token ids/logprobs;
- trainer consumes reflection credit batch.

### Phase 5: Stage 5 Verifier Gate

Select only Stage 5 generators/verifiers safe for RL.

Acceptance:

- every included problem can be independently verified;
- certification report accepted;
- generated adapted prompt still passes answer-echo scan;
- parser supports expected answer form.

Tests:

- at least 100 generated tasks across selected substages;
- zero public answer leaks;
- zero unverifiable included tasks;
- edge cases include 0, 1, negatives, fractions/decimals only where parser ready.

### Phase 6: Smoke Regime

Create:

```text
configs/rl/stage5_example_reflect_retry.yaml
tests/rl/test_stage5_example_reflect_retry.py
```

Acceptance:

- `pytest tests/rl/test_stage5_example_reflect_retry.py` passes;
- full `tests/rl` passes;
- scripted smoke writes rollout JSONL and report;
- MORPH load smoke can construct the regime without training;
- no GPU required.

### Phase 7: Pilot-Ready Gate

Before a real GPU run:

- branch rates measured with scripted and/or small sampled policy;
- at least one nonzero-gradient trainer test from reflection credit;
- checkpoint save/resume still works;
- W&B logs branch metrics;
- markdown report includes branch counts without hidden leakage.

## Metrics

Required telemetry:

- `rl/attempt0_success_rate`;
- `rl/attempt0_parse_fail_rate`;
- `rl/retry_success_given_failure_rate`;
- `rl/reflection_credit_rate`;
- `rl/no_credit_rate`;
- `rl/direct_success_count`;
- `rl/fail_then_success_count`;
- `rl/fail_then_fail_count`;
- `rl/public_answer_echo_reject_count`;
- `rl/distractor_family_counts/*`;
- `rl/parser_error_counts/*`;
- `rl/verifier_error_counts/*`.

## DSL Torture Cases For This Regime

Add adversarial tests for:

- answer included in distractor text;
- distractor creates ambiguous second valid answer;
- first success incorrectly enters reflection;
- first failure skips reflection;
- reflection receives hidden answer;
- retry prompt omits reflection;
- credit assigned to first attempt in default config;
- credit assigned on fail-then-fail;
- reflection span missing old logprobs;
- report exports train-only reflection token ids;
- YAML attempts to define custom parser/loss inline.

## Open Decisions

1. Should direct first-attempt success get any reward in this regime?
   Recommendation: no for the default reflection regime. Add a separate ablation
   if we want mixed direct-answer reward.

2. Should reflection text be terse or structured?
   Recommendation: terse natural language with light structure. Avoid forcing
   long traces.

3. Should attempt prompts ask for answer-only?
   Recommendation: yes. Keep final-answer parsing sharp.

4. Should retry see the first wrong answer?
   Recommendation: reflection sees it; retry sees the reflection, not
   necessarily the wrong answer. This keeps retry context cleaner.

5. Should distractors be introduced in pretraining too?
   Recommendation: eventually yes, but only after the RL regime proves the
   verifier/parser and branch metrics.

## Definition Of Done

This regime is implemented when:

1. `configs/rl/stage5_example_reflect_retry.yaml` exists and composes.
2. Scripted branch tests cover direct success, fail-then-success, and
   fail-then-fail.
3. Generated Stage 5 adapted prompts pass answer-leak scans.
4. Reflection credit events target only reflection token spans.
5. Reports and JSONL keep hidden/train-only artifacts out of public surfaces.
6. `tests/rl` passes.
7. A real MORPH CPU load smoke can run the regime with `max_steps=0`.
8. A small trainer test proves nonzero gradient from reflection credit.
9. W&B/report telemetry includes branch rates and credit rates.

GPU training is not required for implementation done. GPU pilot is the next
separate milestone.
