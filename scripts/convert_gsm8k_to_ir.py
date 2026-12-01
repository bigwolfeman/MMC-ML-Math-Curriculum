#!/usr/bin/env python3
"""Materialize GSM8K -> certified typed IR (PLAN.md build order #3).

Reads the HF GSM8K arrow cache directly (the repo's ``datasets`` is pinned against an
incompatible ``pyarrow``), lifts each row's ``<<calc>>`` chain into an ``IRRecord``,
CERTIFIES it, and writes ONLY certified records — incomplete/algebraic/ambiguous/rounded
chains are rejected, never patched with the gold answer. Splits are assigned by the
paraphrase-invariant base-problem key so no base problem straddles train/dev/test.

Output:
  <out>/gsm8k_ir.<split>.jsonl   one certified record per line (record_to_dict)
  <out>/report.json              yield + rejection taxonomy

Run:
  ./.venv/bin/python scripts/convert_gsm8k_to_ir.py --out data/ir/gsm8k
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import sys

import pyarrow as pa

_SRC = os.path.join(os.path.dirname(__file__), "..", "src")
if _SRC not in sys.path:
    sys.path.insert(0, os.path.abspath(_SRC))

from olympiad_data.ir import certify_ir  # noqa: E402
from olympiad_data.ir.convert_gsm8k import GSM8KConversionError, gsm8k_to_ir  # noqa: E402
from olympiad_data.ir.serialize import record_to_dict  # noqa: E402
from olympiad_data.ir.split import assign_split, base_problem_key, dag_shape_key  # noqa: E402

_CACHE = os.path.join(
    os.environ.get("HF_DATASETS_CACHE", os.path.expanduser("~/.cache/huggingface/datasets")),
    "gsm8k/main/0.0.0/740312add88f781978c0658806c59bc2815b9866")


#: Materialized by scripts/materialize_react.py. Row order matches the HF split
#: exactly (verified: index 1830 is the Chad-BBQ item in both), which matters
#: because problem_id is positional -- gsm8k_train_1830 must mean the same row
#: whichever source produced it.
_JSONL = os.path.join(
    os.path.dirname(__file__), "..", "data", "react_sources", "gsm8k_{split}.jsonl"
)


def _read_arrow(split: str):
    f = os.path.join(_CACHE, f"gsm8k-{split}.arrow")
    tbl = pa.ipc.open_stream(pa.memory_map(f, "r")).read_all()
    return tbl["question"].to_pylist(), tbl["answer"].to_pylist()


def _read_jsonl(split: str):
    path = os.path.abspath(_JSONL.format(split=split))
    questions, answers = [], []
    with open(path) as handle:
        for line in handle:
            row = json.loads(line)
            questions.append(row["question"])
            answers.append(row["solution"])
    return questions, answers


def _read_split(split: str):
    """Arrow cache first, materialized JSONL as the fallback.

    Not a silent fallback: which source was used is printed and lands in the
    report, because a positional problem_id is only meaningful if the row order
    is the one every earlier build saw.
    """

    try:
        rows = _read_arrow(split)
        print(f"source: HF arrow cache ({len(rows[0])} rows)", file=sys.stderr)
        return rows, "hf_arrow"
    except FileNotFoundError:
        rows = _read_jsonl(split)
        print(
            f"source: {_JSONL.format(split=split)} ({len(rows[0])} rows) "
            "-- HF arrow cache absent",
            file=sys.stderr,
        )
        return rows, "materialized_jsonl"


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/ir/gsm8k")
    ap.add_argument("--hf-split", default="train", choices=["train", "test"])
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    (qs, ans), source = _read_split(args.hf_split)
    n = len(qs)
    build_fail = collections.Counter()
    reject = collections.Counter()
    writers = {s: open(os.path.join(args.out, f"gsm8k_ir.{s}.jsonl"), "w")
               for s in ("train", "dev", "test")}
    certified = collections.Counter()
    dag_shapes: set[str] = set()
    relation_lengths = collections.Counter()
    literal_kinds = collections.Counter()
    literal_notes = collections.Counter()

    for i in range(n):
        pid = f"gsm8k_{args.hf_split}_{i}"
        try:
            rec = gsm8k_to_ir(qs[i], ans[i], pid)
        except GSM8KConversionError as e:
            build_fail[str(e).split(":")[0][:24]] += 1
            continue
        rep = certify_ir(rec)
        if not rep.accepted:
            for c in rep.checks:
                if not c.passed:
                    reject[c.id] += 1
            continue
        split = assign_split(base_problem_key(rec))
        writers[split].write(json.dumps(record_to_dict(rec)) + "\n")
        certified[split] += 1
        dag_shapes.add(dag_shape_key(rec))
        relation_lengths[len(rec.relations)] += 1
        for relation in rec.relations:
            for item in relation.literal_provenance:
                literal_kinds[item.provenance.kind.value] += 1
                literal_notes[item.provenance.note or item.provenance.text.casefold()] += 1

    for w in writers.values():
        w.close()

    total_cert = sum(certified.values())
    output_paths = {
        split: os.path.join(args.out, f"gsm8k_ir.{split}.jsonl")
        for split in ("train", "dev", "test")
    }
    report = {
        "hf_split": args.hf_split,
        "source": source,
        "total_rows": n,
        "certified": total_cert,
        "certified_rate": round(total_cert / n, 4) if n else 0.0,
        "certified_by_split": dict(certified),
        "build_fail": dict(build_fail),
        "reject_by_check": dict(reject),
        "unique_dag_shapes": len(dag_shapes),
        "relation_lengths": dict(sorted(relation_lengths.items())),
        "literal_provenance_kinds": dict(literal_kinds),
        "literal_provenance_notes": dict(literal_notes.most_common()),
        "output_sha256": {
            split: _sha256(path) for split, path in output_paths.items()
        },
    }
    with open(os.path.join(args.out, "report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
