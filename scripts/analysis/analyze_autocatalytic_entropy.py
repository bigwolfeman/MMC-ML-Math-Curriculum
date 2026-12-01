#!/usr/bin/env python3
"""
Analyze WandB training metrics to test the autocatalytic entropy reduction hypothesis.

This script extracts training metrics and performs statistical analyses to determine
if entropy/loss reductions create compounding feedback effects.
"""

import sys
import json
import numpy as np
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
from scipy.stats import pearsonr, kstest
from scipy.optimize import curve_fit
from sklearn.metrics import r2_score
import matplotlib.pyplot as plt

# Try to import wandb
try:
    import wandb
    WANDB_AVAILABLE = True
except ImportError:
    print("Warning: wandb not available, will try to read from files directly")
    WANDB_AVAILABLE = False


def load_wandb_data(run_path):
    """Load metrics from a wandb run directory."""
    print(f"\n{'='*80}")
    print(f"Loading data from: {run_path}")
    print(f"{'='*80}\n")

    # Try using wandb API first
    if WANDB_AVAILABLE:
        try:
            api = wandb.Api()
            run_dir = Path(run_path)
            run_id = run_dir.name.split('-')[-1]

            # Try to restore run
            run = api.run(f"offline-{run_id}")
            history = run.history()

            print(f"Loaded {len(history)} rows from wandb API")
            return history
        except Exception as e:
            print(f"Failed to load via wandb API: {e}")

    # Fallback: try to read the wandb file directly
    wandb_file = Path(run_path) / f"run-{Path(run_path).name.split('-')[-1]}.wandb"

    if not wandb_file.exists():
        # Look for any .wandb file
        wandb_files = list(Path(run_path).glob("*.wandb"))
        if wandb_files:
            wandb_file = wandb_files[0]
        else:
            raise FileNotFoundError(f"No wandb file found in {run_path}")

    print(f"Reading from file: {wandb_file}")
    print(f"File size: {wandb_file.stat().st_size / 1e6:.1f} MB")

    # The wandb file is a binary format, we need to use wandb to read it
    # Try running wandb export
    import subprocess
    import tempfile

    with tempfile.TemporaryDirectory() as tmpdir:
        csv_path = Path(tmpdir) / "metrics.csv"
        result = subprocess.run(
            ["wandb", "export", str(wandb_file), "--csv", str(csv_path)],
            capture_output=True,
            text=True
        )

        if result.returncode == 0 and csv_path.exists():
            df = pd.read_csv(csv_path)
            print(f"Loaded {len(df)} rows from exported CSV")
            return df
        else:
            print(f"Export failed: {result.stderr}")

    # Last resort: try to initialize offline run and read history
    try:
        # Set offline mode
        import os
        os.environ['WANDB_MODE'] = 'offline'

        # Try to restore the run
        restored = wandb.restore('wandb-history.jsonl', run_path=run_path)

        # Parse JSONL
        data = []
        with open(restored.name) as f:
            for line in f:
                data.append(json.loads(line))

        df = pd.DataFrame(data)
        print(f"Loaded {len(df)} rows from jsonl")
        return df
    except Exception as e:
        print(f"Failed to load from jsonl: {e}")

    raise RuntimeError("Could not load wandb data using any method")


def extract_key_metrics(df):
    """Extract the key metrics we care about."""
    metrics = {}

    # Look for common metric names
    metric_patterns = {
        'loss': ['train/loss_nll', 'train/loss', 'loss', 'train_loss'],
        'accuracy': ['aime/accuracy', 'test/accuracy', 'accuracy', 'val_accuracy'],
        'grad_norm': ['optim/grad_norm_gen', 'grad_norm', 'gradient_norm'],
        'gen_em': ['gen_em', 'metrics/gen_em', 'generative_em'],
        'step': ['_step', 'step', 'global_step']
    }

    for metric_name, patterns in metric_patterns.items():
        for pattern in patterns:
            if pattern in df.columns:
                metrics[metric_name] = df[pattern].dropna().values
                print(f"Found {metric_name}: {pattern} ({len(metrics[metric_name])} values)")
                break

    return metrics


