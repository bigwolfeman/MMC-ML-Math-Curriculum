"""
MorphSeed wrapper and factory for the Olympiad-AI model registry.

Wraps a MORPHTransformer (built from MorphSeedConfig) behind the OlympiadModel
protocol so the seed trains in the standard curriculum harness
(`--model morph_seed`). MORPH's own quant passes (ternary QAT scope=backbone,
int6 embedding QAT) are applied at construction so the seed trains in the
cloud target's quantized forward — the transplant is only function-preserving
if the quantized forward is what got trained.

PADDING SEMANTICS (load-bearing — verified empirically, see
tests/models/test_morph_seed.py::TestPadding):
    MORPH's pooling compressors (CSA m=8 / HCA m=256) truncate sequence tails
    that don't fill a block, so the wrapper right-pads every input to a
    multiple of `seq_pad_multiple` (256) before the MORPH forward and slices
    logits back to the true length.

    Causality audit of the padded tail (morph/model/attention.py):
      - Window attention is strictly causal + XSA (attention.py:248-272).
      - CSA compressed blocks are only visible when FULLY in the past
        (`_compressed_causal_mask`, attention.py:241-245), and with
        csa_top_k >= n_blocks (true for all seqs <= 2048 at top_k=256) the
        top-k selection is exhaustive, so tie-breaking cannot differ.
      - HCA uses the same fully-in-the-past block mask; a block containing
        any pad position is invisible to every real query.
      - CCA convs are causal; value-shift looks back one token only.
    => The attention stack does NOT leak right-padding into real positions.

    The GLA retention branch is ALSO position-local as of 2026-07-03: its
    readout GroupNorm used to be applied over [B, C, S] (statistics pooled
    over the WHOLE sequence axis), which was not merely a padding wart but a
    CAUSALITY LEAK — every position could read future-token statistics, and
    trained seeds learned to decode the answer through it (teacher-forced
    100/100 vs generation 60/100 on identical stage-2.1 problems; future-token
    corruption moved past-position logits by up to 17.9; killing the gates
    collapsed tf accuracy 100->17). Fixed in morph/model/gla.py _readout by
    folding S into the batch dim (per-token GroupNorm). Trailing pad now
    perturbs real-position logits by EXACTLY 0 — asserted in the test suite.
    Checkpoints trained with retention ON before the fix are leak-reliant:
    retrain them, do not load. (We still pad with pad_token_id = 0 = eos to
    keep the tail in-distribution for the token stream itself.)

Checkpoint note: quant parametrizations move live weights to
`...parametrizations.weight.original` in the state_dict. The trainer saves
this wrapper's plain state_dict (`generator_state_dict`) — the growth
transplant tool strips the parametrization key names.
"""

import os
import sys
from dataclasses import fields as dataclass_fields
from pathlib import Path
from typing import Dict, Any, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

# Ensure parent is importable (mirrors blueberry_wrapper convention)
_src_dir = Path(__file__).parent.parent.parent
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))

# MUST precede any morph import: several MORPH fused-Triton paths gate on this
# env var at IMPORT time (attention._USE_FUSED_WINDOW, layers/norms._HAS_FUSED,
# kernels fused_ops.TRITON_AVAILABLE). The window-attention path in particular
# ignores the runtime force_eager() flag that use_kernels=False sets, so
# without this the custom Triton kernel runs anyway — and it is the exact op
# that breaks torch.compile (dynamo re-traces it and feeds tl.dot an fp64
# operand: "Both operands must be same dtype. Got fp64 and fp32"). The seed
# trains on the pure-PyTorch reference paths, fully owned by inductor.
# Perf (2026-07-01, 5090, clean GPU, batch 64 x seq 256, 12M seed):
#   eager + fused window kernel:    90.8 ms/step ( ~705 samples/s)
#   reference + compile default:    41.5 ms/step (~1543 samples/s)
#   reference + compile max-autotune: 29.8 ms/step (~2147 samples/s)
# NOTE process-global: affects every MORPH model built in this process.
os.environ.setdefault("DISABLE_FUSED_KERNELS", "1")

