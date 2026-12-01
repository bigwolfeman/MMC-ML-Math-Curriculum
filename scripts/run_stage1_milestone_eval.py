#!/usr/bin/env python3
"""Run the locked Stage-1 transition suites sequentially for one checkpoint."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import hydra
from omegaconf import DictConfig, OmegaConf


REPO_ROOT = Path(__file__).resolve().parent.parent


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(16 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _append_limit(command: list[str], flag: str, value: Any) -> None:
    if value is not None:
        command.extend((flag, str(int(value))))


def build_commands(cfg: DictConfig) -> tuple[list[list[str]], Path, str]:
    """Build the exact child commands; exported for contract tests."""
    if cfg.checkpoint is None or cfg.milestone_tokens is None:
        raise ValueError("checkpoint and milestone_tokens are required")
    checkpoint = Path(str(cfg.checkpoint)).resolve()
    if not checkpoint.is_file():
        raise FileNotFoundError(checkpoint)
    milestone = int(cfg.milestone_tokens)
    profile_name = (
        "final" if milestone >= int(cfg.final_milestone) else "intermediate"
    )
    profile = cfg.profiles[profile_name]
    output_dir = Path(str(cfg.output_root)).resolve() / f"tokens_{milestone:09d}"
    output_dir.mkdir(parents=True, exist_ok=True)
    run_stem = f"stage1-{milestone:09d}-{profile_name}"
    commands: list[list[str]] = []

    if bool(cfg.suites.ir_ladder.enabled):
        command = [
            sys.executable,
            str(REPO_ROOT / "scripts/eval_ir_ladder.py"),
            f"checkpoint={checkpoint}",
            f"model_config={Path(str(cfg.model_config)).resolve()}",
            f"morph_root={cfg.morph_root}",
            f"data.train_ir={Path(str(cfg.suites.ir_ladder.train_ir)).resolve()}",
            f"data.eval_ir={Path(str(cfg.suites.ir_ladder.eval_ir)).resolve()}",
            # Hydra's CLI null literal is lowercase ``null``. Serializing
            # Python None as ``None`` produces a string and later int("None").
            f"data.limit={'null' if profile.ir_limit is None else int(profile.ir_limit)}",
            f"eval.lanes={OmegaConf.to_container(cfg.suites.ir_ladder.lanes)}",
            f"eval.device={cfg.device}",
            f"eval.precision={cfg.precision}",
            f"eval.max_new_tokens={int(profile.ir_max_new_tokens)}",
            f"eval.exact_length_batch_size={int(cfg.suites.ir_ladder.exact_length_batch_size)}",
            f"output_json={output_dir / 'ir_ladder.json'}",
            f"wandb.project={cfg.wandb.project}",
            f"wandb.group={cfg.wandb.group}",
            f"wandb.mode={cfg.wandb.mode}",
            f"wandb.name={run_stem}-ir-ladder",
        ]
        commands.append(command)

    if bool(cfg.suites.formal_math.enabled):
        command = [
            sys.executable,
            str(REPO_ROOT / "scripts/eval_math_checkpoint.py"),
            "--ckpt", str(checkpoint),
            "--config", str(Path(str(cfg.model_config)).resolve()),
            "--eval-file", str(Path(str(cfg.suites.formal_math.eval_file)).resolve()),
            "--device", str(cfg.device),
            "--max-new-tokens", str(int(cfg.suites.formal_math.answer_given_max_new_tokens)),
            "--free-run-max-new-tokens", str(int(profile.formal_free_run_max_new_tokens)),
            "--out-json", str(output_dir / "formal_math.json"),
            "--wandb-project", str(cfg.wandb.project),
            "--wandb-name", f"{run_stem}-formal-math",
            "--wandb-group", str(cfg.wandb.group),
            "--wandb-mode", str(cfg.wandb.mode),
        ]
        _append_limit(command, "--limit", profile.formal_limit)
        if str(cfg.precision) == "fp32":
            command.append("--no-bf16")
        commands.append(command)

    if bool(cfg.suites.general.enabled):
        command = [
            sys.executable,
            str(REPO_ROOT / "scripts/eval_general_benchmarks.py"),
            "--ckpt", str(checkpoint),
            "--config", str(Path(str(cfg.model_config)).resolve()),
            "--which", str(cfg.suites.general.which),
            "--device", str(cfg.device),
            "--max-new-tokens", str(int(profile.general_max_new_tokens)),
            "--exact-length-batch-size", str(int(cfg.suites.general.exact_length_batch_size)),
            "--hf-cache-dir", str(Path(str(cfg.suites.general.hf_cache_dir)).resolve()),
            "--out-json", str(output_dir / "general.json"),
            "--wandb-project", str(cfg.wandb.project),
            "--wandb-name", f"{run_stem}-general",
            "--wandb-group", str(cfg.wandb.group),
            "--wandb-mode", str(cfg.wandb.mode),
        ]
        _append_limit(command, "--limit", profile.general_limit)
        if str(cfg.precision) == "fp32":
            command.append("--no-bf16")
        commands.append(command)

    if not commands:
        raise ValueError("no milestone evaluation suites are enabled")
    return commands, output_dir, profile_name


@hydra.main(
    version_base="1.3",
    config_path="../configs/eval",
    config_name="nlp_math_transition_v2",
)
def main(cfg: DictConfig) -> None:
    effective = cfg
    if cfg.frozen_config is not None:
        effective = OmegaConf.load(str(cfg.frozen_config))
    commands, output_dir, profile_name = build_commands(effective)
    completed: list[dict[str, Any]] = []
    for index, command in enumerate(commands, start=1):
        print(f"[milestone-eval] suite {index}/{len(commands)}: {command[1]}")
        subprocess.run(command, cwd=REPO_ROOT, check=True)
        completed.append({"script": command[1], "argv": command[2:]})

    checkpoint = Path(str(effective.checkpoint)).resolve()
    manifest = {
        "milestone_tokens": int(effective.milestone_tokens),
        "profile": profile_name,
        "checkpoint": str(checkpoint),
        "checkpoint_sha256": _sha256(checkpoint),
        "config": OmegaConf.to_container(effective, resolve=True),
        "completed_commands": completed,
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"[milestone-eval] completed manifest: {manifest_path}")


if __name__ == "__main__":
    main()
