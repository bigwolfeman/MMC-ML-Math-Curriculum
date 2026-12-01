# Reference review: VibeThinker-1.5B (WeiboAI)

Status: reference, reviewed 2026-09-05 by a research subagent from the primary reports. Not our data, not our recipe. Filed because the RL stage of V2 can borrow two mechanisms from it.

Sources: [repo](https://github.com/WeiboAI/VibeThinker) (MIT), [arXiv 2511.06221](https://arxiv.org/abs/2511.06221), [HF card](https://huggingface.co/WeiboAI/VibeThinker-1.5B), successor [VibeThinker-3B, arXiv 2606.16140](https://arxiv.org/abs/2606.16140).

## What it is

Post-training of Qwen2.5-Math-1.5B. Reported AIME24 80.3, AIME25 74.4, MATH500 95.0, HMMT25 50.4, LiveCodeBench v5 55.9, GPQA-Diamond 46.7 (Pass@1 averaged over 64 samples for math). Reported cost 3,900 H800 hours, about $7.8K, for post-training only; base pretraining, failed runs and teacher inference are excluded.

## Recipe

- **Spectrum-to-Signal Principle.** SFT is tuned for Pass@K (a "spectrum" of solutions per problem), RL then sharpens Pass@1 (the "signal"). Their words: selecting the SFT checkpoint by Pass@1 "artificially constrains the potential performance ceiling for the subsequent RL phase."
- **SFT.** Distillation from an unnamed strong teacher, multiple traces per query. Math split into four subdomains; a checkpoint is selected per subdomain by max Pass@K on an LLM-built probe set; the four specialists are averaged into one model. Data volume, epochs, learning rate and teacher identity are not stated.
- **RL, "MGPO".** GRPO with the advantage scaled by `exp(-λ · KL(p_c ‖ 0.5))`, where `p_c` is the per-prompt rollout accuracy. Gradient concentrates on prompts the policy solves about half the time. λ is not given. Math at 16K then 32K context, then code. Reward is rule-based final-answer matching; no reward model.
- **3B successor.** Curriculum SFT (broad, then a hard subset filtered by ≥0.75 error rate under 8 rollouts), prompt pre-filtering that drops prompts at accuracy exactly 0 or 1, and a length-redistribution reward among correct trajectories.

## What is public

Weights, tokenizer, evaluation harness. No training data, no probe sets, no training code, no λ, no teacher name. The training run is not reproducible from the release.

## Relation to Olympiad-AI

- **Stage.** Their whole loop elicits latent ability from a base that already scores 58.5 on MATH500. Our seed has no latent ability to elicit. Nothing in their SFT applies to the seed curriculum. Their RL mechanisms apply after growth, in `src/olympiad_data/rl/`.
- **Diversity is not a contradiction with R01.** Their diversity is multiple solutions per problem, produced by a teacher. R01 forbids exactly that inside supervised training and R04 asks for diversity across setups. Their SFT is our RL. The only door for a per-problem solution spectrum in our corpus is D05, canonicalizing RL-found alternatives, and their result is weak evidence that door is worth building; it is not evidence that a model can bootstrap its own spectrum without a teacher.
- **Copy into the RL spec (E09).** The MGPO advantage weight, about ten lines on top of the existing clipped policy loss, using per-prompt rollout accuracy the rollout graph already has. Also the 3B pre-filter that drops prompts at accuracy 0 or 1 at the phase's starting checkpoint. Both are curriculum-by-difficulty in RL form, which is the SNR argument applied to policy gradient.
- **Do not copy.** Any distillation (no teacher, and R13 forbids public datasets as corpus). Regex answer extraction as the verifier; our typed comparator and the Lean kernel check are stronger. Length-shaping rewards before correctness is solid.
- **On SNR and grokking.** No loss curves, no Pass@1-versus-steps, no ablation of MGPO against plain GRPO. The recipe depends on 64 samples per problem even to measure AIME, which says small-model variance is high and cuts against single-sample exact-match gating as the only capability signal.

## Claims to treat as marketing

The Pass@K-to-Pass@1 dual-optimization claim has no table behind it. The cost comparison to DeepSeek-R1 covers the last stage only. The "surpasses R1 and Opus 4" line is true on three math benchmarks and false by 20 to 40 points on GPQA, which the paper states and the README omits.
