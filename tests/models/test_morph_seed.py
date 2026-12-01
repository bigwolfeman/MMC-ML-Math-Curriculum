"""Tests for the morph_seed model package (MORPH Seed Growth plan, O1+O4).

Design record: .agents/notes/archived/ai-notes/07-01-2026/MORPH-Seed-Growth/{Spec.md, Changes.md}.

All non-GPU tests run on CPU with tiny dims. Two CPU-safety measures for
MORPH's Triton dispatch:
  1. DISABLE_FUSED_KERNELS is set BEFORE any morph import (read at
     morph/model/attention.py import time → _USE_FUSED_WINDOW False).
  2. An autouse fixture also forces morph.model.attention._USE_FUSED_WINDOW
     False, covering full-suite runs where another test imported morph first.
     (fused_window_attention has NO q.is_cuda fallback — CPU tensors at
     d_head ∈ {32,64,128} would reach the Triton kernel otherwise.)
"""

import os
import sys
from pathlib import Path

# src/ on path (tests import the `models` package directly)
_SRC = Path(__file__).resolve().parents[2] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

# Must be set before morph.model.attention is first imported (see module docstring).
os.environ.setdefault("DISABLE_FUSED_KERNELS", "1")

import pytest
import torch

morph = pytest.importorskip("morph", reason="morph package not installed")

import morph.model.attention as _morph_attention

from models import ModelRegistry, OlympiadModel
from models.morph_seed import MorphSeedConfig, MorphSeedWrapper, create_morph_seed
from olympiad_data.training.model_factory import verify_model_config


@pytest.fixture(autouse=True)
def _cpu_safe_window_attention(monkeypatch):
    """Force the eager sliding-window fallback (no CPU guard in the fused path)."""
    monkeypatch.setattr(_morph_attention, "_USE_FUSED_WINDOW", False)


TINY_VOCAB = 100


def tiny_config(**overrides) -> MorphSeedConfig:
    """CPU-fast dims. d_head = 64/(2*2) = 16 (also dodges the fused-window
    D∈{32,64,128} dispatch as a second line of CPU defense). n_core=1 per the
    interim runtime-testing constraint; loop is deterministic (depth 1/1/1)."""
    base = dict(
        d_model=64,
        d_ff=128,
        n_prelude=2,
        n_coda=2,
        n_core=1,
        channel_dims=(32, 20, 12),
        n_heads=2,
        n_kv_heads=2,
        compression=2,
        csa_compress_ratio=8,
        csa_top_k=256,
        hca_compress_ratio=256,
        window_size=64,
        max_seq_len=512,
        seq_pad_multiple=256,
        retention=True,
        retention_heads=2,
        vocab_size=TINY_VOCAB,
        use_kernels=False,
        dropout=0.0,
        bigram_hash_vocab=64,
        # Never compile in tests: the default is "max-autotune" (a ~minutes
        # one-time cost) and the wrapper gates only on torch.cuda.is_available,
        # so CPU-tensor tests on a CUDA machine would still build compiled fns.
        compile_mode="off",
    )
    base.update(overrides)
    return MorphSeedConfig(**base)


def tiny_model(**overrides) -> MorphSeedWrapper:
    torch.manual_seed(0)
    return MorphSeedWrapper(tiny_config(**overrides))


TITANMAC_JUNK_KWARGS = dict(
    # the full kwarg surface train_olympiad.py:2404-2428 always passes
    n_layers=12,
    n_persistent=0,
    use_block_sparse=False,
    block_size=64,
    causal=True,
    attention_dropout=0.0,
    tie_weights=True,
    use_neural_memory=True,
    gradient_checkpointing=False,
    memory_theta_lr=0.001,
    memory_gate_max=0.3,
    memory_alpha_min=0.001,
    memory_alpha_max=0.03,
    memory_surprise_scale=3.0,
    memory_eta_fixed=0.95,
    memory_warmup_steps=400,
    memory_rampup_steps=400,
    memory_loss_weight=0.1,
    titans_variant="mac",
    segment_size=128,
    n_memory_tokens=32,
    n_memory_layers=2,
    d_memory=64,
    use_triton=True,
    enable_test_time_memory=True,
)


# ─────────────────────────────────────────────────────────────────────────────
# Construction / forward / backward
# ─────────────────────────────────────────────────────────────────────────────


