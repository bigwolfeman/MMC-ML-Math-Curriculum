"""Standalone MORPH-seed growth / NLP-forgetting experiment.

Takes a trained (compact-vocab) math seed CHECKPOINT — no curriculum training
pipeline — expands it function-preservingly to full vocab, then continue-pretrains
on OWT with a tunable fraction of math "look-back" replay. Measures how the seed's
math gen_em decays under general-text pretraining, and sweeps the replay fraction
to find the concentration that protects math.

This validates whether function-preserving growth + continued pretraining actually
works with this setup before we scale it or add pruning/compaction.

Reuses (all tested):
  - models.morph_seed.vocab_expand.expand_seed_checkpoint  (bit-exact vocab growth)
  - olympiad_data.datasets.nlp_source.NLPCorpusSource      (OWT stream)
  - olympiad_data.datasets.curriculum_sampler              (NLP+math mixing)
  - the full-vocab math generate→grade path (extract_answer_from_tags / compute_aime_accuracy)
"""

from __future__ import annotations

import os

# MORPH fused Triton paths break dynamo and aren't needed here; force eager.
os.environ.setdefault("DISABLE_FUSED_KERNELS", "1")

import sys
from typing import Dict, List, Optional, Tuple

import hydra
import torch
import torch.nn.functional as F
from omegaconf import DictConfig, OmegaConf

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))  # src on path

from models import ModelRegistry
from models.morph_seed.vocab_expand import expand_seed_checkpoint
from olympiad_data.datasets.nlp_source import NLPCorpusSource
# Import the same re-exports train_olympiad uses (avoids the two-MaskedTokenizer ambiguity).
from olympiad_data.datasets import (
    ShardManager,
    ShardConfig,
    CurriculumSampler,
    SamplerConfig,
    MaskedTokenizer,
    get_tier_for_stage,
)
from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.language import create_spinner
from olympiad_data.training.grading import (
    extract_answer_from_tags,
    extract_answer_from_minimal_format,
    compute_aime_accuracy,
)

# Minimal structural kwargs that reproduce each seed exactly (verified: bit-exact
# key/shape match + bit-exact logit equality after full-vocab expansion). Mirror
# configs/morph_seed_2x_d384.yaml and configs/morph_seed_512.yaml.
_COMMON_KW = dict(
    max_seq_len=512, window_size=256, dropout=0.0, n_prelude=4, n_coda=4, n_core=0,
    compression=2, retention=True, lorentz_fraction=0.25, bigram_hash_vocab=0,
    csa_top_k=256, csa_compress_ratio=8, hca_compress_ratio=256, ternary=True,
    ternary_scope="backbone", ternary_scale_group="tensor", embed_quant="int6",
    attn_proj_quant="off", use_kernels=False, compile_mode="off", seq_pad_multiple=256,
)
SEED_BUILD_KWARGS: Dict[str, dict] = {
    "d384": dict(d_model=384, n_heads=3, d_ff=1024, **_COMMON_KW),
    "d512": dict(d_model=512, n_heads=4, d_ff=1376, **_COMMON_KW),
    # d768 PRELUDE-ONLY (n_coda=0) Cayley-fix forgetting substrate (configs/morph_seed_768_prelude.yaml).
    # channel_dims [384,240,144] / retention_heads=6 auto-derive from d_model in the factory.
    # d_ff=2048 is 128-aligned (128×16) → unlike d512 (1376), this seed CAN carve/compact at 128-block.
    "d768": dict(d_model=768, n_heads=6, d_ff=2048, **{**_COMMON_KW, "n_coda": 0}),
}


# ── math full-vocab stack (curriculum tokenizer/shards WITHOUT CompactTokenizer) ──
def build_math_stack(cfg: DictConfig):
    """Full-vocab tokenizer + ShardManager (mirrors train_olympiad setup, no compact map)."""
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    formatter = ProblemFormatter(format_mode="structured")
    tok.add_special_tokens({"additional_special_tokens": formatter.get_special_tokens_list()})
    if "<|pad|>" in tok.get_vocab():
        tok.pad_token = "<|pad|>"
        tok.pad_token_id = tok.convert_tokens_to_ids("<|pad|>")
    elif tok.pad_token is None:
        tok.pad_token, tok.pad_token_id = tok.eos_token, tok.eos_token_id

    tier = get_tier_for_stage(int(cfg.math.current_stage))
    masked = MaskedTokenizer(tok, tier=tier)
    shard_manager = ShardManager(
        tokenizer=masked,
        word_spinner=create_spinner(seed=42),
        formatter=formatter,
        config=ShardConfig(max_seq_len=cfg.nlp.seq_len, prefetch_threshold=0.8, num_workers=2),
        seed=42,
    )
    return tok, shard_manager


