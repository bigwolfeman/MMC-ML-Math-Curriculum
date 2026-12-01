# SnellOptimizer Status Report
## For: AI Expert Consultation
## Date: January 31, 2026

---

## Executive Summary

We implemented the Snell's Law optimizer concept treating loss landscapes as graded-index optical media. After extensive debugging, we have a **working hybrid implementation** that converges well, but the **meta-learning component (n_mlp) is not adapting** during training. We need guidance on how to provide stronger gradient signals to the learned refractive index network.

---

## What We Built

### Core Architecture: SnellOptimizerV11

```
┌─────────────────────────────────────────────────────────────┐
│                    SnellOptimizerV11                        │
├─────────────────────────────────────────────────────────────┤
│  Inputs:                                                    │
│    - Gradient g                                             │
│    - Momentum v (tracked per-param)                         │
│    - Stats: [grad_norm, param_norm, depth, momentum_norm,   │
│              momentum_alignment, d²L/dt²]                   │
│                                                             │
│  n_mlp(stats) → n(θ) refractive index per group            │
│                                                             │
│  Direction Blending (Snell Physics):                        │
│    dn/dt = temporal derivative of n                         │
│    grad_weight, mom_weight = snell_blend_weights(dn/dt, n)  │
│    blended_grad = grad_weight * g + mom_weight * v          │
│                                                             │
│  Magnitude (AdamW):                                         │
│    blended_grad rescaled to ||g||                           │
│    AdamW applies variance normalization                     │
│    effective_lr = base_lr * (1/n)                           │
│                                                             │
│  Meta-Objective:                                            │
│    if loss_improved: reinforce current n values             │
│    if loss_worsened: push away from current n values        │
└─────────────────────────────────────────────────────────────┘
```

### Key Components

1. **RefractiveIndexMLPV11**: Predicts n(θ) from gradient statistics
   - Input: 7 features (grad_norm, param_norm, depth, momentum_norm, alignment, d²L/dt², coarse_context)
   - Output: n per parameter group, bounded [0.1, 10.0]
   - lr_mult = 1/n, clamped to [0.05, 5.0]

2. **SnellVelocityState**: Per-parameter momentum tracking
   - Tracks velocity (momentum accumulation)
   - EMA-smoothed dn/dt for blend weight computation

3. **compute_snell_blend_weights**: The core Snell physics
   - Uses Snell's law: n₁sin(θ₁) = n₂sin(θ₂)
   - dn/dt > 0 (entering dense region) → bend toward gradient
   - dn/dt < 0 (entering sparse region) → bend toward momentum

4. **TransitionDetector**: Detects phase transitions via d²L/dt² spikes

5. **GrokModeDetector**: Detects grokking via gradient sparsity

6. **AlignmentDiagnostic**: Validates TrustOptimizer hypothesis (built but untested)

---

## What We Tested

### Experiment 1: Original Snell Velocity Updates (FAILED)

**Problem**: Pure SGD-style updates without Adam's variance normalization.

```
Results:
- Loss at step 2000: 6.637 (should be ~0.01)
- lr_mult/std: 0 (no adaptation)
- All layers same LR multiplier
```

**Root causes identified**:
1. `state.velocity = update` instead of `state.velocity = v_new` (broken momentum)
2. Update magnitude scaled by grad.norm() only (lost momentum info)
3. Missing per-parameter adaptive LR (no variance normalization)

### Experiment 2: Hybrid Snell + AdamW (WORKS)

**Fix**: Blend gradient direction via Snell physics, let AdamW handle magnitude.

```python
# Phase 1: Snell direction blending
blended = grad_weight * grad + mom_weight * v_new
param.grad = blended * (grad.norm() / blended.norm())

# Phase 2: AdamW handles variance normalization
self.base_optimizer.step()
```

```
Results:
- Loss < 0.01 by step 210 (target was 1600)
- Loss → 0.0 by step 900
- Training converges well
```

### Experiment 3: Snell vs Baseline Comparison

| Metric | Snell v1.1.1 | DeepNestedOptimizer | Plain AdamW |
|--------|--------------|---------------------|-------------|
| Final Stage | 2c | 2j | (running) |
| Throughput | ~600 samples/s | ~700 samples/s | ~380 samples/s |
| lr_mult/std | ~0 (stuck) | 0.02-0.10 (dynamic) | N/A |
| Loss quality | Lower when running | Higher | TBD |

**Key observation**: Snell had **lower loss** at comparable steps, but the n_mlp wasn't learning any differentiation (all groups same LR).

### Experiment 4: Expanded Bounds + Fixed Init

**Changes**:
- n bounds: [0.3, 3.0] → [0.1, 10.0]
- lr_mult clamp: [0.1, 2.0] → [0.05, 5.0]
- Fixed initialization to output n=1.0 (was outputting n=5.0 due to sigmoid midpoint)

```
Results:
- LR now starts at 3.00e-04 (full base_lr) instead of 5.94e-05
- Training converges faster
- BUT: LR stays stuck at 3.00e-04 (n_mlp not learning)
```

---

## Current Problem: Meta-Objective Provides No Signal

The meta-objective uses loss-improvement correlation:

```python
loss_improvement = loss_start - loss_end  # Over meta_update_freq window

if loss_improvement > 0:
    target_mult = current_mult  # Reinforce
else:
    target_mult = 1.0 - (current_mult - 1.0)  # Flip

meta_loss = MSE(predicted_mult, target_mult)
```

