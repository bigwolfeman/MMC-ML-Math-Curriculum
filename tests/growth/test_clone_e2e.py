"""End-to-end function-preservation test for the width-cloning rules.

Builds a tiny trained-ish seed (random init, n_core=0, bigram off), grows its
state_dict k=2 with clone_rules, loads into the k=2 target architecture, and
asserts the two models compute the same function (logits over the SAME vocab —
vocab scatter is a separate transplant concern).

The only approximation in the pure-width clone is RMSNorm/HC-rms eps drift
(eps=1e-6 against mean-square scaled by 1/k), so fp32 tolerance is tight.
"""
import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from growth.clone_rules import GrowthSpec, grow_state_dict  # noqa: E402
from morph.model.transformer import MORPHTransformer, MORPHConfig  # noqa: E402

K = 2
V = 64


def _cfg(d, heads, kv, chan, retention_heads):
    return MORPHConfig(
        d_model=d, n_heads=heads, n_kv_heads=kv, vocab_size=V,
        n_prelude=2, n_core=0, n_coda=2, max_seq_len=64,
        channel_dims=chan, use_kernels=False, bigram_hash_vocab=0,
        retention_heads=retention_heads,
    )


@pytest.fixture(scope="module")
def grown_pair():
    torch.manual_seed(7)
    seed_cfg = _cfg(64, 2, 2, (32, 20, 12), retention_heads=2)
    tgt_cfg = _cfg(128, 4, 4, (64, 40, 24), retention_heads=4)
    seed = MORPHTransformer(seed_cfg).eval()
    tgt = MORPHTransformer(tgt_cfg).eval()

    spec = GrowthSpec(k=K, k_heads=K, k_kv=K, k_ret=K,
                      d_head=16, d_head_ret=32)
    grown, report = grow_state_dict(seed.state_dict(), spec)
    missing, unexpected = tgt.load_state_dict(grown, strict=False)
    # only the deliberately-fresh CMS schedule buffers may be missing
    assert all("_cms." in m for m in missing), f"unexpected missing: {missing}"
    assert not unexpected, f"unexpected keys: {unexpected}"
    assert not report["unmatched"]
    return seed, tgt, report


def test_all_keys_covered(grown_pair):
    _, _, report = grown_pair
    assert len(report["grown"]) > 80
    assert all("_cms." in k for k in report["skipped"])


def test_shapes_load_strict_modulo_cms(grown_pair):
    # covered by the fixture's load_state_dict asserts; this test names the gate
    pass


def test_logits_function_preserved(grown_pair):
    seed, tgt, _ = grown_pair
    torch.manual_seed(11)
    ids = torch.randint(0, V, (3, 32))
    with torch.no_grad():
        a = seed(ids)["logits"].float()
        b = tgt(ids)["logits"].float()
    diff = (a - b).abs().max().item()
    scale = a.abs().max().item()
    print(f"\nmax |logit diff| = {diff:.3e}  (logit scale {scale:.3e})")
    assert diff < 1e-3 * max(scale, 1.0), f"function not preserved: {diff}"


def test_hidden_slices_preserved(grown_pair):
    """The grown hidden state must be the blocked-duplicate/sqrt(k) of the
    seed's — checked at the final_norm input via hooks (validates the HIDDEN
    convention end to end, not just the logits)."""
    seed, tgt, _ = grown_pair
    caps = {}

    def cap(name):
        def hook(mod, inp, out):
            caps[name] = inp[0].detach()
        return hook

    h1 = seed.final_norm.register_forward_hook(cap("seed"))
    h2 = tgt.final_norm.register_forward_hook(cap("tgt"))
    try:
        torch.manual_seed(13)
        ids = torch.randint(0, V, (2, 16))
        with torch.no_grad():
            seed(ids)
            tgt(ids)
    finally:
        h1.remove()
        h2.remove()
    expected = caps["seed"].repeat_interleave(K, dim=-1) / K ** 0.5
    diff = (caps["tgt"] - expected).abs().max().item()
    print(f"\nmax |hidden diff| = {diff:.3e}")
    # Drift budget: each RMSNorm/HC-rms in the path contributes
    # O(eps / (2*mean_sq)) relative drift because mean-square scales by 1/k
    # while eps=1e-6 does not; ~10 norms deep this lands ~1e-4. The functional
    # gate is the logit-level test above.
    assert diff < 5e-4


def test_asymmetric_kv_factor():
    """Real deployment grows q-heads x8 but kv only x2. Verify GQA pairing at
    a small asymmetric factor: heads x2, kv x1 (n_rep 1 -> 2)."""
    torch.manual_seed(17)
    seed_cfg = _cfg(64, 2, 2, (32, 20, 12), retention_heads=2)
    tgt_cfg = _cfg(128, 4, 2, (64, 40, 24), retention_heads=4)
    seed = MORPHTransformer(seed_cfg).eval()
    tgt = MORPHTransformer(tgt_cfg).eval()
    spec = GrowthSpec(k=2, k_heads=2, k_kv=1, k_ret=2, d_head=16, d_head_ret=32)
    grown, report = grow_state_dict(seed.state_dict(), spec)
    missing, unexpected = tgt.load_state_dict(grown, strict=False)
    assert all("_cms." in m for m in missing) and not unexpected
    ids = torch.randint(0, V, (2, 32))
    with torch.no_grad():
        a = seed(ids)["logits"].float()
        b = tgt(ids)["logits"].float()
    diff = (a - b).abs().max().item()
    print(f"\nasym-kv max |logit diff| = {diff:.3e}")
    assert diff < 1e-3
