#!/usr/bin/env python3
"""Do generators actually GENERATE, or do they replay canned instances?

Found 2026-07-25 while fixing answer-collapse: stage 64.9 had all five of its
problem types hardcoded to a single fixed instance, and 64.3 had three of four
(one drew from three canned tuples; two were single fixed examples that always
answered "true"). Those stages did not generate problems -- they replayed a
handful. The answer-collapse detector caught them only as a side effect, and it
would have missed a canned generator whose few instances happen to have
different answers.

This asks the question directly: across N distinct seeds, how many DISTINCT
questions does a generator produce? A generator that yields 3 questions from
2,000 seeds is a lookup table, and the model memorises it in one pass regardless
of what the answers look like.

D-12 (2026-07-30 -- REPAIRED 2026-08-01): the detector under-reported by 17x.
Two independent holes, both fixed here.

1. **The saturation test failed at exactly the pool sizes it hunts.** It
   compared distinct counts at 40 draws against 200. A 20-item pool needs ~72
   draws to be fully seen (coupon-collector, 20*H_20 = 72), so 40 draws found
   ~18 and 200 found 20 -- and `20 > 18*1.10 = 19.8` read as "still growing ->
   clean". The docstring's REASONING (prefer saturation over a raw ratio at one
   sample size) was right; the sample sizes implementing it were both far too
   small. The default is now 400/2,000.

   Detection ceiling at the default, from the coupon-collector curve
   E[seen(k)] = N*(1 - exp(-k/N)) and the `<= 1.10x` rule:

       pool  seen@400  seen@2000  flagged
         20        20         20  yes
         30        30         30  yes
        100        98        100  yes
        150       140        150  yes
        200       173        200  NO   <- above the ceiling
        250       200        250  NO

   So this reliably catches pools up to roughly 150 and reports nothing above
   ~200. That is a measured limit, not a claim of completeness: a 300-item
   lookup table still reads as clean. Raising `--samples` moves the ceiling
   proportionally.

2. **Only `names[0]` was examined.** Stages with several generators hid canned
   siblings behind a rich first entry. `for_stage("6.10.5")` returns three
   names; index 0 is rich and indices 1 and 2 have 8 distinct questions each.
   Every registered generator is now scanned and reported by NAME.

3. **It counted PHRASINGS, not instances** (found 2026-08-01 repairing 79.3).
   The verified-goal bands spin their question heavily, so `question_template`
   measures the phrase banks: 79.3 replayed 29 instances behind ~2,000 distinct
   questions and read clean at every sample size. Keyed on the `surface` field
   in `cert_payload` where one exists -- see `instance_key`.

**A small pool is a measurement, not a verdict.** Per the 40.11 ruling a
15-instance pool was raised and DECLINED as acceptable for a refutation drill.
This script says how wide the instance space is; whether that is a defect is a
curriculum call.

The gate that keeps the detector honest is
`tests/generators/test_canned_instance_detector.py`, which builds generators
with a KNOWN pool of exactly N instances and asserts they are flagged. A
detector nobody has seen fail is not evidence of anything.

Usage:
    python scripts/audit_canned_instances.py                 # bands 2-84
    python scripts/audit_canned_instances.py --bands 37 84
    python scripts/audit_canned_instances.py --samples 800
"""
from __future__ import annotations

import argparse
import base64
import collections
import json
import random
import sys
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

import olympiad_data.generators  # noqa: E402,F401
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS  # noqa: E402
from olympiad_data.core.constants import (  # noqa: E402
    DEFAULT_GENERATION_DIFFICULTY,
)
from olympiad_data.generators.registry import GeneratorRegistry  # noqa: E402

# A generator yielding fewer than this fraction of distinct questions is
# replaying rather than generating.
CANNED_RATIO = 0.25

# Draws at the small checkpoint. The large sample is 5x this. Was 40 until the
# D-12 repair, which is below the coupon-collector requirement of every pool
# size the detector exists to find.
DEFAULT_SAMPLES = 400

