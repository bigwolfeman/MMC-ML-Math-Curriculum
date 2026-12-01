# Experiment 1 — Math Forgetting Probe (mixture calibration)

Goal (the maintainer, 2026-07-01): train the seed on stage-2 arithmetic, transplant into
the d=1024 local target, continue-pretrain 5k steps on web data, and measure how
fast math ability degrades — the decay curve calibrates the olympiad-replay
mixture weight for the real growth run. A standing math eval also gets wired
into growth-phase monitoring.

## Phases

**P1. Seed training** (Olympiad harness, `--model morph_seed`, compact vocab v1)
- Start at stage 0 (stages 0-1 graduate in minutes at 8M; cheap insurance),
  cap after stage 2.x completes.
- Gate to proceed: stage-2 gen_em ≥ 90% on the harness eval. A seed with weak
  math has nothing worth measuring the decay of.

**P2. Transplant** → d=1024 target (4+8×T+4, heads 8/kv 4, d_ff 2752,
slices [512,320,192], rheads 8, vocab 49169, quant stack on).
- Gates G1/G2-parity/G3 must pass on real stage-2 batches (verify_transplant).
- t=0 anchor: eval_math_checkpoint on the transplant ckpt ≈ seed's gen_em.

**P3. Arm 0 — pure-web degradation** (MORPH harness, curriculum block single
stage seq 4096, blend {owt: 1.0}, quant on, TST off for probe cleanliness,
`ckpt_every=250`, 5k steps ≈ 82M tokens at batch 4·4096)
- eval_math_checkpoint.py on every ckpt (0, 250, ..., 5000): gen_em,
  answer-token top-1/CE, full-TF CE + MORPH's own web val loss.
- Control: scratch-init d=1024, same run — (a) growth-value comparison on web
  loss, (b) floor reference for gen_em.

**P4. Mixture arms** — pick 2 blends AFTER seeing Arm 0's curve shape:
- exponential-ish decay with long tail → light replay (2-5%) may suffice;
- cliff in first few hundred steps → heavier replay (10-30%) and/or LR-rewarm
  gentler; consider whether the cliff coincides with the core un-silencing
  (track core gate/proj norms alongside — HyperCloning saw the same transient).
- Blend arms use the exported `olympiad_math` shard (role reasoning_midtrain)
  in `curriculum.blend`.

## Decision rule
Choose the smallest mixture whose 5k-step gen_em stays within 10% relative of
the t=0 anchor while web val loss is within noise of Arm 0's. If no mixture
satisfies both, the tension itself is the finding — escalate to the maintainer before
burning more compute.

## Confounds to keep honest
- Seed knows ONLY math; early web steps also have to learn basic English from
  near-scratch in the 45.6k fresh vocab rows — expect violent early loss.
  Distinguish "math circuits overwritten" (answer-token accuracy falls) from
  "output distribution recalibrating" (gen_em falls while answer-token top-1
  holds) — the two-tier eval exists exactly for this.
- Un-silencing core + DiagonalInjection (A≈0.45 learned target) will perturb
  ctx-channel routing; some gen_em dip is architecture settling, not
  forgetting. The scratch control does not share this; the TF answer metrics
  partially do. Note it in analysis, don't over-read the first ~500 steps.
- 5k steps is a probe, not a verdict — decay may re-accelerate later; the real
  growth run keeps the standing math eval for exactly that reason.

## Status
- [x] tooling: exporter + eval script (task #8)
- [ ] P1 seed run (Phase-1 gate first — task #7 in flight)
- [ ] P2 transplant + gates
- [ ] P3 arm 0 + scratch control
- [ ] P4 mixture arms
