"""Function-preserving width-cloning rules for MORPHTransformer state_dicts.

Scaling algebra (the whole module in four lines)
------------------------------------------------
Axes carry one of two semantics under growth by factor k:

* HIDDEN  (d_model-like): vectors become blocked duplicates scaled 1/sqrt(k)
  (``repeat_interleave`` — preserves every contiguous slice structure:
  channel_dims ctx slice, lorentz tail, stream blocks).
* VALUE   (head-latents, d_ff neurons, mixing coefficients): vectors become
  exact duplicates (per-copy values identical to the seed's). Required wherever
  a non-homogeneous nonlinearity or a dot-product-with-fixed-dim consumes the
  axis (softmax attention at fixed d_head, silu(gate)*up, Cayley coefficients).

For a linear W [out, in] the cloned tensor is the (out-dup x in-dup) blocked
duplication of W times a single uniform scalar

    s = sigma_out / (k_in * sigma_in),   sigma = 1/sqrt(k) for HIDDEN, 1 for VALUE,

where k_in is the duplication factor of the input axis. Uniform-per-tensor
scaling is what keeps per-tensor absmean ternary QAT exactly commuting with the
clone (proven in tests/growth/test_quantizer_phase0.py). RMSNorm gains carry the
1/sqrt(k) themselves (their input is VALUE-normalized regardless of scale, up to
the eps term — the only approximation in this file; eps=1e-6 against per-channel
mean-square ~1/k of O(1), quantified by the end-to-end gate).

Head axes: d_head is FIXED between seed and target (spec constraint), so head
growth is whole-head-block ``repeat_interleave``. GQA correctness with q-factor
kq and kv-factor kkv requires kq % kkv == 0 (then the standard n_rep grouping
automatically pairs every duplicated q-head with the duplicate of its seed
parent's kv head — derivation in .agents/notes/archived/ai-notes/07-01-2026/MORPH-Seed-Growth).

Everything here is pure tensor->tensor; vocab-row scatter, fresh-module
insertion (core blocks, bigram, DiagonalInjection neutralization) live in
transplant.py.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable

import torch
from torch import Tensor


# ---------------------------------------------------------------------------


def ri(t: Tensor, dim: int, k: int, block: int = 1) -> Tensor:
    """Blocked repeat_interleave: duplicate contiguous blocks of size `block`
    along `dim`, k times each. block=1 → per-element (channel) duplication;
    block=d_head → whole-head duplication."""
    if k == 1:
        return t
    if block == 1:
        return t.repeat_interleave(k, dim=dim)
    shape = list(t.shape)
    n = shape[dim]
    assert n % block == 0, f"dim {dim} size {n} not divisible by block {block}"
    unflat = t.unflatten(dim, (n // block, block))
    out = unflat.repeat_interleave(k, dim=dim)
    return out.flatten(dim, dim + 1)


@dataclass
class GrowthSpec:
    """Duplication factors and block sizes for one seed→target growth."""
    k: int                    # d_model factor (also d_ff and stream-channel factor)
    k_heads: int              # attention q-head factor (= k when d_head fixed)
    k_kv: int                 # attention kv-head factor
    k_ret: int                # retention (GLA) head factor
    d_head: int               # seed = target attention head dim (fixed)
    d_head_ret: int           # seed = target GLA head dim (fixed, = seed_d/seed_ret_heads)
    n_streams: int = 4        # HC streams (fixed)

    def __post_init__(self):
        assert self.k_heads % self.k_kv == 0, (
            f"GQA clone requires q-head factor ({self.k_heads}) divisible by "
            f"kv factor ({self.k_kv})")

    @property
    def s_hh(self) -> float:      # HIDDEN → HIDDEN
        return 1.0 / self.k

    @property
    def s_hv(self) -> float:      # HIDDEN in → VALUE out
        return 1.0 / self.k ** 0.5

    @property
    def s_vh(self) -> float:      # VALUE in (k_in = k) → HIDDEN out
        return 1.0 / self.k ** 1.5


# Each rule: (regex on state_dict key, fn(tensor, spec) -> tensor).
# Rules are checked in order; first match wins. Every key must match exactly one
# rule or be in SKIP_FRESH (validated by grow_state_dict).

def _gate_up(t: Tensor, s: GrowthSpec) -> Tensor:
    """SwiGLU fused gate_up [2*ff, d]: two stacked ff halves. Duplicate neurons
    within EACH half independently (VALUE), duplicate input channels (HIDDEN)."""
    two_ff = t.shape[0]
    halves = t.unflatten(0, (2, two_ff // 2))          # [2, ff, d]
    halves = ri(halves, 1, s.k)                        # dup neurons per half
    halves = ri(halves, 2, s.k)                        # dup input channels
    return halves.flatten(0, 1) * s.s_hv


def _down(t: Tensor, s: GrowthSpec) -> Tensor:
    """SwiGLU down [d, ff]: HIDDEN out of VALUE-duplicated neurons (k_in = k)."""
    return ri(ri(t, 0, s.k), 1, s.k) * s.s_vh


def _rules() -> list[tuple[re.Pattern, Callable[[Tensor, GrowthSpec], Tensor]]]:
    R: list[tuple[str, Callable[[Tensor, GrowthSpec], Tensor]]] = [
        # ── attention (CCA base) ─────────────────────────────────────────
        # W_down_q [Hq*dh, d]: out whole-head dup, in channel dup; VALUE out.
        (r".*\.cca\.W_down_q\.weight$",
         lambda t, s: ri(ri(t, 0, s.k_heads, s.d_head), 1, s.k) * s.s_hv),
        (r".*\.cca\.W_down_k\.weight$",
         lambda t, s: ri(ri(t, 0, s.k_kv, s.d_head), 1, s.k) * s.s_hv),
        # value-shift: the prologue assembles v = cat(v_curr, v_prev, -1)
        # .reshape(B,S,Hkv,D)  (fused_cca_prologue.py:18) — the flat curr vector
        # is consumed in PAIRS of half-blocks per v-slot, so the duplication
        # unit on W_v rows is a full d_head block (one slot's worth), not a
        # d_head//2 half. Requires an even seed n_kv_heads (asserted in
        # GrowthSpec via d_head blocking feasibility at load time).
        (r".*\.cca\.W_v_(curr|prev)\.weight$",
         lambda t, s: ri(ri(t, 0, s.k_kv, s.d_head), 1, s.k) * s.s_hv),
        # W_up [d, Hq*dh]: HIDDEN out, VALUE in with k_in = k_heads
        (r".*\.cca\.W_up\.weight$",
         lambda t, s: ri(ri(t, 0, s.k), 1, s.k_heads, s.d_head)
                      * (s.s_hv / s.k_heads)),
        # causal convs on value-latents: whole-head block dup, kernels copied
        (r".*\.cca\.conv_q_(dw|gp)\.weight$",
         lambda t, s: ri(t, 0, s.k_heads, s.d_head)),
        (r".*\.cca\.conv_k_(dw|gp)\.weight$",
         lambda t, s: ri(t, 0, s.k_kv, s.d_head)),
        # per-d_head norms: fixed dim, exact copy
        (r".*\.cca\.(q_norm|k_norm)\.weight$", lambda t, s: t),
        # per-head scalars: duplicate values
        (r".*\.cca\.temp$",        lambda t, s: ri(t, 0, s.k_kv)),
        (r".*\.cca\.alpha$",       lambda t, s: ri(t, 0, s.k_heads)),
        (r".*\.cca\.sink_logits$", lambda t, s: ri(t, 0, s.k_heads)),
        # gate MLP: hidden layer VALUE-dup; output rows are per-head PAIRS
        # (reshape (B,S,H,2) at attention.py:460 → block=2 on the head axis)
        (r".*\.cca\.gate\.0\.weight$",
         lambda t, s: ri(ri(t, 0, s.k), 1, s.k) * s.s_hv),
        (r".*\.cca\.gate\.2\.weight$",
         lambda t, s: ri(ri(t, 0, s.k_heads, 2), 1, s.k) * s.s_hh),
        # ── CSA/HCA compressors + indexer: fixed-width outputs (d_head /
        # d_indexer are seed==target), only the d_model input grows.
        (r".*\.(compressor|indexer\.compressor)\.W_(aKV|aZ|bKV|bZ)\.weight$",
         lambda t, s: ri(t, 1, s.k) * s.s_hv),
        (r".*\.(compressor|indexer\.compressor)\.B_(a|b)$", lambda t, s: t),
        (r".*\.indexer\.W_IQ\.weight$", lambda t, s: ri(t, 1, s.k) * s.s_hv),
        (r".*\.comp_norm\.weight$", lambda t, s: t),
        # ── SwiGLU MLP (MortarLinear/_cms) ───────────────────────────────
        (r".*\.mlp\.\d+\.gate_up\._cms\.weight$", _gate_up),
        (r".*\.mlp\.\d+\.down\._cms\.weight$", _down),
        # ── HyperConnection fused proj [3n², n·d] (+bias) ────────────────
        # Output: 3n² mixing coefficients (VALUE, count fixed). Input: n stream
        # blocks of d — dup channels within each block. The forward divides by
        # rms(x_flat) which scales by 1/sqrt(k) under the HIDDEN convention, so
        # s = sigma_out/(k_in*sigma_in) * (1/sqrt(k))^-1... net: weight 1/k,
        # bias 1/sqrt(k) (bias is divided by rms too). Derivation in Ai-notes.
        (r".*\.(mrr_attn|mrr_mlp)\.proj\.weight$",
         lambda t, s: ri(t.unflatten(1, (s.n_streams, t.shape[1] // s.n_streams)),
                         2, s.k).flatten(1, 2) * s.s_hh),
        (r".*\.(mrr_attn|mrr_mlp)\.proj\.bias$",
         lambda t, s: t * s.s_hv),
        # ── RMSNorms on d_model: gains carry the 1/sqrt(k) ───────────────
        (r".*\.(norm_attn|norm_mlp|norm_ret)\.weight$",
         lambda t, s: ri(t, 0, s.k) * s.s_hv),
        (r"^(final_norm|input_norm)\.weight$",
         lambda t, s: ri(t, 0, s.k) * s.s_hv),
        # ── GLA retention ────────────────────────────────────────────────
        # q/k/v/g/r_proj [d, d]: out is (H_ret, dh_ret) whole-head dup (VALUE),
        # in is channel dup (HIDDEN).
        (r".*\.retention\.(q|k|v|g|r)_proj\.weight$",
         lambda t, s: ri(ri(t, 0, s.k_ret, s.d_head_ret), 1, s.k) * s.s_hv),
        # o_proj [d, d]: HIDDEN out, VALUE in (head-block dup, k_in = k_ret)
        (r".*\.retention\.o_proj\.weight$",
         lambda t, s: ri(ri(t, 0, s.k), 1, s.k_ret, s.d_head_ret)
                      * (s.s_hv / s.k_ret)),
        # per-(head,dh) params on VALUE-copied channels: block dup, no scale
        (r".*\.retention\.(gate_bias|gn\.weight|gn\.bias)$",
         lambda t, s: ri(t, 0, s.k_ret, s.d_head_ret)),
        (r".*\.ret_gate$", lambda t, s: t),
        # ── embeddings (width only; vocab scatter is transplant's job) ───
        (r"^embed\.hybrid\.euc_embed\.weight$",
         lambda t, s: ri(t, 1, s.k) * s.s_hv),
        # Lorentz: 1/sqrt(k) column dup preserves per-token ||space||² exactly
        # → hyperboloid time coord and acosh coefficient unchanged.
        (r"^embed\.hybrid\.lor_embed\.space_embed\.weight$",
         lambda t, s: ri(t, 1, s.k) * s.s_hv),
        # ── LM head mixer ────────────────────────────────────────────────
        (r"^lm_mixer\.channel_scales$", lambda t, s: t),
        (r"^lm_mixer\.mix\.weight$",
         lambda t, s: ri(ri(t, 0, s.k), 1, s.k) * s.s_hh),
        # ── channel injections (ctx slice) ───────────────────────────────
        (r"^(x0_injects|value_embeds)\.\d+\.proj\.weight$",
         lambda t, s: ri(ri(t, 0, s.k), 1, s.k) * s.s_hh),
        (r"^(x0_injects|value_embeds)\.\d+\.log_scale$", lambda t, s: t),
        (r"^value_embed_tables\.\d+\.weight$",
         lambda t, s: ri(t, 1, s.k) * s.s_hv),
        # ── DiagonalInjection: elementwise on preserved ctx channels ─────
        (r"^injection\.log_(A|dt)$", lambda t, s: ri(t, 0, s.k)),
    ]
    return [(re.compile(p), f) for p, f in R]


# CMS pruning-schedule state: NOT function weights. The target model starts its
# own dense→prune lifecycle; keep the target's fresh init (mask=ones on the
# target tile grid, score ema=0).
SKIP_FRESH = re.compile(r".*\._cms\.(_prune_mask|block_score_ema|math_score_ema)$")


def grow_state_dict(seed_sd: dict[str, Tensor], spec: GrowthSpec,
                    strict: bool = True) -> tuple[dict[str, Tensor], dict]:
    """Apply the clone rules to every entry of a seed MORPHTransformer
    state_dict. Returns (grown_sd, report). Keys in SKIP_FRESH are omitted
    (load with strict=False into the target, or merge with the target's init).

    strict=True → raise if any key matches no rule (unknown keys are exactly
    how silent function-preservation bugs happen).
    """
    rules = _rules()
    out: dict[str, Tensor] = {}
    report = {"grown": [], "skipped": [], "unmatched": []}
    for key, t in seed_sd.items():
        if SKIP_FRESH.match(key):
            report["skipped"].append(key)
            continue
        for pat, fn in rules:
            if pat.match(key):
                out[key] = fn(t.float(), spec).to(t.dtype)
                report["grown"].append(key)
                break
        else:
            report["unmatched"].append(key)
    if strict and report["unmatched"]:
        raise KeyError(
            "clone_rules: no rule matched these state_dict keys "
            f"({len(report['unmatched'])}): {report['unmatched'][:10]} ...")
    return out, report