# Distinct counts within this factor between the two checkpoints mean the space
# stopped producing new instances, i.e. a fixed pool rather than a small-but-open
# space (68.5 yields 16 distinct questions whether you draw 40, 200 or 600 -- a
# pool -- while 64.4 goes 20 -> 38 -> 41, a small space that keeps producing).
SATURATION_TOLERANCE = 1.10


def instance_key(problem) -> str:
    """The generator's INSTANCE, not its phrasing.

    THIRD hole in the same defect, found 2026-08-01 while repairing D-16's 79.3:
    the detector keyed on `question_template`, and the verified-goal bands
    (58-62, 71-84) spin their question hard -- the flavor/view repair alone took
    one stage from 2,101 to 18,109 distinct questions. 79.3 replayed **29**
    instances behind ~2,000 distinct questions and this script called it clean at
    every sample size, because it was measuring the phrase banks.

    Those stages carry the instance verbatim in `cert_payload`'s `surface`
    field, which is also what `verified_goal._question` interpolates into the
    visible text. Everything else has no `cert_payload` and is keyed on the
    question exactly as before, so no non-verified-goal number moves.
    """
    payload = getattr(problem, "cert_payload", None)
    if isinstance(payload, str) and payload.startswith("b64:"):
        try:
            data = json.loads(base64.urlsafe_b64decode(payload[4:]).decode("utf-8"))
            surface = data.get("surface")
        except Exception:
            surface = None
        if isinstance(surface, str) and surface:
            return "surface:" + surface
    return problem.question_template


def _draw(generator, seed: int):
    """One sample, drawn the way TRAINING draws it.

    FOURTH hole in this detector, found 2026-08-01 while repairing bands 4-6.
    `generate()` was being called without `difficulty`, so it took each
    generator's *signature default* -- commonly 0.5. Training never does that:
    `datasets/synthetic.py:586`, `shard_manager.py:659/879` and
    `curriculum_sampler.py:345` all route through
    `core.constants.normalize_generation_difficulty()`, which ignores its
    argument and returns **1.0**.

    For any generator that tiers its instance pool on difficulty that is a
    different distribution entirely: `decimal_dec_to_frac` yields 55 instances
    at 0.5 and **1,017** at 1.0, and this script was reporting it as a canned
    pool on the strength of a tier the model is never trained on.

    So the census is only meaningful at 1.0. Generators that do not accept the
    keyword are drawn as before.
    """
    try:
        return generator.generate(
            _rng=random.Random(seed), difficulty=DEFAULT_GENERATION_DIFFICULTY
        )
    except TypeError:
        return generator.generate(_rng=random.Random(seed))


@dataclass(frozen=True)
class Scan:
    """One generator's instance-space measurement."""

    seen_small: int
    seen_large: int
    small: int
    large: int
    drawn: int
    bailed: bool  # stopped early: already too wide to be reportable

    @property
    def saturated(self) -> bool:
        return not self.bailed and self.seen_large <= self.seen_small * SATURATION_TOLERANCE

    @property
    def ratio(self) -> float:
        return self.seen_large / self.large

    @property
    def flagged(self) -> bool:
        return self.saturated and self.ratio < CANNED_RATIO


