"""Fail-closed validation for the nested MORPH seed -> base -> cloud family.

This module reads the same YAMLs used by the two training entrypoints, builds
their real ``MORPHConfig`` objects, and proves that the width-cloning algebra in
``clone_rules.py`` is legal for both growth targets.
"""
from __future__ import annotations

import argparse
from dataclasses import fields
from pathlib import Path
from typing import Any

from omegaconf import OmegaConf

from models.morph_seed.morph_seed_config import MorphSeedConfig

from .clone_rules import GrowthSpec


_IDENTICAL = (
    "vocab_size",
    "n_kv_heads",
    "n_prelude",
    "n_coda",
    "compression",
    "csa_compress_ratio",
    "hca_compress_ratio",
    "top_k",
    "window_size",
    "context_len",
    "retention_chunk",
    "hc_streams",
    "hc_tau",
    "hc_cayley_iters",
    "hc_cayley_alpha",
    "lorentz_fraction",
    "n_ve",
)


def _seed_config(path: Path) -> tuple[Any, Any]:
    doc = OmegaConf.load(path)
    raw = OmegaConf.to_container(doc.model, resolve=True)
    known = {field.name for field in fields(MorphSeedConfig)}
    unknown = sorted(set(raw) - known - {"n_layers"})
    if unknown:
        raise ValueError(f"seed model YAML has fields ignored by MorphSeedConfig: {unknown}")
    config = MorphSeedConfig(**{key: value for key, value in raw.items() if key in known})
    if int(raw["n_layers"]) != config.n_prelude + config.n_core + config.n_coda:
        raise ValueError("seed model.n_layers disagrees with prelude+core+coda")
    return config.to_morph_config(), doc


def _target_config(morph_root: Path, name: str) -> tuple[Any, Any]:
    # Import only after the caller supplies the MORPH checkout on PYTHONPATH.
    from morph.training.train import build_morph_config

    config_dir = morph_root / "morph" / "configs"
    base = OmegaConf.load(config_dir / "base.yaml")
    doc = base if name == "base" else OmegaConf.merge(
        base, OmegaConf.load(config_dir / f"{name}.yaml")
    )
    config = build_morph_config(doc)
    if int(doc.model.n_layers) != config.n_prelude + config.n_core + config.n_coda:
        raise ValueError(f"{name} model.n_layers disagrees with prelude+core+coda")
    return config, doc


def validate_growth(seed: Any, target: Any, target_name: str) -> GrowthSpec:
    """Validate one exact growth edge and return its executable GrowthSpec."""
    if target.d_model % seed.d_model:
        raise ValueError(f"{target_name}: d_model is not an integer multiple of seed")
    k = target.d_model // seed.d_model
    if k <= 1:
        raise ValueError(f"{target_name}: growth factor must be >1, got {k}")

    expected_scaled = {
        "d_ff": seed.d_ff * k,
        "n_heads": seed.n_heads * k,
        "retention_heads": seed.retention_heads * k,
        "channel_dims": tuple(value * k for value in seed.channel_dims),
    }
    for field, expected in expected_scaled.items():
        actual = getattr(target, field)
        if actual != expected:
            raise ValueError(
                f"{target_name}: {field}={actual!r}, expected exact x{k} value {expected!r}"
            )
    for field in _IDENTICAL:
        before, after = getattr(seed, field), getattr(target, field)
        if before != after:
            raise ValueError(
                f"{target_name}: {field} must remain identical, seed={before!r} target={after!r}"
            )
    if seed.n_core != 0 or target.n_core <= 0:
        raise ValueError(
            f"{target_name}: expected silent-core insertion from seed core=0, "
            f"got seed={seed.n_core} target={target.n_core}"
        )
    if seed.d_ff % 128 or target.d_ff % 128 or seed.d_model % 128 or target.d_model % 128:
        raise ValueError(f"{target_name}: d_model and d_ff must be 128-aligned for MORTAR")

    d_head = seed.d_model // (2 * seed.n_heads)
    target_d_head = target.d_model // (2 * target.n_heads)
    d_head_ret = seed.d_model // seed.retention_heads
    target_d_head_ret = target.d_model // target.retention_heads
    if d_head != target_d_head or d_head_ret != target_d_head_ret:
        raise ValueError(
            f"{target_name}: head widths changed: cca {d_head}->{target_d_head}, "
            f"retention {d_head_ret}->{target_d_head_ret}"
        )

    return GrowthSpec(
        k=k,
        k_heads=target.n_heads // seed.n_heads,
        k_kv=target.n_kv_heads // seed.n_kv_heads,
        k_ret=target.retention_heads // seed.retention_heads,
        d_head=d_head,
        d_head_ret=d_head_ret,
        n_streams=seed.hc_streams,
    )


def validate_family(seed_yaml: Path, morph_root: Path) -> dict[str, GrowthSpec]:
    seed, _ = _seed_config(seed_yaml)
    result: dict[str, GrowthSpec] = {}
    for target_name in ("base", "cloud"):
        target, _ = _target_config(morph_root, target_name)
        result[target_name] = validate_growth(seed, target, target_name)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed-yaml", type=Path, required=True)
    parser.add_argument("--morph-root", type=Path, required=True)
    args = parser.parse_args()
    specs = validate_family(args.seed_yaml.resolve(), args.morph_root.resolve())
    for target, spec in specs.items():
        print(
            f"{target}: PASS k={spec.k} heads={spec.k_heads} kv={spec.k_kv} "
            f"retention={spec.k_ret} d_head={spec.d_head} "
            f"d_head_ret={spec.d_head_ret}"
        )


if __name__ == "__main__":
    main()
