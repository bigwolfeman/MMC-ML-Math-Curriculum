"""Stages 32.11 and 33.15 must derive what they answer.

Both were found by the 2026-07-25 frozen-linalg audit and fixed with the maintainer's
explicit go-ahead (bands 32/33 sit behind the training frontier).

**32.11 Span Membership was a coin flip on 77% of draws.** The trace computed
`det[c1|c2]` and then asserted

    eq_iff: solvable <- rank[c1|c2]=rank[c1|c2|target] X

with NEITHER rank ever computed, followed by a `check:` line that restated it.
When det=0 -- 463 of 600 seeds -- the trace held exactly one number and both
verdicts were reachable from it: 312 "no" against 151 "yes". Note that
`strict_grounding` scores this 0%: the answer is a word, so it carries no
literal to ground. A verdict stage needs the test below instead --
*does some line compute a quantity whose value differs between the outcomes?*

**33.15 printed a line that is false as written.** `||v||^2=4^2+-3^2=25` parses
as 16-9=7. 226 of 600 draws contained it. The eigenvector also appeared with no
solve, and the check was the constant string `||v-hat||=1`, which holds for any
unit vector at all and so could never fail.
"""
from __future__ import annotations

import random
import re

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification import build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 400

# A negative number squared without parentheses: `−3²`, which reads as −(3²).
UNPARENTHESISED_SQUARE = re.compile(r"(?<![(\d])[−-]\d+²")
# `a·−b`, `a+−b`, `a−−b`: a sign fused onto an operator.
FUSED_SIGN = re.compile(r"[·+−\-]\s*[−-]\d")


def _generator(stage: str):
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    return GeneratorRegistry.get(names[0]) if names else None


def _traces(stage: str, draws: int = DRAWS):
    gen = _generator(stage)
    assert gen is not None, f"{stage} has no registered generator"
    for seed in range(draws):
        problem = gen.generate(_rng=random.Random(seed))
        yield seed, problem, [step.content for step in problem.steps]


# --------------------------------------------------------------------------
# 32.11 -- the verdict must follow from a computed number
# --------------------------------------------------------------------------

def test_span_membership_verdict_is_decided_by_a_computed_value():
    """On every dependent-column draw, `det[c1|t]` must exist AND decide it.

    This is the whole defect: the span is a line, and membership is exactly
    `det[c1|target]=0`. If that number is absent, or present but inconsistent
    with the answer, the model is being asked to guess.
    """
    checked = 0
    for seed, problem, lines in _traces("32.11"):
        joined = " | ".join(lines)
        if "span=line(c1)" not in joined:
            continue  # independent columns: span is all of R^2
        checked += 1
        match = re.search(r"det\[c1\|t\]=[^=]*=(−?-?\d+)", joined)
        assert match, f"seed {seed}: no det[c1|t] line:\n" + "\n".join(lines)
        value = int(match.group(1).replace("−", "-"))
        expected = "yes" if value == 0 else "no"
        # The answer carries a witness after the verdict (2026-07-25):
        # `yes,c=(m,0)` or `no,det_t=<v>`. The verdict is still its first field.
        verdict = str(problem.answer).split(",", 1)[0]
        assert verdict == expected, (
            f"seed {seed}: det[c1|t]={value} implies {expected}, "
            f"answer is {problem.answer}:\n" + "\n".join(lines)
        )
        if expected == "no":
            assert str(problem.answer) == f"no,det_t={match.group(1)}", (
                f"seed {seed}: witness does not match the deciding value: "
                f"{problem.answer}"
            )
    assert checked > 50, f"only {checked} dependent-column draws seen"


def test_span_membership_reaches_both_verdicts_when_the_span_is_a_line():
    """Both outcomes must occur on det=0, or the deciding line is decoration."""
    verdicts = set()
    witnesses = set()
    for _seed, problem, lines in _traces("32.11"):
        if "span=line(c1)" in " | ".join(lines):
            verdicts.add(str(problem.answer).split(",", 1)[0])
            witnesses.add(str(problem.answer))
    assert verdicts == {"yes", "no"}, verdicts
    # And the witness must vary, or the answer is still one guessable bit.
    assert len(witnesses) >= 20, len(witnesses)


def test_span_membership_does_not_cite_uncomputed_ranks():
    """The line the fix removed: two ranks asserted, neither computed."""
    for seed, _problem, lines in _traces("32.11", draws=120):
        for line in lines:
            assert "rank[" not in line, (
                f"seed {seed}: cites a rank no line computes: {line!r}"
            )


# --------------------------------------------------------------------------
# 33.15 -- the eigenvector must be solved for, and the arithmetic must parse
# --------------------------------------------------------------------------

def test_normalized_eigenvector_squares_are_parenthesised():
    """`4²+(−3)²=25`, never `4²+−3²`, which evaluates to 7."""
    for seed, _problem, lines in _traces("33.15", draws=600):
        for line in lines:
            assert not UNPARENTHESISED_SQUARE.search(line), (
                f"seed {seed}: `−n²` reads as −(n²): {line!r}"
            )


def test_normalized_eigenvector_shows_the_solve():
    """The eigenvector must come from a row of A−λI, not appear ready-made."""
    for seed, _problem, lines in _traces("33.15", draws=200):
        joined = "\n".join(lines)
        assert re.search(r"A−.*I=", joined), (
            f"seed {seed}: A−λI is never formed:\n{joined}"
        )
        assert re.search(r"→ v=\[", joined), (
            f"seed {seed}: v appears without a solve:\n{joined}"
        )


def test_normalized_eigenvector_check_can_fail():
    """`Av=λv` is the definition and fails on a wrong vector.

    The `‖v̂‖=1` line it replaced was a constant string that holds for ANY unit
    vector, so it could not distinguish a correct eigenvector from any other.
    """
    for seed, _problem, lines in _traces("33.15", draws=200):
        check = next((ln for ln in lines if ln.startswith("check:")), None)
        assert check is not None, seed
        assert "Av=" in check, f"seed {seed}: check does not verify Av=λv: {check!r}"
        assert check != "check: ‖v̂‖=1 ✓"


@pytest.mark.parametrize("stage", ["32.11", "33.15"])
def test_no_fused_signs(stage):
    for seed, _problem, lines in _traces(stage, draws=200):
        for line in lines:
            if line.startswith(("given:", "answer:")):
                continue  # vector literals legitimately hold negative entries
            assert not FUSED_SIGN.search(line), (
                f"{stage} seed {seed}: sign fused onto an operator: {line!r}"
            )


@pytest.mark.parametrize("stage", ["32.11", "33.15"])
def test_still_certifies(stage):
    gen = _generator(stage)
    for seed in range(200):
        problem = gen.generate(_rng=random.Random(seed))
        report = build_certification_report(
            problem, policy="olympiad_certified", use_z3=False
        )
        assert report.accepted, (stage, seed, report.achieved_level)
