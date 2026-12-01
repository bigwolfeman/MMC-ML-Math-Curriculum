# Perf Pit Stop 2 — MORPH seed is fusion-bound, not launch-bound (2026-07-01)

Follow-up to pit stop 1 (config-precedence bug → 490 samples/s in-harness).
The maintainer: "we are still leaving a huge amount of performance on the table. 7 step/s
at this size is honestly embarrassing."

## Diagnosis chain (12M seed, batch 64 × seq 256, 5090, clean GPU)

1. **Not dispatch-bound in a clean process.** Eager wall 90.8 ms/step, GPU busy
   89.4 ms → dispatch gap only 1.3 ms. Manual full-step CUDA-graph capture
   (fwd+CE+bwd in one graph, fused AdamW outside) *works* — no sync/dynamic-shape
   blockers at n_core=0, weights train through replay — but gains nothing
   (89.8 ms). The GIL-starvation gap is an *in-harness* phenomenon only.
2. **The GPU time is elementwise soup.** 7,979 CUDA kernels/step, mean 11.2 µs.
   cutlass GEMMs total ~14 ms of 89 ms; the rest is unfused fp32 adds (×355),
   bf16 copies (×848), direct copies (×708), binary functors, reductions —
   memory-roundtrip + per-kernel overhead. ~13 TFLOPS achieved of ~210.
   Eager activation footprint ~7.5 GiB (autograd saves every intermediate).
3. **Fusion is the only lever → torch.compile.** The old "inductor fp64 bug" is
   actually MORPH's custom Triton **window-attention kernel**: dynamo traces into
   it and inductor's re-precompile feeds `tl.dot` an fp64 operand
   ("Both operands must be same dtype. Got fp64 and fp32",
   fused_window_attention.py). CSA/HCA fused paths were already falling back to
   reference via `force_eager()` (use_kernels=false) — but the window path only
   checks `DISABLE_FUSED_KERNELS`, **ignoring force_eager** (MORPH gating
   inconsistency, attention.py:37 vs 442; upstream nit for the maintainer).

## Results (clean GPU, batch 64 × seq 256)

| Variant | ms/step | samples/s | peak mem |
|---|---|---|---|
| eager + fused window Triton kernel (prior state) | 90.8 | 705 | ~7.5 GiB |
| eager, in-harness (GIL-starved) | ~131 | 490 | — |
| full-step CUDA graph | 89.8 | 712 | — |
| DISABLE_FUSED + compile default | 41.5 | 1,543 | 5.0 GiB |
| DISABLE_FUSED + compile, fence-triton variant | 52.6 | 1,217 | 5.9 GiB |
| DISABLE_FUSED + compile reduce-overhead | 41.3 | 1,551 | 4.9 GiB |
| **DISABLE_FUSED + compile max-autotune** | **29.8** | **2,147** | 4.8 GiB |

- Batch 256 compiled: 1,577 samples/s — same ceiling as 64. Batch stays 64.
- All variants produce identical first-step loss (8.688) — reference path is
  numerically equivalent modulo fp reorder.
- max-autotune one-time compile ~220 s, inductor-cached afterwards.

## Changes shipped

- `src/models/morph_seed/morph_seed_wrapper.py`: sets
  `DISABLE_FUSED_KERNELS=1` **before** morph imports (env is read at import
  time by attention/norms/fused_ops; process-global, documented). Compiled
  routing now gated on `self.training AND torch.is_grad_enabled() AND
  input_ids.is_cuda` — generate/debug-gen/eval (no_grad, per-token shapes)
  and CPU-tensor forwards can never trigger recompiles.
- `src/models/morph_seed/morph_seed_config.py`: `compile_mode` default
  `"off"` → `"max-autotune"` (with the measurement table in the comment).
- `tests/models/test_morph_seed.py`: `compile_mode="off"` in tiny_config +
  the two direct seed-dims constructions (a CPU-tensor training forward on a
  CUDA machine otherwise hits a *different* inductor CPU-backend assertion).
- `configs/morph_seed_20m.yaml`: documented compile_mode + the env-var note.

Verification: `pytest tests/models/test_morph_seed.py tests/growth/ tests/vocab/ -q`
→ **100 passed, 2 xpassed** in 6.45s.

## Run consequences

- P1-v2 killed at step ~2100 (loss 0.0000 on 2.1, nothing checkpointed —
  save_every=10000) and relaunched as **P1-v3** (`logs/morph_seed_p1_v3.log`)
  with the compiled path. Monitor bcd2egyap.
- NOT verified yet at write time: in-harness steps/s of v3 (compile window
  still open). Expectation ~30-45 ms/step → 22-33 steps/s.
- Numerics note for P2: seed now trains AND evals on the pure reference
  window-attention path (env var), where P1-v2 and the earlier G-gate runs
  used the fused Triton window kernel. Transplant verify runs in-process with
  the same env var → self-consistent. Deltas vs MORPH-harness fused kernels
  are fp-reorder level; the G-gates quantify them at transplant time.

## The maintainer's broader question (frustration with MORPH compile overhead)

The architecture is not intrinsically slow — it's eager-PyTorch-hostile at
small dims: ~8k tiny kernels/step means kernel overhead and HBM roundtrips
dominate when each kernel carries d=256-sized math. At d=2048 the same launch
count carries 64× the FLOPs and amortizes. Compiled, the 12M seed hits 3× and
the same recipe (compile the training forward, keep custom kernels out of the
traced region or fix their dynamo interaction) should transfer to MORPH-main.
The fp64 window-kernel fix upstream would let MORPH-main compile too.
