"""The trainer's eval and debug-generation blocks run on a CPU device.

Before ``training/vram_probe.py`` both blocks called ``torch.cuda`` memory
functions unconditionally and crashed on CPU (the eval crash was caught and
printed as "AIME accuracy computation failed", so a CPU run silently had no
gen_em). The end-to-end test drives ``train_olympiad.py`` itself, on CPU, with
a tiny pretrained model through the ``hf_causal_lm`` path in think_boxed
mode: gate report, model manifest, two steps, the certified holdout eval and
debug generation. A second run injects an eval error and checks that it
stops training instead of being printed and skipped.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import torch

from olympiad_data.training.vram_probe import VramProbe

ROOT = Path(__file__).resolve().parents[2]


def test_vram_probe_is_silent_and_never_touches_cuda_off_cuda(monkeypatch):
    def boom(*args, **kwargs):
        raise AssertionError("torch.cuda called on a CPU device")

    for name in ("reset_peak_memory_stats", "memory_allocated", "max_memory_allocated", "empty_cache"):
        monkeypatch.setattr(torch.cuda, name, boom)
    lines = []
    probe = VramProbe(torch.device("cpu"))
    probe.start(lines.append, "eval")
    probe.finish(lines.append, "eval")
    assert lines == [] and probe.enabled is False


def test_vram_probe_reports_on_cuda(monkeypatch):
    values = iter([100 * 1024**2, 150 * 1024**2, 90 * 1024**2])
    monkeypatch.setattr(torch.cuda, "reset_peak_memory_stats", lambda device=None: None)
    monkeypatch.setattr(torch.cuda, "memory_allocated", lambda device=None: next(values))
    monkeypatch.setattr(torch.cuda, "max_memory_allocated", lambda device=None: 200 * 1024**2)
    monkeypatch.setattr(torch.cuda, "empty_cache", lambda: None)
    lines = []
    probe = VramProbe("cuda")
    probe.start(lines.append, "eval")
    probe.finish(lines.append, "eval")
    assert lines == [
        "[VRAM] Before eval: 100 MB allocated",
        "[VRAM] After eval: 150 MB allocated, peak: 200 MB, delta: +50 MB",
        "[VRAM] After empty_cache: 90 MB",
    ]
    with pytest.raises(RuntimeError, match="without a matching start"):
        probe.finish(lines.append, "eval")


def _tiny_smollm_shaped(path: Path) -> None:
    from transformers import LlamaConfig, LlamaForCausalLM

    torch.manual_seed(0)
    config = LlamaConfig(
        vocab_size=49152, hidden_size=32, intermediate_size=64, num_hidden_layers=1, num_attention_heads=4,
        num_key_value_heads=2, max_position_embeddings=1024, tie_word_embeddings=True, bos_token_id=0,
        eos_token_id=0,
    )
    model = LlamaForCausalLM(config)
    with torch.no_grad():
        model.get_input_embeddings().weight.mul_(60.0)
    model.save_pretrained(path, safe_serialization=True)


def _env() -> dict:
    env = dict(os.environ)
    env.update({"CUDA_VISIBLE_DEVICES": "", "OMP_NUM_THREADS": "1", "HF_HUB_OFFLINE": "1", "WANDB_MODE": "disabled"})
    return env


@pytest.fixture(scope="module")
def cpu_run(tmp_path_factory):
    """A tiny model, its passed G-01 report, and a CPU think_boxed config."""
    root = tmp_path_factory.mktemp("cpu_eval")
    model_dir = root / "tiny"
    _tiny_smollm_shaped(model_dir)
    gate = subprocess.run(
        [sys.executable, "scripts/smollm2_identity_gate.py", "--model-id", str(model_dir), "--threads", "1",
         "--batch-size", "16", "--out-dir", str(root / "gate")],
        cwd=ROOT, env=_env(), capture_output=True, text=True, timeout=600,
    )
    assert gate.returncode == 0, gate.stdout[-2000:] + gate.stderr[-4000:]
    report = root / "gate" / "identity_gate_report.json"
    config = root / "cpu.yaml"
    config.write_text(
        "model:\n"
        f"  hf_model_id: {model_dir}\n"
        "  vocab_size: 49156\n"
        f"  identity_gate_report: {report}\n"
        "teacher_forcing:\n  enabled: false\n  max_grad_norm: 1.0\n"
        "training:\n  batch_size: 2\n  seq_len: 512\n  max_seq_len: 512\n  learning_rate: 1.0e-3\n"
        "  warmup_steps: 1\n  use_amp: false\n  log_every: 1\n"
        "  curriculum_holdout_batch_size: 2\n  curriculum_holdout_max_gen_tokens: 8\n"
        "data:\n  tokenizer_base: HuggingFaceTB/SmolLM2-135M\n  record_format:\n    mode: think_boxed\n"
    )
    return root, config


def _trainer_args(config: Path, ckpt: Path) -> list:
    return [
        "--config", str(config), "--model", "hf_causal_lm", "--start-stage", "2.3", "--max-steps", "2",
        "--batch-size", "2", "--eval-every", "1", "--sample-every", "2", "--shard-size", "8",
        "--num-workers", "1", "--prefetch-count", "1", "--nocheckpoint", "--no-wandb",
        "--checkpoint-dir", str(ckpt),
    ]


def test_trainer_eval_and_debug_generation_run_on_cpu(cpu_run):
    root, config = cpu_run
    ckpt = root / "ckpt_ok"
    run = subprocess.run(
        [sys.executable, "src/train_olympiad.py", *_trainer_args(config, ckpt)],
        cwd=ROOT, env=_env(), capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL,
    )
    out = run.stdout + run.stderr
    assert run.returncode == 0, out[-6000:]
    assert "[CERTIFIED HOLDOUT] Step 1" in out and "[CERTIFIED HOLDOUT] Step 2" in out, out[-6000:]
    assert "[DEBUG] Step 2" in out and "OUTPUT (prompt +" in out, out[-6000:]
    assert "AIME accuracy computation failed" not in out
    assert "[VRAM]" not in out
    assert "Training finished at step 2" in out
    manifest = json.loads((ckpt / "model_manifest.json").read_text())
    assert manifest["identity_gate"]["passed"] is True
    assert manifest["resize"]["new_ids"] == [49152, 49153, 49154, 49155]
    assert [t["id"] for t in manifest["record_tokens"]["tokens"]] == [49152, 49153, 49154, 49155]
    assert manifest["source"]["model"]["safetensors_sha256"]["model.safetensors"]


_FAILING_EVAL_DRIVER = """
import sys
sys.path.insert(0, {src!r})
import train_olympiad

