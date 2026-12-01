"""Band 7 must ask its questions in more than one sentence (D-7).

The project's split is explicit: *question language is heavily spun, the trace
DSL stays canonical*. Band 7 -- the Algebraic Strategy Bridge, the band whose
whole job is strategy selection and therefore the band where surface robustness
is worth the most -- was the furthest from that split in the entire curriculum.

The defect was NOT in the math. Measured 2026-08-01 at 200 draws/stage, band 7
produced 170-199 distinct questions per 200 draws. What it did not vary was the
SENTENCE:

    stage   distinct FRAMES (pre-repair)   the frame
    7.1     2                              "solve # ." / "find all real # such that # ."
    7.2     2                              "solve # ." / "solve # over real # ."
    7.3     1                              "if # and # compute # ."
    7.4     2                              "let # be roots of # . find the monic ..."
    7.5     3                              "find the minimum of # ." / ...
    7.6     2                              "solve for # : # ."
    7.7     2                              "for nonnegative integers # and # compute # ."

A "frame" is the question with every math span and numeral collapsed to ``#``,
so it counts SENTENCES, not instances -- the normalisation is lifted from
``scratchpad/question_frame_scan.py``, the harness that found the defect, so
this gate and that scan report the same number.

Three things this file asserts, in order of how much damage their absence does:

1. **The question still determines the answer.** A phrasing sweep that quietly
   drops a given is strictly worse than the flat sentences it replaced: it makes
   the answer non-unique, which is unlearnable rather than merely narrow. Two
   independent checks -- an exact-question collision sweep over the spun
   training path, and a structural check that every variant of one instance
   carries the identical multiset of numerals.
2. **The traces did not move.** This was a question-surface repair. The trace
   DSL is a symbolic proof-state language; natural-language variation inside it
   is brittle target entropy, the exact opposite of the fix.
3. **The frame floor**, per stage.

Bands 12 and 22 are measured here too because the repair queue asked where they
stand. Their floor is set from what they actually do today (3), not from an
aspiration -- this file is not the place to fail an unrelated band.
"""
from __future__ import annotations

import collections
import random
import re

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.algebra import strategy_bridge
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS
from olympiad_data.language.spinner import WordSpinner

BAND_7 = ("7.1", "7.2", "7.3", "7.4", "7.5", "7.6", "7.7")
BAND_12 = tuple(f"12.{i}" for i in range(1, 17))
BAND_22 = tuple(f"22.{i}" for i in range(1, 13))

DRAWS = 400
SURVEY_DRAWS = 120

# Band 7 measures 56-148 frames per stage at DRAWS=400 after the repair (the
# minimum, 56, is 7.1 and 7.2). The floor is set at 24 -- less than half the
# measured minimum, so seed churn cannot flake it, and 8x the best any band-7
# stage managed before the repair.
MIN_FRAMES_BAND_7 = 24

# Bands 12 and 22 measured at SURVEY_DRAWS on 2026-08-01: band 12 ranges 3-9
# (min at 12.3/12.4/12.6/12.9/12.10/12.13/12.14/12.16), band 22 is a flat 4.
# Recorded, not aspirational.
MIN_FRAMES_SURVEY = 3

_MATH_RE = re.compile(r"\$[^$]*\$")
_NUM_RE = re.compile(r"-?\d+(?:\.\d+)?(?:/\d+)?")
_ASSIGN_RE = re.compile(r"\b[A-Za-z_]\w*\s*=\s*[^,;.)\]]+")
_BRACKET_RE = re.compile(r"[\[(]\s*[^\])]*\d[^\])]*[\])]")
_WS_RE = re.compile(r"\s+")

# Numerals as they actually appear in a rendered question: the generators emit
# U+2212 MINUS and comma thousands separators, so a naive \d+ would read
# "−1,000" as two positive numbers and miss a dropped sign.
_NUMERAL_RE = re.compile(r"[−-]?\d[\d,]*(?:/\d[\d,]*)?")


def frame(question: str) -> str:
    """Collapse a question to its language skeleton.

    Same normalisation as ``scratchpad/question_frame_scan.py`` so the two agree.
    """
    s = _MATH_RE.sub(" # ", question)
    s = _BRACKET_RE.sub(" # ", s)
    s = _ASSIGN_RE.sub(" # ", s)
    s = _NUM_RE.sub("#", s)
    s = re.sub(r"#[#\s,;]*", "# ", s)
    return _WS_RE.sub(" ", s).strip().lower()


