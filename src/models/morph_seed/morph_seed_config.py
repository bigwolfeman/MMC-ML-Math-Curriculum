"""
MorphSeedConfig — pinned seed architecture for the MORPH Seed Growth plan.

The defaults ARE the seed (Spec.md §1, .agents/notes/archived/ai-notes/07-01-2026/MORPH-Seed-Growth):
a 4-prelude + 4-coda, d=256 non-looped MORPH stack whose every dimension was
chosen so that seed × 8 = the cloud target (d=2048) exactly. Do not change a
default without re-deriving the clone factors in the spec.

`to_morph_config()` maps every field explicitly onto `morph.model.transformer
.MORPHConfig` — no implicit defaults are relied on for fields that matter to
the transplant (d_ff in particular: MORPH's auto formula gives 704 at d=256,
which does NOT clone to the cloud's 5504; the seed pins 688 = 5504/8).
"""

from dataclasses import dataclass, field
from typing import Optional, Tuple, TYPE_CHECKING

if TYPE_CHECKING:  # avoid importing morph at module load for type checkers only
    from morph.model.transformer import MORPHConfig


@dataclass
class MorphSeedConfig:
    """Pinned seed dims (Spec.md §1) — defaults ARE the seed."""

    # ── Core dims (all chosen so seed × 8 = cloud d=2048 exactly) ─────────
    d_model: int = 256
    d_ff: int = 688                # MUST be explicit; MORPH auto gives 704 (breaks ×8 clone)
    n_prelude: int = 4
    n_coda: int = 4
    n_core: int = 0                # non-looped seed; core is inserted silent at transplant
    channel_dims: Tuple[int, ...] = (128, 80, 48)   # must sum to d_model (hard assert)
    n_heads: int = 2
    n_kv_heads: int = 2            # MHA at seed scale; cloud is GQA (kv ×2 at transplant)
    compression: int = 2           # CCA channel compression → head_dim d/(C·H) = 64 (matches cloud)
    lorentz_fraction: float = 0.25

    # ── Value embeddings (token-value injection) ────────────────────────────
    # None → MORPH default min(3, n_prelude) = 3 tables at the first 3 prelude layers.
    # Set 0 to ablate (memorization-capacity study, 2026-07-03) or a smaller int.
    n_ve: Optional[int] = None

    # ── Bigram ─────────────────────────────────────────────────────────────
    # Bigram is DISABLED for the seed (MORPH supports bigram_hash_vocab=0 as of
    # the 2026-07-01 M2 patch). The grown target adds a fresh 49152-hash table
    # whose per-layer lambdas init at 0 — exactly silent insertion.
    bigram_hash_vocab: int = 0

    # ── Attention (seq-axis params match cloud so transplanted weights see
    #    the same pooling functions) ──────────────────────────────────────
    window_size: int = 256
    csa_compress_ratio: int = 8
    csa_top_k: int = 256           # ≥ n_blocks at seq≤2048 ⇒ CSA top-k is exhaustive at seed seqs
    hca_compress_ratio: int = 256
    d_indexer: int = 32
    conv_kernel: int = 4
    init_alpha: float = 0.1

    # ── Retention (GLA) ────────────────────────────────────────────────────
    retention: bool = True
    retention_heads: int = 2       # state dim d/rheads = 128 (matches cloud: 2048/16)
    retention_chunk: int = 128
    retention_gate_init: float = -6.0
    retention_carry: bool = True
    retention_gate_bias: float = 2.0

    # ── Sequence ───────────────────────────────────────────────────────────
    max_seq_len: int = 512
    seq_pad_multiple: int = 256    # pad batches so pooled streams (HCA m=256) see the whole seq
    # torch.compile mode for the TRAINING forward ("off" to disable).
    # Perf pit stop 2026-07-01 (5090, clean GPU, batch 64 x seq 256, 12M seed):
    # eager is GPU-busy-bound on ~8k unfused elementwise kernels (89.4ms GPU
    # busy of 90.8ms wall; cutlass GEMMs only ~14ms) — CUDA graphs alone gain
    # nothing; inductor FUSION is the lever. With the wrapper's
    # DISABLE_FUSED_KERNELS=1 (pure reference paths — MORPH's custom Triton
    # window kernel breaks dynamo with an fp64 operand): default=41.5ms,
    # max-autotune=29.8ms (2147 samples/s, 3.05x eager) at 4.8GiB peak (vs
    # 7.5GiB eager). One-time compile ~220s, amortized by the inductor cache.
    # generate()/free-running/eval always run eager (per-token shapes).
    compile_mode: str = "max-autotune"
    context_len: int = 0           # CoPE taper anchor; 0 → use max_seq_len
    pad_token_id: int = 0          # StarCoder2 <|endoftext|> (eos==pad in the Olympiad harness).
                                   # In-distribution eos padding matters: see wrapper padding note.

    # ── Vocab ──────────────────────────────────────────────────────────────
    vocab_size: int = 0            # filled from the (compact) tokenizer at build

    # ── Quant regime (matches base.yaml/cloud.yaml forward — mandatory for
    #    function-preserving transplant) ─────────────────────────────────────
    ternary: bool = True
    ternary_scope: str = "backbone"
    ternary_scale_group: str = "tensor"   # flips to "64" if the commutation test fails
    ternary_threshold: float = 0.5
    ternary_scale_mode: str = "symmetric"
    ternary_scale_dtype: str = "fp16"
    ternary_scale_clip_mult: float = 0.0
    embed_quant: str = "int6"             # per-row absmax STE on euclidean embed (+ bigram table)
    attn_proj_quant: str = "off"          # matches base.yaml; revisit if cloud enables int8

    # ── Kernels / loop bookkeeping ─────────────────────────────────────────
    use_kernels: bool = False      # eager first; NOTE: MORPHTransformer sets a process-global
                                   # force_eager flag from this at construction.
    # Non-looped seed: with n_core=0 these are inert; kept at 1 so n_core=1
    # runtime testing is a deterministic single iteration (poisson clamp(1,1)).
    mean_depth: int = 1
    max_depth: int = 1
    bptt_depth: int = 1
    ckpt_grad_iters: int = -1

    # ── Hyper-Connection residual (MORPH defaults; hc kernel follows use_kernels) ──
    hc_streams: int = 4
    hc_tau: float = 1.0
    hc_cayley_iters: int = 3
    hc_cayley_alpha: float = 0.1
    hc_init_gain: float = 0.1
    hc_use_kernel: Optional[bool] = None
    l2_persist: bool = False

    # ── Misc ───────────────────────────────────────────────────────────────
    dropout: float = 0.0
    ce_chunk_size: int = 1024      # unused while use_kernels=False (wrapper computes CE itself)
    retention_layers: Tuple[int, ...] = (1,)
    core_gain_clip: float = 0.0

    def __post_init__(self):
        self.channel_dims = tuple(self.channel_dims)
        self.retention_layers = tuple(self.retention_layers)
        if sum(self.channel_dims) != self.d_model:
            raise ValueError(
                f"channel_dims {self.channel_dims} must sum to d_model={self.d_model} "
                f"(got {sum(self.channel_dims)})"
            )
        if self.d_model % (self.compression * self.n_heads) != 0:
            raise ValueError(
                f"d_model={self.d_model} must be divisible by compression*n_heads="
                f"{self.compression * self.n_heads} (CCA head_dim constraint)"
            )
        if self.n_heads % self.n_kv_heads != 0:
            raise ValueError(
                f"n_heads={self.n_heads} must be divisible by n_kv_heads={self.n_kv_heads}"
            )
        if self.d_ff <= 0:
            raise ValueError(
                "d_ff must be explicit and positive — MORPH's auto formula (8/3·d, "
                "round 64) gives 704 at d=256, which breaks the ×8 clone (cloud pins 5504)."
            )
        if self.max_seq_len % self.seq_pad_multiple != 0:
            raise ValueError(
                f"max_seq_len={self.max_seq_len} must be a multiple of "
                f"seq_pad_multiple={self.seq_pad_multiple} — generation pads every "
                f"step and must never pad past the CoPE cache."
            )
        if self.retention and self.d_model % self.retention_heads != 0:
            raise ValueError(
                f"d_model={self.d_model} must be divisible by retention_heads="
                f"{self.retention_heads} (GLA head split)"
            )

    @property
    def head_dim(self) -> int:
        """CCA compressed head dim — must be 64 for head-duplication cloning."""
        return self.d_model // (self.compression * self.n_heads)

    @property
    def n_layers_total(self) -> int:
        return self.n_prelude + self.n_core + self.n_coda

    def to_morph_config(self) -> "MORPHConfig":
        """Explicit field-by-field map onto MORPHConfig.

        Every MORPHConfig field is set explicitly (even where our value equals
        the upstream default) so an upstream default change can never silently
        alter the seed architecture.
        """
        if self.vocab_size <= 0:
            raise ValueError(
                "vocab_size must be set (>0) before building the model — it is "
                "filled from the tokenizer at build time."
            )
        from morph.model.transformer import MORPHConfig

        return MORPHConfig(
            # core dims
            d_model=self.d_model,
            n_heads=self.n_heads,
            d_ff=self.d_ff,
            vocab_size=self.vocab_size,
            max_seq_len=self.max_seq_len,
            # sections / loop
            n_prelude=self.n_prelude,
            n_core=self.n_core,
            n_coda=self.n_coda,
            mean_depth=self.mean_depth,
            max_depth=self.max_depth,
            bptt_depth=self.bptt_depth,
            ckpt_grad_iters=self.ckpt_grad_iters,
            channel_dims=tuple(self.channel_dims),
            # attention
            compression=self.compression,
            n_kv_heads=self.n_kv_heads,
            csa_compress_ratio=self.csa_compress_ratio,
            hca_compress_ratio=self.hca_compress_ratio,
            top_k=self.csa_top_k,        # MORPH names the CSA top-k plainly "top_k"
            d_indexer=self.d_indexer,
            window_size=self.window_size,
            context_len=self.context_len or self.max_seq_len,
            conv_kernel=self.conv_kernel,
            init_alpha=self.init_alpha,
            # embeddings
            lorentz_fraction=self.lorentz_fraction,
            bigram_hash_vocab=self.bigram_hash_vocab,
            n_ve=self.n_ve,
            # LM head / kernels
            ce_chunk_size=self.ce_chunk_size,
            use_kernels=self.use_kernels,
            # hyper-connection residual
            hc_streams=self.hc_streams,
            hc_tau=self.hc_tau,
            hc_cayley_iters=self.hc_cayley_iters,
            hc_cayley_alpha=self.hc_cayley_alpha,
            hc_init_gain=self.hc_init_gain,
            hc_use_kernel=(
                self.use_kernels
                if self.hc_use_kernel is None
                else self.hc_use_kernel
            ),
            l2_persist=self.l2_persist,
            # retention (GLA)
            retention=self.retention,
            retention_layers=self.retention_layers,
            retention_heads=self.retention_heads,
            retention_chunk=self.retention_chunk,
            retention_gate_init=self.retention_gate_init,
            retention_carry=self.retention_carry,
            retention_gate_bias=self.retention_gate_bias,
            # training
            dropout=self.dropout,
            core_gain_clip=self.core_gain_clip,
        )
