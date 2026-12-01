# MORPH-side changes: window force_eager fix + Dynamo kernel fences (2026-07-02)

Branch (MORPH repo): `fix/window-force-eager-and-compile-fence` — UNCOMMITTED,
awaiting the maintainer's review. Follows up Perf-Pitstop-2-Compile.md.

## Why

The seed pit stop proved torch.compile is the throughput lever for eager MORPH
at small dims. Two MORPH-side facts blocked compiling MORPH *with kernels ON*:

1. **`use_kernels=False` lied for the window path.** Every fused entry point
   (cca_prologue/conv/hca/csa) leads with `if force_eager(): return reference`.
   `fused_window_attention` did NOT — it gated only on `_USE_FUSED_WINDOW`
   (import-time `DISABLE_FUSED_KERNELS` env, `attention.py:37`). So
   `set_force_eager(True)` (which `use_kernels=False` calls at build) left
   sliding-window attention on the Triton kernel.
2. **The custom Triton kernels break Dynamo.** Tracing INTO them either feeds
   `tl.dot` an fp64 operand ("Both operands must be same dtype. Got fp64 and
   fp32") or mis-launches (`launcher() missing 2 required positional args`).
   This is why MORPH-main only ever compiled `layer.mlp` and left attention
   eager (`train.py:1143`).

## What changed (8 files, +104/-17)

- **`fused_window_attention.py`**: honour `force_eager()` (falls back to the
  reference), and route the kernel branch through a `@torch.compiler.disable`
  `_window_kernel_dispatch`.
- **`attention.py`**: import `force_eager`; `_window_attn` now
  `if _USE_FUSED_WINDOW and not force_eager()`.
- **`fused_hyper_connection.py`**: `@torch.compiler.disable` dispatchers for
  `hc_pre` / `hc_post` / `hc_pre_map` (the N==4 vs generic branch moved into the
  fenced dispatcher).
- **`fused_csa_attention.py` / `fused_hca_attention.py` / `fused_cca_prologue.py`
  / `fused_cca_conv.py`**: `@torch.compiler.disable` `_*_dispatch` around each
  `.apply`.
- **`fused_gla.py`**: whole-function fence (no reference branch — its eager path
  is `GatedLinearAttention._chunked`, selected upstream by `mode`).
- **`tests/test_kernel_compile_fences.py`** (new): force_eager fallback (CPU) +
  full-model compile with kernels ON (CUDA) + kernel-vs-reference agreement.

## The fence design (load-bearing)

Fence ONLY the kernel dispatch; leave the pure-PyTorch reference branch OUTSIDE
the fence. Rationale: with kernels OFF (the d=256 seed regime) inductor must
still FUSE the reference paths — that fusion is the seed's ~3x win. A blanket
`@torch.compiler.disable` on the public wrapper would make the reference opaque
too and kill that. (In practice the seed binds references directly via
`use_kernels=False`, but keeping the branch traceable is the correct invariant.)

`@torch.compiler.disable` is a **no-op in eager regions** → MORPH-main's current
default (attention eager, only MLPs compiled) is byte-unchanged.

## Verification (executed, 5090)

- `pytest tests/` (MORPH) → **15 passed** (pre-existing suite, no regression).
- `pytest tests/test_kernel_compile_fences.py` → **3 passed** in 32.9s
  (with an ISOLATED `TORCHINDUCTOR_CACHE_DIR` — see gotcha).
- Full model, kernels ON, `torch.compile(model)` fwd+bwd → OK, finite grads
  (d=256, n_core=0, retention off). Fences found breakers in order:
  window → HC premap → CSA — each fixed, re-tested, until green.
- Kernel-vs-reference logit agreement (proves dispatch arg-passthrough exact):
  bf16 rel 1.19e-2, fp32/tf32 rel 3.15e-3 — scales with precision (TF32 `tl.dot`
  vs fp32 einsum), i.e. NOT an arg bug. A scrambled dispatch would crash/explode.

## NOT fixed here (flagged, out of scope)

- **GLA kernel OOMs SM120 shared memory at tiny dims** (Required 114688 >
  101376) — reproduces in PURE EAGER too, so it's a kernel block-size/dims
  limit, orthogonal to the fences. The compile test dodges it with retention
  off. At cloud d=2048 the production GLA config fits; a small-dims autotune
  config for the seed is a separate task.
- **The bigger MORPH-main win** (compile attention / whole model with kernels
  ON) is now UNBLOCKED but not yet measured on MORPH-main's real config. At
  d=2048 GEMMs carry more of the time, so expect a smaller relative gain than
  the seed's 3x; still worth an experiment.

## GOTCHA for future perf work

torch.compile writes to `/tmp/torchinductor_$USER/` by DEFAULT — SHARED across
processes. Running a compile test while a compiled training run is live caused a
corrupted-metadata crash (garbage shape `[94515060210291,...]`). Always set a
per-process `TORCHINDUCTOR_CACHE_DIR` when compiling alongside a live run. (The
live v3 seed run survived because it compiles once at startup and never
recompiled — stage-2.1 shapes are stable.)
