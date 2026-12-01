# Fresh Seed Pre-Launch Blockers: Growth Geometry and Curriculum Certification

Status: decision audit; no fresh seed should launch until the selected growth
family passes executable transplant gates and the active curriculum passes
fail-closed certification.

## 1. Current growth compatibility

The current targets are not one exact scale family.

| Field | Current seed | MORPH base | MORPH cloud | Exact common clone? |
|---|---:|---:|---:|---|
| d_model | 512 | 768 | 2048 | No: 1.5x versus 4x |
| topology | 4:0:4 | 3:6:3 | 4:8:4 | No: base deletes trained layers |
| heads | 4 | 12 | 16 | No: CCA head dim changes 64 to 32 in base |
| d_ff | 1376 | 2048 | 5504 | Cloud 4x; base is not an integer clone |
| channels | 256/160/96 | 384/256/128 | 1024/640/384 | Base proportions differ |
| CSA/HCA/window | 8/256/256 | 4/128/128 | 8/256/256 | Base forward differs |
| value embeddings | 3 | 0 | 0 | Trained seed tables have no target slots |

The original growth specification explicitly targeted cloud and already stated
that `base.yaml` was unusable because its attention head dimension differs. It
did not establish seed-to-base growth. Subsequent disabling of value embeddings
in MORPH base/cloud also drifted the live targets away from the current seed.

Current verdict:

- d512 seed -> unchanged base: impossible as an exact function-preserving clone.
- current n_ve=3 d512 seed -> unchanged cloud: strict transplant fails because
  value-embedding tables have no target slots.
- n_ve=0 d512 seed -> cloud geometry: close to the intended exact path, subject
  to rerunning the real transplant gates against the live config.
- one seed -> both unchanged base and cloud: impossible.

## 2. Selected common family

The maintainer accepted this family on 2026-07-10, subject to a real d1024
batch-4/sequence-4096 VRAM probe before implementation.

VRAM probe result: the requested path passed. The 283,961,978-parameter d1024
model completed forced-depth-8 inference and checkpointed training
forward/backward at batch 4, sequence 4096. Inference peaked at 5.174 GiB
allocated / 6.936 GiB reserved. Training forward + fused CE + backward peaked at
23.374 GiB allocated / 24.131 GiB reserved against 27.445 GiB free at process
start. This is viable but not comfortable. Optimizer state/step, compile/static
graphs, sustained training, and post-carve MORTAR remain separate gates.

Sustained training result: a 150-step Hydra/W&B smoke using the actual OWT loader,
TST bag size 6, compiled MLPs, ternary/int6 QAT, and fused dynamic-qmap
AdEMAMix-b1zero completed and saved a checkpoint. Excluding steps 0-29, steps
30-149 averaged 1.1683 s/step = 0.8559 step/s. Median was 1.16 s, p90 1.42 s,
and p95 1.46 s across mean sampled recurrence depth 5.808. Effective TST input
throughput was 84,140 tokens/s (`4 * 4096 * 6 / mean_step_time`). Peak W&B memory
was 24,399.8 MiB allocated / 25,440 MiB reserved.

The final optimizer checkpoint proves AdEMAMix executed 150 updates: both
parameter groups record `step=150`, betas `(0, 0.999, 0.999)`, alpha 8 with cap
3.5, `t_alpha=8000`, and `t_beta3=100000`; all 484 optimizer state entries are
nonempty. The 249 fused 8-bit states contain `m2_dcode/nu_dcode` plus dynamic-map
scales, and 235 small/no-decay states contain fp32 `m2/nu`.

Evidence:

- Hydra config: MORPH `morph/configs/base1024_growth_smoke.yaml`
- W&B: `<entity>/morph/qk8ky134`
- log: MORPH `ignore/base1024_growth_smoke/train.log`
- checkpoint: MORPH `checkpoints/morph/base1024-growth-b4s4096-150step-smoke/step_150.pt`

This clears sustained dense pre-carve training at B4/S4096. It does not yet clear
the later carve/routing transition or static CUDA graphs.

Make base a real intermediate rung rather than a differently proportioned model:

| Field | Seed | Base | Cloud |
|---|---:|---:|---:|
| d_model | 512 | 1024 | 2048 |
| d_ff | 1408 | 2816 | 5632 |
| heads | 4 | 8 | 16 |
| n_kv_heads | 4 | 4 | 4 |
| retention heads | 4 | 8 | 16 |
| channels | 256/160/96 | 512/320/192 | 1024/640/384 |
| topology | 4:0:4 | 4:6:4 | 4:8:4 |
| n_ve | 0 | 0 | 0 |
| bigram | 0, inserted silent | 49152 | 49152 |
| vocab | 49169 | 49169 | 49169 |

