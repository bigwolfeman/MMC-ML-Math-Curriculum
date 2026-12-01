#!/usr/bin/env python3
"""SNR / near-single-trace diversity audit for the proof band (stages 24-27).

Signal-to-noise theory (CLAUDE.md): a generator whose output space is tiny
teaches the model to MEMORIZE one token sequence instead of learning the
transformation. The correct memorization signal is LITERAL uniqueness of the
whole training target (question + trace + answer), NOT answer-value diversity:

  * A proof stage can have a CONSTANT answer (a predicate like
    ``concyclic(A,B,C,D)`` or a tag like ``normalized``) and still be high-SNR
    if the trace/coordinates vary every sample. Answer diversity false-alarms here.
  * Digit-NORMALIZED trace uniqueness also misleads: "one skeleton, varying
    operands" (e.g. arithmetic ``a mod k``) is the GOOD high-SNR pattern, not a
    problem. Only a near-constant LITERAL trace is memorization.

So the verdict metric is ``lit_u`` = unique literal (question, trace, answer)
tuples over N samples. ``skel_u`` (digit-normalized trace) is reported alongside
as structural context. A generator is FLAGGED when lit_u is small relative to N:
the model would see the same exact sequence over and over.
"""
from __future__ import annotations

import re
import sys

import os  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f"{REPO}/src")

import olympiad_data.generators  # noqa: F401,E402  (fires @register)
from olympiad_data.generators.registry import GeneratorRegistry  # noqa: E402

ROOTS = {24, 25, 26, 27}
N = 64
_DIGITS = re.compile(r"\d+")


def _root(stage) -> int | None:
    try:
        return int(str(stage).split(".", 1)[0])
    except ValueError:
        return None


def _skeleton(text: str) -> str:
    return _DIGITS.sub("#", str(text))


def main() -> int:
    names = GeneratorRegistry.list_all()
    rows = []
    errors = []
    flag_threshold = max(4, N // 8)  # literal targets must vary in >1/8 of samples
    for name in names:
        gen = GeneratorRegistry.get(name)
        if _root(getattr(gen, "stage", None)) not in ROOTS:
            continue
        literal, skeletons, answers = set(), set(), set()
        n_ok = 0
        for i in range(N):
            d = i / (N - 1)
            try:
                p = gen.generate(difficulty=d)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{name} d={d:.2f}: {type(exc).__name__}: {exc}")
                continue
            n_ok += 1
            trace = "\n".join(str(s.content) for s in p.steps)
            literal.add((p.question_template, trace, str(p.answer)))
            skeletons.add(_skeleton(trace))
            answers.add(str(p.answer))
        rows.append((str(gen.stage), name, n_ok, len(literal), len(skeletons), len(answers)))

    rows.sort(key=lambda r: (r[3], r[4]))  # lit_u, then skel_u
    print(f"proof-band generators sampled: {len(rows)} (N={N} each)")
    print(f"flag threshold: lit_u <= {flag_threshold} (near-constant literal target)\n")
    print(f"{'stage':<8}{'lit_u':>6}{'skel_u':>7}{'ans_u':>6}  generator")
    for stage, name, n_ok, lit_u, skel_u, ans_u in rows:
        flag = ""
        if lit_u == 1:
            flag = "  <== SEVERE (single literal target)"
        elif lit_u <= flag_threshold:
            flag = "  <== low literal diversity"
        note = "" if n_ok == N else f"  [only {n_ok}/{N} generated]"
        print(f"{stage:<8}{lit_u:>6}{skel_u:>7}{ans_u:>6}  {name}{flag}{note}")

    flagged = [r for r in rows if r[3] <= flag_threshold]
    print(f"\nflagged (lit_u <= {flag_threshold}): {len(flagged)}")
    for stage, name, _n, lit_u, skel_u, _a in flagged:
        print(f"  {stage} {name}: {lit_u} literal / {skel_u} skeleton targets in {N} samples")
    if errors:
        print(f"\n[!] {len(errors)} generation errors:")
        for err in errors[:20]:
            print(f"    {err}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
