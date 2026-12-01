# RL Environment Production Hardening Spec

Date: 2026-07-05

Status: implementation-facing spec for the next RL goal loop.

Related docs:

- `SPEC.md`: broad RL curriculum schema.
- `OBJECT_MODEL.md`: rollout object model.
- `ROLLOUT_GRAPH.md`: graph semantics and credit assignment.
- `PYTHON_DSL.md`: Python declaration surface.
- `TELEMETRY_ADAPTATION.md`: telemetry and adaptation model.

## Purpose

Turn the committed RL environment from a smoke-trainable v0 into a production
RL harness suitable for short MORPH seed experiments without poisoning data,
leaking hidden artifacts, or pretending a training path is stronger than it is.

This spec covers the gap between:

- Current state: verifier-gated rollout graphs, train-only token spans,
  GRPO-style batches, a real one-step torch optimizer path, basic telemetry,
  and MORPH-compatible checkpoint-key awareness.
- Target state: replayable PPO/GRPO rollouts with old-policy logprobs,
  real MORPH seed load smoke, production Hydra/W&B config, checkpoint/resume,
  reference/KL management, scalable rollout execution, and adversarial DSL
  validation.

## Goal Loop Objective

Use this exact objective for the production hardening goal loop:

```text
Harden the Olympiad-AI RL environment from smoke-trainable v0 to a verified
MORPH-ready RL harness. Implement replay-safe old logprob capture, full MORPH
seed load smoke gates, production Hydra/W&B configs, checkpoint/resume,
old-policy/reference/KL semantics, verifier-backed reward shaping, multi-step
training, curriculum advancement, batched rollout execution, run reporting,
and a hostile DSL Torture Test. Do not call a phase complete unless its
acceptance gate has run and the exact command/result is recorded.
```

This objective is intentionally broad. The implementation should be split into
subagents by phase, but integration and final verification must be audited from
the main context before any "done" claim.

## Current Ground Truth

### Finished Enough To Treat As Foundation

- The graph/credit abstraction is real: declarative rollout shape in Python,
  executable behavior in registered Python gates/parsers/policies, and explicit
  credit events over token spans.
- The artifact visibility model is real: `PUBLIC`, `HIDDEN`, `SANITIZED`, and
  `TRAIN_ONLY` exist and are enforced in policy prompt rendering and rollout
  JSON output.
- The model boundary is generic enough for MORPH: no TitanMAC hardcode, support
  for `generator_state_dict`, `device: auto`, dtype selection, generation kwargs,
  registry-backed model construction, and compact-tokenizer construction.
- The one-step trainer is honest: it recomputes logits from real model forward
  passes, computes a clipped policy-gradient loss, backpropagates, and can move
  parameters in a smoke test.

### Strong / Nearly Finished

- Graph/credit abstraction: strong enough to keep as the organizing spine.
- Security/artifact model: strong enough to extend, but must be torture-tested.
- MORPH compatibility direction: correct abstraction boundary; no TitanMAC
  hardcode should be introduced.
- One-step trainer: real logits and gradients are proven in tiny-model smoke.

### Needs More Work Before Real Runs

- Old logprob capture at rollout time and replay from train-only records.
- Full MORPH strict-load smoke into the real model, then generate, then train.
- Hydra configs that are production run configs rather than only smoke configs.
- W&B path exercised through the final entrypoint, at least in offline mode.
- Multi-step loop with checkpointing, resume, eval gates, curriculum updates,
  and rollout regeneration cadence.
- GPU memory/perf behavior on the 5090 or remote target.

### Missing Entirely Or Not Yet Verified

- Checkpoint save/load for RL runs.
- Proper old-policy snapshot semantics.
- KL penalty/reference model management beyond basic reference logprobs.
- Reward shaping variants for partial proof, syntax quality, verifier distance,
  retries, and reflection usefulness.
- Distributed/batched rollout generation and async worker behavior.
- Real curriculum policy for RL progression.
- Full model integration test with MORPH seed, compact tokenizer, v3 vocab map,
  and real checkpoint.
- Human-readable dashboard/reporting beyond JSONL telemetry.

### Current Verified Gates