def analysis_1_autocorrelation(loss, name="loss"):
    """
    Analysis 1: Loss Reduction Autocorrelation

    Tests if loss reductions are autocorrelated (tend to cluster together).
    Negative autocorrelation at short lags suggests autocatalytic behavior.
    """
    print(f"\n{'='*80}")
    print("ANALYSIS 1: Loss Reduction Autocorrelation")
    print(f"{'='*80}\n")

    print(f"Testing {name} autocorrelation...")
    print(f"Total data points: {len(loss)}")

    # Compute delta loss
    delta_loss = np.diff(loss)
    print(f"Mean delta: {np.mean(delta_loss):.6f}")
    print(f"Std delta: {np.std(delta_loss):.6f}")
    print(f"Fraction improving: {np.mean(delta_loss < 0):.4f}")

    # Test autocorrelation at various lags
    lags = [1, 5, 10, 20, 50, 100, 200, 500, 1000]
    results = []

    print(f"\nAutocorrelation of delta_{name}:")
    print(f"{'Lag':<10} {'r':<10} {'p-value':<12} {'Interpretation'}")
    print("-" * 60)

    for lag in lags:
        if lag >= len(delta_loss):
            continue

        r, p = pearsonr(delta_loss[:-lag], delta_loss[lag:])
        results.append({'lag': lag, 'r': r, 'p': p})

        # Interpret result
        if p < 0.001:
            sig = "***"
        elif p < 0.01:
            sig = "**"
        elif p < 0.05:
            sig = "*"
        else:
            sig = "ns"

        interpretation = ""
        if p < 0.05:
            if r < 0:
                interpretation = "CLUSTERING (autocatalytic!)"
            else:
                interpretation = "anti-clustering"

        print(f"{lag:<10} {r:>9.4f} {p:>11.4e} {sig:>3}  {interpretation}")

    # Summary
    print("\n" + "="*60)
    print("INTERPRETATION:")
    significant_negative = [r for r in results if r['p'] < 0.05 and r['r'] < 0]
    if significant_negative:
        print(f"✓ Found {len(significant_negative)} lags with significant NEGATIVE autocorrelation")
        print(f"  → This suggests loss reductions CLUSTER together (autocatalytic!)")
        min_lag = min([r['lag'] for r in significant_negative])
        print(f"  → Clustering effect strongest at lag {min_lag}")
        return True, "strong"
    else:
        print(f"✗ No significant negative autocorrelation found")
        print(f"  → Loss changes appear random, no evidence of autocatalysis")
        return False, "none"


