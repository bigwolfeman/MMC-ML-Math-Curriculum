#!/usr/bin/env python3
"""Consolidated trace-quality audit over the generated_samples/dsl_rewrite dump.

Six detectors, all read-only, all computed from the dumped .md samples so a
re-run after a fix is measured exactly the same way as the baseline:

  ceremony   fraction of the trace body that is byte-identical across all
             samples of a stage.  1.00 == the answer is a magic jump from
             ``given:``; the reasoning carries zero problem-specific content.
  leak       fraction of samples whose answer string appears verbatim in the
             question (answer copyable without reasoning).
  value_leak same, but after stripping a leading ``name=`` label from the
             answer.  ``net=1`` never appears verbatim in a question that
             plainly states ``= 1``, so the verbatim test alone scored 35
             copy-the-answer stages a clean 0%.
  guess      modal-answer share -- how often you win by always guessing the
             most common answer.
  collide    samples whose ``<|k|>`` step indices repeat (traces >10 lines wrap
             the 10-token step vocab, making step position ambiguous).
  dup        stages that are >=90% the same (given, answer) problem set as a
             sibling stage, via union-find over pairwise overlap.

Usage:
    python scratchpad/trace_audit.py                 # all bands present
    python scratchpad/trace_audit.py 13 35           # band range
    python scratchpad/trace_audit.py 13 35 --csv out.csv
"""
from __future__ import annotations

import argparse
import collections
import csv
import glob
import itertools
import os
import re
import sys

ROOT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "generated_samples",
    "dsl_rewrite",
)

STEP_RE = re.compile(r"^<\|(\d)\|> (.*)$", re.M)
Q_RE = re.compile(r"^Q: (.*)$", re.M)
A_RE = re.compile(r"^A: (.*)$", re.M)
FAMILY_RE = re.compile(r"family=[^;]*;?")
WS_RE = re.compile(r"\s+")

# Thresholds that define a finding.  Kept here so the baseline and every
# post-fix re-run agree on what "broken" means.
CEREMONY_HI = 0.80
LEAK_HI = 0.50
GUESS_HI = 0.50
DUP_HI = 0.90


def _norm(text: str) -> str:
    """Normalise a given/answer surface for cross-stage comparison."""
    return WS_RE.sub(" ", FAMILY_RE.sub("", text)).strip().lower()


def _norm_minus(text: str) -> str:
    """Fold unicode minus and drop spaces so leak-testing is not defeated by
    cosmetic formatting differences between the question and the answer."""
    return text.replace("\u2212", "-").replace(" ", "")


LABEL_RE = re.compile(r"^([A-Za-z_][A-Za-z_0-9]*)\s*=\s*(.+)$", re.S)


def _unlabelled(answer: str) -> str:
    """Strip a leading ``name=`` label from an answer, returning the bare value.

    Measured 2026-07-25: the verbatim-leak test alone under-reports badly,
    because many stages answer with a labelled value (``net=1``, ``w=3-2i``,
    ``brier=659/1600``). The question states the VALUE, so the model only has
    to copy it, but the literal string ``w=3-2i`` never appears in the question
    and the stage scores a clean 0% leak. 35 stages across 13 bands were hidden
    this way. Returns "" when there is no label, or when the bare value is a
    single character -- a lone '0' or '1' matches incidental prose digits and
    would be a false positive.
    """
    match = LABEL_RE.match(answer.strip())
    if not match:
        return ""
    value = match.group(2).strip()
    return value if len(value) >= 2 else ""


class Stage:
    __slots__ = ("stage", "band", "ceremony", "leak", "vleak", "guess",
                 "collide", "n", "steps", "uniq_a", "uniq_q", "top", "problems")

    def __init__(self, stage: str, band: int) -> None:
        self.stage = stage
        self.band = band