class TestConstructionAndForward:
    def test_forward_returns_protocol_dict(self):
        model = tiny_model()
        model.eval()
        ids = torch.randint(1, TINY_VOCAB, (2, 60))
        with torch.no_grad():
            out = model(ids)
        assert isinstance(out, dict)
        assert out["logits"].shape == (2, 60, TINY_VOCAB)
        assert "loss" not in out
        assert torch.isfinite(out["logits"]).all()

    def test_loss_finite_and_backward_grads(self):
        model = tiny_model()
        model.train()
        ids = torch.randint(1, TINY_VOCAB, (2, 60))
        labels = ids.clone()
        labels[:, :10] = -100  # prompt-masked region must be ignored
        out = model(ids, labels=labels)
        assert torch.isfinite(out["loss"]), f"loss not finite: {out['loss']}"
        out["loss"].backward()

        grads = {
            n: p.grad
            for n, p in model.model.named_parameters()
            if p.grad is not None
        }

        # euclidean embed (int6-parametrized → live weight at ...original)
        euc_key = "embed.hybrid.euc_embed.parametrizations.weight.original"
        assert euc_key in grads, f"no grad on euclidean embed; got keys like {sorted(grads)[:5]}"
        assert torch.isfinite(grads[euc_key]).all()
        assert grads[euc_key].abs().sum() > 0

        # a prelude MLP weight (ternary-parametrized MortarLinear)
        mlp_keys = [n for n in grads if n.startswith("prelude.0.mlp.") and "weight" in n]
        assert mlp_keys, "no grad reached prelude.0 MLP weights"
        assert all(torch.isfinite(grads[k]).all() for k in mlp_keys)

        # GLA (retention) params — attached at layer index 1 of each section
        gla_keys = [n for n in grads if ".retention." in n]
        assert gla_keys, "no grad reached GLA (retention) params"
        assert all(torch.isfinite(grads[k]).all() for k in gla_keys)

    def test_bigram_frozen(self):
        model = tiny_model()
        bigram_params = [
            (n, p) for n, p in model.model.named_parameters() if "bigram" in n
        ]
        assert bigram_params, "expected bigram params at hash_vocab=64 (pre-M2 interim)"
        for n, p in bigram_params:
            assert not p.requires_grad, f"bigram param {n} must be frozen"
        # lambdas specifically: frozen AND still zero (never contribute)
        lambdas = model.model.embed.bigram.lambdas
        assert not lambdas.requires_grad
        assert (lambdas == 0).all()

    def test_quant_passes_applied(self):
        model = tiny_model()
        tm = model.ternary_manifest
        assert tm is not None and tm["scope"] == "backbone"
        assert tm["counts"]["backbone"] > 0
        assert tm["counts"]["attention"] == 0, "scope=backbone must exclude attention Linears"
        assert tm["counts"]["embeddings"] == 0, "scope=backbone must exclude embeddings"
        em = model.embed_quant_manifest
        assert em is not None and em["embed_quant"] == "int6"
        assert "embed.hybrid.euc_embed" in em["module_names"]
        assert em["lorentz_untouched"], "Lorentz space embed must be confirmed unquantized"
        assert model.attn_proj_quant_manifest is None  # attn_proj_quant="off"

    def test_no_titanmac_attrs(self):
        model = tiny_model()
        assert not hasattr(model, "neural_memory")
        assert not hasattr(model, "generate_mac")

    @pytest.mark.xfail(reason="pending MORPH n_core=0 patch", strict=False)
    def test_n_core_zero_smoke(self):
        """The deliverable configs pin n_core=0. Flips to XPASS when the MORPH
        n_core=0 constructibility patch (M1, transformer.py:695 empty
        torch.stack guard) lands in the installed morph package."""
        model = tiny_model(n_core=0)
        model.eval()
        ids = torch.randint(1, TINY_VOCAB, (2, 40))
        with torch.no_grad():
            out = model(ids)
        assert out["logits"].shape == (2, 40, TINY_VOCAB)
        assert torch.isfinite(out["logits"]).all()

    @pytest.mark.xfail(reason="pending MORPH bigram_hash_vocab=0 patch", strict=False)
    def test_bigram_zero_smoke(self):
        """The seed spec pins bigram DISABLED (bigram_hash_vocab=0, MORPH patch
        M2). Flips to XPASS when the patch lands; the config default then flips
        64 → 0 (see MorphSeedConfig.bigram_hash_vocab)."""
        model = tiny_model(bigram_hash_vocab=0)
        assert not any("bigram" in n for n, _ in model.model.named_parameters())
        model.eval()
        ids = torch.randint(1, TINY_VOCAB, (2, 40))
        with torch.no_grad():
            out = model(ids)
        assert torch.isfinite(out["logits"]).all()


# ─────────────────────────────────────────────────────────────────────────────
# Hidden states
# ─────────────────────────────────────────────────────────────────────────────