# MUST also precede any cudnn convolution/SDPA call in this process (env var is
# read lazily on first cudnn handle use, not cached at torch import — verified
# empirically 2026-07-03). train_olympiad.py's setup_cudnn_flash_attention()
# sets TORCH_CUDNN_V8_API_DISABLED=1 process-wide for TitanMAC's windowed
# flash-SDPA on the 5090 (added 2026-01-17, unrelated to MORPH). Side effect:
# disabling the v8 API also disables cuDNN's fast grouped/depthwise conv
# backward heuristics for EVERY cudnn conv call, not just SDPA. CCA's causal
# conv reference path (F.conv1d, groups=C then groups=n_heads — see
# morph/model/attention.py:_CCABase._causal_conv) falls back to the generic
# im2col `_slow_conv2d_backward`/`_slow_conv2d_forward` instead, which measured
# as ~70% of total step CUDA time under torch.compile (compiled config: 640
# samples/s steady, forward+backward dominated by _slow_conv2d; isolated
# benchmark of the identical model/shape without this env var: 1500-1650
# samples/s, dispatching to the fast `aten::convolution_backward`). Clearing it
# here costs morph_seed nothing on the SDPA side: the only SDPA call in the
# reference paths (_window_fallback) passes an arbitrary additive bias mask,
# which the cuDNN attention backend does not accelerate anyway, so this global
# workaround was pure downside for this model.
#
# PLACEMENT: popped in MorphSeedWrapper.__init__ (not at module import) — this
# module is imported by the model registry in EVERY train_olympiad run, and a
# module-level pop would strip TitanMAC runs of the workaround they need. Only
# an actual morph_seed build (one model family per process — see
# docs/runtime-invariants.md §1 in the MORPH repo) may clear it. The env var is
# read lazily at first cudnn handle use, which happens after __init__, so
# build-time is early enough.

from morph.model.transformer import MORPHTransformer

from .morph_seed_config import MorphSeedConfig
from ..base import apply_vocab_mask
from ..registry import ModelRegistry


