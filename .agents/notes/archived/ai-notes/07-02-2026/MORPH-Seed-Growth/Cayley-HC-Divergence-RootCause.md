# MORPH Hyper-Connection Cayley Divergence — Root Cause (2026-07-02)

## TL;DR
`morph/model/hyper_connections.py::cayley_orthogonal` approximates the orthogonal Cayley
transform with an inverse-free fixed-point iteration that **only stays orthogonal while
‖W‖ < 2/α = 20**. The trained seed's HC projections produce ‖W‖ ≫ 20, so the iteration
**diverges**, the "orthogonal" stream mixer amplifies the carrier by 10–3000× per
application, prelude activations explode (190 → 3e18), boundary/final norms mask it (forward
stays correct), but the explosion **kills gradient flow to prelude blocks 1–3** (only
prelude.0 trains). This single bug explains the diffuse/coda-heavy math, the post-56k
collapse, and why adding prelude depth hurt.

## Evidence chain (all measured on the real d512 seed, step_40000, eager path)
1. **Per-block forward activation norms explode through the prelude:**
   prelude.0 in=190 → prelude.1 in=1.1e8 → prelude.2 in=1.8e13 → prelude.3 in=3.1e18.
   Boundary norm (n_core=0) rescales to coda.0 in=1955; final norm rescues the output.
2. **Gradient to prelude blocks dies with the explosion:** weight-grad norms
   prelude.0=6.7e-4, prelude.1=9.7e-7, prelude.2=1.8e-8, prelude.3=1.8e-9 (coda all ~1e-3..1e-2).
   → only prelude.0 of the 4 prelude blocks trains.
3. **Localized to the HC mixers**, not attention/MLP (pre-norm bounds sublayer outputs):
   every mrr_attn/mrr_mlp amplifies ~300× (prelude.0.mrr_attn: 190→4.8e5 = 2548×).
   HC params are HEALTHY (proj.weight norm ~10, absmax ~0.17) — NOT weight blow-up.
4. **`cayley_orthogonal` isolated** (random skew A, iters=3, α=0.1), max-singular-value:
   ‖W‖=9 → 1.00 (ok); ‖W‖=23 → 10.4×; ‖W‖=48 → 144×; ‖W‖=96 → 3286× (matches the real 2548×).
   More iters do NOT help (divergence, not slow convergence).

## Why (math)
Iteration: `W=A−Aᵀ; Y=I+αW; repeat: Y=I+(α/2)·W·(I+Y)`. Its fixed point is the true Cayley
`Y=(I+½αW)(I−½αW)⁻¹` (orthogonal for skew W). But the iteration converges to it only when the
map is a contraction, i.e. ‖(α/2)W‖ < 1 ⟺ ‖W‖ < 2/α = 20. Past that it diverges away from the
orthogonal fixed point → amplifying matrix.

## Candidate fix (VERIFIED numerically, but possibly UNPRINCIPLED — see below)
True Cayley via matrix solve `Y=(I+½αW)(I−½αW)⁻¹` (torch.linalg.solve). Exactly orthogonal at
ALL magnitudes (amp=1.0000 to A_std=50). n=4 → batched 4×4 solve is cheap on the eager path.

### Open question — is this the RIGHT fix? (referred to a Fable subagent)
Treating the symptom (make Cayley robust to any ‖W‖) may be wrong. Principled alternatives:
- **Why did ‖W‖ blow past 20 at all?** Possible upstream issue (e.g. res_raw not properly
  rms-normalized in the eager path, or proj drift). Fixing that keeps the iteration in its
  designed stable regime.
- **Constrain W** (clamp/normalize the skew pre-activation) so the manifold map stays valid —
  kernel-friendly, keeps the intended dynamics.
- **Differentiability / optimization dynamics** of solve vs iteration; conditioning near
  I−½αW singular; gradient quality on the Stiefel/orthogonal manifold.

## Coordination to actually land
1. Eager + **fused Triton HC kernel** must match (kernel likely has the same iteration → same
   bug); else eager/fused disagree.
2. **Retrain**: the current seed's weights adapted to the amplifying bug → swapping the
   transform breaks the checkpoint. Fix is for a FRESH seed run (expected: all prelude blocks
   train, math concentrates in prelude, collapse gone).

Diagnostic scripts: `scratchpad/{blockprobe,hcprobe}.py`, isolated cayley test.

## PRINCIPLED SOLUTION (Fable subagent + independently re-verified) 2026-07-02
Verdict: exact-Cayley IS principled (the iteration was only ever an approximation to it; not a band-aid). But use the **closed-form n=4 Cayley (Cayley–Hamilton), no matrix solve**:
```
B = ½α·W  (skew);  p = ½‖B‖²_F ;  q = Pfaffian(B)²    # Pf = B01·B23 − B02·B13 + B03·B12
Y = (I+B)² · [(1+p)·I + B²] / (1 + p + q)             # denom ≥ 1 always → unconditionally safe
```
Independently verified: matches true Cayley (I+B)(I−B)⁻¹ to fp32 roundoff (maxdiff 3e-7 @‖W‖0.5 → 4e-5 @469), orthogonal (amp=1.0000) at all magnitudes, gradcheck TRUE (fp64). Two 4×4 matmuls + scalars — CHEAPER than the 3-iteration path, kernel-friendly (drops into fused_hyper_connection.py fwd/bwd, register pressure DOWN, no per-iter Y_k saves).
Extra insight: the divergent iteration also corrupted the BACKWARD (mult grad by ½αW ×3 → ~175× amplified garbage gradient into `proj`); exact map's VJP is provably contractive (‖M‖₂≤1) → fixes both directions.
SEPARATE BUG Fable found: RMSNorm-reorder trick `proj(x)/rms` is WRONG for the bias — `(Wx+b)/rms ≠ W·RMSNorm(x)+b`; bias gets ÷rms per-token. Fix: `h = (x @ Wᵀ)/rms + b` (hyper_connections.py ~113-120,149-150 + fused kernel). Same patch.
Ruled out: (a) NOT a missing-normalization bug — ‖W‖ is legitimate output-side magnitude, exact map saturates gracefully (angles→π); (b) clamping W is strictly worse (caps rotations ~23-33° but model uses 146° → amputates ~80% of range). Next-arch option (not this fix): quaternion-pair SO(4) (orthogonal by construction, 6-dof minimal).
PLAN: closed-form Cayley in eager + Triton (shared formula), + bias fix, + wandb ‖W‖/angle histograms. RETRAIN fresh seed (checkpoint adapted to broken mixers, can't hot-swap). NOT yet applied — do eager+kernel together w/ the maintainer.
Fable agent resumable: ab13fe160932c9bf7.
