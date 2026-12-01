# Agent Note: dynamic token-budget batching

Status: proposed

Date: 2026-09-26. Owner: the maintainer. Author: Claude (agent A2). vlt thread
`trace-design`. Experiment:
[padding and tokens per step](../../../../docs/experiments/failures/2026-09-26-dynamic-batching-padding.md)
(filed under failures because two predictions missed; the design result
holds). Code: `src/olympiad_data/datasets/batching.py`.

Proposed, not implemented: the code is in and tested, but it is off by
default (`trainer.dynamic_batching.enabled: false`) and no GPU run has used
it. It moves to `implemented/` when the maintainer turns it on for a run.

## Problem

Training batches have a fixed record count B, padded to the longest record
in the batch. The real batching point is `CurriculumSampler.get_batch`; the
`collate_fn` in `train_olympiad.py` serves only the dummy-data path. A batch
costs `B * T_max`, so one long record sets the cost of the whole batch.
The maintainer's ruling (2026-09-26): Spec 02 tool records stay as short as possible,
some exceed 512 tokens, and they are not dropped; batching must adapt so the
rest of training keeps its throughput.

Measured on 26,976 real records (1,124 stages, SmolLM2 tokenizer, p50 178,
max 497) plus a 2% tail of 512-900 token records: a fixed B=64 batch is 69%
padding, and the worst batch holds 57,600 padded tokens, so memory has to be
sized for the tail.

## Proposal

Token-budget batching, per planning window (`WindowedTokenBudgetBatcher`):

1. The sampler draws `window_records` (4,096) records with its normal mixing
   (`CurriculumSampler.draw_records`, the draws `get_batch` always made).
2. Sort by length, cut greedily so that `B * round_up(T_max, length_quantum)
   <= max_tokens` (`TokenBudgetPlan.cut`).
3. If the last batch (the longest records) is under `min_fill` (0.5) of the
   budget, carry its records into the next window, once at most.
4. Give each batch `loss_scale = W_b / mean(W)`, where `W_b` is the batch's
   loss-normalizer mass (`TeacherForcingTrainer.loss_mass_fn`, the same
   `sum(weight * mask)` the loss divides by, computed on the CPU loader
   thread). The backward pass uses `loss * loss_scale`; logged and
   graduation losses stay unscaled.
5. Shuffle the batch order with the batcher's own RNG and emit one batch per
   step. A stage change discards the rest of the window and the carry.

Why step 4 is load-bearing. The step loss is a weighted token mean over the
batch. Sorting makes the batch's token count depend on length, so without a
correction the tokens of short records get 1.20x the mean gradient weight at
`length_quantum=1` and one length bucket more than 2x at 256. With the scale,
the window's summed update is the gradient of the window's global weighted
token mean: measured length bias at most 0.1% (fixed batching: 3.6%).

Wiring: `SamplerConfig.dynamic_batching`, `CurriculumSampler.next_training_batch`
(used by `AsyncCurriculumLoader` and the synchronous path), batcher state in
`sampler.state_dict()["batcher"]` so checkpoints and boundary rollbacks carry
the pending window. Config: `trainer.dynamic_batching` in
`configs/trainer/seed_bf16.yaml` (Hydra) or `training.dynamic_batching` in a
flat YAML. `length_quantum: 256` there matches the MORPH seed's own pad
multiple. wandb gets `batch/records_per_step`, `batch/real_tokens_per_step`,
`batch/padded_tokens_per_step`, `batch/padding_fraction` and `loss_scale`.

Measured (2% tail, budget 32,768, CPU simulation, not GPU time):

| Policy | padding | real per padded token | worst padded / step |
|---|---:|---:|---:|
| fixed B=64 | 69.2% | 0.308 | 57,600 |
| budget, window 4,096, q=1 | 4.9% | 0.951 | 32,768 |
| budget, q=32, B multiple of 8 (54 shapes) | 10.1% | 0.899 | 32,768 |
| fixed B=64 on MORPH (T to 256) | 74.2% | 0.258 | 65,536 |
| budget on MORPH (q=256) | 36.4% | 0.636 | 32,768 |

## Alternatives considered

- **Sequence packing with block-diagonal masks and position-id resets.**
  Lowest padding (0.4% with first-fit decreasing into 1,024-token rows).
  Rejected for now:
  - MORPH seed: its CSA (m=8) and HCA (m=256) compressors pool fixed token
    blocks; a block that spans two records lets one record read the other.
    Fixing it means record-aware blocks inside the MORPH attention code.
  - blueberry: SDPA with `is_causal` and a scalar RoPE offset; no per-token
    positions and no mask input. It would need both, and a dense block mask
    turns off the causal fast path.
  - SmolLM2 through transformers 4.57.6 does support packing with sdpa: when
    `position_ids` restart and no mask is passed, `masking_utils`
    (`find_packed_sequence_indices`) builds a block-causal mask. It is a
    dense mask, so attention costs `row^2` per row: 1,028 per real token,
    against 294 for bucketing. SmolLM2 is not wired into this trainer yet.
  - Packing also changes what `attention_mask.shape[0]` means, and the
    `samples` completion mode counts records with it.
  - The gain over bucketing is about 4.5 points of padding at q=1. On MORPH
    it would be about 36 points, so packing is the next lever for MORPH
    specifically, after the model supports it.