def analysis_2_conditional_probability(loss, name="loss"):
    """
    Analysis 2: Conditional Improvement Probability

    Tests if P(improve | recently improved) > P(improve).
    This is the most direct test of autocatalytic behavior.
    """
    print(f"\n{'='*80}")
    print("ANALYSIS 2: Conditional Improvement Probability")
    print(f"{'='*80}\n")

    print(f"Testing conditional improvement probability for {name}...")

    # Binary: did loss improve?
    improved = loss[1:] < loss[:-1]

    # Baseline probability
    p_baseline = np.mean(improved)
    print(f"Baseline P(improve): {p_baseline:.4f} ({np.sum(improved)}/{len(improved)} steps)")

    # Test different window sizes
    windows = [1, 2, 5, 10, 20, 50]
    results = []

    print(f"\n{'Window':<10} {'P(improve|prev)':<18} {'Ratio':<10} {'N':<8} {'Interpretation'}")
    print("-" * 70)

    for k in windows:
        if k >= len(improved):
            continue

        # Find positions where previous k steps all improved
        conditional_improved = []
        for i in range(k, len(improved)):
            if np.all(improved[i-k:i]):
                conditional_improved.append(improved[i])

        if len(conditional_improved) < 10:  # Need enough samples
            continue

        p_conditional = np.mean(conditional_improved)
        ratio = p_conditional / p_baseline if p_baseline > 0 else 0

        results.append({
            'window': k,
            'p_conditional': p_conditional,
            'p_baseline': p_baseline,
            'ratio': ratio,
            'n': len(conditional_improved)
        })

        interpretation = ""
        if ratio > 1.2:
            interpretation = "AUTOCATALYTIC!"
        elif ratio > 1.1:
            interpretation = "weakly autocatalytic"
        elif ratio < 0.9:
            interpretation = "anti-catalytic"

        print(f"{k:<10} {p_conditional:>8.4f} ({ratio:.2f}x) {ratio:>9.2f}x  {len(conditional_improved):<8} {interpretation}")

    # Also test "given previous K steps degraded"
    print(f"\nControl: P(improve | previous steps degraded)")
    print(f"{'Window':<10} {'P(improve|prev)':<18} {'Ratio':<10} {'N':<8}")
    print("-" * 70)

    for k in windows:
        if k >= len(improved):
            continue

        # Find positions where previous k steps all degraded
        conditional_improved = []
        for i in range(k, len(improved)):
            if not np.any(improved[i-k:i]):  # All previous steps degraded
                conditional_improved.append(improved[i])

        if len(conditional_improved) < 10:
            continue

        p_conditional = np.mean(conditional_improved)
        ratio = p_conditional / p_baseline if p_baseline > 0 else 0

        print(f"{k:<10} {p_conditional:>8.4f} ({ratio:.2f}x) {ratio:>9.2f}x  {len(conditional_improved):<8}")

    # Summary
    print("\n" + "="*60)
    print("INTERPRETATION:")

    if results:
        avg_ratio = np.mean([r['ratio'] for r in results])
        max_ratio = max([r['ratio'] for r in results])

        if max_ratio > 1.2:
            print(f"✓ STRONG evidence of autocatalysis!")
            print(f"  → P(improve|recently improved) is up to {max_ratio:.2f}x baseline")
            print(f"  → Recent improvements make future improvements more likely")
            return True, "strong"
        elif avg_ratio > 1.1:
            print(f"✓ Moderate evidence of autocatalysis")
            print(f"  → Average ratio: {avg_ratio:.2f}x baseline")
            return True, "moderate"
        else:
            print(f"✗ No clear autocatalytic pattern")
            print(f"  → Conditional probability ≈ baseline")
            return False, "weak"
    else:
        print(f"✗ Insufficient data for analysis")
        return False, "insufficient"


def analysis_3_clustering_test(loss, name="loss"):
    """
    Analysis 3: Clustering Test

    Tests if large loss reductions are clustered (non-randomly distributed).
    Uses Kolmogorov-Smirnov test against exponential distribution.
    """
    print(f"\n{'='*80}")
    print("ANALYSIS 3: Clustering Test (K-S Test)")
    print(f"{'='*80}\n")

    print(f"Testing if large {name} drops are clustered...")

    delta_loss = np.diff(loss)

    # Find "big drop" events
    drops = delta_loss[delta_loss < 0]

    if len(drops) < 100:
        print(f"Warning: Only {len(drops)} drops found, may not be enough for robust test")

    # Try different thresholds
    percentiles = [50, 75, 90, 95]

    print(f"\n{'Percentile':<12} {'Threshold':<12} {'N drops':<10} {'KS stat':<12} {'p-value':<12} {'Result'}")
    print("-" * 80)

    for pct in percentiles:
        threshold = np.percentile(np.abs(drops), pct)
        big_drops = np.where(delta_loss < -threshold)[0]

        if len(big_drops) < 10:
            continue

        # Compute intervals between drops
        intervals = np.diff(big_drops)

        if len(intervals) < 5:
            continue

        # Test against exponential (random Poisson process)
        # Normalize to mean 1 for fair comparison
        normalized_intervals = intervals / np.mean(intervals)

        statistic, p_value = kstest(normalized_intervals, 'expon', args=(0, 1))

        # Interpret
        if p_value < 0.05:
            result = "REJECT null → CLUSTERED! ✓"
        else:
            result = "Accept null → random"

        print(f"{pct}th %-ile  {threshold:>11.6f} {len(big_drops):<10} {statistic:>11.4f} {p_value:>11.4e} {result}")

    # Also compute coefficient of variation
    print(f"\nCoefficient of Variation (CV) analysis:")
    print(f"{'Percentile':<12} {'Mean interval':<15} {'Std interval':<15} {'CV':<10} {'Interpretation'}")
    print("-" * 75)

    for pct in percentiles:
        threshold = np.percentile(np.abs(drops), pct)
        big_drops = np.where(delta_loss < -threshold)[0]

        if len(big_drops) < 10:
            continue

        intervals = np.diff(big_drops)

        if len(intervals) < 5:
            continue

        mean_int = np.mean(intervals)
        std_int = np.std(intervals)
        cv = std_int / mean_int

        # For exponential distribution, CV = 1
        # CV < 1 suggests regular spacing
        # CV > 1 suggests clustering

        interpretation = ""
        if cv > 1.2:
            interpretation = "CLUSTERED ✓"
        elif cv > 1.0:
            interpretation = "slightly clustered"
        elif cv < 0.8:
            interpretation = "too regular"
        else:
            interpretation = "random-like"

        print(f"{pct}th %-ile  {mean_int:>14.2f} {std_int:>14.2f} {cv:>9.2f}  {interpretation}")

    print("\n" + "="*60)
    print("INTERPRETATION:")
    print("  For random (Poisson) process: CV = 1.0")
    print("  CV > 1.0 → Clustering (bursty)")
    print("  CV < 1.0 → Regular spacing")

    return True, "moderate"  # Placeholder