def _find_cms(model):
    """All (name, CMSBlockLinear) inside the model's Mortar MLPs — the prunable layers."""
    from morph.model.layers.block_sparse import CMSBlockLinear
    return [(n, m) for n, m in model.named_modules() if isinstance(m, CMSBlockLinear)]


def calibrate_math_protection(model, math_sampler, cfg) -> Tuple[int, int]:
    """Build a math-saliency map (math-only batches) and protect the top-frac blocks.

    Runs calib_batches math-only fwd+bwd, accumulating a SEPARATE math_score_ema per
    CMS layer, then marks the top `protect_frac` 128x128 blocks (by math saliency) as
    protected so continued NLP pruning cannot drop them. protect_frac=0.0 → no protection
    (the ablation control). Returns (n_cms_layers, n_blocks_protected).
    """
    cms = _find_cms(model)
    model.train()
    for _ in range(int(cfg.prune.calib_batches)):
        batch = math_sampler.get_batch(int(cfg.train.batch_size))
        model.zero_grad(set_to_none=True)
        lm_loss(model, batch, cfg.device).backward()
        for _, layer in cms:
            layer.accumulate_math_scores()
    total = 0
    for _, layer in cms:
        total += int(layer.set_math_protection(
            float(cfg.prune.protect_frac), blocking=int(cfg.prune.blocking)))
    model.zero_grad(set_to_none=True)
    return len(cms), total


def build_model(cfg: DictConfig) -> torch.nn.Module:
    """Expand the compact seed checkpoint to a full-vocab model on the target device."""
    kw = SEED_BUILD_KWARGS[cfg.seed.variant]
    model, report = expand_seed_checkpoint(
        ckpt_path=cfg.seed.ckpt,
        build_kwargs=kw,
        vocab_map_dir=cfg.seed.vocab_map_dir,
        full_vocab_size=cfg.seed.full_vocab_size,
        compact_vocab_size=cfg.seed.compact_vocab_size,
        device="cpu",  # build/scatter on CPU, then move (avoids a transient full-GPU copy)
    )
    print(f"[grow] expanded seed: {report}")
    return model.to(cfg.device)


# ── free-running math gen_em (the honest metric; TF accuracy is a known crutch) ──
@torch.no_grad()
def _greedy_generate(model, prompt: torch.Tensor, max_new: int, eos_id: Optional[int]) -> torch.Tensor:
    """Simple O(T^2) greedy decode — fine for short math eval; no test-time state mutation."""
    ids = prompt
    for _ in range(max_new):
        logits = model(input_ids=ids)["logits"][:, -1, :]
        nxt = logits.argmax(dim=-1, keepdim=True)
        ids = torch.cat([ids, nxt], dim=1)
        if eos_id is not None and bool((nxt == eos_id).all()):
            break
    return ids