def parse_stage(path: str) -> Stage | None:
    band_txt = path.split("band_")[1].split(os.sep)[0]
    try:
        band = int(band_txt)
    except ValueError:
        return None
    st = Stage(os.path.basename(path)[len("stage_"):-len(".md")], band)

    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    samples = text.split("## sample ")[1:]
    if not samples:
        return None

    bodies: list[list[str]] = []
    answers: list[str] = []
    questions: list[str] = []
    problems: set[tuple[str, str]] = set()
    leak = 0
    vleak = 0
    collide = 0
    step_counts: list[int] = []

    for sample in samples:
        steps = STEP_RE.findall(sample)
        idx = [i for i, _ in steps]
        lines = [ln for _, ln in steps]
        if idx and len(idx) != len(set(idx)):
            collide += 1
        step_counts.append(len(lines))
        # the reasoning body excludes the answer line: that is the target,
        # not the reasoning, and would otherwise mask a constant body.
        bodies.append([ln for ln in lines if not ln.startswith("answer:")])

        q = Q_RE.search(sample)
        a = A_RE.search(sample)
        if not (q and a):
            continue
        ans = a.group(1).strip()
        answers.append(ans)
        questions.append(q.group(1).strip())
        norm_q = _norm_minus(q.group(1))
        if _norm_minus(ans) and _norm_minus(ans) in norm_q:
            leak += 1
        bare = _unlabelled(ans)
        if bare and _norm_minus(bare) in norm_q:
            vleak += 1
        given = next((ln for ln in lines if ln.startswith("given:")), "")
        problems.add((_norm(given), _norm(ans)))

    if not answers:
        return None

    usable = [b for b in bodies if b]
    if usable:
        width = min(len(b) for b in usable)
        const = sum(1 for i in range(width)
                    if len({b[i] for b in usable}) == 1)
        st.ceremony = const / width if width else 0.0
    else:
        st.ceremony = 0.0

    counts = collections.Counter(answers)
    st.n = len(answers)
    st.leak = leak / len(answers)
    st.vleak = vleak / len(answers)
    st.guess = counts.most_common(1)[0][1] / len(answers)
    st.collide = collide
    st.uniq_a = len(counts)
    st.uniq_q = len(set(questions))
    st.steps = sum(step_counts) / len(step_counts)
    st.top = counts.most_common(1)[0][0]
    st.problems = problems
    return st


def find_duplicates(stages: list[Stage]) -> dict[str, list[str]]:
    """Union-find over stages sharing >=DUP_HI of their problem instances."""
    parent = {s.stage: s.stage for s in stages}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    by_name = {s.stage: s.problems for s in stages}
    for a, b in itertools.combinations(sorted(by_name), 2):
        pa, pb = by_name[a], by_name[b]
        if not pa or not pb:
            continue
        if len(pa & pb) / min(len(pa), len(pb)) >= DUP_HI:
            parent[find(a)] = find(b)

    groups: dict[str, list[str]] = collections.defaultdict(list)
    for name in by_name:
        groups[find(name)].append(name)
    return {k: sorted(v) for k, v in groups.items() if len(v) > 1}


