# MORPH Full-Stack Performance Workup (2026-07-02)

Context: the seed→MORPH forgetting run looked "sparse" on GPU and appeared to die at eval.
The maintainer called for a full-stack performance resolution instead of metric-deletion workarounds.
Everything below is measured on the 5090, d768 prelude-only seed, mb32 seq512, bf16 autocast.

## What was actually wrong (evidence-ranked)

1. **`fused_cca_conv` grouped kernels ran fp32 SIMT, no tensor cores** (MORPH repo,
   `morph/kernels/triton/fused_cca_conv.py`). `tl.load(...).to(tl.float32)` +
   `tl.dot(..., allow_tf32=False)` = pure CUDA-core FMA with a [64,128] fp32 accumulator
   → register spills at CG=64. Measured **3.56 ms/call** at the seed shape [32,384,512]
   (28ms fwd + ~40ms bwd per step; the #1 kernel in the whole profile).
   **Fix:** native bf16 loads + `tl.dot(a, b, acc)` (TC, fp32 accumulate) in `_gp_fwd`,
   `_gp_bwd_dx`, `_gp_bwd_dw`. → **0.112 ms fwd (32×)**, fwd+bwd 0.413ms (4.9× faster than
   cuDNN). Parity: built-in gate ALL PASS **bit-exact** (fwd_max=0.0, grad cos 1.0000), plus
   new CG=64 checks at seed AND cloud [8,1024,4096] shapes.
   ⚠ **CG=64 = latent/n_heads holds for the d2048 cloud config too — every long-running
   MORPH run has been paying this spill tax.** (At cloud shape: fwd+bwd 2.2ms vs cuDNN 10.9.)

2. **Odd vocab 49169 halves every LM-head GEMM** (49152 + 17 olympiad specials).
   Measured raw: [16384,768]@[768,V]: V=49169 → **94.7 TFLOPS**; V=49152/49216/49280 →
   **~195-203 TFLOPS**. Fix in `morph/model/fused_ce.py`: `_pad_vocab()` zero-pads the head
   to the next multiple of 128 for all three GEMMs, masks pad logits to `finfo.min` before
   lse/softmax (pad prob exactly 0), slices `grad_w[:V]`. **Exact math** — parity gate
   extended with odd-V single-hot + MCE(K=6) cases: fp32 loss_rel ~8e-8, grad cos 1.000000.
   CE fwd+grads 70→59ms; with `ce_chunk_size` 1024→8192 (fewer grad_w fp32 accumulate
   passes + launches) → **51ms**.

3. **"Dead at eval" was never real.** Runs never died on their own: stdout **block
   buffering** held step/VAL prints for many minutes (log looked frozen while GPU trained at
   87-100%), plus one pgrep race. `val_loader`'s `ds.skip(50_000)` measured **1s** (38k
   docs/s), evals complete, ~2GB ckpt saves cause bounded 30-60s hiccups. Fix: `flush=True`
   on step/VAL prints + `PYTHONUNBUFFERED=1` at launch. **val-ppl tracking unchanged.**

4. **compile=true vs false: a wash (retraction).** Fresh A/B post-fixes at 400 steps:
   3.18 vs 3.19 sps, identical loss to 3 decimals, only 3 bounded recompiles
   (ternary-parametrization type-id guards). The earlier "compile → 7% util" claim was
   confounded (sampled during an eval/ckpt stall). Policy: compile **off** at seed scale
   (no win, slower startup), **on** for cloud/base where validated. The
   `load_weights_only` `._orig_mod.` both-sides canonicalization (fixed earlier today)
   makes compile **safe** with `init_from` either way.

5. **HDD memmap starvation — the recurring "goes sparse" disease.** `the HDD volume` is a
   spinning HDD (`/dev/sdb2`, rotational=1) and the 21GB OWT `tokens.u16.bin` was memmap'd
   from it. Diagnosis: main thread D-state in `folio_wait_bit`, **683 majflt/10s** ≈ 68 HDD
   seeks/s ≈ 80% of wall blocked on 4KB page-ins (invisible to `read_bytes` — mmap faults
   count as majflt, not read()). Runs start fast on warm page cache, decay as the shuffled
   doc order goes cold (5.3 → 2.2 sps by step 1600), and demand-paging 21GB at 4KB/fault
   would take ~21h to warm — it never recovers. **Fix: shard copied to NVMe**
   (`Olympiad-AI/data/pretok_local/owt`, gitignored) and the `morph_pretok_transition/owt`
   symlink re-pointed; run checkpoint dir also symlinked to NVMe (2GB torch.save was
   stalling 13-20s per save on HDD). Verified: sps stable/rising 4.6→5.0 through step 2200
   across 3 evals + ckpt. **Rule: never memmap training data from the HDD volume.**

## Net result
- Model step (fwd+bwd, standalone): **256 → 162 ms (1.58×)**.
- In-loop: ~3.2 sps at mb32 (10k-step forgetting run ≈ 52 min).
- nvidia-smi "100% util" was never a health signal here — it reads busy for spilled/SIMT
  kernels just as happily as for tensor-core ones. Profile kernels, not util.

## Follow-ups (documented, not landed)
- **Liger-style one-pass linear-CE Triton kernel**: online-softmax fused with the head GEMM;
  the remaining ~30ms of CE fp32 elementwise traffic → est. ~20ms/step back.
- **fused_gla DH=128**: 7·DH² smem > 5090's 101376B → currently auto-falls back to the
  parity-identical eager `_chunked` (gla.py guard). Tiling the DV dim in the kernel → ~9ms/step.
- **Train-loop overhead ~90-150ms/step** beyond model fwd+bwd (optimizer/clip/data/.to/
  logging) — unattributed; profile the loop in-situ next.
- **Eval/gen full-logits path** (`embed.attend`) still pays the misaligned [768,49169] GEMM
  (12.9ms per call) — pad there too if gen_every gets used.
- Synchronous 2GB torch.save every 1000 steps (30-60s) — consider async/thread offload.

## Where things live
- MORPH changes (uncommitted, the maintainer commits MORPH): `morph/kernels/triton/fused_cca_conv.py`,
  `morph/model/fused_ce.py`, `morph/model/gla.py` (DH smem fallback), `morph/training/train.py`
  (load_weights_only both-sides `._orig_mod.`, TST-switch keeps curriculum loader, flush).
- Run config: `morph/configs/forget_olympiad_seed768.yaml` (kernels on, compile off,
  ce_chunk 8192, ternary+int6, TST 6@0.3, blend olympiad 0.2 / owt 0.8).
- Forgetting run: wandb `os9m8gsh`; baseline math gen_em of the loaded seed = **0.78**
  (100/128 holdout, eval_math_checkpoint.py) — the curve's y-axis anchor.
