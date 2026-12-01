#!/usr/bin/env python3
"""Hydra-owned build of the balanced certified Stage 1 formal replay corpus."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import hydra
from omegaconf import DictConfig, OmegaConf

from olympiad_data.curriculum.schedule_compose import (
    compose_schedule_fragments,
    real_sample_stages,
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent


@hydra.main(
    version_base=None,
    config_path="../configs",
    config_name="data_build/stage1_formal_preview",
)
def main(config: DictConfig) -> None:
    resolved = OmegaConf.to_container(config, resolve=True, throw_on_missing=True)
    if not isinstance(resolved, dict):
        raise TypeError("resolved Stage 1 formal build config must be a mapping")

    curriculum = resolved["curriculum"]
    schedule = compose_schedule_fragments(
        curriculum["schedule_fragments"],
        config_root=PROJECT_ROOT / "configs",
        stage1_id=str(curriculum["stage1"]["stage_id"]),
    )
    stages = real_sample_stages(schedule)
    if not stages:
        raise RuntimeError("Stage 1 formal build resolved no real curriculum stages")
    if any("." not in stage for stage in stages):
        raise RuntimeError(f"formal build requires explicit real substages, got {stages}")

    command = [
        sys.executable,
        str(PROJECT_ROOT / "scripts/export_morph_shards.py"),
        "--stages",
        ",".join(stages),
        "--docs-per-substage",
        str(int(resolved["docs_per_stage"])),
        "--eval-holdout",
        str(int(resolved["eval_holdout"])),
        "--out",
        str(resolved["output_dir"]),
        "--seed",
        str(int(resolved["seed"])),
        "--tokenizer",
        str(resolved["tokenizer"]),
        "--format-mode",
        str(resolved["format_mode"]),
        "--max-seq-len",
        str(int(resolved["max_seq_len"])),
        "--workers",
        str(int(resolved["workers"])),
        "--chunk",
        str(int(resolved["chunk"])),
        "--certification-policy",
        str(resolved["certification_policy"]),
        "--wandb-project",
        str(resolved["wandb_project"]),
        "--wandb-entity",
        str(resolved["wandb_entity"]),
        "--wandb-name",
        str(resolved["wandb_name"]),
        "--wandb-mode",
        str(resolved["wandb_mode"]),
    ]
    subprocess.run(command, cwd=PROJECT_ROOT, check=True)


if __name__ == "__main__":
    main()
