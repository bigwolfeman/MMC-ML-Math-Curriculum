"""Shape diff: which GSM8K DAG shapes do our IR-native generators already emit?

Read-only audit. Produces the ranked worklist described in
``.agents/notes/archived/ai-notes/08-21-2026/NL-Curriculum-Phase/00-the-understanding.md``: every GSM8K
DAG shape, by frequency, flagged COVERED or GAP.

Run:  ./.venv/bin/python scripts/audit_shape_coverage.py [samples]

Baseline 2026-08-21 at 50,000 samples: GSM8K 2,162 distinct shapes; our
IR-native generators emit 8; 5 covered = 0.2%. Re-run after each generator
batch (task C5) and the coverage number must rise.

Scope caveat, stated up front: only ``word_problems.py::build_ir_problem``
emits IRRecords, so only it can be diffed by ``dag_shape_key``. Bands 12-84
emit ReasoningStep traces, not IR, so their shapes are not computable this way
and are NOT counted as coverage here.
"""

from __future__ import annotations

import collections
import json
import random
import sys

sys.path.insert(0, "src")

from olympiad_data.ir.expr import (
    expression_skeleton,
    free_variables,
    parse_expression,
)
from olympiad_data.ir.schema import IRRecord
from olympiad_data.ir.serialize import record_from_dict
from olympiad_data.ir.split import dag_shape_key

#: Worklist lands beside the phase doc so the doc's reference never dangles.
# Output goes to ignored/ , not into the frozen note archive: this script
# WRITES, and .agents/notes/archived/ is read-only history. The prose that
# explains the measurement lives at
# .agents/notes/archived/ai-notes/08-21-2026/NL-Curriculum-Phase/.
OUT_DIR = "ignored/shape-coverage"

GSM8K_SOURCES = (
    "data/ir/gsm8k_v3/gsm8k_ir.train.jsonl",
    "data/stage1_build/gsm8k_value_counterfactuals_v3.train.jsonl",
    "data/stage1_build/gsm8k_teacher_paraphrases_v3.train.jsonl",
)

SAMPLES = int(sys.argv[1]) if len(sys.argv) > 1 else 200_000


def skeleton(record: IRRecord) -> str:
    """The readable form of ``dag_shape_key`` — the worklist needs to be read."""

    trees = [parse_expression(rel.expression) for rel in record.relations]
    targets = {rel.target for rel in record.relations}
    name_map: dict[str, str] = {}
    for tree in trees:
        for name in free_variables(tree):
            if name not in name_map and name not in targets:
                name_map[name] = f"f{len(name_map)}"
    for fact in record.facts:
        name_map.setdefault(fact.name, f"f{len(name_map)}")
    target_map = {rel.target: f"r{i}" for i, rel in enumerate(record.relations)}
    rename = {**name_map, **target_map}
    body = "; ".join(
        f"{target_map[rel.target]}:={expression_skeleton(tree, rename)}"
        for rel, tree in zip(record.relations, trees)
    )
    return f"{body} | query={rename.get(record.query, record.query)}"


