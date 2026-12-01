# MORPH ← Olympiad Seed: Forgetting Curve (Run 1, 20% replay)

**Run**: `forget-olympiad-seed768-d768`, wandb `a5shktcr`, completed 2026-07-03.
d768 prelude-only Olympiad seed (ternary backbone + int6 embeds) continue-pretrained
10k steps on **olympiad_math 0.2 / OWT 0.8** with MORPH's real train.py: TST bag=6
superposition [0, 3000), recovery [3000, 10000), lr 1e-4 cosine → 1e-5, mb32 seq512.
Config: `morph/configs/forget_olympiad_seed768.yaml` @ MORPH `5ac4e0a`.

**Eval**: `scripts/eval_math_checkpoint.py --config scripts/eval_configs/d768_prelude_seed.py
--eval-file data/morph_shards/olympiad_math_stage2_v1/eval_holdout.jsonl --limit 128
--format-mode structured` (greedy decode, exact-match answer extraction). JSONs in
`checkpoints/morph_forget_run/eval/`.

## The curve (gen_em on 128 held-out stage-2 problems)

| ckpt | gen_em | answer_top1 | answer_ce | tf_ce | phase |
|---|---|---|---|---|---|
| seed (init_from) | 0.781 | 0.834 | 2.678 | 6.448 | baseline (post vocab-expand + int6/ternary transfer) |
| step_1000 | 0.047 | 0.556 | 2.406 | 3.908 | superposition |
| step_2000 | 0.000 | 0.455 | 3.246 | 4.401 | superposition |
| step_3000 | 0.000 | 0.482 | 3.194 | 4.215 | superposition (switch fires here) |
| step_4000 | **1.000** | 1.000 | 0.0043 | 0.358 | recovery |
| step_5000 | 1.000 | 1.000 | 0.0025 | 0.310 | recovery |
| step_6000 | 1.000 | 1.000 | 0.0012 | 0.294 | recovery |
| step_7000 | 1.000 | 1.000 | 0.0007 | 0.285 | recovery |
| step_8000 | 1.000 | 1.000 | 0.0011 | 0.276 | recovery |
| step_9000 | 1.000 | 1.000 | 0.0007 | 0.273 | recovery |
| step_10000 | 1.000 | 1.000 | 0.0011 | 0.275 | recovery |

NLP side (same run): OWT val ppl 1571 @ 500 → 70.2 @ 7000 → 59.5 @ 8000 — the model
was genuinely learning the new distribution the whole time.

## Findings

1. **20% in-distribution replay ⇒ zero math forgetting at 10k steps.** Post-recovery
   gen_em pins at 1.000 for 7 consecutive checkpoints while 80% of tokens are OWT.
2. **Replay didn't just protect — it repaired.** The seed entered at 0.781 (the
   vocab-expand + int6/ternary transplant cost ~20% vs the native seed's ~1.0);
   1000 steps of recovery-phase blend training healed it back to a perfect score.
   answer_ce collapsed 2.68 → 0.0007.
3. **TST superposition checkpoints are generation-broken by construction** (0.047 → 0
   while trained on bag-6 superposed embeddings), yet answer_top1 stayed ~0.5 —
   the knowledge was latent, not erased, which is exactly why recovery snapped back
   within ≤1000 steps. Never ship/eval a mid-superposition checkpoint as if it were
   a normal model.
4. **The metric saturated — this arm can't measure forgetting *pressure*.** With
   replay the curve sits at ceiling, so the protective *margin* is invisible.

## What's NOT verified / next experiments

- **No 0%-replay control.** We cannot yet say how fast the math would have decayed
  without replay — that control run is the other half of the experiment.
- **Replay-% sweep** (0 / 0.01 / 0.05 / 0.2) to find the minimum protective
  concentration — the original design goal of the math-replay sweep.
- Holdout is stage-2 arithmetic from the same generator distribution as the replay
  pool: in-distribution protection. Transfer to *unreplayed* math (later stages,
  unseen shapes) is unmeasured.
- Single seed, single scale (d768 prelude-only), 10k steps.

## Infra landed alongside (same day)

Hardware-adaptive data placement phase 1 (probe → tier A RAM-preload / tier B
mmap+MADV_RANDOM + single-producer prefetch) — MORPH `5ac4e0a`, Olympiad `e18f801`,
design in MORPH `docs/data-placement-design.md`. Gates: MORPH 48 passed, Olympiad
tests/datasets 9 passed, real-shard smoke (blend realized 0.201/0.799), and an
incident replay: the original HDD OWT copy probed cold reads p50=6.43 ms,
rotational=True → tier A preload (~2 min) — the automated version of the manual
NVMe fix that saved this run.