class TestHiddenStates:
    def test_hidden_shape_tiny(self):
        model = tiny_model()
        model.eval()
        ids = torch.randint(1, TINY_VOCAB, (2, 60))
        with torch.no_grad():
            out, hidden = model.forward_with_hidden_states(ids)
        assert out["logits"].shape == (2, 60, TINY_VOCAB)
        assert hidden.shape == (2, 60, 64)

    def test_hidden_shape_seed_dims_and_grad(self):
        """Full pinned seed dims (d=256): hidden must be [B, T, 256] and carry
        grad in train mode (the trainer reads these hidden states)."""
        torch.manual_seed(0)
        model = MorphSeedWrapper(MorphSeedConfig(vocab_size=500, compile_mode="off"))
        model.train()
        ids = torch.randint(1, 500, (2, 300))
        out, hidden = model.forward_with_hidden_states(ids)
        assert hidden.shape == (2, 300, 256)
        assert hidden.requires_grad, "hidden states must carry grad in train mode"
        assert out["logits"].shape == (2, 300, 500)


# ─────────────────────────────────────────────────────────────────────────────
# Generation
# ─────────────────────────────────────────────────────────────────────────────


class TestGenerate:
    def test_shapes_greedy(self):
        model = tiny_model()
        model.eval()
        prompt = torch.randint(1, TINY_VOCAB, (2, 10))
        out = model.generate(prompt, max_new_tokens=5, temperature=0.0)
        assert out.shape == (2, 15)
        assert (out[:, :10] == prompt).all()

    def test_vocab_mask_respected(self):
        model = tiny_model()
        model.eval()
        prompt = torch.randint(1, TINY_VOCAB, (2, 10))
        mask = torch.full((TINY_VOCAB,), float("-inf"))
        mask[7] = 0.0
        out = model.generate(prompt, max_new_tokens=4, temperature=0.0, vocab_mask=mask)
        assert (out[:, 10:] == 7).all(), "vocab_mask must restrict generation to allowed ids"

    def test_bool_vocab_mask_respected(self):
        """Every producer returns a bool mask (True = allowed); adding it to the
        logits blocked nothing (models.base.apply_vocab_mask, 2026-09-30)."""
        model = tiny_model()
        model.eval()
        prompt = torch.randint(1, TINY_VOCAB, (2, 10))
        mask = torch.zeros(TINY_VOCAB, dtype=torch.bool)
        mask[7] = True
        out = model.generate(prompt, max_new_tokens=4, temperature=0.0, vocab_mask=mask)
        assert (out[:, 10:] == 7).all(), "a bool vocab_mask must restrict generation to allowed ids"

    def test_eos_early_stop(self):
        model = tiny_model()
        model.eval()
        prompt = torch.randint(1, TINY_VOCAB, (2, 10))
        mask = torch.full((TINY_VOCAB,), float("-inf"))
        mask[7] = 0.0  # force token 7, declare it eos → stop after 1 new token
        out = model.generate(
            prompt, max_new_tokens=20, temperature=0.0, vocab_mask=mask, eos_token_id=7
        )
        assert out.shape == (2, 11)

    def test_generation_capped_at_max_seq_len(self):
        model = tiny_model()
        model.eval()
        prompt = torch.randint(1, TINY_VOCAB, (1, 500))
        out = model.generate(prompt, max_new_tokens=100, temperature=0.0)
        assert out.shape[1] <= model.seed_config.max_seq_len



# ─────────────────────────────────────────────────────────────────────────────
# Padding correctness (the load-bearing causality question)
# ─────────────────────────────────────────────────────────────────────────────