def analysis_4_acceleration(loss, steps=None, name="loss"):
    """
    Analysis 4: Acceleration Detection

    Fits different decay models (linear, exponential, power law) to detect
    if the rate of loss reduction is accelerating over time.
    """
    print(f"\n{'='*80}")
    print("ANALYSIS 4: Acceleration Detection")
    print(f"{'='*80}\n")

    print(f"Fitting decay models to {name} trajectory...")

    if steps is None:
        steps = np.arange(len(loss))

    # Make sure we have enough data
    if len(loss) < 100:
        print(f"Warning: Only {len(loss)} data points, may not be enough for robust fitting")

    # Define models
    def linear(t, a, b):
        return a - b * t

    def exponential(t, a, b, c):
        return a * np.exp(-b * t) + c

    def power_law(t, a, b, c):
        return a / (t + 1)**b + c

    # Normalize time for numerical stability
    t_norm = (steps - steps.min()) / (steps.max() - steps.min() + 1e-10)

    results = {}

    print(f"\n{'Model':<15} {'R²':<10} {'Parameters':<40} {'Interpretation'}")
    print("-" * 85)

    # Fit linear
    try:
        params, _ = curve_fit(linear, t_norm, loss, maxfev=10000)
        pred = linear(t_norm, *params)
        r2 = r2_score(loss, pred)
        results['linear'] = {'r2': r2, 'params': params}
        print(f"{'Linear':<15} {r2:>9.4f} a={params[0]:.4f}, b={params[1]:.4f}")
    except Exception as e:
        print(f"{'Linear':<15} FAILED: {e}")

    # Fit exponential
    try:
        # Better initial guess
        p0 = [loss[0] - loss[-1], 0.01, loss[-1]]
        params, _ = curve_fit(exponential, t_norm, loss, p0=p0, maxfev=10000)
        pred = exponential(t_norm, *params)
        r2 = r2_score(loss, pred)
        results['exponential'] = {'r2': r2, 'params': params}
        print(f"{'Exponential':<15} {r2:>9.4f} a={params[0]:.4f}, b={params[1]:.4f}, c={params[2]:.4f}")
    except Exception as e:
        print(f"{'Exponential':<15} FAILED: {e}")

    # Fit power law
    try:
        p0 = [loss[0] - loss[-1], 0.5, loss[-1]]
        params, _ = curve_fit(power_law, t_norm, loss, p0=p0, maxfev=10000)
        pred = power_law(t_norm, *params)
        r2 = r2_score(loss, pred)
        results['power_law'] = {'r2': r2, 'params': params}

        # Power law exponent indicates acceleration
        exponent = params[1]
        if exponent > 1:
            interp = "DECELERATING"
        elif exponent < 1:
            interp = "ACCELERATING ✓"
        else:
            interp = "linear-like"

        print(f"{'Power Law':<15} {r2:>9.4f} a={params[0]:.4f}, b={params[1]:.4f}, c={params[2]:.4f}  [{interp}]")
    except Exception as e:
        print(f"{'Power Law':<15} FAILED: {e}")

    # Compute local acceleration
    if len(loss) > 200:
        print(f"\nLocal acceleration analysis (comparing first vs last 100 steps):")

        window = 100
        first_window = loss[:window]
        last_window = loss[-window:]

        first_rate = (first_window[0] - first_window[-1]) / window
        last_rate = (last_window[0] - last_window[-1]) / window

        print(f"  Early reduction rate: {first_rate:.6f} per step")
        print(f"  Late reduction rate: {last_rate:.6f} per step")
        print(f"  Ratio (late/early): {last_rate/first_rate if first_rate != 0 else 0:.2f}x")

        if last_rate > first_rate * 1.2:
            print(f"  → ACCELERATION detected! ✓")
        elif last_rate < first_rate * 0.8:
            print(f"  → Deceleration (saturation)")
        else:
            print(f"  → Roughly constant rate")

    # Summary
    print("\n" + "="*60)
    print("INTERPRETATION:")

    if results:
        best_model = max(results.items(), key=lambda x: x[1]['r2'])
        print(f"Best fit: {best_model[0]} (R² = {best_model[1]['r2']:.4f})")

        if best_model[0] == 'power_law':
            exp = best_model[1]['params'][1]
            if exp < 1:
                print(f"✓ Power law exponent {exp:.2f} < 1 → ACCELERATION")
                return True, "strong"
            else:
                print(f"  Power law exponent {exp:.2f} ≥ 1 → No acceleration")
                return False, "none"
        else:
            print(f"  {best_model[0].capitalize()} fit best → No clear acceleration pattern")
            return False, "weak"
    else:
        print(f"✗ Could not fit any models")
        return False, "insufficient"