def broken_eval(**kwargs):
    raise RuntimeError("injected eval failure")

train_olympiad.compute_aime_accuracy_batch = broken_eval
sys.argv = ["train_olympiad.py", *{args!r}]
train_olympiad.main()
"""


def test_a_failing_certified_holdout_eval_stops_the_run(cpu_run):
    """The eval feeds graduation, so an error in it must stop training.

    The old block caught every exception, printed one line and trained on;
    this run would then have reached "Training finished at step 2" with exit 0.
    """
    root, config = cpu_run
    driver = root / "failing_eval_driver.py"
    driver.write_text(_FAILING_EVAL_DRIVER.format(
        src=str(ROOT / "src"), args=_trainer_args(config, root / "ckpt_fail"),
    ))
    run = subprocess.run(
        [sys.executable, str(driver)],
        cwd=ROOT, env=_env(), capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL,
    )
    out = run.stdout + run.stderr
    assert run.returncode != 0, out[-6000:]
    assert "[EVAL] Triggering certified current-stage holdout at step 1" in out, out[-6000:]
    assert "Error during training: injected eval failure" in out, out[-6000:]
    assert "RuntimeError: injected eval failure" in out, out[-6000:]
    assert "Training failed at step 1: RuntimeError" in out, out[-6000:]
    assert "[CERTIFIED HOLDOUT]" not in out
    assert "Training finished" not in out
