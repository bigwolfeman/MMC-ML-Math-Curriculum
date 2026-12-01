# MORPH Seed Growth — Implementation Change Spec v0.1 (2026-07-01)

Companion to `Spec.md` (architecture/design). This file enumerates every change to
both repos: files, signatures, config keys, tests, and ordering. MORPH changes are
deliberately minimal (2 small functional patches + doc rot); everything else lives
in Olympiad-AI.

---

## Part A — MORPH changes (minimal)

### M1. `n_core=0` constructibility patch
**File:** `morph/model/transformer.py`
**Problem:** `_forward_single` builds `x0_core_terms = torch.stack([...for i in range(n_core)])`
(~line 693-695) → RuntimeError on empty list. Loop machinery (depth sampling,
active-set) always runs.
**Change:**
- Guard the core-terms hoist and the entire core-loop section behind `if self.cfg.n_core > 0:`.
- `_sample_depths` untouched (never called when guarded).
- `input_norm` + `DiagonalInjection` construction left as-is (unused params at
  n_core=0 — harmless, and keeps the diff tiny).
**Test (new):** `tests/test_n_core_zero.py`
- Construct MORPHConfig(n_core=0, small dims), forward with and without labels,
  backward; assert loss finite, logits shape, no NaN.
- Assert param groups exclude nothing unexpectedly (state_dict round-trip).
**Risk:** none to existing behavior (guard is a no-op when n_core>0). Verify with
existing test suite: `pytest tests/`.

