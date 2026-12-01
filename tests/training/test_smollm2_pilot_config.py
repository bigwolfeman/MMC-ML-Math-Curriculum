"""The SmolLM2 phased pilot config (Spec 03 T-213) composes into the trainer's
flat keys: SmolLM2 tokenizer and record format, no Stage 1 mixture, the
bands 2-6 pool with a held-out split, and every tool_eval key declared."""
from __future__ import annotations

from pathlib import Path

from hydra import compose, initialize_config_dir

from olympiad_data.core.record_format import RecordFormatConfig
from olympiad_data.training.hydra_runtime import flatten_training_config, resolved_container
from olympiad_data.training.tool_eval import ToolEvalConfig

ROOT = Path(__file__).resolve().parents[2]


def _flat(name: str) -> dict:
    with initialize_config_dir(version_base="1.3", config_dir=str(ROOT / "configs")):
        config = compose(config_name=name, overrides=["runtime.output_dir=/tmp/olympiad-pilot-config-test"])
    return flatten_training_config(resolved_container(config))


def test_the_pilot_composes_to_a_smollm2_tool_run():
    flat = _flat("train/smollm2_staged_practical_pilot")
    assert flat["model"] == "hf_causal_lm" and flat["hf_model_id"] == "HuggingFaceTB/SmolLM2-135M"
    assert flat["tokenizer_base"] == "HuggingFaceTB/SmolLM2-135M" and flat["vocab_size"] == 49156
    assert RecordFormatConfig.from_mapping(flat["record_format"]) == RecordFormatConfig(mode="think_boxed")
    assert flat["auxiliary_children"] == [] and "auxiliary_stage1_stage_id" not in flat
    assert flat["tool_pool_dir"] == "data/tool_pool/spec03_b2-6"
    assert flat["tool_holdout_modulus"] == 10 and flat["tool_variant_per_stage"] is True
    assert flat["use_amp"] is True and flat["no_wandb"] is False
    tool_eval = ToolEvalConfig.from_flat_config(flat)
    assert (tool_eval.rows_per_stage, tool_eval.max_new_tokens, tool_eval.executor_workers) == (8, 256, 2)
