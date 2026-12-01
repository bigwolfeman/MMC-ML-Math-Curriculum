"""hf_causal_lm: the pretrained HF model path, its manifest and the §2.4 gate.

A tiny random Llama saved with ``save_pretrained`` (config.json +
model.safetensors) stands in for SmolLM2: the factory, the manifest, the gate
and the binding read it through exactly the code path the trainer uses. The
real-model numbers come from ``scripts/smollm2_identity_gate.py``.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
import torch
import torch.nn.functional as F

from models import ModelRegistry
from models.hf_causal_lm.identity_gate import (
    IdentityGateError,
    IdentityGateThresholds,
    build_run_manifest,
    check_gate_binding,
    run_identity_gate,
)
from models.hf_causal_lm.source_manifest import (
    file_sha256,
    model_source_manifest,
    resolve_source,
    tokenizer_source_manifest,
)
from models.hf_causal_lm.wrapper import HFCausalLMWrapper, create_hf_causal_lm, load_pretrained_causal_lm

BASE_VOCAB = 96
NEW = 4


def _tiny(tied: bool = True):
    from transformers import LlamaConfig, LlamaForCausalLM

    torch.manual_seed(0)
    config = LlamaConfig(
        vocab_size=BASE_VOCAB, hidden_size=32, intermediate_size=64, num_hidden_layers=2,
        num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=128,
        tie_word_embeddings=tied, bos_token_id=0, eos_token_id=0,
    )
    model = LlamaForCausalLM(config)
    with torch.no_grad():
        # Peaked logits, as a trained model has: the new rows' mean then gets
        # a small share of the softmax, like the real SmolLM2 measurement.
        model.get_input_embeddings().weight.mul_(40.0)
    return model


@pytest.fixture(scope="module")
def model_dir(tmp_path_factory) -> Path:
    path = tmp_path_factory.mktemp("tiny_llama")
    _tiny().save_pretrained(path, safe_serialization=True)
    return path


@pytest.fixture(scope="module")
def untied_dir(tmp_path_factory) -> Path:
    path = tmp_path_factory.mktemp("tiny_llama_untied")
    _tiny(tied=False).save_pretrained(path, safe_serialization=True)
    return path


def _probe(n: int = 12, length: int = 20):
    gen = torch.Generator().manual_seed(7)
    return [torch.randint(1, BASE_VOCAB, (length - (i % 5),), generator=gen).tolist() for i in range(n)]


# ---------------------------------------------------------------------------
# Factory and protocol
# ---------------------------------------------------------------------------


def test_registry_builds_the_resized_model_with_every_parameter_trainable(model_dir):
    model = ModelRegistry.create("hf_causal_lm", vocab_size=BASE_VOCAB + NEW, device="cpu",
                                 hf_model_id=str(model_dir), d_model=512, n_heads=8)
    assert isinstance(model, HFCausalLMWrapper)
    assert model.vocab_size == BASE_VOCAB + NEW and model.hidden_size == 32
    assert model.config.max_seq_len == 128 and model.config.base_vocab_size == BASE_VOCAB
    assert model.training
    assert all(p.requires_grad for p in model.parameters())
    assert all(p.dtype == torch.float32 for p in model.parameters())
    assert model.resize == {"old_rows": BASE_VOCAB, "new_rows": BASE_VOCAB + NEW,
                            "new_ids": list(range(BASE_VOCAB, BASE_VOCAB + NEW)),
                            "tied_head": True, "init": "mean", "scale": 1.0}
    base = load_pretrained_causal_lm(resolve_source(str(model_dir), None, require_pinned=True),
                                     attn_implementation="sdpa")
    old = base.get_input_embeddings().weight
    grown = model.hf_model.get_input_embeddings().weight
    assert torch.equal(grown[:BASE_VOCAB], old)
    assert torch.equal(grown[BASE_VOCAB:], old.mean(dim=0, keepdim=True).expand(NEW, -1))


def test_forward_matches_the_protocol_and_plain_shifted_ce(model_dir):
    model = create_hf_causal_lm(BASE_VOCAB + NEW, "cpu", hf_model_id=str(model_dir)).eval()
    ids = torch.randint(0, BASE_VOCAB + NEW, (2, 9))
    labels = ids.clone()
    labels[:, :3] = -100
    out = model(input_ids=ids, labels=labels)
    assert out["logits"].shape == (2, 9, BASE_VOCAB + NEW)
    expected = F.cross_entropy(out["logits"][:, :-1].reshape(-1, BASE_VOCAB + NEW), labels[:, 1:].reshape(-1),
                               ignore_index=-100)
    assert torch.allclose(out["loss"], expected)
    out2, hidden = model.forward_with_hidden_states(ids, labels=labels)
    assert hidden.shape == (2, 9, 32)
    assert torch.equal(out2["logits"], out["logits"])
    # the last hidden state is what the head reads: head(hidden) == logits
    head = model.hf_model.get_output_embeddings()
    assert torch.allclose(head(hidden), out["logits"], atol=1e-5)


def test_generate_with_kv_cache_equals_the_full_recompute(model_dir):
    model = create_hf_causal_lm(BASE_VOCAB + NEW, "cpu", hf_model_id=str(model_dir)).eval()
    prompt = torch.randint(1, BASE_VOCAB, (1, 7))
    cached = model.generate(prompt, max_new_tokens=12, use_kv_cache=True)
    full = model.generate(prompt, max_new_tokens=12, use_kv_cache=False)
    assert torch.equal(cached, full)
    assert cached.shape[1] == 7 + 12
    stop = int(cached[0, 9])
    stopped = model.generate(prompt, max_new_tokens=12, eos_token_id=stop)
    assert int(stopped[0, -1]) == stop and stopped.shape[1] <= 10


def test_generate_masks_blocked_tokens(model_dir):
    model = create_hf_causal_lm(BASE_VOCAB + NEW, "cpu", hf_model_id=str(model_dir)).eval()
    mask = torch.full((BASE_VOCAB + NEW,), float("-inf"))
    mask[5] = 0.0
    out = model.generate(torch.randint(1, BASE_VOCAB, (1, 4)), max_new_tokens=5, vocab_mask=mask)
    assert out[0, 4:].tolist() == [5] * 5


def test_generate_masks_blocked_tokens_with_a_bool_mask(model_dir):
    """The form every producer returns (True = allowed); models.base.apply_vocab_mask."""
    model = create_hf_causal_lm(BASE_VOCAB + NEW, "cpu", hf_model_id=str(model_dir)).eval()
    mask = torch.zeros(BASE_VOCAB + NEW, dtype=torch.bool)
    mask[5] = True
    out = model.generate(torch.randint(1, BASE_VOCAB, (1, 4)), max_new_tokens=5, vocab_mask=mask)
    assert out[0, 4:].tolist() == [5] * 5


# ---------------------------------------------------------------------------
# Right padding (the trainer's greedy canvas relies on it)
# ---------------------------------------------------------------------------

# fp32 noise between two GEMM shapes of identical math. The tiny Llama measures
# 0 to ~1e-6 (logits of magnitude ~10^2); a leak from the padded tail moves them
# by orders more (the bidirectional control below).
PAD_TOLERANCE = 1e-4


def _right_pad_delta(model, ids: torch.Tensor, pad: torch.Tensor, *, bidirectional: bool = False) -> float:
    """max |logit(ids) - logit(ids + pad)[:, :len(ids)]| over the real positions.

    ``bidirectional`` passes a 4D all-True mask (every position sees every
    other): the control that shows the measure detects a leak.
    """
    length = ids.shape[1]
    padded = torch.cat([ids, pad], dim=1)
    with torch.no_grad():
        if bidirectional:
            def run(x):
                full = torch.ones(x.shape[0], 1, x.shape[1], x.shape[1], dtype=torch.bool)
                return model.hf_model(input_ids=x, attention_mask=full, use_cache=False).logits
            alone, with_pad = run(ids), run(padded)[:, :length]
        else:
            # Exactly how the canvas calls the model: the wrapper, no mask.
            alone, with_pad = model(ids)["logits"], model(padded)["logits"][:, :length]
    return float((alone - with_pad).abs().max())


def test_right_padding_is_inert_at_real_positions(model_dir):
    model = create_hf_causal_lm(BASE_VOCAB + NEW, "cpu", hf_model_id=str(model_dir)).eval()
    assert model.right_padding_inert
    gen = torch.Generator().manual_seed(11)
    ids = torch.randint(1, BASE_VOCAB, (3, 17), generator=gen)
    eos_pad = torch.zeros(3, 23, dtype=torch.long)
    noise_pad = torch.randint(0, BASE_VOCAB + NEW, (3, 23), generator=gen)
    for pad in (eos_pad, noise_pad):
        assert _right_pad_delta(model, ids, pad) < PAD_TOLERANCE
    # Same shape, two different pads: bit-identical real-position logits.
    with torch.no_grad():
        a = model(torch.cat([ids, eos_pad], dim=1))["logits"][:, :17]
        b = model(torch.cat([ids, noise_pad], dim=1))["logits"][:, :17]
    assert torch.equal(a, b)
    # The control: the same measure, with attention allowed to see the tail.
    assert _right_pad_delta(model, ids, noise_pad, bidirectional=True) > 100 * PAD_TOLERANCE


def test_right_padding_inert_is_false_for_an_unproven_architecture(model_dir):
    model = create_hf_causal_lm(BASE_VOCAB + NEW, "cpu", hf_model_id=str(model_dir))
    assert model.hf_model.config.model_type == "llama" and model.right_padding_inert
    model.hf_model.config.model_type = "mamba"
    assert not model.right_padding_inert


def test_untied_head_grows_both_tables(untied_dir):
    model = create_hf_causal_lm(BASE_VOCAB + NEW, "cpu", hf_model_id=str(untied_dir))
    assert model.resize["tied_head"] is False
    head = model.hf_model.get_output_embeddings().weight
    assert torch.equal(head[BASE_VOCAB:], head[:BASE_VOCAB].mean(dim=0, keepdim=True).expand(NEW, -1))


@pytest.mark.parametrize(
    "kwargs,error,match",
    [
        ({"vocab_size": BASE_VOCAB - 1}, ValueError, "below"),
        ({"hf_revision": "abc"}, ValueError, "no revision"),
        ({"n_prelude": 4}, TypeError, "unknown argument"),
    ],
)
def test_factory_rejects_bad_arguments(model_dir, kwargs, error, match):
    args = {"vocab_size": BASE_VOCAB + NEW, "device": "cpu", "hf_model_id": str(model_dir), **kwargs}
    with pytest.raises(error, match=match):
        create_hf_causal_lm(**args)


def test_hub_id_needs_a_pinned_commit():
    with pytest.raises(ValueError, match="40-hex commit"):
        resolve_source("HuggingFaceTB/SmolLM2-135M", "main", require_pinned=True)


def test_a_snapshot_without_weights_fails_loudly(tmp_path, model_dir):
    (tmp_path / "config.json").write_text((model_dir / "config.json").read_text())
    with pytest.raises(FileNotFoundError, match="safetensors"):
        create_hf_causal_lm(BASE_VOCAB + NEW, "cpu", hf_model_id=str(tmp_path))


def test_source_manifest_digests_the_loaded_files(model_dir):
    manifest = model_source_manifest(resolve_source(str(model_dir), None, require_pinned=True))
    assert manifest["config_sha256"] == file_sha256(model_dir / "config.json")
    assert manifest["safetensors_sha256"] == {"model.safetensors": file_sha256(model_dir / "model.safetensors")}
    assert manifest["revision"] is None and manifest["source"] == "local_directory"


# ---------------------------------------------------------------------------
# Identity gate (Spec 02 §2.4)
# ---------------------------------------------------------------------------


def _pair(model_dir):
    base = load_pretrained_causal_lm(resolve_source(str(model_dir), None, require_pinned=True),
                                     attn_implementation="sdpa")
    resized = create_hf_causal_lm(BASE_VOCAB + NEW, "cpu", hf_model_id=str(model_dir)).eval()
    return base, resized


def test_gate_passes_at_the_mean_rows_with_bit_identical_old_logits(model_dir):
    base, resized = _pair(model_dir)
    report = run_identity_gate(base, resized.hf_model, _probe(), new_ids=resized.resize["new_ids"], pad_id=0)
    chosen = report["chosen"]
    assert report["passed"] and report["chosen_scale"] == 1.0
    assert chosen["old_logits_bit_identical"] and chosen["old_logit_mismatches"] == 0
    assert chosen["new_token_mass_mean"] <= 1e-3 and chosen["new_token_mass_max"] <= 1e-2
    assert chosen["renorm_max_abs_dev"] <= 1e-9
    assert chosen["positions"] == sum(len(p) for p in _probe())


def test_gate_scales_loud_new_rows_toward_zero_and_records_the_scale(model_dir):
    base, resized = _pair(model_dir)
    table = resized.hf_model.get_input_embeddings().weight
    with torch.no_grad():
        # new rows aligned with the most common next-token row: high mass at scale 1
        table[BASE_VOCAB:] = table[:BASE_VOCAB].sum(dim=0) * 4.0
    report = run_identity_gate(base, resized.hf_model, _probe(), new_ids=resized.resize["new_ids"], pad_id=0)
    assert report["tried"][0]["mass_pass"] is False
    assert 0.0 <= report["chosen_scale"] < 1.0
    assert report["chosen"]["mass_pass"]
    rows = resized.hf_model.get_input_embeddings().weight[BASE_VOCAB:]
    assert torch.allclose(rows, table[:BASE_VOCAB].sum(dim=0) * 4.0 * report["chosen_scale"])


def test_gate_fails_loudly_when_old_logits_move(model_dir):
    base, resized = _pair(model_dir)
    with torch.no_grad():
        resized.hf_model.model.norm.weight[0] += 1e-3
    with pytest.raises(IdentityGateError, match="not bit-identical"):
        run_identity_gate(base, resized.hf_model, _probe(), new_ids=resized.resize["new_ids"], pad_id=0)


def test_gate_fails_loudly_when_an_old_row_changed(model_dir):
    base, resized = _pair(model_dir)
    with torch.no_grad():
        resized.hf_model.get_input_embeddings().weight[3, 0] += 1.0
    with pytest.raises(IdentityGateError, match="existing embedding"):
        run_identity_gate(base, resized.hf_model, _probe(), new_ids=resized.resize["new_ids"], pad_id=0)


def test_gate_fails_when_no_scale_passes(model_dir):
    base, resized = _pair(model_dir)
    with pytest.raises(IdentityGateError, match="no new-row scale passes"):
        run_identity_gate(base, resized.hf_model, _probe(), new_ids=resized.resize["new_ids"], pad_id=0,
                          scales=(1.0, 0.0), thresholds=IdentityGateThresholds(mean_mass_max=0.0, max_mass_max=0.0))


# ---------------------------------------------------------------------------
# Manifest and gate binding
# ---------------------------------------------------------------------------


def _manifest(model, tokenizer_source, scale=1.0):
    tokens = [{"role": r, "token": t, "id": BASE_VOCAB + i, "new_row": True}
              for i, (r, t) in enumerate(zip(("think_open", "think_close", "tool_open", "tool_close"),
                                             ("<think>", "</think>", "<tool_call>", "</tool_call>")))]
    record_tokens = {"tokens": tokens, "vocab_size": BASE_VOCAB + NEW, "base_vocab_size": BASE_VOCAB,
                     "eos": {"token": "<|endoftext|>", "id": 0}}
    return build_run_manifest(model_source=model.source_manifest, tokenizer_source=tokenizer_source,
                              record_tokens=record_tokens, resize={**model.resize, "scale": scale},
                              trainable_parameters=sum(p.numel() for p in model.parameters()))


def _write_report(path: Path, manifest: dict, passed=True, scale=1.0) -> Path:
    path.write_text(json.dumps({"manifest": manifest,
                                "identity_gate": {"passed": passed, "chosen_scale": scale}}))
    return path


@pytest.fixture(scope="module")
def tokenizer_source(tmp_path_factory):
    path = tmp_path_factory.mktemp("tok")
    (path / "tokenizer.json").write_text('{"fake": 1}')
    return tokenizer_source_manifest(resolve_source(str(path), None, require_pinned=False))


def test_binding_accepts_the_gated_start_point(model_dir, tmp_path, tokenizer_source):
    model = create_hf_causal_lm(BASE_VOCAB + NEW, "cpu", hf_model_id=str(model_dir))
    manifest = _manifest(model, tokenizer_source)
    report = check_gate_binding(_write_report(tmp_path / "r.json", manifest), json.loads(json.dumps(manifest)))
    assert report["identity_gate"]["passed"]


def test_binding_rejects_a_different_start_point(model_dir, untied_dir, tmp_path, tokenizer_source):
    gated = _manifest(create_hf_causal_lm(BASE_VOCAB + NEW, "cpu", hf_model_id=str(model_dir)), tokenizer_source)
    other = _manifest(create_hf_causal_lm(BASE_VOCAB + NEW, "cpu", hf_model_id=str(untied_dir)), tokenizer_source)
    path = _write_report(tmp_path / "r.json", gated)
    with pytest.raises(IdentityGateError, match="safetensors_sha256"):
        check_gate_binding(path, other)
    rescaled = json.loads(json.dumps(gated))
    rescaled["resize"]["scale"] = 0.5
    with pytest.raises(IdentityGateError, match="scale"):
        check_gate_binding(path, rescaled)
    with pytest.raises(IdentityGateError, match="did not pass"):
        check_gate_binding(_write_report(tmp_path / "f.json", gated, passed=False), gated)
    with pytest.raises(FileNotFoundError, match="smollm2_identity_gate"):
        check_gate_binding(tmp_path / "missing.json", gated)


def test_manifest_rejects_token_ids_that_are_not_the_grown_rows(model_dir, tokenizer_source):
    model = create_hf_causal_lm(BASE_VOCAB + NEW + 1, "cpu", hf_model_id=str(model_dir))
    with pytest.raises(ValueError, match="new-row ids"):
        _manifest(model, tokenizer_source)


# ---------------------------------------------------------------------------
# Trainer wiring
# ---------------------------------------------------------------------------


def test_trainer_forwards_the_model_block_and_rejects_scratch_fields():
    import yaml

    from train_olympiad import _hf_causal_lm_kwargs, _model_family_kwargs

    block = yaml.safe_load((Path(__file__).resolve().parents[2] / "configs/model/smollm2_135m.yaml").read_text())
    flat = {**block, "model": block["name"], "_declared_model_fields": sorted(block)}
    assert _model_family_kwargs("hf_causal_lm", flat) == {
        "hf_model_id": "HuggingFaceTB/SmolLM2-135M",
        "hf_revision": "93efa2f097d58c2a74874c7e644dbc9b0cee75a2",
        "new_row_scale": 1.0,
        "attn_implementation": "sdpa",
    }
    assert _hf_causal_lm_kwargs("morph_seed", flat) == {}
    with pytest.raises(ValueError, match="d_model"):
        _hf_causal_lm_kwargs("hf_causal_lm", {**flat, "_declared_model_fields": sorted(block) + ["d_model"]})
