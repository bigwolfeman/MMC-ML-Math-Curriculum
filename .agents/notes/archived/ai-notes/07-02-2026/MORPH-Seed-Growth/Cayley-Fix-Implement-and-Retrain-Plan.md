# Cayley HC Fix — Implementation & Retrain Plan (2026-07-02)

> **STATUS 2026-07-02 — IMPLEMENTED + VALIDATED (Phases 1a/1c/2/3 done; eager path).**
> Eager exact closed-form Cayley + bias-under-rms fix landed in MORPH `hyper_connections.py`.
> - Phase 2.1/2.2: orthogonality max σ=1.0000 up to ‖A‖=200, parity ~1e-13, gradcheck TRUE.
> - Phase 2.3 A/B on real broken `step_40000` weights: explosion 190→3e18 GONE (bounded ~110k),
>   gradient restored to ALL 4 prelude blocks (was only prelude.0). Fresh prelude-only build:
>   fwd+bwd finite, 2.2× grad spread, all alive.
> - Phase 3 (NEW ARCH: **prelude-only n_coda=0**, `configs/morph_seed_512_prelude.yaml`, stage-2
>   only, wandb `16m9h825`): free-running AIME EM 0.04→0.28→**1.00 by step 1900** (old broken seed
>   was gen_em=0.000). step_2000 probe: all 4 prelude blocks alive (grads 44.8/17.6/7.9/6.6),
>   activations bounded 91→820, ‖W‖=7.8 (stage-2 learned entirely in the <20 stable regime; the
>   >20 regime is proven by the step_40000 A/B, not this run).
> **KERNEL PORT (1b) DONE + VERIFIED 2026-07-02.** Fused Triton HC kernel
> (`fused_hyper_connection.py`) ported to the exact closed-form Cayley fwd (`_cayley4_fwd`) +
> analytic VJP bwd (`_cayley4_vjp`) + bias-under-rms fix, both scalar (n=4) and generic (n=2)
> paths + reference fallback. Independently verified: eager↔kernel parity worst rel-err 5.3e-7
> @‖W‖=33, 4.8e-7 @‖W‖=107 (was 3.14 FAIL); full MORPHTransformer with fused kernels ON runs
> fwd+bwd finite, all prelude blocks live. Edge: pure-bf16 n=2 extreme-bias grad_b ~2.8e-2
> (bf16-GEMM precision, fp32 exact 4e-7 — pre-existing faithful-bf16 property, not a math error).
> d768 prelude-only seed GRADUATED stage 2 (AIME 1.0 ×6, completed_stage_2_step_3001.pt) — the
> forgetting-study substrate.
> STILL PENDING: ‖W‖-crosses-20-no-collapse long-horizon in ONE run, Phase 4 growth arc.


Root cause + solution detail: `Cayley-HC-Divergence-RootCause.md` (same folder). This doc is
the actionable plan. TL;DR of the bug: MORPH's `cayley_orthogonal` fixed-point iteration
diverges once ‖W‖ ≥ 2/α = 20, amplifying the HC stream mixer ~300×/application → prelude
activations explode (190→3e18) → prelude blocks 1-3 get no gradient (only prelude.0 trains) →
diffuse/coda-heavy math, fragility, 56k collapse. Fix = exact closed-form Cayley.

## PHASE 1 — Implement the fix (eager + kernel + bias)

### 1a. Eager `cayley_orthogonal` → exact closed form (n=4)
File: `<MORPH>/morph/model/hyper_connections.py:47`. `<MORPH>` =
`<morph-repo>`.
Replace the iteration body with (Cayley–Hamilton, 2 matmuls, denom ≥ 1 always):
```python
def cayley_orthogonal(A, iters=2, alpha=0.1):   # `iters` kept for API compat (unused)
    n = A.shape[-1]
    I = torch.eye(n, dtype=A.dtype, device=A.device)
    W = A - A.transpose(-1, -2)
    B = (alpha * 0.5) * W                                  # skew
    B2 = B @ B                                             # matmul 1
    p = 0.5 * (B * B).sum(dim=(-1, -2))                    # ½‖B‖²_F
    if n == 4:
        Pf = (B[..., 0, 1]*B[..., 2, 3] - B[..., 0, 2]*B[..., 1, 3] + B[..., 0, 3]*B[..., 1, 2])
        q = Pf * Pf                                        # det(B)
        num = (I + 2*B + B2) @ ((1 + p)[..., None, None] * I + B2)   # matmul 2
        return num / (1 + p + q)[..., None, None]
    # general-n fallback (correct, slower): true Cayley via solve, orthogonal for any skew W
    Yt = torch.linalg.solve((I - B).transpose(-1, -2), (I + B).transpose(-1, -2))
    return Yt.transpose(-1, -2)
```
- Verified: matches true Cayley to fp32 roundoff, amp=1.0000 to ‖W‖~470, gradcheck TRUE.
- Keep the fp32 compute (mapping already fp32). MORPH uses n=4 (hc_streams=4) → closed path.

