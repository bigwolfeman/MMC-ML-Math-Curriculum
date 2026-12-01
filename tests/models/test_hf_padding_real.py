"""Right padding is inert on the real SmolLM2-135M (the claim behind
``HFCausalLMWrapper.right_padding_inert``, which sends the trainer's greedy
evaluation to the padded canvas, ``train_olympiad._canvas_greedy_generate``).

The situation the canvas creates: prompts of different lengths share one
right-padded tensor and the model runs with no attention mask. Each row's
logits at its real positions must equal the logits of that row run alone.
CPU, fp32, the model grown to the record vocabulary exactly as the trainer
builds it. The prompts are real records (the frozen identity-gate probe,
``data/identity_gate/probe_v1.jsonl``).

Skipped only when the base weights are not in the local HF cache
(``hf download HuggingFaceTB/SmolLM2-135M --revision <configs/model/smollm2_135m.yaml>``).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
import torch
import yaml

ROOT = Path(__file__).resolve().parents[2]
MODEL_CONFIG = yaml.safe_load((ROOT / "configs/model/smollm2_135m.yaml").read_text(encoding="utf-8"))
PROBE = ROOT / "data/identity_gate/probe_v1.jsonl"
# Same noise floor as the tiny-model test and the MORPH padding tests: GEMMs of
# two shapes on identical math. A pad that leaks moves logits by orders more.
PAD_TOLERANCE = 1e-4


def _weights_present() -> bool:
    from huggingface_hub import try_to_load_from_cache

    found = try_to_load_from_cache(MODEL_CONFIG["hf_model_id"], "model.safetensors",
                                   revision=MODEL_CONFIG["hf_revision"])
    return isinstance(found, str)


pytestmark = pytest.mark.skipif(
    not _weights_present(),
    reason=f"{MODEL_CONFIG['hf_model_id']}@{MODEL_CONFIG['hf_revision']} has no safetensors in the local HF cache",
)


@pytest.fixture(scope="module")
def model_and_prompts():
    from models.hf_causal_lm.wrapper import create_hf_causal_lm
    from olympiad_data.core.record_format import RecordFormatConfig
    from olympiad_data.vocab import build_augmented_tokenizer

    tokenizer, _ = build_augmented_tokenizer(
        tokenizer_name=MODEL_CONFIG["hf_model_id"], record_format=RecordFormatConfig(mode="think_boxed"),
        local_files_only=True,
    )
    assert len(tokenizer) == MODEL_CONFIG["vocab_size"]
    model = create_hf_causal_lm(
        len(tokenizer), "cpu", hf_model_id=MODEL_CONFIG["hf_model_id"], hf_revision=MODEL_CONFIG["hf_revision"],
        new_row_scale=MODEL_CONFIG["new_row_scale"], attn_implementation=MODEL_CONFIG["attn_implementation"],
    ).eval()
    rows = [json.loads(line) for line in PROBE.read_text(encoding="utf-8").splitlines() if line.strip()]
    # Four real records of four different lengths, each cut before its answer.
    texts = [rows[i]["text"].split("\\boxed{")[0] for i in (0, 2, 40, 120)]
    prompts = [torch.tensor(tokenizer(t, add_special_tokens=True)["input_ids"]) for t in texts]
    assert len({int(p.shape[0]) for p in prompts}) == 4
    return model, prompts, tokenizer


def _canvas_delta(model, prompts, fill) -> float:
    """max over rows of |logits(row alone) - logits(row in the padded batch)| at the row's real positions."""
    width = max(int(p.shape[0]) for p in prompts) + 16
    canvas = torch.stack([torch.cat([p, fill(width - int(p.shape[0]))]) for p in prompts])
    worst = 0.0
    with torch.no_grad():
        batch = model(canvas)["logits"]
        for row, prompt in enumerate(prompts):
            alone = model(prompt.unsqueeze(0))["logits"][0]
            worst = max(worst, float((alone - batch[row, : prompt.shape[0]]).abs().max()))
    return worst


def test_the_real_model_declares_right_padding_inert(model_and_prompts):
    model, _, _ = model_and_prompts
    assert model.hf_model.config.model_type == "llama"
    assert model.right_padding_inert


@pytest.mark.parametrize("pad", ["eos", "noise"])
def test_right_padding_is_inert_on_real_records(model_and_prompts, pad):
    model, prompts, tokenizer = model_and_prompts
    gen = torch.Generator().manual_seed(5)
    fill = {
        "eos": lambda n: torch.full((n,), tokenizer.eos_token_id, dtype=torch.long),
        "noise": lambda n: torch.randint(0, len(tokenizer), (n,), generator=gen),
    }[pad]
    delta = _canvas_delta(model, prompts, fill)
    print(f"\n[padding-causality SmolLM2-135M fp32] pad={pad}: max|dlogit| = {delta:.3e}")
    assert delta < PAD_TOLERANCE


def test_the_pad_content_never_reaches_a_real_position(model_and_prompts):
    """Same batch shape, two different pads: the real-position logits are
    bit-identical, so the residual above is GEMM shape noise, not the pad."""
    model, prompts, tokenizer = model_and_prompts
    width = max(int(p.shape[0]) for p in prompts) + 16
    gen = torch.Generator().manual_seed(9)
    eos = torch.stack([torch.cat([p, torch.full((width - len(p),), tokenizer.eos_token_id)]) for p in prompts])
    noise = torch.stack([torch.cat([p, torch.randint(0, len(tokenizer), (width - len(p),), generator=gen)])
                         for p in prompts])
    with torch.no_grad():
        a, b = model(eos)["logits"], model(noise)["logits"]
    for row, prompt in enumerate(prompts):
        assert torch.equal(a[row, : len(prompt)], b[row, : len(prompt)]), row
