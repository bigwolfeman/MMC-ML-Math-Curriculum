# SnellOptimizer User Guide

## Overview

The SnellOptimizer treats the loss landscape as an **optical medium** with spatially varying refractive index n(θ). Parameter updates "refract" according to Snell's law, naturally routing optimization paths through low-n regions (Plateau borders in the foam-like landscape topology).

**Key insight**: Loss landscapes are multifractal foam (Ly & Gong 2025). The optimizer should navigate along the "cracks" (Plateau borders) between bubbles rather than trying to push through bubble walls.

---

## Quick Start

### SnellOptimizer v1.1 (Recommended)

```bash
python src/train_olympiad.py \
    --snell-optimizer-v11 \
    --snell-ema-window 50 \
    --snell-n-mode learned \
    --meta-update-freq 100 \
    --learning-rate 1e-3 \
    --max-steps 200000
```

### SnellOptimizer v1.0 (Legacy)

```bash
python src/train_olympiad.py \
    --snell-optimizer-v1 \
    --snell-n-mode hybrid \
    --snell-strength 0.5 \
    --meta-update-freq 100 \
    --learning-rate 1e-3 \
    --max-steps 200000
```

---

## Version Comparison

| Feature | v1.0 | v1.1 |
|---------|------|------|
| Physics direction | **Wrong** (dense→momentum) | **Correct** (dense→gradient) |
| Escape hatch | `snell_strength` blend | None (commits to physics) |
| Transition detection | None | d²L/dt² spike detection |
| Grok mode detection | None | Gradient sparsity tracking |
| Hierarchical context | None | Coarse basin + fine navigation |
| Meta-objective | Heuristic | Optical path minimization |
| EMA smoothing | Basic | Configurable window (default 50) |
| Performance | GPU syncs in loops | Fused ops, single sync |

**Recommendation**: Use v1.1 unless you need to compare against the original formulation.

---

## CLI Arguments

### v1.0 Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--snell-optimizer-v1` | false | Enable SnellOptimizer v1.0 |
| `--snell-n-mode` | hybrid | How to compute n(θ): learned, gradient, trajectory, hybrid |
| `--snell-strength` | 0.5 | Blend factor (0=pure GD, 1=full Snell) |
| `--snell-direction-bending` | false | Enable Phase 2 direction steering |

### v1.1 Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--snell-optimizer-v11` | false | Enable SnellOptimizer v1.1 |
| `--snell-ema-window` | 50 | EMA window for dn/dt smoothing |
| `--snell-n-mode` | learned | How to compute n(θ) |
| `--snell-transition-threshold` | 3.0 | Z-score threshold for transition detection |
| `--no-snell-transition-detector` | false | Disable phase transition detection |
| `--no-snell-grok-detector` | false | Disable grok mode detection |
| `--snell-coarse-interval` | 500 | Steps between coarse context updates |

### Common Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--meta-update-freq` | 100 | Steps between meta-optimizer updates |
| `--learning-rate` | 1e-3 | Base learning rate |
| `--weight-decay` | 0.01 | Weight decay coefficient |
| `--warmup-steps` | 1000 | Warmup steps for meta-optimizer |

---

## n(θ) Modes Explained

### `learned` (Recommended for v1.1)
- MLP predicts n from gradient/momentum statistics
- Most flexible, adapts to landscape structure
- Trained via optical path meta-objective

### `gradient`
- n ∝ ||∇f||²
- High gradient = dense medium (bubble wall)
- Low gradient = sparse medium (Plateau border)
- No learning required, but less adaptive

### `trajectory`
- n ∝ |d²L/dt²| (Euler disc dynamics)
- High acceleration = approaching phase transition
- Captures the "settling" behavior before grokking
- Best for detecting transitions

### `hybrid` (Recommended for v1.0)
- n = learned × trajectory
- Combines adaptive learning with transition sensitivity
- More robust than either alone

---

## Understanding the Output

### WandB Metrics (v1.1)

```
snell/n_mean          # Average refractive index across groups
snell/n_std           # Standard deviation of n (diversity)
snell/n_ratio_mean    # Average n_current/n_next ratio
snell/d2L_dt2         # Loss acceleration (Euler disc signal)

# Per-layer n values
snell/n_embedding
snell/n_layer_0
...
snell/n_lm_head
```

### Phase Detection (v1.1)

The optimizer tracks training phase:
- `exploration`: Early training, high variance
- `transition`: Phase transition detected (d²L/dt² spike)
- `post_transition`: Settling after transition
- `grokking`: Active grokking detected (shrinking active params)

### Grok Mode Indicators

