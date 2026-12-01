"""Is the trace SHAPE a deterministic function of the question?

This is the detector the pretraining contract has been missing. Everything else
we own tests the *value* channel; nothing tests the *structure* channel:

| existing detector          | catches                              | misses                       |
|----------------------------|--------------------------------------|------------------------------|
| exact-question collision   | same question -> different ANSWER    | different TRACE              |
| groundedness scan          | question does not state its data     | states data, not which BRANCH|
| ungrounded-operator        | an undisclosed operator choice       | any other undisclosed choice |
| `strict_grounding`         | ungrounded VALUES                    | ungrounded STRUCTURE         |

The contract (root CLAUDE.md, maintainer 2026-07-26) has two halves that pull in
opposite directions:

    trace SHAPE  -- MUST be determined by the question, else the target is
                    non-unique at that position and the stage is unlearnable.
    answer VALUE -- MUST NOT be determined by the question, else there is
                    nothing to learn.

So a stage that draws a hidden branch -- a case-split the question never
discloses, an operator sampled but not stated -- puts two different tokens at
the same position across draws. No amount of correctness fixes that; it is
unlearnable by construction. The known instance of this defect is 27.4, which
drew `op=±` while one question template omitted the operator.

## Why this is two tiers, not one

The naive test ("do all draws share one verb sequence?") is WRONG, and reporting
it as a violation would be a false-positive machine. Branching that is *forced
by the stated data* is legal and deliberate -- deterministic dead-ends exist in
~4.2% of stages by design. `case:` splits whose count follows from the given
numbers are fine. The question fixes the PROCEDURE; running that procedure on
different data may legitimately take different numbers of steps.

What is illegal is a shape difference the question does not account for.
Distinguishing those automatically is not decidable from strings alone, so:

**TIER 1 -- HARD VIOLATION, zero false positives.** Two draws whose question
text is byte-identical but whose verb sequences differ. Identical question =>
identical information => the shape difference cannot come from the data, so it
came from the RNG. Every hit is a real bug. This mirrors the exact-question
collision test already used for answers, which the repo treats as the decisive
one. Its weakness is recall: heavily-spun or wide-parameter stages rarely
collide.

**TIER 2 -- REVIEW FLAG, not a verdict.** Numerals masked out of the question,
so draws sharing a phrasing skeleton land in one bucket. Multiple shapes there
mean the procedure's step count varies with the data. That is *usually legal*.
It is reported ranked, with a concrete example pair, so a human can ask the only
question that matters: **is this branch a consequence of the stated data, or of
a hidden draw?** Do not quote Tier 2 counts as defects.

Tier 1 is the gate. Tier 2 is the worklist.
"""
from __future__ import annotations

import argparse
import random
import re
import sys
import traceback
from collections import defaultdict

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

# Numerals, including the U+2212 minus the trace renderers emit and comma
# thousands separators, collapse to a single placeholder so that two draws of
# the same phrasing share a skeleton.
_NUMERAL = re.compile(r"[−-]?\d[\d,]*(?:\.\d+)?(?:/\d+)?")


def _verb_sequence(problem) -> tuple[str, ...]:
    """The ordered logical skeleton of a trace: verbs only, payloads dropped.

    Payloads are where the VALUES live, and values are supposed to vary -- that
    is the half of the contract we want to be true. Comparing them would flag
    every healthy stage. Only the verb and its order carry shape.
    """
    verbs: list[str] = []
    for step in problem.steps:
        op = getattr(step, "operation", None)
        if not op:
            # Generators predating the DSL emit `verb: payload` as raw content.
            head = str(getattr(step, "content", "")).split(":", 1)[0]
            op = head.strip() or "?"
        verbs.append(str(op))
    return tuple(verbs)


def _skeleton(question: str) -> str:
    return _NUMERAL.sub("#", question or "")


def _all_stages() -> list[str]:
    stages: list[str] = []
    for major in range(0, 90):
        for minor in range(0, 40):
            stage = f"{major}.{minor}" if minor else str(major)
            try:
                if GeneratorRegistry.for_stage(stage, instantiate=False):
                    stages.append(stage)
            except Exception:
                continue
    return stages


def audit_stage(stage: str, draws: int) -> dict | None:
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    if not names:
        return None
    generator = GeneratorRegistry.get(names[0])

    exact: dict[str, set] = defaultdict(set)
    skel: dict[str, set] = defaultdict(set)
    # One representative draw per (bucket, shape) so a report can show the pair
    # that proves the finding rather than asserting it.
    sample: dict[tuple, str] = {}
    shapes: set[tuple[str, ...]] = set()
    errors = 0

    for seed in range(draws):
        try:
            problem = generator.generate(_rng=random.Random(seed))
        except Exception:
            errors += 1
            continue
        question = problem.question_template or ""
        shape = _verb_sequence(problem)
        shapes.add(shape)
        exact[question].add(shape)
        sk = _skeleton(question)
        skel[sk].add(shape)
        sample.setdefault((sk, shape), question)

    hard = {q: sh for q, sh in exact.items() if len(sh) > 1}
    soft = {s: sh for s, sh in skel.items() if len(sh) > 1}
    return {
        "stage": stage,
        "generator": names[0],
        "draws": draws,
        "errors": errors,
        "shapes": len(shapes),
        "hard": hard,
        "soft": soft,
        "skel_buckets": len(skel),
        "sample": sample,
    }


