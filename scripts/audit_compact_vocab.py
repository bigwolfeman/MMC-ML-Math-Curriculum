#!/usr/bin/env python3
"""Audit generated curriculum text against a compact vocab map.

The compact tokenizer intentionally raises on unmapped full-vocab ids. This
script runs the same generation/formatting/tokenization surface used by the
map builder with the base tokenizer, then reports any observed ids missing from
the compact map. Use it before long training runs or after generator wording
changes.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "src"))

from olympiad_data.core.constants import DEFAULT_GENERATION_DIFFICULTY  # noqa: E402
from olympiad_data.datasets.shard_manager import ShardConfig, ShardManager  # noqa: E402
from olympiad_data.language import create_spinner  # noqa: E402
from olympiad_data.vocab import build_augmented_tokenizer, load_vocab_map  # noqa: E402

from scripts.build_vocab_map import enumerate_stage_ids  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--map", default="data/vocab_map/v3", help="Compact vocab map directory.")
    parser.add_argument(
        "--stages",
        default=None,
        help="Comma-separated stage ids, or parent ranges like 5-12. Default: all current stages/substages.",
    )
    parser.add_argument("-n", "--samples-per-stage", type=int, default=80)
    parser.add_argument("--seed", type=int, default=123)
    parser.add_argument("--tokenizer", default="bigcode/starcoder2-15b")
    parser.add_argument("--format-mode", default="structured", choices=("structured", "minimal"))
    parser.add_argument("--max-seq-len", type=int, default=4096)
    parser.add_argument("--generation-workers", type=int, default=8)
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON only.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    tokenizer, formatter = build_augmented_tokenizer(
        tokenizer_name=args.tokenizer,
        format_mode=args.format_mode,
        verbose=not args.json,
    )
    vocab_map = load_vocab_map(args.map)
    manager = ShardManager(
        tokenizer=tokenizer,
        word_spinner=create_spinner(seed=args.seed),
        formatter=formatter,
        config=ShardConfig(
            shard_size=args.samples_per_stage,
            max_seq_len=args.max_seq_len,
            generation_workers=args.generation_workers,
        ),
        seed=args.seed,
    )

    stage_ids = _selected_stage_ids(args.stages)
    missing_by_stage: dict[str, list[int]] = {}
    failed_stages: dict[str, str] = {}
    scanned_docs = 0

    for stage in stage_ids:
        key = str(stage)
        try:
            shard = manager._generate_shard(stage, DEFAULT_GENERATION_DIFFICULTY)
        except RuntimeError as exc:
            if "No generators registered" in str(exc):
                continue
            failed_stages[key] = str(exc)
            continue
        except Exception as exc:  # keep the audit complete across independent stages
            failed_stages[key] = f"{type(exc).__name__}: {exc}"
            continue

        ids = shard.input_ids[shard.attention_mask.bool()].detach().cpu().numpy().reshape(-1)
        bad = ids[vocab_map.full_to_compact[ids] < 0]
        scanned_docs += len(shard)
        if bad.size:
            missing_by_stage[key] = sorted({int(token_id) for token_id in bad.tolist()})

    missing_ids = sorted({token_id for ids in missing_by_stage.values() for token_id in ids})
    report: dict[str, Any] = {
        "map": str(args.map),
        "compact_vocab_size": vocab_map.compact_size,
        "samples_per_stage": args.samples_per_stage,
        "seed": args.seed,
        "n_stage_ids_requested": len(stage_ids),
        "scanned_docs": scanned_docs,
        "failed_stages": failed_stages,
        "n_missing_tokens": len(missing_ids),
        "missing_tokens": [
            {
                "full_id": int(full_id),
                "token": str(tokenizer.convert_ids_to_tokens(int(full_id))),
                "text": str(tokenizer.decode([int(full_id)])),
            }
            for full_id in missing_ids
        ],
        "missing_by_stage": {
            stage: [
                {
                    "full_id": int(full_id),
                    "token": str(tokenizer.convert_ids_to_tokens(int(full_id))),
                    "text": str(tokenizer.decode([int(full_id)])),
                }
                for full_id in ids
            ]
            for stage, ids in missing_by_stage.items()
        },
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 1 if missing_ids or failed_stages else 0


def _selected_stage_ids(spec: str | None) -> list[Any]:
    stage_ids = enumerate_stage_ids(None)
    if not spec:
        return stage_ids

    wanted_exact: set[str] = set()
    wanted_parent_ranges: list[tuple[int, int]] = []
    for part in spec.split(","):
        item = part.strip()
        if not item:
            continue
        if "-" in item and all(piece.strip().isdigit() for piece in item.split("-", 1)):
            lo_text, hi_text = item.split("-", 1)
            lo, hi = int(lo_text), int(hi_text)
            if lo > hi:
                lo, hi = hi, lo
            wanted_parent_ranges.append((lo, hi))
        else:
            wanted_exact.add(item)

    selected = []
    for stage in stage_ids:
        text = str(stage)
        parent = int(text.split(".", 1)[0]) if text.split(".", 1)[0].isdigit() else None
        if text in wanted_exact or any(parent is not None and lo <= parent <= hi for lo, hi in wanted_parent_ranges):
            selected.append(stage)
    return selected


if __name__ == "__main__":
    raise SystemExit(main())
