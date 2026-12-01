"""Seed → target transplant: full function-preserving growth pipeline.

Pipeline (see .agents/notes/archived/ai-notes/07-01-2026/MORPH-Seed-Growth/Spec.md §5):

1. Load seed checkpoint (Olympiad trainer format or raw state_dict), strip
   torch parametrization key names (quant STE shadows are the live weights).
2. Width-clone every seed tensor via clone_rules (symmetric 1/sqrt(k)).
3. Vocab scatter: compact seed rows -> true full-vocab positions; unseen rows
   get small-norm init (no head bias exists in MORPH, so unseen-token logits
   sit near 0; gated by verify_transplant's unseen-mass check).
4. Build the target model (with its quant stack applied), start from ITS init,
   overlay the grown tensors, then SILENCE the inserted core:
     - every core block's HC proj.weight/.bias = 0  -> Cayley mixer == I exactly
     - attention W_up, MLP down, retention o_proj = 0 -> sublayer outputs == 0
       (exact zeros are quantizer-safe: ternary gamma clamps at 1e-8 -> q=0)
     - core x0_injects / value_embeds proj = 0 -> no per-iteration ctx injection
     - DiagonalInjection log_A=0 (A -> 0.9999 post-clamp), log_dt=-20
       (dt ~ 2e-9): identity to ~1e-4/iteration on the ctx channel — the one
       non-exact element (module cannot represent dt=0).
   Core input-side projections KEEP the target's random init: they receive
   nonzero gradients from step 0 and break the clone-copy symmetry of the
   duplicated width channels without any added noise.
5. Fresh bigram stays at target init (per-layer lambdas = 0 -> exactly silent).
6. Save {"model": state_dict, "step": 0, "next_step": 0} with the target's
   (parametrized) key names so MORPH's train.py resume path loads it directly.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import torch
from torch import Tensor

from olympiad_data.training.checkpoint_io import load_training_checkpoint

from .clone_rules import GrowthSpec, grow_state_dict

PARAM_KEY = re.compile(r"^(.*)\.parametrizations\.(\w+)\.original$")

# vocab-indexed tables (dim 0 = token id) that need compact->full row scatter
VOCAB_TABLES = (
    "embed.hybrid.euc_embed.weight",
    "embed.hybrid.lor_embed.space_embed.weight",
)
VOCAB_TABLE_PATTERNS = (re.compile(r"^value_embed_tables\.\d+\.weight$"),)


def strip_parametrization_keys(sd: dict[str, Tensor]) -> dict[str, Tensor]:
    """'X.parametrizations.weight.original' -> 'X.weight' (the smooth shadow is
    the live weight for cloning purposes)."""
    out = {}
    for k, v in sd.items():
        m = PARAM_KEY.match(k)
        out[f"{m.group(1)}.{m.group(2)}" if m else k] = v
    return out


def load_seed_state_dict(path: str | Path) -> dict[str, Tensor]:
    ckpt = load_training_checkpoint(path)
    for key in ("generator_state_dict", "model_state_dict", "model"):
        if isinstance(ckpt, dict) and key in ckpt:
            ckpt = ckpt[key]
            break
    if not isinstance(ckpt, dict):
        raise ValueError(f"unrecognized checkpoint structure at {path}")
    # drop harness prefixes (compiled '_orig_mod.' / DDP 'module.')
    ckpt = { re.sub(r"(^|\.)_orig_mod\.", r"\1", k).removeprefix("module."): v
             for k, v in ckpt.items() }
    return strip_parametrization_keys(ckpt)


def scatter_vocab_rows(t: Tensor, compact_to_full: np.ndarray, v_full: int,
                       unseen_std: float, gen: torch.Generator) -> Tensor:
    """[V_c, d] -> [V_full, d]: trained rows to their true ids, unseen rows
    small-norm random."""
    v_c, d = t.shape
    assert v_c == len(compact_to_full), (v_c, len(compact_to_full))
    out = torch.empty(v_full, d, dtype=t.dtype)
    out.normal_(0.0, unseen_std, generator=gen)
    out[torch.from_numpy(compact_to_full.astype(np.int64))] = t
    return out


def _core_silence_keys(n_prelude: int, n_core: int) -> list[re.Pattern]:
    """Key patterns to zero for the silent-core insertion."""
    pats = [
        r"^core\.\d+\.(mrr_attn|mrr_mlp)\.proj\.(weight|bias)$",
        r"^core\.\d+\.attention\._impl\.cca\.W_up\.weight$",
        r"^core\.\d+\.mlp\.\d+\.down\._cms\.weight$",
        r"^core\.\d+\.retention\.o_proj\.weight$",
    ]
    # core-layer x0/value-embed injection projections live at module level,
    # indexed by GLOBAL layer index np_ + i
    core_idx = "|".join(str(n_prelude + i) for i in range(n_core))
    pats.append(rf"^(x0_injects|value_embeds)\.({core_idx})\.proj\.weight$")
    return [re.compile(p) for p in pats]


def build_target_state_dict(
    seed_sd: dict[str, Tensor],
    spec: GrowthSpec,
    target_model: torch.nn.Module,
    *,
    n_prelude: int,
    n_core: int,
    compact_to_full: np.ndarray | None = None,
    v_full: int | None = None,
    unseen_std: float = 1e-4,
    seed_rng: int = 0,
) -> tuple[dict[str, Tensor], dict]:
    """Compose: target init  <-  grown seed tensors  <-  silence rules.

    target_model must already have its quant parametrizations applied (its
    state_dict keys define the output naming). Returns (state_dict, report).
    """
    grown, report = grow_state_dict(seed_sd, spec)

    # vocab scatter (after width growth so rows are already target-width)
    if compact_to_full is not None:
        assert v_full is not None
        gen = torch.Generator().manual_seed(seed_rng)
        for key in list(grown):
            if key in VOCAB_TABLES or any(p.match(key) for p in VOCAB_TABLE_PATTERNS):
                grown[key] = scatter_vocab_rows(
                    grown[key], compact_to_full, v_full, unseen_std, gen)
                report.setdefault("scattered", []).append(key)

    tgt_sd = {k: v.clone() for k, v in target_model.state_dict().items()}

    applied, ignored = [], []
    for plain_key, t in grown.items():
        for cand in (f"{plain_key}",
                     plain_key.replace(".weight",
                                       ".parametrizations.weight.original")):
            if cand in tgt_sd:
                if tgt_sd[cand].shape != t.shape:
                    raise ValueError(
                        f"shape mismatch at {cand}: grown {tuple(t.shape)} vs "
                        f"target {tuple(tgt_sd[cand].shape)}")
                tgt_sd[cand] = t.to(tgt_sd[cand].dtype)
                applied.append(cand)
                break
        else:
            ignored.append(plain_key)
    if ignored:
        raise KeyError(f"grown keys with no target slot: {ignored[:10]} ...")

    # silence the inserted core
    silenced = []
    silence = _core_silence_keys(n_prelude, n_core)
    for key in tgt_sd:
        plain = PARAM_KEY.sub(lambda m: f"{m.group(1)}.{m.group(2)}", key)
        if any(p.match(plain) for p in silence):
            tgt_sd[key] = torch.zeros_like(tgt_sd[key])
            silenced.append(key)
    # DiagonalInjection: as close to identity as the module can represent
    if "injection.log_A" in tgt_sd:
        tgt_sd["injection.log_A"] = torch.zeros_like(tgt_sd["injection.log_A"])
        tgt_sd["injection.log_dt"] = torch.full_like(
            tgt_sd["injection.log_dt"], -20.0)

    report["applied"] = applied
    report["silenced"] = silenced
    return tgt_sd, report


def main() -> None:
    """CLI. Configs are python dotted-path light: we import MORPHConfig and
    build both models here to keep the tool self-contained."""
    from morph.model.transformer import MORPHTransformer, MORPHConfig  # noqa
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed-ckpt", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--vocab-map", help="dir with compact_to_full.i32.npy")
    p.add_argument("--v-full", type=int, default=49169)
    p.add_argument("--unseen-std", type=float, default=1e-4)
    p.add_argument("--seed-config", required=True,
                   help="python file exporting seed_config() -> MORPHConfig")
    p.add_argument("--target-config", required=True,
                   help="python file exporting target_config() -> MORPHConfig "
                        "and apply_quant(model) -> model")
    args = p.parse_args()

    import importlib.util

    def _load(pathstr, name):
        spec_ = importlib.util.spec_from_file_location(name, pathstr)
        mod = importlib.util.module_from_spec(spec_)
        spec_.loader.exec_module(mod)
        return mod

    seed_mod = _load(args.seed_config, "seed_cfg_mod")
    tgt_mod = _load(args.target_config, "tgt_cfg_mod")
    seed_cfg = seed_mod.seed_config()
    tgt_cfg = tgt_mod.target_config()

    k = tgt_cfg.d_model // seed_cfg.d_model
    spec = GrowthSpec(
        k=k,
        k_heads=tgt_cfg.n_heads // seed_cfg.n_heads,
        k_kv=tgt_cfg.n_kv_heads // seed_cfg.n_kv_heads,
        k_ret=(tgt_cfg.retention_heads or tgt_cfg.n_heads)
              // (seed_cfg.retention_heads or seed_cfg.n_heads),
        d_head=seed_cfg.d_model // (2 * seed_cfg.n_heads),
        d_head_ret=seed_cfg.d_model
                   // (seed_cfg.retention_heads or seed_cfg.n_heads),
    )

    target = MORPHTransformer(tgt_cfg)
    if hasattr(tgt_mod, "apply_quant"):
        target = tgt_mod.apply_quant(target)

    c2f = None
    if args.vocab_map:
        c2f = np.load(Path(args.vocab_map) / "compact_to_full.i32.npy")

    seed_sd = load_seed_state_dict(args.seed_ckpt)
    tgt_sd, report = build_target_state_dict(
        seed_sd, spec, target,
        n_prelude=tgt_cfg.n_prelude, n_core=tgt_cfg.n_core,
        compact_to_full=c2f, v_full=args.v_full,
        unseen_std=args.unseen_std)

    torch.save({"model": tgt_sd, "step": 0, "next_step": 0}, args.out)
    print(f"transplant: {len(report['applied'])} tensors grown+applied, "
          f"{len(report['silenced'])} silenced, "
          f"{len(report.get('scattered', []))} vocab-scattered -> {args.out}")


if __name__ == "__main__":
    main()
