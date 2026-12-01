"""Detect magic jumps and notation splits in generated traces.

Two independent defects, both found in stage 37.5 on 2026-07-25:

**uncomputed_atom** -- a value that appears for the first time in the ANSWER (or
in the final `rw:` that restates the answer) and is never derived by any earlier
line. 37.5 emitted `Cov[0][0]` and `Cov[0][1]`, then produced the full matrix
`[[8/3,−16/3],[−16/3,146/9]]` -- `146/9` is `Cov[1][1]`, which no line computes.
The model cannot do anything with that token but memorise it.

**glyph_split** -- the same number rendered with an ASCII hyphen in one line and
U+2212 in the next. 37.5's derivation said `=-16/3` and its answer said `−16/3`.
That is a pure noise token: the model must learn a translation that carries no
mathematical content, on the load-bearing path to the answer.

Both are scored per stage over many samples. Neither is a proof of a defect --
`uncomputed_atom` in particular can fire on a value that is genuinely a restated
given -- so every flagged stage is confirmed by reading its generator before any
fix. The detector locates; it does not convict.
"""
from __future__ import annotations

import argparse
import random
import re
import sys
from collections import Counter
from fractions import Fraction

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.core.text_norm import fold_dashes
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators.registry import GeneratorRegistry

# A maximal numeric atom: an optional sign, digits, optionally /digits.
# Commas inside numbers (1,000) are stripped before matching.
_ATOM = re.compile(r"-?\d+(?:/\d+)?")
# An ASCII hyphen used as a sign or minus: directly attached to a digit. This
# deliberately ignores hyphens inside identifiers (`depends_on`, `geo_x-y`).
_ASCII_MINUS = re.compile(r"(?<![A-Za-z_])-\d")


def _atoms(text: str) -> set[str]:
    """Numeric atoms, with every comma treated as a separator.

    A thousands comma cannot be told from a list comma by inspection --
    `[347/16,−9/16]` and `16,171` are locally identical -- so no rule can strip
    one without fusing the other. Splitting on every comma is applied to the
    answer and the derivation alike, so a thousands-formatted value simply
    splits the same way on both sides and still matches.
    """
    return set(_ATOM.findall(fold_dashes(text)))


def _is_trivial(atom: str) -> bool:
    """Single-digit integers collide by chance; they are not evidence."""
    body = atom.lstrip("-")
    return "/" not in body and len(body) <= 1


# Operators whose presence means the line performs arithmetic rather than
# merely exhibiting a value. `/` is excluded: in this DSL it is fraction
# notation, not a division step.
_OPERATORS = set("+×÷·^Σ√²³∏∫*")
# Function application is arithmetic too: `lcm(2,5)=10` and `area2(A,B,C)=12`
# compute their values even though no operator glyph appears. Omitting this
# reported most of bands 19/21/26/28 as magic jumps, which they are not.
_FUNCALL = re.compile(r"[A-Za-z_][A-Za-z_0-9]*\s*\(")
# A minus is a SIGN (part of a literal) when it opens a term; otherwise it is a
# binary subtraction and counts as an operator.
_SIGN_POSITION = re.compile(r"(?:^|[\[(,=:])\s*[-−]")


_RATIONAL = re.compile(r"^[−-]?\d+(?:/\d+)?$")


def _reduces(line: str) -> bool:
    """True when the line equates two numerically equal numbers.

    `m=62/38=31/19` introduces 31 and 19 with no operator glyph -- `/` is
    fraction notation, not division -- but it is a reduction to lowest terms,
    which is a real transformation of a value the line already states. Without
    this, every reduction reads as a magic jump and the detector cries wolf on
    exactly the stages that were fixed properly.

    KNOWN LIMITATION: only bare rationals are recognised, so a reduction whose
    values carry a symbol -- `A=165π/180=11π/12`, `V=243π` -- still reads as a
    jump. Bands 63-64 flag ~15% on this alone. Treat a flag on a symbol-bearing
    line as unproven, not as a defect.
    """
    # Strip the `$...$` math wrapper first. Several bands (63-70 geometry)
    # render lines as `$x=4/8=1/2$`, which left a trailing `$` on the last side
    # so it never matched a bare rational -- meaning NO reduction in that
    # dialect was ever recognised, and every one of them counted as a magic
    # jump. Reported by the 64.7-64.12 rebuild; confirmed here.
    values = []
    for side in re.split(r"[=≤≥<>]", fold_dashes(line).replace("$", "")):
        side = side.strip()
        if _RATIONAL.fullmatch(side):
            try:
                values.append(Fraction(side))
            except (ValueError, ZeroDivisionError):
                pass
    return len(values) >= 2 and len(set(values)) < len(values)


