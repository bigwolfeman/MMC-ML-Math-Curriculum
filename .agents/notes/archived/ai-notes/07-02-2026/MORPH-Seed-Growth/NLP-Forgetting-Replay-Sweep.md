# MORPH Seed Growth — NLP Forgetting / Math-Replay Sweep (2026-07-02)

## Question
Does function-preserving growth + continued NLP pretraining work with this setup, and
what math-replay concentration protects the seeded math skill from catastrophic forgetting?

## Setup
- **Seed**: d=512 MORPH seed, `checkpoints/morph_seed_512/step_40000.pt` — the clean
  **pre-collapse peak** (64/64 free-running gen_em on stage 2). NOTE: the d512 run diverged
  after ~56k; `final_step_102000.pt` is 0/64 (collapsed) — do NOT use it.
- **Growth**: `expand_seed_checkpoint` — bit-exact compact(3581)→full(49169) vocab expansion
  (5 token-indexed tables scattered, tied head; verified max|Δlogits|=0.0). Full model 130.3M.
- **NLP corpus**: MORPH's cached OpenWebText (`data/pretok/owt`, 10.6B tok, StarCoder2 vocab —
  subset of Olympiad 49169, decodes to real English). Same data as the maintainer's prior MORPH runs.
- **Mixing**: `CurriculumSampler` with `nlp_source`+`nlp_weight=1-replay`, math from full-vocab
  ShardManager at stage 2 (+review). Plain bf16 CE, no answer-weighting. lr 1e-4, 1500 steps,
  batch 16, NLP seq 256. Fresh re-expansion per sweep point.
- **Metric**: free-running (greedy) gen_em on 32 held-out stage-2 problems. Baseline ≈0.94.
- Runner: `src/grow_seed_nlp.py` + `configs/grow_nlp.yaml` (Hydra+wandb). Standalone — does
  NOT use the curriculum training pipeline (the maintainer: "take a checkpoint and use that").

## Result — clean monotonic protection curve
| math replay | final gen_em | notes |
|---|---|---|
| 0%   | 0.00  | catastrophic forgetting (collapses by step 500) |
| 1%   | 0.31  | unstable, oscillates 0.03–0.78 |
| 5%   | 0.63  | stabilizes ~0.6 |
| 10%  | 0.78  | |
| 25%  | 0.84–0.91 | **knee** — near-full retention, 75% NLP budget |
| 50%  | 0.97  | full retention (= control) |
| 100% | 0.97  | pure-math control (0 NLP) |

NLP loss drops at all replay levels (7.0 at 0% → 6.3 at 25%), i.e. general text is being
learned concurrently. At replay 100% NLP loss ≈0 (pure memorized math, no NLP).

## Takeaways
1. **Growth works.** Function-preserving expansion + continued pretraining behaves exactly as
   hoped: measurable, controllable forgetting.
2. **Knee ≈ 25%** math replay: retains ~90% of baseline math while spending 75% on NLP.
   **50%** gives full retention at half the NLP budget (conservative choice).
3. 1% is too little (unstable); 5–10% under-protects.

## Open / honest gaps
- No separate held-out **NLP-quality** metric — the loss column is the mixed-batch loss, so the
  NLP-learning side of the tradeoff is not cleanly isolated. Follow-up: add a held-out OWT loss.
- Eval is n=32 (±~0.06 noise); 1500 steps only. A longer confirmation run at the chosen
  concentration would sharpen the number before prune/compact.
- The seed itself is the pre-collapse peak; the d512 post-56k **collapse** is a separate
  stability bug to fix later (the maintainer deferred it).

## Next
Pick concentration (→25% or 50%) → **prune → compact → continue training**, which needs the
**math-tile pruning protection** (does NOT exist in MORPH yet; seam `block_sparse.py:588-591`).

Figure: `replay_sweep.png` (colorblind-safe: viridis + distinct markers/linestyles).

---

## Phase 2 — Prune + math-tile protection A/B (2026-07-02), NEGATIVE RESULT

Chosen concentration 20% replay. Grew step_40000, continue-pretrained on OWT while pruning
the MLP tiles toward 0.25 density (32-block; seed d_ff=1376 is not 128-aligned so MORTAR
carve/compact is cloud-scale only). A/B: protect top-20% math-salient blocks vs no protection.

| step | density | protected gen_em | control gen_em |
|---|---|---|---|
| 200 (pre-prune) | 1.00 | 0.80 | 0.75 |
| 400 | 0.73 | 0.45 | 0.70 |
| 600 | 0.48 | 0.00 | 0.10 |
| 900+ | 0.25 | 0.10 | 0.10 → 0.25 |

**Tile protection gave NO measurable benefit** — both collapse together as density drops below
~0.5; control ended marginally higher (within n=20 noise). Figure: `prune_protection_ab.png`.

Two likely causes (not yet disentangled):
1. **Protection ≠ freezing.** Protected tiles are kept ALIVE but still receive NLP gradients —
   their math content can be OVERWRITTEN during continue-pretrain. True protection likely needs
   to also FREEZE the protected math tiles (zero their grad), not just exempt them from pruning.
2. **Seed too small to prune hard.** Removing >50% of a 37M seed's MLP capacity destroys the math
   circuit regardless of which 20% survive. Pruning-to-0.25 (like carve) is plausibly a CLOUD-scale
   operation (post-transplant: more redundancy + 128-aligned dims).

The mechanism WORKS (protection engaged: 16 layers, 3304 blocks kept alive at 0.25 density, verified
by 4/4 unit tests) — it just wasn't sufficient.

### Freeze-protection A/B (decisive)
Added grad-freezing to protected tiles (`freeze_protected_grads`, 6/6 tests incl. "protected weight
provably does not move under SGD"). Re-ran with protect_frac=0.2 + freeze. Result:

| step | density | control | protected-alive | protected-FROZEN |
|---|---|---|---|---|
| 200 | 1.00 | 0.75 | 0.80 | 0.70 |
| 400 | 0.73 | 0.70 | 0.45 | 0.40 |
| 600 | 0.48 | 0.10 | 0.00 | 0.15 |
| 1400 | 0.25 | 0.25 | 0.10 | 0.25 |

**ALL THREE collapse identically.** Freezing made no difference → rules out cause (1) "overwritten by
NLP". **CONCLUSION: the binding constraint is CAPACITY** — removing >50% of a 37M seed's MLP tiles
destroys the shared math representation regardless of which 20% survive or whether they're frozen.

### Verdict: prune/compact is a CLOUD-scale operation
Two independent constraints point the same way: (a) dims — seed d_ff=1376 not 128-aligned, MORTAR
carve needs 128 (cloud d_ff 5504=128×43); (b) capacity — 37M seed too small to prune to 0.25.
**Recommendation: bank the growth+replay result (which works), grow ×4 to cloud FIRST, prune/compact
THERE.** The math-tile protection primitive (built + tested) is ready to reuse at cloud scale, where
the redundancy may actually let it help. Figure: `prune_protection_ab.png` (3-way).
