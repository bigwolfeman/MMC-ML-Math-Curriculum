"""The run config logs the shape of the model that was built (train_olympiad._logged_model_shape).

An HF model takes its shape from its checkpoint config; the generic
``d_model``/``n_layers``/``n_heads`` arguments never reach it. The trainer
logged those generic values (768/12/12) for SmolLM2-135M (576/30/9) until
2026-09-30 (Spec 03 S3-TR).
"""
from __future__ import annotations

from types import SimpleNamespace

import torch

from models.hf_causal_lm.wrapper import create_hf_causal_lm
from train_olympiad import _logged_model_shape

GENERIC = SimpleNamespace(d_model=768, n_layers=12, n_heads=12)


def test_an_hf_model_logs_its_checkpoint_shape(tmp_path):
    from transformers import LlamaConfig, LlamaForCausalLM

    torch.manual_seed(0)
    config = LlamaConfig(vocab_size=100, hidden_size=48, intermediate_size=96, num_hidden_layers=3,
                         num_attention_heads=6, num_key_value_heads=2, max_position_embeddings=64,
                         tie_word_embeddings=True)
    LlamaForCausalLM(config).save_pretrained(tmp_path, safe_serialization=True)
    model = create_hf_causal_lm(100, "cpu", hf_model_id=str(tmp_path))
    shape = _logged_model_shape(model, {}, GENERIC)
    assert (shape["d_model"], shape["n_layers"], shape["n_heads"], shape["n_kv_heads"], shape["d_ff"]) == (48, 3, 6, 2, 96)
    assert shape["hf_model_id"] == str(tmp_path) and "model_block_size" not in shape


def test_a_registry_model_logs_the_config_it_was_built_from():
    shape = _logged_model_shape(torch.nn.Linear(2, 2), {"d_model": 512, "n_layers": 8}, GENERIC)
    assert (shape["d_model"], shape["n_layers"], shape["n_heads"]) == (512, 8, 12)
    assert shape["model_block_size"] == 64