class TestPadding:
    def test_pad_slice_invariant(self):
        """Wrapper on T=300 must equal the raw MORPH forward on the same
        sequence manually right-padded to 512, sliced to 300 — i.e. the
        wrapper's pad+slice mechanics are exactly 'pad to 512, cut back'."""
        model = tiny_model()
        model.eval()
        torch.manual_seed(1)
        ids = torch.randint(1, TINY_VOCAB, (2, 300))
        pad = torch.full((2, 212), model.seed_config.pad_token_id, dtype=torch.long)
        ids_padded = torch.cat([ids, pad], dim=1)
        with torch.no_grad():
            a = model(ids)["logits"]                                # wrapper: pads internally
            b = model.model(ids_padded, labels=None, bag_size=0)["logits"][:, :300]
        delta = (a - b).abs().max().item()
        assert delta < 1e-5, f"pad-slice invariant violated: max|Δlogit|={delta:.3e}"

    def test_padding_causality_attention_stack_clean(self):
        """With retention OFF, MORPH's attention stack (window/CSA/HCA/CCA
        convs) must be strictly causal w.r.t. right-padding: unpadded T=300
        logits == padded-to-512 logits at the real positions.

        Verified in source: window attention is causal+XSA
        (attention.py:248-272); CSA/HCA compressed blocks are visible only
        when FULLY in the past (attention.py:241-245), and csa_top_k=256 ≥
        n_blocks at these lengths makes top-k selection exhaustive (no
        tie-break dependence on n_blocks)."""
        model = tiny_model(retention=False)
        model.eval()
        torch.manual_seed(2)
        ids = torch.randint(1, TINY_VOCAB, (2, 300))
        with torch.no_grad():
            unpadded = model.model(ids, labels=None, bag_size=0)["logits"][:, :300]
            padded = model(ids)["logits"]
        delta = (unpadded - padded).abs().max().item()
        assert delta < 1e-4, (
            f"attention stack leaked right-padding: max|Δlogit|={delta:.3e}"
        )

    def test_padding_causality_gla_groupnorm_leak_quantified(self):
        """REGRESSION GUARD for the GLA GroupNorm causality leak (FIXED 2026-07-03).

        History: gla.py's readout applied nn.GroupNorm over [B, C, S], pooling
        normalization statistics over the whole sequence axis — every position
        depended on FUTURE tokens. Trained models learned to read the answer
        through that channel (teacher-forced 100/100 vs generation 60/100 on
        identical stage-2.1 problems; corrupting only future tokens moved
        past-position logits by up to 17.9). Fix: per-token GroupNorm (fold S
        into batch) in gla.py _readout — exact causality restored.

        This asserts the FIXED contract: trailing pad must not perturb real-
        position logits beyond BLAS shape noise, even with gates forced open
        (the regime where the old leak was largest and, when trained against,
        unboundedly amplifiable)."""
        model = tiny_model(retention=True)
        model.eval()
        torch.manual_seed(3)
        ids = torch.randint(1, TINY_VOCAB, (2, 300))
        with torch.no_grad():
            unpadded = model.model(ids, labels=None, bag_size=0)["logits"][:, :300]
            padded = model(ids)["logits"]
        delta_init = (unpadded - padded).abs().max().item()
        # Not == 0.0: padding changes the GEMM shapes (300 vs 512 rows) and
        # BLAS picks different blocking → ~1e-6 float noise on identical math.
        # Same noise floor as the attention-stack test above. The LEAK regime
        # was 4e-4 at init / ~1e-1 open / 17.9 trained — orders above 1e-4.
        assert delta_init < 1e-4, (
            f"GLA pad leak regressed (init gates): max|Δlogit|={delta_init:.3e} "
            f"(noise floor 1e-4; per-token GroupNorm, gla.py _readout)"
        )

        # Worst case: force every retention gate open (sigmoid(4) ≈ 0.982).
        with torch.no_grad():
            for name, p in model.model.named_parameters():
                if name.endswith("ret_gate"):
                    p.fill_(4.0)
        with torch.no_grad():
            unpadded_o = model.model(ids, labels=None, bag_size=0)["logits"][:, :300]
            padded_o = model(ids)["logits"]
        delta_open = (unpadded_o - padded_o).abs().max().item()
        assert delta_open < 1e-4, (
            f"GLA pad leak regressed (OPEN gates): max|Δlogit|={delta_open:.3e} "
            f"(noise floor 1e-4; this was the causality-leak channel — old"
            f" behavior measured ~1e-1 here)"
        )
        print(
            f"\n[padding-causality] max|Δlogit| unpadded-vs-padded: "
            f"init-gate={delta_init:.3e}, open-gate={delta_open:.3e} (exact causality)"
        )


# ─────────────────────────────────────────────────────────────────────────────
# Registry / protocol
# ─────────────────────────────────────────────────────────────────────────────


