"""Full transplant-pipeline integration test at toy scale.

Seed: n_core=0, bigram OFF, compact vocab 32, ternary+int6 QAT applied
      (parametrized state_dict — exercises key stripping).
Target: k=2 width, n_core=2 (silent insertion), bigram ON (fresh, lambda=0),
      full vocab 64 (row scatter), same quant stack.

Gates (Spec.md §5):
  G1 seen-row logit fidelity      — max |logit_grown - logit_seed| over the
                                    compact rows, on shared inputs
  G2 unseen-token softmax mass    — mass outside the compact rows
  G3 KL(seed || grown) over the compact support
"""
import sys
from pathlib import Path

import numpy as np
import pytest
import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from growth.clone_rules import GrowthSpec  # noqa: E402
from growth.transplant import (  # noqa: E402
    build_target_state_dict, strip_parametrization_keys)
from morph.model.transformer import MORPHTransformer, MORPHConfig  # noqa: E402
from morph.model.ternary_qat import apply_ternary_qat  # noqa: E402
from morph.model.embed_quant import apply_embed_quant  # noqa: E402

K = 2
V_C, V_FULL = 32, 64


def _quant(model):
    apply_ternary_qat(model, scope="backbone", scale_group="tensor")
    apply_embed_quant(model, embed_quant="int6", lm_head_quant="off")
    return model


@pytest.fixture(scope="module")
def transplanted():
    torch.manual_seed(21)
    seed_cfg = MORPHConfig(
        d_model=64, n_heads=2, n_kv_heads=2, vocab_size=V_C,
        n_prelude=2, n_core=0, n_coda=2, max_seq_len=64,
        channel_dims=(32, 20, 12), use_kernels=False, bigram_hash_vocab=0,
        retention_heads=2)
    tgt_cfg = MORPHConfig(
        d_model=128, n_heads=4, n_kv_heads=4, vocab_size=V_FULL,
        n_prelude=2, n_core=2, n_coda=2, max_seq_len=64, mean_depth=2,
        max_depth=3, channel_dims=(64, 40, 24), use_kernels=False,
        bigram_hash_vocab=64, retention_heads=4)

    seed = _quant(MORPHTransformer(seed_cfg)).eval()
    tgt = _quant(MORPHTransformer(tgt_cfg)).eval()

    # compact ids 0..31 -> arbitrary full ids (sorted, deterministic)
    rng = np.random.default_rng(3)
    compact_to_full = np.sort(rng.choice(V_FULL, size=V_C, replace=False)) \
                        .astype(np.int32)

    spec = GrowthSpec(k=K, k_heads=K, k_kv=K, k_ret=K, d_head=16, d_head_ret=32)
    seed_sd = strip_parametrization_keys(seed.state_dict())
    tgt_sd, report = build_target_state_dict(
        seed_sd, spec, tgt, n_prelude=2, n_core=2,
        compact_to_full=compact_to_full, v_full=V_FULL, unseen_std=1e-4)
    tgt.load_state_dict(tgt_sd, strict=True)
    return seed, tgt, compact_to_full, report


def _logits(model, ids):
    with torch.no_grad():
        return model(ids)["logits"].float()


def test_report_coverage(transplanted):
    _, _, _, report = transplanted
    assert len(report["silenced"]) >= 8      # 2 core blocks x >=4 zeroed each
    assert len(report.get("scattered", [])) >= 2


def test_g1_seen_logit_fidelity(transplanted):
    seed, tgt, c2f, _ = transplanted
    torch.manual_seed(31)
    ids_c = torch.randint(0, V_C, (3, 24))
    ids_f = torch.from_numpy(c2f.astype(np.int64))[ids_c]
    a = _logits(seed, ids_c)                       # [B,T,V_C]
    b = _logits(tgt, ids_f)[..., c2f.astype(np.int64)]   # [B,T,V_C]
    diff = (a - b).abs().max().item()
    print(f"\nG1 max |seen logit diff| = {diff:.3e}")
    assert diff < 1e-2, f"G1 failed: {diff}"


def test_g2_greedy_parity_and_unseen_mass(transplanted):
    """MORPH's tied head has no bias, so unseen-row logits sit near 0 — ABOVE
    intentionally-suppressed seen tokens. Softmax mass therefore leaks to
    unseen rows at transplant time (it shrinks fast in continued pretraining:
    unseen logits receive pure negative CE gradient from step 1).

    The invariant that must HOLD at t=0 is greedy decode: the argmax over the
    full vocab must be the (mapped) argmax the seed produces — that is what
    the gen_em forgetting baseline measures. Mass is reported, not gated.
    If exact-zero unseen mass is ever required, the fix is an optional
    per-token logit bias in MORPH (eager path trivial; the fused chunked-CE
    Triton kernel would need bias support) — decision logged in Spec.md §8."""
    seed, tgt, c2f, _ = transplanted
    torch.manual_seed(37)
    ids_c = torch.randint(0, V_C, (3, 24))
    c2f_t = torch.from_numpy(c2f.astype(np.int64))
    ids_f = c2f_t[ids_c]
    logits_t = _logits(tgt, ids_f)
    # hard gate: greedy parity
    argmax_seed_mapped = c2f_t[_logits(seed, ids_c).argmax(-1)]
    argmax_grown = logits_t.argmax(-1)
    parity = (argmax_seed_mapped == argmax_grown).float().mean().item()
    # informational: unseen mass
    p = logits_t.softmax(-1)
    unseen = torch.ones(V_FULL, dtype=torch.bool)
    unseen[c2f_t] = False
    mass = p[..., unseen].sum(-1).max().item()
    print(f"\nG2 greedy parity = {parity:.4f}; max unseen mass = {mass:.3e} "
          f"(informational)")
    assert parity == 1.0, f"greedy decode diverged: parity {parity}"


def test_g3_kl(transplanted):
    seed, tgt, c2f, _ = transplanted
    torch.manual_seed(41)
    ids_c = torch.randint(0, V_C, (3, 24))
    ids_f = torch.from_numpy(c2f.astype(np.int64))[ids_c]
    a = _logits(seed, ids_c).log_softmax(-1)
    b = _logits(tgt, ids_f)[..., c2f.astype(np.int64)].log_softmax(-1)
    kl = F.kl_div(b, a, log_target=True, reduction="none").sum(-1)
    print(f"\nG3 KL(seed||grown): mean {kl.mean():.3e} max {kl.max():.3e}")
    assert kl.max().item() < 1e-3


def test_training_step_from_transplant(transplanted):
    """The grown model must train: forward+backward in train mode, finite loss,
    nonzero grads on BOTH inherited (prelude) and inserted (core) params —
    the zeroed output projections must still receive gradient (symmetry/
    dead-core check)."""
    _, tgt, c2f, _ = transplanted
    tgt.train()
    torch.manual_seed(43)
    ids = torch.randint(0, V_FULL, (2, 24))
    out = tgt(ids, labels=ids.clone())
    assert torch.isfinite(out["loss"])
    out["loss"].backward()

    def grad_norm(pat):
        tot = 0.0
        for n, p_ in tgt.named_parameters():
            if pat in n and p_.grad is not None:
                tot += p_.grad.float().abs().sum().item()
        return tot

    assert grad_norm("prelude.0") > 0
    assert grad_norm("core.0.attention._impl.cca.W_up") > 0, \
        "silenced core W_up receives no gradient — core is dead"
    assert grad_norm("core.0.mlp") > 0
    tgt.zero_grad(set_to_none=True)
    tgt.eval()