Last committed gate before this spec:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/generators tests/certification tests/rl
```

Result:

```text
618 passed, 4 warnings
```

Additional previously run RL smoke:

- `direct_answer_reward_v1` graph.
- `TorchPolicyRuntime`.
- In-memory phase prompt/completion token IDs.
- `RLTrainer.train_step`.
- `parameters_changed: true`.
- `grad_norm: 0.34297168254852295`.

### Explicitly Not Verified Yet

- Full MORPH seed checkpoint load into the full model.
- CUDA full-model RL optimizer step.
- W&B live/offline run creation through the final train entrypoint.
- Multi-step run with checkpoint/resume.
- Old-logprob replay over stale rollouts.
- Throughput/memory behavior.

## No-Theater Completion Rules

Use these labels consistently in status reports:

- `implemented`: code exists and is wired to the intended runtime path.
- `unit verified`: focused tests ran and passed.
- `smoke verified`: the real entrypoint/path ran once with a tiny workload.
- `production ready`: smoke verified plus checkpoint/resume, telemetry, config,
  and leak gates have run.

Never collapse these labels. For example, a monkeypatched W&B test is `unit
verified`, not "live W&B verified." A checkpoint shape inspection is not a
full MORPH load smoke.

## Design Principles

1. No hidden training data leaks.
   Hidden answers, tasks, verifier reports, certificates, and train-only logits
   must not enter policy prompts or public rollout JSON.

2. Rollouts are immutable evidence.
   A rollout produced under policy version `P` must retain enough train-only
   evidence to score that exact behavior later. Do not silently recompute
   "old" quantities under a mutated model.

3. Config names behavior; Python implements behavior.
   YAML may select a rollout/loss/telemetry/profile/model recipe. It must not
   embed executable code, imports, lambdas, callbacks, or shell commands.

4. The MORPH path is first-class but not hardcoded.
   MORPH should be selectable through registry/config/factory boundaries. The
   RL package should remain model-family agnostic.

5. Every "done" claim needs a gate.
   Each phase below has a concrete acceptance gate. If a gate is not run, the
   phase is not verified.

## Subagent Work Lanes

Use subagents for parallel research and bounded implementation, but keep final
integration in the main context. Recommended lanes:

1. Logprob/replay lane.
   Owns `schema.py`, `policy_runtime.py`, `rollout.py`, `trainer.py`, and
   old-logprob tests. Must prove train-only traces stay out of public JSON.

2. MORPH/config lane.
   Owns MORPH smoke configs, model adapter loading, tokenizer/checkpoint gates,
   and W&B offline plumbing. Must not claim full MORPH verified until strict
   load, generate, and train gates run.

3. Checkpoint/reference lane.
   Owns checkpointing, resume, policy fingerprints, old-policy snapshots,
   reference policy, and KL tests.

4. Loop/curriculum/reward lane.
   Owns multi-step training, rollout regeneration cadence, curriculum reducers,
   reward route implementations, and telemetry decisions.

5. Scale/reporting lane.
   Owns batching, async worker design if implemented, markdown reports, and
   throughput telemetry.

6. DSL torture lane.
   Owns adversarial tests and only the narrow production fixes required to make
   invalid DSL behavior fail loudly.

Subagents should report:

- files touched,
- exact test commands and results,
- unverified edges,
- any production code behavior they intentionally changed,
- anything they observed but did not own.

Main-context audit should rerun at least the touched focused tests plus
`PYTHONPATH=src .venv/bin/python -m pytest -q tests/rl` before committing.

## Verification Matrix

Each phase has a minimum gate and an honest status label.

| Phase | Minimum gate | Stronger gate |
|---|---|---|
| Old logprobs | focused old-logprob/trainer/runtime tests | mutate model after rollout and show replay uses stored old logprobs |
| MORPH load | registry/checkpoint/tokenizer shape tests | strict-load full MORPH, generate, then one optimizer step |
| Hydra/W&B | config composition + offline W&B monkeypatch | real offline W&B run directory from final entrypoint |
| Checkpoint/resume | manifest round trip + config drift refusal | interrupted run equals uninterrupted run under fixed seed |
| Reference/KL | frozen reference no-grad + KL tests | policy/ref metrics logged in a real train step |
| Reward shaping | every reward route fires and does not fire | route counts visible in telemetry/report |
| Multi-step loop | tiny two-outer-epoch run | checkpoint/resume through the loop |
| Curriculum | reducer/override tests | eval-gated advancement in smoke run |
| Batching/async | deterministic batched equals unbatched | crash-safe partial JSONL and throughput metric |
| Reporting | report generated with leak scan | report attached to smoke output dir |
| DSL torture | 60+ hostile cases pass | full `tests/rl` plus leak/randomized cases pass |

If a stronger gate has not run, status must say so directly.

## Implementation Phases

### Phase 1: Old Logprob Capture And Replay

Goal: make sampled rollouts replayable for PPO/GRPO without pretending current
policy logprobs are old-policy logprobs.

#### Objects

Add train-only logprob storage that is in-memory for training and serializable
only to protected training artifacts.

```python
@dataclass(frozen=True, slots=True)
class TokenLogprobTrace:
    policy_id: str
    phase_id: str
    prompt_token_ids: tuple[int, ...]
    completion_token_ids: tuple[int, ...]
    completion_logprobs: tuple[float, ...]
    model_fingerprint: str
    tokenizer_fingerprint: str
    generation_config_hash: str