class MorphSeedWrapper(nn.Module):
    """
    OlympiadModel-protocol wrapper around a quantized MORPHTransformer seed.

    Responsibilities:
        1. Build MORPHTransformer from MorphSeedConfig and apply MORPH's own
           quant passes (ternary backbone + int6 embeds) with the exact call
           convention of morph/training/train.py.
        2. Freeze ALL bigram parameters (per-layer lambdas init at 0 and stay
           0) so the seed function never uses bigram — the transplant inserts
           a fresh bigram table with lambdas=0 (exact silent insertion).
        3. Right-pad inputs to seq_pad_multiple, slice logits back (see module
           docstring for the causality audit of that padding).
        4. Expose hidden states via a forward hook on model.final_norm (the
           post-mixer, post-norm pre-head representation).

    NO `neural_memory` / `generate_mac` attributes — all TitanMAC memory
    branches in the trainer are hasattr-gated and skip cleanly.
    """

    def __init__(self, config: MorphSeedConfig):
        super().__init__()
        # cuDNN v8-API restore for THIS model family only — see the module-level
        # TORCH_CUDNN_V8_API_DISABLED comment for the mechanism and placement
        # rationale (module-level pop would break TitanMAC runs).
        os.environ.pop("TORCH_CUDNN_V8_API_DISABLED", None)
        self.seed_config = config
        self.model = MORPHTransformer(config.to_morph_config())

        # ── Quant passes (same call convention as morph/training/train.py:1021-1109;
        #    applied to the RAW MORPHTransformer so embed_quant's exact-path matching
        #    "embed.hybrid.euc_embed" / "embed.bigram.embed" resolves) ──────────────
        self.ternary_manifest: Optional[dict] = None
        self.embed_quant_manifest: Optional[dict] = None
        self.attn_proj_quant_manifest: Optional[dict] = None
        if config.ternary:
            from morph.model.ternary_qat import apply_ternary_qat
            self.ternary_manifest = apply_ternary_qat(
                self.model,
                scope=config.ternary_scope,
                threshold=config.ternary_threshold,
                scale_mode=config.ternary_scale_mode,
                scale_group=config.ternary_scale_group,
                scale_dtype=config.ternary_scale_dtype,
                scale_clip_mult=config.ternary_scale_clip_mult,
            )
        if config.embed_quant != "off":
            from morph.model.embed_quant import apply_embed_quant
            self.embed_quant_manifest = apply_embed_quant(
                self.model,
                embed_quant=config.embed_quant,
                lm_head_quant="off",  # head is weight-tied to euc_embed (no separate weight)
            )
        if config.attn_proj_quant != "off":
            from morph.model.attn_proj_quant import apply_attn_proj_quant
            self.attn_proj_quant_manifest = apply_attn_proj_quant(
                self.model,
                attn_proj_quant=config.attn_proj_quant,
                ternary_module_names=(self.ternary_manifest or {}).get("module_names"),
            )

        # ── Freeze bigram (lambdas AND hash table) ─────────────────────────
        # Lambdas init at 0; frozen they stay 0, so lam*bigram is identically
        # zero for every layer — the seed function never uses bigram even
        # though the (tiny, hash_vocab=64) table exists pre-M2-patch. The
        # table itself is also frozen: it receives zero gradient through
        # lam=0 anyway, and freezing keeps weight decay / optimizer state off
        # dead parameters. (Runs AFTER quant so the parametrized `.original`
        # param is the one frozen.)
        self._n_bigram_frozen = 0
        for name, p in self.model.named_parameters():
            if "bigram" in name:
                p.requires_grad_(False)
                self._n_bigram_frozen += 1
        bigram = getattr(self.model.embed, "bigram", None)
        if bigram is not None:
            assert not bigram.lambdas.requires_grad, "bigram lambdas must be frozen"

        # ── Compiled training forward ───────────────────────────────────────
        # The harness generates data on CPU-heavy background threads; eager
        # MORPH is ~1500 python-level kernel launches per step and gets
        # GIL-starved to ~5x slower (measured 2026-07-01: 92.5ms clean process
        # vs ~500ms in-harness). torch.compile collapses the launch storm into
        # compiled regions that barely touch the GIL. Compiled AFTER quant
        # parametrization (MORPH's own convention, train.py:1086→1134). Only
        # the fixed-shape training forward uses it; generate()
        # keep the eager path (per-token shape changes would thrash the
        # compile cache). n_core=0 → no loop → whole-model compile is safe
        # (no checkpointing in the compiled region).
        self._compiled_model = None
        if config.compile_mode != "off" and torch.cuda.is_available():
            self._compiled_model = (torch.compile(self.model, backend="cudagraphs") if config.compile_mode == "cudagraphs" else torch.compile(self.model, mode=config.compile_mode))

        # ── Hidden-state capture: forward hook on final_norm OUTPUT ────────
        # final_norm(x) is the post-mixer, post-norm pre-head representation
        # (transformer.py:874). Capture is flag-gated so plain forward() does
        # not retain an extra [B,S,d] activation (and its graph) between steps.
        self._capture_hidden = False
        self._hidden_buf: Optional[torch.Tensor] = None

        def _hook(_module, _inputs, output):
            if self._capture_hidden:
                self._hidden_buf = output

        self.model.final_norm.register_forward_hook(_hook)

    # ── Properties ──────────────────────────────────────────────────────────

    @property
    def config(self) -> MorphSeedConfig:
        """The seed configuration."""
        return self.seed_config

    @property
    def hidden_size(self) -> int:
        """Hidden dimension (= d_model)."""
        return self.seed_config.d_model

    @property
    def vocab_size(self) -> int:
        """Vocabulary size the model was built with (compact V_c when the
        CompactTokenizer is in play)."""
        return self.seed_config.vocab_size

    @property
    def right_padding_inert(self) -> bool:
        """Trailing pad cannot change the logits at real positions (module
        docstring, PADDING SEMANTICS), so the trainer's greedy canvas may put
        prompts of different lengths in one right-padded tensor. Proven by
        ``tests/models/test_morph_seed.py::TestPadding`` (attention stack, and
        the GLA per-token GroupNorm with the gates forced open)."""
        return True

    # ── Padding ─────────────────────────────────────────────────────────────

    def _pad_to_multiple(self, input_ids: torch.Tensor) -> torch.Tensor:
        """Right-pad [B, T] to the next multiple of seq_pad_multiple.

        Pads with pad_token_id (= eos in this harness — in-distribution
        padding matters because the GLA GroupNorm pools statistics over the
        whole sequence axis; see module docstring).
        """
        T = input_ids.shape[1]
        m = self.seed_config.seq_pad_multiple
        padded_T = ((T + m - 1) // m) * m
        if padded_T > self.seed_config.max_seq_len:
            raise ValueError(
                f"sequence length {T} pads to {padded_T} > max_seq_len="
                f"{self.seed_config.max_seq_len} (CoPE cache bound). "
                f"Raise max_seq_len or truncate the batch."
            )
        if padded_T == T:
            return input_ids
        pad = input_ids.new_full(
            (input_ids.shape[0], padded_T - T), self.seed_config.pad_token_id
        )
        return torch.cat([input_ids, pad], dim=1)

    # ── Protocol methods ────────────────────────────────────────────────────

    def forward(
        self,
        input_ids: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None,
        labels: Optional[torch.Tensor] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Standard forward pass.

        Pads input to seq_pad_multiple, runs the MORPH forward with
        labels=None (bag_size=0 — the bit-identical baseline path, which
        returns full [B, T_pad, V] logits), slices logits back to the true T,
        and computes plain shifted CE when labels are given (answer-token
        weighting is the trainer's job).

        Args:
            input_ids: Input token IDs [B, T]
            attention_mask: Accepted for interface parity; unused (MORPH has
                no attention-mask input — padding semantics documented above).
            labels: Target token IDs for loss computation [B, T] (optional)
            **kwargs: Additional arguments (ignored)

        Returns:
            Dict with "logits" [B, T, vocab_size] and "loss" (if labels given).
        """
        T = input_ids.shape[1]
        # Compiled path ONLY for the gradient-carrying training forward.
        # The grad-enabled guard matters as much as self.training: generate(),
        # debug-gen and eval all run under no_grad but may be called before the
        # trainer flips train/eval mode — their per-token growing shapes would
        # otherwise trigger a max-autotune recompile per shape (minutes each).
        # (is_cuda: the compiled fn targets the CUDA backend — a CPU-tensor
        # training forward on a CUDA machine must stay eager.)
        fwd = self._compiled_model if (
            self._compiled_model is not None
            and self.training
            and torch.is_grad_enabled()
            and input_ids.is_cuda
        ) else self.model
        out = fwd(self._pad_to_multiple(input_ids), labels=None, bag_size=0)
        logits = out["logits"][:, :T]

        result: Dict[str, Any] = {"logits": logits}
        if labels is not None:
            shift_logits = logits[:, :-1, :].contiguous()
            shift_labels = labels[:, 1:].contiguous()
            result["loss"] = F.cross_entropy(
                shift_logits.view(-1, self.vocab_size),
                shift_labels.view(-1),
                ignore_index=-100,
            )
        return result

    def forward_with_hidden_states(
        self,
        input_ids: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None,
        labels: Optional[torch.Tensor] = None,
    ) -> Tuple[Dict[str, Any], torch.Tensor]:
        """
        Forward pass returning hidden states alongside the logits.

        Hidden states are the final_norm OUTPUT (post-mixer pre-head
        representation) captured by the forward hook, sliced to the true T.

        Returns:
            output: Dict with "logits" [B, T, V] and optionally "loss"
            hidden_states: [B, T, d_model]
        """
        T = input_ids.shape[1]
        self._capture_hidden = True
        self._hidden_buf = None
        try:
            result = self.forward(input_ids, attention_mask=attention_mask, labels=labels)
        finally:
            self._capture_hidden = False
        hidden = self._hidden_buf
        self._hidden_buf = None
        if hidden is None:
            raise RuntimeError("final_norm hook did not fire — MORPH forward path changed?")
        return result, hidden[:, :T]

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
        """
        Autoregressive generation via full reprocess per token.

        HONEST PERF NOTE: there is NO KV cache here — MORPH's decode kernels
        are not wired into this wrapper yet, so every step reprocesses the
        whole (padded) sequence: O(T^2) total work. At d=256 / seq<=512 this
        is fast enough for eval cadence. `use_kv_cache` is accepted and
        IGNORED for API compatibility with the trainer. Perf follow-up ticket,
        not silent.

        Args:
            prompt_ids: [B, prompt_len] input token IDs
            max_new_tokens: max tokens to generate (capped so the padded
                sequence never exceeds max_seq_len / the CoPE cache)
            temperature: 0 = greedy, else softmax sampling
            vocab_mask: [vocab_size], bool (True = allowed) or float (0 / -inf); see models.base.apply_vocab_mask
            eos_token_id: stop when ALL rows emit this token
            use_kv_cache: accepted and ignored (no KV cache — see above)

        Returns:
            [B, prompt_len + generated_len] full sequence
        """
        generated = prompt_ids
        limit = self.seed_config.max_seq_len - prompt_ids.shape[1]
        for _ in range(min(max_new_tokens, limit)):
            next_logits = self.forward(generated)["logits"][:, -1, :]

            next_logits = apply_vocab_mask(next_logits, vocab_mask)

            if temperature == 0.0:
                next_token = next_logits.argmax(dim=-1, keepdim=True)
            else:
                probs = F.softmax(next_logits / temperature, dim=-1)
                next_token = torch.multinomial(probs, num_samples=1)

            generated = torch.cat([generated, next_token], dim=1)

            if eos_token_id is not None and (next_token == eos_token_id).all():
                break

        return generated

    def get_num_params(self, non_embedding: bool = True) -> int:
        """Total parameter count (embedding tables excluded when non_embedding)."""
        n = sum(p.numel() for p in self.model.parameters())
        if non_embedding:
            n -= sum(p.numel() for p in self.model.embed.parameters())
            n -= sum(p.numel() for p in self.model.value_embed_tables.parameters())
        return n

    def __repr__(self) -> str:
        c = self.seed_config
        return (
            f"MorphSeedWrapper(d_model={c.d_model}, vocab_size={c.vocab_size}, "
            f"prelude={c.n_prelude}, core={c.n_core}, coda={c.n_coda}, "
            f"ternary={c.ternary}, embed_quant={c.embed_quant})"
        )


@ModelRegistry.register("morph_seed")
def create_morph_seed(
    vocab_size: int,
    device: str = "cuda",
    **kwargs,
) -> MorphSeedWrapper:
    """
    Factory for the MORPH seed model.

    Tolerates and ignores the TitanMAC kwargs train_olympiad.py always passes
    (n_layers, n_persistent, use_block_sparse, block_size, causal,
    attention_dropout, tie_weights, use_neural_memory, gradient_checkpointing,
    memory_*, titans_variant, segment_size, n_memory_tokens, n_memory_layers,
    d_memory, use_triton, enable_test_time_memory, ...). Any kwarg whose name
    matches a MorphSeedConfig field is mapped onto the config; everything else
    is dropped.

    Derived defaults when d_model deviates from the pinned 256 seed (the
    d=512 stall-response variant, tiny test dims):
      - channel_dims: pinned (128, 80, 48) scaled by d_model/256
      - d_ff: MORPH auto formula (8/3·d rounded to 64) — pass explicitly for
        any config that will be transplanted (auto breaks clone factors)
      - n_kv_heads: n_heads (MHA — matches both the 256 and 512 pins)
      - retention_heads: d_model // 128 (keeps GLA state dim 128, the cloud
        invariant), floored at 1

    Example:
        >>> model = ModelRegistry.create("morph_seed", vocab_size=4096, device="cuda")
    """
    field_names = {f.name for f in dataclass_fields(MorphSeedConfig)}
    recognized = {
        k: v for k, v in kwargs.items()
        if k in field_names and v is not None and k != "vocab_size"
    }

    d_model = recognized.get("d_model", 256)
    if d_model != 256:
        if "channel_dims" not in recognized:
            base = (128, 80, 48)
            if any((c * d_model) % 256 != 0 for c in base):
                raise ValueError(
                    f"cannot scale pinned channel_dims {base} to d_model={d_model} "
                    f"(needs d_model % 16 == 0) — pass channel_dims explicitly"
                )
            recognized["channel_dims"] = tuple(c * d_model // 256 for c in base)
        if "d_ff" not in recognized:
            recognized["d_ff"] = (d_model * 8 // 3 + 63) // 64 * 64
        if "retention_heads" not in recognized:
            recognized["retention_heads"] = max(1, d_model // 128)
    if "n_kv_heads" not in recognized:
        recognized["n_kv_heads"] = recognized.get("n_heads", 2)

    config = MorphSeedConfig(vocab_size=vocab_size, **recognized)
    return MorphSeedWrapper(config).to(device)
