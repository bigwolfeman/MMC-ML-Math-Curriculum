# SnellOptimizer v1.1 Implementation Summary

**Implementation Date:** 2026-01-30
**Status:** Complete
**All files created and syntax-verified**

## Files Created

### Component Files (snell_components/)

All components created in both locations:
- `/src/titans_core/opt/snell_components/`
- `/src/models/titans_core/opt/snell_components/`

1. **`__init__.py`** (684 bytes)
   - Package initialization with all exports
   - Clean interface for component imports

2. **`transition_detector.py`** (5,707 bytes)
   - `TransitionDetector` class
   - d²L/dt² spike analysis via EMA (window=50)
   - Z-score based transition detection (threshold σ=3.0)
   - Phase labeling: exploration → transition → grokking
   - Full state_dict/load_state_dict support

3. **`grok_detector.py`** (4,177 bytes)
   - `GrokModeDetector` class
   - Gradient sparsity tracking (threshold=0.01)
   - Parameter update count analysis
   - Gradient explosion detection (shedding events)
   - Shrinking active params over 100-step window

4. **`coarse_context.py`** (4,015 bytes)
   - `CoarseContextManager` class
   - Hierarchical context (quasi-static between transitions)
   - Long-timescale EMA (decay=0.999, ~1000 steps)
   - Recomputes at transitions or every 500 steps
   - Basin ID tracking for meta-learning

5. **`snell_velocity.py`** (2,911 bytes)
   - `SnellVelocityState` class
   - Per-parameter velocity (momentum) tracking
   - EMA-based dn/dt with configurable window (default=50)
   - History tracking for debugging (last 10 n values)
   - Full checkpointing support

6. **`blend_weights.py`** (3,264 bytes)
   - `compute_snell_blend_weights()` function
   - **FIXED PHYSICS DIRECTION:**
     - dense (dn/dt > 0) → blend toward gradient
     - sparse (dn/dt < 0) → blend toward momentum
   - Proper Snell's law implementation with incident angles
   - Total internal reflection handling
   - No escape hatches - commits to physics

7. **`meta_objective.py`** (3,838 bytes)
   - `OpticalPathMetaLoss` class
   - Fermat's principle: minimize optical_path / loss_progress
   - Instability penalty (d²L/dt² during transitions)
   - Regularization to prevent n collapse
   - Efficiency-based meta-learning

### Main Optimizer Files

8. **`snell_optimizer_v11.py`** (21K, both locations)
   - `SnellOptimizerV11` class (extends DeepNestedOptimizer)
   - `RefractiveIndexMLPV11` class (7-input MLP: 6 stats + 1 context)
   - **Key Changes from v1.0:**
     - ❌ Removed `snell_strength` escape hatch
     - ✅ Fixed blend direction (dense→gradient, sparse→momentum)
     - ✅ EMA window=50 (empirically validated)
     - ✅ Integrated all v1.1 components
     - ✅ Proper state_dict/load_state_dict for all components
   - **Step Method:**
     1. Transition detection
     2. Grok mode detection
     3. Compute stats (6 features)
     4. Update coarse context (on transition or periodic)
     5. Predict n(θ) with hierarchical context
     6. Compute Snell blend weights (per-parameter)
     7. Apply direction blending + momentum updates
     8. Meta-update n_mlp via optical path objective

### Updated Files

9. **`src/titans_core/opt/__init__.py`**
   - Added imports for `SnellOptimizerV11`, `RefractiveIndexMLPV11`
   - Added to `__all__` exports

10. **`src/models/titans_core/opt/__init__.py`**
    - Identical updates for symmetry

## Architecture Verification

```
SnellOptimizerV11
├── TransitionDetector (d²L/dt² spike detection)
├── GrokModeDetector (gradient sparsity analysis)
├── CoarseContextManager (basin identification)
├── RefractiveIndexMLPV11 (6+1 → n prediction)
├── OpticalPathMetaLoss (Fermat's principle)
└── SnellVelocityState (per-param, EMA dn/dt)
```

## Key Implementation Details

### EMA Configuration
- **Window:** 50 steps (empirically validated)
- **Decay:** 0.98 (computed as `1.0 - 1.0/window`)
- **Used for:** dn/dt smoothing, d²L/dt² variance estimation

### Physics Direction (FIXED)
```python
# dn/dt > 0: entering denser region
# → angle_ratio < 1 → grad_weight increases
# → blend toward gradient (normal)

# dn/dt < 0: entering sparser region
# → angle_ratio > 1 → grad_weight decreases
# → blend toward momentum (tangent)
```