def stage_sort_key(stage: str):
    out = []
    for part in stage.split("."):
        out.append((0, int(part)) if part.isdigit() else (1, part))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lo", nargs="?", type=int, default=0, help="lowest band")
    ap.add_argument("hi", nargs="?", type=int, default=999, help="highest band")
    ap.add_argument("--csv", help="write the full per-stage table here")
    args = ap.parse_args()

    stages = []
    for path in sorted(glob.glob(os.path.join(ROOT, "band_*", "stage_*.md"))):
        st = parse_stage(path)
        if st and args.lo <= st.band <= args.hi:
            stages.append(st)

    if not stages:
        print(f"no stages found in bands {args.lo}-{args.hi} under {ROOT}",
              file=sys.stderr)
        return 1

    stages.sort(key=lambda s: stage_sort_key(s.stage))
    total = len(stages)
    print(f"=== trace audit: bands {args.lo}-{args.hi} | {total} stages ===\n")

    # --- ceremony -----------------------------------------------------------
    by_band = collections.defaultdict(list)
    for s in stages:
        by_band[s.band].append(s.ceremony)
    print("--- CEREMONY (mean fraction of trace body that is constant) ---")
    for band in sorted(by_band):
        vals = by_band[band]
        mean = sum(vals) / len(vals)
        flag = "  <== CEREMONY BAND" if mean >= CEREMONY_HI else ""
        print(f"  band {band:>2}: {mean:.2f} {'#' * int(mean * 40)}{flag}")
    cer = [s for s in stages if s.ceremony >= CEREMONY_HI]
    print(f"\n  stages >={CEREMONY_HI:.0%} constant body: {len(cer)}/{total} "
          f"({100 * len(cer) / total:.0f}%)")

    # --- leak ---------------------------------------------------------------
    leaks = sorted((s for s in stages if s.leak >= LEAK_HI),
                   key=lambda s: -s.leak)
    print(f"\n--- ANSWER LEAK (answer verbatim in question) ---")
    print(f"  stages leaking >={LEAK_HI:.0%}: {len(leaks)}/{total}; "
          f"~100%: {sum(1 for s in stages if s.leak >= 0.95)}")
    for s in leaks[:25]:
        print(f"    {s.stage:<9} {s.leak * 100:3.0f}%  top={s.top[:38]!r}")

    # --- label-masked leak ---------------------------------------------------
    # An answer written `net=1` / `w=3-2i` never appears verbatim in a question
    # that plainly states the value, so the check above scores it a clean 0%.
    # Strip the label and the copy is obvious. These are counted separately
    # because they were invisible to every earlier audit.
    hidden = sorted((s for s in stages if s.vleak >= LEAK_HI and s.vleak > s.leak),
                    key=lambda s: -s.vleak)
    print(f"\n--- LABEL-MASKED ANSWER LEAK (value in question, label hides it) ---")
    print(f"  stages hidden from the verbatim test: {len(hidden)}/{total}")
    for s in hidden[:25]:
        print(f"    {s.stage:<9} value-leak {s.vleak * 100:3.0f}% "
              f"(verbatim reported {s.leak * 100:3.0f}%)  top={s.top[:30]!r}")

    # --- guessable ----------------------------------------------------------
    guess = sorted((s for s in stages if s.guess >= GUESS_HI),
                   key=lambda s: -s.guess)
    print(f"\n--- GUESSABLE (modal answer share) ---")
    print(f"  stages with modal >={GUESS_HI:.0%}: {len(guess)}/{total}; "
          f"single-answer: {sum(1 for s in stages if s.uniq_a == 1)}")
    for s in guess[:25]:
        print(f"    {s.stage:<9} modal={s.guess:.2f} uniqA={s.uniq_a:<3} "
              f"top={s.top[:38]!r}")

    # --- step-index collision ----------------------------------------------
    coll = [s for s in stages if s.collide]
    print(f"\n--- STEP-INDEX COLLISION (trace >10 lines wraps the step vocab) ---")
    print(f"  stages affected: {len(coll)}; samples: {sum(s.collide for s in coll)}")
    for s in sorted(coll, key=lambda s: -s.collide)[:12]:
        print(f"    {s.stage:<9} {s.collide} samples, mean {s.steps:.1f} steps")

    # --- duplicates ---------------------------------------------------------
    dups = find_duplicates(stages)
    redundant = sum(len(v) - 1 for v in dups.values())
    print(f"\n--- DUPLICATE STAGES (>={DUP_HI:.0%} shared problem instances) ---")
    print(f"  redundant stages: {redundant}/{total} "
          f"({100 * redundant / total:.0f}%) in {len(dups)} clusters")
    for group in sorted(dups.values(), key=lambda g: -len(g))[:12]:
        print("    " + ", ".join(group))

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["stage", "band", "ceremony", "leak", "value_leak", "guess",
                        "uniq_answers", "uniq_questions", "mean_steps",
                        "collide_samples", "modal_answer"])
            for s in stages:
                w.writerow([s.stage, s.band, f"{s.ceremony:.3f}",
                            f"{s.leak:.3f}", f"{s.vleak:.3f}", f"{s.guess:.3f}", s.uniq_a,
                            s.uniq_q, f"{s.steps:.2f}", s.collide, s.top])
        print(f"\n[csv] wrote {args.csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