```
active_param_ratio    # Fraction of params with significant gradients
shedding_event        # True during gradient explosions (helper weight removal)
in_grok_mode          # True when active params shrinking over window
```

---

## Alignment Diagnostic (TrustOptimizer Hypothesis Validation)

### Background

A proposed v1.2 optimizer ("TrustOptimizer") would use **gradient direction stability** instead of Snell physics to identify core vs helper weights. The hypothesis:

> **Core weights** (that generalize) have **stable gradient direction** over time.
> **Helper weights** (that memorize) have **noisy gradient direction** (recruited opportunistically).

If true, we can use alignment (cosine similarity of gradient direction over time) to set n:
- High alignment → low n → trusted core weight → move freely
- Low alignment → high n → untrusted helper → restrict movement

### Running the Diagnostic

Enable the alignment diagnostic to **validate this hypothesis before implementing TrustOptimizer**:

```bash
python src/train_olympiad.py \
    --snell-optimizer-v11 \
    --snell-alignment-diagnostic \
    --snell-diagnostic-k-percent 0.1 \
    --snell-diagnostic-report-every 100 \
    --max-steps 50000 \
    --wandb-run-name "alignment-diagnostic"
```

### CLI Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--snell-alignment-diagnostic` | false | Enable alignment diagnostic |
| `--snell-diagnostic-k-percent` | 0.1 | Top k% of params to track (by gradient magnitude) |
| `--snell-diagnostic-report-every` | 100 | Steps between diagnostic reports |

### Interpreting Results

