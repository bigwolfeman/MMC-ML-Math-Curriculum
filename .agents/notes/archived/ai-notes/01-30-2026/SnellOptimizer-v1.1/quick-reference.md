# SnellOptimizer v1.1 Quick Reference

## Import

```python
from titans_core.opt import SnellOptimizerV11
```

## Initialization

```python
optimizer = SnellOptimizerV11(
    model,
    base_lr=1e-3,              # Base learning rate
    ema_window=50,             # EMA window for dn/dt (default: 50)
    n_min=0.3,                 # Min refractive index
    n_max=3.0,                 # Max refractive index
    momentum_base=0.9,         # Base momentum coefficient

    # Transition detection
    enable_transition_detector=True,
    transition_threshold_sigma=3.0,  # Z-score threshold
    min_steps_between_transitions=100,

    # Grok mode detection
    enable_grok_detector=True,
    grok_sparsity_threshold=0.01,

    # Coarse context
    coarse_recompute_interval=500,

    # Meta-learning
    meta_lr=1e-4,
    meta_update_freq=10,
)
```

## Training Loop

```python
for batch in dataloader:
    loss = model(batch)
    loss.backward()

    result = optimizer.step(loss.item())

    # Log key metrics
    print(f"Step {result['global_step']}")
    print(f"Phase: {result['phase']}")
    print(f"n_current: {result['n_current']}")

    if result['transition_detected']:
        print("⚠️  Phase transition detected!")

    if result.get('in_grok_mode'):
        print("🔥 Grokking mode active")
```

## Result Dictionary

```python
result = {
    'global_step': int,
    'n_current': Tensor[n_groups],        # Current refractive indices
    'lr_multipliers': Tensor[n_groups],   # LR multipliers (1/n)
    'ema_loss': Tensor,
    'phase': str,                         # "exploration" | "transition" | "grokking"
    'transition_detected': bool,
    'version': "v1.1",

    # If transition_detector enabled:
    'd2L_dt2': float,                     # Second derivative of loss
    'd2L_dt2_zscore': float,              # Z-score for transition detection

    # If grok_detector enabled:
    'in_grok_mode': bool,
    'shedding_event': bool,               # Gradient explosion detected
    'active_param_ratio': float,          # Fraction of params with significant grads
}
```

## Component Architecture

```
SnellOptimizerV11
│
├── TransitionDetector
│   └── Tracks d²L/dt² via EMA
│       - Spike detection (Z-score > 3.0)
│       - Phase labeling
│
├── GrokModeDetector
│   └── Analyzes gradient patterns
│       - Shrinking active params
│       - Gradient explosions
│
├── CoarseContextManager
│   └── Basin identification
│       - Recomputes at transitions
│       - Long-timescale EMA (~1000 steps)
│
├── RefractiveIndexMLPV11
│   └── n(θ) prediction
│       - Input: [6 stats + 1 context]
│       - Output: n per group in [n_min, n_max]
│
├── SnellVelocityState (per-parameter)
│   └── Momentum + dn/dt tracking
│       - EMA-based dn/dt (window=50)
│       - Velocity state
│
└── OpticalPathMetaLoss
    └── Meta-objective for n_mlp
        - Minimize: optical_path / loss_progress
        - Instability penalty
```

## Key Equations

### Snell Blend Weights
```python
# dn/dt > 0: entering denser → bend toward gradient
# dn/dt < 0: entering sparser → bend toward momentum

grad_weight = 0.5 + 0.35 * (1.0 - angle_ratio)
momentum_weight = 1.0 - grad_weight
```

### Velocity Update
```python
v_new = momentum_base * v + (1 - momentum_base) * grad

# Blend directions
blended_dir = grad_weight * grad_direction + momentum_weight * velocity_direction

# Apply with gradient magnitude
update = blended_dir * ||grad||
```

### Learning Rate
```python
lr_effective = base_lr / n_current
lr_effective = clamp(lr_effective, 0.1 * base_lr, 2.0 * base_lr)
```

### Meta-Objective
```python
optical_path = (n * ||step||).sum()
efficiency_loss = optical_path / loss_progress
instability = (d²L/dt²)² / loss_progress
regularization = penalty_if(n < 0.3 or n > 3.0)

meta_loss = efficiency + 0.1 * instability + 0.01 * regularization
# During transitions: 3x instability weight
```

## Checkpointing

```python
# Save
state = optimizer.state_dict()
torch.save(state, "optimizer.pt")

# Load
state = torch.load("optimizer.pt")
optimizer.load_state_dict(state)
```

State includes:
- n_mlp weights
- All detector states (transition, grok)
- Coarse context (basin_id, EMAs)
- Per-parameter velocity + dn/dt
- Meta-loss function state

## Differences from v1.0

| Feature | v1.0 | v1.1 |
|---------|------|------|
| Blend direction | ❌ Backwards | ✅ Fixed (dense→grad) |
| Escape hatch | `snell_strength` | ❌ Removed |
| dn/dt estimation | Finite difference | ✅ EMA (window=50) |
| Transition detection | None | ✅ d²L/dt² spike |
| Grok mode detection | None | ✅ Gradient sparsity |
| Hierarchical context | None | ✅ Coarse/fine split |
| Meta-objective | Ad-hoc | ✅ Optical path (Fermat) |

## Ablation Switches

All detectors can be disabled:

```python
optimizer = SnellOptimizerV11(
    model,
    enable_transition_detector=False,  # Disable d²L/dt² detection
    enable_grok_detector=False,        # Disable sparsity analysis
    # ... coarse context always enabled (core to v1.1)
)
```

## Component Imports (for debugging)

```python
from titans_core.opt.snell_components import (
    TransitionDetector,
    GrokModeDetector,
    CoarseContextManager,
    SnellVelocityState,
    compute_snell_blend_weights,
    OpticalPathMetaLoss,
)

# Use components standalone
detector = TransitionDetector(window_size=100, spike_threshold_sigma=3.0)
info = detector.update(loss_value)
print(info['transition_detected'], info['phase'])
```
