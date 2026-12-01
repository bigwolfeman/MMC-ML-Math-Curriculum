"""Phase-0 gates for the MORPH seed-growth plan (.agents/notes/archived/ai-notes/07-01-2026/MORPH-Seed-Growth).

These tests pin two load-bearing decisions before any clone/transplant code exists:

1. ZERO-SAFETY — silent-inserted core blocks want (near-)zero weight matrices.
   The ternary STE computes gamma = mean(|W|); we must prove W=0 and W=eps-noise
   produce finite forward/backward (the code clamps gamma at 1e-8 — verify).

2. CLONE COMMUTATION — the transplant uses the symmetric clone convention
   (hidden vectors: duplicate channels x k, scale 1/sqrt(k); linear weights:
   duplicate out-rows and in-cols x k, scale 1/k; embedding tables: duplicate
   cols x k, scale 1/sqrt(k)). The quantizers must commute with this clone:
   quantize(clone(W)) must equal clone(quantize(W)), so that the QUANTIZED
   forward of the grown model reproduces the seed's quantized forward.

   Expected outcomes (encoded as asserts):
   - ternary per-tensor absmean: commutes EXACTLY (scale-equivariant).
   - ternary per-group(64): does NOT commute when seed and target both use 64
     (row duplication regroups rows). The correct pairing is seed group = 64/k.
   - int6 per-row absmax (embeddings): commutes under column cloning.
"""
from __future__ import annotations

import pytest
import torch

from morph.model.ternary_qat import _apply_grouped_ste, _encode_scale_fp16
from morph.model.embed_quant import IntNRowSTE

torch.manual_seed(0)


# ---------------------------------------------------------------- clone helpers
# Mini reference implementations of the symmetric clone convention. The real
# src/growth/clone_rules.py must match these semantics (these tests are the spec).

def clone_hidden(x: torch.Tensor, k: int) -> torch.Tensor:
    """[.., d] -> [.., k*d]: each channel duplicated k times (blocked), scaled 1/sqrt(k)."""
    return x.repeat_interleave(k, dim=-1) / (k ** 0.5)


def clone_linear(w: torch.Tensor, k_out: int, k_in: int) -> torch.Tensor:
    """[out, in] -> [k_out*out, k_in*in], entries scaled 1/(sqrt(k_out)*sqrt(k_in)) such
    that y_t = W_t x_t reproduces y_t == clone_hidden(y_s) for x_t == clone_hidden(x_s).

    Derivation: sum over k_in duplicated inputs contributes k_in * (w * s) * (x/sqrt(k_in))
    per output copy; requiring y/sqrt(k_out) per copy gives s = 1/(sqrt(k_in)*k_in^0) ...
    solved: s = 1 / (sqrt(k_in) * sqrt(k_out)) * (1/sqrt(k_in)) * ... -- verified
    numerically below rather than trusted: the test asserts the forward identity.
    """
    w2 = w.repeat_interleave(k_out, dim=0).repeat_interleave(k_in, dim=1)
    return w2 * (k_out ** 0.5) / (k_in ** 0.5) / k_out  # = 1/(sqrt(k_out)*sqrt(k_in))


def clone_embed_cols(e: torch.Tensor, k: int) -> torch.Tensor:
    """[V, d] -> [V, k*d]: columns duplicated, scaled 1/sqrt(k) (rows are hidden vectors)."""
    return e.repeat_interleave(k, dim=-1) / (k ** 0.5)


def ternary_per_tensor(w: torch.Tensor) -> torch.Tensor:
    return _apply_grouped_ste(w, group_size=0, threshold=0.5,
                              encode_scale=_encode_scale_fp16)


def ternary_group(w: torch.Tensor, gs: int) -> torch.Tensor:
    return _apply_grouped_ste(w, group_size=gs, threshold=0.5,
                              encode_scale=_encode_scale_fp16)


# ------------------------------------------------------------------ zero safety

def test_clone_linear_forward_identity_fp32():
    """The clone convention itself (before quantization) preserves the function."""
    torch.manual_seed(1)
    w = torch.randn(16, 24, dtype=torch.float64)
    x = torch.randn(5, 24, dtype=torch.float64)
    for k in (2, 8):
        y_s = x @ w.T
        w_t = clone_linear(w, k, k)
        y_t = clone_hidden(x, k) @ w_t.T
        assert torch.allclose(y_t, clone_hidden(y_s, k), atol=1e-12), f"k={k}"


def test_ternary_zero_tensor_is_finite_and_zero():
    w = torch.zeros(32, 64, requires_grad=True)
    out = ternary_per_tensor(w)
    assert torch.isfinite(out).all()
    assert (out == 0).all(), "zero weights must quantize to exactly zero"
    out.sum().backward()
    assert torch.isfinite(w.grad).all()


