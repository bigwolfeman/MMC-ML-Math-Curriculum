#!/usr/bin/env python3
"""
Export CERTIFIED typed-IR paired views as MORPH pretokenized shards.

For each certified IRRecord (PLAN.md item 4/5), emits the synchronized view
documents from ``olympiad_data.ir.views`` and tokenizes them with the
augmented StarCoder2 tokenizer (49,169 ids) into the MORPH ``_Source`` format
(tokens.u16.bin + doc_offsets.i64.npy + doc_lens.i32.npy + meta.json).

Sources:
  --source wp      infinite synthetic word problems, IR-NATIVE emission
                   (word_problems.build_ir_problem -> certify_ir); each record
                   yields 5 view docs (natural / natural_alt / explanation /
                   formal / direct).
  --source gsm8k   pre-converted certified IR jsonl (data/ir/gsm8k); each
                   record yields 4 view docs (no alternate surface exists —
                   the DGX teacher-paraphrase pipeline is not built).

Every record passes through ``certify_ir`` at export time (fail-closed);
reject reasons are counted into meta.json. A parallel ANSWER-ONLY control
shard (same questions, same answers, zero reasoning tokens) is written in the
same pass with --answer-only-out, for the trace-uplift shadow arm.

A disjoint eval holdout (natural-view records with doc index >= 1e9 for wp;
the dev split for gsm8k) is written one level above the main shard as
eval_holdout.jsonl, compatible with scripts/eval_math_checkpoint.py.

Usage:
    ./.venv/bin/python scripts/export_ir_views_shards.py \
        --source wp --n-records 400000 --eval-holdout 1000 \
        --out data/morph_shards/wp_ir_views_v1/wp_ir_views \
        --answer-only-out data/morph_shards/wp_ir_answeronly_v1/wp_ir_answeronly

    ./.venv/bin/python scripts/export_ir_views_shards.py \
        --source gsm8k --ir-jsonl data/ir/gsm8k/gsm8k_ir.train.jsonl \
        --holdout-jsonl data/ir/gsm8k/gsm8k_ir.dev.jsonl \
        --out data/morph_shards/gsm8k_ir_views_v1/gsm8k_ir_views \
        --answer-only-out data/morph_shards/gsm8k_ir_answeronly_v1/gsm8k_ir_answeronly
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

import multiprocessing as mp  # noqa: E402

import numpy as np  # noqa: E402

_HOLDOUT_BASE = 1_000_000_000


# ----------------------------------------------------------------------------
# Deterministic seeding (same scheme as export_morph_shards.py)
# ----------------------------------------------------------------------------
def _mix_seed(base_seed: int, tag: str, doc_idx: int, salt: int) -> int:
    h = hashlib.blake2b(
        f"{base_seed}|{tag}|{doc_idx}|{salt}".encode(), digest_size=8
    )
    return int.from_bytes(h.digest(), "little")


# ----------------------------------------------------------------------------
# Per-worker state
# ----------------------------------------------------------------------------
_WK: Dict[str, Any] = {}


def _worker_init(tokenizer_name: str) -> None:
    sys.path.insert(0, str(REPO_ROOT / "src"))
    from olympiad_data.vocab import build_augmented_tokenizer

    tokenizer, _formatter = build_augmented_tokenizer(
        tokenizer_name=tokenizer_name, format_mode="structured", verbose=False
    )
    _WK["tokenizer"] = tokenizer
    _WK["eos_id"] = int(tokenizer.eos_token_id)


def _tokenize_doc(text: str) -> List[int]:
    ids = _WK["tokenizer"](text, add_special_tokens=True)["input_ids"]
    if not ids or ids[-1] != _WK["eos_id"]:
        ids = list(ids) + [_WK["eos_id"]]
    return ids


def _wp_record(seed: int, doc_idx: int):
    """Build + certify one wp IR problem. Returns (record, alt|None, reject_reasons)."""
    import random

    from olympiad_data.generators.word_problems import build_ir_problem
    from olympiad_data.ir.validators import certify_ir

    rng = random.Random(_mix_seed(seed, "wp_ir", doc_idx, 1))
    surf = build_ir_problem(rng, f"wp_ir/{doc_idx}")
    rejects: List[str] = []
    rep = certify_ir(surf.record)
    if not rep.accepted:
        rejects.extend(
            f"primary:{surf.family}:{c.id}" for c in rep.failed_checks()
        )
        return None, None, rejects
    alt = surf.alt
    if alt is not None:
        rep_alt = certify_ir(alt)
        if not rep_alt.accepted:
            rejects.extend(
                f"alt:{surf.family}:{c.id}" for c in rep_alt.failed_checks()
            )
            alt = None
    return surf.record, alt, rejects


def _docs_for(record, alt, answer_only: bool, selected_views: tuple[str, ...]):
    from olympiad_data.ir.views import render_answer_only_views, render_views

    if answer_only:
        docs = render_answer_only_views(record, alt_record=alt)
    else:
        docs = render_views(record, alt_record=alt)
    return tuple(doc for doc in docs if doc.view.value in selected_views)


def _gen_chunk(item: Tuple) -> Dict[str, Any]:
    """Worker task: records [start, start+count) -> two token segment files
    (main views + answer-only control), plus per-view stats and reject counts."""
    (source, start, count, seed, tmp_dir, jsonl_path, max_doc_len, selected_views) = item

    seg_main = os.path.join(tmp_dir, f"main_{start:012d}.u16")
    seg_ctrl = os.path.join(tmp_dir, f"ctrl_{start:012d}.u16")
    out: Dict[str, Any] = {
        "start": start,
        "seg_main": seg_main,
        "seg_ctrl": seg_ctrl,
        "main_lens": [],
        "ctrl_lens": [],
        "view_docs": Counter(),
        "view_tokens": Counter(),
        "rejects": Counter(),
        "n_records": 0,
        "max_id": 0,
        "truncated": 0,
    }

    records: List[Tuple[Any, Any]] = []
    if source == "wp":
        for i in range(start, start + count):
            record, alt, rejects = _wp_record(seed, i)
            for r in rejects:
                out["rejects"][r] += 1
            if record is not None:
                records.append((record, alt))
    else:  # gsm8k jsonl slice
        from olympiad_data.ir.serialize import record_from_dict
        from olympiad_data.ir.validators import certify_ir

        with open(jsonl_path) as f:
            lines = f.readlines()[start : start + count]
        for line in lines:
            rec = record_from_dict(json.loads(line))
            rep = certify_ir(rec)
            if not rep.accepted:
                for c in rep.failed_checks():
                    out["rejects"][f"gsm8k:{c.id}"] += 1
                continue
            records.append((rec, None))

    with open(seg_main, "wb") as fm, open(seg_ctrl, "wb") as fc:
        for record, alt in records:
            out["n_records"] += 1
            for answer_only, fh, lens_key in (
                (False, fm, "main_lens"),
                (True, fc, "ctrl_lens"),
            ):
                for doc in _docs_for(record, alt, answer_only, selected_views):
                    ids = _tokenize_doc(doc.text)
                    if len(ids) > max_doc_len:
                        out["truncated"] += 1
                        ids = ids[: max_doc_len - 1] + [_WK["eos_id"]]
                    arr = np.asarray(ids, dtype=np.int64)
                    m = int(arr.max())
                    if m > out["max_id"]:
                        out["max_id"] = m
                    arr.astype(np.uint16).tofile(fh)
                    out[lens_key].append(len(ids))
                    if not answer_only:
                        out["view_docs"][doc.view.value] += 1
                        out["view_tokens"][doc.view.value] += len(ids)
    return out


# ----------------------------------------------------------------------------
# Driver
# ----------------------------------------------------------------------------
def git_sha() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT,
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except Exception:
        return "unknown"


def _write_shard(out_dir: Path, lens: List[int], seg_paths: List[str],
                 meta: Dict[str, Any]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    offsets = [0]
    total = 0
    for length in lens:
        total += length
        offsets.append(total)
    with open(out_dir / "tokens.u16.bin", "wb") as fbin:
        for seg in seg_paths:
            with open(seg, "rb") as fseg:
                while True:
                    buf = fseg.read(1 << 20)
                    if not buf:
                        break
                    fbin.write(buf)
    np.save(out_dir / "doc_offsets.i64.npy", np.asarray(offsets, dtype=np.int64))
    np.save(out_dir / "doc_lens.i32.npy", np.asarray(lens, dtype=np.int32))
    meta = dict(meta)
    meta["n_docs"] = len(lens)
    meta["n_tokens"] = int(total)
    with open(out_dir / "meta.json", "w") as f:
        json.dump(meta, f, indent=2, sort_keys=True)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--source", choices=["wp", "gsm8k"], required=True)
    p.add_argument("--n-records", type=int, default=100_000,
                   help="wp only: base records to sample (default 100k)")
    p.add_argument("--ir-jsonl", type=str, default=None,
                   help="gsm8k only: certified IR jsonl (train split)")
    p.add_argument("--holdout-jsonl", type=str, default=None,
                   help="gsm8k only: certified IR jsonl for the eval holdout (dev split)")
    p.add_argument("--eval-holdout", type=int, default=1000,
                   help="wp only: holdout docs from the disjoint >=1e9 index stream")
    p.add_argument("--out", type=str, required=True,
                   help="main shard source dir (dir name == MORPH source name)")
    p.add_argument("--answer-only-out", type=str, default=None,
                   help="control shard source dir (direct-answer projection)")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--tokenizer", type=str, default="bigcode/starcoder2-15b")
    p.add_argument("--max-doc-len", type=int, default=1024,
                   help="hard per-doc token cap (default 1024; docs are short)")
    p.add_argument("--workers", type=int, default=min(16, (os.cpu_count() or 8)))
    p.add_argument("--chunk", type=int, default=2000)
    p.add_argument(
        "--views",
        default="natural,natural_alt,explanation,formal,direct",
        help="comma-separated main/control view kinds to retain",
    )
    return p.parse_args()


def main() -> int:
    args = parse_args()
    valid_views = {"natural", "natural_alt", "explanation", "formal", "direct"}
    selected_views = tuple(value.strip() for value in args.views.split(",") if value.strip())
    if not selected_views or not set(selected_views) <= valid_views:
        raise ValueError(f"invalid --views selection: {selected_views}")
    out_dir = (REPO_ROOT / args.out) if not Path(args.out).is_absolute() else Path(args.out)
    ctrl_dir = None
    if args.answer_only_out:
        ctrl_dir = (
            (REPO_ROOT / args.answer_only_out)
            if not Path(args.answer_only_out).is_absolute()
            else Path(args.answer_only_out)
        )

    if args.source == "gsm8k":
        if not args.ir_jsonl:
            print("[!] --source gsm8k requires --ir-jsonl")
            return 1
        with open(args.ir_jsonl) as f:
            n_records = sum(1 for line in f if line.strip())
    else:
        n_records = args.n_records

    print(f"[*] source={args.source} records={n_records} -> {out_dir}")
    if ctrl_dir:
        print(f"[*] answer-only control -> {ctrl_dir}")

    # Main-process tokenizer (meta eos_id + holdout tokenization).
    _worker_init(args.tokenizer)
    eos_id = int(_WK["eos_id"])

    items: List[Tuple] = []
    for start in range(0, n_records, args.chunk):
        count = min(args.chunk, n_records - start)
        items.append((args.source, start, count, args.seed, "TMP",
                      args.ir_jsonl, args.max_doc_len, selected_views))

    t0 = time.time()
    view_docs: Counter = Counter()
    view_tokens: Counter = Counter()
    rejects: Counter = Counter()
    n_ok = 0
    max_id = 0
    truncated = 0
    main_lens: List[int] = []
    ctrl_lens: List[int] = []
    main_segs: List[str] = []
    ctrl_segs: List[str] = []

    out_dir.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ir_views_", dir=str(out_dir.parent)) as tmp:
        items = [
            (s, st, c, sd, tmp, jp, ml, views)
            for (s, st, c, sd, _t, jp, ml, views) in items
        ]
        if args.workers <= 1:
            _worker_init(args.tokenizer)
            results = [_gen_chunk(it) for it in items]
        else:
            with ProcessPoolExecutor(
                max_workers=args.workers, initializer=_worker_init,
                initargs=(args.tokenizer,), mp_context=mp.get_context("spawn"),
            ) as pool:
                results = list(pool.map(_gen_chunk, items))

        for res in results:  # pool.map preserves submission order -> canonical stream
            view_docs.update(res["view_docs"])
            view_tokens.update(res["view_tokens"])
            rejects.update(res["rejects"])
            n_ok += res["n_records"]
            truncated += res["truncated"]
            if res["max_id"] > max_id:
                max_id = res["max_id"]
            main_lens.extend(res["main_lens"])
            ctrl_lens.extend(res["ctrl_lens"])
            main_segs.append(res["seg_main"])
            ctrl_segs.append(res["seg_ctrl"])

        assert max_id < 65536, f"token id {max_id} does not fit uint16"

        base_meta = {
            "eos_id": eos_id,
            "role": "reasoning_midtrain",
            "paths": [f"olympiad_ir_views:{args.source}"],
            "source": args.source,
            "ir_records_certified": n_ok,
            "ir_records_rejected": int(sum(rejects.values())),
            "reject_reasons": dict(rejects.most_common()),
            "truncated_docs": truncated,
            "full_vocab_size": 49169,
            "max_token_id": int(max_id),
            "tokenizer_name": args.tokenizer,
            "generator_git_sha": git_sha(),
            "seed": args.seed,
            "built_at": datetime.now(timezone.utc).isoformat(),
            "build_args": {
                "source": args.source, "n_records": n_records,
                "ir_jsonl": args.ir_jsonl, "max_doc_len": args.max_doc_len,
                "workers": args.workers, "chunk": args.chunk,
                "views": list(selected_views),
            },
        }
        _write_shard(
            out_dir, main_lens, main_segs,
            {**base_meta,
             "view": "paired_5view" if args.source == "wp" else "paired_4view",
             "per_view_docs": dict(view_docs),
             "per_view_tokens": dict(view_tokens)},
        )
        if ctrl_dir:
            _write_shard(
                ctrl_dir, ctrl_lens, ctrl_segs,
                {**base_meta, "view": "answer_only_control"},
            )
        for seg in main_segs + ctrl_segs:
            if os.path.exists(seg):
                os.remove(seg)

    # ── Eval holdout (natural view; DISJOINT from the shard) ────────────────
    holdout_path = out_dir.parent / "eval_holdout.jsonl"
    holdout_n = 0
    from olympiad_data.ir.views import ViewKind, render_view

    with open(holdout_path, "w") as f:
        if args.source == "wp":
            for j in range(args.eval_holdout):
                record, alt, _rej = _wp_record(args.seed, _HOLDOUT_BASE + j)
                if record is None:
                    continue
                doc = render_view(record, ViewKind.NATURAL)
                f.write(json.dumps({
                    "stage": "wp_ir", "question": doc.question,
                    "full_text": doc.text, "answer": doc.answer,
                    "input_ids": _tokenize_doc(doc.text),
                }) + "\n")
                holdout_n += 1
        elif args.holdout_jsonl:
            from olympiad_data.ir.serialize import record_from_dict
            from olympiad_data.ir.validators import certify_ir

            with open(args.holdout_jsonl) as src:
                for line in src:
                    if not line.strip():
                        continue
                    rec = record_from_dict(json.loads(line))
                    if not certify_ir(rec).accepted:
                        continue
                    doc = render_view(rec, ViewKind.NATURAL)
                    f.write(json.dumps({
                        "stage": "gsm8k_ir", "question": doc.question,
                        "full_text": doc.text, "answer": doc.answer,
                        "input_ids": _tokenize_doc(doc.text),
                    }) + "\n")
                    holdout_n += 1

    elapsed = time.time() - t0
    n_main_tokens = int(sum(main_lens))
    print("\n" + "=" * 70)
    print("IR VIEWS SHARD EXPORT REPORT")
    print("=" * 70)
    print(f"Source:               {args.source}")
    print(f"Records certified:    {n_ok:,} / {n_records:,} "
          f"({100.0 * n_ok / max(1, n_records):.1f}%)")
    print(f"Records rejected:     {sum(rejects.values()):,}")
    for reason, cnt in rejects.most_common(10):
        print(f"    {cnt:6d}  {reason}")
    print(f"Main shard:           {len(main_lens):,} docs, {n_main_tokens:,} tokens")
    for v in ("natural", "natural_alt", "explanation", "formal", "direct"):
        if view_docs.get(v):
            print(f"    {v:<12} {view_docs[v]:>9,} docs  {view_tokens[v]:>12,} tok")
    if ctrl_dir:
        print(f"Control shard:        {len(ctrl_lens):,} docs, {int(sum(ctrl_lens)):,} tokens")
    print(f"Truncated docs:       {truncated}")
    print(f"Holdout:              {holdout_n:,} -> {holdout_path}")
    print(f"Max token id:         {max_id} (vocab 49169)")
    print(f"Elapsed:              {elapsed:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
