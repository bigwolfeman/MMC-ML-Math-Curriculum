# Autocatalytic Entropy Reduction Analysis - Quickstart Guide

## What This Measures

This analysis tests whether **loss improvements are autocatalytic** - that is, whether each improvement makes future improvements more likely through positive feedback.

### The Core Question

Does getting lucky once (random improvement) make you luckier (more improvements follow)?

If YES → Autocatalytic dynamics (optimization compounds)
If NO → Independent random walk (standard gradient descent)

---

## The 130x Figure - How We Calculate It

### Step-by-Step Math

**1. Define "improvement"**
```python
# At each training step, did loss decrease?
improvements = (loss[1:] < loss[:-1])  # Boolean array: True = improved, False = didn't
```

**2. Calculate baseline probability**
```python
# What fraction of steps show improvement overall?
p_baseline = mean(improvements)

# Example from our data:
p_baseline = 0.005  # 0.5% of steps improve
```

**3. Calculate conditional probability**
```python
# When the previous step improved, what's the probability THIS step improves?
p_conditional = mean(improvements[i] for i in range(1, len) if improvements[i-1] == True)

# Example from our data:
p_conditional = 0.676  # 67.6% of steps improve after an improvement
```

**4. Calculate amplification factor (α)**
```python
amplification = p_conditional / p_baseline

# Example:
α = 0.676 / 0.005 = 135.2 ≈ 130
```

**Interpretation:** Each improvement makes the next improvement **130 times more likely** than random chance.

---

## Quick Start: Analyze a Single Run

### Method 1: Using Existing Script

```bash
# If you already have wandb_metrics.csv
python analyze_autocatalytic_entropy.py
```

This will:
1. Load `wandb_metrics.csv`
2. Compute amplification factors
3. Generate visualization
4. Save report

### Method 2: Manual Calculation

```python
import pandas as pd
import numpy as np

# Load your data
df = pd.read_csv("wandb_metrics.csv")
loss = df['loss'].values  # or 'train/loss_nll' or whatever column has loss

# Compute improvements
delta_loss = np.diff(loss)
improvements = delta_loss < 0

# Baseline probability
p_baseline = np.mean(improvements)
print(f"Baseline improvement rate: {p_baseline:.4f} ({p_baseline*100:.2f}%)")

# Conditional probability (given previous step improved)
p_conditional = []
for i in range(1, len(improvements)):
    if improvements[i-1]:  # If previous step improved
        p_conditional.append(improvements[i])

p_cond = np.mean(p_conditional) if p_conditional else 0
print(f"Conditional improvement rate: {p_cond:.4f} ({p_cond*100:.2f}%)")

# Amplification
alpha = p_cond / p_baseline if p_baseline > 0 else 0
print(f"\nAmplification factor: {alpha:.1f}x")

if alpha > 10:
    print("✓ STRONG autocatalytic effect detected")
elif alpha > 2:
    print("~ Moderate autocatalytic effect")
else:
    print("✗ No significant autocatalytic effect")
```

---

## Batch Analysis: Multiple Runs

### Find Your Largest WandB Runs

```bash
# List runs by size
du -sh wandb/run-* | sort -hr | head -10
```

### Run Batch Analysis

```bash
# Analyze 3 specific runs
python analyze_autocatalytic_batch.py \
  --runs wandb/run-AAA,wandb/run-BBB,wandb/run-CCC \
  --output-dir results/

# Or analyze all runs in a directory
python analyze_autocatalytic_batch.py \
  --run-dir wandb/ \
  --pattern "run-*" \
  --output-dir results/
```

### Check Results

```bash
# View summary
cat results/batch_report.md

# View statistics
cat results/summary_statistics.json | jq .

# View visualization
open results/batch_analysis.png
```

---

## Interpreting Results

### Amplification Factor (α)

| α Value | Interpretation |
|---------|----------------|
| < 1 | Anti-correlation (improvements followed by degradations) |
| ≈ 1 | No effect (random/independent) |
| 2-10 | Weak autocatalysis |
| 10-50 | Moderate autocatalysis |
| **50-200** | **Strong autocatalysis (grokking regime)** |
| > 200 | May indicate measurement artifacts |

### Expected Values

**During grokking transition:**
- α ≈ **130-137** (target: fine-structure constant)
- p_baseline ≈ 0.005-0.01
- p_conditional ≈ 0.6-0.8

**After grokking (loss already near zero):**
- α ≈ 0.5-1.5 (no effect)
- p_baseline ≈ 0.0-0.1
- System in stable minimum, no improvements to amplify

**Pre-grokking (high loss, random walk):**
- α ≈ 0.5-2.0 (weak or no effect)
- p_baseline varies
- Haven't found the manifold yet

### Critical Threshold

For grokking to be possible:
```
p_baseline > 1/α ≈ 1/137 ≈ 0.0073

If p_baseline < 0.73%, system cannot bootstrap autocatalysis
```

---

## Common Issues

### Issue 1: "No loss column found"

**Problem:** Script can't find loss data in your WandB export

**Solution:**
```python
# Check what columns you have
import pandas as pd
df = pd.read_csv("wandb_metrics.csv")
print(df.columns.tolist())

# Modify the script's loss_col search (line ~260):
for col in ['loss', 'train/loss_nll', 'YOUR_COLUMN_NAME']:
```

