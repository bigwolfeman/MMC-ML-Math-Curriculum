"""A vocabulary mask restricts every greedy generator (models.base.apply_vocab_mask).

Every producer returns a bool mask (True = allowed; ``get_vocab_mask`` of the
masked, compact and shard tokenizers). Until 2026-09-30 all five generators
ADDED the mask to float logits, which adds 1.0 to the allowed ids and blocks
nothing (found by Spec 03 S3-TR). Here a bool mask goes through the helper and
through each of the trainer's three generation paths on a tiny Llama, with an
allowed set the unmasked model does not choose, so a mask that blocks nothing
fails.
"""
from __future__ import annotations

import pytest
import torch
from torch import nn

from models.base import apply_vocab_mask
from models.hf_causal_lm.wrapper import create_hf_causal_lm
from train_olympiad import _canvas_greedy_generate, _per_length_greedy_generate, _simple_generate

VOCAB = 100
EOS = 0
ALLOWED = (7, 11)


@pytest.fixture(scope="module")
def tiny(tmp_path_factory):
    from transformers import LlamaConfig, LlamaForCausalLM

    torch.manual_seed(0)
    config = LlamaConfig(vocab_size=VOCAB, hidden_size=32, intermediate_size=64, num_hidden_layers=2,
                         num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=64,
                         tie_word_embeddings=True, bos_token_id=EOS, eos_token_id=EOS)
    model = LlamaForCausalLM(config)
    with torch.no_grad():
        model.get_input_embeddings().weight.mul_(20.0)
    path = tmp_path_factory.mktemp("tiny_llama_mask")
    model.save_pretrained(path, safe_serialization=True)
    return create_hf_causal_lm(VOCAB, "cpu", hf_model_id=str(path)).eval()


class _ForwardOnly(nn.Module):
    """The model without ``generate``: `_simple_generate` takes its fallback loop."""

    def __init__(self, inner):
        super().__init__()
        self.inner = inner

    def forward(self, ids):
        return self.inner(ids)


def _bool_mask() -> torch.Tensor:
    mask = torch.zeros(VOCAB, dtype=torch.bool)
    mask[list(ALLOWED)] = True
    return mask


def _prompts():
    gen = torch.Generator().manual_seed(5)
    return [torch.randint(1, VOCAB, (n,), generator=gen) for n in (4, 9, 6)]


def test_the_helper_blocks_a_higher_logit_with_a_bool_mask():
    logits = torch.tensor([[0.0, 5.0, 1.0]])
    mask = torch.tensor([True, False, True])
    out = apply_vocab_mask(logits, mask)
    assert out[0, 1] == float("-inf") and int(out.argmax()) == 2
    assert torch.equal(apply_vocab_mask(logits, torch.tensor([0.0, float("-inf"), 0.0])), out)
    assert apply_vocab_mask(logits, None) is logits
    with pytest.raises(TypeError, match="bool"):
        apply_vocab_mask(logits, torch.tensor([1, 0, 1]))


def _only_allowed(rows) -> bool:
    return all(t in ALLOWED for tokens in rows for t in tokens)


def test_the_unmasked_model_chooses_outside_the_allowed_set(tiny):
    """The control: without this, the masked tests below could pass by chance."""
    with torch.no_grad():
        rows, _ = _canvas_greedy_generate(tiny, _prompts(), 8, None, EOS)
    assert not _only_allowed(rows)


@pytest.mark.parametrize("path", ["canvas", "per_length", "fallback"])
def test_every_generator_keeps_to_a_bool_mask(tiny, path):
    mask = _bool_mask()
    with torch.no_grad():
        if path == "canvas":
            rows, _ = _canvas_greedy_generate(tiny, _prompts(), 8, mask, EOS)
        elif path == "per_length":
            rows, _ = _per_length_greedy_generate(tiny, _prompts(), 8, mask, EOS)
        else:
            rows = []
            for prompt in _prompts():
                out = _simple_generate(_ForwardOnly(tiny), prompt.unsqueeze(0), 8, mask, EOS)
                rows.append(out[0, prompt.shape[0]:].tolist())
    assert rows and all(len(tokens) == 8 for tokens in rows)
    assert _only_allowed(rows), rows


def test_blueberry_generate_keeps_to_a_bool_mask():
    from models.blueberry.blueberry_wrapper import create_blueberry

    torch.manual_seed(0)
    model = create_blueberry(VOCAB, d_model=32, n_heads=4, n_layers=2, device="cpu").eval()
    with torch.no_grad():
        # A fresh model's logits spread ~0.13, so a +1.0 bias alone would move the
        # argmax into the allowed set and the old additive bug would pass; the
        # final norm scale (tied head) spreads them to ~13.
        model.model.norm.scale.mul_(100.0)
    prompt = torch.randint(1, VOCAB, (2, 6))
    with torch.no_grad():
        free = model.generate(prompt, max_new_tokens=4, temperature=0.0)[:, 6:]
        masked = model.generate(prompt, max_new_tokens=4, temperature=0.0, vocab_mask=_bool_mask())[:, 6:]
    assert not _only_allowed(free.tolist())
    assert _only_allowed(masked.tolist()), masked.tolist()
