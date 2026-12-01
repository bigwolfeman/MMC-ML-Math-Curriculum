# 27.15 trace-length truncation — answer region past the 512 window

**Date:** 2026-07-23. The maintainer hit it live at ckpt step 4552400 (stage-27 certified
holdout): `27.15` = **24/25 MALFORMED_ANSWER_TAGS, 0/0 answerable** — the model
generated ~1050 chars (512 tokens) and never emitted `<|A|>`.

## Root cause (measured, not guessed)
`seq_len` / `curriculum_holdout_max_gen_tokens` = **512** (configs/trainer/
seed_bf16.yaml). Tokenization right-truncates: `token_ids[:512]`
(datasets/synthetic.py:234). Measured with the real StarCoder2-15b tokenizer +
spin+format path:

| stage | answer-start (tok) | >512 | full max |
|---|---|---|---|
| **27.15 (before)** | mean 599, max 618 | **40/40** | 651 |
| 27.6/27.5/27.1/27.9/27.13/27.14 | all < 375 | 0 | < 400 |

So 27.15's `<|A|>` region begins at ~599 tokens — **past the 512 window in
100% of samples**. The 10x-weighted answer signal is truncated in BOTH training
and eval; the stage could never learn or emit its answer. The double-lemma C3
assembly (my 4-combo DecideFix) is inherently ~630 tokens.

## Fix — trim ceremony the C3 certifier does NOT require (SNR upgrade, not a hack)
Read proof_graph.py + traces/strategy.py to find the load-bearing lines. For
**external-check leaves** (verified_goal / verified_geometry_predicates), C3 needs
only: two `lemma:` declarations, `assemble: <- {L_geo1,L_geo2}`, `check: deps={…}`
(must equal assembled), and two `verified_by: L <- verified_geometry_predicates`
certificates. `_genuine_leaf_ids` requires load-bearing (`depends_on`) ONLY for
`branch_exhaustive` leaves, not external-check leaves. strategy.py requires
`given:`+`goal:` and one tactic line (`recognize:` with a `cue=` payload).

Removed as pure narration: `claim:`, `prove_leaf:`×2, `depends_on:`×2, the verbose
per-leaf `check: verified_goal recompute…`×2; shortened the `recognize` cue and
abbreviated Δ_tan to its value (the line-circle discriminant recipe is already
taught in-band at 27.14). 19 steps → 12.

**Result (measured):** answer-start mean 404 / max 421 / **0/80 >512**, full max
458. C3 **60/60** (unchanged). Diversity 4 combos. Tamper swap-answer drops
below C3 **60/60** (`answer_oracle:refuted` + `verified_goal_payload:refuted`).

## Determinism footgun found + fixed (same class as capstone)
Both `proof_machinery_b3b.py` and `proof_machinery_descent_geo.py` had
`generate`: `rng = kwargs.get("_rng", random)` — `seed=` ignored → global random.
Production passes `_rng` (deterministic, unchanged); the DecideFix's real 50/50
branch made `seed=` non-reproducible. Fixed both to honor `seed=` (mirrors
olympiad_capstone). Verified deterministic under `seed=` across 30 seeds
(answer+full trace) for 27.1/5/6/13/14/15.

## Systemic finding — NOT fixed (needs the maintainer's call; no effect on current run)
Same measurement flagged two more proof-band stages over the 512 answer window:
- **24.14**: answer-start mean 504, **max 516, 3/40 >512** — trailing answer/
  `<|/A|>` clipped on ~7.5% of samples (answer digits mostly survive; closer cut).
- **25.15**: answer-start max 492 (0 >512) but full max 522 → `<|/A|>`/eos tail
  spills on the longest draws.
- 30.11/30.12: answer-start ~470, fit.

24.14/25.15 were trained through EARLIER; the resume ckpt encodes their current
format. Trimming them now has NO effect on this run (the maintainer resumes at ~27) and
would create train/eval format drift vs the checkpoint. Recommend: leave until a
full retrain, then apply the same ceremony-trim. Flagged, not touched.

## Verification (commands run)
- `pytest tests/certification tests/generators -q` → **1013 passed, 1 xfailed**.
- All length/cert/determinism/tamper numbers above from real tokenizer + certifier.
- NOT run: the live training certified-holdout loop (needs ckpt+GPU) — The maintainer runs
  on resume. Mechanistic proof stands: answer-start 421 max << 512 ⇒ answer region
  is inside the train-truncation and eval-generation window.

Files: proof_machinery_b3b.py (`_build_27_15` steps + `generate`),
proof_machinery_descent_geo.py (`generate`).