```

Attach to `PhaseExecutionRecord` as `train_trace: TokenLogprobTrace | None`,
or equivalent train-only field. Keep `runner._phase_json()` from exporting it.

#### Runtime Changes

- `TorchPolicyRuntime.generate()` should optionally return completion token
  logprobs produced by the same policy snapshot that generated the tokens.
- Native `model.generate()` may not expose per-token logits. In that case,
  compute old logprobs immediately after generation with `torch.no_grad()` using
  the current model state before any optimizer step.
- The fallback greedy loop can capture logits directly as it samples.
- Scripted runtime should not fake logprobs. It should either omit them or only
  accept explicit logprobs in tests.

#### Trainer Changes

- `run_rl_optimizer_step()` should prefer record-carried old logprobs.
- If old logprobs are missing and no reference policy is supplied, raise.
- Keep the current reference-policy smoke path, but label it as smoke/reference,
  not PPO old-policy replay.

#### Acceptance Gates

- Unit: generated rollouts carry old logprobs matching completion token length.
- Unit: missing old logprobs raises when config requires PPO/GRPO replay.
- Unit: scripted runtime cannot silently fabricate old logprobs.
- Regression: public rollout JSON does not contain token IDs or logprobs.
- Smoke: build batch from two real torch rollouts, mutate model, train against
  stored old logprobs, verify nonzero ratio effect.

### Phase 2: Full MORPH Load Smoke

Goal: prove the RL adapter can load and execute the actual MORPH seed surface,
not just a tiny model with MORPH-like checkpoint keys.

#### Target Inputs

- Model registry: `ModelRegistry.create("morph_seed", ...)`.
- Checkpoint: local MORPH seed checkpoint with `generator_state_dict`.
- Tokenizer: augmented tokenizer plus `CompactTokenizer` using `data/vocab_map/v3`.
- Device: first CPU load smoke, then CUDA if available and memory allows.

#### Required Config Shape

```yaml
model:
  model_kind: torch_state_dict
  registry_name: morph_seed
  checkpoint_path: checkpoints/morph_seed_512_math/final_step_0.pt
  checkpoint_state_key: generator_state_dict
  strict: true
  dtype: bf16
  device: auto
  kwargs:
    vocab_size: 13281
    d_model: 512
    # exact MORPH seed structural kwargs go here
  tokenizer:
    base: bigcode/starcoder2-15b
    format_mode: structured
    vocab_map: data/vocab_map/v3
    masked: false
