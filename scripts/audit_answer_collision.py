#!/usr/bin/env python3
"""Same-question -> different-answer scan, drawn the way TRAINING draws.

The contract's answer-side determinism gate. `audit_trace_shape.py` covers the
other half (trace SHAPE must be determined by the question); this covers the
half its docstring assumes exists -- until 2026-07-30 that test lived only in an
untracked scratchpad, which is how D-11 (67.4 / 72.9 / 78.2) survived.

Usage:
    python scripts/audit_answer_collision.py                    # 8000 draws, all bands
    python scripts/audit_answer_collision.py 20000 63 84        # draws, lo, hi
    LANE_CSV=out.csv python scripts/audit_answer_collision.py   # + per-generator census

Supersedes the per-problem_type version. Forcing `problem_type=` is NOT the
training path: `numerical_sequential._generate_with_random_default` routes
explicit-problem_type calls to a frozen per-case legacy instance kept for smoke
tests, and only the `problem_type=None` path draws a fresh instance. Scanning
per-lane therefore reported bands 69/70 as 4-6 canned instances when the
training flow produces thousands -- a false positive manufactured by the
harness. `datasets/synthetic.py` and `shard_manager.py` never pass
problem_type, so `generate(_rng=...)` is the faithful call.

A collision (one question text, two answers) proves the answer is not a
function of the question: unlearnable at any capacity.

Power caveat reported per row: few repeated questions means the test had little
power, NOT that the generator is clean.
"""
from __future__ import annotations

import csv
import os
import random
import re
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import olympiad_data.generators  # noqa: F401,E402
from olympiad_data.generators import GeneratorRegistry as R  # noqa: E402

DRAWS = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
LO = int(sys.argv[2]) if len(sys.argv) > 2 else 0
HI = int(sys.argv[3]) if len(sys.argv) > 3 else 99


def _sortkey(stage: str):
    out = []
    for part in str(stage).split("."):
        m = re.match(r"^(\d+)(.*)$", part)
        out.append((int(m.group(1)), m.group(2)) if m else (0, part))
    return out


targets, skipped = [], []
for name in R.list_all():
    try:
        gen = R.get(name)
        stage = str(gen.stage)
    except Exception as exc:
        skipped.append((name, f"construct: {exc!r}"))
        continue
    m = re.match(r"^(\d+)", stage)
    if m and LO <= int(m.group(1)) <= HI:
        targets.append((stage, name, gen))
targets.sort(key=lambda x: _sortkey(x[0]))

rows = []
t0 = time.time()
for stage, name, gen in targets:
    rng = random.Random(20260730)
    buckets: dict[str, set[str]] = defaultdict(set)
    counts: dict[str, int] = defaultdict(int)
    fails = 0
    first_err = None
    for _ in range(DRAWS):
        try:
            p = gen.generate(_rng=rng)
        except Exception as exc:
            fails += 1
            if first_err is None:
                first_err = repr(exc)
            continue
        buckets[p.question_template].add(str(p.answer))
        counts[p.question_template] += 1
    if not buckets:
        skipped.append((name, f"generate: {first_err}"))
        continue
    repeated = [k for k in buckets if counts[k] >= 2]
    colliding = [k for k in repeated if len(buckets[k]) >= 2]
    worst = max(buckets, key=lambda k: len(buckets[k]))
    rows.append({
        "stage": stage, "gen": name, "surfaces": len(buckets),
        "repeat": len(repeated), "collide": len(colliding),
        "worst_n": len(buckets[worst]), "worst_q": worst,
        "worst_a": sorted(buckets[worst])[:6], "fails": fails,
    })

bad = sorted((r for r in rows if r["collide"]), key=lambda r: -r["collide"] / max(1, r["repeat"]))
print(f"TRAINING-MODE scan: {len(rows)} generators, bands {LO}-{HI}, "
      f"{DRAWS} draws each, {time.time() - t0:.0f}s")
print(f"COLLIDING GENERATORS: {len(bad)} of {len(rows)}\n")
for r in bad:
    print(f"{r['stage']:>7} {r['gen']:36s} collide={r['collide']:5d}/{r['repeat']:5d} "
          f"({r['collide'] / max(1, r['repeat']):5.1%})  worst={r['worst_n']} answers/question")
    print(f"        q: {r['worst_q'][:150]!r}")
    print(f"        a: {r['worst_a']}")

weak = [r for r in rows if r["repeat"] < 20 and not r["collide"]]
print(f"\nINSUFFICIENT POWER (fewer than 20 repeated questions; verdict NOT "
      f"established): {len(weak)}")
for r in weak:
    print(f"  {r['stage']:>7} {r['gen']:36s} surfaces={r['surfaces']:6d} repeat={r['repeat']:3d}")

erred = [r for r in rows if r["fails"]]
if erred:
    print(f"\nPARTIAL (some draws raised): {len(erred)}")
    for r in erred[:20]:
        print(f"  {r['stage']:>7} {r['gen']:36s} {r['fails']}/{DRAWS} draws raised")
if skipped:
    print(f"\nSKIPPED ENTIRELY: {len(skipped)}")
    for n, why in skipped[:25]:
        print(f"  {n}: {why[:150]}")

out = os.environ.get("LANE_CSV")
if out:
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["stage", "gen", "surfaces", "repeat", "collide", "worst_n", "fails"])
        for r in rows:
            w.writerow([r["stage"], r["gen"], r["surfaces"], r["repeat"],
                        r["collide"], r["worst_n"], r["fails"]])
    print(f"\nper-generator census -> {out}")
