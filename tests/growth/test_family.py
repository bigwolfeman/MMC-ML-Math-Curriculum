from __future__ import annotations

from types import SimpleNamespace

import pytest

from growth.family import validate_growth


def _config(**updates):
    values = dict(
        d_model=512,
        d_ff=1408,
        n_heads=4,
        n_kv_heads=4,
        retention_heads=4,
        channel_dims=(256, 160, 96),
        vocab_size=49169,
        n_prelude=4,
        n_core=0,
        n_coda=4,
        compression=2,
        csa_compress_ratio=8,
        hca_compress_ratio=256,
        top_k=256,
        window_size=256,
        context_len=8192,
        retention_chunk=256,
        hc_streams=4,
        hc_tau=1.0,
        hc_cayley_iters=3,
        hc_cayley_alpha=0.1,
        lorentz_fraction=0.25,
        n_ve=0,
    )
    values.update(updates)
    return SimpleNamespace(**values)


def test_seed_to_base_contract_produces_executable_spec():
    seed = _config()
    base = _config(
        d_model=1024,
        d_ff=2816,
        n_heads=8,
        retention_heads=8,
        channel_dims=(512, 320, 192),
        n_core=6,
    )
    spec = validate_growth(seed, base, "base")
    assert (spec.k, spec.k_heads, spec.k_kv, spec.k_ret) == (2, 2, 1, 2)
    assert (spec.d_head, spec.d_head_ret) == (64, 128)


def test_contract_rejects_non_nested_mlp_width():
    seed = _config()
    bad_base = _config(
        d_model=1024,
        d_ff=2752,
        n_heads=8,
        retention_heads=8,
        channel_dims=(512, 320, 192),
        n_core=6,
    )
    with pytest.raises(ValueError, match="d_ff=.*expected exact x2"):
        validate_growth(seed, bad_base, "base")


def test_contract_rejects_attention_geometry_drift():
    seed = _config()
    bad_base = _config(
        d_model=1024,
        d_ff=2816,
        n_heads=8,
        retention_heads=8,
        channel_dims=(512, 320, 192),
        n_core=6,
        window_size=512,
    )
    with pytest.raises(ValueError, match="window_size must remain identical"):
        validate_growth(seed, bad_base, "base")
