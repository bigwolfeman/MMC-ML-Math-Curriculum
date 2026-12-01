#!/usr/bin/env python3
"""
Export olympiad curriculum problems as MORPH pretokenized shards.

Emits a MORPH ``_Source`` directory (morph/training/curriculum_data.py) that can
be interleaved as a weighted ``reasoning_midtrain`` replay source in MORPH
(continued) pretraining:

    <out>/                          (source dir; dir name == source name)
        tokens.u16.bin              uint16 memmap, docs concatenated, each doc
                                    ends with EOS
        doc_offsets.i64.npy         int64 [n_docs+1] offsets into the token blob
        doc_lens.i32.npy            int32 [n_docs] doc lengths (incl. trailing EOS)
        meta.json                   {eos_id, role, n_docs, n_tokens, paths, ...}

A separate eval holdout (disjoint from the shard) is written one level up:

    <out_parent>/eval_holdout.jsonl   one JSON per line:
        {"stage", "question", "full_text", "answer", "input_ids"}

Content: one doc == one FULL formatted olympiad problem (question + scratchpad +
answer + EOS), produced through the EXACT training path — GeneratorRegistry ->
WordSpinner -> ProblemFormatter -> ShardManager._tokenize with the augmented
StarCoder2 tokenizer (49,169 ids). FULL-VOCAB ids are stored (the grown MORPH
model is full-vocab; NO compact remap). Vocab fits u16 (49169 < 65536); the
build asserts max id < 65536 anyway.

Usage:
    .venv/bin/python scripts/export_morph_shards.py \
        --stages 2 --docs-per-substage 500 --eval-holdout 300

    .venv/bin/python scripts/export_morph_shards.py \
        --stages 0-2 --docs-per-substage 2000 --out data/morph_shards/foo/foo
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

# The HF (Rust) tokenizer + os.fork can deadlock; we use a 'spawn' pool and disable the
# tokenizer's own thread pool (we tokenize one doc at a time, so it buys nothing).
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

import multiprocessing as mp  # noqa: E402

import numpy as np  # noqa: E402

# Docs with a global index >= this are the disjoint eval-holdout stream (never in the shard).
_HOLDOUT_BASE = 1_000_000_000


# ----------------------------------------------------------------------------
# Stage-selection parsing
# ----------------------------------------------------------------------------
def parse_stage_spec(spec: str) -> Tuple[List[int], List[str]]:
    """Parse a stage spec into (parent ints, explicit substage ids).

    Tokens:
        - ``"2"``       -> parent stage 2 (all its substages)
        - ``"0-2"``     -> parents 0,1,2 (inclusive range)
        - ``"2.1"``     -> explicit substage id (exported directly)
    A token containing ``"."`` is an explicit substage id; otherwise it is a
    parent int or an ``a-b`` parent range.
    """
    parents: set[int] = set()
    explicit: List[str] = []
    for tok in spec.split(","):
        tok = tok.strip()
        if not tok:
            continue
        if "." in tok:
            explicit.append(tok)
        elif "-" in tok:
            a, b = tok.split("-", 1)
            lo, hi = int(a), int(b)
            if hi < lo:
                lo, hi = hi, lo
            parents.update(range(lo, hi + 1))
        else:
            parents.add(int(tok))
    return sorted(parents), explicit


def _parent_of(substage: str) -> Optional[int]:
    """Integer parent stage of a substage id, or None for non-numeric ids."""
    head = str(substage).split(".", 1)[0]
    try:
        return int(head)
    except ValueError:
        return None


def _substage_sort_key(s: str) -> List[int]:
    return [int(x) for x in str(s).split(".")]


def enumerate_export_stages(parents: List[int],
                            explicit: Optional[List[str]] = None) -> List[str]:
    """Resolve parent stage ints (+ explicit substage ids) into the concrete
    list of stage ids to export.

    For a parent with numeric substages: every non-deprecated substage.
    For a parent with no substages: the bare integer stage (if configured).
    Deprecated substages / parents are dropped. Explicit substage ids are
    appended verbatim (deprecation is the caller's call for those).
    """
    from olympiad_data.curriculum.stages import (
        STAGE_CONFIGS,
        SUBSTAGE_CONFIGS,
        _get_deprecated_stages,
    )

    deprecated = {str(s) for s in _get_deprecated_stages()}
    all_subs = [str(s) for s in SUBSTAGE_CONFIGS.keys()]

    out: List[str] = []
    for s in (explicit or []):
        if s not in out:
            out.append(s)
    for p in parents:
        subs = [
            s
            for s in all_subs
            if _parent_of(s) == p and "." in s and s not in deprecated
        ]
        if subs:
            out.extend(sorted(subs, key=_substage_sort_key))
        elif p in STAGE_CONFIGS and str(p) not in deprecated:
            out.append(str(p))
        # else: parent has neither substages nor a bare config -> nothing.
    return out


# ----------------------------------------------------------------------------
# Per-substage generation (reuses the real ShardManager tokenization path)
# ----------------------------------------------------------------------------
def _stage_key(stage_id: str):
    """GeneratorRegistry / stage configs key: int for bare stages, str for
    substages (matches how ShardManager._generate_shard looks them up)."""
    return int(stage_id) if "." not in stage_id else stage_id


# ----------------------------------------------------------------------------
# Deterministic per-doc generation.
#
# Each doc's content is a pure function of (base_seed, stage_id, doc_idx): the
# generator choice, the problem RNG (_rng=), and the word-spinner RNG are all
# reseeded per doc from that triple. So the output is BYTE-IDENTICAL regardless
# of process/chunk count — which makes multiprocessing parallelism reproducible
# AND fork-safe (workers never share RNG state → no cross-process duplication).
# It also fixes the pre-existing non-reproducibility (the generators default to
# a fresh entropy-seeded random.Random() when _rng is not passed).
# ----------------------------------------------------------------------------
def _mix_seed(base_seed: int, stage_id: str, doc_idx: int, salt: int) -> int:
    """Stable 64-bit per-doc seed, independent of chunking/process."""
    h = hashlib.blake2b(f"{base_seed}|{stage_id}|{doc_idx}|{salt}".encode(), digest_size=8)
    return int.from_bytes(h.digest(), "little")


def _stage_digits(stage_id: str) -> Tuple[Optional[int], Optional[int]]:
    from olympiad_data.datasets.shard_manager import get_stage_config
    try:
        sc = get_stage_config(_stage_key(stage_id))
        return getattr(sc, "max_digits", None), getattr(sc, "min_digits", None)
    except (KeyError, AttributeError):
        return None, None


def _make_doc(manager, generators, stage_id, doc_idx, base_seed, difficulty,
              mx, mn, max_seq_len, certification_policy) -> Optional[Dict[str, Any]]:
    """One fully-formatted, tokenized doc — deterministic in (base_seed, stage_id, doc_idx).

    Same generator/spinner/formatter/_tokenize path as training, so tokenization is
    bit-identical. Returns {input_ids(+EOS), question, full_text, answer, problem_type}.
    """
    import random

    from olympiad_data.training.grading import extract_answer_from_tags

    generator = random.Random(_mix_seed(base_seed, stage_id, doc_idx, 0)).choice(generators)
    grng = random.Random(_mix_seed(base_seed, stage_id, doc_idx, 1))
    try:
        problem = generator.generate(difficulty=difficulty, max_digits=mx, min_digits=mn, _rng=grng)
    except TypeError:
        # Generator predates the _rng kwarg (stage-2 arithmetic all support it). Best-effort:
        # seed the global RNG so at least this call is reproducible for _rng-less generators.
        random.seed(_mix_seed(base_seed, stage_id, doc_idx, 1))
        problem = generator.generate(difficulty=difficulty, max_digits=mx, min_digits=mn)
    certification = None
    if certification_policy is not None:
        from olympiad_data.certification import build_certification_report

        report = build_certification_report(
            problem, policy=certification_policy
        )
        certification = {
            "accepted": bool(report.accepted),
            "achieved_level": report.achieved_level.value,
            "required_level": report.required_level.value,
            "policy": report.policy_name,
            "nonverified_checks": [
                f"{check.id}:{check.status.value}"
                for check in report.checks
                if check.status.value != "verified"
            ],
        }
        if not report.accepted:
            return {
                "certification_rejected": True,
                "certification": certification,
                "problem_type": problem.problem_type,
            }
    # Per-doc spinner determinism: reseed the shared spinner RNG so surface-form choice is a
    # function of doc_idx only (not of how many docs a worker spun before it).
    manager.word_spinner._rng.seed(_mix_seed(base_seed, stage_id, doc_idx, 2))
    spun = manager.word_spinner.spin_problem(problem)
    formatted = manager.formatter.format(spun)
    tokens = manager._tokenize(formatted)
    ids = tokens["input_ids"].tolist()
    if len(ids) > max_seq_len:
        ids = ids[:max_seq_len]
    text = formatted.text
    answer = extract_answer_from_tags(text) or str(getattr(problem, "answer", "")).strip()
    return {
        "input_ids": ids,
        "question": text[: formatted.scratch_start_idx],
        "full_text": text,
        "answer": answer,
        "problem_type": problem.problem_type,
        "certification": certification,
    }


# Per-worker process-global state (heavy tokenizer/manager built ONCE per worker via the
# ProcessPoolExecutor initializer, then reused across every chunk that worker handles).
_WK: Dict[str, Any] = {}


def _worker_init(tokenizer_name: str, format_mode: str, seed: int,
                 docs_per_substage: int, max_seq_len: int) -> None:
    sys.path.insert(0, str(REPO_ROOT / "src"))
    from olympiad_data.datasets.shard_manager import ShardManager, ShardConfig
    from olympiad_data.language import create_spinner
    from olympiad_data.vocab import build_augmented_tokenizer

    tokenizer, formatter = build_augmented_tokenizer(
        tokenizer_name=tokenizer_name, format_mode=format_mode, verbose=False,
    )
    _WK["manager"] = ShardManager(
        tokenizer=tokenizer, word_spinner=create_spinner(seed=seed), formatter=formatter,
        config=ShardConfig(shard_size=max(1, docs_per_substage), max_seq_len=max_seq_len,
                           generation_workers=1),
        seed=seed,
    )
    _WK["max_seq_len"] = max_seq_len


def _gen_chunk(item: Tuple) -> Optional[Dict[str, Any]]:
    """Worker task: generate docs [start, start+count) for one stage id, streaming the u16
    tokens to a temp segment file. Returns segment metadata (path + per-doc lens + max id).
    Token data goes via disk (not IPC) so this scales to billions of tokens."""
    (stage_id, start, count, base_seed, difficulty, max_seq_len, tmp_dir,
     certification_policy) = item
    from olympiad_data.generators.registry import GeneratorRegistry

    manager = _WK["manager"]
    generators = GeneratorRegistry.for_stage(_stage_key(stage_id))
    if not generators:
        return None
    mx, mn = _stage_digits(stage_id)
    seg_path = os.path.join(tmp_dir, f"seg_{stage_id}_{start:012d}.u16")
    doc_lens: List[int] = []
    n_tokens = 0
    max_id = 0
    candidates = 0
    rejected = 0
    achieved_levels = collections.Counter()
    required_levels = collections.Counter()
    rejection_checks = collections.Counter()
    try:
        with open(seg_path, "wb") as f:
            for i in range(start, start + count):
                candidates += 1
                d = _make_doc(manager, generators, stage_id, i, base_seed, difficulty,
                              mx, mn, max_seq_len, certification_policy)
                if d.get("certification_rejected"):
                    rejected += 1
                    cert = d["certification"]
                    achieved_levels[cert["achieved_level"]] += 1
                    required_levels[cert["required_level"]] += 1
                    rejection_checks.update(cert["nonverified_checks"])
                    continue
                cert = d.get("certification")
                if cert is not None:
                    achieved_levels[cert["achieved_level"]] += 1
                    required_levels[cert["required_level"]] += 1
                arr = np.asarray(d["input_ids"], dtype=np.int64)
                if arr.size == 0:
                    continue
                m = int(arr.max())
                if m > max_id:
                    max_id = m
                arr.astype(np.uint16).tofile(f)
                doc_lens.append(int(arr.size))
                n_tokens += int(arr.size)
    except Exception as exc:  # report the failing stage, don't kill the whole export
        return {"error": f"{type(exc).__name__}: {exc}", "stage_id": stage_id,
                "seg_path": seg_path}
    return {"seg_path": seg_path, "stage_id": stage_id, "doc_lens": doc_lens,
            "n_tokens": n_tokens, "max_id": max_id,
            "candidate_docs": candidates, "certification_rejected": rejected,
            "achieved_levels": dict(achieved_levels),
            "required_levels": dict(required_levels),
            "rejection_checks": dict(rejection_checks)}


# ----------------------------------------------------------------------------
# CLI / driver
# ----------------------------------------------------------------------------
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--stages", type=str, default="2",
                   help='Stage spec: "2", "0-2" (all substages of those stages), '
                        '"0,2,5" (default "2")')
    p.add_argument("--docs-per-substage", type=int, default=2000,
                   help="Shard docs generated per substage (default 2000)")
    p.add_argument("--eval-holdout", type=int, default=500,
                   help="Total holdout docs (stratified per substage, disjoint "
                        "from the shard; default 500)")
    p.add_argument("--out", type=str,
                   default="data/morph_shards/olympiad_math_v1/olympiad_math",
                   help="Source dir (dir name == MORPH source name). Default "
                        "data/morph_shards/olympiad_math_v1/olympiad_math")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--tokenizer", type=str, default="bigcode/starcoder2-15b")
    p.add_argument("--format-mode", type=str, default="structured",
                   choices=["structured", "minimal"])
    p.add_argument("--max-seq-len", type=int, default=4096,
                   help="Per-doc token cap (default 4096)")
    p.add_argument("--workers", type=int, default=min(16, (os.cpu_count() or 8)),
                   help="Parallel generation PROCESSES (default min(16, ncpu)). Generation is "
                        "GIL-bound so processes — not threads — give real speedup.")
    p.add_argument("--chunk", type=int, default=1000,
                   help="Docs per parallel work-unit (default 1000). Smaller = finer load "
                        "balance; output is byte-identical regardless of chunk/worker count.")
    p.add_argument(
        "--certification-policy",
        default="olympiad_certified",
        help="fail-closed certification policy; use 'none' only for an explicitly "
             "uncertified diagnostic export",
    )
    p.add_argument("--wandb-project", default="MORPH-Math")
    p.add_argument("--wandb-entity", default=None)
    p.add_argument("--wandb-name", default=None)
    p.add_argument("--wandb-mode", default="online", choices=("online", "offline"))
    p.add_argument(
        "--morph-root",
        default=os.environ.get("MORPH_ROOT"),
        required="MORPH_ROOT" not in os.environ,
        help="MORPH checkout used for source-role validation (or env MORPH_ROOT)",
    )
    return p.parse_args()


def git_sha() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT,
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except Exception:
        return "unknown"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _git_dirty() -> bool:
    result = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return bool(result.stdout.strip())


def _mark_underfilled_stages(
    live_stages: List[str],
    per_stage: Dict[str, Dict[str, Any]],
    failed_stages: Dict[str, str],
    requested_docs: int,
) -> None:
    """Fail closed when certification leaves a stage below the requested inventory."""
    for stage_id in live_stages:
        stage = per_stage.get(stage_id, {})
        accepted = int(stage.get("shard_docs", 0))
        if stage_id not in failed_stages and accepted != requested_docs:
            failed_stages[stage_id] = (
                f"certified shard underfilled: {accepted}/{requested_docs} "
                f"accepted from {stage.get('candidate_docs', 0)} candidates"
            )


def main() -> int:
    args = parse_args()
    certification_policy = (
        None if str(args.certification_policy).casefold() == "none"
        else str(args.certification_policy)
    )

    from olympiad_data.datasets.shard_manager import ShardManager, ShardConfig
    from olympiad_data.language import create_spinner
    from olympiad_data.vocab import build_augmented_tokenizer

    out_dir = (REPO_ROOT / args.out) if not Path(args.out).is_absolute() else Path(args.out)
    out_parent = out_dir.parent
    source_name = out_dir.name

    print(f"[*] Export target source dir: {out_dir}")
    print(f"[*] Source name (MORPH):      {source_name}")

    tokenizer, formatter = build_augmented_tokenizer(
        tokenizer_name=args.tokenizer, format_mode=args.format_mode, verbose=True,
    )
    v_full = len(tokenizer)
    eos_id = tokenizer.eos_token_id
    if eos_id is None:
        raise RuntimeError("tokenizer has no eos_token_id — cannot build MORPH shards")
    assert v_full < 65536, f"vocab {v_full} does not fit uint16"

    word_spinner = create_spinner(seed=args.seed)
    shard_config = ShardConfig(
        shard_size=max(1, args.docs_per_substage),
        max_seq_len=args.max_seq_len,
        generation_workers=args.workers,
    )
    manager = ShardManager(
        tokenizer=tokenizer, word_spinner=word_spinner, formatter=formatter,
        config=shard_config, seed=args.seed,
    )

    parents, explicit = parse_stage_spec(args.stages)
    stage_ids = enumerate_export_stages(parents, explicit)
    if not stage_ids:
        print(f"[!] No stages resolved from --stages {args.stages!r}")
        return 1
    n_sub = len(stage_ids)
    # Stratify the holdout across substages (at least 1 each until budget spent).
    base_hold = args.eval_holdout // n_sub
    rem = args.eval_holdout - base_hold * n_sub
    holdout_per = {s: base_hold + (1 if i < rem else 0) for i, s in enumerate(stage_ids)}

    print(f"[*] Exporting {n_sub} stage ids, {args.docs_per_substage} shard docs each, "
          f"{args.eval_holdout} holdout total ({base_hold}-{base_hold + 1}/substage)")

    # ------------------------------------------------------------------
    # Generate in parallel PROCESSES. Threads are GIL-bound here (generation is pure
    # Python) AND race the generators' RNG; processes give real parallelism, and the
    # per-doc deterministic seeding makes the merged shard BYTE-IDENTICAL regardless of
    # --workers. Token data streams through per-chunk temp segment files (disk, not IPC)
    # so this scales to billions of tokens.
    # ------------------------------------------------------------------
    from olympiad_data.generators.registry import GeneratorRegistry
    from olympiad_data.core.constants import DEFAULT_GENERATION_DIFFICULTY
    from olympiad_data.datasets.shard_manager import normalize_generation_difficulty

    difficulty = normalize_generation_difficulty(DEFAULT_GENERATION_DIFFICULTY)

    import wandb

    run_config = {
        **vars(args),
        "resolved_stages": stage_ids,
        "resolved_certification_policy": certification_policy,
        "generation_difficulty": difficulty,
        "holdout_base": _HOLDOUT_BASE,
        "generator_git_sha": git_sha(),
        "git_dirty": _git_dirty(),
        "code_sha256": {
            "exporter": _sha256(Path(__file__)),
            "certifier": _sha256(
                REPO_ROOT / "src/olympiad_data/certification/certifier.py"
            ),
            "geometry_validator": _sha256(
                REPO_ROOT / "src/olympiad_data/traces/geometry.py"
            ),
        },
    }
    run = wandb.init(
        project=args.wandb_project,
        entity=args.wandb_entity,
        name=args.wandb_name or f"export-{source_name}",
        mode=args.wandb_mode,
        tags=["data-export", "olympiad", "certified", source_name],
        config=run_config,
        save_code=True,
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    bin_path = out_dir / "tokens.u16.bin"

    doc_offsets: List[int] = [0]
    doc_lens: List[int] = []
    total_tokens = 0
    n_docs = 0
    max_id_seen = 0
    per_stage: Dict[str, Dict[str, Any]] = {}
    skipped_no_generators: List[str] = []
    failed_stages: Dict[str, str] = {}
    holdout_records: List[Dict[str, Any]] = []

    # Drop stages with no registered generators up front.
    live_stages: List[str] = []
    for s in stage_ids:
        if GeneratorRegistry.for_stage(_stage_key(s)):
            live_stages.append(s)
        else:
            skipped_no_generators.append(s)
            print(f"[skip] stage {s}: no generators")

    chunk = max(1, args.chunk)
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="olymp_shard_", dir=str(out_parent)) as tmp_dir:
        # Canonical-order chunk work items (stage order, then doc-index order).
        items: List[Tuple] = []
        for s in live_stages:
            for start in range(0, args.docs_per_substage, chunk):
                count = min(chunk, args.docs_per_substage - start)
                items.append((s, start, count, args.seed, difficulty,
                              args.max_seq_len, tmp_dir, certification_policy))

        # executor.map preserves submission order → merging in-order reconstructs the
        # canonical byte-identical stream no matter how many workers ran.
        if args.workers <= 1:
            _worker_init(args.tokenizer, args.format_mode, args.seed,
                         args.docs_per_substage, args.max_seq_len)
            results: List[Optional[Dict[str, Any]]] = [_gen_chunk(it) for it in items]
        else:
            with ProcessPoolExecutor(
                max_workers=args.workers, initializer=_worker_init,
                initargs=(args.tokenizer, args.format_mode, args.seed,
                          args.docs_per_substage, args.max_seq_len),
                mp_context=mp.get_context("spawn"),
            ) as pool:
                results = list(pool.map(_gen_chunk, items))

        # Merge segments in canonical order → tokens.u16.bin + index arrays.
        with open(bin_path, "wb") as fbin:
            for res in results:
                if res is None:
                    continue
                sid = res["stage_id"]
                if "error" in res:
                    failed_stages[sid] = res["error"]
                    print(f"[FAIL] stage {sid}: {res['error']}")
                    continue
                with open(res["seg_path"], "rb") as fseg:
                    while True:
                        buf = fseg.read(1 << 20)
                        if not buf:
                            break
                        fbin.write(buf)
                os.remove(res["seg_path"])
                if res["max_id"] > max_id_seen:
                    max_id_seen = res["max_id"]
                st = per_stage.setdefault(
                    sid, {
                        "candidate_docs": 0,
                        "shard_docs": 0,
                        "shard_tokens": 0,
                        "certification_rejected": 0,
                        "holdout_docs": 0,
                        "achieved_levels": {},
                        "required_levels": {},
                        "rejection_checks": {},
                    })
                st["candidate_docs"] += res["candidate_docs"]
                st["certification_rejected"] += res["certification_rejected"]
                for field in ("achieved_levels", "required_levels", "rejection_checks"):
                    for key, value in res[field].items():
                        st[field][key] = st[field].get(key, 0) + value
                for L in res["doc_lens"]:
                    total_tokens += L
                    doc_offsets.append(total_tokens)
                    doc_lens.append(L)
                    n_docs += 1
                    st["shard_docs"] += 1
                    st["shard_tokens"] += L

    # Holdout: a DISJOINT doc-index stream (>= _HOLDOUT_BASE) so it can never overlap the
    # shard. Small + deterministic → generated in-process with the main manager.
    for s in live_stages:
        hold_n = holdout_per.get(s, 0)
        if hold_n <= 0 or s in failed_stages:
            continue
        gens = GeneratorRegistry.for_stage(_stage_key(s))
        mx, mn = _stage_digits(s)
        got = 0
        max_candidates = max(hold_n * 20, hold_n)
        for j in range(max_candidates):
            if got >= hold_n:
                break
            d = _make_doc(manager, gens, s, _HOLDOUT_BASE + j, args.seed,
                          difficulty, mx, mn, args.max_seq_len,
                          certification_policy)
            if d is None or d.get("certification_rejected"):
                continue
            if d is None or len(d["input_ids"]) == 0:
                continue
            holdout_records.append({
                "stage": s, "question": d["question"], "full_text": d["full_text"],
                "answer": d["answer"], "input_ids": d["input_ids"],
            })
            got += 1
        per_stage.setdefault(s, {
            "candidate_docs": 0,
            "shard_docs": 0,
            "shard_tokens": 0,
            "certification_rejected": 0,
            "holdout_docs": 0,
            "achieved_levels": {},
            "required_levels": {},
            "rejection_checks": {},
        })
        per_stage[s]["holdout_docs"] = got
        if got != hold_n:
            failed_stages[s] = (
                f"certified holdout underfilled: {got}/{hold_n} after "
                f"{max_candidates} candidates"
            )

    _mark_underfilled_stages(
        live_stages, per_stage, failed_stages, args.docs_per_substage
    )
    for s in live_stages:
        ps = per_stage.get(s, {})
        print(f"[ok] stage {s}: {ps.get('shard_docs', 0)} docs, "
              f"{ps.get('shard_tokens', 0)} tokens, +{ps.get('holdout_docs', 0)} holdout")

    assert max_id_seen < 65536, f"token id {max_id_seen} does not fit uint16"

    # ------------------------------------------------------------------
    # Persist index arrays + meta.
    # ------------------------------------------------------------------
    np.save(out_dir / "doc_offsets.i64.npy",
            np.asarray(doc_offsets, dtype=np.int64))
    np.save(out_dir / "doc_lens.i32.npy",
            np.asarray(doc_lens, dtype=np.int32))

    artifact_sha256 = {
        "tokens": _sha256(bin_path),
        "doc_offsets": _sha256(out_dir / "doc_offsets.i64.npy"),
        "doc_lens": _sha256(out_dir / "doc_lens.i32.npy"),
    }
    token_stat = bin_path.stat()
    (out_dir / "tokens.sha256").write_text(
        f"{token_stat.st_size}:{token_stat.st_mtime_ns} {artifact_sha256['tokens']}\n",
        encoding="utf-8",
    )

    meta = {
        "eos_id": int(eos_id),
        "role": "reasoning_midtrain",
        "n_docs": int(n_docs),
        "n_tokens": int(total_tokens),
        # provenance (validate_source_for_pretraining also reads "paths")
        "paths": [f"olympiad_curriculum:{source_name}"],
        "source_name": source_name,
        "stages": stage_ids,
        "docs_per_substage": args.docs_per_substage,
        "per_stage": per_stage,
        "skipped_no_generators": skipped_no_generators,
        "failed_stages": failed_stages,
        "eval_holdout": len(holdout_records),
        "full_vocab_size": int(v_full),
        "max_token_id": int(max_id_seen),
        "tokenizer_name": args.tokenizer,
        "format_mode": args.format_mode,
        "certification_policy": certification_policy,
        "generator_git_sha": git_sha(),
        "seed": args.seed,
        "built_at": datetime.now(timezone.utc).isoformat(),
        "artifact_sha256": artifact_sha256,
        "build_args": {
            "stages": args.stages,
            "docs_per_substage": args.docs_per_substage,
            "eval_holdout": args.eval_holdout,
            "max_seq_len": args.max_seq_len,
            "workers": args.workers,
            "certification_policy": certification_policy,
        },
    }
    # Holdout jsonl one level up from the source dir.
    holdout_path = out_parent / "eval_holdout.jsonl"
    out_parent.mkdir(parents=True, exist_ok=True)
    with open(holdout_path, "w") as f:
        for rec in holdout_records:
            f.write(json.dumps(rec) + "\n")
    meta["artifact_sha256"]["eval_holdout"] = _sha256(holdout_path)
    # Sanity: the shard validates as a MORPH pretraining source.
    try:
        sys.path.insert(0, str(Path(args.morph_root).resolve()))
        from morph.training.source_roles import validate_source_for_pretraining
        role = validate_source_for_pretraining(
            source_name, explicit_role=meta["role"], paths=meta["paths"],
        )
        role_ok = f"OK ({role})"
    except Exception as exc:  # pragma: no cover - fail-closed in return status
        role_ok = f"FAILED: {exc}"
        failed_stages["__role_validation__"] = str(exc)
    # Role validation mutates failed_stages on failure. Persist only after that gate so
    # meta.json never claims a clean export when the runtime source contract rejected it.
    with open(out_dir / "meta.json", "w") as f:
        json.dump(meta, f, indent=2, sort_keys=True)

    elapsed = time.time() - t0
    print("\n" + "=" * 70)
    print("MORPH SHARD EXPORT REPORT")
    print("=" * 70)
    print(f"Source dir:          {out_dir}")
    print(f"Holdout jsonl:       {holdout_path}")
    print(f"Role validation:     {role_ok}")
    print(f"eos_id:              {eos_id}")
    print(f"Stages exported OK:  {len(per_stage)} / {n_sub}")
    print(f"Stages skipped:      {len(skipped_no_generators)} {skipped_no_generators}")
    print(f"Stages failed:       {len(failed_stages)} {sorted(failed_stages)}")
    print(f"Shard docs:          {n_docs:,}")
    print(f"Shard tokens:        {total_tokens:,}")
    print(f"Holdout docs:        {len(holdout_records):,}")
    print(f"Max token id:        {max_id_seen} (vocab {v_full})")
    print(f"Elapsed:             {elapsed:.1f}s")
    print("\nPer-substage breakdown:")
    for s in stage_ids:
        if s in per_stage:
            ps = per_stage[s]
            print(f"  {s:>10}: {ps['shard_docs']:>5} docs  "
                  f"{ps['shard_tokens']:>8} tok  "
                  f"reject={ps['certification_rejected']:>4}  "
                  f"+{ps['holdout_docs']} holdout")
        elif s in skipped_no_generators:
            print(f"  {s:>10}: SKIP (no generators)")
        elif s in failed_stages:
            print(f"  {s:>10}: FAILED")
    wandb.log({
        "export/n_docs": n_docs,
        "export/n_tokens": total_tokens,
        "export/holdout_docs": len(holdout_records),
        "export/failed_stages": len(failed_stages),
        "export/certification_rejected": sum(
            stage.get("certification_rejected", 0)
            for stage in per_stage.values()
        ),
    })
    run.summary["meta_path"] = str((out_dir / "meta.json").resolve())
    run.summary["artifact_sha256"] = artifact_sha256
    manifest_artifact = wandb.Artifact(
        f"{source_name}-manifest", type="dataset-manifest"
    )
    manifest_artifact.add_file(str(out_dir / "meta.json"))
    manifest_artifact.add_file(str(holdout_path))
    run.log_artifact(manifest_artifact)
    run.finish()
    if failed_stages or not n_docs:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
