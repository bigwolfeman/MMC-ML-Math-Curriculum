#!/usr/bin/env python3
"""Freeze the 256-prompt probe of the Spec 02 §2.4 identity gate.

Each prompt is one real curriculum record in the ``think_boxed`` format (the
text the SmolLM2 runs train on), drawn exactly as a training shard draws it
(``datasets.sample_draw``). Stages are the registered substages in numeric
order, evenly spaced to 256 picks; each pick uses sample seed ``SEED_BASE +
pick index``. A pick whose draw or render raises is recorded in the meta file
with its error and the next stage in order takes its place, so a skipped stage
is visible, never silent.

The gate encodes these texts with the BASE tokenizer (no added tokens), so the
record-token strings are ordinary text there and every id is one both the base
and the resized model can read.

Usage:
    CUDA_VISIBLE_DEVICES="" ./.venv/bin/python scripts/build_identity_gate_probe.py \\
        --out data/identity_gate/probe_v1.jsonl
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

N_PROMPTS = 256
SEED_BASE = 20260927
EOS = "<|endoftext|>"


def _stage_key(stage: str) -> tuple:
    return tuple(int(part) for part in stage.split("."))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--n", type=int, default=N_PROMPTS)
    args = parser.parse_args()

    import olympiad_data.generators  # noqa: F401  registers every generator
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.core.record_format import MODE_THINK_BOXED, RecordFormatConfig
    from olympiad_data.datasets.sample_draw import draw_sample
    from olympiad_data.generators.registry import GeneratorRegistry
    from olympiad_data.language import create_spinner

    stages = sorted(
        (s for s in GeneratorRegistry.list_stages() if isinstance(s, str) and s.replace(".", "").isdigit() and "." in s),
        key=_stage_key,
    )
    if len(stages) < args.n:
        raise SystemExit(f"only {len(stages)} registered substages for {args.n} prompts")
    formatter = ProblemFormatter(
        format_mode=MODE_THINK_BOXED, record_format=RecordFormatConfig(mode=MODE_THINK_BOXED).bind(EOS)
    )
    spinner = create_spinner(seed=0)
    step = len(stages) / args.n
    rows, skipped = [], []
    cursor = 0
    for pick in range(args.n):
        cursor = max(cursor, int(pick * step))
        while True:
            if cursor >= len(stages):
                raise SystemExit(f"ran out of stages at pick {pick}; skipped {len(skipped)}")
            stage = stages[cursor]
            cursor += 1
            seed = SEED_BASE + pick
            try:
                names = GeneratorRegistry.for_stage(stage, instantiate=False)
                if not names:
                    raise KeyError(f"no generator for stage {stage}")
                generator = GeneratorRegistry.get(names[0])
                _problem, spun = draw_sample(generator, spinner, stage=stage, difficulty=1.0, sample_seed=seed)
                text = formatter.format(spun).text
            except Exception as exc:  # recorded in the meta file, never dropped
                skipped.append({"stage": stage, "seed": seed, "error": f"{type(exc).__name__}: {exc}"[:300]})
                continue
            rows.append({"stage": stage, "seed": seed, "text": text})
            break

    args.out.parent.mkdir(parents=True, exist_ok=True)
    body = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    args.out.write_text(body, encoding="utf-8")
    meta = {
        "prompts": len(rows),
        "sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
        "seed_base": SEED_BASE,
        "registered_substages": len(stages),
        "record_format": "think_boxed, default tokens, EOS " + EOS,
        "skipped": skipped,
    }
    meta_path = args.out.with_suffix(".meta.json")
    meta_path.write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(rows)} prompts to {args.out} (sha256 {meta['sha256'][:16]}), skipped {len(skipped)}")
    for item in skipped:
        print(f"  skipped {item['stage']} seed {item['seed']}: {item['error']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
