# Literature Grounding: Per-Line Deterministic Process Rewards for RL on Trace-DSL Math Models

*Compiled 2026-07-22 by a web-research subagent; 2023–mid-2025 citations cross-checked, arXiv 26xx IDs are recent single-source reads (abstract/HTML level) — re-verify before load-bearing use.*

---

## Q1. Process vs outcome reward; programmatic step verifiers

### Established results

- **Lightman et al., "Let's Verify Step by Step" (OpenAI, 2023, arXiv:2305.20050).** Process supervision trains much more reliable reward models than outcome supervision on MATH; their PRM solves **78.2%** of a MATH test subset under best-of-N search vs. ~72% for the ORM. Caveats: (a) a *reranking/search* result, not RL; (b) required ~800K human step labels (PRM800K).
- **Math-Shepherd (Wang et al., 2023, arXiv:2312.08935).** Replaced human labels with Monte-Carlo completion ("does a rollout from this prefix reach the right answer?"). Used the PRM both for verification and as PPO reward; step-level beat outcome supervision for both. The canonical "automatic PRM" that everyone then discovered was noisy.
- **OmegaPRM (Luo et al., 2024, arXiv:2406.06592).** Divide-and-conquer MCTS for 1.5M step annotations (binary-search for the first error).
- **Qwen "Lessons of Developing Process Reward Models in Mathematical Reasoning" (2025, arXiv:2501.07301).** The important negative result: **MC-estimated step labels are systematically noisy** (a wrong step can still reach a right answer, and vice versa); PRMs trained purely on MC labels underperform. Consensus filtering (MC + LLM-judge) cut label noise ~60%. **For us: this entire pain point does not exist for a deterministic checker — the cascade produces exact step labels by construction.**

### Programmatic / formal checkers as step or trajectory reward

- **DeepSeek-Prover-V1.5 (2024, arXiv:2408.08152).** RLPAF = GRPO with the **Lean 4 verifier as reward**: 32 samples/prompt, reward 1 iff the whole proof verifies. Checker is formal but reward is *trajectory-level sparse*; sparsity mitigated by restricting RL prompts to theorems with intermediate success rates (implicit curriculum). miniF2F 63.5%. V2 (2025, arXiv:2504.21801) adds subgoal decomposition.
- **AlphaProof (DeepMind, Nature 2025).** AlphaZero-style RL where **every training signal comes from the Lean checker**; 3B encoder-decoder, ~300B-token pretrain, SFT on ~300K Mathlib state–tactic pairs, self-play RL on millions of auto-formalized problems; IMO 2024 silver. Strongest existence proof that "formal checker as the only reward" scales — at 3B. Granularity is per-tactic within tree search, not per-token PG advantages.
- **"Beyond Outcome Verification: Verifiable Process Reward Models" / VPRM (Jan 2026, arXiv:2601.17223 — recent, single-source).** Closest published match: deterministic rule-based verifiers score each step, summed with terminal outcome reward, in GRPO/DAPO. On their (medical risk-of-bias) benchmark: **+6.4 F1 over outcome-only GRPO, beats learned PRMs ~10pts** (87.9% vs 76.8–78.2%); reasoning-answer coherence 89.5% vs 36–50%. Ablation: **process-only reward is insufficient; terminal outcome reward is essential.**
- **StepCodeReasoner (2026, arXiv:2605.11922 — recent, single-source).** Code-domain analog: grades steps against ground-truth execution traces. **GPT-4o judges intermediate execution states at only ~73% accuracy vs 100% for trace-based rule checking.**
- **Fine-Grained RLHF (Wu et al., NeurIPS 2023, arXiv:2306.01693).** General-purpose precedent for the reward *shape*: reward after every segment, multiple orthogonal reward functions per segment, PPO with segment-level credit. Denser reward **more sample-efficient than holistic**.

**Bottom line:** process > outcome for search/reranking (established); learned PRMs' weakness is label noise + hackability; deterministic checkers as reward work at scale but published examples are mostly trajectory-sparse; "deterministic per-step verifier + per-step RL credit" is 2025–2026 frontier with early positive results. We are slightly ahead of the literature, not behind it.

---

## Q2. Dense step-reward design: aggregation, gating, hacking

