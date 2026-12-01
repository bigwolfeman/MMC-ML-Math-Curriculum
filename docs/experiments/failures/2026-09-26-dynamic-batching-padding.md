# Planned experiment: padding and tokens per step, fixed batch vs token-budget batching

Status: failure

Date written: 2026-09-26, before any length was collected. Predictions below
are not edited after the run starts. A change of method is a dated amendment to
Method.

Agent Note: [dynamic token-budget batching](../../../.agents/notes/proposed/architecture/2026-09-26-dynamic-token-budget-batching.md).
Artifacts: [results/2026-09-26-dynamic-batching-padding/](../results/2026-09-26-dynamic-batching-padding/).

## Question

On the real curriculum length distribution under the SmolLM2 tokenizer, plus a
tail of tool records between 512 and 900 tokens, how much of each fixed-size
batch is padding, and how much of it does a token-budget batcher (sort inside a
window, split by `B x T_padded <= budget`) or sequence packing recover?

## Hypothesis

Batch cost is `B x T_max`, so one long record sets the cost of the whole batch.
The curriculum length distribution is wide (short arithmetic next to long proof
records), so a fixed batch is mostly padding, and a tail above 512 tokens makes
it worse because almost every batch of 64 then contains one tail record.
Sorting inside a window of a few thousand records removes nearly all of it.
Packing removes the rest, but the remainder is small.

## Predictions

| # | Prediction | Pass | Falsified if |
|---|---|---|---|
| P1 | Fixed B=64, pooled lengths, no tail: padding fraction of the padded tensor | >= 40% | < 40% |
| P2 | Fixed B=64 with a 2% tail in [512, 900]: padding fraction | >= 60% | < 60% |
| P3 | Token-budget batching, window 4,096 records, length quantum 1, 2% tail: padding fraction | <= 5% | > 5% |
| P4 | Sequence packing (first-fit decreasing, row 1,024), 2% tail: padding fraction | <= 2% | > 2% |
| P5 | Real (non-pad) tokens per step at an equal padded-token budget per step, token-budget vs fixed, 2% tail | >= 2.0x | < 2.0x |
| P6 | With the MORPH pad multiple (T rounded up to 256), token-budget padding, 2% tail | <= 30% | > 30% |
| P7 | Per-record category and stage frequencies emitted by the batcher match the sampler draw: category fractions within 0.5 percentage points over 200k records, and the Spearman correlation between stage mean length and (emitted share / drawn share) is below 0.1 in absolute value | both hold | either fails |

## Method

- Lengths: every stage in `GeneratorRegistry.list_stages()`, 24 seeds per
  stage, difficulty 1.0, through the training path (generator, WordSpinner,
  ProblemFormatter), tokenized by the SmolLM2-135M tokenizer augmented with the
  formatter special tokens and the Spec 02 tool tokens, plus 1 for EOS. The
  same path as `scripts/trace_design/sample_stage.py`. Single process,
  `OMP_NUM_THREADS=1`, CPU only, under the trace-design machine lock.
- Pooled distribution: a record is drawn by choosing a stage uniformly, then
  one of its measured lengths uniformly. Tail: with probability p in
  {0, 0.02, 0.05}, the length is replaced by a uniform integer in [512, 900].
- Policies: fixed B=64 padded to batch max; token-budget batcher from
  `olympiad_data.datasets.batching` with budget 64 x 512 = 32,768 padded
  tokens, windows {512, 1,024, 4,096} records, length quantum {1, 64, 256};
  packing by first-fit decreasing into rows of 1,024 inside the same windows.
- Metrics per policy over 200k records: padding fraction, real tokens per step,
  padded tokens per step, steps, distinct `(B, T)` shapes, and the coefficient
  of variation of the per-step real-token count (the loss normalizer).
- P7 uses the planner end to end on a synthetic stream with 40 stages whose
  mean lengths differ by 10x.
- CPU only. No GPU step time is measured, so no GPU speedup is claimed.

### Method amendments (2026-09-26, during the run)

- The planner grew two features after the first simulation pass, and the
  final numbers come from the batcher as shipped: (a) the last batch of a
  window is carried into the next window when it is below half the budget,
  once at most (`min_fill`); (b) each batch carries `loss_scale`. Reason: the
  first pass showed a per-token loss-weight bias by record length (see
  Results). The simulation now drives `WindowedTokenBudgetBatcher` itself
  instead of the bare `TokenBudgetPlan.split`.
- The grid changed: windows {512, 1,024, 4,096, 8,192} at quantum 1; quanta
  {16, 32, 64, 256} at window 4,096; one row with `batch_size_multiple=8`.
  Columns added: token-weight spread and length bias with and without
  `loss_scale`, and attention cost `sum(B * T^2)` per real token.
- P7 ran on the real `CurriculumSampler` with the fake shard manager from
  `tests/datasets/test_batching.py` (65 stages reached by review and
  preview, mean lengths 16 to 264 tokens), not on a 40-stage synthetic
  stream. Boundaries were simulated by forcing a stage change with a fixed
  probability per batch: 0, 1/20 (every window cut, a stress case) and
  1/1,200 (one boundary per 1,200 steps, the graduation mode of a real run).