- **Length-bucketed batching without a window (global buckets).** Records of
  a bucket wait until the bucket fills, so short and long stages are emitted
  at different times, and a curriculum boundary drops a length-biased set.
  The window keeps every draw inside a bounded, shuffled unit.
- **Sorted window without the loss scale.** Simpler, and the first version
  built. Measured to bias the per-token objective by length (above), so
  rejected.
- **Normalize the loss by a constant instead of the window mean.** Equivalent
  within a window, but the constant would need to track the data (answer
  fraction, record length) across stages. The window mean does that
  automatically and keeps the average gradient scale of today.
- **Window sizes.** 512 and 1,024 leave 23% and 14% padding. 8,192 reaches
  2.6% but holds twice the records in each checkpoint and delays adaptive
  mixing weights by twice as long. 4,096 (4.9%) is the default.
- **Always emit the last underfull batch (`min_fill: 0`).** Same padding, but
  about one step per window runs on a few records. `loss_scale` makes its
  gradient small, but Adam normalizes step size, so I expect that step to
  move the weights by about the momentum size anyway (reasoning, not
  measured). The carry keeps the tokens per optimizer step even instead.

## Acceptance criteria

- Off by default, and off is byte-identical to before: `get_batch` output
  after the draw/collate refactor matches `HEAD` exactly (checked on 2
  stages x 50 batches x 33 records against the pre-change module), and the
  existing dataset, training, curriculum and run suites pass.
- Every emitted batch obeys `B * T_padded <= max_tokens`; a record longer
  than the budget raises, and startup rejects a budget below one `seq_len`
  record.
- Every drawn record is emitted exactly once (carried records one window
  later); the emitted records of a window equal a fixed `get_batch(window)`
  draw with the same seed, so the current/review/preview mix is unchanged.
- The backward loss is `sum(w * CE) / mean(W)`; the logged loss, the
  answer-token weights and the non-pad token counts are unchanged.
- Deterministic given the seed; the pending window survives
  `atomic_torch_save` / `load_training_checkpoint` and resumes the exact
  stream; a changed batching config or a fixed-batch runtime refuses a
  checkpoint with pending records.
- Before `implemented/`: a GPU A/B on the live model showing step time,
  peak memory and loss curve for fixed vs budget batching, with
  torch.compile recompiles counted.

Tests: `tests/datasets/test_batching.py`,
`tests/training/test_dynamic_batching_loss.py`,
`tests/training/test_dynamic_batching_config.py`. Each clause above was
checked by breaking the code (10 mutations, each caught by a test).

## Risks

- **torch.compile shapes.** B and T vary per step. At q=1 the 2%-tail stream
  produces 422 distinct `(B, T)` shapes; q=32 with `batch_size_multiple: 8`
  produces 54, and MORPH's q=256 produces 63. The MORPH wrapper compiles with
  `max-autotune`, where each new shape can cost minutes. Not measured on GPU.
- **Adam and variable step content.** `loss_scale` equalizes the per-token
  weight in the gradient, but Adam normalizes step size, so a batch with a
  small scale still gets a near-normal update (reasoning, not measured).
  The carry removes the worst case, the tiny last batch of each window. The
  spread that remains is small: loss scales in the CPU smoke run were
  0.72 to 1.09.
- **Boundary bias.** At one boundary per 1,200 steps, per-stage shares stay
  within 0.4% of the draw. With a boundary every window (a stress case) they
  drift up to 8%, from two effects, one of which is not explained. Very short
  stages or frequent rollbacks would see it.
- **Checkpoint size.** A checkpoint holds the pending window (up to 4,096
  records of token tensors, a few MB).
- **Mixing latency.** Adaptive sampler weights change the draw once per
  window (about 24 steps at the default budget), not per batch.
- **Cold resume is not bit-exact in the data path, with or without this.**
  A CPU trainer run resumed from step 15 matched the uninterrupted run while
  it drained the saved window (step 20 loss equal), then diverged at the next
  draw. Fixed batching diverges right after the resume (step 20 already
  differs), because the shard manager regenerates review shards on a cold
  resume. The batcher does not make this worse; it is not fixed here.
