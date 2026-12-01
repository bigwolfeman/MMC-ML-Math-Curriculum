# SnellOptimizer: Nested Improvement Strategy
## Date: January 31, 2026

---

## The Fundamental Issue

The meta-objective is asking: **"Did this n value make training better?"**

But this is the wrong question because:
1. Early training: everything improves → n_mlp learns "all n is good"
2. Late training: loss plateaus → no signal
3. No exploration incentive → converges to constant

---

## Reframing the Meta-Objective

The Snell physics says: **n should be high where the landscape is "dense"** (high curvature, steep gradients, bumpy terrain).

Instead of asking "did n help?", ask: **"did n accurately describe the landscape density?"**

This gives immediate, dense signal:
```python
# Predict landscape density
n_pred = n_mlp(stats)

# Measure actual density (next k steps)
actual_grad_activity = collect_grad_stats(k_steps)  # norm, variance, direction changes

# Meta-loss: n should predict gradient activity
meta_loss = MSE(n_pred, actual_grad_activity_normalized)
```

**Why this works**: You're training n_mlp to be a landscape density estimator, not an optimizer. The optimizer *uses* accurate n to refract correctly. If n accurately predicts "bumpy ahead", the Snell physics handles the rest.

---

## Recommended Path

### Step 1: Direct Physics Mode (Quick Win)

Test this immediately - no learning required:
```python
def compute_n_direct(grad_norm, alignment, d2L_dt2, grad_variance):
    """
    n = density indicator from observable quantities

    High n (dense, slow down):
      - High grad variance (bumpy)
      - High |d²L/dt²| (approaching transition)
      - Low alignment (momentum fighting gradient)

    Low n (sparse, speed up):
      - Low grad variance (smooth)
      - Low |d²L/dt²| (stable region)
      - High alignment (momentum agrees with gradient)
    """
    n_base = 1.0

    # Acceleration term (Euler disc dynamics)
    accel_factor = 1.0 + 0.5 * torch.tanh(d2L_dt2.abs() * 10)

    # Alignment term (trust indicator)
    trust_factor = 1.0 - 0.3 * alignment  # alignment in [-1, 1]

    # Gradient variance term (bumpiness)
    variance_factor = 1.0 + 0.2 * grad_variance.clamp(0, 5)

    return n_base * accel_factor * trust_factor * variance_factor
```

This tests if the Snell physics helps *at all* before adding learning complexity.

### Step 2: TrustOptimizer Validation

Run the AlignmentDiagnostic. The hypothesis is testable:

```python
# Track per-parameter gradient direction stability
alignment_ema[p] = 0.99 * alignment_ema[p] + 0.01 * cosine_sim(grad_t, grad_{t-1})

# After training, correlate with:
# - Weight magnitude change (did it move a lot?)
# - Contribution to loss (ablation study)
# - Distance from initialization
```

If high-alignment parameters are indeed "core" weights that generalize, you have a principled signal for n without learning.

### Step 3: Better Meta-Objective (If Learning Needed)

If direct physics isn't enough and you want learned n:

```python
class GradientPredictionMetaLoss:
    """
    n_mlp learns to predict future gradient behavior.
    This is verifiable and provides dense signal.
    """
    def __init__(self, prediction_horizon=10):
        self.grad_history = []
        self.n_history = []

    def compute(self, n_pred, current_grad_stats):
        # Store for later verification
        self.grad_history.append(current_grad_stats)
        self.n_history.append(n_pred.detach())

        if len(self.grad_history) < self.prediction_horizon:
            return torch.tensor(0.0)  # Not enough data

        # What did n_mlp predict k steps ago?
        past_n = self.n_history[-self.prediction_horizon]

        # What actually happened to gradients?
        recent_grads = self.grad_history[-self.prediction_horizon:]
        actual_activity = compute_activity(recent_grads)  # norm variance, direction changes

        # n should correlate with activity
        # High n predictions should precede high-activity regions
        correlation = pearson_correlation(past_n, actual_activity)

        # Maximize correlation (negative loss)
        return -correlation
```

---

## The Nested Optimizer Angle

Signals available from nested optimizer and their use for n:

| Signal | What It Tells You | How to Use for n |
|--------|-------------------|------------------|
| Outer gradient | Direction of "meta-improvement" | Weight toward outer grad when n is low (fast lane) |
| Inner gradient | Direction of "immediate loss reduction" | Standard gradient signal |
| Gradient alignment (inner/outer) | Whether short-term helps long-term | High alignment → lower n (trustworthy region) |
| Controller output | Existing meta-learning signal | Could condition n_mlp on controller state |

The nested structure gives you a natural curriculum: **outer loop = coarse navigation, inner loop = fine navigation**. The n could modulate how much to trust inner vs outer.

---

## Summary

1. **Try direct physics first** (`n_mode=trajectory` or the formula above) - establishes whether Snell physics helps at all
2. **Run AlignmentDiagnostic** - validates TrustOptimizer hypothesis
3. **If learning needed**: Change meta-objective from "loss improvement" to "gradient prediction"
4. **Leverage nested structure**: n could blend inner/outer optimizer signals

The physics is sound. The problem is entirely in "what should n_mlp learn?" and the answer is: **learn to predict landscape characteristics, not optimizer outcomes**.