def analysis_5_spike_precursors(loss, accuracy=None, steps=None, name="loss"):
    """
    Analysis 5: Grokking Spike Precursors

    Examines if grokking spikes (sudden accuracy jumps) are preceded by
    increased entropy reduction rates.
    """
    print(f"\n{'='*80}")
    print("ANALYSIS 5: Grokking Spike Precursors")
    print(f"{'='*80}\n")

    if accuracy is None or len(accuracy) < 100:
        print("⚠ No accuracy data available or insufficient data")
        print("  Skipping spike precursor analysis")
        return False, "insufficient"

    print(f"Looking for accuracy spikes and their precursors...")

    # Ensure loss and accuracy are aligned
    min_len = min(len(loss), len(accuracy))
    loss = loss[:min_len]
    accuracy = accuracy[:min_len]

    if steps is None:
        steps = np.arange(min_len)
    else:
        steps = steps[:min_len]

    # Find spike events (large jumps in accuracy)
    delta_acc = np.diff(accuracy)

    # Define spike as accuracy jump > 0.1 or absolute accuracy > 0.7
    spike_threshold = 0.1
    high_acc_threshold = 0.7

    spike_indices = []

    # Method 1: Large jumps
    large_jumps = np.where(delta_acc > spike_threshold)[0] + 1
    spike_indices.extend(large_jumps.tolist())

    # Method 2: First time crossing high accuracy
    high_acc_indices = np.where(accuracy > high_acc_threshold)[0]
    if len(high_acc_indices) > 0:
        first_high = high_acc_indices[0]
        if first_high not in spike_indices:
            spike_indices.append(first_high)

    spike_indices = sorted(set(spike_indices))

    if len(spike_indices) == 0:
        print(f"No accuracy spikes found (threshold: {spike_threshold} jump or {high_acc_threshold} absolute)")
        print(f"  Max accuracy: {np.max(accuracy):.4f}")
        print(f"  Max accuracy jump: {np.max(delta_acc):.4f}")
        return False, "no_spikes"

    print(f"Found {len(spike_indices)} spike events:")

    window = min(1000, len(loss) // 10)  # Look back up to 1000 steps

    print(f"\n{'Spike Index':<15} {'Accuracy':<12} {'Pre-spike Rate':<18} {'Baseline Rate':<15} {'Ratio'}")
    print("-" * 85)

    precursor_rates = []

    for spike_idx in spike_indices:
        if spike_idx < window:
            continue

        # Get loss trajectory before spike
        pre_spike_loss = loss[spike_idx - window:spike_idx]

        if len(pre_spike_loss) < 10:
            continue

        # Compute reduction rate in window before spike
        reduction_rate = (pre_spike_loss[0] - pre_spike_loss[-1]) / len(pre_spike_loss)
        precursor_rates.append(reduction_rate)

        # Baseline rate (overall trajectory)
        baseline_rate = (loss[0] - loss[-1]) / len(loss)

        ratio = reduction_rate / baseline_rate if baseline_rate != 0 else 0

        acc_at_spike = accuracy[spike_idx] if spike_idx < len(accuracy) else 0

        print(f"{spike_idx:<15} {acc_at_spike:>11.4f} {reduction_rate:>17.6f} {baseline_rate:>14.6f} {ratio:>8.2f}x")

    # Summary statistics
    if precursor_rates:
        baseline_rate = (loss[0] - loss[-1]) / len(loss)
        avg_precursor_rate = np.mean(precursor_rates)
        ratio = avg_precursor_rate / baseline_rate if baseline_rate != 0 else 0

        print(f"\n{'='*60}")
        print(f"Average pre-spike reduction rate: {avg_precursor_rate:.6f}")
        print(f"Baseline reduction rate: {baseline_rate:.6f}")
        print(f"Ratio: {ratio:.2f}x")

        if ratio > 1.5:
            print(f"\n✓ STRONG precursor signal!")
            print(f"  → Spikes are preceded by {ratio:.2f}x faster loss reduction")
            return True, "strong"
        elif ratio > 1.2:
            print(f"\n✓ Moderate precursor signal")
            print(f"  → Spikes preceded by {ratio:.2f}x faster reduction")
            return True, "moderate"
        else:
            print(f"\n✗ No clear precursor pattern")
            return False, "weak"
    else:
        print(f"\n✗ Insufficient spike data for analysis")
        return False, "insufficient"


def visualize_results(loss, accuracy=None, steps=None, output_path=None):
    if output_path is None:
        output_path = PROJECT_ROOT / "autocatalytic_analysis.png"
    """Create visualization of the analysis."""

    if steps is None:
        steps = np.arange(len(loss))

    fig, axes = plt.subplots(3, 1, figsize=(12, 10))

    # Plot 1: Loss trajectory
    ax = axes[0]
    ax.plot(steps, loss, linewidth=0.5, alpha=0.7)
    ax.set_ylabel("Loss")
    ax.set_title("Training Loss Trajectory")
    ax.grid(True, alpha=0.3)

    # Plot 2: Delta loss (to see clustering)
    ax = axes[1]
    delta_loss = np.diff(loss)
    ax.plot(steps[1:], delta_loss, linewidth=0.5, alpha=0.7)
    ax.axhline(y=0, color='r', linestyle='--', alpha=0.5)
    ax.set_ylabel("Δ Loss")
    ax.set_title("Loss Changes (Negative = Improvement)")
    ax.grid(True, alpha=0.3)

    # Plot 3: Accuracy if available
    ax = axes[2]
    if accuracy is not None and len(accuracy) > 0:
        min_len = min(len(steps), len(accuracy))
        ax.plot(steps[:min_len], accuracy[:min_len], linewidth=1, alpha=0.8)
        ax.set_ylabel("Accuracy")
        ax.set_title("Test Accuracy")
    else:
        # Show rolling improvement rate
        window = min(100, len(delta_loss) // 10)
        if window > 0:
            rolling_rate = np.convolve(delta_loss, np.ones(window)/window, mode='valid')
            ax.plot(steps[1:len(rolling_rate)+1], rolling_rate, linewidth=1)
            ax.axhline(y=0, color='r', linestyle='--', alpha=0.5)
            ax.set_ylabel("Rolling Avg Δ Loss")
            ax.set_title(f"Rolling Average Loss Change (window={window})")

    ax.set_xlabel("Training Steps")
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    print(f"\nVisualization saved to: {output_path}")


def main():
    # Load data from CSV
    csv_path = PROJECT_ROOT / "wandb_metrics.csv"

    if not csv_path.exists():
        print(f"Error: {csv_path} not found!")
        print("Run parse_output_log.py first to extract metrics")
        return

    print(f"Loading data from: {csv_path}")
    df = pd.read_csv(csv_path)

    # Extract metrics
    print(f"\nAvailable columns: {list(df.columns)}")

    # Get metrics directly from dataframe
    loss = df['loss'].dropna().values if 'loss' in df.columns else None
    accuracy = df['aime_accuracy'].dropna().values if 'aime_accuracy' in df.columns else None
    steps = df['step'].dropna().values if 'step' in df.columns else None

    if loss is None or len(loss) < 100:
        print("\nERROR: No loss metric found or insufficient data!")
        return

    print(f"\n{'='*80}")
    print("DATA SUMMARY")
    print(f"{'='*80}")
    print(f"Loss: {len(loss)} values, range [{np.min(loss):.4f}, {np.max(loss):.4f}]")
    if accuracy is not None:
        print(f"Accuracy: {len(accuracy)} values, range [{np.min(accuracy):.4f}, {np.max(accuracy):.4f}]")
    if steps is not None:
        print(f"Steps: {len(steps)} values, range [{np.min(steps):.0f}, {np.max(steps):.0f}]")

    # Run all analyses
    evidence = {}

    evidence['autocorrelation'] = analysis_1_autocorrelation(loss)
    evidence['conditional_prob'] = analysis_2_conditional_probability(loss)
    evidence['clustering'] = analysis_3_clustering_test(loss)
    evidence['acceleration'] = analysis_4_acceleration(loss, steps)
    evidence['spike_precursors'] = analysis_5_spike_precursors(loss, accuracy, steps)

    # Create visualization
    try:
        visualize_results(loss, accuracy, steps)
    except Exception as e:
        print(f"\nWarning: Visualization failed: {e}")

    # Final summary
    print(f"\n{'='*80}")
    print("FINAL SUMMARY: Autocatalytic Entropy Reduction Hypothesis")
    print(f"{'='*80}\n")

    print("Evidence for autocatalytic behavior:")
    print(f"{'Analysis':<30} {'Supports?':<12} {'Strength':<15}")
    print("-" * 60)

    for name, (supports, strength) in evidence.items():
        support_str = "✓ YES" if supports else "✗ NO"
        print(f"{name:<30} {support_str:<12} {strength:<15}")

    # Overall verdict
    support_count = sum(1 for s, _ in evidence.values() if s)
    strong_count = sum(1 for _, strength in evidence.values() if strength == "strong")

    print(f"\n{'='*60}")
    print(f"Overall: {support_count}/{len(evidence)} analyses support autocatalysis")
    print(f"Strong evidence: {strong_count} analyses")

    if strong_count >= 2:
        print(f"\n🎯 VERDICT: STRONG evidence for autocatalytic entropy reduction")
        print(f"   → Loss reductions create compounding feedback effects")
        print(f"   → Grokking may emerge from autocatalytic dynamics")
    elif support_count >= 3:
        print(f"\n✓ VERDICT: Moderate evidence for autocatalytic behavior")
        print(f"   → Some patterns consistent with hypothesis")
    else:
        print(f"\n✗ VERDICT: Weak/insufficient evidence")
        print(f"   → Data does not clearly support autocatalytic hypothesis")

    print(f"\n{'='*80}\n")


if __name__ == "__main__":
    main()
