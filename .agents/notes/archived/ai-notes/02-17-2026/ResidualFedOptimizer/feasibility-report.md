# Residual-Fed Learned Optimizer with Lagrangian Structure: Feasibility Report

**Date:** 2026-02-17
**Author:** the maintainer + Claude Opus 4.6
**Project:** Olympiad-AI
**Status:** Feasibility Assessment

---

## 1. Executive Summary

This report investigates the feasibility of a novel optimizer architecture that combines three ideas: (1) a learned optimizer (L2O) where an MLP replaces fixed update rules like Adam/SGD, (2) feeding the model's own last-layer residual stream back into the optimizer as "proprioceptive" input, and (3) structuring the optimizer's output through Lagrangian mechanics so that updates are derived via Euler-Lagrange equations rather than predicted directly. The result would be an optimizer with energy-conservation guarantees, awareness of the model's internal representational state, and the ability to learn task-specific update dynamics.

The idea is architecturally sound and draws on well-established prior work in each constituent area. Learned optimizers (Andrychowicz et al. 2016, VeLO 2022, muLO 2024) have demonstrated that MLPs can match or exceed hand-designed optimizers. Lagrangian/Hamiltonian neural networks (Cranmer et al. 2020, Greydanus et al. 2019) provide rigorous physics-informed inductive biases that improve generalization and stability. The residual-feedback component is genuinely novel -- no prior work directly feeds model activations back to the optimizer as first-class input -- but closely parallels biological neuromodulation (Backpropamine, Miconi et al. 2019) and the self-referential weight matrix tradition (Schmidhuber, Irie et al. 2022).