### 1b. Fused Triton kernel — same formula
File: `<MORPH>/morph/kernels/triton/fused_hyper_connection.py`.
- FWD: replace the 3 unrolled `_cayley_fwd_step` calls with the 2-matmul closed form above.
- BWD: replace the per-iteration `_cayley_bwd_step` machinery (which saved Y_k per step) with
  the analytic VJP: with M=(I−B)⁻¹=[(1+p)I+B²](I+B)/(1+p+q), `gB = (I+Y)ᵀ @ gY @ Mᵀ`, then
  `gW = ½α(gB − gBᵀ)`. Recompute forward in bwd (kernel already does) → NO per-iter saves →
  lower register/smem pressure. Eager and kernel MUST share one formula (fused-vs-eager A/B).

### 1c. Bias-under-rms bug (same patch)
`hyper_connections.py` ~113-120 & ~149-150 (+ kernel proj). The reorder `proj(x)/rms` computes
`(Wx+b)/rms ≠ W·RMSNorm(x)+b` — the bias gets ÷ per-token rms. Fix: `h = (x @ Wᵀ)/rms + b`.

### 1d. Monitoring (Fable rec)
Log per-block ‖W‖_F and rotation-angle (2·atan of Cayley angles) histograms to wandb — so
gradient-attenuation-at-extreme-angles is visible if it ever matters (lever: mild weight-decay
on `proj`).

## PHASE 2 — Verify BEFORE training (all GPU-free / quick)
1. **Orthogonality regression test** (new, `<MORPH>/tests/`): `cayley_orthogonal` amp≈1.0 &
   orth_err<1e-4 for ‖W‖ ∈ {0.5 … 200}. Guards against regressions.
2. **Eager↔kernel parity**: closed-form eager output == kernel output (bit-close), fwd+bwd.
3. **THE key validation — gradient flow**: build a FRESH full MORPH model (fixed cayley), run
   one math backward, confirm ALL prelude blocks get healthy, comparable grad (no 7-orders
   dropoff) and activation norms stay bounded (no 190→3e18). Reuse
   `scratchpad/{blockprobe,gradflow,hcprobe}.py` — expect: per-block ‖x_in‖ ~O(100s) flat,
   grad norms uniform across prelude.0-3.
4. Smoke train (~200 steps): loss decreases, no NaN, activations bounded.

## PHASE 3 — Retrain the seed (the current step_40000 checkpoint is SUPERSEDED — it adapted to
the broken mixers and cannot be hot-swapped)
- Fresh d512 seed from scratch: `configs/morph_seed_512.yaml`, same regime (ternary backbone,
  int6 embed, compact vocab v1). Launch (venv!): `DISABLE_FUSED_KERNELS=1 ./.venv/bin/python
  src/train_olympiad.py --config configs/morph_seed_512.yaml --model morph_seed --start-stage 0`.
- WATCH FOR (success = the bug is gone):
  1. All 4 prelude blocks training (periodic gradflow probe) — the headline check.
  2. Activation norms bounded throughout (no explosion).
  3. Math concentrates in the prelude (re-run prelude/coda split — prelude fraction should rise
     well above the old 45%, prelude.1-3 alive) — validates the "loop gets the full answer" goal.
  4. Real free-running gen_em (>0, graduating) — NOT the old teacher-forcing-crutch 0.000.
  5. NO collapse past 56k — train well past it (≥120k) to confirm the instability is gone.
- Compare against the broken run: old d512 graduated on grok/loss with gen_em 0.000 and collapsed
  ~56k; fixed run should have real gen_em and stability.

## PHASE 4 — Resume the growth arc (only after a healthy seed)
With a functional prelude + concentrated math, revisit (all previously built + tested):
- Prelude-only vs prelude+coda (the maintainer's plan) — now testable with a working prelude.
- Grow (bit-exact vocab expansion, `expand_seed_checkpoint`) → NLP continue-pretrain + math
  replay (knee ~20%, `grow_seed_nlp.py` — WORKS).
- Prune at CLOUD scale (25% ≫ math footprint), with math-tile protection — now that math is
  CONCENTRATED (not diffuse), protection should finally earn its keep. Protection primitive +
  freeze already built/tested in MORPH (`block_sparse.py`, committed 9a6a1b9).

## Ordering / coordination
Implement 1a+1c → Phase 2 (esp. gradient-flow validation) BEFORE the kernel port (1b): if eager
gradient flow is healthy, the fix is proven; then port the kernel for perf and re-verify parity.
Perf: parity compiled (32 vs 34µs), kernel expected faster (analytic bwd, no per-iter saves) —
HC is a tiny fraction of step time regardless. Fable agent (resumable ab13fe160932c9bf7) has the
full derivation if kernel VJP details are needed.