class TestRegistry:
    def test_registered(self):
        assert "morph_seed" in ModelRegistry.list_models()

    def test_create_with_titanmac_junk_kwargs(self):
        model = ModelRegistry.create(
            "morph_seed",
            vocab_size=1000,
            device="cpu",
            d_model=64,
            n_heads=2,
            d_ff=128,
            max_seq_len=512,
            window_size=64,
            dropout=0.0,
            **TITANMAC_JUNK_KWARGS,
        )
        assert isinstance(model, MorphSeedWrapper)
        assert model.vocab_size == 1000
        assert model.hidden_size == 64
        # factory derivations at d_model=64
        assert model.seed_config.channel_dims == (32, 20, 12)
        assert model.seed_config.n_kv_heads == 2
        ids = torch.randint(1, 1000, (2, 20))
        with torch.no_grad():
            out = model(ids)
        assert out["logits"].shape == (2, 20, 1000)

    def test_factory_512_derivations(self):
        """The d=512 stall-response variant: harness only passes d_model /
        n_heads / d_ff / max_seq_len / window_size — the factory must derive
        the rest per Changes.md §O4."""
        model = create_morph_seed(
            vocab_size=100,
            device="cpu",
            d_model=512,
            n_heads=4,
            d_ff=1376,
            max_seq_len=512,
            window_size=256,
        )
        c = model.seed_config
        assert c.channel_dims == (256, 160, 96)
        assert c.n_kv_heads == 4          # MHA
        assert c.retention_heads == 4     # GLA state dim 512/4 = 128 (cloud invariant)
        assert c.head_dim == 64           # 512/(2*4) — matches cloud

    def test_protocol_isinstance(self):
        model = tiny_model()
        assert isinstance(model, OlympiadModel)


# ─────────────────────────────────────────────────────────────────────────────
# Config validation
# ─────────────────────────────────────────────────────────────────────────────


class TestConfig:
    def test_pinned_seed_defaults(self):
        c = MorphSeedConfig(vocab_size=1)
        assert (c.d_model, c.d_ff, c.n_prelude, c.n_coda, c.n_core) == (256, 688, 4, 4, 0)
        assert c.channel_dims == (128, 80, 48)
        assert (c.n_heads, c.n_kv_heads, c.compression) == (2, 2, 2)
        assert c.head_dim == 64
        assert (c.window_size, c.csa_compress_ratio, c.csa_top_k, c.hca_compress_ratio) == (
            256, 8, 256, 256,
        )
        assert c.retention and c.retention_heads == 2
        assert (c.max_seq_len, c.seq_pad_multiple) == (512, 256)
        assert c.ternary and c.ternary_scope == "backbone"
        assert c.embed_quant == "int6" and c.attn_proj_quant == "off"
        assert not c.use_kernels
        assert c.lorentz_fraction == 0.25

    def test_channel_dims_must_sum(self):
        with pytest.raises(ValueError, match="channel_dims"):
            MorphSeedConfig(vocab_size=1, channel_dims=(128, 80, 40))

    def test_head_divisibility_assert(self):
        with pytest.raises(ValueError, match="divisible by compression"):
            MorphSeedConfig(vocab_size=1, n_heads=3, channel_dims=(128, 80, 48))

    def test_vocab_required_for_build(self):
        with pytest.raises(ValueError, match="vocab_size"):
            MorphSeedConfig().to_morph_config()

    def test_to_morph_config_field_map(self):
        c = tiny_config()
        mc = c.to_morph_config()
        assert mc.d_model == 64 and mc.d_ff == 128 and mc.vocab_size == TINY_VOCAB
        assert (mc.n_prelude, mc.n_core, mc.n_coda) == (2, 1, 2)
        assert mc.top_k == c.csa_top_k
        assert mc.channel_dims == (32, 20, 12)
        assert mc.context_len == c.max_seq_len  # 0 sentinel → max_seq_len
        assert mc.retention_layers == (1,)
        assert mc.use_kernels is False and mc.hc_use_kernel is False
        assert (mc.mean_depth, mc.max_depth, mc.bptt_depth) == (1, 1, 1)

    def test_runtime_summary_reports_structural_depth(self):
        model = tiny_model()
        summary = verify_model_config(model)
        assert summary["config"]["n_layers"] == 5


# ─────────────────────────────────────────────────────────────────────────────
# Optional GPU smoke
# ─────────────────────────────────────────────────────────────────────────────


@pytest.mark.skipif(not torch.cuda.is_available(), reason="CUDA not available")
class TestGPUSmoke:
    def test_seed_dims_forward_backward_cuda(self):
        torch.manual_seed(0)
        model = MorphSeedWrapper(
            MorphSeedConfig(vocab_size=500, compile_mode="off")  # smoke test, skip ~220s autotune
        ).to("cuda")
        model.train()
        ids = torch.randint(1, 500, (4, 300), device="cuda")
        labels = ids.clone()
        out = model(ids, labels=labels)
        assert out["logits"].shape == (4, 300, 500)
        assert torch.isfinite(out["loss"])
        out["loss"].backward()
        euc = dict(model.model.named_parameters())[
            "embed.hybrid.euc_embed.parametrizations.weight.original"
        ]
        assert euc.grad is not None and torch.isfinite(euc.grad).all()
