#!/usr/bin/env python3
"""Extract metrics from wandb SQLite database."""

import sqlite3
import json
import pandas as pd
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def extract_metrics_from_wandb_db(db_path):
    """Extract metrics from wandb SQLite database."""
    print(f"Opening database: {db_path}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # List all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print(f"Tables: {[t[0] for t in tables]}")

    # Look for history table
    if any('history' in t[0] for t in tables):
        # Get history data
        cursor.execute("SELECT * FROM history LIMIT 1")
        print(f"History columns: {[desc[0] for desc in cursor.description]}")

        # Read all history
        df = pd.read_sql_query("SELECT * FROM history", conn)
        print(f"Loaded {len(df)} rows")

        conn.close()
        return df

    # Alternative: look for metrics in other tables
    for table_name, in tables:
        cursor.execute(f"SELECT * FROM {table_name} LIMIT 1")
        columns = [desc[0] for desc in cursor.description]
        print(f"\nTable '{table_name}' columns: {columns}")

        # If it looks like metrics data, try to load it
        if any(col in ['loss', 'step', '_step', 'accuracy'] for col in columns):
            df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
            print(f"Loaded {len(df)} rows from {table_name}")
            conn.close()
            return df

    conn.close()
    raise ValueError("Could not find metrics data in database")


def main():
    # Find most recent run
    wandb_dir = PROJECT_ROOT / "wandb"

    run_dirs = sorted([d for d in wandb_dir.iterdir() if d.is_dir() and d.name.startswith("run-")],
                     key=lambda x: x.stat().st_mtime, reverse=True)

    if not run_dirs:
        print("No wandb runs found!")
        return

    run_path = run_dirs[0]
    print(f"Using run: {run_path}")

    # Find .wandb file
    wandb_files = list(run_path.glob("*.wandb"))
    if not wandb_files:
        print("No .wandb files found!")
        return

    db_path = wandb_files[0]
    print(f"Database: {db_path}")

    # Extract data
    df = extract_metrics_from_wandb_db(db_path)

    # Save to CSV
    output_path = PROJECT_ROOT / "wandb_metrics.csv"
    df.to_csv(output_path, index=False)
    print(f"\nSaved to: {output_path}")
    print(f"Columns: {list(df.columns)}")


if __name__ == "__main__":
    main()