def main() -> None:
    # ---- 1. the GSM8K shape census -------------------------------------
    gsm_rows = collections.Counter()          # shape key -> row count
    gsm_base_rows = collections.Counter()     # shape key -> BASE row count
    gsm_text: dict[str, str] = {}
    gsm_depth: dict[str, int] = {}
    for source in GSM8K_SOURCES:
        is_base = source.endswith("gsm8k_ir.train.jsonl")
        for line in open(source):
            try:
                record = record_from_dict(json.loads(line))
            except Exception:
                continue
            key = dag_shape_key(record)
            gsm_rows[key] += 1
            if is_base:
                gsm_base_rows[key] += 1
            gsm_text.setdefault(key, skeleton(record))
            gsm_depth.setdefault(key, len(record.relations))

    print(f"GSM8K: {sum(gsm_rows.values())} rows, {len(gsm_rows)} distinct shapes")

    # ---- 2. what our IR-native generator emits --------------------------
    from olympiad_data.generators.word_problems import build_ir_problem

    ours = collections.Counter()
    ours_text: dict[str, str] = {}
    per_family = collections.defaultdict(set)
    rejected = 0
    rng = random.Random(20260821)
    for index in range(SAMPLES):
        try:
            surfaces = build_ir_problem(rng, f"diff_{index}")
        except Exception:
            rejected += 1
            continue
        for record in (surfaces.record, surfaces.alt):
            if record is None:
                continue
            key = dag_shape_key(record)
            ours[key] += 1
            ours_text.setdefault(key, skeleton(record))
            per_family[surfaces.family].add(key)
        if (index + 1) % 25_000 == 0:
            print(
                f"  sampled {index + 1}/{SAMPLES}, {len(ours)} distinct shapes so far",
                flush=True,
            )

    print(f"ours: {SAMPLES} draws, {len(ours)} distinct shapes, {rejected} build errors")

    # ---- 3. the diff ----------------------------------------------------
    covered = set(gsm_rows) & set(ours)
    gap = set(gsm_rows) - set(ours)
    ours_only = set(ours) - set(gsm_rows)

    total_rows = sum(gsm_rows.values())
    covered_rows = sum(gsm_rows[k] for k in covered)
    total_base = sum(gsm_base_rows.values())
    covered_base = sum(gsm_base_rows[k] for k in covered)

    print()
    print("=" * 66)
    print(f"GSM8K shapes COVERED by our generators : {len(covered)} / {len(gsm_rows)}"
          f"  ({len(covered)/len(gsm_rows):.1%})")
    print(f"GSM8K shapes we do NOT emit (GAP)      : {len(gap)}")
    print(f"shapes we emit that GSM8K never uses   : {len(ours_only)}")
    print()
    print(f"GSM8K ROWS covered (all sources)       : {covered_rows}/{total_rows}"
          f"  ({covered_rows/total_rows:.1%})")
    print(f"GSM8K BASE rows covered                : {covered_base}/{total_base}"
          f"  ({covered_base/total_base:.1%})")
    print("=" * 66)

    print()
    print("TOP 25 GAP SHAPES by GSM8K base-row frequency (the worklist head):")
    ranked = sorted(gap, key=lambda k: -gsm_base_rows[k])
    for key in ranked[:25]:
        print(f"  base={gsm_base_rows[key]:4d} all={gsm_rows[key]:5d} "
              f"d={gsm_depth[key]}  {gsm_text[key][:110]}")

    print()
    print("GAP by relation depth (base rows):")
    depth_gap = collections.Counter()
    depth_all = collections.Counter()
    for key in gsm_rows:
        depth_all[gsm_depth[key]] += gsm_base_rows[key]
        if key in gap:
            depth_gap[gsm_depth[key]] += gsm_base_rows[key]
    for depth in sorted(depth_all):
        total = depth_all[depth]
        missing = depth_gap[depth]
        share = f"{missing/total:.0%}" if total else "-"
        print(f"  depth {depth}: {missing:5d}/{total:5d} base rows uncovered ({share})")

    print()
    print("our IR families, distinct shapes each:")
    for family, keys in sorted(per_family.items(), key=lambda kv: -len(kv[1])):
        hit = len(keys & set(gsm_rows))
        print(f"  {family:34s} {len(keys):4d} shapes, {hit:3d} also in GSM8K")

    # ---- 4. the worklist file ------------------------------------------
    worklist = [
        {
            "shape_key": key,
            "skeleton": gsm_text[key],
            "relations": gsm_depth[key],
            "gsm8k_base_rows": gsm_base_rows[key],
            "gsm8k_all_rows": gsm_rows[key],
            "status": "covered" if key in covered else "gap",
        }
        for key in sorted(gsm_rows, key=lambda k: -gsm_base_rows[k])
    ]
    out = f"{OUT_DIR}/shape_worklist.json"
    json.dump(worklist, open(out, "w"), indent=1)
    print(f"\nworklist written: {out}  ({len(worklist)} shapes)")


if __name__ == "__main__":
    main()
