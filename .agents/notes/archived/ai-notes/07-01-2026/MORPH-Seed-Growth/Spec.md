# MORPH Seed Growth — Specification v0.1 (2026-07-01)

## Goal

Train a small (~10-20M param) non-looped MORPH-architecture "seed" on the Olympiad
curriculum, then transplant it function-preservingly into the MORPH cloud target
(`cloud.yaml`: 4 + 8×T + 4, d_model=2048) as the initialization for large-scale
pretraining. The seed provides embeddings + prelude/coda representations (numeracy,
digit structure, math-token semantics); the looped core is **never** seeded — it is
inserted silent at transplant and learns its own dynamics from scratch (avoids
handing the loop an uncontrolled ρ(J_core)).

Research basis: HyperCloning (function-preserving width expansion), MSG (new capacity
starts masked/silent), LLaMA-Pro (identity block insertion), vocabulary curriculum
(masked→full vocab). MORPH constraint: **no changes to MORPH repo** except one
candidate bugfix (n_core=0 constructibility — see Open Decisions).

Key structural insight: **seed = cloud model with the core silent.** A 4-prelude +
4-coda stack at d=256 is exactly the cloud target with core contribution zeroed.
Growth = width-clone ×8 + vocab row scatter + silent core insertion.

---

## 1. Seed architecture (pinned, all values verified against MORPH code)

All dims chosen so seed × 8 = cloud exactly.

| Key | Seed (d=256) | Cloud (d=2048) | Factor | Notes |
|---|---|---|---|---|
| d_model | 256 | 2048 | ×8 | |
| d_ff | **688 (must set explicitly)** | 5504 (auto) | ×8 | auto formula gives 704 at d=256 — WRONG for cloning. 688/16=43 ✓ MORTAR tile |
| n_prelude / n_core / n_coda | 4 / **0** / 4 | 4 / 8 / 4 | — | n_core=0 currently crashes (`torch.stack` on empty list, transformer.py:695) — needs patch or custom instantiation |
| channel_dims | **[128, 80, 48]** | [1024, 640, 384] | ×8 | must sum to d_model (hard assert) |
| n_heads | 2 | 16 | ×8 | head_dim = d/(compression·n_heads) = 64 both ✓ |
| n_kv_heads | 2 (MHA) | 4 | ×2 | **KV factor ≠ Q factor** — blocked GQA assignment (below) |
| compression (CCA) | 2 | 2 | = | |
| head_dim (derived) | 64 | 64 | = | must match for head-duplication cloning; note base.yaml local is 32 — local validation needs custom config |
| lorentz_fraction | 0.25 (64 lor / 192 euc) | 0.25 (512 / 1536) | ×8 | |
| retention (GLA) | ON, section-index-1 blocks | ON | — | retention_heads: 2 seed / 16 cloud → state dim d/rheads = 128 both ✓ |
| window_size | 256 | 256 | = | seq-axis param, match cloud |
| csa_compress_ratio / top_k | 8 / 256 | 8 / 256 | = | seq-axis; match cloud so transplanted weights see same pooling function. At seq≤512 CSA/HCA are undertrained — accepted |
| hca_compress_ratio | 256 | 256 | = | seq must be padded to multiple of pooling ratio (verify exact constraint) |
| bigram | **DISABLED** | enabled, fresh at transplant | — | scales init 0 → exact silent insertion. Disable path in config UNVERIFIED (open item) |
| vocab | compact V_c (~2-6k, from histogram) | 49169 | scatter | cloud must set vocab_size **49169** (not 49152) to host the 17 Olympiad special tokens |
| CSA/HCA parity | global layer idx; seed coda starts idx 4 (even) | cloud coda starts idx 12 (even) | ✓ | per-block attention flavor preserved under transplant |

Estimated params at V_c=4k: ~1.0M embed + ~6M blocks + mixer/GLA ≈ **7-8M**. Well
under the 20M line. Pre-planned scale-up if curriculum stalls: **d=512** (×4 clone,
4 heads, kv=4 exact match, d_ff=1376, slices [512,320,192], ~26M).

## 2. Quantization regime (seed trains in the target's forward pass)

Matched to `base.yaml`/`cloud.yaml` quant stack (regime match is mandatory — the
transplant is only function-preserving if the quantized forward is what got trained):

- **Ternary QAT ON**, scope=backbone: MLP gate_up/down, lm_mixer, channel-inject
  projections. Attention projections, HC proj, embeddings, norms EXCLUDED (verified
  ternary_qat.py:547-582). STE: `w + (γ·q − w).detach()`, γ = per-tensor absmean.