```

The exact `kwargs` must be derived from the live model config/checkpoint
contract, not guessed.

#### Acceptance Gates

- Import/registry gate: `morph_seed` registered.
- Checkpoint gate: checkpoint has `generator_state_dict`; tensor count logged.
- Load gate: `load_state_dict(strict=True)` succeeds.
- Tokenizer gate: tokenizer length equals model vocab size.
- Generate gate: one short prompt returns completion token IDs.
- Train gate: one tiny direct-answer rollout reaches trainer and performs a
  backward/optimizer step without OOM.

CPU load smoke is acceptable as the first gate. CUDA is a separate gate and must
report memory before/after.

### Phase 3: Production Hydra Config And W&B Run Surface

Goal: replace smoke-only config with a real reproducible RL run config.

#### Config Files

Add:

- `configs/rl/morph_seed_direct_answer_smoke.yaml`
- `configs/rl/morph_seed_reflect_retry_smoke.yaml`
- optionally `configs/rl/morph_seed_stage5_grpo_debug.yaml`

Each must include:

- Full model adapter config.
- Tokenizer config.
- Checkpoint path and checkpoint state key.
- Optimizer config.
- Loss config.
- Rollout selection and counts.
- Output root.
- W&B project/name/tags/mode.
- Train/checkpoint/resume policy.
- Random seeds.

#### W&B Requirements

- Log the full resolved Hydra config.
- Log adapter report.
- Log checkpoint fingerprint.
- Log tokenizer fingerprint and vocab map metadata.
- Log rollout counts, terminal status rates, credit route rates.
- Log train metrics: loss, grad norm, token count, reward stats, KL if enabled,
  memory stats if CUDA.

#### Acceptance Gates

- Hydra composition test for every new config.
- Offline W&B test with monkeypatched or actual offline run directory.
- Config contains no unresolved `${...}` after resolution.
- Config can reconstruct all key objects without ad hoc CLI args.

### Phase 4: Checkpoint And Resume

Goal: allow RL runs to be stopped and resumed without losing policy, optimizer,
rollout cursor, curriculum state, or telemetry continuity.

#### Checkpoint Contents

```python
@dataclass(frozen=True, slots=True)
class RLCheckpointManifest:
    schema_version: int
    run_id: str
    step: int
    model_state_path: str
    optimizer_state_path: str
    scheduler_state_path: str | None
    curriculum_state_path: str | None
    rollout_cursor_path: str | None
    rng_state_path: str
    config_hash: str
    parent_checkpoint: str | None
```

#### Save Policy

- Save on fixed interval.
- Save on graceful shutdown.
- Save best eval if eval gate exists.
- Never overwrite without atomic temp-write + rename.

#### Resume Policy

- Refuse resume if config hash mismatches unless `allow_config_drift` is true
  and logged.
- Restore RNG state.
- Restore optimizer and scheduler.
- Restore curriculum/controller state.
- Continue step numbers monotonically.

#### Acceptance Gates

- Unit: checkpoint manifest round trips.
- Unit: interrupted two-step run equals uninterrupted two-step run on tiny model
  under fixed seed.
- Unit: config mismatch refuses resume.
- Smoke: resume from checkpoint and continue producing telemetry under same
  run id.

### Phase 5: Old-Policy Snapshot And KL/Reference Management

Goal: make policy/reference semantics explicit enough for PPO/GRPO variants.

#### Policy Roles

- `trainable`: current updating policy.
- `old_policy`: frozen rollout producer for PPO epoch replay.
- `reference`: frozen anchor for KL or style regularization.
- `judge_or_helper`: optional future role, never trainable by default.

#### Required Semantics

- A rollout stores `old_policy_fingerprint`.
- Training against a rollout verifies the stored old logprobs match the expected
  old policy fingerprint.
- Reference model can be:
  - omitted,
  - deep copy of initial policy,
  - separately loaded checkpoint,
  - periodic snapshot.
- KL term is optional and explicit.

#### Loss Config Sketch

```yaml
loss:
  name: grpo_reflection_credit_v1
  clip_epsilon: 0.2
  min_group_size: 2
  old_logprobs: required
  kl:
    enabled: true
    coefficient: 0.01
    reference_policy: initial_snapshot
```

#### Acceptance Gates

- Unit: stale rollout with mismatched fingerprint raises.
- Unit: KL term is zero for identical models and positive after perturbation.
- Unit: reference model receives no gradients.
- Smoke: one update logs policy loss, KL loss, total loss separately.

### Phase 6: Reward Shaping Variants

Goal: support richer verifier-backed rewards without weakening correctness.

#### Candidate Reward Families

- Final answer exactness.
- Retry improvement: second answer correct after first rejected.
- Reflection usefulness: reward reflection tokens only when they precede a
  corrected answer.
- Syntax quality: parseable answer/trace format, not semantic correctness.
- Verifier-distance: bounded numerical closeness only where mathematically
  appropriate.
- Proof partial credit: certified lemma/checkpoint completion, not free-form
  prose vibes.
- Failure-summary use: reward actions that address sanitized verifier feedback.

#### Hard Rule

Reward shaping must come from deterministic parsers/verifiers or explicitly
bounded oracles. No LLM-judge reward is allowed in this phase.

#### Acceptance Gates

- Every reward route has a unit test where it fires and a unit test where it
  does not fire.
- Route values are finite and bounded.
- Reward routes cannot read hidden answers from policy-visible artifacts.
- Reward shaping variants produce distinguishable telemetry route counts.

### Phase 7: Multi-Step Training Loop

Goal: graduate from one optimizer step to a controlled RL loop.

#### Loop Skeleton

```text
for outer_epoch:
  sample rollouts with frozen old_policy
  score/certify rollouts
  capture old logprobs
  for ppo_epoch:
    build train batches
    train current policy
    log metrics
  run eval rollouts
  update curriculum controller
  checkpoint
