#!/usr/bin/env python3
"""Parse metrics from wandb output.log."""

import re
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def parse_output_log(log_path):
    """Parse training metrics from output.log."""
    print(f"Parsing: {log_path}")

    metrics = []

    # Pattern for training steps
    # Step  85400 | Loss: 6.7242 (NLL: 6.7242, Adv: 0.0000) | D_acc: 0.500 | LR: 8.73e-05
    step_pattern = re.compile(
        r"Step\s+(\d+)\s+\|\s+Loss:\s+([\d.]+)\s+\(NLL:\s+([\d.]+),\s+Adv:\s+([\d.]+)\)"
    )

    # Pattern for AIME accuracy
    # [GRADING DEBUG] Step 85600 - AIME Accuracy: 0.230
    aime_pattern = re.compile(
        r"\[GRADING DEBUG\] Step (\d+) - AIME Accuracy: ([\d.]+)"
    )

    with open(log_path) as f:
        for line in f:
            # Try step pattern
            match = step_pattern.search(line)
            if match:
                step = int(match.group(1))
                loss = float(match.group(2))
                nll = float(match.group(3))
                adv = float(match.group(4))

                metrics.append({
                    'step': step,
                    'loss': loss,
                    'nll': nll,
                    'adv': adv
                })

            # Try AIME pattern
            match = aime_pattern.search(line)
            if match:
                step = int(match.group(1))
                accuracy = float(match.group(2))

                # Add accuracy to most recent step
                for m in reversed(metrics):
                    if m['step'] == step:
                        m['aime_accuracy'] = accuracy
                        break
                else:
                    # Create new entry if step not found
                    metrics.append({
                        'step': step,
                        'aime_accuracy': accuracy
                    })

    print(f"Parsed {len(metrics)} metric entries")

    df = pd.DataFrame(metrics)

    # Forward fill accuracy values
    if 'aime_accuracy' in df.columns:
        # Group consecutive steps and forward fill within groups
        df['aime_accuracy'] = df['aime_accuracy'].fillna(method='ffill')

    return df


def main():
    # Find most recent run
    wandb_dir = PROJECT_ROOT / "wandb"

    run_dirs = sorted([d for d in wandb_dir.iterdir() if d.is_dir() and d.name.startswith("run-")],
                     key=lambda x: x.stat().st_mtime, reverse=True)

    if not run_dirs:
        print("No wandb runs found!")
        return

    # Try multiple runs to find one with enough data
    for run_path in run_dirs[:5]:
        print(f"\nTrying run: {run_path.name}")
        log_path = run_path / "files" / "output.log"

        if not log_path.exists():
            print(f"  No output.log found")
            continue

        df = parse_output_log(log_path)

        if len(df) < 100:
            print(f"  Only {len(df)} steps, trying next run...")
            continue

        print(f"\n✓ Using this run with {len(df)} steps")
        print(f"  Step range: {df['step'].min()} - {df['step'].max()}")
        print(f"  Columns: {list(df.columns)}")

        if 'loss' in df.columns:
            print(f"  Loss range: {df['loss'].min():.6f} - {df['loss'].max():.6f}")

        if 'aime_accuracy' in df.columns:
            acc_available = df['aime_accuracy'].notna().sum()
            print(f"  AIME accuracy: {acc_available} values")
            if acc_available > 0:
                print(f"  Accuracy range: {df['aime_accuracy'].min():.4f} - {df['aime_accuracy'].max():.4f}")

        # Save to CSV
        output_path = PROJECT_ROOT / "wandb_metrics.csv"
        df.to_csv(output_path, index=False)
        print(f"\nSaved to: {output_path}")
        return df

    print("\nNo runs with sufficient data found!")
    return None


if __name__ == "__main__":
    main()
