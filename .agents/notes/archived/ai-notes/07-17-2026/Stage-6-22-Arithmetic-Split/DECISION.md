# Stage 6.22 Large-Arithmetic Split

## Decision

Replace the mixed Stage 6.22.3 distribution with three sequential substages:

- **6.22.3 — formula evaluation:** at most five-digit by three-digit multiplication.
- **6.22.4 — quadratic evaluation:** at most three-digit inputs, with the square expanded by place value.
- **6.22.5 — linear equations:** at most six-digit solutions, with every exact-division quotient digit emitted.

Stage `6.22.3` remains the first new lane so checkpoint
`checkpoints/morph_seed_d512_4pre_euclid_fresh_shards_v2/final_step_2747872.pt`
can resume on a stage ID present in both schedules. Resume with a fresh optimizer;
the checkpoint's 161,870 historical steps in 6.22.3 remain in the tracker but its
perfect-eval streak is zero and runtime timeouts are disabled.

## Why

The previous generator mixed formula evaluation, quadratic evaluation, and linear
equations uniformly. Each family therefore received only one third of the current-stage
sampling allocation, while its hardest arithmetic leaf was still opaque. This made the
model learn algebra selection and large arithmetic simultaneously. The new stages isolate
one algorithm at a time and make the hard leaf explicit.

Edge sampling pins only one operand at a boundary while sampling the other operands
freshly. Fixed whole-problem edge tables were rejected because they produced hundreds of
duplicates per 10k shard.

## Verification completed

- Focused tests: `29 passed, 0 failed`.
- Independent public-question recomputation: 2,000 examples per lane.
- Generation audit: 10,000 examples per lane; question uniqueness was 10,000/10,000,
  9,993/10,000, and 10,000/10,000 respectively.
- Certification: 1,000 examples per lane accepted.
- StarCoder2 tokenizer audit: maxima were 421, 369, and 404 tokens; zero exceeded 512.
- Actual certified `ShardManager` path: 512 examples per lane, all EOS-terminated, tensor
  widths 421, 366, and 404.
- Hydra schedule composes as `6.22.1 -> 6.22.2 -> 6.22.3 -> 6.22.4 -> 6.22.5 -> 7.1`,
  with three perfect evaluations and no timeout for each new lane.
- Checkpoint schedule/tracker compatibility probe completed successfully.

Training graduation has not been run; the maintainer controls the long-running training terminal.