### Transition Handling
When transition detected:
1. Increment basin_id
2. Recompute coarse context
3. Decay all velocities by 0.5
4. Clear n_history (fresh start in new basin)

### Meta-Learning Objective
```python
efficiency_loss = (n * ||step||).sum() / loss_progress
instability_penalty = (d²L/dt²)² / loss_progress
regularization = penalty_if(n < 0.3 or n > 3.0)

meta_loss = efficiency + 0.1 * instability + 0.01 * regularization
# 3x instability weight during transitions
```

## Syntax Verification

All files passed Python syntax checks:
```bash
python3 -m py_compile [file].py
```

✅ transition_detector.py
✅ grok_detector.py
✅ coarse_context.py
✅ snell_velocity.py
✅ blend_weights.py
✅ meta_objective.py
✅ snell_optimizer_v11.py

## File Locations

### Source Directory
```
src/titans_core/opt/
├── snell_components/
│   ├── __init__.py
│   ├── transition_detector.py
│   ├── grok_detector.py
│   ├── coarse_context.py
│   ├── snell_velocity.py
│   ├── blend_weights.py
│   └── meta_objective.py
├── snell_optimizer_v11.py
└── __init__.py (updated)
```

### Models Directory (mirror)
```
src/models/titans_core/opt/
├── snell_components/
│   ├── __init__.py
│   ├── transition_detector.py
│   ├── grok_detector.py
│   ├── coarse_context.py
│   ├── snell_velocity.py
│   ├── blend_weights.py
│   └── meta_objective.py
├── snell_optimizer_v11.py
└── __init__.py (updated)
```

## Usage Example

```python
from titans_core.opt import SnellOptimizerV11

optimizer = SnellOptimizerV11(
    model,
    base_lr=1e-3,
    ema_window=50,                    # EMA window for dn/dt
    enable_transition_detector=True,  # d²L/dt² spike detection
    enable_grok_detector=True,        # Gradient sparsity tracking
    transition_threshold_sigma=3.0,   # Z-score for transitions
    coarse_recompute_interval=500,    # Periodic context refresh
    n_min=0.3,
    n_max=3.0,
    momentum_base=0.9,
    meta_lr=1e-4,
    meta_update_freq=10,
)

# Training loop
for batch in dataloader:
    loss = model(batch)
    loss.backward()

    result = optimizer.step(loss.item())

    # Result dict includes:
    # - n_current: [n_groups] refractive indices
    # - phase: "exploration" | "transition" | "grokking"
    # - transition_detected: bool
    # - d2L_dt2, d2L_dt2_zscore
    # - in_grok_mode, shedding_event, active_param_ratio
```

## Next Steps

The user mentioned they will handle CLI arguments separately for `train_olympiad.py`.

### Suggested CLI Arguments (from implementation plan)

```python
# From implementation-plan.md Phase 7
parser.add_argument("--snell-version", default="v1.1", choices=["v1.0", "v1.1"])
parser.add_argument("--snell-ema-window", type=int, default=50)
parser.add_argument("--snell-transition-detector", action="store_true", default=True)
parser.add_argument("--no-snell-transition-detector", action="store_false", dest="snell_transition_detector")
parser.add_argument("--snell-transition-threshold", type=float, default=3.0)
parser.add_argument("--snell-grok-detector", action="store_true", default=True)
parser.add_argument("--no-snell-grok-detector", action="store_false", dest="snell_grok_detector")
parser.add_argument("--snell-coarse-interval", type=int, default=500)
```

## Implementation Confidence

**9/10** - All components implemented according to spec with the following notes:

**Strengths:**
- All 8 components created exactly as specified in implementation plan
- Physics direction fixed (dense→gradient, sparse→momentum)
- No escape hatches (snell_strength removed)
- EMA window=50 as empirically validated
- Full checkpointing support for all components
- Clean modular architecture
- All syntax verified

**Minor uncertainties:**
- Haven't tested with actual model/training (requires torch environment)
- Meta-objective hyperparameters (instability_weight=0.1, reg_weight=0.01) may need tuning
- Interaction with DeepNestedOptimizer parent class needs validation in practice

**Why not 10/10:**
The implementation is complete and syntactically correct, but hasn't been tested in a full training run to verify numerical stability and expected behavior. The physics implementation is theoretically sound, but empirical validation is needed to confirm the fixed direction (dense→gradient) produces the intended grokking behavior.