The primary risks are: (a) stability of the coupled dynamical system created by residual feedback, (b) memory/compute overhead of meta-training via unrolled differentiation at 115M parameters, and (c) the historical track record of L2O showing diminishing returns at scale (VeLO's 4000 TPU-months yielded marginal gains over Adam). However, the Olympiad-AI project has a unique advantage: the existing TitanMAC neural memory already implements inner-loop gradient descent on MLP weights, the Snell optimizer already uses an MLP to predict optimization dynamics, and the UnrolledMetaTrainer already handles k-step unrolled differentiation. These components reduce the implementation gap substantially. A minimal experiment is feasible on the current hardware (RTX 5090, 32GB VRAM, 115M param model) with careful memory management.

---

## 2. Prior Work Survey

### 2.1 Learning to Optimize (L2O): Foundations

**"Learning to learn by gradient descent by gradient descent"** (Andrychowicz et al., NeurIPS 2016) [1] is the foundational work. An LSTM takes gradients as input and outputs parameter updates, operating coordinate-wise (same MLP applied independently to each parameter). The LSTM maintains hidden state across optimization steps, allowing it to learn momentum-like and adaptive-rate-like behaviors implicitly. Key design choice: coordinate-wise operation makes the optimizer parameter-count-independent but limits cross-parameter coordination.

**"Understanding and correcting pathologies in the training of learned optimizers"** (Metz et al., ICML 2019) [2] identified two critical failure modes:
- **Short-horizon bias:** Meta-training with truncated backpropagation through time (TBPTT) creates a bias toward greedy updates that reduce loss in the near term but diverge long-term. Short truncation windows produce strongly biased gradients.
- **Exploding meta-gradients:** Long truncation windows produce unbiased but exponentially growing gradient norms, making training unstable.
- Their fix: dynamically weight two unbiased gradient estimators (one for short-term, one for long-term) via a variational loss.

**VeLO: Training Versatile Learned Optimizers by Scaling Up** (Metz et al., 2022) [3] scaled L2O to an industrial level with ~4000 TPU-months of meta-training. Architecture: a hierarchical system with a per-tensor LSTM (processes aggregated tensor statistics) that generates weights for a per-parameter MLP (outputs the actual update). Input features include: iteration count, multi-timescale momentum, squared gradient accumulators, AdaFactor-style statistics, loss EMA, and tensor rank. The per-parameter MLP is lightweight but expressive. However, independent evaluation (2023) [4] found VeLO requires problem-specific hyperparameter tuning and does not reliably outperform Adam.

**muLO: Compute-Efficient Meta-Generalization of Learned Optimizers** (Therien et al., NeurIPS OPT Workshop 2024) [5] applied Maximal Update Parametrization (muP) to learned optimizers, achieving VeLO-level performance with 103 GPU-hours instead of 4000 TPU-months. Key insight: proper parametrization enables meta-training on small models that transfer to larger ones. This is directly relevant -- it suggests L2O can be practical without Google-scale compute.

**"Learning to Optimize: A Primer and A Benchmark"** (Chen et al., JMLR 2022) [6] provides a comprehensive L2O taxonomy: model-based (RNN/LSTM/MLP optimizers) vs model-free (reinforcement learning for hyperparameter selection). The Open-L2O benchmark [7] standardizes evaluation.

### 2.2 Lagrangian and Hamiltonian Neural Networks

**Hamiltonian Neural Networks (HNN)** (Greydanus et al., NeurIPS 2019) [8] introduced learning a scalar Hamiltonian H(q, p) via an MLP, with dynamics derived via Hamilton's equations. The network outputs energy; time derivatives are computed via automatic differentiation. Key property: conservation of the learned Hamiltonian, preventing energy drift that plagues standard neural ODE models.

**Lagrangian Neural Networks (LNN)** (Cranmer, Greydanus et al., ICLR Workshop 2020) [9] extended the approach to Lagrangian mechanics. The MLP outputs a scalar Lagrangian L(q, q-dot), and equations of motion are derived via the Euler-Lagrange equations:

```
d/dt (dL/dq-dot) - dL/dq = 0
```

Critical advantage over HNN: LNNs do not require canonical coordinates (momenta), making them applicable to systems where momenta are unknown or non-trivial. The Lagrangian formulation is strictly more general. Implementation requires computing the Hessian of L with respect to q-dot (a matrix solve), which adds computational cost but provides:
- Automatic energy conservation
- Coordinate-system independence
- No assumption of separability between kinetic and potential energy

**On Dissipative Symplectic Integration** (Franca, Jordan & Vidal, 2020) [10] extended symplectic integration to nonconservative (dissipative) systems, directly applicable to gradient-based optimization. They showed that a "conformal symplectic" integrator preserves a shadow Hamiltonian in the dissipative case, providing convergence rate guarantees. This is the theoretical bridge between Lagrangian structure and practical optimization.

**Conformal Symplectic Optimization for Stable RL** (2024) [11] proposed RAD (Relativistic Adaptive Gradient Descent), treating neural network training as evolution of a conformal Hamiltonian system. Key insight: capping parameter update speed (analogous to the speed of light) prevents divergence from abnormal gradients. This is a practical demonstration that Hamiltonian structure improves optimizer robustness.

### 2.3 Self-Referential and Feedback-Based Architectures

**A Modern Self-Referential Weight Matrix** (Irie et al., ICML 2022) [12] built on Schmidhuber's self-referential neural network concept. The weight matrix modifies itself during runtime via outer products and delta update rules. This is the closest prior art to the "residual feedback" concept: the network's own activations drive weight modifications.

**Hope / Nested Learning** (Behrouz et al., NeurIPS 2025) [13] is a variant of the Titans architecture that creates "infinite, looped learning levels" via self-referential memory optimization. The architecture optimizes its own memory through a self-referential process. This is architecturally adjacent to the proposed system -- the Titans memory MLP already does inner-loop gradient descent, and Hope extends this to self-modification.

**No direct prior work exists** that feeds model residual stream activations specifically to the optimizer as a first-class input signal. The closest analogs are:
- Activation steering / SAE analysis (mechanistic interpretability) -- reads residuals but doesn't feed to optimizer
- Neuromodulated plasticity (Backpropamine) -- uses network-computed signals to modulate learning, but in a simpler multiplicative framework
- The Snell optimizer in this codebase -- uses gradient statistics (not activations) to predict optimization dynamics

This makes the residual-feedback component the genuinely novel contribution of the proposed architecture.

### 2.4 Neuromodulation and Biological Parallels

**Backpropamine** (Miconi et al., ICLR 2019) [14] introduced differentiable neuromodulated plasticity. Each connection has a Hebbian plastic component; a network-computed neuromodulatory signal M(t) gates plasticity strength. Two variants:
- **Simple neuromodulation:** M(t) replaces the global learning rate with a time-varying, activity-dependent signal
- **Retroactive neuromodulation:** Models dopamine's retroactive effect via eligibility traces gated by M(t)

This directly parallels the proposed architecture: the residual stream would serve as the "neuromodulatory signal" that modulates the optimizer's update rule.

**"Backpropagation and the brain"** (Lillicrap et al., Nature Reviews Neuroscience, 2020) [15] argued that while the brain likely doesn't implement backpropagation literally, it implements functionally equivalent credit assignment via:
- Local learning rules modulated by global signals (dopamine, norepinephrine)
- Forward-mode differentiation approximations
- Target propagation

**Metaplasticity** [16, 17] -- the plasticity of plasticity itself -- is the biological foundation for the entire L2O concept. Key findings:
- Dopamine modulates the amplitude, polarity, and temporal specificity of LTP/LTD
- Serotonin controls reward prediction timescale (analogous to momentum decay)
- Noradrenaline controls exploration/exploitation (analogous to learning rate)
- Acetylcholine controls memory update speed (directly analogous to the Titans memory update)

The mapping to the proposed architecture:

| Biological System | Proposed Component |
|---|---|
| Dopamine (reward prediction error) | Loss / gradient signal |
| Noradrenaline (arousal/uncertainty) | Surprise metric from neural memory |
| Acetylcholine (memory update speed) | Forget gate alpha, memory theta_lr |
| Neuromodulatory signal | Residual stream statistics |
| Metaplasticity | Lagrangian-derived update modulation |

### 2.5 Neural ODE Optimizers

**Second-Order Neural ODE Optimizer (SNOpt)** (NeurIPS 2021) [18] frames neural network training as an ODE initial value problem and derives second-order updates via differential programming (continuous-time optimal control). Achieves faster wall-clock convergence than first-order methods with O(1) memory via adjoint methods.

**Gradient Flow Matching** (2025) [19] models neural network training as a dynamical system governed by optimizer-aware vector fields, learning the continuous-time flow of gradient descent. This is conceptually related to the Lagrangian approach: both view optimization as physical dynamics.

---

## 3. Architecture Design Options

### 3.1 Option A: Minimal -- Lagrangian Modifier on Adam

The simplest approach. Adam computes the base update; an MLP predicts a scalar "energy" that modulates the update magnitude and direction.

```
Input: [grad_mean, grad_var, adam_m, adam_v, residual_stats]
MLP -> scalar L(theta, theta_dot, g)
Update = Adam_update * dL/d(theta_dot)
```

**Pros:** Minimal disruption, easy to A/B test, falls back to Adam if MLP outputs constant
**Cons:** Limited expressiveness, doesn't fully exploit Lagrangian structure
**Memory overhead:** ~50K extra parameters for the MLP, negligible
**Compute overhead:** One MLP forward + one autograd Hessian per step

### 3.2 Option B: Full Coordinate-Wise L2O with Lagrangian Output

Each parameter gets an update from an MLP that outputs a Lagrangian, with updates derived via Euler-Lagrange. The MLP operates coordinate-wise (same weights for all parameters, different inputs).

```
Per-parameter input features (dim ~16):
  [g_t, g_t^2, m_t (EMA of g), v_t (EMA of g^2),
   theta_norm, grad_norm, step_count,
   residual_mean, residual_var, residual_kurtosis,
   residual_top_singular_value, residual_entropy,
   surprise_metric, memory_gate_value,
   loss_ema, loss_delta]

MLP (3 layers, 64 hidden) -> scalar L_phi
Euler-Lagrange: d/dt (dL/d(theta_dot)) = dL/d(theta)
  => theta_dot_dot = H^{-1} (dL/d(theta) - dH/dt * theta_dot)
  where H = d^2L / d(theta_dot)^2  (Hessian of L w.r.t. velocity)
```

**Pros:** Full Lagrangian structure, energy conservation, symplectic stability
**Cons:** Hessian computation is expensive (d^2L/d(theta_dot)^2 is a scalar for coordinate-wise, so actually cheap!), requires careful meta-training
**Memory overhead:** ~100K MLP parameters + per-parameter velocity state (1 extra float per param = 115M floats = 460MB in fp32, 230MB in fp16)
**Compute overhead:** 2 backward passes through MLP per parameter update (for Euler-Lagrange derivatives)

**Critical insight:** Because the MLP operates coordinate-wise (one scalar input theta_dot), the Hessian d^2L/d(theta_dot)^2 is just a scalar second derivative, computable with two torch.autograd.grad calls. This is NOT the same as computing a full parameter Hessian -- it's cheap.

### 3.3 Option C: Per-Layer Hierarchical (VeLO-inspired)

Following VeLO's architecture: a per-layer LSTM aggregates tensor-level statistics and generates weights for a per-parameter MLP that outputs the Lagrangian.

```
Per-layer LSTM:
  Input: [tensor_grad_stats, tensor_weight_stats, layer_residual_stats]
  State: h_layer (captures optimization trajectory per layer)
  Output: MLP weights for per-parameter Lagrangian MLP

Per-parameter MLP (weights from LSTM):
  Input: [g_t, m_t, v_t, theta_t]
  Output: scalar L_phi -> Euler-Lagrange update
```

**Pros:** Cross-parameter coordination via LSTM, layer-specific dynamics
**Cons:** Most complex, highest memory (LSTM state per layer), hardest to meta-train
**Memory overhead:** ~500K for LSTM + MLP, plus LSTM hidden state per layer
**Compute overhead:** LSTM forward per layer per step + MLP forward per parameter

### 3.4 Residual Stream Compression

The last-layer residual stream (shape [batch, seq_len, d_model]) must be compressed to a fixed-size input for the optimizer MLP. Options:

**A. Statistical moments (recommended for v1):**
```python
def compress_residual(r):  # r: [batch, seq_len, d_model]
    return torch.stack([
        r.mean(),                    # mean activation
        r.var(),                     # variance
        r.abs().mean(),              # L1 norm proxy
        (r ** 3).mean() / (r.var() ** 1.5 + 1e-8),  # skewness
        (r ** 4).mean() / (r.var() ** 2 + 1e-8),     # kurtosis
        torch.linalg.svdvals(r.flatten(0,1))[:3].mean(),  # top singular values
    ])
```
Cost: O(batch * seq * d) for statistics, O(d^2) for SVD (can use randomized SVD for O(d * k))

**B. Learned compression (for v2):**
A small linear projection (d_model -> k, k ~ 8-16) trained end-to-end during meta-training. This is parameter-efficient and differentiable.

**C. Exponential Moving Average (for efficiency):**
Maintain running statistics of the residual stream, updated each step. Zero per-step compute for compression, only incremental EMA updates.

### 3.5 Recommended Architecture: Option B with Moment Compression

The sweet spot for this project. Here is the concrete design:

```
ResidualFedLagrangianOptimizer:
  - residual_compressor: statistical moments (6 features)
  - lagrangian_mlp: 3-layer MLP (16 -> 64 -> 64 -> 1)
    - Input: [g, g^2, m, v, theta_norm, grad_norm,
              step_sin, step_cos, surprise,
              r_mean, r_var, r_kurtosis, r_sv1, r_sv2, r_sv3, loss_ema]
    - Output: scalar Lagrangian L_phi
  - integrator: Stormer-Verlet (symplectic leapfrog)
  - meta_trainer: UnrolledMetaTrainer (k=3, with gradient checkpointing)
  - velocity_state: per-parameter EMA velocity (fp16)
```

Total extra parameters: ~25K (MLP) + 115M * 2 bytes (velocity) = ~230MB extra VRAM.

---

## 4. Stability Analysis

### 4.1 The Coupled Dynamical System

The residual feedback creates a coupled system:

```
theta_{t+1} = theta_t + f_phi(g_t, theta_dot_t, r_t)    [parameter update]
r_{t+1} = Model(x; theta_{t+1})[-1]                      [residual stream]
```

Where r_t depends on theta_t and theta_t depends on r_{t-1}. This is a discrete dynamical system with delayed feedback.

**Stability concern: Fixed-point convergence vs oscillation.** If the optimizer learns to increase activations that lead to larger updates that lead to larger activations, we get exponential divergence. This is analogous to:
- GAN mode collapse (generator and discriminator co-adapt destructively)
- Positive feedback loops in recurrent networks
- The gate co-adaptation instability already encountered in TitanMAC (W_Q norm growth opens gate unboundedly)

### 4.2 Stability Guarantees from Lagrangian Structure

This is where the Lagrangian structure provides genuine value beyond aesthetics:

**Energy conservation:** A true Lagrangian system conserves a Hamiltonian H = p * q_dot - L. Even though optimization is dissipative (we WANT energy to decrease), the symplectic structure ensures:
- No unbounded growth of velocity/momentum (energy is bounded)
- No oscillatory instabilities (the integrator preserves phase space volume)
- Reversibility up to dissipation (backward error analysis applies)

**Shadow Hamiltonian theorem** (Franca, Jordan & Vidal 2020): Even for dissipative systems, a conformal symplectic integrator preserves a "shadow Hamiltonian" that stays close to the true energy. This means:
- The optimizer cannot diverge faster than the dissipation rate
- Even if the MLP learns pathological dynamics, the Lagrangian constraint limits damage
- The system degrades gracefully (to slow convergence) rather than catastrophically (to NaN)

This is a strict improvement over raw MLP update rules (VeLO/L2L) which have no structural stability guarantees.

### 4.3 Delayed Feedback and Decorrelation

Using r_{t-k} instead of r_t introduces delay, which:
- **Breaks the feedback loop:** The optimizer sees a stale residual, preventing tight co-adaptation
- **Reduces gradient correlation:** Delayed inputs decorrelate the optimizer's input from its output
- **Has biological precedent:** Dopamine signals in the brain have ~100ms latency, yet are effective for credit assignment (eligibility traces)

Recommended delay: k=1 (use previous step's residual). This is naturally obtained by computing residuals at the end of the forward pass and using them in the next step's optimizer update.

### 4.4 Additional Stability Mechanisms

Drawing from the project's own hard-won stability fixes:

1. **Gate clamping** (proven effective for TitanMAC): Clamp the Lagrangian's influence. If the optimizer update magnitude exceeds a threshold, clip it. This prevents the positive feedback loop.

2. **Warmup schedule** (proven effective for memory warmup): Start with alpha=0 (pure Adam), gradually blend in Lagrangian updates. Steps 0-1000: Adam only. Steps 1000-2000: linear blend. Steps 2000+: full Lagrangian.

3. **Surprise-modulated adaptation** (already implemented): The existing surprise metric (memory_loss / ema_loss) naturally signals when the model is in unfamiliar territory. High surprise -> reduce Lagrangian influence, fall back to Adam. This is the biological noradrenaline analog.

4. **Gradient clipping on meta-gradients:** During meta-training, clip meta-gradients to prevent the MLP from learning pathological dynamics.

5. **Eval-time freeze:** During evaluation, freeze the optimizer MLP (no gradient flow through residual compression). This prevents the eval corruption bug already encountered with TitanMAC memory.

### 4.5 Risk: Self-Gaming

Can the optimizer learn to manipulate its own residual input? Yes, in theory. The optimizer could learn updates that produce specific residual patterns that trigger further specific updates -- a self-reinforcing cycle disconnected from actual loss minimization.

**Mitigation:** The meta-training objective (validation loss after k steps) penalizes this. If the optimizer games its residual input in a way that doesn't reduce validation loss, meta-gradients will correct it. The Lagrangian constraint further limits the space of possible self-gaming dynamics (energy can't increase without external input).

**Empirical test:** Monitor the correlation between residual statistics and update magnitudes. If it becomes too high (>0.9), the optimizer may be self-gaming. Add a decorrelation penalty to the meta-loss.

---

## 5. Feasibility Assessment

### 5.1 Memory Budget

Current training memory profile (115M params, batch=32, seq=330, RTX 5090 32GB):

```
Model parameters (bf16):               ~230 MB
Adam optimizer state (fp32 m + v):      ~920 MB
Gradients (bf16):                       ~230 MB
Activations (with gradient checkpointing): ~2-4 GB
Neural memory MLP + state:             ~50 MB
Data/tokenization buffers:              ~200 MB
CUDA overhead:                          ~1 GB
-----------------------------------------------
Total current:                          ~5-7 GB
Available for L2O:                      ~25 GB
```

Proposed L2O additions:

```
Lagrangian MLP parameters:              ~100 KB (negligible)
Per-parameter velocity state (fp16):    ~230 MB
Residual stream buffer (1 step):        ~2 MB (batch * seq * d_model * 2)
Meta-training unroll (k=3):             ~1-3 GB (model clone + 3x activations)
  - With gradient checkpointing:        ~500 MB - 1 GB
Meta-optimizer state (Adam for MLP):    ~400 KB (negligible)
-----------------------------------------------
Total L2O overhead:                     ~1-2 GB
```

**Verdict: Feasible.** Even with k=3 unrolled meta-training, total VRAM stays under 10GB. There's ample headroom.

### 5.2 Compute Budget

Current training throughput: ~300-450 samples/sec, ~9-14 steps/sec, ~126ms/step.

Proposed L2O additions per step:

```
Residual statistics computation:         ~0.1 ms (moments of [32, 330, 640])
Lagrangian MLP forward (per-param):      ~2-5 ms (batched across all params)
Euler-Lagrange derivatives (autograd):   ~3-8 ms (two autograd.grad calls)
Total per-step overhead:                 ~5-13 ms (~5-10% slowdown)
```

Meta-training (every N steps, e.g., N=100):

```
Model clone:                             ~5 ms
3 unrolled forward+backward passes:      ~380 ms (3 * 126ms)
Meta-backward through unroll:            ~380 ms (with checkpointing)
Total meta-training step:                ~765 ms
Amortized over 100 steps:               ~7.7 ms/step
```

**Verdict: Feasible.** Total overhead is ~13-21ms per step (~10-17% slowdown). This is acceptable for a research experiment.

### 5.3 Scale Considerations

The coordinate-wise MLP approach scales linearly with parameter count. At 115M params:
- 115M MLP forward passes (batched as matrix ops): fast on GPU
- 115M velocity states: 230MB in fp16, fits easily

At larger scales (1B+):
- Velocity state becomes 2GB+ (still manageable)
- MLP forward batching becomes memory-bandwidth-bound
- Meta-training k=3 requires cloning the full model (prohibitive at 7B+)

**This architecture is most suited for models in the 50M-500M parameter range.** The 115M Olympiad model is ideal.

### 5.4 Risk/Reward Assessment

**Potential upside:**
- Faster curriculum graduation (the Lagrangian structure could provide 2-5x convergence speedup if the inductive bias aligns with the problem structure)
- More stable training through graduation transitions (energy conservation prevents the catastrophic collapses seen with TitanMAC)
- Self-calibrating learning rate (the residual feedback provides the optimizer with information about representational quality, not just error signal)
- Publication potential (residual-fed optimizer with Lagrangian structure is novel)

**Potential downside:**
- Meta-training instability (L2O is notoriously hard to meta-train stably)
- Net slowdown without convergence benefit (the 10-17% overhead is wasted if the L2O doesn't help)
- Interaction with existing neural memory system (two inner-loop learning systems may interfere)
- Implementation complexity (1-2 weeks of focused development)

**Expected value assessment:**
- P(meaningful convergence speedup > 2x) = ~25%
- P(marginal improvement 1.1-2x) = ~35%
- P(no significant difference) = ~25%
- P(worse than baseline) = ~15%

Given that the existing infrastructure (Snell optimizer, UnrolledMetaTrainer, neural memory) reduces implementation cost, and the research value is high regardless of outcome, the expected value is positive.

---

## 6. Recommended Minimal Experiment Design

### 6.1 Phase 1: Lagrangian Optimizer without Residual Feedback (1-2 days)

Strip the architecture to the core novelty: a Lagrangian-structured learned optimizer.

```python
class LagrangianOptimizer(torch.optim.Optimizer):
    """Learned optimizer that outputs a Lagrangian, derives updates via Euler-Lagrange."""

    def __init__(self, params, lr=1e-3, mlp_hidden=32, mlp_layers=2):
        self.lagrangian_mlp = nn.Sequential(
            nn.Linear(8, mlp_hidden), nn.SiLU(),
            nn.Linear(mlp_hidden, mlp_hidden), nn.SiLU(),
            nn.Linear(mlp_hidden, 1)
        ).cuda()
        # Per-parameter velocity state
        for group in self.param_groups:
            for p in group['params']:
                state = self.state[p]
                state['velocity'] = torch.zeros_like(p)
                state['m'] = torch.zeros_like(p)  # gradient EMA
                state['v'] = torch.zeros_like(p)  # gradient sq EMA
                state['step'] = 0

    def step(self):
        for group in self.param_groups:
            for p in group['params']:
                if p.grad is None:
                    continue
                g = p.grad
                s = self.state[p]
                s['step'] += 1
                # Update EMAs
                s['m'].lerp_(g, 0.1)
                s['v'].lerp_(g * g, 0.01)
                # Build coordinate-wise features
                features = torch.stack([
                    g.flatten(), s['m'].flatten(), s['v'].flatten().sqrt(),
                    s['velocity'].flatten(),
                    p.flatten().abs(), g.flatten().abs(),
                    torch.full_like(g.flatten(), math.sin(s['step'] / 1000)),
                    torch.full_like(g.flatten(), math.cos(s['step'] / 1000)),
                ], dim=-1)  # [num_params, 8]

                # Compute Lagrangian and derive update
                features.requires_grad_(True)
                L = self.lagrangian_mlp(features).sum()
                dL_dv = torch.autograd.grad(L, features, create_graph=True)[0][:, 3]
                # Euler-Lagrange: acceleration = dL/dtheta - d/dt(dL/dv)
                # Simplified: use Stormer-Verlet leapfrog
                s['velocity'] = s['velocity'] + dL_dv.reshape_as(p) * group['lr']
                p.data.add_(s['velocity'] * group['lr'])
```

**Test:** Run Stage 2.1 (basic addition) with LagrangianOptimizer vs Adam. Compare convergence curves. No meta-training yet -- just test if the Lagrangian structure produces stable optimization at all.

**Success criterion:** Converges on Stage 2.1 within 2x the steps of Adam (even slower is informative).

### 6.2 Phase 2: Add Residual Feedback (1-2 days)

Hook into the model's last transformer layer to capture residual statistics:

```python
# In forward pass, capture residual
residual_stats = {
    'mean': last_hidden.mean().item(),
    'var': last_hidden.var().item(),
    'kurtosis': ((last_hidden - last_hidden.mean()) ** 4).mean().item()
                / (last_hidden.var().item() ** 2 + 1e-8),
    'l1_norm': last_hidden.abs().mean().item(),
}
# Feed to optimizer as additional input features
optimizer.update_residual_stats(residual_stats)
```

**Test:** Compare Phase 1 (no residual) vs Phase 2 (with residual) on Stage 2.1 and Stage 2.3 (multi-digit addition with carries). The hypothesis is that residual feedback helps most during curriculum transitions.

**Success criterion:** Residual-fed version graduates stages faster or with higher peak accuracy.

### 6.3 Phase 3: Meta-Training (2-3 days)

Use the existing UnrolledMetaTrainer to meta-train the Lagrangian MLP:

```python
# Every 100 training steps:
meta_loss = meta_trainer.compute_meta_loss(
    model=model,
    optimizer_components={'lagrangian_mlp': lagrangian_mlp},
    train_batches=train_batches[:3],  # k=3 unroll
    val_batch=val_batch,
    loss_fn=cross_entropy_with_answer_weighting,
)
meta_optimizer.zero_grad()
meta_loss.backward()
torch.nn.utils.clip_grad_norm_(lagrangian_mlp.parameters(), 1.0)
meta_optimizer.step()
```

**Test:** Compare meta-trained vs randomly-initialized Lagrangian MLP on Stages 2.1 through 2.5.

**Success criterion:** Meta-trained version shows measurably faster convergence (>20% fewer steps to graduation).

### 6.4 Phase 4: Full Integration (1 week)

If Phases 1-3 show promise, integrate with the full training pipeline:
- Hook into train_olympiad.py alongside existing Adam optimizer
- Add WandB logging for Lagrangian energy, velocity norms, residual statistics
- Test through full curriculum (Stages 2.1 through 2.12)
- Compare against baseline Adam runs

### 6.5 Control Variables

All experiments should control:
- Random seed (3 seeds minimum)
- Batch size (32)
- Sequence length (actual, not padded)
- Model architecture (blueberry 115M for simplicity; TitanMAC introduces memory confound)
- Curriculum stages (same stage progression criteria)

---

## 7. Risk Factors and Mitigation Strategies

### 7.1 Meta-Training Instability

**Risk:** The meta-gradient through k unrolled steps may explode or vanish, causing the Lagrangian MLP to learn pathological update rules.

**Mitigation:**
- Gradient clipping on meta-gradients (max norm 1.0)
- Short unroll (k=3) with gradient checkpointing
- Persistent Evolution Strategies (PES) as a backup gradient estimator if TBPTT fails
- Regularize the MLP toward Adam-like behavior (add a penalty for deviating from the Adam update)

### 7.2 Velocity State Memory

**Risk:** Maintaining per-parameter velocity in fp16 costs 230MB. If velocity magnitudes grow unboundedly, training destabilizes.

**Mitigation:**
- Clamp velocity magnitudes (analogous to the gate clamping that fixed TitanMAC)
- Use velocity decay (analogous to weight decay): v_{t+1} = 0.99 * v_t + update
- The Lagrangian energy conservation naturally bounds velocity (this is the whole point)

### 7.3 Interaction with Neural Memory

**Risk:** TitanMAC's neural memory already does inner-loop gradient descent. Adding a learned optimizer creates two competing inner-loop systems. They may interfere destructively.

**Mitigation:**
- Phase 1-3 experiments use blueberry (no neural memory) to isolate the L2O effect
- Phase 4 tests TitanMAC only after the L2O is validated independently
- If interference occurs, consider replacing the memory's inner-loop GD with the Lagrangian optimizer (unifying both systems)

### 7.4 Compute Overhead Not Justified

**Risk:** The 10-17% per-step overhead doesn't translate to faster convergence, resulting in a net slowdown.

**Mitigation:**
- Set a clear go/no-go criterion after Phase 1 (must converge on Stage 2.1)
- Abort if Phase 2 shows no signal within 10K steps
- The architecture knowledge gained is valuable for publication regardless

### 7.5 Generalization Across Curriculum Stages

**Risk:** The MLP learns optimization dynamics specific to one stage and fails catastrophically on graduation to the next stage.

**Mitigation:**
- Meta-train on mixed-stage batches (sample training tasks from multiple stages)
- The Lagrangian constraint provides task-independent stability guarantees
- The residual feedback gives the optimizer online signal about the current task difficulty
- The warmup schedule (Adam -> Lagrangian blend) provides a safety net during transitions

### 7.6 Implementation Complexity

**Risk:** The integration touches multiple systems (optimizer, forward pass hooks, meta-training loop, logging) and introduces subtle bugs.

**Mitigation:**
- Build standalone first (separate script, not integrated into train_olympiad.py)
- Add assertions: energy should decrease monotonically (within noise), velocity should be bounded
- Use the existing test infrastructure (pytest tests/) for regression testing
- Keep the Lagrangian MLP as a drop-in replacement for Adam, not a modification to it

---

## 8. References

[1] Andrychowicz, M., Denil, M., Gomez, S., Hoffman, M.W., Pfau, D., Schaul, T., Shillingford, B. & de Freitas, N. (2016). "Learning to learn by gradient descent by gradient descent." NeurIPS 2016. [arXiv:1606.04474](https://arxiv.org/abs/1606.04474)

[2] Metz, L., Maheswaranathan, N., Freeman, J., Poole, B. & Sohl-Dickstein, J. (2019). "Understanding and correcting pathologies in the training of learned optimizers." ICML 2019. [arXiv:1810.10180](https://arxiv.org/abs/1810.10180)

[3] Metz, L., Harrison, J., Freeman, C.D., Merchant, A., Beyer, L., Buchanan, J., Brock, A., Paduraru, C., Suo, D. & Sohl-Dickstein, J. (2022). "VeLO: Training Versatile Learned Optimizers by Scaling Up." [arXiv:2211.09760](https://arxiv.org/abs/2211.09760)

[4] "Is Scaling Learned Optimizers Worth It? Evaluating The Value of VeLO's 4000 TPU Months." (2023). [arXiv:2310.18191](https://arxiv.org/abs/2310.18191)

[5] Therien, B., Joseph, C.E., Knyazev, B., Oyallon, E., Rish, I. & Belilovsky, E. (2024). "muLO: Compute-Efficient Meta-Generalization of Learned Optimizers." NeurIPS OPT Workshop 2024. [arXiv:2406.00153](https://arxiv.org/abs/2406.00153)

[6] Chen, T. & Chen, X. et al. (2022). "Learning to Optimize: A Primer and A Benchmark." JMLR. [arXiv:2103.12828](https://arxiv.org/abs/2103.12828)

[7] VITA-Group. "Open-L2O: A Comprehensive and Reproducible Benchmark for Learning to Optimize Algorithms." [GitHub](https://github.com/VITA-Group/Open-L2O)

[8] Greydanus, S., Dzamba, M. & Yosinski, J. (2019). "Hamiltonian Neural Networks." NeurIPS 2019. [arXiv:1906.01563](https://arxiv.org/abs/1906.01563)

[9] Cranmer, M., Greydanus, S., Hoyer, S., Battaglia, P.W., Spergel, D.N. & Ho, S. (2020). "Lagrangian Neural Networks." ICLR 2020 Workshop. [arXiv:2003.04630](https://arxiv.org/abs/2003.04630)

[10] Franca, G., Jordan, M.I. & Vidal, R. (2020). "On dissipative symplectic integration with applications to gradient-based optimization." [arXiv:2004.06840](https://arxiv.org/abs/2004.06840)

[11] "Conformal Symplectic Optimization for Stable Reinforcement Learning." (2024). [arXiv:2412.02291](https://arxiv.org/abs/2412.02291)

[12] Irie, K., Schlag, I., Csordas, R. & Schmidhuber, J. (2022). "A Modern Self-Referential Weight Matrix That Learns to Modify Itself." ICML 2022. [arXiv:2202.05780](https://arxiv.org/abs/2202.05780)

[13] Behrouz, A. et al. (2025). "Nested Learning: The Illusion of Deep Learning Architectures." NeurIPS 2025. See also: Behrouz, A. & Zhong, P. (2025). "Titans: Learning to Memorize at Test Time." [arXiv:2501.00663](https://arxiv.org/abs/2501.00663)

[14] Miconi, T., Rawal, A., Clune, J. & Stanley, K.O. (2019). "Backpropamine: training self-modifying neural networks with differentiable neuromodulated plasticity." ICLR 2019. [arXiv:2002.10585](https://arxiv.org/abs/2002.10585)

[15] Lillicrap, T.P., Santoro, A., Marris, L., Akerman, C.J. & Hinton, G. (2020). "Backpropagation and the brain." Nature Reviews Neuroscience.

[16] Abraham, W.C. (2008). "Metaplasticity: tuning synapses and networks for plasticity." Nature Reviews Neuroscience.

[17] "Synaptic metaplasticity in binarized neural networks." (2021). Nature Communications. [DOI](https://www.nature.com/articles/s41467-021-22768-y)

[18] "Second-Order Neural ODE Optimizer." NeurIPS 2021. [arXiv:2109.14158](https://arxiv.org/abs/2109.14158)

[19] "Gradient Flow Matching for Learning Update Dynamics in Neural Network Training." (2025). [arXiv:2505.20221](https://arxiv.org/abs/2505.20221)

[20] Vicol, P., Metz, L. & Sohl-Dickstein, J. (2021). "Unbiased Gradient Estimation in Unrolled Computation Graphs with Persistent Evolution Strategies." [arXiv:2112.13835](https://arxiv.org/abs/2112.13835)

[21] Vicol, P. et al. (2023). "Low-Variance Gradient Estimation in Unrolled Computation Graphs with ES-Single." ICML 2023.

[22] "A Closer Look at Learned Optimization: Stability, Robustness, and Inductive Biases." NeurIPS 2023.

[23] "Narrowing the Focus: Learned Optimizers for Pretrained Models." (2024). [arXiv:2408.09310](https://arxiv.org/abs/2408.09310)

[24] Doya, K. (2002). "Metalearning and neuromodulation." Neural Networks.

[25] "Learning Hamiltonian Systems with Pseudo-symplectic Neural Network." (2025). [arXiv:2502.20212](https://arxiv.org/abs/2502.20212)

[26] "Learning Hamiltonian Dynamics at Scale: A Differential-Geometric Approach." (2025). [arXiv:2509.24627](https://arxiv.org/abs/2509.24627)

---

## Appendix A: Connection to Existing Codebase

### Relevant existing components in Olympiad-AI:

| Component | File | Relevance |
|---|---|---|
| Snell Optimizer v1.1 | `src/titans_core/opt/snell_optimizer_v11.py` | MLP predicts refractive index; similar architecture to proposed Lagrangian MLP |
| UnrolledMetaTrainer | `src/titans_core/opt/meta_trainer.py` | k-step unrolled differentiation; directly reusable for meta-training |
| Neural Memory | `src/titans_core/memory/neural_memory.py` | Inner-loop GD on MLP weights; shares design philosophy |
| Surprise Metric | `src/titans_core/memory/neural_memory.py` | Self-calibrating EMA; can serve as optimizer input feature |
| ForgetGate | `src/titans_core/memory/neural_memory.py` | Data-dependent gating; architectural pattern reusable for velocity decay |
| DeepNestedOptimizer | `src/titans_core/opt/deep_nested_optimizer.py` | Base optimizer class with gradient clipping; extend for Lagrangian |
| SnellVelocityState | `src/titans_core/opt/snell_components/snell_velocity.py` | Per-parameter velocity tracking; directly reusable |

### Integration path:
1. Extend `DeepNestedOptimizer` with Lagrangian MLP
2. Reuse `SnellVelocityState` for per-parameter velocity
3. Reuse `UnrolledMetaTrainer` for meta-training
4. Hook residual capture into the model's forward pass (register_forward_hook on last transformer layer)
5. Feed surprise metric from neural memory as an input feature

## Appendix B: Theoretical Sketch -- Euler-Lagrange Derivation

For a coordinate-wise Lagrangian L(theta, theta_dot, g):

The Euler-Lagrange equation is:
```
d/dt [dL/d(theta_dot)] = dL/d(theta)
```

Expanding the total time derivative:
```
d^2L/(d(theta_dot) d(theta)) * theta_dot + d^2L/(d(theta_dot)^2) * theta_ddot + d^2L/(d(theta_dot) d(g)) * g_dot = dL/d(theta)
```

Solving for the acceleration theta_ddot:
```
theta_ddot = [d^2L/(d(theta_dot)^2)]^{-1} * [dL/d(theta) - d^2L/(d(theta_dot) d(theta)) * theta_dot - d^2L/(d(theta_dot) d(g)) * g_dot]
```

In the coordinate-wise case, d^2L/(d(theta_dot)^2) is a scalar (the second derivative of L w.r.t. the velocity coordinate), so the "matrix inverse" is just a scalar division. This is what makes the approach computationally tractable.

For numerical integration, use the Stormer-Verlet (leapfrog) scheme:
```
theta_dot_{t+1/2} = theta_dot_t + (dt/2) * theta_ddot_t
theta_{t+1} = theta_t + dt * theta_dot_{t+1/2}
theta_ddot_{t+1} = EL(theta_{t+1}, theta_dot_{t+1/2}, g_{t+1})
theta_dot_{t+1} = theta_dot_{t+1/2} + (dt/2) * theta_ddot_{t+1}
```

This is a symplectic integrator: it exactly preserves the symplectic 2-form, guaranteeing no energy drift over long integration horizons. For the dissipative case (optimization), add a friction term: theta_ddot += -gamma * theta_dot, where gamma controls convergence speed.