@torch.no_grad()
def math_gen_em(model, shard_manager, tokenizer, cfg: DictConfig) -> Dict[str, float]:
    """Free-running exact-match accuracy on held-out math at cfg.math.eval_stage."""
    was_training = model.training
    model.eval()
    stage = cfg.math.eval_stage
    shard_manager.ensure_stages([stage], float(cfg.math.difficulty))
    batch = shard_manager.get_batch(stage, int(cfg.eval.n_math_eval))
    input_ids = batch["input_ids"].to(cfg.device)
    labels = batch["labels"].to(cfg.device)
    attn = batch["attention_mask"]
    eos_id = getattr(shard_manager, "eos_token_id", tokenizer.eos_token_id)

    gen_texts, gold = [], []
    for i in range(input_ids.shape[0]):
        mask = labels[i] != -100
        prompt_len = int(mask.nonzero()[0].item()) if mask.any() else max(1, input_ids.shape[1] // 4)
        prompt_len = max(1, min(prompt_len, input_ids.shape[1] - 1))
        prompt = input_ids[i : i + 1, :prompt_len]
        out = _greedy_generate(model, prompt, int(cfg.eval.gen_max_tokens), eos_id)
        gen_texts.append(tokenizer.decode(out[0, prompt_len:].tolist()))

        gold_end = int(attn[i].sum().item())
        full_text = tokenizer.decode(input_ids[i, :gold_end].tolist())
        g = extract_answer_from_tags(full_text) or extract_answer_from_minimal_format(full_text) or ""
        gold.append(g)

    res = compute_aime_accuracy(generated_texts=gen_texts, gold_answers=gold, use_tags=True)
    if was_training:
        model.train()
    # compute_aime_accuracy returns a dict; normalize the headline field.
    em = float(res.get("accuracy", res.get("aime_accuracy", 0.0)))
    return {"math_gen_em": em, "n": len(gold)}


# ── loss (explicit CE with -100 masking; NLP rows fully supervised) ──────────────
def lm_loss(model, batch, device) -> torch.Tensor:
    input_ids = batch.input_ids.to(device)
    labels = batch.labels.to(device)
    with torch.autocast("cuda", dtype=torch.bfloat16, enabled=(device == "cuda")):
        logits = model(input_ids=input_ids)["logits"]
    V = logits.size(-1)
    # Do NOT .float() the whole logits tensor: at vocab 49k × B × T that fp32 copy
    # (+ its gradient) is the dominant memory cost. cross_entropy upcasts internally.
    shift_logits = logits[:, :-1, :].reshape(-1, V)
    shift_labels = labels[:, 1:].reshape(-1)
    return F.cross_entropy(shift_logits, shift_labels, ignore_index=-100)


def run_one(cfg: DictConfig, replay_pct: float, model, shard_manager, tokenizer, nlp_source):
    """One continue-pretrain run at a fixed math-replay fraction."""
    import wandb

    nlp_weight = 1.0 - float(replay_pct)
    sampler = CurriculumSampler(
        shard_manager,
        current_stage=int(cfg.math.current_stage),
        config=SamplerConfig(
            difficulty=float(cfg.math.difficulty),
            adaptive_weights=False,     # freeze mixing — no graduation in this phase
            disable_preview=True,
            nlp_source=nlp_source,
            nlp_weight=nlp_weight,
        ),
        seed=cfg.seed_rng,
    )
    sampler.warmup()

    # --- prune lifecycle: calibrate math protection (math-only saliency) + schedule ---
    schedule = None
    if cfg.prune.enabled:
        math_sampler = CurriculumSampler(
            shard_manager,
            current_stage=int(cfg.math.current_stage),
            config=SamplerConfig(
                difficulty=float(cfg.math.difficulty),
                adaptive_weights=False, disable_preview=True,
                nlp_source=None, nlp_weight=0.0,   # pure math for the saliency probe
            ),
            seed=cfg.seed_rng + 1,
        )
        math_sampler.warmup()
        n_cms, n_prot = calibrate_math_protection(model, math_sampler, cfg)
        print(f"[grow] math protection: {n_cms} CMS layers, {n_prot} blocks protected "
              f"(protect_frac={cfg.prune.protect_frac})", flush=True)
        cms_layers = _find_cms(model)  # for per-step grad freezing of protected tiles
        from morph.training.pruning import PruningSchedule
        schedule = PruningSchedule(
            prune_start=int(cfg.prune.prune_start),
            prune_interval=int(cfg.prune.prune_interval),
            prune_rate=float(cfg.prune.prune_rate),
            target_density=float(cfg.prune.target_density),
            compact_step=int(cfg.prune.compact_step),
            carve_blocking=int(cfg.prune.blocking),  # seed d_ff=1376 → 32-block (not 128)
            route_start=0,
        )

    full_cfg = OmegaConf.to_container(cfg, resolve=True)
    full_cfg["replay_pct"] = replay_pct
    full_cfg["nlp_weight"] = nlp_weight
    full_cfg["seed_build_kwargs"] = SEED_BUILD_KWARGS[cfg.seed.variant]
    _pname = (f"-prune{cfg.prune.target_density}-protect{cfg.prune.protect_frac}"
              f"{'-frozen' if cfg.prune.freeze_protected else ''}") if cfg.prune.enabled else ""
    run = wandb.init(
        project=cfg.wandb.project, entity=cfg.wandb.entity, mode=cfg.wandb.mode,
        tags=list(cfg.wandb.tags), config=full_cfg,
        name=f"grow-{cfg.seed.variant}-replay{replay_pct}{_pname}", reinit=True,
    )

    opt = torch.optim.AdamW(
        model.parameters(), lr=float(cfg.train.lr),
        betas=tuple(cfg.train.betas), weight_decay=float(cfg.train.weight_decay),
    )
    warmup = int(cfg.train.warmup_steps)

    def lr_at(step):
        if step < warmup:
            return float(cfg.train.lr) * (step + 1) / warmup
        return float(cfg.train.lr)

    if cfg.eval.eval_at_start:
        base = math_gen_em(model, shard_manager, tokenizer, cfg)
        print(f"[grow] replay={replay_pct} baseline math_gen_em={base['math_gen_em']:.3f}")
        wandb.log({"math_gen_em": base["math_gen_em"], "step": 0})

    model.train()
    for step in range(1, int(cfg.train.max_steps) + 1):
        for g in opt.param_groups:
            g["lr"] = lr_at(step)
        batch = sampler.get_batch(int(cfg.train.batch_size))
        loss = lm_loss(model, batch, cfg.device)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        # Pruning acts between backward and optimizer.step: accumulate training saliency,
        # drop lowest-saliency unprotected blocks, and keep dead tiles zeroed.
        if schedule is not None:
            pstats = schedule.step(model, step)
            if pstats:
                wandb.log({f"prune/{k.split('/')[-1]}": v for k, v in pstats.items()
                           if isinstance(v, (int, float))} | {"step": step})
            # Freeze protected math tiles: zero their grad AFTER scoring/pruning, BEFORE step.
            if cfg.prune.freeze_protected:
                for _n, _layer in cms_layers:
                    _layer.freeze_protected_grads()
        if cfg.train.grad_clip:
            torch.nn.utils.clip_grad_norm_(model.parameters(), float(cfg.train.grad_clip))
        opt.step()

        if step % int(cfg.train.log_every) == 0:
            wandb.log({
                "loss": float(loss.item()), "lr": lr_at(step),
                "nlp_count": batch.nlp_count, "math_count": batch.batch_size - batch.nlp_count,
                "step": step,
            })
        if step % int(cfg.eval.eval_every) == 0:
            r = math_gen_em(model, shard_manager, tokenizer, cfg)
            print(f"[grow] replay={replay_pct} step={step} math_gen_em={r['math_gen_em']:.3f} loss={loss.item():.3f}")
            wandb.log({"math_gen_em": r["math_gen_em"], "step": step})

    final = math_gen_em(model, shard_manager, tokenizer, cfg)
    wandb.log({"math_gen_em_final": final["math_gen_em"], "step": int(cfg.train.max_steps)})
    run.finish()
    return final["math_gen_em"]


@hydra.main(version_base=None, config_path="../configs", config_name="grow_nlp")
def main(cfg: DictConfig):
    torch.manual_seed(cfg.seed_rng)
    print(OmegaConf.to_yaml(cfg))

    tokenizer, shard_manager = build_math_stack(cfg)
    nlp_source = NLPCorpusSource(
        shard_dir=cfg.nlp.shard_dir, seq_len=int(cfg.nlp.seq_len),
        seed=cfg.seed_rng, vocab_size=int(cfg.seed.full_vocab_size),
    )

    results = {}
    for replay_pct in list(cfg.replay.fractions):  # 'fractions' avoids DictConfig.values() clash
        # Fresh expansion per sweep point so each run starts from the identical seed.
        model = build_model(cfg)
        em = run_one(cfg, float(replay_pct), model, shard_manager, tokenizer, nlp_source)
        results[float(replay_pct)] = em
        del model
        if cfg.device == "cuda":
            torch.cuda.empty_cache()
    print("[grow] SWEEP RESULTS (replay_pct -> final math_gen_em):")
    for k in sorted(results):
        print(f"    replay {k:<5} -> {results[k]:.3f}")


if __name__ == "__main__":
    main()
