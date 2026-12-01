# Explicit Euclid Fraction Restart

## Decision

Resume the four-prelude MORPH seed from `step_550000.pt` with AdamW and replace
the opaque GCD trace in Stages 3.1.1 through 3.1.3 with one fixed explicit
Euclidean algorithm schema.

The representation does not switch with operand size. Every example emits:

1. Euclidean divisions through remainder zero.
2. The resulting GCD.
3. Separate numerator and denominator divisions.
4. The reduced-fraction equality.
5. A coprimality check.

Numbers are ungrouped in scratch and answers so commas only delimit GCD
arguments.

## Why

The prior 4:0:0 and 4:0:4 runs both struggled on Stage 3.1.3, while 4:0:4
cleared Stage 3.1.2 faster. This does not cleanly identify depth as the cause:
both stages previously asked the model to infer GCD without showing the
algorithm. The restart tests trace teachability separately from capacity.

## Verified Boundary

- `step_550000.pt`: global step 550000, current stage 2.30.4, topology 4:0:0,
  checkpoint optimizer AdEMAMix.
- Runtime config: topology 4:0:0, AdamW, three consecutive perfect evals,
  checkpoint directory
  `checkpoints/morph_seed_d512_4pre_euclid_fresh_shards_v2`.
- Resume must set `trainer.resume_optimizer_policy=fresh` because optimizer
  families differ.
- Production-format audit: 10,000 samples per stage with the StarCoder2
  tokenizer and EOS append produced maxima of 203, 293, and 387 tokens for
  Stages 3.1.1, 3.1.2, and 3.1.3 respectively; none exceeded 512 tokens.
- The longest observed trace used 19 of the formatter's 40 allowed steps.

## Comparison Gate

Compare Stage 3.1.2 and 3.1.3 graduation time and certified free-run accuracy
against the recorded old-trace runs. Do not interpret faster teacher-forced
loss reduction as success. The meaningful result is sustained certified
free-run accuracy and graduation without a 100k-step timeout.

## 2026-07-13 Timeout and Generation-Termination Audit

The run reached the old 100,000-step safety limit in Stage 3.1.2 at global
step 676402. Production AIME stages now have `timeout_steps: null`; they remain
on the current stage until the configured three consecutive perfect certified
holdouts are achieved.

Resume semantics were corrected at the same time. Checkpoints own stage
progress, but the currently composed Hydra config owns completion mode, target,
and timeout policy. The timeout checkpoint therefore keeps its 100,000 steps of
Stage 3.1.2 progress and AdamW state while adopting the runtime no-timeout
policy.

The run contained 250 Stage 3.1.2 holdouts (6,250 generated samples). The old
evaluator grouped 21 missing-answer cases under `Truncated` (0.336%). Inspection
of the recorded generations found 19 true context-limit loops and two malformed
early terminations with EOS but no complete answer region. The evaluator now
reports these separately. Both remain incorrect for graduation; there is no
scratchpad or malformed-tag fallback.

## 2026-07-13 Fresh Deterministic Shard Epochs

The failed long Stage 3.1.2 run repeatedly regenerated the same deterministic
10,000-example shard. Shard regeneration now advances a monotonic per-stage
generation epoch. The stage, training seed, epoch, and sample index determine
generator selection, problem RNG, deterministic word spinning, and the local
within-shard consumption permutation.

Version-2 shard snapshots persist the next epoch for resident and evicted
stages. Cold resume reconstructs the exact resident epoch and restores its
cursor/permutation; same-process rollback reconstructs a snapshot epoch when a
newer speculative shard has replaced it. Version-1 fixed-shard checkpoints are
interpreted as epoch zero and advance to epoch one after resume.

Verification boundaries:

- Stage 3.1.2 production-path smoke: two certified 128-example epochs had zero
  exact row overlap; replaying epoch one reproduced inputs, labels, and the
  consumption permutation exactly.
- The real `step_550000.pt` version-1 snapshot cold-loaded all 15 resident
  shards, preserving every cursor and permutation, then upgraded its live state
  to epoch zero / next epoch one.
- Dataset and resume suites: 89 passed; focused shard contract after the final
  added eviction test: 12 passed.

Run 4:0:0 from `step_550000.pt` with a fresh AdamW optimizer. Observe roughly
20,000 to 25,000 Stage 3.1.2-local steps. If certified holdout accuracy remains
below 0.94 over the final ten holdouts with no upward trend, stop the 4:0:0 arm
and run the 4:0:4 AdamW checkpoint at `step_340000.pt` under the same trace and
shard curriculum. Do not gate on one 25-sample holdout; individual scores move
in 0.04 increments.