**Why it fails**:
1. When loss → 0, loss_improvement → 0 (no signal either way)
2. Early training: loss improvement is always positive (n_mlp learns "keep doing what you're doing")
3. No exploration incentive (n_mlp converges to constant output)

**Contrast with DeepNestedOptimizer**:
The baseline's NestedController has a different meta-objective that provides signal even when loss is low. It uses gradient statistics more directly.

---

## Untested Designs

### 1. TrustOptimizer (v1.2 Concept)

**Hypothesis**: Core weights (that generalize) have stable gradient direction. Helper weights (that memorize) have noisy gradient direction.

**Signal**: Per-parameter gradient alignment (cosine similarity over time)
- High alignment → low n → trusted weight → move freely
- Low alignment → high n → untrusted weight → restrict movement

**Status**: AlignmentDiagnostic built but never run. This would tell us if the hypothesis holds before implementing.

### 2. Alternative n_modes

We only tested `n_mode=learned`. Untested modes:

| Mode | Description | Potential |
|------|-------------|-----------|
| `gradient` | n ∝ \|\|∇f\|\|² | No learning needed, direct physics |
| `trajectory` | n ∝ \|d²L/dt²\| | Captures phase transitions |
| `hybrid` | n = learned × trajectory | Best of both |

### 3. Different Meta-Objectives

Ideas discussed but not implemented:

1. **Gradient norm correlation**: Reward n values that correlate with gradient magnitude changes
2. **Curiosity bonus**: Add entropy term to encourage n_mlp exploration
3. **Path length minimization**: Original optical path concept (had disconnected gradients)
4. **Unrolled meta-learning**: k-step unrolling for meta-gradient (expensive)

---

## Architecture Options for Stronger Signals

### Option A: BERT-style Meta-Controller

```
┌──────────────────────────────────────────────────────────┐
│                  MetaControllerBERT                       │
├──────────────────────────────────────────────────────────┤
│  Input: Sequence of (grad_stats, loss_delta) per step    │
│                                                          │
│  [CLS] [step_t-k] [step_t-k+1] ... [step_t] [SEP]       │
│                                                          │
│  BERT Encoder (small: 2 layers, 64 dim)                  │
│                                                          │
│  [CLS] embedding → n_pred per group                      │
│                                                          │
│  Trained via:                                            │
│    - Masked step prediction (reconstruction)             │
│    - Next-step loss prediction (forecasting)             │
│    - Contrastive: similar trajectories → similar n       │
└──────────────────────────────────────────────────────────┘
```

### Option B: Reinforcement Learning Meta-Objective

```
State: [grad_stats, loss_history, n_history]
Action: n values per group
Reward: -loss_delta (negative loss improvement)

Policy: n_mlp
Value: critic network

PPO/SAC training instead of supervised correlation
```

### Option C: Information-Theoretic Objective

```
Maximize: I(n ; future_gradients | current_stats)
Minimize: H(n | current_stats)  # Encourage determinism

n should be predictive of future gradient behavior
```

### Option D: Direct Physics (No Learning)

```
n = f(grad_norm, momentum_alignment, d²L/dt²)

# Example:
n = n_base * (1 + α * |d²L/dt²|) * (1 - β * alignment)

# High acceleration → high n (slow down)
# High alignment → low n (on track, speed up)
```

---

## Questions for the Expert

1. **Meta-objective design**: Given that loss-improvement correlation fails when loss is low, what alternative signal would you recommend? The n_mlp needs to learn differentiation between parameter groups even when training is going well.

2. **TrustOptimizer hypothesis**: Should we run the AlignmentDiagnostic first to validate whether gradient stability distinguishes core from helper weights? If true, this could be a simpler and more principled signal than learned n.

3. **Physics vs Learning**: The direct physics modes (`gradient`, `trajectory`) don't require learning. Should we try these first to establish a baseline before adding learned components?

4. **Throughput tradeoff**: The Snell direction blending adds ~15% overhead. Is there a way to implement this as a fused CUDA kernel, or should we accept the overhead for the physics benefits?

5. **Multi-scale n**: Currently n is per-group (13 groups for 11 layers). Should we try per-parameter n (much more expensive) or hierarchical n (coarse basin + fine navigation)?

---

## Proposed Next Steps

1. **Quick win**: Test `n_mode=trajectory` (d²L/dt² based, no learning needed)
2. **Validate hypothesis**: Run AlignmentDiagnostic to check TrustOptimizer premise
3. **Alternative meta-objective**: Implement gradient-norm correlation objective
4. **Long run**: Full comparison on stages 2a→2j with best configuration

---

## Files Reference

```
src/titans_core/opt/
├── snell_optimizer_v11.py          # Main optimizer (SnellOptimizerV11)
├── snell_components/
│   ├── blend_weights.py            # compute_snell_blend_weights
│   ├── snell_velocity.py           # SnellVelocityState
│   ├── transition_detector.py      # TransitionDetector
│   ├── grok_detector.py            # GrokModeDetector
│   ├── coarse_context.py           # CoarseContextManager
│   ├── meta_objective.py           # OpticalPathMetaLoss (deprecated)
│   └── alignment_diagnostic.py     # AlignmentDiagnostic (untested)
└── deep_nested_optimizer.py        # Baseline for comparison
```

---

## Summary

We have a **working Snell optimizer** that converges well, but the **learned component isn't learning**. The physics (direction blending) works, but the meta-objective provides no signal when training is going well. We need either:
1. A different meta-objective that provides signal regardless of loss
2. A non-learned approach (direct physics modes)
3. The TrustOptimizer alternative (gradient stability signal)

Your guidance on which path to pursue would be invaluable.