Use the cloud attention geometry at every rung: compression 2, CSA ratio 8,
HCA ratio 256, top-k 256, and window 256. Pin a common CoPE/context contract
rather than inheriting base's 4096 versus cloud's 8192 taper behavior.

The 1408/2816/5632 MLP family is 128-aligned at every rung. It changes cloud
d_ff from 5504 to 5632 (+2.3%) but avoids a base rung that cannot enter the
production MORTAR 128x128 lifecycle.

Required executable gates before seed training:

1. Build all three resolved Hydra configs and compare every structural field.
2. Add a compatibility validator that fails before checkpoint loading on any
   non-integral or forward-semantic mismatch.
3. Transplant random initialized seed -> base and seed -> cloud under ternary
   backbone and int6 embedding QAT.
4. Require complete state-dict rule coverage: no ignored trained parameter.
5. Require seen-token logit fidelity, greedy parity, compact/full KL where
   applicable, and finite forward/backward after insertion.
6. Prove inserted core blocks receive nonzero gradient.
7. Measure one real bf16 training step and peak VRAM for the d1024 base on the
   5090. Structural compatibility does not prove local practicality.

## 3. What the curriculum certification findings mean

"Admit" meant that generated samples passed the current production
`olympiad_certified` policy. "Quarantine" meant the generator exists but its
samples failed that policy. It must be repaired before the full run, not omitted
indefinitely. "Skip 25-28" meant those parent-stage numbers are intentionally
absent from the current curriculum; they are a numbering gap, not four failing
generators. The final schedule should encode them as reserved IDs so operators do
not mistake the gap for accidental omission.

Current production danger: `ShardConfig.require_certification` defaults to false
and `train_olympiad.py` does not override it. Therefore generator tests can pass
while the actual trainer silently consumes uncertified traces.

## 4. Exact certification failures

### 10.11: incomplete geometry theorem support

- 5/7 problem types accepted.
- `inverse_sin_exact` and `inverse_cos_exact` emit theorem key
  `inverse_unit_circle`.
- The geometry verifier does not support that key.

Repair: define the theorem and its preconditions/answer semantics in the geometry
verification path, then add positive and deliberately invalid negative tests.
Do not merely add the string to an allowlist.

### 10.12 and 10.13: alternate trace language

- 10.12: 0/11 accepted.
- 10.13: 0/12 accepted.
- Their steps are bare dollar-wrapped equations such as `$t=2pi$`.
- The geometry contract requires explicit `given:`, `goal:`, and `use:` state.

Repair: rewrite generator traces into the canonical geometry DSL, retaining the
symbolic computations as compute/check steps. Do not weaken the verifier; two
trace distributions are exactly what the new Stage 1 is intended to prevent.

### 20.7: missing proof-leaf oracle

- Direct seeded sweep: 0/200 accepted.
- Trace shape is valid, but the policy requires C2 proof-leaf certification and
  the Ramsey trace creates no verifier obligation.

Repair: add a real bounded Ramsey oracle/certificate for the emitted family and
negative fixtures. Do not lower the required certification level to make it pass.

### 63-70: entire expansion uses noncanonical traces

- Targeted generator tests: 32 passed, 0 failed.
- Registry generation succeeds.
- Certification accepts 0/212 problem types.
- The shared cause is bare `$...$` steps with no strategy DSL prefixes, missing
  `given:`, `goal:`, strategy/recognition payload, and `check:`.

Repair:

1. Convert every generator to canonical typed steps.
2. Add appropriate domain-oracle obligations where C2 is required.
3. Add certification tests per problem type, including negative/corrupted traces.
4. Run multi-seed certification sweeps, not one happy-path sample.

This is substantial mechanical work but not evidence that the underlying math
generators are wrong. It is evidence that their representation contract is not
the one the certified production trainer is supposed to teach.

## 5. Definition of start-to-finish ready

The fresh seed launch is admitted only when:

- the chosen seed/base/cloud family passes both real transplant paths;
- the complete active schedule is represented in one composed run config;
- every active generator problem type passes certification across a deterministic
  multi-seed sweep;
- certification is required on the real shard path and an injected invalid sample
  makes the training smoke fail;
- stages 25-28 are explicitly documented as reserved, not silently missing;
- runtime vocabulary/data manifests cover every active stage and Stage 1 source;
- the Stage 1 150M-token mixture, checkpoint/resume, W&B resolved config, and
  free-running eval lanes pass their end-to-end smoke.

Until then, the correct status is pre-launch repair, not a partially ready
curriculum.