def _is_bare_restatement(line: str, atom: str) -> bool:
    """True when `line` exhibits `atom` inside a literal with no arithmetic.

    `rw: Cov=[[8/3,−16/3],[−16/3,146/9]]` is bare -- it displays four values and
    computes none of them. `eval: Cov[0][0]=Σ(x−x̄)²/3=2/9` is not, because the
    line carries the operation that produces the value.
    """
    if _reduces(line):
        return False
    # The op label (`descent_step:`, `derive_property:`) is not part of the
    # payload and its underscore must not read as a function call.
    payload = line.split(":", 1)[1] if ":" in line else line
    if _FUNCALL.search(payload):
        return False
    stripped = _SIGN_POSITION.sub("=", payload)
    if any(ch in _OPERATORS for ch in stripped):
        return False
    return not any(ch in "-−" for ch in stripped)


def _generator(stage: str):
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    return GeneratorRegistry.get(names[0]) if names else None


def audit_stage(stage: str, samples: int) -> dict | None:
    gen = _generator(stage)
    if gen is None:
        return None
    uncomputed = 0
    glyph_split = 0
    ok = 0
    examples: Counter[str] = Counter()
    for seed in range(samples):
        try:
            problem = gen.generate(_rng=random.Random(seed))
        except Exception as exc:  # a stage that cannot generate is broken too
            return {"stage": stage, "error": f"{type(exc).__name__}: {exc}"}
        lines = [step.content for step in problem.steps]
        if not lines:
            continue
        ok += 1

        # --- glyph split: ASCII minus anywhere in a trace body.
        body = "\n".join(lines)
        if _ASCII_MINUS.search(body):
            glyph_split += 1

        # --- uncomputed atom: an answer value whose FIRST appearance in the
        # trace is a bare restatement -- a line that just exhibits the value
        # with no operation producing it.
        #
        # This distinguishes 37.5 from 37.1, which the cruder "absent from all
        # lines" rule could not. Both stages first show their answer components
        # inside a literal container (`rw: Cov=[[...]]`, `rw: p=(...)`), but
        # 37.1 has computed the divisor on the line above and its goal states
        # `p=w/Sw`, so each component is one visible division away, whereas
        # 37.5 never mentions Cov[1][1] in any form. The discriminator is
        # whether an EARLIER line carries an operator applied to the value's
        # own subexpression -- so we record where each atom debuts and let a
        # human read it, rather than pretending a regex can rule on it.
        answer_atoms = {a for a in _atoms(str(problem.answer)) if not _is_trivial(a)}
        for atom in sorted(answer_atoms):
            debut = next((ln for ln in lines if atom in _atoms(ln)), None)
            if debut is None or debut.startswith("answer:"):
                uncomputed += 1
                examples[f"{atom} @answer"] += 1
                break
            if _is_bare_restatement(debut, atom):
                uncomputed += 1
                examples[f"{atom} @ {debut[:52]}"] += 1
                break

    if not ok:
        return None
    return {
        "stage": stage,
        "samples": ok,
        "uncomputed_rate": uncomputed / ok,
        "glyph_rate": glyph_split / ok,
        "examples": [a for a, _ in examples.most_common(3)],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stages", nargs="*", help="explicit stage list")
    parser.add_argument("--min-band", type=int, default=37,
                        help="lowest parent band to scan (default 37: the frozen frontier)")
    parser.add_argument("--max-band", type=int, default=84)
    parser.add_argument("--samples", type=int, default=60)
    parser.add_argument("--threshold", type=float, default=0.25,
                        help="report a stage when either rate exceeds this")
    args = parser.parse_args()

    if args.stages:
        stages = args.stages
    else:
        stages = []
        for stage, config in sorted(SUBSTAGE_CONFIGS.items()):
            if "." not in stage or not stage.replace(".", "").isdigit():
                continue
            if args.min_band <= config.parent_stage <= args.max_band:
                stages.append(stage)

    rows = []
    for stage in stages:
        result = audit_stage(stage, args.samples)
        if result is None:
            continue
        if "error" in result:
            print(f"  ERROR {result['stage']}: {result['error']}", file=sys.stderr)
            continue
        rows.append(result)

    flagged = [r for r in rows
               if r["uncomputed_rate"] > args.threshold or r["glyph_rate"] > args.threshold]
    flagged.sort(key=lambda r: (-r["uncomputed_rate"], -r["glyph_rate"]))

    print(f"scanned {len(rows)} stages, {len(flagged)} flagged "
          f"(threshold {args.threshold:.0%}, {args.samples} samples each)\n")
    print(f"{'stage':>8}  {'uncomputed':>10}  {'ascii-minus':>11}  examples")
    for r in flagged:
        print(f"{r['stage']:>8}  {r['uncomputed_rate']:>9.0%}  {r['glyph_rate']:>10.0%}  "
              f"{','.join(r['examples'])}")

    n_unc = sum(1 for r in rows if r["uncomputed_rate"] > args.threshold)
    n_gly = sum(1 for r in rows if r["glyph_rate"] > args.threshold)
    print(f"\nuncomputed-atom stages: {n_unc}")
    print(f"ascii-minus stages:     {n_gly}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
