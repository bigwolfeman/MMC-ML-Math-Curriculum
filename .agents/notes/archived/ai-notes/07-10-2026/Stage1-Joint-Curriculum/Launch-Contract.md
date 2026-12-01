# MORPH d512 Stage 1 -> Full Curriculum Launch Contract

## Fresh launch

```bash
cd <repo>
PYTHONPATH=src ./.venv/bin/python src/train_olympiad.py --hydra
```

The source of truth is `configs/train/morph_seed_512_math_v2.yaml`. The Hydra
tree freezes the nested d512 architecture, AdEMAMix, Stage 1 mixture, exact
150M non-padding token budget, evaluation milestones, W&B identity, and the
complete Stage 2.1 through 70.6 schedule.

`src/train_olympiad.py` is the only training executable. Stage 1 is the first
special-case `StageSpec`: its data source is the named pretraining mixture and
its completion mode is `token_budget`; optimizer, checkpointing, W&B, resume,
evaluation, and stage advancement use the same production trainer as every
later stage. The former `src/train_stage1_curriculum.py` adapter was removed.

## Stage 1 contract

- 150,000,000 non-padding tokens.
- 35% balanced certified formal preview across all 885 reachable substages.
- 65% named NLP/semantic mixture.
- Full 49,169-token vocabulary from initialization.
- Intermediate locked evals every 25M tokens; full locked eval at 150M.
- Evaluation suites execute sequentially: IR oracle-prefix ladder, legacy
  formal-math free-run, GSM8K, ARC-Challenge, ARC-Easy.
- A milestone is sealed only after every suite and its W&B logging exit zero.
- Failed milestones leave a retryable exact checkpoint and block training.

## Post-Stage-1 contract

- Transition is 70% current formal, 30% formal review, 15% top-level auxiliary
  allocation as configured by the sampler's normalized hierarchy.
- Graduation evaluation is a certified, current-stage-only holdout generated
  by a separate shard manager and disjoint deterministic seed. It never consumes
  or races the async training sampler.
- The legacy runtime field remains named `aime_accuracy` for checkpoint/schema
  compatibility; the live logs and additional W&B metrics call it
  `holdout_exact_match`. It is not the AIME benchmark.
- Six consecutive perfect holdouts are required per configured post-Stage-1
  stage, evaluated every 100 optimizer steps.

## Resume

```bash
PYTHONPATH=src ./.venv/bin/python src/train_olympiad.py --hydra \
  +trainer.resume=/absolute/path/to/checkpoint.pt
```

Resume fails closed on seed, token-target, shard-size, permutation, or schedule
drift. Async prefetch is stopped at curriculum boundaries, rolled back to the
last GPU-consumed sampler state, then restarted on the new stage. A completed
final Stage 1 milestone can recover directly into Stage 2.1 without taking an
extra Stage 1 optimizer step.

## Evidence gates

- Full pytest: `1962 passed, 6 skipped, 2 xpassed` (exit 0).
- Reachable certification: `accepted=4585/4585 rejected=0` (exit 0).
- Pre-consolidation training-loop smoke: 200 steps, ~2.60-2.63 step/s after
  warmup, W&B `yy5t2cww`; AdEMAMix held 280 `m2`/`nu` states.
- Consolidated executable smoke: one real Stage 1 optimizer step, batch 4,
  fused MORPH active, AdEMAMix active, actual mixture data consumed, final
  checkpoint written, and clean shutdown. W&B was deliberately disabled.
- Exact Stage 1 -> 2.1 handoff: W&B `fdq1y2by`; checkpoint sampler/controller
  both at 2.1, 15% auxiliary weight.
- Fresh-process Stage 2.1 resume: W&B `ohjznsvo`; formal cursor 107 -> 162,
  sampler documents +64, optimizer step 3 -> 4.
- Fail-closed milestone recovery: failed W&B `6jvswhk5`, recovered W&B
  `a9ix81hc`, sealed-boundary W&B `o6xb4scx`.
- Certified isolated Stage 2.1 holdout: W&B `lhgrovsz`; training sampler
  documents increased exactly 64, not 66, while two holdout examples ran.

## Unverified edge

The final, unbounded 150M-token milestone evaluation has not been wall-clocked.
Its exact evaluator/checkpoint/W&B path was exercised with bounded data, but the
full locked GSM8K, ARC, IR-dev, and formal holdout suite may add material runtime
at the Stage 1 boundary.
