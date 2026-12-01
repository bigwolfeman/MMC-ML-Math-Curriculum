"""Grow a pretrained HF causal LM's vocabulary rows for added tokens (Spec 02 C-14).

The SmolLM2 record format adds its tokens to the tokenizer
(``core.record_format.add_record_tokens``); a pretrained model then needs one
new embedding row per added token. New rows start as the mean of the existing
rows: the code base's convention (``compact_extend.expand_vocab_tensor``,
``init="mean"``) and Spec 02 §2.4 step 3. With a tied head (SmolLM2:
``tie_word_embeddings: true``) the same rows are the output rows.

Existing rows are left bit-identical. The identity gate of Spec 02 §2.4
(probe mass on the new tokens, logit identity of the old ones) is a separate
check on a real checkpoint (``models.hf_causal_lm.identity_gate``); when the
mean rows put too much probability on the new tokens, the gate scales them
toward zero and the chosen ``scale`` is passed back in here.
"""
from __future__ import annotations

from typing import Any, Dict

import torch

from olympiad_data.vocab.compact_extend import expand_vocab_tensor

__all__ = ["resize_token_embeddings_mean"]


def _mean_rows(weight: torch.Tensor, old_rows: int, scale: float) -> torch.Tensor:
    new_rows = int(weight.shape[0])
    grown = expand_vocab_tensor(weight[:old_rows].detach(), new_rows, init="mean", seed=0)
    rows = grown[old_rows:]
    if scale != 1.0:
        rows = (rows.float() * scale).to(rows.dtype)
    return rows.to(device=weight.device, dtype=weight.dtype)


def resize_token_embeddings_mean(model: Any, new_vocab_size: int, scale: float = 1.0) -> Dict[str, Any]:
    """Resize ``model`` to ``new_vocab_size`` rows, new rows = ``scale`` x the mean of the old rows.

    Works on any ``transformers.PreTrainedModel``. ``scale`` is 1.0 unless the
    Spec 02 §2.4 identity gate chose a smaller one. Returns the facts for the
    run manifest: old and new sizes, the new row ids, whether the head is
    tied, the init method and the scale.
    """
    scale = float(scale)
    if not 0.0 <= scale <= 1.0:
        raise ValueError(f"new-row scale must be in [0, 1], got {scale}")
    embedding = model.get_input_embeddings()
    old_rows = int(embedding.weight.shape[0])
    new_vocab_size = int(new_vocab_size)
    if new_vocab_size < old_rows:
        raise ValueError(f"new_vocab_size {new_vocab_size} is below the model's {old_rows} rows")
    if new_vocab_size == old_rows:
        head = model.get_output_embeddings()
        tied = head is not None and head.weight.data_ptr() == embedding.weight.data_ptr()
        return {"old_rows": old_rows, "new_rows": old_rows, "new_ids": [], "tied_head": tied, "init": "mean", "scale": scale}

    model.resize_token_embeddings(new_vocab_size, mean_resizing=False)
    embedding = model.get_input_embeddings()
    head = model.get_output_embeddings()
    tied = head is not None and head.weight.data_ptr() == embedding.weight.data_ptr()
    with torch.no_grad():
        embedding.weight[old_rows:] = _mean_rows(embedding.weight, old_rows, scale)
        if head is not None and not tied:
            head.weight[old_rows:] = _mean_rows(head.weight, old_rows, scale)
            if getattr(head, "bias", None) is not None:
                head.bias[old_rows:] = _mean_rows(head.bias, old_rows, scale)
    return {
        "old_rows": old_rows,
        "new_rows": new_vocab_size,
        "new_ids": list(range(old_rows, new_vocab_size)),
        "tied_head": tied,
        "init": "mean",
        "scale": scale,
    }
