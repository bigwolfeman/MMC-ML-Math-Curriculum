#!/usr/bin/env python
"""Golden-hash manifest of the curriculum itself: definitions, graph, mixing.

``data_manifest.py`` proves the generators still emit the same problems. This
proves the curriculum around them is unchanged: what each stage declares, how
stages relate to each other, and how the sampler splits a batch between current
and review.

Three sections.

``stage_configs``
    Every field of every entry in ``ALL_STAGE_CONFIGS``.

``graph``
    For each stage: its numeric order, its previous stages, its full review set
    and its next stage. This is the lookback topology that decides what review
    a run pulls.

``mixing``
    A fixed-seed sequence of ``CurriculumSampler._select_category`` draws. This
    is the 70-30-0 split. It needs no shards, so it is fast and cannot be
    perturbed by shard readiness.

Usage:
    ./.venv/bin/python scripts/equivalence/curriculum_manifest.py --out before.json
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import random
import sys
import traceback
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from olympiad_data.curriculum.stages import ALL_STAGE_CONFIGS  # noqa: E402
from olympiad_data.datasets import curriculum_sampler as cs  # noqa: E402


def canon(value: Any) -> Any:
    if isinstance(value, float):
        return {"__float__": repr(value)}
    if isinstance(value, (str, int, bool)) or value is None:
        return value
    if isinstance(value, dict):
        return {str(k): canon(value[k]) for k in sorted(value, key=str)}
    if isinstance(value, (list, tuple)):
        return [canon(v) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted(canon(v) for v in value)
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return canon(dataclasses.asdict(value))
    if hasattr(value, "value"):
        return {"__enum__": str(value.value)}
    return {"__repr__": repr(value)}


def digest(payload: Any) -> str:
    blob = json.dumps(canon(payload), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def stage_config_section() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for stage in sorted(ALL_STAGE_CONFIGS, key=str):
        config = ALL_STAGE_CONFIGS[stage]
        try:
            out[str(stage)] = digest(config)
        except Exception:
            out[str(stage)] = "ERROR:" + traceback.format_exc().strip().splitlines()[-1][:120]
    return out


def graph_section() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for stage in sorted(ALL_STAGE_CONFIGS, key=str):
        record: dict[str, Any] = {}
        for name, function in (
            ("order", cs._get_stage_order),
            ("numeric", cs._stage_to_numeric),
            ("previous", cs._get_previous_stages),
            ("review_all", cs._get_all_review_stages),
            ("next", cs._get_next_stage),
        ):
            try:
                record[name] = canon(function(stage))
            except Exception:
                record[name] = "ERROR:" + traceback.format_exc().strip().splitlines()[-1][:120]
        out[str(stage)] = digest(record)
    return out


def mixing_section(draws: int, seed: int) -> dict[str, Any]:
    """Replicate _select_category without building a sampler.

    _select_category reads only self._rng, self._nlp_active, self._external_weight
    and self._effective_weights (curriculum_sampler.py:857-878). Rebuilding that
    arithmetic here would be a second implementation that could drift, so the
    real method is called against a stand-in object instead.
    """
    out: dict[str, Any] = {}
    for current_w, review_w, preview_w in (
        (0.70, 0.30, 0.00),
        (0.70, 0.20, 0.10),
        (1.00, 0.00, 0.00),
    ):
        stand_in = cs.CurriculumSampler.__new__(cs.CurriculumSampler)
        stand_in._rng = random.Random(seed)
        stand_in._nlp_active = False
        stand_in._external_weight = 0.0
        stand_in._external_category = "nlp"
        stand_in._effective_weights = (current_w, review_w, preview_w)
        sequence = [cs.CurriculumSampler._select_category(stand_in) for _ in range(draws)]
        counts: dict[str, int] = {}
        for item in sequence:
            counts[item] = counts.get(item, 0) + 1
        key = f"{current_w}/{review_w}/{preview_w}"
        out[key] = {
            "digest": hashlib.sha256("".join(sequence).encode()).hexdigest(),
            "counts": counts,
        }
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--draws", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=777)
    parser.add_argument("--label", default="")
    args = parser.parse_args()

    manifest = {
        "schema": "olympiad-equivalence/data/1",
        "label": args.label,
        "params": {"draws": args.draws, "seed": args.seed},
        "stages": {},
        "timings_ms": {},
    }

    configs = stage_config_section()
    graph = graph_section()
    mixing = mixing_section(args.draws, args.seed)

    for stage in sorted(set(configs) | set(graph), key=str):
        manifest["stages"][stage] = {
            "config": {"digest": configs.get(stage), "error": None},
            "graph": {"digest": graph.get(stage), "error": None},
        }
    for key, value in mixing.items():
        manifest["stages"][f"__mixing__{key}"] = {
            "mixing": {"digest": value["digest"], "error": None, "counts": value["counts"]}
        }

    rollup = hashlib.sha256()
    for stage in sorted(manifest["stages"], key=str):
        rollup.update(stage.encode())
        for layer in sorted(manifest["stages"][stage]):
            rollup.update(str(manifest["stages"][stage][layer]["digest"]).encode())
    manifest["rollup"] = rollup.hexdigest()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(manifest, indent=1, sort_keys=True, ensure_ascii=False))

    print(f"stage configs hashed: {len(configs)}")
    print(f"graph entries hashed: {len(graph)}")
    for key, value in mixing.items():
        print(f"mixing {key}: {value['counts']}")
    print(f"rollup: {manifest['rollup']}")
    print(f"written: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