def _spun_draws(stage: str, draws: int) -> list[tuple[str, str]]:
    """(spun question, answer) pairs through the training path's spinner."""
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    assert names, f"{stage} has no registered generator"
    spinner = WordSpinner(PHRASE_BANKS, seed=0)
    out: list[tuple[str, str]] = []
    for name in sorted(names):
        generator = GeneratorRegistry.get(name, cached=False)
        rng = random.Random(f"band7-diversity:{stage}:{name}")
        for _ in range(draws):
            problem = generator.generate(difficulty=1, _rng=rng)
            out.append((spinner.spin(problem.question_template), problem.answer))
    return out


# --------------------------------------------------------------------------
# 1. The question still determines the answer
# --------------------------------------------------------------------------


@pytest.mark.parametrize("stage", BAND_7)
def test_band7_question_still_determines_the_answer(stage):
    """Rephrasing must never cost a given.

    Exact-question keying is the decisive form of this check (a prose-blind
    key over-reports). 6,000 draws is enough that questions genuinely repeat --
    band 7 sees 60-580 repeats per stage at this depth -- so a dropped given
    would surface as one question with two answers rather than going unsampled.
    """
    by_question: dict[str, set[str]] = collections.defaultdict(set)
    for question, answer in _spun_draws(stage, 6000):
        by_question[question].add(answer)

    repeats = sum(1 for a in by_question.values() if a)
    assert repeats, f"{stage} produced no questions"
    collisions = {q: sorted(a) for q, a in by_question.items() if len(a) > 1}
    assert not collisions, (
        f"{stage}: {len(collisions)} question(s) map to more than one answer, so "
        f"a phrasing dropped a given. First: {list(collisions.items())[:2]}"
    )


# Every variant builder, paired with the data its phrasings are contractually
# required to carry. The probe values are deliberately unusual (comma
# thousands, U+2212 signs) so a swallowed sign or digit cannot hide inside a
# common number. A builder that is added without an entry here is how this gate
# would silently stop covering band 7.
VARIANT_CASE_NAMES = (
    "solve_equation_variants",
    "symmetric_pair_variants",
    "root_transform_variants",
    "root_transform_variants_nonzero",
    "extremum_variants_min",
    "extremum_variants_max",
    "fixed_sum_product_variants",
    "parameter_case_variants",
    "functional_equation_variants",
)