@pytest.mark.parametrize("eps", [1e-8, 1e-5, 1e-3])
def test_ternary_eps_noise_is_finite(eps):
    torch.manual_seed(2)
    w = (torch.randn(32, 64) * eps).requires_grad_(True)
    out = ternary_per_tensor(w)
    assert torch.isfinite(out).all()
    # magnitude stays at noise scale: gamma = mean|w| ~ eps * sqrt(2/pi)
    assert out.abs().max() <= 4 * eps
    out.sum().backward()
    assert torch.isfinite(w.grad).all()


def test_int6_zero_and_eps_finite():
    ste = IntNRowSTE(bits=6)
    z = torch.zeros(10, 16, requires_grad=True)
    out = ste(z)
    assert torch.isfinite(out).all() and (out == 0).all()
    out.sum().backward()
    assert torch.isfinite(z.grad).all()
    e = (torch.randn(10, 16) * 1e-6).requires_grad_(True)
    out = ste(e)
    assert torch.isfinite(out).all()


# -------------------------------------------------------------- commutation

@pytest.mark.parametrize("k", [2, 8])
def test_ternary_per_tensor_commutes_with_clone(k):
    """quantize(clone(W)) == clone(quantize(W)) for per-tensor absmean ternary.

    This is the gate that keeps ternary_scale_group=tensor in both seed and
    target configs. Uniform entry scaling by 1/k => gamma scales by 1/k =>
    codes identical => quantized weights are the exact clone of the seed's
    quantized weights.
    """
    torch.manual_seed(3)
    w = torch.randn(32, 48) * 0.02  # realistic init scale, far above the 1e-8 clamp
    q_seed = ternary_per_tensor(w)
    lhs = ternary_per_tensor(clone_linear(w, k, k))
    rhs = clone_linear(q_seed, k, k)
    assert torch.allclose(lhs, rhs, atol=1e-6), \
        f"per-tensor ternary does not commute at k={k}: max diff {(lhs-rhs).abs().max()}"


@pytest.mark.parametrize("k", [8])
def test_ternary_group64_naive_does_not_commute_but_scaled_group_does(k):
    """Documents the fallback rule: seed scale_group must be 64/k when target is 64.

    Naive 64/64 regroups rows after duplication (a 64-row target group covers
    64/k seed rows) -> different gammas -> different codes. Seed group 64/k
    aligns groups exactly with the duplicated layout and restores commutation.
    """
    torch.manual_seed(4)
    w = torch.randn(64, 48) * 0.02
    w_t = clone_linear(w, k, k)

    # correct pairing: seed 64/k, target 64
    q_seed_scaled = ternary_group(w, 64 // k)
    lhs = ternary_group(w_t, 64)
    rhs = clone_linear(q_seed_scaled, k, k)
    assert torch.allclose(lhs, rhs, atol=1e-6), \
        f"scaled-group pairing failed: max diff {(lhs-rhs).abs().max()}"

    # naive pairing 64/64 must NOT be relied upon (assert it actually differs,
    # so nobody 'simplifies' the config later thinking it's equivalent)
    q_seed_naive = ternary_group(w, 64)
    rhs_naive = clone_linear(q_seed_naive, k, k)
    assert not torch.allclose(lhs, rhs_naive, atol=1e-6), \
        "unexpected: naive 64/64 grouping commuted — revisit fallback documentation"


@pytest.mark.parametrize("k", [2, 8])
def test_int6_row_absmax_commutes_with_col_clone(k):
    """Embedding int6 per-row absmax commutes with column cloning (rows scale
    uniformly by 1/sqrt(k); round() grid indices are scale-invariant)."""
    torch.manual_seed(5)
    ste = IntNRowSTE(bits=6)
    e = torch.randn(100, 32) * 0.02
    q_seed = ste(e)
    lhs = ste(clone_embed_cols(e, k))
    rhs = clone_embed_cols(q_seed, k)
    assert torch.allclose(lhs, rhs, atol=1e-6), \
        f"int6 per-row does not commute at k={k}: max diff {(lhs-rhs).abs().max()}"


def test_quantized_forward_end_to_end_commutes():
    """The composite check: quantized-linear forward of the cloned model equals
    the cloned output of the quantized seed forward (per-tensor ternary)."""
    torch.manual_seed(6)
    k = 8
    w = torch.randn(16, 24) * 0.02
    x = torch.randn(4, 24)
    y_seed = x @ ternary_per_tensor(w).T
    y_grown = clone_hidden(x, k) @ ternary_per_tensor(clone_linear(w, k, k)).T
    assert torch.allclose(y_grown, clone_hidden(y_seed, k), atol=1e-5), \
        f"max diff {(y_grown - clone_hidden(y_seed, k)).abs().max()}"