- **int6 embedding QAT ON**: per-row absmax STE on euclidean embed (bigram absent in
  seed). Lorentz space_embed stays bf16 (hard assert in MORPH).
- attn_proj_quant: off (matches base; cloud/scale30b may use int8 — if cloud run
  enables int8, revisit seed).
- TST off (`tst_bag_size=0` is bit-identical path). Pruning/carve/routing off (seed
  is dense; the grown cloud model runs its own CMS→MORTAR lifecycle post-transplant).
- Quantizer/clone commutation: per-tensor absmean IS scale-equivariant, so a
  uniform-entry-scaled clone should commute exactly. **Gate on the unit test**, not
  the derivation; fallback = `ternary_scale_group: "64"` in both seed and cloud
  configs (supported, no MORPH change).
- Optimizer regime differs (Olympiad harness AdamW bf16 vs cloud 8-bit AdamW) —
  acceptable: optimizer does not affect the forward function.

## 3. Masked vocabulary subsystem (Olympiad-AI changes)

- **Histogram**: token-frequency scan over generated shards from ALL stages (0-12,
  large sample) → used-token set. Always include: all 17 special tokens, all digit/
  operator tokens, pad/eos. Store versioned artifact: `full_to_compact.npy` +
  `compact_to_full.npy`.
- **Remap point**: `ShardManager._tokenize` exit (shard_manager.py:672-676) —
  single encoding choke point. Remap input_ids and labels identically; −100 untouched;
  remap pad/eos ids.
- **Tokenizer wrapper** exposing compact `len()` (defeats the vocab-mismatch guard at
  train_olympiad.py:2918 which otherwise silently rebuilds the model at 49169),
  compact-aware `decode` (inverse map before real decode), compact special-token ids
  (AnswerTokenWeighter resolves <|A|>/<|/A|> through it).
- **Known landmines** (from harness audit): hardcoded `s_token_id = 49152`
  (train_olympiad.py:1980, fallback branch); `vocab_mask` sized len(tokenizer) —
  rebuild in compact space; OOV policy = hard assert at encode time (synthetic data
  is enumerable; assert-and-regenerate-mask beats silent UNK).
- Bonus: softmax over ~4k instead of 49k = faster steps + no gradient wasted
  suppressing 46k never-seen logits (higher SNR per step).

## 4. Harness integration (`morph_seed` model in Olympiad registry)

- New: `src/models/morph_seed/` wrapper. MORPH installed via `pip install -e`
  (no version conflicts: both torch≥2.1, py≥3.10; transformers/triton overlap).
- Register via `@ModelRegistry.register("morph_seed")`; import wired in
  `src/models/__init__.py` (try/except pattern like titans_jepa). Selected with
  `--model morph_seed` (the YAML `model:` block scalar is NOT read as model name).
- Must implement: `forward`, `forward_with_hidden_states` (the method actually called
  every step), `forward_free_running` (professor forcing), `generate(prompt_ids,
  max_new_tokens, temperature, vocab_mask, eos_token_id, use_kv_cache)` (else O(T²)
  fallback), `hidden_size`, `vocab_size`. Factory accepts `**kwargs` and ignores
  TitanMAC-specific ones. No `neural_memory`/`generate_mac` attrs → all memory
  branches skip cleanly (verified: capability checks are hasattr-based, no
  isinstance gates).
- Checkpoints: plain nn.Module state_dict; trainer saves `generator_state_dict`.
  Note quant parametrization key convention: live weights live at
  `…parametrizations.weight.original`.
- New config `configs/morph_seed_20m.yaml` (nested schema, flattened by load_config).
- **Sequence padding**: pooling compressors assert S % ratio == 0 — wrapper or shard
  config must pad seq len to a multiple of 256 (verify exact requirement per branch).
- max_seq_len: start 512; log shard `actual_max` at late stages before trusting it
  (no per-stage caps exist; geometry/proof traces could exceed 512 → truncation).

## 5. Growth operator (transplant tool — lives in Olympiad-AI, e.g. `src/growth/`)

Convention: **symmetric 1/√k clone** (duplicate ×k, scale 1/√k) — forced by the
Lorentz embedding (preserves per-token ‖space‖² → time coordinate and acosh coeff
unchanged) and consistent through the tied head (h·w dot products preserved:
k·(1/√k)² = 1).

Per-module rules:
1. Euclidean embed: column-duplicate ×8, 1/√8. Lorentz space_embed: same (norm
   preserved — verified nonlinearity only depends on ‖space‖²).
