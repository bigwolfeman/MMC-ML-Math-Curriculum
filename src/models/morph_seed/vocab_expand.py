"""Function-preserving compact->full vocabulary expansion for MORPH seeds.

A seed is trained with a *compact* vocabulary (only the ~3.5k tokens the math
curriculum uses) to keep the embedding tables small. To continue-pretrain on
general text (which spans the full StarCoder2 vocab) we must expand the model to
the full vocabulary WITHOUT disturbing anything it learned.

The seed's token representation is spread across FIVE token-indexed tables (MORPH
uses a hybrid Euclidean+Lorentz embed plus per-HC-stream value embeds), and the
LM head is weight-tied to ``euc_embed`` — so expanding these five tables expands
both the input embedding and the output logits.

`expand_seed_checkpoint` builds a full-vocab twin, copies the backbone verbatim,
and scatters each of the five tables' trained rows into their full-vocab
positions (via ``compact_to_full``), leaving the untrained rows at the fresh
full-vocab init. This is provably function-preserving: on any input composed of
math tokens, the full-vocab model produces logits bit-identical to the compact
model (verified — see ``verify_function_preserving`` and the module test).
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Tuple

import numpy as np
import torch

# The five token-indexed tables that define a seed token's identity. euc_embed
# is also the (weight-tied) LM head, so scattering it expands input AND output.
SEED_VOCAB_TABLES: List[str] = [
    "model.embed.hybrid.euc_embed.parametrizations.weight.original",
    "model.embed.hybrid.lor_embed.space_embed.weight",
    "model.value_embed_tables.0.weight",
    "model.value_embed_tables.1.weight",
    "model.value_embed_tables.2.weight",
]


def load_vocab_map(vocab_map_dir: str) -> Tuple[np.ndarray, np.ndarray]:
    """Return (compact_to_full [n_compact], full_to_compact [n_full], -1 where absent)."""
    c2f = np.load(os.path.join(vocab_map_dir, "compact_to_full.i32.npy"))
    f2c = np.load(os.path.join(vocab_map_dir, "full_to_compact.i32.npy"))
    return c2f, f2c


def scatter_vocab_tables(
    ck_model: Dict[str, torch.Tensor],
    full_fresh_sd: Dict[str, torch.Tensor],
    compact_to_full: np.ndarray,
) -> Dict[str, torch.Tensor]:
    """Build a full-vocab state dict: backbone verbatim, vocab tables scattered.

    Args:
        ck_model: the trained seed's ``model.*`` tensors (compact vocab).
        full_fresh_sd: a freshly-built full-vocab model's ``state_dict()`` (source
            of fresh rows for untrained tokens and of all non-model tensors).
        compact_to_full: [n_compact] mapping compact row -> full row.

    Returns:
        A state dict aligned to the full-vocab model.
    """
    c2f = torch.as_tensor(compact_to_full.astype(np.int64))
    vocab_set = set(SEED_VOCAB_TABLES)
    out: Dict[str, torch.Tensor] = {}
    for k, fresh in full_fresh_sd.items():
        if not k.startswith("model."):
            out[k] = fresh  # non-model params (unused by morph_seed backbone)
            continue
        if k in vocab_set:
            if k not in ck_model:
                raise KeyError(f"checkpoint missing expected vocab table: {k}")
            scattered = fresh.clone()                         # fresh full-vocab rows
            scattered[c2f] = ck_model[k].to(fresh.dtype)      # overwrite trained rows
            out[k] = scattered
        else:
            if k not in ck_model:
                # A buffer present in the current model but absent from an older checkpoint
                # (e.g. math_score_ema, added for pruning protection). Keep the fresh init —
                # these are non-forward saliency buffers. A genuinely missing WEIGHT would
                # break the bit-exact function-preservation test, which is the real guard.
                out[k] = fresh
            else:
                out[k] = ck_model[k].to(fresh.dtype)          # backbone verbatim
    return out


def expand_seed_checkpoint(
    ckpt_path: str,
    build_kwargs: Dict[str, Any],
    vocab_map_dir: str,
    full_vocab_size: int,
    compact_vocab_size: int,
    state_dict_key: str = "generator_state_dict",
    device: str = "cpu",
) -> Tuple[torch.nn.Module, Dict[str, Any]]:
    """Load a compact seed checkpoint and return a function-preserving full-vocab model.

    Args:
        ckpt_path: path to the seed checkpoint (torch.save dict).
        build_kwargs: structural kwargs for ``ModelRegistry.create("morph_seed", ...)``
            (the same config the seed was trained with; excludes vocab_size/device).
        vocab_map_dir: dir with compact_to_full/full_to_compact .npy maps.
        full_vocab_size / compact_vocab_size: target and source vocab sizes.
        state_dict_key: key holding the model state dict in the checkpoint.
        device: device to build on (cpu keeps this off the training GPU).

    Returns:
        (full_vocab_model, report) where report has load-mismatch counts.
    """
    from models import ModelRegistry  # local import to avoid import cycle at module load

    ck = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    sd = ck[state_dict_key] if state_dict_key in ck else ck
    ck_model = {k: v for k, v in sd.items() if k.startswith("model.")}
    if not ck_model:
        raise ValueError(f"no 'model.*' tensors under {state_dict_key!r} in {ckpt_path}")

    c2f, _ = load_vocab_map(vocab_map_dir)
    if c2f.shape[0] != compact_vocab_size:
        raise ValueError(
            f"compact_to_full has {c2f.shape[0]} rows but compact_vocab_size={compact_vocab_size}"
        )

    full = ModelRegistry.create(
        "morph_seed", vocab_size=full_vocab_size, device=device, **build_kwargs
    )
    new_sd = scatter_vocab_tables(ck_model, full.state_dict(), c2f)
    missing, unexpected = full.load_state_dict(new_sd, strict=False)
    missing_model = [k for k in missing if k.startswith("model.")]
    if missing_model:
        raise RuntimeError(f"full-vocab load missing backbone tensors: {missing_model[:8]}")

    report = {
        "n_ck_model_tensors": len(ck_model),
        "n_scattered_tables": len(SEED_VOCAB_TABLES),
        "full_vocab_size": full_vocab_size,
        "compact_vocab_size": compact_vocab_size,
        "unexpected_keys": len(unexpected),
    }
    return full, report


@torch.no_grad()
def verify_function_preserving(
    compact_model: torch.nn.Module,
    full_model: torch.nn.Module,
    compact_to_full: np.ndarray,
    full_to_compact: np.ndarray,
    n_tokens: int = 40,
    seed: int = 1,
) -> float:
    """Return max |logit_full[:, c2f] - logit_compact|. Should be ~0 (bit-exact).

    Feeds the same math tokens (as full ids to full_model, compact ids to
    compact_model) and compares logits at the shared math columns.
    """
    compact_model.eval()
    full_model.eval()
    c2f_t = torch.as_tensor(compact_to_full.astype(np.int64))
    valid_full = np.nonzero(full_to_compact >= 0)[0]
    rng = np.random.default_rng(seed)
    full_ids = torch.tensor(rng.choice(valid_full, size=n_tokens).tolist(), dtype=torch.long)[None, :]
    compact_ids = torch.tensor(
        [int(full_to_compact[int(x)]) for x in full_ids[0]], dtype=torch.long
    )[None, :]

    dev = next(full_model.parameters()).device
    lc = compact_model(input_ids=compact_ids.to(next(compact_model.parameters()).device))["logits"][0]
    lf = full_model(input_ids=full_ids.to(dev))["logits"][0]
    lf_math = lf[:, c2f_t.to(dev)].to(lc.device)
    return (lf_math - lc).abs().max().item()