def _variant_case(name: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """(phrasings, data every phrasing must carry) for one builder.

    Built lazily rather than at import: a missing builder should fail the one
    test that needs it, not abort collection of the whole file.
    """
    if name == "solve_equation_variants":
        return (
            strategy_bridge.solve_equation_variants("(x − 37)(x + 415) = 1,024"),
            ("(x − 37)(x + 415) = 1,024",),
        )
    if name == "symmetric_pair_variants":
        return (
            strategy_bridge.symmetric_pair_variants("−93", "1,417", "(x − y)²"),
            ("−93", "1,417", "(x − y)²"),
        )
    if name == "root_transform_variants":
        return (
            strategy_bridge.root_transform_variants(
                "x² − 71x + 128 = 0", "3α + 17", "3β + 17"
            ),
            ("x² − 71x + 128 = 0", "3α + 17", "3β + 17"),
        )
    if name == "root_transform_variants_nonzero":
        return (
            strategy_bridge.root_transform_variants(
                "x² − 71x + 128 = 0", "1/α", "1/β", qualifier="nonzero"
            ),
            ("x² − 71x + 128 = 0", "1/α", "1/β", "nonzero"),
        )
    if name == "extremum_variants_min":
        return (
            strategy_bridge.extremum_variants("x² − 26x − 913", maximize=False),
            ("x² − 26x − 913",),
        )
    if name == "extremum_variants_max":
        return (
            strategy_bridge.extremum_variants("512 − (x + 39)²", maximize=True),
            ("512 − (x + 39)²",),
        )
    if name == "fixed_sum_product_variants":
        return (
            strategy_bridge.fixed_sum_product_variants("−418"),
            ("−418", "xy"),
        )
    if name == "parameter_case_variants":
        return (
            strategy_bridge.parameter_case_variants("(m − 73)x = 19(m − 73) + 24"),
            ("(m − 73)x = 19(m − 73) + 24", "m"),
        )
    if name == "functional_equation_variants":
        return (
            strategy_bridge.functional_equation_variants(
                "$f(0)=37$ and $f(n+1)-f(n)=12n−451$", "1,000"
            ),
            ("$f(0)=37$ and $f(n+1)-f(n)=12n−451$", "f(1,000)"),
        )
    raise AssertionError(f"unknown variant case {name!r}")

# `ℤ_{≥0}` is domain NOTATION, not instance data: some variants write the
# domain in symbols and others in words ("the nonnegative integers"). Its "0"
# would otherwise read as a numeral that appears in some phrasings and not
# others. This is the ONLY such carve-out; keep it that way, because every
# entry added here is a place a real dropped digit could hide.
_NOTATION_SPANS = ("ℤ_{≥0}",)


def _data_numerals(text: str) -> collections.Counter:
    for span in _NOTATION_SPANS:
        text = text.replace(span, " ")
    return collections.Counter(_NUMERAL_RE.findall(text))


@pytest.mark.parametrize("name", VARIANT_CASE_NAMES)
def test_band7_variants_are_information_equivalent(name):
    """Every phrasing of one instance carries the same data.

    Two independent readings of "no given was dropped":

      * each contractually required datum appears verbatim in every variant;
      * the multiset of numerals is identical across variants, which also
        catches a phrasing that INVENTS a number.

    This is the structural half of the grounding check. It catches what the
    collision sweep cannot: a variant that omits a given whose value happens
    never to repeat in 6,000 draws.
    """
    variants, required = _variant_case(name)
    assert len(variants) >= 5, f"{name} offers only {len(variants)} phrasings"

    for index, variant in enumerate(variants):
        for datum in required:
            assert datum in variant, (
                f"{name} variant {index} dropped the given {datum!r}:\n  {variant}"
            )

    baseline = _data_numerals(variants[0])
    assert baseline, f"{name} variant 0 carries no numerals; the case is not a probe"
    for index, variant in enumerate(variants[1:], start=1):
        found = _data_numerals(variant)
        assert found == baseline, (
            f"{name} variant {index} does not carry the same data as variant 0.\n"
            f"  variant 0: {variants[0]}\n"
            f"  variant {index}: {variant}\n"
            f"  missing: {baseline - found}   extra: {found - baseline}"
        )


# --------------------------------------------------------------------------
# 2. The traces did not move
# --------------------------------------------------------------------------


@pytest.mark.parametrize("stage", BAND_7)
def test_band7_traces_carry_no_question_language(stage):
    """The repair is question-surface only; the DSL stays canonical."""
    spinner = WordSpinner(PHRASE_BANKS, seed=0)
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    for name in sorted(names):
        generator = GeneratorRegistry.get(name, cached=False)
        rng = random.Random(f"band7-trace:{stage}:{name}")
        for _ in range(200):
            problem = generator.generate(difficulty=1, _rng=rng)
            for step in problem.steps:
                assert "{{" not in step.content and "}}" not in step.content, (
                    f"{stage}/{name}: a spin slot reached a trace line: {step.content!r}"
                )
                # Spinning a canonical trace line must be a no-op.
                assert spinner.spin(step.content) == step.content, (
                    f"{stage}/{name}: trace line changed under spinning: "
                    f"{step.content!r}"
                )


@pytest.mark.parametrize("stage", BAND_7)
def test_band7_questions_spin_completely(stage):
    """No `{{SLOT}}` marker survives into the trained question text.

    This is the D-6 failure mode (`{{SOLVE}}` is not a registered bank, so four
    stages shipped the literal marker). Band 7 now splices four banks; an
    unregistered name here would be invisible without this assertion because
    the training path builds `WordSpinner` non-strict.
    """
    for question, _ in _spun_draws(stage, 200):
        assert "{{" not in question and "}}" not in question, (
            f"{stage}: unresolved spin slot in {question!r}"
        )


# --------------------------------------------------------------------------
# 3. The frame floor
# --------------------------------------------------------------------------


@pytest.mark.parametrize("stage", BAND_7)
def test_band7_asks_in_many_sentences(stage):
    frames = collections.Counter(frame(q) for q, _ in _spun_draws(stage, DRAWS))
    assert len(frames) >= MIN_FRAMES_BAND_7, (
        f"{stage} produces only {len(frames)} distinct question frame(s) in "
        f"{DRAWS} draws (floor {MIN_FRAMES_BAND_7}). Band 7 regressed to a "
        f"fixed sentence; the question surface is where parsing robustness "
        f"lives. Frames seen: {sorted(frames)[:4]}"
    )


@pytest.mark.parametrize("stage", BAND_12 + BAND_22)
def test_bands_12_and_22_hold_their_recorded_frame_floor(stage):
    """Where the neighbouring bands stand, recorded so a regression shows up."""
    frames = collections.Counter(frame(q) for q, _ in _spun_draws(stage, SURVEY_DRAWS))
    assert len(frames) >= MIN_FRAMES_SURVEY, (
        f"{stage} produces only {len(frames)} distinct question frame(s) in "
        f"{SURVEY_DRAWS} draws (recorded floor {MIN_FRAMES_SURVEY})"
    )
