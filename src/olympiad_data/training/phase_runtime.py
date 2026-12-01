"""Hydra runtime pieces of a phased curriculum (curriculum/phase_compose.py).

A curriculum config with a ``phases`` list is phased: no Stage 1, the schedule
comes from ``compose_phases``, the tool pool and the web-text source are
curriculum keys. ``hydra_runtime`` calls these functions; they hold every rule
that is specific to a phased curriculum so the legacy path stays as it was.

Curriculum keys read here:

``tool_pool: {dir, holdout_modulus, missing_stage}``
    The admitted pool every tool stage draws from. Flattened to
    ``tool_pool_dir``, ``tool_holdout_modulus``, ``tool_variant_missing_stage``
    and ``tool_variant_per_stage=True`` (the tool share is per stage, in each
    StageMix; the run-level ``tool_variant_fraction`` stays 0).
``web_text: {children: [...]}``
    The pretokenized web-text shards the recovery phase mixes in. Each child
    names ``tokenizer``: the tokenizer its ``meta.json`` must record, checked
    by the data preflight, because a shard of another tokenizer with the same
    vocabulary size passes the id-range check and trains on garbage.
"""
from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any, Dict, List, Mapping

__all__ = [
    "is_phased",
    "phased_flat_keys",
    "phased_schedule",
    "validate_phased_curriculum",
    "web_text_children",
    "web_text_preflight",
]

_WEB_CHILD_KEYS = {"name", "role", "path", "seed", "weight", "tokenizer"}


def is_phased(curriculum: Mapping[str, Any]) -> bool:
    return curriculum.get("phases") is not None


def web_text_children(curriculum: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """The curriculum's web-text children, validated (empty when none)."""
    block = curriculum.get("web_text")
    if block is None:
        return []
    children = block.get("children")
    if not isinstance(children, list) or not children:
        raise ValueError("curriculum.web_text.children must be a non-empty list")
    result = []
    for child in children:
        keys = set(child)
        if keys != _WEB_CHILD_KEYS:
            raise ValueError(
                f"web_text child {child.get('name')!r} must have exactly the keys "
                f"{sorted(_WEB_CHILD_KEYS)}, got {sorted(keys)}"
            )
        if not float(child["weight"]) > 0:
            raise ValueError(f"web_text child {child['name']!r} weight must be > 0")
        result.append(dict(child))
    return result


def validate_phased_curriculum(config: Mapping[str, Any]) -> None:
    """The rules a phased curriculum adds to validate_resolved_training_config."""
    curriculum = config["curriculum"]
    if curriculum.get("stage1") is not None:
        raise ValueError("a phased curriculum has no Stage 1: set curriculum.stage1 to null")
    if bool(config["eval"].get("enabled", False)):
        raise ValueError(
            "eval.enabled must be false for a phased curriculum: the milestone "
            "evaluator counts Stage 1 tokens and there is no Stage 1"
        )
    post = curriculum["post_stage1"]
    if float(post.get("tool_variant_fraction", 0.0) or 0.0) != 0.0 or post.get("tool_pool_dir"):
        raise ValueError(
            "a phased curriculum sets its tool pool in curriculum.tool_pool and the tool "
            "share per stage; post_stage1.tool_variant_fraction must be 0 and tool_pool_dir null"
        )
    web = web_text_children(curriculum)
    uses_web = any(float(p.get("web_text_pct", 0.0) or 0.0) > 0 for p in curriculum["phases"])
    if uses_web and not web:
        raise ValueError("a phase mixes web text but curriculum.web_text has no children")
    if web and config["data"].get("children"):
        raise ValueError(
            "a phased curriculum takes its web text from curriculum.web_text; "
            "data.children must be empty (one source, one place)"
        )


def phased_flat_keys(curriculum: Mapping[str, Any]) -> Dict[str, Any]:
    """Flat trainer keys a phased curriculum sets (see module docstring)."""
    flat: Dict[str, Any] = {}
    pool = curriculum.get("tool_pool")
    if pool is not None:
        flat["tool_pool_dir"] = str(pool["dir"])
        modulus = pool.get("holdout_modulus")
        flat["tool_holdout_modulus"] = None if modulus is None else int(modulus)
        flat["tool_variant_missing_stage"] = str(pool.get("missing_stage", "error"))
        flat["tool_variant_per_stage"] = True
        flat["tool_variant_fraction"] = 0.0
    web = web_text_children(curriculum)
    if web:
        # The mixture source weights children by stage1_weight at build and by
        # the post-Stage-1 profile per stage; a phased run has no Stage 1, so
        # both are the child weight. `tokenizer` is a preflight key only.
        flat["auxiliary_children"] = [
            {
                "name": child["name"],
                "role": child["role"],
                "path": child["path"],
                "seed": int(child["seed"]),
                "stage1_weight": float(child["weight"]),
                "post_stage1_weight": float(child["weight"]),
            }
            for child in web
        ]
    return flat


def phased_schedule(curriculum: Mapping[str, Any], *, config_root: Path) -> List[Dict[str, Any]]:
    """The composed stage dicts of a phased curriculum (no Stage 1)."""
    from olympiad_data.curriculum.phase_compose import compose_phases

    composition = compose_phases(curriculum, config_root=config_root)
    for phase, notes in composition.report.items():
        for note in notes:
            print(f"[schedule] phase {phase}: {note}")
    return deepcopy(composition.stages)


def web_text_preflight(curriculum: Mapping[str, Any], *, project_root: Path) -> List[str]:
    """Problems with the web-text shards (missing, or another tokenizer)."""
    problems = []
    for child in web_text_children(curriculum):
        path = (Path(project_root) / str(child["path"])).resolve()
        meta_path = path / "meta.json"
        if not meta_path.is_file():
            problems.append(f"{child['name']}: no shard at {path}")
            continue
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if meta.get("tokenizer") != child["tokenizer"]:
            problems.append(
                f"{child['name']}: {path} was tokenized with {meta.get('tokenizer')!r}, "
                f"the curriculum needs {child['tokenizer']!r}"
            )
    return problems