def _shape_diff(a: tuple[str, ...], b: tuple[str, ...]) -> str:
    """Describe how two skeletons differ, so a reader can triage without rerunning."""
    if len(a) != len(b):
        from collections import Counter

        extra = Counter(b) - Counter(a)
        missing = Counter(a) - Counter(b)
        bits = []
        if extra:
            bits.append("+" + ",".join(f"{k}x{v}" for k, v in sorted(extra.items())))
        if missing:
            bits.append("-" + ",".join(f"{k}x{v}" for k, v in sorted(missing.items())))
        return f"len {len(a)}->{len(b)} " + " ".join(bits)
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return f"position {i}: {x!r} vs {y!r} (same length -- REORDER/SWAP)"
    return "identical"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--draws", type=int, default=60)
    parser.add_argument("--stages", nargs="*", help="specific stages; default all")
    parser.add_argument("--tier2", action="store_true",
                        help="also print the Tier 2 review worklist")
    parser.add_argument("--limit", type=int, default=25,
                        help="max Tier 2 stages to print")
    args = parser.parse_args()

    stages = args.stages or _all_stages()
    print(f"Auditing {len(stages)} stages x {args.draws} draws for trace-shape "
          f"determinism\n")

    results = []
    for stage in stages:
        try:
            res = audit_stage(stage, args.draws)
        except Exception:
            print(f"  {stage}: HARNESS ERROR", file=sys.stderr)
            traceback.print_exc(limit=2, file=sys.stderr)
            continue
        if res:
            results.append(res)

    violations = [r for r in results if r["hard"]]
    print("=" * 78)
    print("TIER 1 -- HARD VIOLATIONS (identical question, different trace shape)")
    print("=" * 78)
    if not violations:
        print("None. No stage was caught emitting two shapes for one question.")
        print("NOTE: this is a precision-first test. Absence of Tier 1 hits is")
        print("      NOT proof of compliance -- stages whose questions never")
        print("      collide cannot be caught by it. Check `collisions` below.")
    for r in sorted(violations, key=lambda r: -len(r["hard"])):
        print(f"\n{r['stage']} ({r['generator']}): {len(r['hard'])} colliding "
              f"question(s), {r['shapes']} distinct shapes")
        question, shapeset = next(iter(r["hard"].items()))
        listed = sorted(shapeset)
        print(f"    Q: {question[:110]}")
        print(f"    {_shape_diff(listed[0], listed[1])}")

    # How much of the corpus Tier 1 could even speak to.
    testable = [r for r in results if r["skel_buckets"] < r["draws"] - r["errors"]]
    print(f"\nTier 1 coverage: {len(results)} stages audited; "
          f"{len(violations)} violations.")
    print(f"Stages whose questions repeat enough to be Tier-1 testable: "
          f"{len(testable)}")

    if args.tier2:
        flagged = [r for r in results if r["soft"] and not r["hard"]]
        flagged.sort(key=lambda r: -r["shapes"])
        print("\n" + "=" * 78)
        print("TIER 2 -- REVIEW WORKLIST (shape varies within a phrasing skeleton)")
        print("=" * 78)
        print("NOT defects. Data-forced branching is legal. Ask of each: is the")
        print("branch a consequence of the STATED DATA, or of a hidden draw?\n")
        for r in flagged[:args.limit]:
            print(f"{r['stage']:>7} ({r['generator']}): {r['shapes']} shapes "
                  f"across {len(r['soft'])} skeleton bucket(s)")
            sk, shapeset = max(r["soft"].items(), key=lambda kv: len(kv[1]))
            listed = sorted(shapeset)
            print(f"         {_shape_diff(listed[0], listed[1])}")
            q = r["sample"].get((sk, listed[0]))
            if q:
                print(f"         e.g. {q[:100]}")
        print(f"\n{len(flagged)} stages on the Tier 2 worklist "
              f"(showing {min(len(flagged), args.limit)}).")

    broken = [r for r in results if r["errors"]]
    if broken:
        print(f"\n{len(broken)} stage(s) raised on some draws (not shape "
              f"findings): " + ", ".join(f"{r['stage']}x{r['errors']}"
                                         for r in broken[:12]))

    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
