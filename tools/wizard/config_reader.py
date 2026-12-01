"""Reads existing configs and checkpoints for wizard context."""

from __future__ import annotations

import os
from pathlib import Path

import yaml


# Project root (tools/wizard/../../)
PROJECT_ROOT = Path(__file__).parent.parent.parent


def list_run_configs() -> list[dict[str, str]]:
    """List available run configs from configs/runs/.

    Returns:
        List of dicts with 'name', 'path', and 'description' keys.
    """
    runs_dir = PROJECT_ROOT / "configs" / "runs"
    if not runs_dir.exists():
        return []

    configs = []
    for f in sorted(runs_dir.glob("*.yaml")):
        info = {"name": f.stem, "path": str(f), "description": ""}
        try:
            with open(f) as fh:
                data = yaml.safe_load(fh) or {}
                info["description"] = data.get("description", "")
                stages = data.get("stages", [])
                info["num_stages"] = len(stages)
        except Exception:
            pass
        configs.append(info)
    return configs


def list_checkpoints() -> list[dict[str, str]]:
    """List available checkpoints from checkpoints/ directory.

    Returns:
        List of dicts with 'name', 'path', and 'step' keys.
    """
    ckpt_dir = PROJECT_ROOT / "checkpoints"
    if not ckpt_dir.exists():
        return []

    checkpoints = []
    for f in sorted(ckpt_dir.glob("*.pt")):
        info = {"name": f.name, "path": str(f)}
        # Try to extract step number from filename
        name = f.stem
        if "step_" in name:
            try:
                info["step"] = int(name.split("step_")[1].split("_")[0])
            except (ValueError, IndexError):
                info["step"] = -1
        else:
            info["step"] = -1
        checkpoints.append(info)

    # Sort by step number descending
    checkpoints.sort(key=lambda c: c.get("step", -1), reverse=True)
    return checkpoints


def read_yaml_config(path: str | Path) -> dict:
    """Read and parse a YAML config file."""
    path = Path(path)
    if not path.exists():
        return {}
    with open(path) as f:
        return yaml.safe_load(f) or {}