- **PURE, "Stop Summation: Min-Form Credit Assignment Is All Process Reward Model Needs" (NeurIPS 2025, arXiv:2504.15275).** THE key paper. With a PRM in RL, **summation-form credit assignment collapses training almost immediately** — policy farms high-reward steps (repeat/pad easy steps, inflate step count). Fix: value = **minimum of future step rewards** (min-form). With min-form, PRM-based RL matches verifiable-reward RL; adding **0.1× verifiable outcome reward on top** gives best results (82.5% AMC23 on Qwen2.5-Math-7B). Consequences: never sum per-line rewards; blend with outcome.
- **Step-score aggregation** (incl. arXiv:2508.01773): menu = last / product / **min** / mean / max; min and mean consistently effective, **min the most common default**; max and sum are the exploitable ones.
- **Length/padding exploitation:** three independent documentations — PURE (step-farming), GRPO length-bias lit (Q3), VeriGate (arXiv:2605.30451, recent: "generate longer solutions to accumulate more step rewards"). **Mean-per-line or min removes the "more lines = more reward" gradient; sum preserves it.**
- **PRM overoptimization:** offline PRMs degrade under distribution shift during RL; online-updated PRMs resist (PRIME). **Moot for deterministic checkers — the threat model is spec gaps (legal-but-vacuous lines), not reward drift.**
- **Outcome-gating/mixing:** VPRM — outcome term necessary. PURE — process + 0.1× outcome. **PRIME (arXiv:2502.01456)** — dense token rewards and sparse outcome rewards get **separate returns, then summed** (clean two-channel precedent). VeriGate — gates step supervision by verifier reliability (weakly verified). "Save the Good Prefix" (2601.18984, title-level) — penalize at first error, protect the correct prefix.
- **Annealing process weight:** thin literature; moderate decay beats both constant and aggressive early decay in auxiliary-reward scheduling. No dedicated study for verifiable process rewards. Speculative-but-sensible: decay toward outcome-dominant as pass rate rises.

---

## Q3. GRPO and variants with step-level / dense rewards

- **Vanilla GRPO (Shao et al. 2024, DeepSeekMath):** one scalar group-normalized advantage broadcast uniformly to every token. All step-level methods break that broadcast.
- **RLOO (Ahmadian et al. 2024):** REINFORCE + leave-one-out baseline; trajectory-level; no std division.
- **VinePPO (ICML 2025).** Per-step values via MC rollouts branched from each prefix. **Learned value networks barely beat random at ranking alternative steps**; MC values give up to **9× fewer gradient steps / 3× wall-clock** vs PPO. Core finding: *credit assignment quality, not the optimizer, is the bottleneck* — the justification for our whole design. Their per-step values cost K rollouts per step; **our checker gives them free.**
- **PRIME (2025, arXiv:2502.01456).** Implicit PRM = log-prob ratio vs reference → token-level dense rewards without step labels, updated online from outcome labels. The "free dense reward" competitor — but learned and soft; ours are exact.
- **PAV, "Rewarding Progress" (Setlur et al., ICLR 2025, arXiv:2410.08146).** Most important conceptual result: effective process reward = the step's **advantage (Δ success probability) under a prover policy**, not standalone validity. 8–10% accuracy gains, 1.5–5× compute in search, **5–6× sample efficiency in online RL** vs ORM-only. **Implication: our cascade measures validity, not progress — a valid-but-circular line gets full credit. Mitigation: DSL-level no-op prohibition (we have the detector) or a small progress term.**
- **SPO (2025, arXiv:2505.23564):** arbitrary-granularity segments; our "line" = their "segment" with grammar-defined boundaries they must approximate.
- **DAPO (2025, arXiv:2503.14476):** clip-higher, **dynamic sampling (drop all-correct/all-wrong groups)**, token-level loss aggregation, overlong shaping, drops KL.
- **Dr.GRPO (2025, arXiv:2503.20783):** GRPO biases — per-response length normalization + std-normalization of advantages (over-weights low-variance prompts). Removes both. Canonical length-bias citation.
- **GSPO (2025, Qwen):** sequence-level importance ratios; per-token ratio noise compounds over length.
- All three drop KL — on strong pretrained models. Do not copy at 8M–130M (Q5).

**Cleanest per-line formulation (synthesis, not citation):** (1) per-line r_i from cascade + terminal R_out; (2) trajectory process score = mean or min, never sum; (3) two-channel advantages (PRIME pattern) + within-trajectory centering of line rewards (centered rewards sum ~0 regardless of line count → kills length hacking); (4) skip degenerate groups (DAPO); (5) first-error semantics (Save-the-Good-Prefix direction).

---

## Q4. RL at small scale (<1B, from-scratch)

- **Yue et al. (2025, arXiv:2504.13837; NeurIPS 2025 best-paper runner-up).** At large k, base pass@k **overtakes** RLVR models: RLVR narrows onto already-latent solutions — sharpens, doesn't plant. Distillation/SFT does add capability.
- **ProRL (NVIDIA, 2025, arXiv:2505.24864) — counter-evidence.** *Prolonged* RL (KL control, **reference-policy resets**, 136K diverse verifiable tasks) on **1.5B**: beats base at all k, including tasks with base pass@k ≈ 0. Honest synthesis: short RL sharpens; long, diverse, KL-managed RL can expand — from a distilled 1.5B base.
- **"RL for Reasoning in Small LLMs" (2025, arXiv:2503.16219; AAAI 2026).** GRPO on 1.5B distill: fast gains (AMC23 63→80%, 7K samples/$42) but **prolonged training destabilizes — KL blow-ups, degeneration**. Small models have less redundancy to absorb sloppy RL.
- **Stream of Search (Gandhi et al., 2024, arXiv:2404.03683) — closest precedent to our setting.** GPT-2-class ~250M transformer **pretrained from scratch** on symbolic Countdown search traces, then APA (RL) + STaR: **+25%** from trace pretraining; policy improvement solved **36% of previously-unsolved problems**, including ones the heuristic teachers couldn't. Directly contradicts naive "RL can't plant at small scale" — *when the base was trained from scratch on in-domain traces, RL produced genuinely new problem-solving.* Our from-scratch model's latent capability IS the curriculum; RL's job is composition and reliability over SFT-planted ops — the regime where SoS shows real gains.
- **Dense vs sparse at small scale:** no clean published ablation <1B. Indirect: Fine-Grained RLHF (dense more sample-efficient, 770M-scale policies in some experiments), VinePPO, PAV (5–6× at 2B). Directionally uniform; **extrapolated, not measured, at 8M–130M. Nobody has published RL on an 8M reasoning model — we will be generating that evidence.**

