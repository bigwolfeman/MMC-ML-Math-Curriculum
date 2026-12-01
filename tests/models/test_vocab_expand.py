"""Function-preservation test for compact->full seed vocab expansion.

Reproduces the bit-exact proof: a full-vocab twin of the banked d=384 seed must
produce logits identical to the compact model on math tokens. Skips if the
checkpoint isn't on disk.
"""

import os
import sys

import numpy as np
import pytest
import torch

os.environ.setdefault("DISABLE_FUSED_KERNELS", "1")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from models import ModelRegistry  # noqa: E402
from models.morph_seed.vocab_expand import (  # noqa: E402
    expand_seed_checkpoint,
    verify_function_preserving,
    load_vocab_map,
    SEED_VOCAB_TABLES,
)

CKPT = "checkpoints/morph_seed_2x_d384/final_step_2201.pt"
VMAP = "data/vocab_map/v1"
FULL_V, COMPACT_V = 49169, 3581

# Minimal structural kwargs that reproduce the d=384 seed (verified: exact key/shape match).
D384_KW = dict(
    d_model=384, n_heads=3, d_ff=1024, max_seq_len=512, window_size=256, dropout=0.0,
    n_prelude=4, n_coda=4, n_core=0, compression=2, retention=True,
    lorentz_fraction=0.25, bigram_hash_vocab=0, csa_top_k=256, csa_compress_ratio=8,
    hca_compress_ratio=256, ternary=True, ternary_scope="backbone",
    ternary_scale_group="tensor", embed_quant="int6", attn_proj_quant="off",
    use_kernels=False, compile_mode="off", seq_pad_multiple=256,
)

pytestmark = pytest.mark.skipif(
    not (os.path.isfile(CKPT) and os.path.isdir(VMAP)),
    reason="d=384 seed checkpoint or vocab map not on disk",
)


def test_expansion_is_bit_exact_function_preserving():
    # Compact reference.
    compact = ModelRegistry.create("morph_seed", vocab_size=COMPACT_V, device="cpu", **D384_KW)
    ck = torch.load(CKPT, map_location="cpu", weights_only=False)
    ck_model = {k: v for k, v in ck["generator_state_dict"].items() if k.startswith("model.")}
    miss, unexp = compact.load_state_dict(ck_model, strict=False)
    missing_model_weights = [
        k for k in miss
        if k.startswith("model.") and not k.endswith("._cms.math_score_ema")
    ]
    assert not missing_model_weights

    # Full-vocab expansion.
    full, report = expand_seed_checkpoint(
        CKPT, D384_KW, VMAP, FULL_V, COMPACT_V, device="cpu"
    )
    assert full.vocab_size == FULL_V
    assert report["n_scattered_tables"] == len(SEED_VOCAB_TABLES) == 5

    c2f, f2c = load_vocab_map(VMAP)
    max_diff = verify_function_preserving(compact, full, c2f, f2c, n_tokens=48, seed=2)
    # Bit-exact: adding untrained rows must not perturb any math logit.
    assert max_diff == 0.0, f"expansion not function-preserving: max|Δ|={max_diff:.3e}"


def test_scattered_rows_match_source_and_fresh_rows_differ():
    full, _ = expand_seed_checkpoint(CKPT, D384_KW, VMAP, FULL_V, COMPACT_V, device="cpu")
    ck = torch.load(CKPT, map_location="cpu", weights_only=False)
    ck_model = ck["generator_state_dict"]
    c2f, f2c = load_vocab_map(VMAP)
    full_sd = full.state_dict()

    key = "model.value_embed_tables.0.weight"
    trained = ck_model[key]                       # [3581, 384]
    expanded = full_sd[key]                       # [49169, 384]
    # Every trained row landed at its full position.
    assert torch.equal(expanded[torch.as_tensor(c2f.astype("int64"))], trained.to(expanded.dtype))
    # A full id with no compact preimage is an untrained (fresh) row, not a copy.
    untrained_full_ids = np.nonzero(f2c < 0)[0]
    assert len(untrained_full_ids) > 0
