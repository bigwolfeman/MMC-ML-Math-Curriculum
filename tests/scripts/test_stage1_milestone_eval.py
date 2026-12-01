from __future__ import annotations

from pathlib import Path

from omegaconf import OmegaConf

from scripts.run_stage1_milestone_eval import build_commands


ROOT = Path(__file__).resolve().parents[2]


def _config(tmp_path: Path, milestone: int):
    cfg = OmegaConf.load(ROOT / "configs/eval/nlp_math_transition_v2.yaml")
    cfg.checkpoint = str(tmp_path / "checkpoint.pt")
    Path(cfg.checkpoint).write_bytes(b"checkpoint fixture")
    cfg.milestone_tokens = milestone
    cfg.output_root = str(tmp_path / "outputs")
    return cfg


def test_intermediate_milestone_builds_three_sequential_real_suites(tmp_path: Path) -> None:
    cfg = _config(tmp_path, 25_000_000)
    commands, output_dir, profile = build_commands(cfg)

    assert profile == "intermediate"
    assert output_dir.name == "tokens_025000000"
    assert [Path(command[1]).name for command in commands] == [
        "eval_ir_ladder.py",
        "eval_math_checkpoint.py",
        "eval_general_benchmarks.py",
    ]
    assert "data.limit=64" in commands[0]
    assert f"model_config={Path(cfg.model_config).resolve()}" in commands[0]
    assert Path(cfg.model_config).name == "d512_math_seed_4pre.py"
    assert commands[1][commands[1].index("--limit") + 1] == "64"
    assert commands[2][commands[2].index("--limit") + 1] == "128"


def test_final_milestone_uses_full_locked_datasets(tmp_path: Path) -> None:
    commands, _, profile = build_commands(_config(tmp_path, 150_000_000))

    assert profile == "final"
    assert "data.limit=null" in commands[0]
    assert "data.limit=None" not in commands[0]
    assert "--limit" not in commands[1]
    assert "--limit" not in commands[2]