### M2. `bigram_hash_vocab=0` disables bigram
**Files:** `morph/model/embeddings.py`, `morph/model/transformer.py`
**Problem:** `BigramEmbedding` is always constructed (12.6M params at hash_vocab=49152
regardless of real vocab — it's a hash space); `get_bigram()` is called
unconditionally in `_forward_single` (lines ~637/648) and injected per-layer.
hash `% 0` would crash; there is no disable path. For an ~8M seed this is 12.6M dead
params + wasted per-layer FLOPs (lambdas init 0 makes it function-silent but not free).
**Change:**
- `MORPHEmbedding.__init__`: `if bigram_hash_vocab > 0:` construct, else `self.bigram = None`.
- `MORPHEmbedding.get_bigram()`: return `None` when disabled.
- `_forward_single` + `_build_injection_term`: tolerate `bigram_emb=None` (skip the
  inject term component). TST bagging branch (line ~637) also guarded.
**Test (new):** `tests/test_bigram_disable.py` — construct with 0, forward/backward,
assert no `bigram` params in state_dict; construct with >0, assert unchanged behavior
(golden logits vs current code on fixed seed).
**Transplant note:** growth adds a fresh 49152-hash table with per-layer lambdas=0 —
exact silent insertion (lambda-zero init verified, embeddings.py:198).

### M3. Doc rot (in flight — subagent)
README.md, CLAUDE.md, docs/, stale code comments. STP/prediction.py phantom,
stale structure trees, deprecation narration, base.yaml number drift
(carve@20000/route@21000 prose vs 29000/30000 actual), command discrepancies.
Doc-only; report + uncommitted diff for review.

**That is the entire MORPH diff.** Everything below is Olympiad-AI.

---

## Part B — Olympiad-AI changes

### O1. `morph_seed` model package — `src/models/morph_seed/`

**`morph_seed_config.py`**
```python
@dataclass
class MorphSeedConfig:
    # pinned seed dims (Spec.md §1) — defaults ARE the seed
    d_model: int = 256
    d_ff: int = 688                    # MUST be explicit; MORPH auto gives 704
    n_prelude: int = 4
    n_coda: int = 4
    n_core: int = 0                    # requires M1
    channel_dims: tuple = (128, 80, 48)
    n_heads: int = 2
    n_kv_heads: int = 2
    compression: int = 2               # → head_dim 64 (matches cloud)
    lorentz_fraction: float = 0.25
    bigram_hash_vocab: int = 0         # requires M2
    window_size: int = 256
    csa_compress_ratio: int = 8
    csa_top_k: int = 256
    hca_compress_ratio: int = 256
    retention: bool = True             # GLA on, section-index-1
    retention_heads: int = 2           # state dim d/rheads = 128 (matches cloud)
    max_seq_len: int = 512
    vocab_size: int = 0                # filled from compact tokenizer at build
    # quant regime (matches cloud forward)
    ternary: bool = True
    ternary_scope: str = "backbone"
    ternary_scale_group: str = "tensor"   # flips to "64" if commutation test fails
    embed_quant: str = "int6"
    attn_proj_quant: str = "off"
    use_kernels: bool = False          # eager first; Triton path later if perf needs
    seq_pad_multiple: int = 256        # pad batches so pooled streams see whole seq
    def to_morph_config(self) -> "MORPHConfig": ...
```

**`morph_seed_wrapper.py`** — `MorphSeedWrapper(nn.Module)`:
- Holds a `MORPHTransformer` built from `MorphSeedConfig.to_morph_config()`, then
  applies MORPH's own quant passes: `apply_ternary_qat(...)`, `apply_embed_quant(...)`
  (imported from `morph.model.ternary_qat` / `embed_quant`, same call convention as
  MORPH `train.py:1086-1109` — read exact signatures at implementation time).
- `forward(input_ids, attention_mask=None, labels=None, **kw) -> dict`:
  pad input to `seq_pad_multiple` (and pad labels with -100), call
  `self.model(input_ids, labels=None, bag_size=0)`, slice logits back to true T,
  compute plain shifted CE when labels given (weighted loss is the trainer's job).
  Rationale: MORPH's fused-CE path returns `logits: None`; the Olympiad trainer
  requires full [B,T,V] logits (professor_forcing.py:663-667). At compact V (~4k)
  materializing logits is cheap — the fused kernel exists for V=49k.
- `forward_with_hidden_states(...)`: same, plus hidden [B,T,d] captured by a forward
  hook on `model.final_norm` (post-mixer, post-norm — the pre-head representation).
  Hook registered once in `__init__`; buffer cleared per call.
- `forward_free_running(seed_ids, seq_len, temperature, vocab_mask)`: sampling loop
  reusing `generate` internals (needed only if professor forcing enabled — implement
  as thin loop, correctness over speed).
- `generate(prompt_ids, max_new_tokens, temperature=0.0, vocab_mask=None,
  eos_token_id=None, use_kv_cache=True)`: v1 = full-reprocess greedy loop (no KV
  cache — MORPH's decode kernels are not wired here yet; at d=256/seq≤512 this is
  fast enough for eval cadence). `use_kv_cache` accepted and ignored, with an honest
  docstring. Perf follow-up ticket, not silent.
- Properties: `hidden_size` (=d_model), `vocab_size` (=compact V_c), `config`.
- NO `neural_memory` / `generate_mac` attrs → all TitanMAC branches skip (verified
  hasattr-gated).

**`__init__.py` + registration:** factory
`create_morph_seed(vocab_size, d_model=256, ..., device="cuda", **kwargs)`
registered via `@ModelRegistry.register("morph_seed")`; ignores TitanMAC kwargs
(window_size/n_persistent/use_block_sparse/memory_* — same pattern as blueberry).
Import wired into `src/models/__init__.py` behind try/except (mirrors titans_jepa
at :52-57) so a missing morph package degrades gracefully.

**Dependency:** `pip install -e <morph-repo>` into the Olympiad
env (torch≥2.1/py≥3.10 both sides — no conflicts). Document in requirements.txt as
a comment, NOT a hard dep (path install).

### O2. Masked vocabulary subsystem

**`scripts/build_vocab_map.py`** (new):
- Generates N problems per substage across ALL stages via GeneratorRegistry (reuse
  ShardManager's formatting path so tokenization is identical to training).
- Tokenizes with the full augmented tokenizer (49169), accumulates token histogram.
- Force-includes: all 17 special tokens, pad/eos/mask, all single-digit and digit-pair
  tokens, common operator/punct tokens (belt-and-suspenders beyond observation).
- Emits `data/vocab_map/v1/{full_to_compact.i32.npy, compact_to_full.i32.npy,
  meta.json}` (meta: V_c, coverage %, per-stage token counts, generator git sha,
  build args). Versioned dir — maps are immutable once a seed trains on them.
- Prints coverage report (tokens seen ≥1, ≥10; V_c estimate expected 2-6k).

**`src/olympiad_data/vocab/compact_tokenizer.py`** (new): `CompactTokenizer`
- Wraps the augmented base tokenizer + loaded maps.
- `__len__` → V_c (this is what defeats the model-recreate guard at
  train_olympiad.py:2918 — `effective_vocab_size = len(tokenizer)` at :1588).
- `__call__`/`encode` → full encode then remap; **hard assert on OOV-of-map** with a
  clear error naming the offending token (synthetic data is enumerable; silent UNK is
  banned). `-100` never remapped.
- `decode`/`batch_decode` → inverse-map then real decode.
- `get_vocab()` → compact-id vocab dict (AnswerTokenWeighter resolves <|A|>/<|/A|>
  through this, answer_weighter.py:85-89 — works unmodified).
- `pad_token_id`/`eos_token_id`/`convert_tokens_to_ids` → compact.
- `get_vocab_mask()` → compact-space mask (all-ones or tier-based if MaskedTokenizer
  semantics are kept; sized V_c).
- `offsets` passthrough: `return_offsets_mapping` is char-level → unaffected by remap
  (verified: span masking uses offsets, not ids).

**Integration diffs (small, enumerated):**
1. `src/train_olympiad.py` `create_curriculum_training_system` (~:1413-1470):
   if config key `vocab_map` set, wrap the augmented tokenizer in CompactTokenizer
   before it is handed to MaskedTokenizer/ShardManager. Single insertion point.
2. `src/train_olympiad.py:1980`: replace hardcoded `s_token_id = 49152` with
   tokenizer lookup of `<|S|>` (correct in both full and compact modes — a bugfix
   regardless of this project).
3. `ShardManager._tokenize`: NO change needed if CompactTokenizer wraps encode
   (ids arrive compact). Verify labels/-100 path and pad id sourcing (:366-372) pull
   from the wrapper.
4. Config key `vocab_map: data/vocab_map/v1` under `tokenizer:` block (flattens to
   `tokenizer_vocab_map` — read it accordingly in load_config consumers).

### O3. Growth package — `src/growth/`

**`clone_rules.py`** — pure functions, each `(seed_tensor, k, ...) -> target_tensor`,
symmetric 1/√k convention throughout:
- `clone_linear(W, k_out, k_in)` — general duplicate+rescale.
- `clone_embedding_cols(E, k)` — euclidean + lorentz space_embed (norm-preserving;
  same rule, verified nonlinearity depends only on ‖space‖²).
- `clone_attention(qkv_state, seed_cfg, tgt_cfg)` — Q-head ×8, KV-head ×2, blocked
  GQA assignment map `q_parent(i) = i // (n_heads_tgt // n_heads_seed)`,
  `kv_parent(g) = g // (n_kv_tgt // n_kv_seed)`; asserts every target q-group's kv
  is the clone of its q-parent's kv. CCA compressors, indexer, gates included.
- `clone_hc_proj(P, k)` — fused [Hpre|Hpost|Hres] map; preserves ≈identity property.
- `clone_rmsnorm(g, k)`, `clone_lm_mixer(W, k)` (identity-init preserved),
  `clone_gla(params, k)` (rheads 2→16, state dim 128 invariant).
- `scatter_vocab_rows(E_compact, compact_to_full, V_full, unseen_init_std=1e-4)`.

**`transplant.py`** — CLI: `python -m src.growth.transplant --seed-ckpt ... --seed-config
... --target-config cloud.yaml --vocab-map data/vocab_map/v1 --out cloud_init.pt
[--eps-core 1e-5] [--clone-noise 0.0]`
- Loads seed `generator_state_dict` (trainer format, professor_forcing.py:1215-1243),
  strips quant parametrization key names (`…parametrizations.weight.original` → live).
- Builds target key map from a freshly-instantiated cloud MORPHTransformer.
- Applies clone rules per module; inserts core blocks with HC proj.weight=0 exactly
  and attention-out/MLP-down at ε-noise (σ=eps-core — avoids ternary γ=0 pathology
  AND breaks clone symmetry); DiagonalInjection → log_A=0, log_dt=−20; fresh bigram
  (hash 49152, lambdas 0); vocab scatter to 49169 rows (target config must set
  vocab_size 49169).
- Writes MORPH-format ckpt `{"model": state_dict, "step": 0, "next_step": 0}` with
  post-parametrization key names, no `_orig_mod.` prefixes (MORPH's loader
  normalizes, train.py:308-326).

**`verify_transplant.py`** — the gates (run on real olympiad batches):
- G1 seen-logit fidelity: max |logit_grown − logit_seed| over compact rows < tol
  (target 1e-2; report the actual number, never just pass/fail).
- G2 unseen mass: softmax mass on non-compact rows < 1e-3 (report max over batch).
- G3 KL(seed‖grown) over compact support, mean/max.
- G4 gen_em parity: harness eval of grown model (via a `morph_cloud` eval wrapper —
  same wrapper class, cloud dims, full vocab) == seed gen_em ± noise. This is also
  the t=0 forgetting baseline for the growth phase.
- Grown model evaluated with core forced silent-config T (injection neutralized) —
  document that post-warmup drift is expected and G1-G3 only hold at t=0.

**`tests/growth/`** (pytest, tiny dims so CPU-fast):
- `test_clone_rules.py` — per-rule allclose at k=2 on random tensors + through real
  MORPH modules (construct small module pairs, load cloned weights, compare outputs).
- `test_quantizer_commutation.py` — ternary per-tensor absmean: quantize(clone(W))
  vs clone-convention-expected; PASS → keep scale_group=tensor; FAIL → flip both
  configs to "64" and re-run (decision recorded in test output, not silently).
- `test_quantizer_zero_safety.py` — ternary STE on exact-zero and ε-noise tensors;
  assert no NaN/inf in forward and backward. Determines minimum eps-core.
- `test_transplant_e2e.py` — seed(d=32-ish, 1+1 blocks) → target(×2, +core 2),
  gates G1-G3 at toy scale.
- `test_gqa_map.py` — blocked assignment correctness by brute-force attention
  comparison at tiny dims.

### O4. Configs
- `configs/morph_seed_20m.yaml` — nested schema (model: d_model 256, n_layers unused
  but present for harness, d_ff 688...; tokenizer: vocab_map; training/curriculum
  blocks per existing YAMLs). Model selected by `--model morph_seed` CLI (YAML
  `model:` scalar is NOT read as model name — verified load_config behavior).
- `configs/morph_seed_512.yaml` — the pre-committed stall response (d=512, heads 4,
  kv 4, d_ff 1376, slices [256,160,96], ×4 clone).
- MORPH-side run config for growth phase (`cloud_grown.yaml` overriding cloud.yaml
  with vocab_size: 49169 + init ckpt path) — lives with our run artifacts, not in
  MORPH's configs/ (keep MORPH clean).

### O5. Shard exporter (growth-phase, build later, spec now)
`scripts/export_morph_shards.py`: generated olympiad problems → MORPH pretok format
(`tokens.u16.bin` + `doc_offsets.i64.npy` + `doc_lens.i32.npy` + `meta.json` with
eos_id + role validated by morph source_roles). FULL-vocab ids (the cloud model is
full-vocab). Used as weighted replay source in cloud continued pretraining.

### O6. Local mini-growth validation config
d=1024 target (4+8×T+4, heads 8/kv 4, d_ff 2752, slices [512,320,192]) — exact ÷2
of cloud, ×4 of seed. Trains on 5090. Growth-recipe validation before cloud spend:
grown-from-seed vs scratch-d1024 at matched tokens (loss + gen_em + forgetting).

---

## Part C — Ordering & gates

```
Phase 0  M1 + M2 patches (+tests, run MORPH suite)     [MORPH, ~small diffs]
         O3 quantizer tests (zero-safety, commutation)  → pins eps-core & scale_group
Phase 1  O2 vocab map build + CompactTokenizer (+landmine fixes)
         O1 wrapper + O4 seed config
         Gate: 100-step overfit on stage 0, gen_em > 0, wandb run up
Phase 2  O3 clone_rules + transplant + verify (+tests)
         Gate: G1-G3 pass seed→d1024 AND seed→d2048-shape (CPU/small-batch ok)
Phase 3  Seed training run (curriculum from stage 0)
         Gate: graduation cadence; stall ⇒ morph_seed_512, not tuning archaeology
Phase 4  O6 mini-growth validation on 5090
         Gate: grown beats scratch at matched tokens; forgetting probe wired
Phase 5  O5 exporter + cloud run assembly
```

Parallel: M3 doc-rot (in flight). vlt thread push still broken (Vlt-Bridge FK bug) —
Ai-notes is the durable record until fixed.

## Part D — Explicitly NOT changing
- MORPH forward semantics, kernels, configs (beyond the two guards).
- Olympiad curriculum/generators/stages (data engine untouched by this workstream).
- No Hydra retrofit of train_olympiad.py in this pass (pre-existing argparse+YAML;
  wandb logging of full resolved config is already present and stays mandatory).