```

#### Regeneration Cadence

- Direct mode: regenerate rollouts every optimizer step.
- PPO mode: regenerate every outer epoch, train multiple inner epochs on the
  same rollout set.
- Debug mode: fixed rollout replay for deterministic tests only.

#### Acceptance Gates

- Tiny deterministic two-outer-epoch run completes.
- Eval rollouts never update weights.
- Curriculum state updates only from eval metrics unless configured otherwise.
- Rollout regeneration cadence is visible in telemetry.

### Phase 8: Curriculum Policy For RL Progression

Goal: make stage/substage progression explicit and separate from pretraining
graduation.

#### Inputs

- Eval success rate.
- Credit route health.
- Parser failure rate.
- Verifier failure breakdown.
- KL drift.
- Gradient norm stability.
- Rollout diversity stats.
- Manual freeze/advance overrides.

#### Actions

- Stay.
- Advance to next bundle.
- Widen stage mix.
- Increase rollout complexity.
- Reduce retry budget.
- Freeze for review.
- Roll back to safer config.

#### Acceptance Gates

- EMA reducer tests for success/failure thresholds.
- Manual override tests.
- No advancement from sample-only metrics unless explicitly configured.
- Curriculum decision appears in JSONL telemetry and W&B.

### Phase 9: Batched And Async Rollout Execution

Goal: scale rollout generation without breaking deterministic provenance.

#### Batch Path

- Batch prompts by policy/runtime/generation config.
- Preserve per-task provenance.
- Preserve per-phase token spans after batched decode.
- Keep per-sample errors isolated.

#### Async Path

- Worker pool for rollout generation.
- Central verifier/certifier boundary.
- Bounded queue sizes.
- Deterministic seed assignment.
- Crash-safe partial artifact writes.

#### Acceptance Gates

- Batched generation equals unbatched generation for deterministic tiny model.
- Worker crash marks only affected rollout as error.
- Output JSONL remains valid if interrupted mid-run.
- Throughput benchmark logs tokens/sec and rollouts/sec.

### Phase 10: Human-Readable Run Dashboard

Goal: make RL runs inspectable without manually grepping JSONL.

#### Minimal Report

Generate `report.md` per run containing:

- Config summary.
- Model/checkpoint/tokenizer fingerprints.
- Rollout terminal status table.
- Credit route counts.
- Parser/verifier failures.
- Reward distribution.
- Train metrics table.
- Eval metrics table.
- Curriculum actions.
- Artifact paths.

#### Optional Local Viewer

A later HTML/terminal viewer can read JSONL telemetry, but the first target is
a markdown report committed to the output directory.

#### Acceptance Gates

- Report generated after a smoke run.
- Report has no hidden answers or train-only token IDs/logprobs.
- Report links to rollout/events/checkpoint files.

### Phase 11: DSL Torture Test

Goal: make the RL DSL hostile-testable before it becomes the substrate for
long runs. This phase is not optional cleanup. It is the gate that proves the
graph, compiler, artifact model, runtime boundary, training records, and YAML
selection surface fail loudly under adversarial inputs.

The full detailed torture surface is listed at the end of this file. Keep the
phase at the end of the implementation arc because it should test the final
shape of the RL stack, including old logprobs, checkpoint/reference semantics,
reports, and run-config loading.

#### Required Coverage

- Graph shape invariants.
- Artifact visibility and hidden-value leakage.
- Parser/gate schema violations.
- Credit assignment validity.
- Token trace and old-logprob validity.
- YAML/run-config executable-behavior rejection.
- Runtime/model/trainer failure modes.

#### Acceptance Gates

- At least 60 table-driven adversarial cases.
- At least 10 randomized hidden-answer leak cases.
- Every case asserts a real rejection, status, or leak contract.
- No case asserts only type, truthiness, or "does not crash."
- Focused gate:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/rl/test_dsl_torture.py
```