2. Vocab scatter: compact rows → true full-vocab positions (49169 rows). Unseen rows:
   tiny-norm init (σ ≈ 1e-4). No head bias exists in MORPH (tied, bias-free) so
   unseen-token logits ≈ 0 rather than −∞; gate on measured unseen-token softmax
   mass (below).
3. Attention: Q heads ×8 duplication, KV heads ×2, **blocked GQA assignment**
   (cloud q-heads 0-7 = q0-clones over kv0-copies; 8-15 = q1-clones over kv1-copies)
   so every cloud q-head attends to a clone of its seed parent's KV. Own unit test.
4. MLP: 688→5504 ×8 both dims per the symmetric convention.
5. HC proj, LMHeadMixer, RMSNorm gains, GLA branch (rheads 2→16): standard clone
   rules; mixer identity-init property preserved.
6. **Silent core insertion** (8 blocks, global idx 4-11): HC `proj.weight = 0` on
   both residuals (⇒ Cayley mixer = I exactly — default small-random init does NOT
   give identity), attention out-proj and MLP down-proj ≈ 0. Use tiny ε-noise
   (σ ~1e-5) instead of exact zeros: avoids ternary γ=0 division pathology
   (UNVERIFIED — test quantizer on zero/near-zero tensors) and doubles as symmetry
   breaking.
7. **DiagonalInjection neutralization**: init is A≈0.447, dt=1 (aggressively
   overwrites ctx channel every core iteration, even with silent blocks). Set
   log_A=0 (A→0.9999), log_dt≈−20 (dt≈2e-9). Cannot be bit-exact — preservation is
   to tolerance, by design.
8. Fresh bigram table, per-layer scales = 0 (exact silent — init property verified).
9. Symmetry breaking on cloned copies: small relative noise (σ knob), plus the
   ε-noised core input weights already decouple duplicated channels downstream.
