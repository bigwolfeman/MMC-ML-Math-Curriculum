# Stage 5.9 Formula-Sub OOV Crash → Vocab Map v3 + Checkpoint Migration — 2026-07-05

## Symptom
MORPH seed (morph_math, MORPH-Math/dslh1bi8) crashed at global_step 617209 while
warming shards around stage 5.9.1. `CompactVocabOOVError`: full_id=21162 `ĠOld`,
34289 `ĠFed` outside `data/vocab_map/v2`. The loader worker died on the OOV, then
the main thread hit `Data loading timeout after 300.0s` (secondary symptom, not
the cause).

## Root cause (two compounding gaps in the stale v2 map)
1. **Algebra letter-triple tail (the actual crash).** `formula_substitution.py`
   (5.9.x) renders formulas with implicit multiplication and RANDOM pool
   variables: `{V}={l}{w}{h}` with `pick_variables` → question `$x = Gar$` for
   `x = G × a × r`. StarCoder2 BPE merges the 3-letter run into a rare single
   token (`ĠGar`, `ĠOld`, `ĠFed`). The map builder force-included singles +
   adjacent PAIRS (`algebra_symbol_token_ids`, built for 5.8's 2-symbol
   products), but 5.9 formulas concatenate up to 3 vars (verified max run = 3:
   `{V}={l}{w}{h}`, `{I}={P}{r}{t}`, `{PE}={m}{g}{h}`). Random assignment only
   occasionally hits an uncovered triple → survived 617k steps then OOV'd.
2. **Stale map vs stage 6.** v2 was built at git sha `ebad56e` (2026-07-03),
   BEFORE ~10 commits adding the stage-6 "rounded closure" generators. Heavy scan
   found 97 distinct OOV tokens: 5.9 triples PLUS stage-6 question-slug words
   (`grouping`, `quotient-log`, `unlike-radicals`…) and notation (`}=` @47k in
   6.10.x, `|<`,`|>`,`|-`). All legit, all in QUESTIONS (scratchpads verified
   pure-symbol). The run would have crashed through all of stage 6 regardless.

`ĠGar` etc: `Ġ` = byte-level BPE space marker (byte 32 → chr(288) = U+0120), i.e.
" Gar" after "= ". Cosmetic; decodes to a real leading space.

## Decision (the maintainer)
Keep the `x = Gar` implicit-concat notation (Fix A), NOT the `·`-separator (Fix B).
Rationale: the compact map is a MASK over full StarCoder2 (49,169); the endgame
(NLP continue-pretrain) unmasks it all anyway. Teaching the model to unpack a
BPE-merged token (`ĠGar` → `G × a × r`) is transferable full-vocab skill, not
wasted memorization. Cost accepted: V_c ~doubles.

## Fix
- `scripts/build_vocab_map.py`:
  - `algebra_symbol_token_ids` generalized to enumerate products up to the max
    concatenation run auto-detected from the formula bank (`_max_var_concat_run`,
    =3 today), batched (~638k strings → 9,839 ids, 4.6s). LOUD build-time assert
    if any formula ever exceeds the enumerated depth (fail at build, not 600k
    steps in).
  - `--preserve <dir>` force-includes every token of a prior map → new map is a
    strict SUPERSET (trained embeddings stay valid). Hard superset check aborts
    the build if any preserved token is dropped.
- Rebuilt `data/vocab_map/v3` (`-n 1500 --preserve data/vocab_map/v2`):
  V_c 6373 → **13281** (+6908: ~483 real stage-6 tokens observed, ~6425
  forced-only triple tail). Strict superset of v2, coverage_mass 1.0.
- **Verified 0 OOV over 2,430,000 samples**, stages 2-6, 2 seeds unseen by build.

## Checkpoint migration (v2→v3 compact space)
`final_step_617209.pt` → `final_step_617209_v3map.pt`. Compact ids are assigned by
ascending full-id, so v3 shifts them — a naive slice-copy resize (which
`professor_forcing.load_checkpoint` does on shape-mismatch) would MISALIGN every
token above the first inserted id. Instead: full-id scatter via
`models/morph_seed/vocab_expand.scatter_vocab_tables`.
- 5 vocab tables (`euc_embed` [tied LM head], `lor_embed`, 3× `value_embed_tables`)
  and their AdamW moments (`exp_avg`/`exp_avg_sq`) scattered by remap
  `v3_f2c[v2_c2f]`; new rows fresh-init (weights) / zero (moments); `step`
  preserved. Backbone + discriminator (no vocab params) verbatim.
- Architecture validated by clean-loading the original into a V2 twin first.
- **Function-preservation gate: max|logit_v3[:,shared] − logit_v2| = 0.000e+00**
  (bit-exact on shared math tokens). Model 42.7M → 56.9M params (+14.2M vocab).
- Resume-path simulated: fresh V3 model + AdamW load the migrated ckpt with 0
  missing/0 unexpected, optimizer loads without fresh-fallback.

## Resume
Config now points at v3. Resume from the migrated ckpt at the crash stage:
```
./.venv/bin/python src/train_olympiad.py --run morph_math \
  --config configs/morph_seed_512_math.yaml --model morph_seed \
  --eval-every 400 --sample-every 800 --no-professor-forcing --no-lookback 1 \
  --resume checkpoints/morph_seed_512_math/final_step_617209_v3map.pt \
  --start-stage 5.9.1
```
UNVERIFIED: no live GPU training step / eval run yet (CPU load + bit-exact logits
only). Nothing committed to git. Scripts in scratchpad: migrate_ckpt.py,
verify_resume.py, scan_oov_full.py, verify_v3_closure.py.

## Follow-on: CUDA OOM at cross_entropy (vocab doubling) → chunked weighted CE
Resume then OOM'd at `_compute_weighted_nll_loss` → `F.cross_entropy` (5090,
1.46 GB short). Cause = the same V doubling: logits `[B*T, V]` fp32 log_softmax +
softmax is O(B*T*V); `[32768,13281]` ≈ 3.5 GB, and ~13 GB at full 49,169 vocab —
no batch size saves that. Fix (professor_forcing.py): `_ChunkedWeightedCE`
autograd Function streams the vocab in row-tiles with a hand-written backward
(recomputes each tile's softmax; nothing `[N,V]` retained). Peak O(chunk·V) fwd
AND bwd. Config `ce_chunk_elems` (default 48M elems, auto-scales rows as V grows;
0=single tile). Only the active non-sharp weighted path rerouted; sharp untouched.
Verified: vs reference F.cross_entropy weighted mean, fp32 loss Δ=0 / grad rel
1e-7 (bit-exact up to reduction order), bf16 within rounding; method-level
loss+grad+stats match; real-size `[32768,13281]` peak 3.62→2.45 GB (−1.16 GB,
32%, failing 1.46 GB alloc eliminated); 58 training tests pass. Current-run margin
is tight (~0.8 GB) — pair with `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`.
Tests: scratchpad/test_chunked_ce.py, test_integration_mem.py. See
[[morph-chunked-weighted-ce]].
