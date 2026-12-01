#!/usr/bin/env python3
"""Append controlled prompt wording to a compact vocab map.

Examples:
  PYTHONPATH=src .venv/bin/python scripts/extend_compact_vocab.py \
    --map data/vocab_map/v3 \
    --out-map data/vocab_map/v3_custom \
    --text "Custom instruction wording." \
    --reason "custom RL prompt wording"

  PYTHONPATH=src .venv/bin/python scripts/extend_compact_vocab.py \
    --map data/vocab_map/v3 \
    --out-map data/vocab_map/v3_custom \
    --text-file prompts.txt \
    --checkpoint checkpoints/morph_seed_512_math/final_step_618453_v3nlp.pt \
    --checkpoint-out checkpoints/morph_seed_512_math/final_step_618453_v3custom.pt
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from olympiad_data.vocab import build_augmented_tokenizer  # noqa: E402
from olympiad_data.vocab.compact_extend import (  # noqa: E402
    append_texts_to_vocab_map,
    expand_compact_checkpoint_vocab,
    missing_full_token_ids,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--map", required=True, help="Existing compact vocab map directory.")
    parser.add_argument("--out-map", required=True, help="Output compact vocab map directory.")
    parser.add_argument("--text", action="append", default=[], help="Prompt/control text to include. Repeatable.")
    parser.add_argument("--text-file", action="append", default=[], help="UTF-8 file with one prompt/control text per line.")
    parser.add_argument("--reason", default="controlled compact vocab prompt wording extension")
    parser.add_argument("--tokenizer", default="bigcode/starcoder2-15b")
    parser.add_argument("--format-mode", default="structured", choices=("structured", "minimal"))
    parser.add_argument("--dry-run", action="store_true", help="Report missing tokens without writing artifacts.")
    parser.add_argument("--checkpoint", default=None, help="Optional compact checkpoint to expand to the new V_c.")
    parser.add_argument("--checkpoint-out", default=None, help="Output checkpoint path when --checkpoint is set.")
    parser.add_argument("--state-key", default="generator_state_dict", help="State-dict key inside checkpoint.")
    parser.add_argument("--checkpoint-init", default="mean", choices=("mean", "zeros", "normal"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    texts = _load_texts(args.text, args.text_file)
    if not texts:
        raise SystemExit("No prompt text provided. Use --text or --text-file.")
    tokenizer, _formatter = build_augmented_tokenizer(
        tokenizer_name=args.tokenizer,
        format_mode=args.format_mode,
        verbose=False,
    )
    missing = missing_full_token_ids(tokenizer, args.map, texts)
    print(json.dumps(_missing_summary(tokenizer, missing), indent=2, sort_keys=True))
    if args.dry_run:
        return 0

    result = append_texts_to_vocab_map(
        tokenizer=tokenizer,
        map_dir=args.map,
        out_dir=args.out_map,
        texts=texts,
        reason=args.reason,
    )
    print(
        json.dumps(
            {
                "out_map": str(result.out_dir),
                "old_compact_vocab_size": result.old_compact_vocab_size,
                "new_compact_vocab_size": result.new_compact_vocab_size,
                "n_appended_tokens": len(result.appended),
            },
            indent=2,
            sort_keys=True,
        )
    )
    if args.checkpoint is not None:
        if args.checkpoint_out is None:
            raise SystemExit("--checkpoint-out is required when --checkpoint is set")
        ckpt = expand_compact_checkpoint_vocab(
            checkpoint_path=args.checkpoint,
            checkpoint_out=args.checkpoint_out,
            old_vocab_size=result.old_compact_vocab_size,
            new_vocab_size=result.new_compact_vocab_size,
            state_dict_key=args.state_key,
            init=args.checkpoint_init,
        )
        print(
            json.dumps(
                {
                    "checkpoint_out": str(ckpt.checkpoint_out),
                    "expanded_tables": list(ckpt.expanded_tables),
                    "skipped_leading_vocab_tensors": list(ckpt.skipped_leading_vocab_tensors),
                    "init": ckpt.init,
                },
                indent=2,
                sort_keys=True,
            )
        )
    return 0


def _load_texts(inline: list[str], files: list[str]) -> list[str]:
    texts = [text for text in inline if text]
    for path_text in files:
        path = Path(path_text)
        with path.open("r", encoding="utf-8") as handle:
            texts.extend(line.strip() for line in handle if line.strip() and not line.lstrip().startswith("#"))
    return texts


def _missing_summary(tokenizer, missing: tuple[int, ...]) -> dict[str, object]:
    return {
        "n_missing_tokens": len(missing),
        "missing_tokens": [
            {
                "full_id": int(full_id),
                "token": str(tokenizer.convert_ids_to_tokens(int(full_id))),
                "text": str(tokenizer.decode([int(full_id)])),
            }
            for full_id in missing
        ],
    }


if __name__ == "__main__":
    raise SystemExit(main())