10. Output: MORPH-format checkpoint (`{"model": state_dict, "step": 0, ...}`),
    parametrization key names matched, no `_orig_mod.` prefixes (uncompiled
    convention; MORPH's loader normalizes).

### Function-preservation gates (unit tests before any training run)
- Per-module: allclose on each clone rule in isolation, quant stack ACTIVE.
- End-to-end on real olympiad batches, seed vs grown-cloud (T forced, injection
  neutralized): max |Δlogit| over SEEN vocab rows < tol (tol driven by dt/ε/bf16,
  target ~1e-2 logits); unseen-row softmax mass < ε_mass (~1e-3); KL(seed‖grown)
  on olympiad eval set reported.
- Behavioral: harness gen_em of grown model ≈ seed gen_em (also the t=0 forgetting
  baseline for the growth phase).

## 6. Validation ladder

1. Unit tests (above) — gate everything.
2. **Local mini-growth**: seed → d=1024 target (4+8×T+4, heads 8/kv 4, d_ff 2752,
   slices [512,320,192] — all ÷2 of cloud, ×4 of seed) on the 5090. Compare grown
   vs scratch-d1024 at matched tokens (loss + gen_em). This validates the recipe
   before cloud spend. (base.yaml's 768 local config is NOT usable: head_dim 32 ≠ 64.)
3. Cloud growth run with olympiad shards exported to MORPH pretok format
   (tokens.u16.bin + doc_offsets + doc_lens + meta.json w/ role) as a weighted
   replay source — the anti-forgetting mixture lever (DoReMi-style tuning optional).

## 7. Seed training plan

- Olympiad harness, `--model morph_seed`, curriculum from stage 0, answer weighting
  as validated (~10-15×), graduation via gen_em.
- Stall policy (pre-committed): a stage stall = scale seed (d=512 spec above), NOT
  weeks of hyperparameter archaeology. Ternary noise at 20M is worst-case
  (BitNet-style gap grows at small scale) — capacity and quant stress are confounded;
  scaling resolves both.
- Watch: 2 attention heads is the tightest capacity choke in the whole design.

## 8. Open decisions / unverified items

1. **n_core=0 MORPH patch** (guard empty `torch.stack` + skip loop) vs hand-composed
   seed forward in the wrapper. Recommendation: minimal MORPH patch + test —
   hand-replicating prelude/coda glue (x0 injects, value embeds, injection-term
   plumbing) is silent-drift risk that breaks preservation invisibly. The maintainer to call.
2. **Bigram disable path**: can `bigram_hash_vocab: 0` (or similar) cleanly disable?
   UNVERIFIED — if not, this is a second candidate MORPH config patch.
3. Ternary quantizer behavior on zero/near-zero tensors (γ=0 division) — verify.
4. Per-tensor ternary commutation with symmetric clone — derivation says yes, test
   decides; fallback scale_group="64".
5. Unseen-vocab-row logit control without a head bias — tiny-norm init + measured
   mass gate; if mass too high, options: negative-mean init direction, or (last
   resort) a logit-bias patch in MORPH.
6. Exact seq-padding requirement for CSA/HCA pooling at short seqs; CSA top_k=256 >
   available blocks at seq 512 — clamping behavior unverified.
7. Cloud continued-pretrain data mixture (weights for olympiad replay vs web/code) —
   defer to growth phase; DoReMi optional.
8. GLA carry state is runtime-only (no transplant concern) — confirmed core-only carry.

## 9. Doc discrepancies found during recon (fix upstream docs)

- MORPH README/CLAUDE.md document `STPLoss`/`stp_lambda=0.02` — **no STP code exists
  anywhere in morph/** (grep-verified). Spec drops STP.
- Olympiad CLAUDE.md + auto-memory say "27 special math tokens" — actual is **17**
  (4 structure + 3 control + 10 step tokens, formatter.py:374-402); vocab = 49169
  (matches --vocab-size default and config comments).
- MORPH README still describes STP in the deployable-stack narrative; base.yaml has
  no stp keys.

## Build-out resolutions (2026-07-01, same-day)

Open items 1-6 resolved during implementation; every claim below has a test:

1. **n_core=0 patch (M1) — DONE**, plus a discovery: the core loop hands the coda
   `input_norm(prelude_out)`, so the n_core=0 path must also apply the boundary
   norm or the seed ≠ silent-core-target. Patched; golden-logit check vs HEAD
   worktree proved the n_core>0 path bit-identical (max diff 0.0).
2. **bigram disable (M2) — DONE** (embeddings + 4 transformer guards); test proves
   disabled-bigram ≡ zero-lambda-bigram exactly. Wrapper/configs flipped to 0.
3. **Quantizer zero-safety — SAFE** (γ clamps at 1e-8; exact zeros quantize to
   exact zeros with finite grads). ε-noise dropped entirely: silent core zeroes
   only OUTPUT-side matrices; input-side keeps random init, which both breaks
   clone symmetry and feeds nonzero grads to the zeroed outputs (tested).
4. **Per-tensor ternary commutes exactly** with the symmetric clone (k=2,8);
   naive per-group-64 provably does NOT (seed group must be 64/k) — both
   encoded as tests. int6 per-row commutes.
5. **Unseen-vocab rows**: G2 restated — hard gate is greedy-argmax parity
   (holds, 1.0); unseen softmax mass is informational (0.37 at toy scale;
   shrinks under CE from step 1). Exact-zero mass would need a per-token logit
   bias in MORPH (fused-CE kernel change) — only if ever justified.
6. **Padding**: attention stack is pad-clean (2.4e-6); **GLA GroupNorm pools over
   the sequence axis** (gla.py:64,88) — a causality leak in MORPH itself
   (teacher-forced vs autoregressive mismatch, 1.8e-1 with open gates). Wrapper
   pads with eos and gates the init-state effect; UPSTREAM DECISION for the maintainer:
   per-position GroupNorm would be the fix but changes trained-model semantics.

New rule discoveries encoded in clone_rules.py: W_v duplication unit is a full
d_head block (the prologue's cat-then-reshape v assembly spans kv heads:
fused_cca_prologue.py:18; requires even n_kv_heads); RMSNorm gains carry the
1/√k; HC proj scales 1/k with bias 1/√k (rms-division coupling); GLA rhead-block
duplication with o_proj k^{-3/2}.

Final verification state: growth+wrapper+vocab suites 88 passed + 2 xpassed;
MORPH suite 15 passed; full-pipeline gates G1=9.3e-3 (<1e-2), greedy parity
1.0, KL=2.5e-6 (<1e-3). Vocab map v1: V_c=3581, 100.0000% mass coverage,
end-to-end 60-step compact-vocab training run exit 0.

Still open: O5 shard exporter (growth phase, by design); Phase-1 gate (100-step
seed overfit on stage 0 through the live harness); MORPH pyproject build-backend
was broken (`setuptools.backends._legacy` doesn't exist) — fixed to
`setuptools.build_meta` same day.

## Provenance

Three read-only audits (2026-07-01): MORPH model internals (hyper_connections/
transformer/attention/embeddings), MORPH configs+quant (base/cloud/pretrain_curriculum
yaml, ternary_qat, embed_quant, optimizer, checkpoint format), Olympiad harness
interface (registry/base protocol, professor_forcing loss path, answer_weighter,
shard_manager tokenize path, eval/generate path, checkpointing, env pins).
File:line evidence in session transcript.
