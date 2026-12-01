"""Greedy generation of an HF causal LM goes through the padded canvas (Spec 03 T-212).

``train_olympiad._greedy_generate_prompts`` sends a model whose
``right_padding_inert`` is True to ``_canvas_greedy_generate`` (one
right-padded tensor, no mask, the whole prefix recomputed each step) and any
other model to ``_per_length_greedy_generate`` (equal-length groups through
the model's KV-cached ``generate``). The canvas is correct only if right
padding is inert (tests/models/test_hf_causal_lm.py, test_hf_padding_real.py);
here: the routing, and that the two paths give the same tokens in fp32, on a
tiny saved Llama and on the real SmolLM2-135M with real held-out tool prompts
(the committed fixture pool ``fixtures/tool_pool_2a``).
"""
from __future__ import annotations

from pathlib import Path

import pytest
import torch
import yaml

import train_olympiad
from models.hf_causal_lm.wrapper import HFCausalLMWrapper, create_hf_causal_lm
from train_olympiad import _canvas_greedy_generate, _greedy_generate_prompts, _per_length_greedy_generate

ROOT = Path(__file__).resolve().parents[2]
POOL = Path(__file__).resolve().parent / "fixtures" / "tool_pool_2a"
MODEL_CONFIG = yaml.safe_load((ROOT / "configs/model/smollm2_135m.yaml").read_text(encoding="utf-8"))
VOCAB = 100
EOS = 0


@pytest.fixture(scope="module")
def tiny_dir(tmp_path_factory) -> Path:
    from transformers import LlamaConfig, LlamaForCausalLM

    torch.manual_seed(0)
    config = LlamaConfig(vocab_size=VOCAB, hidden_size=32, intermediate_size=64, num_hidden_layers=2,
                         num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=64,
                         tie_word_embeddings=True, bos_token_id=EOS, eos_token_id=EOS)
    model = LlamaForCausalLM(config)
    with torch.no_grad():
        model.get_input_embeddings().weight.mul_(20.0)
    path = tmp_path_factory.mktemp("tiny_llama_canvas")
    model.save_pretrained(path, safe_serialization=True)
    return path


@pytest.fixture()
def tiny(tiny_dir) -> HFCausalLMWrapper:
    return create_hf_causal_lm(VOCAB, "cpu", hf_model_id=str(tiny_dir)).eval()


def _prompts(lengths=(5, 9, 9, 14, 3)) -> list:
    gen = torch.Generator().manual_seed(3)
    return [torch.randint(1, VOCAB, (n,), generator=gen) for n in lengths]


def test_an_hf_model_generates_on_the_canvas_with_the_per_length_tokens(tiny, monkeypatch):
    prompts = _prompts()
    with torch.no_grad():
        reference = _per_length_greedy_generate(tiny, prompts, 12, None, EOS)

    def no_kv(*args, **kwargs):
        raise AssertionError("the KV-cached generate ran for a right_padding_inert model")

    monkeypatch.setattr(HFCausalLMWrapper, "generate", no_kv)
    with torch.no_grad():
        routed = _greedy_generate_prompts(tiny, prompts, 12, None, EOS)
    assert routed == reference
    assert any(len(tokens) == 12 for tokens in routed[0])  # something ran to the cap


def test_an_unproven_architecture_keeps_the_per_length_path(tiny, monkeypatch):
    tiny.hf_model.config.model_type = "mamba"
    assert not tiny.right_padding_inert

    def no_canvas(*args, **kwargs):
        raise AssertionError("the canvas ran for a model without right_padding_inert")

    monkeypatch.setattr(train_olympiad, "_canvas_greedy_generate", no_canvas)
    with torch.no_grad():
        tokens, limits = _greedy_generate_prompts(tiny, _prompts(), 6, None, EOS)
    assert len(tokens) == 5 and len(limits) == 5
    # The module-level name is the original function (imported before the patch).
    with pytest.raises(ValueError, match="does not declare right_padding_inert"):
        _canvas_greedy_generate(tiny, _prompts(), 6, None, EOS)


def test_one_row_at_the_context_limit_does_not_stop_the_others(tiny):
    assert tiny.config.max_seq_len == 64
    prompts = _prompts((60, 20))
    with torch.no_grad():
        tokens, limits = _canvas_greedy_generate(tiny, prompts, 30, None, None)
    # Row 0 fills the 64 positions (4 new ids) and reports the limit; row 1
    # goes on to its own 30-id cap, and reports that limit too.
    assert len(tokens[0]) == 4 and limits[0] is True
    assert len(tokens[1]) == 30 and limits[1] is True


def test_a_shorter_prompt_at_the_token_cap_reports_the_limit(tiny):
    prompts = _prompts((5, 11))
    with torch.no_grad():
        tokens, limits = _canvas_greedy_generate(tiny, prompts, 7, None, None)
    assert [len(t) for t in tokens] == [7, 7] and limits == [True, True]
    # With an EOS that the model emits, the row stops there and is not at a limit.
    stop = tokens[0][2]
    with torch.no_grad():
        tokens, limits = _canvas_greedy_generate(tiny, prompts, 7, None, stop)
    assert tokens[0][-1] == stop and len(tokens[0]) <= 3 and limits[0] is False


def _real_weights_present() -> bool:
    from huggingface_hub import try_to_load_from_cache

    found = try_to_load_from_cache(MODEL_CONFIG["hf_model_id"], "model.safetensors",
                                   revision=MODEL_CONFIG["hf_revision"])
    return isinstance(found, str)


@pytest.mark.skipif(not _real_weights_present(),
                    reason="the SmolLM2-135M base weights are not in the local HF cache")
def test_real_model_canvas_equals_the_kv_path_in_fp32_on_real_tool_prompts():
    from olympiad_data.core.record_format import RecordFormatConfig
    from olympiad_data.datasets.tool_variants import ToolRecordPool
    from olympiad_data.training.tool_eval import heldout_tool_eval_set
    from olympiad_data.vocab import build_augmented_tokenizer

    tokenizer, formatter = build_augmented_tokenizer(
        tokenizer_name=MODEL_CONFIG["hf_model_id"], record_format=RecordFormatConfig(mode="think_boxed"),
        local_files_only=True,
    )
    pool = ToolRecordPool(POOL, tokenizer, eos_token_id=tokenizer.eos_token_id,
                          record_format=formatter.record_format, holdout_modulus=10)
    model = create_hf_causal_lm(
        len(tokenizer), "cpu", hf_model_id=MODEL_CONFIG["hf_model_id"], hf_revision=MODEL_CONFIG["hf_revision"],
        new_row_scale=MODEL_CONFIG["new_row_scale"], attn_implementation=MODEL_CONFIG["attn_implementation"],
    ).eval()
    assert model.right_padding_inert
    items = heldout_tool_eval_set(pool, ["6.12.2", "8.1"], 2).items
    prompts = [item.prompt_ids for item in items]
    assert len({int(p.shape[0]) for p in prompts}) >= 3, [int(p.shape[0]) for p in prompts]
    with torch.no_grad():
        canvas = _canvas_greedy_generate(model, prompts, 16, None, tokenizer.eos_token_id)
        per_length = _per_length_greedy_generate(model, prompts, 16, None, tokenizer.eos_token_id)
    assert canvas == per_length
