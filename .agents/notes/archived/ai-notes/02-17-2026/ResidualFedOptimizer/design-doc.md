# Residual-Fed Lagrangian Optimizer — Design Document

**Date:** 2026-02-17
**Status:** Implementation
**Related:** [Feasibility Report](./feasibility-report.md)

---

## 1. Overview

A learned optimizer that outputs a scalar Lagrangian per parameter coordinate, derives updates via Euler-Lagrange equations, and optionally uses the model's last-layer residual stream as proprioceptive input. Gated behind `--lagrangian-optimizer`.

### Why Lagrangian structure?
- **Energy conservation** bounds velocity growth → prevents divergence without manual clipping
- **Symplectic integration** (Stormer-Verlet) preserves phase space volume → no energy drift
- **Inductive bias** — the MLP learns energy structure, not arbitrary update rules → better generalization across curriculum stages
- Coordinate-wise operation makes the Euler-Lagrange Hessian a **scalar** → 2 autograd calls, not a matrix inverse

### Why residual feedback?
- Residuals encode representational quality, confidence structure, and feature entanglement that gradients compress away
- Two models with identical gradient norms can have wildly different residual distributions → the optimizer can distinguish them
- 1-step delay breaks the tight feedback loop (computed this step, used next step)

---

## 2. Architecture

```
LagrangianOptimizer(torch.optim.Optimizer)
│
├── lagrangian_mlp: nn.Sequential
│   ├── Linear(14, 64) + SiLU
│   ├── Linear(64, 64) + SiLU
│   └── Linear(64, 1)          # → scalar Lagrangian L_φ
│
├── Per-parameter state (in self.state[p]):
│   ├── velocity: torch.zeros_like(p, dtype=bf16)
│   ├── m: gradient EMA (β1=0.9)
│   ├── v: squared gradient EMA (β2=0.999)
│   └── step: int
│
├── Residual stats buffer:
│   ├── r_mean, r_var, r_kurtosis, r_l1: float
│   └── Updated via update_residual_stats()
│
├── Loss tracking:
│   ├── loss_ema: EMA of loss values
│   └── loss_prev: previous loss for delta
│
└── Integrator: Stormer-Verlet (symplectic leapfrog)
```

### Input features (14-dim, coordinate-wise):

| # | Feature | Description |
|---|---------|-------------|
| 0 | g | Current gradient |
| 1 | g² | Gradient squared |
| 2 | m | Gradient EMA |
| 3 | √v | Sqrt of squared gradient EMA |
| 4 | \|θ\| | Parameter absolute value |
| 5 | \|g\| | Gradient absolute value |
| 6 | sin(t/1000) | Positional encoding (step) |
| 7 | cos(t/1000) | Positional encoding (step) |
| 8 | r_mean | Residual stream mean (0 if disabled) |
| 9 | r_var | Residual stream variance (0 if disabled) |
| 10 | r_kurtosis | Residual stream kurtosis (0 if disabled) |
| 11 | r_l1 | Residual stream L1 norm (0 if disabled) |
| 12 | loss_ema | Loss EMA |
| 13 | loss_delta | Loss change (current - ema) |

### Euler-Lagrange update derivation:

```
Given L_φ(θ, θ̇, g) from the MLP:

1. Compute dL/dθ̇ via autograd (1st derivative of L w.r.t. velocity feature)
2. Compute d²L/d(θ̇)² via autograd (2nd derivative — a SCALAR)
3. Euler-Lagrange: θ̈ = [d²L/d(θ̇)²]⁻¹ · [dL/dθ − cross_terms]
4. Stormer-Verlet integration:
   θ̇_{t+½} = θ̇_t + (dt/2) · θ̈_t
   θ_{t+1}  = θ_t + dt · θ̇_{t+½}
   θ̈_{t+1} = EL(θ_{t+1}, θ̇_{t+½}, g_{t+1})   [computed next step]
   θ̇_{t+1}  = θ̇_{t+½} + (dt/2) · θ̈_{t+1}
5. Add dissipation: θ̈ += −γ · θ̇  (friction for convergence)
```

Because we operate coordinate-wise, `d²L/d(θ̇)²` is a scalar per parameter — no matrix inverse needed.

### Warmup schedule (proven pattern from neural memory):

```
Steps 0 → warmup:           alpha=0 (pure AdamW fallback)
Steps warmup → warmup+ramp: alpha linearly 0→1 (blend)
Steps warmup+ramp →:        alpha=1.0 (full Lagrangian)

update = (1 - alpha) * adam_update + alpha * lagrangian_update
```

---

## 3. Integration Points

### train_olympiad.py
- CLI args: `--lagrangian-optimizer`, `--lagrangian-warmup-steps`, `--lagrangian-rampup-steps`, `--lagrangian-use-residuals`, `--lagrangian-velocity-clamp`, `--lagrangian-mlp-hidden`
- Instantiation: new `elif use_lagrangian:` branch in optimizer setup (~line 2560)
- Logging: `lagrangian/energy`, `lagrangian/velocity_norm`, `lagrangian/alpha`, `lagrangian/r_*` metrics

### professor_forcing.py
- After `hidden_tf` is computed (line 632), compress to stats and call `optimizer.update_residual_stats(stats)` if optimizer has that method
- Gated: `if hasattr(gen_optimizer, 'update_residual_stats'):`

### train_step_jepa (if needed later)
- Use `register_forward_hook` on last transformer block to capture residuals
- Not implemented in Phase 1

---

## 4. Stability Safeguards

1. **Velocity clamping** — `velocity.clamp_(-max_vel, max_vel)` after each update (default 1.0)
2. **Warmup schedule** — pure Adam during early training when residuals are noise
3. **1-step delayed residuals** — breaks tight feedback loop
4. **Lagrangian energy conservation** — symplectic integrator prevents energy drift
5. **Dissipation term** — friction `−γ·θ̇` ensures convergence (not just orbit)
6. **Hessian safety** — clamp `d²L/d(θ̇)²` away from zero to prevent division explosion

---

## 5. CLI Reference

```bash
# Basic usage
python src/train_olympiad.py --lagrangian-optimizer --start-stage 0

# With residual feedback (Phase 2)
python src/train_olympiad.py --lagrangian-optimizer --lagrangian-use-residuals

# Full config
python src/train_olympiad.py \
  --lagrangian-optimizer \
  --lagrangian-warmup-steps 500 \
  --lagrangian-rampup-steps 500 \
  --lagrangian-use-residuals \
  --lagrangian-velocity-clamp 1.0 \
  --lagrangian-mlp-hidden 64
```

---

## 6. Experiment Plan

| Phase | What | Success Criterion |
|-------|------|-------------------|
| 1 | Lagrangian-only on blueberry, Stage 2.1 | Converges within 2x Adam steps |
| 2 | Add residual feedback | Faster graduation than Phase 1 |
| 3 | Meta-training via UnrolledMetaTrainer | >20% fewer steps to graduation |
| 4 | Full curriculum integration | Stable through Stage 2.12 |

---

## 7. File Map

```
src/titans_core/opt/lagrangian_optimizer.py     # Primary implementation
src/models/titans_core/opt/lagrangian_optimizer.py  # Synced copy
src/train_olympiad.py                           # CLI + instantiation + logging
src/olympiad_data/training/professor_forcing.py # Residual capture hook
```
