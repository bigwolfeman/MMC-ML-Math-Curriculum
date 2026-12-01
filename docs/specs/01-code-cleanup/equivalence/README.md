# Equivalence baseline for Spec 01

Spec 01 §1.3 promises that the cleanup changes no generator, oracle, curriculum
config, dataset, tokenizer or RL behaviour. The pytest gate cannot prove that.
A test asserts a property; it does not compare output. These files are the
output, frozen before the first deletion.

Captured at `9f51b2b` on 2026-09-13, on the local machine, CPU only.

## Files

| File | What it freezes |
|---|---|
| `data-before.json` | Per stage: 16 problems from the raw generator, and 16 rows of token ids through the full production path. 1,208 stages. |
| `curriculum-before.json` | Per stage: every field of its `StageConfig`, and its lookback graph (order, previous, full review set, next). Plus three fixed-seed `_select_category` mixing sequences. |
| `probe-before-cpu-pinned.json` | The MORPH seed checkpoint: state-dict hash, and the logits of a fixed forward pass on CPU, pinned to one intra-op thread. |
| `probe-before-3070.json` | The same probe on the RTX 3070, on CUDA. |
| `probe-after-step2-*.json` | Step 2's after-runs: the migrated checkpoint pulled through each production loader, on CPU and on the 3070. |

### The CPU probe must pin its thread count

The first CPU baseline, `probe-before-cpu.json`, was captured without pinning
and has been deleted. It is not reproducible: measured on this machine, the
same weights and the same config give three different logits hashes at 1, 2 and
4 intra-op threads, because the reduction order changes and the results differ
in the last ULP. `model_probe.py` now calls `torch.set_num_threads(1)` before
every forward pass, and `probe-before-cpu-pinned.json` was re-captured at
`9f51b2b` in a worktree with that pinned probe. The GPU baseline was never
affected; `probe-before-3070.json` reproduced exactly at Step 0 and again at
Step 2.

## How to check a step

```bash
docs/specs/01-code-cleanup/contracts/equivalence.sh /tmp/claude-1000/eq-step0 "step 0"
```

Exit 0 means every digest matched. Exit 1 names the stages that moved. A step
that fails this is a defect in the step. Do not re-baseline to make it pass.

## The numbers

| Measure | Value |
|---|---|
| Stages swept | 1,208 (union of the generator registry and `ALL_STAGE_CONFIGS`) |
| Stages with a real digest, both layers | 1,116 |
| Stages with a config entry but no registered generator | 92 |
| Stages with a generator but no config entry | 14 |
| Stage configs hashed | 1,193 |
| Data sweep runtime | 14.8 s, single-threaded |
| Checkpoint | `morph_seed_d512_repair_rerun_v2/final_step_13811201.pt`, step 13,811,201, 177 tensors, 40,307,192 params |
| CPU logits sha256 (1 thread) | `e3ddcfcda21f9b7d1e3288cf07afc9c9c6c387b90bedea138e886f3154187660` |
| 3070 CUDA logits sha256 | `fac01c6821f007c65add82e3ec8fb743905015d85ef0be096868a267627a33aa` |
| State-dict sha256 | `e90efeb9cbb47cc529a69fb2c93c89e8f221c4f6b26e1572496b0ea9afbf7a71` |

The 92 stages with no generator and the 14 with no config are recorded, not
fixed. They are pre-existing and the harness freezes them so that a step which
*creates* one more is visible.

## Probing a real loader, not just the bundle

`--checkpoint <path> --via {trainer,rl_adapter}` runs the same fixed forward
pass with the weights arriving through a production loader instead of the
bundle. The bundle mode proves the model builds and runs the same; this mode
proves the loader the training script actually calls hands it the same weights.
Step 2 uses it on the migrated checkpoint.

## Why the model probe uses a bundle, not the checkpoint

The training checkpoint pickles the trainer's config class. After Step 2 renames
that class, the file stops loading until it is migrated, so it cannot serve as a
fixed reference across the whole sequence. `model_probe.py --make-bundle` strips
it to weights plus the recorded model config, which loads under
`weights_only=True` and has no dependency on repo classes at all. The weights in
the bundle are identical to the checkpoint's, and the bundle's state-dict hash is
recorded above, so the Step 2 migration can be checked against it.

The bundle lives at `ignored/equivalence/probe_bundle_13811201.pt`, outside git.

## What this does NOT prove

- **Nothing about training dynamics.** One forward pass on a fixed batch. No
  backward, no optimizer, no multi-step run.
- **Nothing across devices.** The MORPH model routes through Triton kernels on
  GPU and through the reference path on CPU, so a CPU hash and a GPU hash are
  expected to differ, and an sm_86 hash is not comparable to an sm_120 hash.
  Every comparison must be same-device, before against after.
- **Nothing about stages with no generator.** The 92 stages with no registered
  generator produce no problems to compare.
- **Only 16 draws per stage.** A change that alters generation only for rarer
  branches could slip through. Raise `--n` to widen the net; the sweep is 15
  seconds, so 64 draws is affordable if a step looks risky.
- **Not the certification oracles.** The manifest hashes what the generator
  emits, not what the certifier decides about it.
- **Not the RL rollout path.** `src/olympiad_data/rl/` is exercised by its tests
  only. Step 2 does probe its checkpoint loader (`--via rl_adapter`), which is
  the one function in that package the cleanup touches; the rollout graph,
  reward routes and gates are not probed.
- **Not the real training entry point.** `train_olympiad.py` is gated by import,
  `--help` and its tests, not by a training step.
