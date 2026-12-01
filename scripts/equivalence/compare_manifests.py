#!/usr/bin/env python
"""Diff two equivalence manifests and fail loudly on any difference.

Exit code 0 means every stage digest matched. Exit code 1 means the change
under test altered curriculum output, model weights, or model logits.

Usage:
    ./.venv/bin/python scripts/equivalence/compare_manifests.py before.json after.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def compare_data(before: dict, after: dict, max_report: int) -> int:
    before_stages = before["stages"]
    after_stages = after["stages"]

    if before["params"] != after["params"]:
        print("PARAMS DIFFER — the two manifests are not comparable:")
        print(f"  before: {before['params']}")
        print(f"  after:  {after['params']}")
        return 1

    removed = sorted(set(before_stages) - set(after_stages))
    added = sorted(set(after_stages) - set(before_stages))
    changed: list[tuple[str, str, Any, Any]] = []
    generator_set_changed: list[str] = []

    for stage in sorted(set(before_stages) & set(after_stages)):
        lhs, rhs = before_stages[stage], after_stages[stage]
        for layer in sorted(set(lhs) | set(rhs)):
            left = lhs.get(layer, {})
            right = rhs.get(layer, {})
            if left.get("digest") != right.get("digest"):
                changed.append((stage, layer, left.get("digest"), right.get("digest")))
            if left.get("error") != right.get("error"):
                changed.append(
                    (stage, f"{layer}.error", left.get("error"), right.get("error"))
                )
            if left.get("generators") != right.get("generators"):
                generator_set_changed.append(stage)

    print(f"stages before: {len(before_stages)}   after: {len(after_stages)}")
    print(f"rollup before: {before.get('rollup')}")
    print(f"rollup after:  {after.get('rollup')}")

    if removed:
        print(f"\nSTAGES REMOVED ({len(removed)}):")
        for stage in removed[:max_report]:
            print(f"  {stage}")
    if added:
        print(f"\nSTAGES ADDED ({len(added)}):")
        for stage in added[:max_report]:
            print(f"  {stage}")
    if generator_set_changed:
        print(f"\nGENERATOR SET CHANGED ({len(generator_set_changed)} stages):")
        for stage in generator_set_changed[:max_report]:
            print(f"  {stage}")
            print(f"    before: {before_stages[stage]['generator']['generators']}")
            print(f"    after:  {after_stages[stage]['generator']['generators']}")
    if changed:
        print(f"\nDIGEST CHANGED ({len(changed)} stage-layers):")
        for stage, layer, left, right in changed[:max_report]:
            print(f"  {stage} [{layer}]")
            print(f"    before: {left}")
            print(f"    after:  {right}")
        if len(changed) > max_report:
            print(f"  ... and {len(changed) - max_report} more")

    if removed or added or changed or generator_set_changed:
        print("\nRESULT: NOT EQUIVALENT")
        return 1
    print("\nRESULT: EQUIVALENT — every stage digest and generator list matched")
    return 0


def compare_probe(before: dict, after: dict) -> int:
    fields = ["logits_sha256", "state_dict_sha256", "logits_shape", "logits_dtype",
              "tensor_count", "param_count", "global_step", "model_cfg_sha256"]
    bad = False
    for field in fields:
        left, right = before.get(field), after.get(field)
        mark = "ok " if left == right else "DIFF"
        if left != right:
            bad = True
        print(f"  [{mark}] {field}: {left} -> {right}")
    if before.get("device") != after.get("device"):
        print(
            f"\nWARNING: devices differ ({before.get('device')} vs {after.get('device')}). "
            "GPU logits route through Triton kernels and are not bit-comparable "
            "across architectures. Compare same-device runs only."
        )
    print("\nRESULT: NOT EQUIVALENT" if bad else "\nRESULT: EQUIVALENT")
    return 1 if bad else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--max-report", type=int, default=25)
    args = parser.parse_args()

    before, after = load(args.before), load(args.after)
    schema = before.get("schema", "")
    if schema != after.get("schema", ""):
        print(f"schema mismatch: {schema} vs {after.get('schema')}")
        return 1

    if schema.startswith("olympiad-equivalence/data"):
        return compare_data(before, after, args.max_report)
    if schema.startswith("olympiad-equivalence/probe"):
        return compare_probe(before, after)
    print(f"unknown schema: {schema}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
