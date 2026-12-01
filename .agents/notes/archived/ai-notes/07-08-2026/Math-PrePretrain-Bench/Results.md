# Math Pre-Pretraining Experiment — Benchmark Results

**Date:** 2026-07-08 (overnight, ran 02:19→04:27)
**Question:** Does pre-pretraining on math help the final model?
**Design:** d512 math-saturated seed (stage 2–10) → vocab-expand to full 49169 →
continue-pretrain 46k steps (~1.5B tok) on a 5-source NLP+math blend (TST, ademamix,
no prune/carve) → light SFT (~1010 steps, Dolly + ARC-MCQ) → benchmark.
**Single arm** — no fresh-init control (the maintainer's call). Judged vs external/random baselines.

## Checkpoints
- Baseline (init_from): `checkpoints/morph_seed_512_math_fullvocab/morph_initfrom_d512_v3.pt`
- Final pretrain: `<MORPH>/checkpoints/morph/prepretrain-math-d512/step_46000.pt`
- Post-SFT: `<MORPH>/checkpoints/morph/sft-prepretrain-math-d512/step_1010.pt`
- Raw JSON: `<MORPH>/checkpoints/morph/prepretrain-math-d512/bench/*.json`

## Results

### Math — olympiad gen_em (2,720 full-vocab v3 holdout; native trace-DSL format)
| Checkpoint | gen_em | answer_top1 | tf_ce |
|---|---|---|---|
| baseline (init_from) | 0.3471 | 0.7552 | 6.7152 |
| **final pretrain** | **0.9989** | 0.9998 | 0.2012 |
| post-SFT | 0.9765 | 0.9969 | 0.2770 |

### General — external benchmarks (final pretrain → post-SFT)
| Benchmark | metric | final | post-SFT | random |
|---|---|---|---|---|
| GSM8K (1319) | acc (EM) | 1.90% | 2.43% | ~0 |
| ARC-Challenge (1172) | acc_norm | 21.25% | 21.08% | 25% |
| ARC-Challenge | acc (raw) | 16.81% | 17.15% | 25% |
| ARC-Easy (2376) | acc_norm | 32.37% | 33.63% | 25% |
| ARC-Easy | acc (raw) | 37.58% | 37.88% | 25% |

MATH (Hendrycks): **not run** — not cached locally; refused to fake it.

## Honest interpretation

1. **The baseline math number (0.347) is a vocab-space artifact, NOT a fair anchor.**
   The seed was trained on the COMPACT vocab (V_c=13697); this holdout is FULL-vocab v3
   (max_id 49168). The expansion is logit-preserving on compact tokens, but the full-vocab
   holdout tokenizes the same math into DIFFERENT BPE ids the seed never emitted → tf_ce 6.72,
   gen_em 0.35. **Do not read 0.347→0.999 as "NLP tripled math."** The continue-pretrain
   (20% full-vocab math replay) re-anchored the seed's existing skill into the full-vocab
   token space; the init made that fast/clean.

2. **Math is near-perfect and RETAINED through general-only SFT.** Final = 99.89% gen_em.
   After ~1010 steps of SFT on Dolly + ARC (ZERO math), it's 97.65% (−2.24 pts). The math
   skill survives general instruction tuning — mild, not catastrophic, forgetting.

3. **General capability is at/below random.** GSM8K ~2% (the model regurgitates the few-shot
   exemplars rather than solving — see samples), ARC-Challenge acc_norm ~21% (BELOW the 25%
   random floor), ARC-Easy ~33% (mild real signal). At 130M/d512 the model is a math
   specialist; 1.5B of NLP did not confer general reasoning or knowledge.

4. **The SFT barely imprinted — this caps claims 2–3.** `sft/loss` stayed FLAT ~4.0
   (ppl ~55) across all 1010 steps (no decrease). Single epoch over 18k examples at lr 2e-5
   did not imprint the instruction format, which is why pre→post general numbers are
   essentially unchanged. This is the honest non-memorized instruction loss (the reference
   sft.yaml's loss→1.9 was MEMORIZING 512 examples over 8 epochs). To make the model actually
   instruction-followable would need more epochs (accepting memorization) or higher LR.

## Answer to the question (single-arm, caveated)
A math-saturated seed + 1.5B NLP/math blend gives **near-perfect math that survives general
SFT**, but **does not acquire general reasoning (GSM8K) or knowledge (ARC)** at this scale.
Whether pre-pretraining *helped vs a fresh-init on the identical blend* is **unanswered** —
that needs the control arm that was declined. What's proven: math pretraining + 20% replay is
a strong, retention-robust way to keep math skill through a language mid-train + general SFT.

## What was NOT verified / limitations
- No control arm → no causal attribution of the general-benchmark levels to pre-pretraining.
- MATH-Hendrycks not run (uncached).
- Baseline math confounded by compact→full vocab migration.
- SFT under-trained (flat loss) → "post-SFT" ≈ "pre-SFT" for general benchmarks.
- GSM8K few-shot prompt: model copies exemplars; a better prompt/decoding might lift the
  number a little, but 98.8% parse rate confirms the ~2% is a real model floor, not a
  harness bug.
- NLP val ppl during training stayed high/oscillating (~55) — consistent with a math-dominant
  model; not separately diagnosed.

## Harnesses (reusable)
- Math native: `scripts/eval_math_checkpoint.py --config scripts/eval_configs/d512_math_seed.py`
- General: `scripts/eval_general_benchmarks.py --which gsm8k,arc` (GSM8K 2-shot EM; ARC logprob
  MCQ acc + acc_norm). `--self-check` validates the parse contract with no GPU.
- Driver: `scratchpad/overnight_bench.sh` (set -e, per-stage require() gate, DONE marker).
