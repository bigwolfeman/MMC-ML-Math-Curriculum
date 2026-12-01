# Stage 5 Distribution Repetition Recovery

## Failure

Stages 5.5.1 and 5.5.2 share `_distrib_steps`. When the offset was zero, the
generator emitted identical distribute and simplify equations. Unit-factor
samples also repeated the simplified result after division by one.

The problem was larger than the dedicated `zero_offset` family: every problem
type allowed a randomly selected zero offset, so roughly one quarter of the
distribution curriculum could become degenerate and mislabeled.

## Repair

- Zero-offset traces now explicitly distribute `+ 0`, subtract zero, and then
  simplify, retaining the declared seven-step schema.
- Positive unit coefficients remain explicit as `1x` until the divide step, so
  the simplify and result lines are distinct.
- Only the dedicated `zero_offset` problem types may generate a zero offset.

## Verification

- A 10,000-sample production Stage 5.5.2 sweep covered all six problem types.
- Every sample had exactly seven distinct trace lines.
- Repeated-trace samples: zero.
- Certification failures: zero.
- Focused plus curriculum regression tests: 36 passed.

## Rollback

The defect also affected Stage 5.5.1, which graduated at global step 1,825,201.
The newest retained checkpoint before either affected stage is
`step_1820000.pt`; it loads at Stage 5.4.2 with AdamW optimizer state and shard
state v2. Resume it with strict optimizer restoration into the new
`morph_seed_d512_4pre_stage5_repetition_fix_v3` lineage.