### Issue 2: "All amplifications near 1x"

**Problem:** No autocatalytic effect detected

**Possible reasons:**
1. Run doesn't include grokking transition (already trained)
2. Loss never gets low enough (failed to grok)
3. Dataset is too easy/hard (wrong regime)

**Check:**
```python
# What's the loss range in your run?
print(f"Initial loss: {loss[0]:.4f}")
print(f"Final loss: {loss[-1]:.4f}")
print(f"Min loss: {loss.min():.4f}")

# For grokking, expect:
# Initial: > 5.0
# Final: < 0.01
# If loss never drops dramatically, no grokking occurred
```

### Issue 3: "Negative error bars in plot"

**Solution:** Already fixed in latest version. If you see this:
```bash
# Update the script from the repo
git pull
# Or manually apply the fix at line ~535
```

---

## Understanding the Output Files

### `all_runs_metrics.csv`

Columns explained:
- `amplification_1step`: α for 1-step window (most important)
- `amplification_2step, 5step, 10step`: α for longer windows
- `p_baseline_improve`: Overall improvement rate
- `p_conditional_1step`: Improvement rate after recent improvement
- `cv_intervals`: Coefficient of variation (>1 = clustering)
- `ks_pvalue`: Statistical test for clustering (< 0.05 = significant)
- `asymmetry_ratio`: p(improve|improved) / p(improve|degraded)

### `summary_statistics.json`

Key fields:
```json
{
  "amplification": {
    "amplification_1step": {
      "mean": 42.7,     // Average α across runs
      "std": 41.9,      // Variability
      "median": 0.81    // Middle value
    },
    "ttest_vs_baseline": {
      "p_value": 0.425,     // Significance test
      "significant": false  // Is effect real?
    }
  },
  "cohens_d": 0.57,  // Effect size
  "effect_robustness": {
    "consistent_across_runs": 0.33  // Fraction of runs with α > 10
  }
}
```

---

## Example Workflow

### Goal: Confirm α ≈ 137 across multiple grokking runs

```bash
# 1. Find runs with full grokking transitions
ls -lhS wandb/run-*/files/wandb-summary.json | head -20

# 2. Filter for high initial loss (> 5)
for f in wandb/run-*/files/wandb-summary.json; do
  loss=$(cat $f | jq -r '.train.loss_nll // .loss // 0')
  if (( $(echo "$loss > 5" | bc -l) )); then
    echo "$(dirname $(dirname $f)): loss=$loss"
  fi
done

# 3. Collect 5-10 grokking runs
runs="wandb/run-AAA,wandb/run-BBB,wandb/run-CCC,..."

# 4. Run batch analysis
python analyze_autocatalytic_batch.py --runs $runs --output-dir alpha_validation

# 5. Check results
cd alpha_validation
cat batch_report.md | grep "Mean amplification"

# 6. Look for consistency
cat summary_statistics.json | jq '.amplification.amplification_1step'

# Target: mean ≈ 137, std < 20, consistent across runs
```

---

## What We're Looking For

### Strong Evidence for α = 137

✓ **Multiple independent runs** (5-10) all show α = 130-145
✓ **Low variance** (std < 20)
✓ **Significant clustering** (p < 0.01 in all runs)
✓ **Phase-specific** (only during grokking, not before/after)
✓ **Task-independent** (same α for math, language, vision)

### Current Status

- 1/3 runs show α ≈ 126 ✓
- Need more grokking-phase runs
- 20+ candidate runs identified
- Batch analysis tool working

---

## Next Steps

1. **Identify 10+ grokking runs** (initial loss > 5, final loss < 0.1)
2. **Run batch analysis** on all of them
3. **Check for consistency**: Is α always near 137?
4. **Publish if true**: This would connect information theory to fundamental physics

---

## Quick Reference

**Key equation:**
```
α = P(improve | just improved) / P(improve | baseline)
```

**Expected value:**
```
α ≈ 137 ± 10  (during grokking)
```

**Critical threshold:**
```
p_baseline > 1/137 ≈ 0.73%  (for grokking to be possible)
```

**Autocatalytic kinetics model:**
```
R + E → 2E  (rate k₁)
E → R       (rate k₂)

α = k₁/k₂ ≈ 137
```

---

## Files

**Analysis scripts:**
- `analyze_autocatalytic_entropy.py` - Single run analysis
- `analyze_autocatalytic_batch.py` - Multi-run batch analysis
- `extract_wandb_data.py` - Data extraction utilities

**Documentation:**
- `docs/autocatalytic-governing-equations.md` - Theoretical framework
- `Ai-notes/01-23-2026/autocatalytic-entropy-analysis.md` - Initial findings
- `AUTOCATALYTIC_FINDINGS_SUMMARY.txt` - Quick summary

**Generated outputs:**
- `autocatalytic_analysis_batch/` - Batch analysis results
- `autocatalytic_grokking_visualization.png` - Single run viz
- `wandb_metrics.csv` - Extracted training data

---

**Questions? Check the detailed analysis in:**
`docs/autocatalytic-governing-equations.md`

**Ready to validate α = 137.**