The diagnostic categorizes params by **activity level** (how often they're in top-k%):

| Category | Activity | Expected Alignment (if hypothesis holds) |
|----------|----------|------------------------------------------|
| Frequent active | >50% in top-k | **High** (stable gradient direction) |
| Occasional | 10-50% in top-k | Medium |
| Rarely active | <10% in top-k | **Low** (noisy, opportunistic) |

**WandB Metrics**:
```
snell/diag_frequent_active_mean    # Mean alignment for frequent params
snell/diag_occasional_active_mean  # Mean alignment for occasional params
snell/diag_rarely_active_mean      # Mean alignment for rare params
snell/diag_alignment_gap           # (frequent - rarely) mean alignment
snell/diag_hypothesis_supported    # 1 if gap > 0.1 (hypothesis validated)
```

**Console Output** at end of training:
```
============================================================
ALIGNMENT DIAGNOSTIC SUMMARY
============================================================
Steps analyzed: 50000
k%: 0.1%

Recent reports (alignment by activity level):

Step 50000:
  Frequent active (>50%):  mean=0.7234, n=1523
  Occasional (10-50%):     mean=0.4512, n=3890
  Rarely active (<10%):    mean=0.2103, n=94587
  Gap (freq - rare): 0.5131
  Hypothesis supported: True

============================================================
VERDICT: Hypothesis supported in 47/50 reports
→ STRONG SUPPORT: Gradient alignment distinguishes core from helper
→ TrustOptimizer premise is VALIDATED
============================================================
```

### Decision Flowchart

```
Run alignment diagnostic
         │
         ▼
   Gap > 0.1 in >70% of reports?
         │
    ┌────┴────┐
    │ YES     │ NO
    │         │
    ▼         ▼
Implement    Keep Snell v1.1
TrustOptimizer  (physics-based)
```

### If Hypothesis is Supported

The diagnostic validates implementing TrustOptimizer v1.2:
- Per-parameter n from gradient stability (not Snell physics)
- Top-k% tracking with LRU cache
- Warmup period (neutral n until alignment history builds)

### If Hypothesis is NOT Supported

If alignment doesn't distinguish activity levels:
1. The trust signal may not work - don't implement TrustOptimizer
2. Stick with Snell v1.1 (temporal dn/dt physics)
3. Consider alternative signals (gradient magnitude variance, etc.)

---

## Experiments

### Experiment 1: Baseline Comparison

**Goal**: Establish baseline performance difference between optimizers.

```bash
# Baseline: AdamW
python src/train_olympiad.py \
    --max-steps 100000 \
    --learning-rate 1e-3 \
    --wandb-run-name "baseline-adamw"

# DeepNestedOptimizer
python src/train_olympiad.py \
    --use-deep-nested-optimizer \
    --max-steps 100000 \
    --learning-rate 1e-3 \
    --wandb-run-name "baseline-nested"

# Snell v1.0
python src/train_olympiad.py \
    --snell-optimizer-v1 \
    --snell-n-mode hybrid \
    --snell-strength 0.5 \
    --max-steps 100000 \
    --learning-rate 1e-3 \
    --wandb-run-name "snell-v1.0"

# Snell v1.1
python src/train_olympiad.py \
    --snell-optimizer-v11 \
    --snell-n-mode learned \
    --max-steps 100000 \
    --learning-rate 1e-3 \
    --wandb-run-name "snell-v1.1"
```

**Expected Results**:
- AdamW: Steady loss decrease, may plateau before grokking
- DeepNestedOptimizer: Adaptive LR multipliers, better late-stage convergence
- Snell v1.0: Similar to nested, but with physics-informed momentum
- Snell v1.1: Should show faster transition through phase changes, clearer grokking signal

**Metrics to Compare**:
- `train/loss_nll` curve shape
- `aime/accuracy` progression
- Time to reach 50%, 75%, 90% accuracy
- `lr_mult/mean` or `snell/n_mean` dynamics

---

### Experiment 2: Physics Direction Ablation (v1.0 vs v1.1)

**Goal**: Verify that fixed physics direction improves optimization.

```bash
# v1.0 (wrong physics: dense → momentum)
python src/train_olympiad.py \
    --snell-optimizer-v1 \
    --snell-n-mode learned \
    --snell-strength 1.0 \
    --max-steps 100000 \
    --wandb-run-name "physics-v1.0-wrong"

# v1.1 (correct physics: dense → gradient)
python src/train_olympiad.py \
    --snell-optimizer-v11 \
    --snell-n-mode learned \
    --max-steps 100000 \
    --wandb-run-name "physics-v1.1-correct"
```

**Expected Results**:
- v1.0 with `snell_strength=1.0` may oscillate or diverge in dense regions
- v1.1 should show smoother navigation through high-curvature regions
- Look at `snell/n_mean` during phase transitions - v1.1 should show more controlled behavior

---

### Experiment 3: EMA Window Sensitivity

**Goal**: Find optimal EMA window for dn/dt smoothing.

```bash
for window in 25 50 100 200; do
    python src/train_olympiad.py \
        --snell-optimizer-v11 \
        --snell-ema-window $window \
        --max-steps 100000 \
        --wandb-run-name "ema-window-${window}"
done
```

**Expected Results**:
- Window 25: Noisy dn/dt signal, may cause erratic blend weights
- Window 50: Empirically validated sweet spot, interpretable curves
- Window 100: Smoother but may miss fast transitions
- Window 200: Too smooth, delayed response to phase changes

**What to Look For**:
- `snell/d2L_dt2` curve smoothness vs responsiveness
- Phase transition detection timing
- Overall convergence speed

---

### Experiment 4: Transition Detection Threshold

**Goal**: Tune transition detection sensitivity.

```bash
for threshold in 2.0 3.0 5.0; do
    python src/train_olympiad.py \
        --snell-optimizer-v11 \
        --snell-transition-threshold $threshold \
        --max-steps 100000 \
        --wandb-run-name "transition-threshold-${threshold}"
done
```

**Expected Results**:
- Threshold 2.0: More false positives, frequent velocity resets
- Threshold 3.0: Balanced (default)
- Threshold 5.0: May miss smaller transitions

**What to Look For**:
- Count of `transition_detected` events in logs
- Correlation between detected transitions and actual loss curve inflection points
- Impact on convergence stability

---

### Experiment 5: Transition Detector Ablation

**Goal**: Quantify value of transition detection.

```bash
# With transition detector
python src/train_olympiad.py \
    --snell-optimizer-v11 \
    --max-steps 100000 \
    --wandb-run-name "with-transition-detector"

# Without transition detector
python src/train_olympiad.py \
    --snell-optimizer-v11 \
    --no-snell-transition-detector \
    --max-steps 100000 \
    --wandb-run-name "no-transition-detector"
```

**Expected Results**:
- With detector: Cleaner phase transitions, momentum reset at basin changes
- Without detector: May carry stale momentum into new basins, slower adaptation

---

### Experiment 6: Grok Detector Ablation

**Goal**: Quantify value of grok mode detection.

```bash
# With grok detector
python src/train_olympiad.py \
    --snell-optimizer-v11 \
    --max-steps 200000 \
    --wandb-run-name "with-grok-detector"

# Without grok detector
python src/train_olympiad.py \
    --snell-optimizer-v11 \
    --no-snell-grok-detector \
    --max-steps 200000 \
    --wandb-run-name "no-grok-detector"
```

**Expected Results**:
- With detector: `in_grok_mode` and `shedding_event` metrics available for analysis
- Without detector: Slightly faster step() but no grok visibility
- May not affect training quality, primarily diagnostic

---

### Experiment 7: n(θ) Mode Comparison

**Goal**: Compare different n(θ) computation strategies.

```bash
for mode in learned gradient trajectory; do
    python src/train_olympiad.py \
        --snell-optimizer-v11 \
        --snell-n-mode $mode \
        --max-steps 100000 \
        --wandb-run-name "n-mode-${mode}"
done
```

**Expected Results**:
- `learned`: Most adaptive, best for complex landscapes
- `gradient`: Simple but effective, no learning overhead
- `trajectory`: Best transition detection, may overreact to noise

---

### Experiment 8: Long-Run Grokking Study

**Goal**: Observe full grokking dynamics with Snell optimizer.

```bash
python src/train_olympiad.py \
    --snell-optimizer-v11 \
    --snell-n-mode learned \
    --max-steps 500000 \
    --eval-every 1000 \
    --wandb-run-name "grokking-long-run"
```

**Expected Results** (based on prior observations):
1. **0-50k steps**: Exploration phase, high n variance, LR multipliers volatile
2. **50-150k steps**: Memorization phase, n stabilizes, helper weights recruited
3. **~150k steps**: Phase transition (d²L/dt² spike), transition_detected fires
4. **150-200k steps**: Grokking begins, active_param_ratio shrinks
5. **200k+ steps**: Grokking completes, n settles low, eval accuracy jumps

**Key Observations**:
- `snell/n_lm_head` typically stabilizes first
- `shedding_event` spikes during helper weight removal
- `snell/d2L_dt2` shows Euler disc settling pattern before grok

---

### Experiment 9: Coarse Context Interval

**Goal**: Find optimal coarse context update frequency.

```bash
for interval in 100 500 1000; do
    python src/train_olympiad.py \
        --snell-optimizer-v11 \
        --snell-coarse-interval $interval \
        --max-steps 100000 \
        --wandb-run-name "coarse-interval-${interval}"
done
```

**Expected Results**:
- Interval 100: More responsive but higher overhead
- Interval 500: Balanced (default)
- Interval 1000: Lower overhead but may miss basin changes

---

### Experiment 10: Learning Rate Sensitivity

**Goal**: Compare LR sensitivity between optimizers.

```bash
for lr in 5e-4 1e-3 2e-3 5e-3; do
    # AdamW baseline
    python src/train_olympiad.py \
        --learning-rate $lr \
        --max-steps 50000 \
        --wandb-run-name "adamw-lr-${lr}"

    # Snell v1.1
    python src/train_olympiad.py \
        --snell-optimizer-v11 \
        --learning-rate $lr \
        --max-steps 50000 \
        --wandb-run-name "snell-v1.1-lr-${lr}"
done
```

**Expected Results**:
- Snell should be more robust to LR choice due to adaptive n(θ)
- High LR + Snell: n increases to slow down (dense regions)
- Low LR + Snell: n decreases to speed up (sparse regions)

---

### Experiment 11: TrustOptimizer Hypothesis Validation

**Goal**: Determine if gradient alignment distinguishes core from helper weights.

```bash
# Run alignment diagnostic during grokking
python src/train_olympiad.py \
    --snell-optimizer-v11 \
    --snell-alignment-diagnostic \
    --snell-diagnostic-k-percent 0.1 \
    --snell-diagnostic-report-every 100 \
    --max-steps 200000 \
    --wandb-run-name "alignment-diagnostic"

# Sweep k% to find optimal tracking threshold
for k in 0.01 0.05 0.1 0.5 1.0; do
    python src/train_olympiad.py \
        --snell-optimizer-v11 \
        --snell-alignment-diagnostic \
        --snell-diagnostic-k-percent $k \
        --max-steps 50000 \
        --wandb-run-name "diagnostic-k-${k}"
done
```

**Expected Results** (if hypothesis holds):
- `diag_frequent_active_mean` > 0.5 (stable gradient direction)
- `diag_rarely_active_mean` < 0.3 (noisy gradient direction)
- `diag_alignment_gap` > 0.2 (clear separation)
- `diag_hypothesis_supported` = 1 in >70% of reports

**Key Questions**:
1. Does the alignment gap persist through different training phases?
2. Is there a k% sweet spot that maximizes signal while minimizing tracking overhead?
3. Does alignment correlate with the grokking transition (do core weights become MORE stable)?

**Decision Point**:
- If hypothesis validated → Proceed with TrustOptimizer v1.2 implementation
- If hypothesis not validated → Keep Snell v1.1 (physics-based), explore other signals

---

## Interpreting Results

### Healthy Training Signs (v1.1)

1. **n_mean oscillates then stabilizes**: Early exploration → settled navigation
2. **d2L_dt2 spikes correlate with loss inflections**: Transition detector working
3. **active_param_ratio decreases during grokking**: Helper weights being shed
4. **n_lm_head leads other layers**: Typical pattern, output layer stabilizes first

### Warning Signs

1. **n stuck at min or max**: Meta-learning not working, check meta_update_freq
2. **Constant transition_detected**: Threshold too low, increase to 4.0-5.0
3. **No grokking signal**: May need longer training, or grok detector disabled
4. **Loss divergence**: Rare with v1.1, try reducing base_lr

### Comparing Runs

When comparing Snell runs to baselines:

1. **Convergence speed**: Steps to reach target loss/accuracy
2. **Final performance**: Best eval accuracy achieved
3. **Stability**: Variance of loss curve, frequency of spikes
4. **Grokking time**: Steps from memorization plateau to generalization
5. **Transition clarity**: Sharpness of phase transition (v1.1 should be clearer)

---

## Troubleshooting

### "SnellOptimizerV11 not available"

```bash
# Ensure titans_core is installed
cd src/models && pip install -e .

# Or add to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:/path/to/Olympiad-AI/src"
```

### Loss diverges immediately

```bash
# Reduce learning rate
--learning-rate 5e-4

# Or increase warmup
--warmup-steps 2000
```

### No transition_detected events

```bash
# Lower threshold (more sensitive)
--snell-transition-threshold 2.0

# Or check if d2L_dt2 is being computed
# Look for snell/d2L_dt2 in wandb
```

### Slow training

```bash
# Disable grok detector (minor speedup)
--no-snell-grok-detector

# Increase meta-update interval (less meta overhead)
--meta-update-freq 200
```

---

## Code Examples

### Accessing Snell State in Custom Training Loop

```python
from titans_core.opt import SnellOptimizerV11

optimizer = SnellOptimizerV11(model, base_lr=1e-3)

for batch in dataloader:
    loss = model(batch)
    loss.backward()

    result = optimizer.step(loss.item())

    # Access Snell-specific info
    n_current = result["n_current"]  # Tensor [n_groups]
    phase = result["phase"]  # str: exploration/transition/grokking
    d2L_dt2 = result.get("d2L_dt2", 0.0)  # Euler disc signal

    if result.get("transition_detected"):
        print(f"Phase transition at step {result['global_step']}")

    if result.get("shedding_event"):
        print(f"Helper weight shedding at step {result['global_step']}")
```

### Custom n(θ) Mode

```python
# Subclass to add custom n computation
class CustomSnellOptimizer(SnellOptimizerV11):
    def compute_n(self, stats_with_context):
        if self.n_mode == "custom":
            # Your custom n(θ) logic here
            grad_norm = stats_with_context[:, 0]
            momentum_alignment = stats_with_context[:, 4]

            # Example: high alignment = low n (on track)
            n = self.n_max - (self.n_max - self.n_min) * momentum_alignment.abs()
            return n.clamp(self.n_min, self.n_max)

        return super().compute_n(stats_with_context)
```

### Checkpointing

```python
# Save
torch.save({
    'model': model.state_dict(),
    'optimizer': optimizer.state_dict(),
    'step': step,
}, 'checkpoint.pt')

# Load
checkpoint = torch.load('checkpoint.pt')
model.load_state_dict(checkpoint['model'])
optimizer.load_state_dict(checkpoint['optimizer'])
# Snell state (velocities, n_history, detectors) automatically restored
```

---

## References

1. **Ly & Gong (2025)**: "Optimization on multifractal loss landscapes" - Nature Communications
2. **Cohen et al. (2021)**: "Gradient Descent on Neural Networks Typically Occurs at the Edge of Stability" - ICLR
3. **Sohl-Dickstein (2024)**: "The boundary of neural network trainability is fractal"
4. **Fermat's Principle**: Light follows the path of least time through graded media

---

## Changelog

### v1.1 (Current)
- Fixed physics direction (dense → gradient, sparse → momentum)
- Removed snell_strength escape hatch
- Added TransitionDetector (d²L/dt² spikes)
- Added GrokModeDetector (gradient sparsity)
- Added CoarseContextManager (hierarchical basin context)
- Optical path meta-objective
- Performance fixes (fused ops, single GPU sync)

### v1.0 (Legacy)
- Initial implementation
- Wrong physics direction
- snell_strength blend parameter
- Basic momentum + n(θ) modulation