def scan_generator(generator, samples: int = DEFAULT_SAMPLES,
                   threshold: float = CANNED_RATIO) -> Scan:
    """Count distinct questions at `samples` and at `samples*5` draws.

    ONE pass: the small checkpoint is a prefix of the large one, exactly as the
    two-pass original was (both iterated `random.Random(seed)` over
    `range(limit)`), so this is the same measurement at half the cost.

    NEVER pass `problem_type` here. `numerical_sequential.py:1351` routes an
    explicit `problem_type` to FROZEN smoke-test instances, which makes a rich
    stage look canned; a prior audit made that mistake and had to retract.
    """
    small, large = samples, samples * 5
    # Once the distinct count passes `threshold * large` the ratio can only stay
    # above the threshold, so the generator can never be reported and the rest of
    # the draws are wasted work. This is what makes a 2,000-draw default
    # affordable across ~1,200 generators.
    reportable_ceiling = threshold * large
    questions: set[str] = set()
    seen_small = 0
    drawn = 0
    bailed = False
    for seed in range(large):
        if seed == small:
            seen_small = len(questions)
        try:
            problem = _draw(generator, seed)
        except Exception:
            continue
        drawn += 1
        questions.add(instance_key(problem))
        if seed >= small and len(questions) > reportable_ceiling:
            bailed = True
            break
    return Scan(
        seen_small=seen_small,
        seen_large=len(questions),
        small=small,
        large=large,
        drawn=drawn,
        bailed=bailed,
    )


def scan_stages(lo: int, hi: int, samples: int = DEFAULT_SAMPLES,
                threshold: float = CANNED_RATIO,
                *, stage_configs=None, registry=None):
    """Walk bands `lo..hi` and scan EVERY registered generator on each stage.

    Extracted from `main()` on 2026-08-01 so the walk itself is testable. The
    second D-12 hole lived exactly here -- the loop below used to read
    `names[0]` only, so a stage whose first generator is rich hid canned
    siblings behind it (`for_stage("6.10.5")` returns three names; index 0 was
    rich and indices 1-2 had 8 distinct questions each, and the stage read
    clean).

    `stage_configs` and `registry` are injection points for that test. They
    default to the live curriculum, which is what `main()` uses. **The test must
    inject** -- an earlier version of the gate asserted that the real 6.10.5 was
    still canned, which made it a test whose green light depended on the defect
    staying unfixed. It duly inverted the moment 6.10.5 was repaired.

    Returns `(rows, scanned)` where rows are `(stage, name, Scan)` for flagged
    generators only, and `scanned` counts every generator that produced a draw.
    """
    stage_configs = SUBSTAGE_CONFIGS if stage_configs is None else stage_configs
    registry = GeneratorRegistry if registry is None else registry

    rows = []
    scanned = 0
    for stage, config in sorted(stage_configs.items()):
        if "." not in stage or not stage.replace(".", "").isdigit():
            continue
        if not (lo <= config.parent_stage <= hi):
            continue
        names = registry.for_stage(stage, instantiate=False)
        if not names:
            continue
        # EVERY generator, not names[0] -- see the docstring.
        for name in names:
            try:
                generator = registry.get(name)
            except Exception:
                continue
            scan = scan_generator(generator, samples, threshold)
            if not scan.drawn:
                continue
            scanned += 1
            if scan.flagged:
                rows.append((stage, name, scan))
    return rows, scanned


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bands", nargs=2, type=int, default=[2, 84])
    ap.add_argument("--samples", type=int, default=DEFAULT_SAMPLES)
    ap.add_argument("--threshold", type=float, default=CANNED_RATIO,
                    help="report generators below this distinct-question ratio")
    args = ap.parse_args()
    lo, hi = args.bands

    rows, scanned = scan_stages(lo, hi, args.samples, args.threshold)

    rows.sort(key=lambda row: row[2].ratio)
    print(f"samples per generator: {args.samples} (checkpoint) / "
          f"{args.samples * 5} (full); generators scanned: {scanned}")
    print(f"SATURATED FIXED POOL (<{args.threshold:.0%} distinct questions): "
          f"{len(rows)} generators across "
          f"{len({stage for stage, _, _ in rows})} stages\n")
    if rows:
        bands = collections.Counter(stage.split(".")[0] for stage, _, _ in rows)
        print("by band:", dict(sorted(bands.items(), key=lambda kv: int(kv[0]))), "\n")
    for stage, name, scan in rows:
        print(f"   {stage:9s} {name:44s} pool={scan.seen_large:4d} distinct "
              f"questions (={scan.seen_small} at {scan.small} draws, saturated)"
              f"   {scan.ratio:5.1%} of {scan.large}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