- Full RL regression gate:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/rl
```

## Implementation Order

Recommended order:

1. Old logprob capture and protected train traces.
2. Full MORPH load smoke.
3. Production Hydra configs plus W&B offline gate.
4. Checkpoint/resume.
5. Old-policy snapshot and KL/reference management.
6. Multi-step loop.
7. Reward shaping variants.
8. Curriculum policy.
9. Batched/async rollout execution.
10. Dashboard/reporting.
11. DSL torture test.

Reasoning:

- Old logprobs and MORPH smoke are basic correctness gates.
- Checkpoint/resume must arrive before any long RL run.
- KL/reference and multi-step loop should land before reward-shaping complexity.
- Scaling and dashboards are valuable but should not precede semantic safety.

## Production-Ready Exit Criteria

The RL environment is production-ready for short MORPH seed experiments only
when all of these are true:

1. Full RL test gate passes:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/rl
```

2. Full generator/certification/RL regression gate passes:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/generators tests/certification tests/rl
```

3. MORPH strict-load smoke has run against the real local checkpoint and v3
   compact tokenizer.

4. One tiny MORPH RL train step has run through the final train entrypoint.

5. Offline W&B run creation has been exercised through the final train
   entrypoint and logs the resolved config.

6. Checkpoint/resume has been exercised in a deterministic tiny run.

7. Public JSON/report outputs have passed leak scans for hidden answers,
   train-only token IDs, and train-only logprobs.

8. DSL Torture Test has passed and is included in the full RL gate.

9. The final report names any unverified edges, especially CUDA memory,
   throughput, async rollout scaling, and live W&B behavior if those were not
   run.

## Explicit Non-Goals For This Hardening Pass

- No LLM-judge rewards.
- No executable YAML behavior.
- No production distributed rollout service unless the synchronous/batched path
  is already stable.
- No silent fallbacks from failed model/checkpoint/tokenizer loads.
- No fake MORPH tests using only tiny model adapters when the claim is about
  the real MORPH seed path.
- No generic "all green" status without the command and count.

## Files Likely To Change

Core:

- `src/olympiad_data/rl/rollout.py`
- `src/olympiad_data/rl/policy_runtime.py`
- `src/olympiad_data/rl/schema.py`
- `src/olympiad_data/rl/trainer.py`
- `src/olympiad_data/rl/loss.py`
- `src/olympiad_data/rl/model_adapter.py`
- `src/olympiad_data/rl/train_entrypoint.py`
- `src/olympiad_data/rl/runner.py`
- `src/olympiad_data/rl/telemetry.py`
- `src/olympiad_data/rl/curriculum.py`

New likely modules:

- `src/olympiad_data/rl/checkpointing.py`
- `src/olympiad_data/rl/reference_policy.py`
- `src/olympiad_data/rl/reports.py`
- `src/olympiad_data/rl/batching.py`
- `src/olympiad_data/rl/workers.py`

Configs:

- `configs/rl/morph_seed_direct_answer_smoke.yaml`
- `configs/rl/morph_seed_reflect_retry_smoke.yaml`
- `configs/rl/morph_seed_stage5_grpo_debug.yaml`

Tests:

- `tests/rl/test_old_logprobs.py`
- `tests/rl/test_morph_adapter_smoke.py`
- `tests/rl/test_checkpointing.py`
- `tests/rl/test_reference_policy.py`
- `tests/rl/test_multistep_training.py`
- `tests/rl/test_reward_routes.py`
- `tests/rl/test_batched_rollouts.py`
- `tests/rl/test_reports.py`
- `tests/rl/test_dsl_torture.py`

## DSL Torture Test Phase

Goal: adversarially test the RL DSL, compiler, selection layer, rollout
executor, and security boundary. This phase should happen after the production
features above are implemented, then become a permanent CI-style gate.

The test should be hostile by design. It should try to make the DSL lie,
leak, silently accept malformed behavior, or generate ambiguous credit.

### Torture Surface

#### Graph Shape Attacks

Cases:

- Duplicate phase IDs.
- Duplicate policy IDs.
- Missing start phase.
- Start phase points to verifier/terminal unexpectedly.
- Phase references unknown next phase.
- Cyclic graph without termination.
- Branch references missing status.
- Terminal phase has outgoing next.
- Unreachable phase.
- Empty graph.
- Graph with no credit routes.
- Graph with credit route pointing to nonexistent phase.
- Multiple credit routes targeting overlapping spans.

Expected:

- Compiler rejects invalid graphs with precise errors.
- Valid but unreachable phases are either rejected or explicitly warned by
  policy, not silently ignored.
- No graph can execute past a phase-limit guard.

#### Artifact And Visibility Attacks

Cases:

- Policy input references `source.answer`.
- Policy input references hidden verifier report.
- Policy input references train-only token span/logprobs.
- Sanitized failure summary accidentally includes hidden answer.
- Public artifact contains the hidden answer string.
- Hidden artifact is included in `exported_artifacts`.
- `to_jsonable()` serializes train-only dataclass fields.
- Error message contains hidden answer.

Expected:

- Compile-time rejection when statically knowable.
- Runtime rejection when dynamically discovered.
- JSON output has no hidden or train-only values.
- Error messages are sanitized.

#### Parser/Gate Attacks

Cases:

- Parser returns artifact not declared in output schema.
- Parser omits required artifact.
- Parser returns wrong artifact type.
- Parser returns hidden-looking content as public answer.
- Gate raises exception.
- Gate returns non-finite reward detail.
- Gate status is unknown string.
- Gate report has conflicting statuses.

Expected:

- Parser output is schema-validated.
- Gate exceptions become verifier error status, not swallowed success.
- Unknown statuses are rejected.
- Details are JSON-safe and bounded.

#### Credit Assignment Attacks

Cases:

- Credit span length zero.
- Negative token span start.
- Token span end before start.
- Credit route policy/phase mismatches span policy/phase.
- Credit event has NaN/inf value.
- Credit targets verifier phase.
- Credit targets terminal phase.
- Credit targets reflection tokens when reflection did not execute.
- Credit route fires on failed terminal status when spec says success only.

Expected:

- Batch builder rejects invalid spans/rewards.
- Credit events are only created for executed phases with valid spans.
- Terminal-status predicates are honored exactly.

#### Token Trace Attacks

Cases:

- Completion token IDs length does not match token span.
- Old logprob count does not match completion token count.
- Prompt token IDs missing when BOS is not configured.
- Token ID exceeds model vocab.
- Old logprobs are finite but attached to wrong policy fingerprint.
- Train trace exists in public JSON.

Expected:

- Trainer rejects length mismatches.
- Trainer rejects impossible vocab IDs.
- Fingerprint mismatch rejects replay.
- Runner JSON excludes train traces.

#### YAML Selection Attacks

Cases:

- YAML includes `python`, `import`, `module`, `callback`, `shell`, or `command`.
- YAML includes inline gate definitions.
- YAML includes unregistered rollout/loss/telemetry refs.
- YAML has both `bundle` and `bundle_ref`.
- YAML has neither `bundle` nor `bundle_ref`.
- YAML includes unknown top-level keys.
- YAML has invalid stage IDs.
- YAML tries `difficulty` other than default policy.

Expected:

- Selection/run loaders reject executable behavior keys.
- Unknown refs fail before execution.
- Invalid shape has precise error messages.

#### Runtime/Training Attacks

Cases:

- Runtime returns empty text and no tokens.
- Runtime returns more tokens than `max_tokens`.
- Runtime returns token IDs but decoder text disagrees with parser needs.
- Model forward returns no logits.
- Model logits shape wrong rank.
- Model logits sequence length mismatch.
- Optimizer step produces no gradients.
- Loss is NaN/inf.
- Reference model receives gradients.

Expected:

- Runtime/executor/trainer fail loudly.
- No fake success fallbacks.
- Tests assert parameter movement only where gradients should exist.

### Torture Test Harness Design

Add:

```python
class MaliciousRuntime:
    """Configurable runtime for adversarial PolicyOutput cases."""

class MaliciousParser:
    """Parser variants for bad schema/output behavior."""

class MaliciousGate:
    """Gate variants for bad status/error/detail behavior."""
```

Use table-driven tests:

```python
@pytest.mark.parametrize("case", TORTURE_CASES)
def test_rl_dsl_torture(case):
    result = run_case(case)
    assert result.matches_expected_failure()
```

Every case must specify:

- `name`
- `threat`
- `setup`
- `expected_exception` or `expected_status`
- `must_not_contain` strings for hidden-value leak tests

### Torture Acceptance Gate

The phase is complete only when:

- `tests/rl/test_dsl_torture.py` exists.
- It has at least 60 adversarial cases.
- It covers every category above.
- It includes at least 10 leak tests with randomized hidden answers.
- It runs under:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/rl/test_dsl_torture.py
```

- It is included in the full RL gate:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/rl
```

No torture case may assert only type/truthiness. Every case must assert the
actual rejection/status/leak contract.
