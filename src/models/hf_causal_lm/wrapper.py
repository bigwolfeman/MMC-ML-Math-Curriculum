"""A pretrained HF causal LM behind the OlympiadModel protocol (Spec 02 §7.1).

``hf_causal_lm`` loads a pretrained ``transformers.AutoModelForCausalLM`` from
the local HF cache (``local_files_only=True``; nothing is downloaded), grows
its vocabulary rows for the record tokens the tokenizer added (Spec 02 C-14,
new rows = ``new_row_scale`` x the mean of the existing rows, see
``olympiad_data.vocab.embedding_resize``), and trains every parameter: no
frozen layer, no adapter.

Precision: the published SmolLM2 weights are bf16. They are loaded as fp32
master weights (the upcast is exact) because the trainer's contract is
``trainer.gradient_dtype: fp32`` and a parameter's gradient has the
parameter's dtype. Compute runs in bf16 under the trainer's autocast
(``trainer.precision: bf16``) on CUDA; on CPU it runs in fp32.

The wrapper holds no training logic. It exists because the trainer and the RL
adapter build models by registry name.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..base import apply_vocab_mask
from ..registry import ModelRegistry
from .source_manifest import ResolvedSource, model_source_manifest, resolve_source

__all__ = [
    "PADDING_INERT_MODEL_TYPES",
    "HFCausalLMConfig",
    "HFCausalLMWrapper",
    "create_hf_causal_lm",
    "load_pretrained_causal_lm",
]

# Factory kwargs the trainer passes to every family. They describe a model
# built from scratch; a pretrained model takes its shape from config.json, so
# they are not used. A Hydra model block may not DECLARE them (see
# train_olympiad._hf_causal_lm_kwargs), so an ignored value is never a
# configured one.
GENERIC_TRAINER_KWARGS = frozenset({
    "d_model", "n_heads", "n_layers", "d_ff", "max_seq_len", "window_size", "n_persistent",
    "use_block_sparse", "block_size", "causal", "dropout", "attention_dropout", "tie_weights",
    "gradient_checkpointing",
})

# HF ``model_type`` values for which right padding is proven inert at the real
# positions: causal self-attention, a per-token norm, positions counted from
# the left, and nothing else that mixes positions. Each entry needs its
# padding-causality test (tests/models/test_hf_causal_lm.py on a tiny model of
# the type, tests/models/test_hf_padding_real.py on the real SmolLM2-135M).
# A type outside this set reports False and the trainer generates on the
# per-length KV path, which is slower but needs no padding claim.
PADDING_INERT_MODEL_TYPES = frozenset({"llama"})


@dataclass(frozen=True)
class HFCausalLMConfig:
    """What was loaded, and the vocabulary it was grown to."""

    hf_model_id: str
    hf_revision: Optional[str]
    base_vocab_size: int
    vocab_size: int
    hidden_size: int
    max_seq_len: int
    new_row_scale: float
    attn_implementation: str
    tie_word_embeddings: bool

    def as_dict(self) -> dict:
        return asdict(self)


def load_pretrained_causal_lm(
    source: ResolvedSource,
    *,
    attn_implementation: str,
    dtype: torch.dtype = torch.float32,
) -> Any:
    """``AutoModelForCausalLM`` from a resolved local directory, in ``dtype``, eval mode."""
    from transformers import AutoModelForCausalLM

    model = AutoModelForCausalLM.from_pretrained(
        str(source.directory),
        dtype=dtype,
        attn_implementation=attn_implementation,
        local_files_only=True,
    )
    return model.eval()


class HFCausalLMWrapper(nn.Module):
    """OlympiadModel protocol over a (resized) HF causal LM.

    ``forward`` returns ``{"logits": [B, T, V]}`` plus ``"loss"`` (plain
    shifted cross-entropy, ignore_index -100) when labels are given, the
    same contract as the other registry models; answer weighting is the
    trainer's job. ``right_padding_inert`` says whether trailing pad can
    change the logits at real positions (see the property).
    """

    def __init__(
        self,
        model: Any,
        config: HFCausalLMConfig,
        *,
        source_manifest: dict,
        resize: Dict[str, Any],
    ) -> None:
        super().__init__()
        # Not named `model`: the trainer's debug generation treats a `.model`
        # whose forward takes use_cache as blueberry's inner model, which
        # returns a (logits, kv) tuple; an HF model returns a ModelOutput.
        self.hf_model = model
        self._config = config
        #: §2.4 step 1: id, revision, config and safetensors digests.
        self.source_manifest = source_manifest
        #: the embedding resize facts (new row ids, tied head, init, scale).
        self.resize = resize

    @property
    def config(self) -> HFCausalLMConfig:
        return self._config

    @property
    def hidden_size(self) -> int:
        return self._config.hidden_size

    @property
    def vocab_size(self) -> int:
        return self._config.vocab_size

    @property
    def right_padding_inert(self) -> bool:
        """True when trailing pad tokens cannot change the logits at the real
        positions, so a batch of prompts of different lengths can share one
        right-padded tensor with no attention mask (the trainer's greedy
        canvas, ``train_olympiad._canvas_greedy_generate``).

        It holds for the architectures in ``PADDING_INERT_MODEL_TYPES``:
        position t attends to positions <= t only, the norms are per token and
        rotary positions count from the left, so a pad after the last real
        token is never read by a real position. Proven in fp32 by
        ``test_hf_causal_lm.py::test_right_padding_is_inert_at_real_positions``
        (tiny Llama, and the same measure fails under a bidirectional mask)
        and ``test_hf_padding_real.py`` (SmolLM2-135M).
        """
        return str(getattr(self.hf_model.config, "model_type", "")) in PADDING_INERT_MODEL_TYPES

    def forward(
        self,
        input_ids: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None,
        labels: Optional[torch.Tensor] = None,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        out = self.hf_model(input_ids=input_ids, attention_mask=attention_mask, use_cache=False)
        result: Dict[str, Any] = {"logits": out.logits}
        if labels is not None:
            result["loss"] = _shifted_ce(out.logits, labels, self.vocab_size)
        return result

    def forward_with_hidden_states(
        self,
        input_ids: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None,
        labels: Optional[torch.Tensor] = None,
    ) -> Tuple[Dict[str, Any], torch.Tensor]:
        """Logits and the last hidden state (after the final norm, before the head)."""
        out = self.hf_model(
            input_ids=input_ids, attention_mask=attention_mask, use_cache=False, output_hidden_states=True
        )
        result: Dict[str, Any] = {"logits": out.logits}
        if labels is not None:
            result["loss"] = _shifted_ce(out.logits, labels, self.vocab_size)
        return result, out.hidden_states[-1]

    @torch.no_grad()
    def generate(
        self,
        prompt_ids: torch.Tensor,
        max_new_tokens: int = 256,
        temperature: float = 0.0,
        vocab_mask: Optional[torch.Tensor] = None,
        eos_token_id: Optional[int] = None,
        use_kv_cache: bool = True,
    ) -> torch.Tensor:
        """Autoregressive decoding with the HF KV cache.

        ``temperature`` 0 is greedy. ``vocab_mask`` restricts the logits
        (``models.base.apply_vocab_mask``: bool True = allowed, or float 0 / -inf). Stops when every row has emitted
        ``eos_token_id``, at ``max_new_tokens``, or at the context limit.
        ``use_kv_cache=False`` reprocesses the whole sequence every step (the
        reference path the cached one is tested against).
        """
        generated = prompt_ids
        limit = min(int(max_new_tokens), self._config.max_seq_len - int(prompt_ids.shape[1]))
        past = None
        step_input = prompt_ids
        finished = torch.zeros(prompt_ids.shape[0], dtype=torch.bool, device=prompt_ids.device)
        for _ in range(max(0, limit)):
            if use_kv_cache:
                out = self.hf_model(input_ids=step_input, past_key_values=past, use_cache=True)
                past = out.past_key_values
            else:
                out = self.hf_model(input_ids=generated, use_cache=False)
            logits = out.logits[:, -1, :].float()
            logits = apply_vocab_mask(logits, vocab_mask)
            if temperature == 0.0:
                next_token = logits.argmax(dim=-1, keepdim=True)
            else:
                next_token = torch.multinomial(F.softmax(logits / temperature, dim=-1), num_samples=1)
            if eos_token_id is not None:
                next_token = torch.where(finished.unsqueeze(1), torch.full_like(next_token, eos_token_id), next_token)
                finished = finished | (next_token.squeeze(1) == eos_token_id)
            generated = torch.cat([generated, next_token], dim=1)
            step_input = next_token
            if eos_token_id is not None and bool(finished.all()):
                break
        return generated

    def __repr__(self) -> str:
        c = self._config
        return (
            f"HFCausalLMWrapper({c.hf_model_id}@{c.hf_revision}, hidden={c.hidden_size}, "
            f"vocab={c.base_vocab_size}->{c.vocab_size}, new_row_scale={c.new_row_scale})"
        )


def _shifted_ce(logits: torch.Tensor, labels: torch.Tensor, vocab_size: int) -> torch.Tensor:
    return F.cross_entropy(
        logits[:, :-1, :].reshape(-1, vocab_size).float(),
        labels[:, 1:].reshape(-1),
        ignore_index=-100,
    )


@ModelRegistry.register("hf_causal_lm")
def create_hf_causal_lm(
    vocab_size: int,
    device: str = "cuda",
    *,
    hf_model_id: str,
    hf_revision: Optional[str] = None,
    new_row_scale: float = 1.0,
    attn_implementation: str = "sdpa",
    **generic: Any,
) -> HFCausalLMWrapper:
    """Load ``hf_model_id`` at ``hf_revision`` from the local cache and grow it to ``vocab_size`` rows.

    ``vocab_size`` is the tokenizer's size after the record tokens were
    added; it may not be below the pretrained vocabulary. Every parameter
    trains (``requires_grad`` stays True). Keyword arguments outside the
    generic trainer set raise, so a misspelled model key fails here instead of
    being ignored.
    """
    unknown = sorted(set(generic) - GENERIC_TRAINER_KWARGS)
    if unknown:
        raise TypeError(f"hf_causal_lm got unknown argument(s) {unknown}")
    source = resolve_source(hf_model_id, hf_revision, require_pinned=True)
    manifest = model_source_manifest(source)
    model = load_pretrained_causal_lm(source, attn_implementation=attn_implementation)
    hf_config = model.config
    base_vocab = int(model.get_input_embeddings().weight.shape[0])
    if int(vocab_size) < base_vocab:
        raise ValueError(
            f"vocab_size {vocab_size} is below {hf_model_id}'s {base_vocab} rows; "
            "the tokenizer must be the model's own tokenizer plus added tokens"
        )
    from olympiad_data.vocab.embedding_resize import resize_token_embeddings_mean

    resize = resize_token_embeddings_mean(model, int(vocab_size), scale=float(new_row_scale))
    frozen = [name for name, p in model.named_parameters() if not p.requires_grad]
    if frozen:
        raise RuntimeError(f"hf_causal_lm trains every parameter; frozen after load: {frozen[:5]}")
    config = HFCausalLMConfig(
        hf_model_id=hf_model_id,
        hf_revision=source.revision,
        base_vocab_size=base_vocab,
        vocab_size=int(vocab_size),
        hidden_size=int(hf_config.hidden_size),
        max_seq_len=int(hf_config.max_position_embeddings),
        new_row_scale=float(new_row_scale),
        attn_implementation=attn_implementation,
        tie_word_embeddings=bool(resize["tied_head"]),
    )
    wrapper = HFCausalLMWrapper(model, config, source_manifest=manifest, resize=resize)
    return wrapper.to(device).train()