## Results

Lengths: 26,976 records, 1,124 stages, 24 seeds each, 0 collection errors.
p50 178, p90 309, p99 450, max 497 tokens (`collect.log`). Full table:
`simulate.txt`. Budget 32,768 padded tokens per batch.

| Policy (2% tail) | padding | real tokens / step | max padded / step | real per padded token | attention per real token | distinct (B, T) |
|---|---:|---:|---:|---:|---:|---:|
| fixed B=64 | 69.2% | 12,949 | 57,600 | 0.308 | 2,276 | 537 |
| fixed B=64, T to 256 (MORPH) | 74.2% | 12,949 | 65,536 | 0.258 | 3,235 | 3 |
| budget, window 4,096, q=1 | 4.9% | 30,722 | 32,768 | 0.951 | 294 | 422 |
| budget, window 8,192, q=1 | 2.6% | 31,601 | 32,768 | 0.974 | 279 | 438 |
| budget, window 4,096, q=32, B multiple of 8 | 10.1% | 28,237 | 32,768 | 0.899 | 322 | 54 |
| budget, window 4,096, q=256 (MORPH) | 36.4% | 20,561 | 32,768 | 0.636 | 587 | 63 |
| packing FFD, row 1,024 | 0.4% | 32,641 | 32,768 | 0.996 | 1,028 (dense mask) | 1 |

Loss-weight finding (not predicted). The step loss is `sum(w*CE)/W_b`. With
fixed batches the mean step weight of a token varies by record length by at
most 3.6%. Sorting by length breaks that: without `loss_scale`, tokens of
records under 100 tokens get 1.20x the mean weight and tail records 1.21x at
q=1, and one length bucket gets more than 2x at q=256. With
`loss_scale = W_b / mean W`, the bias is at most 0.1% in every row with a
4,096 window, and the spread of per-token weight falls from 0.070 (fixed) to
0.009.

| Prediction | Measured | Verdict |
|---|---|---|
| P1 fixed, no tail, padding >= 40% | 56.2% | pass |
| P2 fixed, 2% tail, padding >= 60% | 69.2% | pass |
| P3 budget w=4,096 q=1, 2% tail, padding <= 5% | 4.9% | pass (narrow) |
| P4 packing, 2% tail, padding <= 2% | 0.4% | pass |
| P5 real per padded token, budget vs fixed, >= 2.0x | 0.951 / 0.308 = 3.09x | pass |
| P6 MORPH quantum 256, budget, padding <= 30% | 36.4% | **fail** |
| P7a category fractions within 0.5 pp over 200k records | 0.006 pp (no boundary), 0.008 pp (1/1,200), 0.40 pp (1/20 stress) | pass |
| P7b abs Spearman(stage mean length, emitted/drawn share) < 0.1 | 0.084 (no boundary), 0.118 (1/1,200), 0.318 (1/20 stress) | **fail** at 1/1,200 |

P7b detail (`p7_mixing.txt`): at one boundary per 1,200 steps every stage's
emitted/drawn ratio is inside [0.996, 1.003], so the 0.118 is a rank
correlation of ratios that differ by at most 0.4%. In the stress case
(every window cut) ratios reach [0.923, 1.085]. One cause is known: the
carried batch (always the longest records) is dropped at a boundary, so
long stages lose share (Spearman -0.318). With the carry off (`min_fill=0`)
the sign flips to +0.197, so a second effect favours long records; I did not
identify it. Both vanish at a realistic boundary rate.

Not measured: GPU step time, GPU memory, and torch.compile recompiles. The
attention column is a FLOP count, not a time.

## Verdict

Failure by protocol: P6 and P7b did not hold.

- P6 failed because the MORPH pad multiple is a cost floor: a 180-token
  record computes as 256 tokens in any batch. Bucketing halves MORPH padding
  (74.2% to 36.4%) but cannot go below the floor. Only packing with
  record-aware CSA/HCA blocks would, and that needs model changes.
- P7b failed on its letter at a realistic boundary rate. The size of the
  effect (at most 0.4% per stage) is below what the metric can resolve; the
  predictor was a poor choice. The stress case shows the effect is real and
  grows with boundary frequency, and one of its two causes is still
  unexplained.
- The design holds: token-budget batching at window 4,096 cuts padding from
  69% to 5% and more than triples real tokens per padded token, and the
  loss scale makes the per-token objective less length-biased than fixed
  batching.

## Updated hypothesis

The padding a model can recover by batching alone is bounded by its own pad
multiple. For MORPH (256), bucketing reaches 36%, and the rest needs packing
inside the model. The loss normalizer, not the batch shape, decides whether
a batching policy changes the objective; any future policy that correlates
batch content with length must carry a normalizer correction. Next
experiment: GPU step time and peak memory, fixed vs budget, on the live
model, with torch.compile shape counts logged.
