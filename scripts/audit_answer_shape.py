"""Census the SHAPE of every stage's answer, and what shape can measure.

The curriculum grades one way: exact match on `<|A|>...<|/A|>` (`gen_em`). That
is fine for a number and useless for a proof, so the shape of the answers is a
hard ceiling on what the metric can ever tell us. This counts the ceiling.

The distinction that matters is not "scalar vs not". It is:

**COMPUTED VALUE** -- the answer is the output of a procedure. Getting it right
means executing the procedure. Almost all of this corpus.

**WITNESS** -- the answer is an object that CERTIFIES a claim: a counterexample,
an extremal configuration, a construction, a splitting index. Getting it right
means searching a space and knowing what disqualifies a candidate. A witness is
a short string, so `gen_em` grades it exactly as cheaply as a number -- but
producing one is proof-shaped work. This is the cheap bridge from an
AIME-shaped metric toward an IMO-shaped goal, and it needs no second grading
channel.

**VERDICT** -- yes/no. Exactly one bit, so a coin flip scores 50% and the metric
cannot distinguish reasoning from luck at all.

Shape is read off the answer string; the value/witness split cannot be, so it is
approximated by the question's interrogative (`for which`, `find a`, `smallest`,
`counterexample`) and reported separately as a lower bound. Read the flagged
stages before quoting the number.
"""
from __future__ import annotations

import argparse
import random
import re
import sys
from collections import Counter, defaultdict

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators.registry import GeneratorRegistry

_INT = re.compile(r"^[−-]?\d[\d,]*$")
_RATIONAL = re.compile(r"^[−-]?\d+/\d+$")
_DECIMAL = re.compile(r"^[−-]?\d+\.\d+$")
_VERDICT = frozenset({"yes", "no", "true", "false", "valid", "invalid",
                      "consistent", "inconsistent", "converges", "diverges"})
_TUPLE = re.compile(r"^[\[(].*[\])]$")
_LABELLED = re.compile(r"^[A-Za-z_][\w]*\s*=")
_SYMBOLIC = re.compile(r"[a-zA-Z]")

# Interrogatives that ask for an OBJECT certifying a claim rather than the
# output of a procedure. Deliberately narrow: a false positive here overstates
# how proof-shaped the corpus already is, which is the error that matters.
_WITNESS_ASK = re.compile(
    r"\bfor which\b|\bcounterexample\b|\bexhibit\b|\bconstruct\b|\bwitness\b"
    r"|\bsmallest\b|\blargest\b|\bminimum\b|\bmaximum\b|\bextremal\b"
    r"|\bfind an?\b.*\bsuch that\b",
    re.IGNORECASE,
)


def classify(answer: str) -> str:
    a = answer.strip()
    if a.startswith("rejected:"):
        return "rejection"
    if a.lower() in _VERDICT:
        return "verdict"
    if _INT.match(a):
        return "integer"
    if _RATIONAL.match(a):
        return "rational"
    if _DECIMAL.match(a):
        return "decimal"
    if _LABELLED.match(a):
        return "labelled"
    if _TUPLE.match(a):
        return "tuple/matrix"
    if _SYMBOLIC.search(a):
        return "symbolic"
    return "other"


def audit_stage(stage: str, samples: int) -> dict | None:
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    if not names:
        return None
    gen = GeneratorRegistry.get(names[0])
    shapes: Counter[str] = Counter()
    answers: set[str] = set()
    witness_asks = 0
    ok = 0
    for seed in range(samples):
        try:
            problem = gen.generate(_rng=random.Random(seed))
        except Exception:
            return {"stage": stage, "error": True}
        ok += 1
        answer = str(problem.answer)
        answers.add(answer)
        shapes[classify(answer)] += 1
        if _WITNESS_ASK.search(problem.question_template):
            witness_asks += 1
    if not ok:
        return None
    return {
        "stage": stage,
        "shape": shapes.most_common(1)[0][0],
        "distinct": len(answers),
        "witness_rate": witness_asks / ok,
        "samples": ok,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=40)
    parser.add_argument("--min-band", type=int, default=2)
    parser.add_argument("--max-band", type=int, default=84)
    args = parser.parse_args()

    rows = []
    for stage, config in sorted(SUBSTAGE_CONFIGS.items()):
        if "." not in stage or not stage.replace(".", "").isdigit():
            continue
        if not args.min_band <= config.parent_stage <= args.max_band:
            continue
        result = audit_stage(stage, args.samples)
        if result and "error" not in result:
            rows.append(result)

    total = len(rows)
    by_shape = Counter(r["shape"] for r in rows)
    print(f"{total} stages, {args.samples} draws each\n")
    print("ANSWER SHAPE (dominant per stage)")
    for shape, count in by_shape.most_common():
        print(f"  {shape:<14} {count:>4}  {count / total:>5.1%}")

    # What the metric can measure, per shape.
    scalar = sum(by_shape[s] for s in ("integer", "rational", "decimal"))
    onebit = by_shape["verdict"] + by_shape["rejection"]
    print(f"\n  short scalar (int/rational/decimal)   {scalar:>4}  {scalar / total:>5.1%}")
    print(f"  ONE BIT (verdict/rejection)           {onebit:>4}  {onebit / total:>5.1%}"
          f"   <- a coin flip scores 50% here")
    print(f"  structured (tuple/matrix/labelled)    "
          f"{by_shape['tuple/matrix'] + by_shape['labelled']:>4}")
    print(f"  symbolic                              {by_shape['symbolic']:>4}")

    witness = [r for r in rows if r["witness_rate"] >= 0.5]
    print(f"\nWITNESS-SHAPED ASKS (lower bound, question wording)")
    print(f"  {len(witness)}/{total} = {len(witness) / total:.1%} of stages ask for an "
          f"object that certifies a claim")
    bands: dict[int, int] = defaultdict(int)
    for r in witness:
        bands[int(r["stage"].split(".")[0])] += 1
    if bands:
        print("  by band: " + ", ".join(f"{b}:{c}" for b, c in sorted(bands.items())))

    # A one-bit answer with few distinct values is the worst case for gen_em.
    coin = [r for r in rows if r["shape"] in ("verdict", "rejection") and r["distinct"] <= 2]
    print(f"\n  {len(coin)} stages are a pure coin flip (<=2 distinct answers, verdict-shaped)")
    for r in coin[:15]:
        print(f"    {r['stage']:>7}  {r['distinct']} distinct")
    if len(coin) > 15:
        print(f"    ... and {len(coin) - 15} more")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
