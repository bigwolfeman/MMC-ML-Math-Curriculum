# Experimental Optimizers Overview
## Date: February 1, 2026

---

## Quick Reference

| Optimizer | Flag | Status | Best For |
|-----------|------|--------|----------|
| TrustOptimizer v1.3 | `--trust-optimizer` | ✅ Working | Fast iteration, 2D param classification |
| SnellOptimizerV11 | `--snell-optimizer` | ✅ Working | Physics-based adaptive LR |
| DeepNestedOptimizer | `--nested-optimizer` | ✅ Working | Multi-frequency updates |

---

## TrustOptimizer v1.3

**Location:** `src/titans_core/opt/trust_optimizer.py`

### Concept
Uses a 2D classification of parameters based on:
- **Activity**: How often the parameter has large gradients
- **Alignment**: How stable the gradient direction is over time

### Quadrant Framework

| Quadrant | Activity | Alignment | Trust | LR Behavior |
|----------|----------|-----------|-------|-------------|
| **CORE** | High | High | 0.9-1.0 | Let it run (high lr) |
| **SEARCHING** | High | Low | 0.4-0.6 | Be careful (medium lr) |
| **CONVERGED** | Low | High | 0.1-0.3 | Don't disturb (low lr) |
| **IRRELEVANT** | Low | Low | 0.05-0.2 | Don't recruit (low lr) |

### CLI Usage
```bash
python src/train_olympiad.py \
    --trust-optimizer \
    --trust-min-lr 0.3 \
    --trust-max-lr 2.0 \
    --trust-warmup-steps 100 \
    --no-neural-memory \
    [other args]
```

### Key Insight
The "inverted hypothesis" discovery: rarely active params have MORE stable gradients (~0.57) than frequently active params (~0.29). This is because low-gradient params are "done learning." The 2D framework accounts for this by considering BOTH dimensions.

### Performance
- ~800-900 samples/s throughput
- 50% faster than Snell optimizer
- Good convergence: loss 2.80 → 0.0002 by step 290

---

## SnellOptimizerV11

**Location:** `src/titans_core/opt/snell_optimizer_v11.py`

### Concept
Uses Snell's Law physics analogy:
- Gradient direction = light ray
- Parameter regions = different refractive indices
- LR adapts based on "velocity" through parameter space

### Key Features
- RefractiveIndexMLP predicts per-param refractive index
- Velocity state tracks momentum through "media"
- Meta-learning objective for the MLP

### CLI Usage
```bash
python src/train_olympiad.py \
    --snell-optimizer \
    --snell-meta-lr 1e-4 \
    [other args]
```

### Notes
- Slower throughput (~600 samples/s) due to MLP overhead
- Has `get_last_step_info()` for AMP compatibility
- Returns alignment_diagnostic data for analysis

---

## DeepNestedOptimizer

**Location:** `src/titans_core/opt/deep_nested_optimizer.py`

### Concept
Implements Nested Learning (NeurIPS 2025):
- Multi-frequency parameter updates
- Continuum memory system for state tracking
- L2 regression momentum

### Components
- `L2RegressionMomentum`: Momentum with L2 regularization
- `DirectUpdateMLP`: Learned update direction
- `ContinuumMemoryState`: Multi-frequency state tracking

### CLI Usage
```bash
python src/train_olympiad.py \
    --nested-optimizer \
    [other args]
```

---

## Other Optimizers

### DMGDOptimizer
- Deep Momentum Gradient Descent
- Uses MomentumMLP for learned momentum
- Location: `src/titans_core/opt/dmgd.py`

### ContinuumOptimizer
- Legacy optimizer with controller-modulated LRs
- Location: `src/titans_core/opt/continuum_optimizer.py`

---

## Common Patterns

### AMP Compatibility
All optimizers should implement `get_last_step_info()` for use with gradient scaling:
```python
def get_last_step_info(self) -> Dict[str, Any]:
    """Get step info from most recent step() call."""
    return getattr(self, '_last_step_info', {})
```

### Training Loop Integration
Optimizers may need `set_accuracy_reward()` for RL-style feedback:
```python
def set_accuracy_reward(self, accuracy: float):
    """Provided for compatibility with training loop."""
    self._last_accuracy = accuracy
```

---

## File Structure

```
src/titans_core/opt/
├── trust_optimizer.py         # TrustOptimizer v1.3 (2D framework)
├── snell_optimizer_v11.py     # Snell's Law v1.1.1
├── snell_optimizer.py         # Snell's Law v1.0 (legacy)
├── deep_nested_optimizer.py   # Nested Learning
├── dmgd.py                    # Deep Momentum GD
├── continuum_optimizer.py     # Legacy continuum
├── snell_components/
│   └── alignment_diagnostic.py # Gradient alignment analysis
└── __init__.py                # Exports all optimizers
```

---

## Choosing an Optimizer

1. **Fast iteration / prototyping**: TrustOptimizer v1.3
   - Fastest throughput, simple 2D classification

2. **Physics-based exploration**: SnellOptimizerV11
   - Interesting dynamics, slower but more principled

3. **Research on nested learning**: DeepNestedOptimizer
   - Multi-frequency updates, matches NeurIPS 2025 paper

4. **Baseline comparison**: AdamW (default)
   - No special flags needed
