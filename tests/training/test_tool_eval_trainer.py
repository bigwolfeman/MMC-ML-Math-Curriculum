"""The trainer logs the tool channel at its evaluation window (Spec 03 T-211).

``train_olympiad.py`` runs on CPU with a tiny pretrained model through the
``hf_causal_lm`` path in think_boxed mode, on a bundle stage whose members are
the two stages of the real fixture pool (``fixtures/tool_pool_2a``: 6.12.2 and
8.1, holdout modulus 10). A driver records every ``wandb.log`` call and every
wandb config update; the run must log the tool keys at each evaluation window,
overall and per stage, with rates in [0, 1], and push the tool-eval config and
the executor's environment digest into the wandb config.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from training.test_cpu_eval_path import _env, _tiny_smollm_shaped

ROOT = Path(__file__).resolve().parents[2]
POOL = Path(__file__).resolve().parent / "fixtures" / "tool_pool_2a"
ROWS_PER_STAGE = 2

_DRIVER = """
import json, sys
sys.path.insert(0, {src!r})
import wandb
from olympiad_data.training import wandb_logger

LOG = open({log!r}, "w")

def log(data, step=None, **kwargs):
    LOG.write(json.dumps({{"step": step, "data": {{k: v for k, v in data.items() if k.startswith("tool/")}}}}) + "\\n")
    LOG.flush()

def log_config(self, config):
    LOG.write(json.dumps({{"config": config}}, default=str) + "\\n")
    LOG.flush()

_init = wandb.init

def init(*args, **kwargs):
    # wandb.init rebinds the module's `log` to the new run's; record through it.
    run = _init(*args, **kwargs)
    wandb.log = log
    return run

wandb.init = init
wandb.log = log
wandb_logger.WandBLogger.log_config = log_config
import train_olympiad
sys.argv = ["train_olympiad.py", *{args!r}]
train_olympiad.main()
"""


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    root = tmp_path_factory.mktemp("tool_eval_trainer")
    model_dir = root / "tiny"
    _tiny_smollm_shaped(model_dir)
    gate = subprocess.run(
        [sys.executable, "scripts/smollm2_identity_gate.py", "--model-id", str(model_dir), "--threads", "1",
         "--batch-size", "16", "--out-dir", str(root / "gate")],
        cwd=ROOT, env=_env(), capture_output=True, text=True, timeout=600,
    )
    assert gate.returncode == 0, gate.stdout[-2000:] + gate.stderr[-4000:]
    config = root / "cpu.yaml"
    config.write_text(
        "model:\n"
        f"  hf_model_id: {model_dir}\n"
        "  vocab_size: 49156\n"
        f"  identity_gate_report: {root / 'gate' / 'identity_gate_report.json'}\n"
        "teacher_forcing:\n  enabled: false\n  max_grad_norm: 1.0\n"
        "training:\n  batch_size: 4\n  seq_len: 512\n  max_seq_len: 512\n  learning_rate: 1.0e-3\n"
        "  warmup_steps: 1\n  use_amp: false\n  log_every: 1\n"
        "  curriculum_holdout_batch_size: 2\n  curriculum_holdout_max_gen_tokens: 8\n"
        f"  tool_variant_fraction: 0.5\n  tool_pool_dir: {POOL}\n  tool_holdout_modulus: 10\n"
        f"  tool_eval_enabled: true\n  tool_eval_rows_per_stage: {ROWS_PER_STAGE}\n"
        "  tool_eval_max_new_tokens: 128\n  tool_eval_batch_size: 4\n"
        "  tool_eval_executor_workers: 2\n  tool_eval_executor_timeout_s: 10.0\n"
        "data:\n  tokenizer_base: HuggingFaceTB/SmolLM2-135M\n  record_format:\n    mode: think_boxed\n"
    )
    run_config = root / "run.yaml"
    run_config.write_text(
        'name: "t211_tool_eval"\n'
        'description: "T-211: the trainer logs the tool channel"\n'
        'default_completion:\n  mode: "aime_accuracy"\n  consecutive_perfect_evals: 3\n  timeout_steps: 100000\n'
        'default_checkpoint:\n  mode: "interval"\n  interval_steps: 100000\n  save_optimizer: false\n'
        '  save_curriculum: false\n'
        "stages:\n"
        '  - stage_id: "bundle.t211.tool_eval"\n'
        '    description: "T-211 test: the two stages of the fixture pool"\n'
        '    sample_stages: ["6.12.2", "8.1"]\n'
        '    eval_stages: ["6.12.2", "8.1"]\n'
    )
    log = root / "wandb_log.jsonl"
    args = [
        "--config", str(config), "--run", str(run_config), "--model", "hf_causal_lm", "--max-steps", "2",
        "--batch-size", "4", "--eval-every", "1", "--sample-every", "0", "--shard-size", "8",
        "--num-workers", "1", "--prefetch-count", "1", "--nocheckpoint",
        "--checkpoint-dir", str(root / "ckpt"),
    ]
    driver = root / "driver.py"
    driver.write_text(_DRIVER.format(src=str(ROOT / "src"), log=str(log), args=args))
    env = _env()
    env["WANDB_MODE"] = "disabled"
    proc = subprocess.run(
        [sys.executable, str(driver)],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=1200, stdin=subprocess.DEVNULL,
    )
    out = proc.stdout + proc.stderr
    assert proc.returncode == 0, out[-8000:]
    records = [json.loads(line) for line in log.read_text().splitlines()]
    return out, records


def test_every_eval_window_logs_the_tool_keys_overall_and_per_stage(run):
    out, records = run
    windows = [r for r in records if r.get("data") and "tool/eval_rows" in r["data"]]
    assert [w["step"] for w in windows] == [1, 2], out[-6000:]
    for window in windows:
        data = window["data"]
        assert data["tool/eval_rows"] == 2 * ROWS_PER_STAGE
        for prefix in ("tool/", "tool/stage_6.12.2/", "tool/stage_8.1/"):
            for key in ("exec_acc", "pred_acc", "answer_acc"):
                assert 0.0 <= data[prefix + key] <= 1.0, (prefix + key, data)
            assert 0 <= data[prefix + "malformed"] <= data[prefix + "eval_rows"]
        assert data["tool/stage_6.12.2/eval_rows"] == data["tool/stage_8.1/eval_rows"] == ROWS_PER_STAGE
        assert data["tool/skipped_lean"] == 0
        assert data["tool/eval_seconds"] > 0
    assert out.count("[TOOL EVAL] step") == 2
    assert "Training finished at step 2" in out


def test_the_tool_eval_config_and_executor_digest_reach_the_wandb_config(run):
    out, records = run
    configs = [r["config"]["tool_eval"] for r in records if "config" in r and "tool_eval" in r["config"]]
    assert len(configs) == 1, out[-4000:]
    cfg = configs[0]
    assert {k: cfg[k] for k in ("enabled", "rows_per_stage", "max_new_tokens", "batch_size",
                                "executor_workers", "executor_timeout_s")} == {
        "enabled": True, "rows_per_stage": ROWS_PER_STAGE, "max_new_tokens": 128, "batch_size": 4,
        "executor_workers": 2, "executor_timeout_s": 10.0,
    }
    assert len(cfg["executor_environment_digest"]) == 16
    assert cfg["executor"]["hashseed"] == "0"
    assert "[*] Tool eval ON: every 1 steps" in out