---

## Q5. Curriculum × RL, and KL at small scale

- **DeepScaleR (2025):** staged context lengthening 8K→16K→24K during RL; 1.5B → 43.1% AIME. **FastCuRL (2025, arXiv:2503.17287):** five stages alternating compression/extension; beats single-stage RL with less compute.
- **AdaRFT (2025, arXiv:2504.05520):** adaptive difficulty targeting **average reward ≈ 0.5** — max-gradient-signal operating point for group-relative methods (all-fail or all-pass group → zero advantage variance → zero gradient). Most actionable curriculum-RL result for us: the generator registry is a difficulty dial nobody else has; servo it.
- **DeepSeek-Prover-V1.5** does this statically (intermediate-success-rate filtering).
- **KL at small scale:** big-model consensus "drop KL" (DAPO/Dr.GRPO/GSPO) vs small-model evidence: open-rs KL blow-ups at 1.5B; **ProRL's recipe for long RL = KL control + periodic reference resets.** For 8M–130M whose whole competence is the SFT trace distribution, an unconstrained policy can destroy the DSL grammar itself → checker returns all-zero rewards → reward desert. Recommendation: keep explicit KL-to-SFT + reference resets. Structural note: the deterministic parse-check *is itself a grammar constraint* — leaving the DSL zeroes process reward, softly bounding drift.

---

## What the literature does NOT settle

1. **No published RL at 8M–130M from-scratch reasoning models.** Smallest credible: ~250M from-scratch (SoS, symbolic), 0.5–1.5B pretrained. GRPO group statistics at 8M (entropy collapse speed, group-variance dynamics) unmeasured.
2. **Dense-vs-sparse sample efficiency at small scale is extrapolated**, all quantified wins ≥770M pretrained.
3. **Exact per-line rewards + per-span GRPO advantages has no canonical formulation.** VPRM sums (which PURE says is dangerous — unresolved tension between the two); PURE min-forms a *learned* PRM; the deterministic-grader + within-trajectory-centered variant is unpublished. Our assembly is synthesis.
4. **Annealing process-reward weight**: no dedicated study for verifiable process rewards.
5. **Sharpen vs plant genuinely contested** (Yue vs ProRL), both on pretrained LLMs; from-scratch-curriculum regime may differ in either direction.
6. **Spec-gap hacking of deterministic checkers** (legal-but-vacuous lines) acknowledged (PAV validity-vs-progress) but no systematic study — our no-op/groundedness tooling is novel-contribution territory.
7. **2026 papers (VPRM, VeriGate, Save-the-Good-Prefix, StepCodeReasoner) read at abstract level only** — re-verify numbers before load-bearing use.

## Sources

[Let's Verify Step by Step](https://cdn.openai.com/improving-mathematical-reasoning-with-process-supervision/Lets_Verify_Step_by_Step.pdf) · [Qwen PRM Lessons](https://arxiv.org/pdf/2501.07301) · [PURE / Stop Summation](https://arxiv.org/pdf/2504.15275) · [PRIME](https://arxiv.org/abs/2502.01456) · [PAV / Rewarding Progress](https://arxiv.org/pdf/2410.08146) · [VinePPO](https://openreview.net/forum?id=KqALqWJSbF) · [DeepSeek-Prover-V1.5](https://arxiv.org/pdf/2408.08152) · [AlphaProof (Nature)](https://www.nature.com/articles/s41586-025-09833-y) · [VPRM](https://arxiv.org/html/2601.17223) · [Fine-Grained RLHF](https://arxiv.org/abs/2306.01693) · [Yue et al. RLVR](https://arxiv.org/pdf/2504.13837) · [ProRL](https://arxiv.org/abs/2505.24864) · [Small-LLM RL](https://arxiv.org/html/2503.16219) · [Stream of Search](https://arxiv.org/abs/2404.03683) · [FastCuRL](https://arxiv.org/pdf/2503.17287) · [AdaRFT](https://arxiv.org/html/2504.05520) · [VeriGate](https://arxiv.org/pdf/2605.30451) · [StepCodeReasoner](https://arxiv.org/pdf/2605.11922) · [Save the Good Prefix](https://arxiv.org/pdf/2601.18984) · [PRM aggregation](https://arxiv.org/html/2508.01773)
