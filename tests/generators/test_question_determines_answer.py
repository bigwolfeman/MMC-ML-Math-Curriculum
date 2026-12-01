"""The question must determine the answer (D-11, repaired 2026-07-30).

Certification proves the answer is RIGHT. It says nothing about whether the
answer was DERIVABLE from what the question disclosed. 67.4, 72.9 and 78.2 each
drew a value the answer depended on and never stated it, and each certified
clean the whole time: 72.9 put up to 38 different answers behind one identical
question and capped at a 5.03% accuracy ceiling.

Two assertions per stage, because either alone is defeatable:

1. **Collision.** One question text must never carry two answers. This is the
   decisive test -- it needs no notion of what "the givens" are, and it fails on
   any future edit that drops a draw out of the question.
2. **Disclosure.** The specific quantity that went missing must still be
   visible in the question. A collision test alone would pass if a stage were
   made deterministic by freezing the instance instead of disclosing it, which
   would trade an unlearnable stage for a memorisable one.

DO NOT pass `problem_type` here. `numerical_sequential._generate_with_random_
default` routes explicit-problem_type calls to frozen per-case instances kept
for smoke tests; only `problem_type=None` draws the way training draws
(`datasets/synthetic.py`, `shard_manager.py` never pass it). Auditing per-lane
reports bands 69/70 as 4-6 canned instances against ~8700 real ones.
"""
from __future__ import annotations

import base64
import json
import random
from collections import defaultdict

import pytest

from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 3000

# stage -> (generator, required substring, what it is, lane it applies to)
#
# Only 67.4's `lp_upper_bound` lane was defective -- its three siblings state
# their own givens and have no primal, so the disclosure check is lane-scoped.
# `None` means the check applies to every draw.
CASES = {
    "67.4": ("optimization_dual_bounds_67_4", "x+y<=",
             "the primal constraint RHS", "lp_upper_bound"),
    "72.9": ("verified_goal_72_9", "f(x)=", "the integrand", None),
    "78.2": ("verified_goal_78_2", "P=[", "the joint table", None),
}


def _draw(name: str, draws: int = DRAWS):
    generator = GeneratorRegistry.get(name)
    rng = random.Random(20260730)
    by_question: dict[str, set[str]] = defaultdict(set)
    for _ in range(draws):
        problem = generator.generate(_rng=rng)
        by_question[problem.question_template].add(str(problem.answer))
    return by_question


@pytest.mark.parametrize("stage", sorted(CASES))
def test_one_question_never_carries_two_answers(stage):
    name = CASES[stage][0]
    by_question = _draw(name)

    repeated = {q: a for q, a in by_question.items() if len(a) >= 2}
    assert not repeated, (
        f"{stage} ({name}): {len(repeated)} question(s) carry more than one "
        f"answer, so the answer is not a function of the question. Example:\n"
        f"  q: {next(iter(repeated))!r}\n"
        f"  a: {sorted(next(iter(repeated.values())))}"
    )

    # A collision test has no power over questions that never repeat. Assert the
    # test could actually have failed, so a future edit that explodes the
    # question space cannot turn this into a green no-op.
    repeats = sum(1 for q in by_question if q not in ())
    distinct = len(by_question)
    assert distinct < DRAWS, (
        f"{stage}: all {DRAWS} draws produced distinct questions, so the "
        f"collision test had no power here and proves nothing."
    )
    assert repeats > 0


@pytest.mark.parametrize("stage", sorted(CASES))
def test_the_missing_given_is_stated_in_the_question(stage):
    name, needle, description, lane = CASES[stage]
    generator = GeneratorRegistry.get(name)
    rng = random.Random(4242)
    checked = 0
    for _ in range(400):
        problem = generator.generate(_rng=rng)
        if lane is not None and problem.problem_type != lane:
            continue
        checked += 1
        assert needle in problem.question_template, (
            f"{stage} ({name}): the question no longer states {description} "
            f"(looked for {needle!r}). The answer depends on it, so dropping it "
            f"makes the stage unlearnable no matter how correct the trace is.\n"
            f"  q: {problem.question_template!r}"
        )
    assert checked >= 20, (
        f"{stage}: only {checked} draws matched lane {lane!r}; the assertion "
        f"above never really ran."
    )


def test_72_9_question_and_trace_agree_on_the_integrand():
    """The question and the `rw:` line must render `f` identically.

    They are produced by the same `_poly_txt`; this fails if a future edit
    reintroduces a second formatter and the two drift apart, which would teach
    the model that two notations denote the same function.
    """
    generator = GeneratorRegistry.get("verified_goal_72_9")
    rng = random.Random(99)
    for _ in range(200):
        problem = generator.generate(_rng=rng)
        rendered = [s.content for s in problem.steps if s.content.startswith("rw: f(x)=")]
        assert len(rendered) == 1, f"expected one rw: line, got {rendered}"
        poly = rendered[0][len("rw: f(x)="):].split(", Δ=")[0]
        assert f"f(x)={poly}" in problem.question_template, (
            f"question and trace disagree on f:\n"
            f"  question: {problem.question_template!r}\n"
            f"  trace   : {rendered[0]!r}"
        )


def test_78_2_does_not_restate_the_surface_in_given():
    """`restate_surface=False` is load-bearing, not cosmetic.

    Stating the joint table in BOTH the question and `given:` measured 521
    tokens against a 512 ceiling, which truncates the `<|A|>` block off the end
    of the sample. Re-enabling the echo would silently damage answers.
    """
    generator = GeneratorRegistry.get("verified_goal_78_2")
    rng = random.Random(7)
    for _ in range(100):
        problem = generator.generate(_rng=rng)
        given = [s.content for s in problem.steps if s.content.startswith("given:")]
        # 2026-09-04: the `given: family=...` tag is gone from the breadth
        # envelope; a stage that does not restate its surface names the data
        # record the question states.
        assert given == ["given: P0"], (
            f"78.2 given: line restates the instance again: {given!r}"
        )


@pytest.mark.parametrize(
    "name, family",
    [
        # 2026-08-01. 83.8 SPENT the reclaimed tokens: `_PM_ONE_PRINT_BUDGET`
        # was raised from 49 to 54 on the strength of them, so restoring the
        # echo would put the stage over the ceiling on its widest instances
        # rather than merely making it long. 84.3 kept them as headroom.
        ("verified_goal_83_8", "verified_synth_83_8"),
        ("verified_goal_84_3", "verified_broad_84_3"),
    ],
)
def test_the_reclaimed_given_echoes_stay_dropped(name, family):
    """`restate_surface=False` on the two stages it was applied to in 2026-08-01.

    Same contract as 78.2 above: the instance is disclosed in the QUESTION, and
    `given:` names the data record and stops (the family tag that used to sit
    there was removed 2026-09-04).

    Both halves are asserted, because only the pair is safe. Dropping the echo
    is sound ONLY while the question still states the instance -- an echo drop
    on a stage whose question is generic leaves the derivation with nothing to
    proceed from, which is the ungrounded-question defect, and it would look
    exactly like this test passing on the first assertion alone. So the surface
    is decoded back out of `cert_payload` (the same record the oracle
    recomputes from) and required to appear verbatim in the question.
    """
    generator = GeneratorRegistry.get(name)
    for seed in range(200):
        problem = generator.generate(_rng=random.Random(seed), difficulty=1.0)
        given = [s.content for s in problem.steps if s.content.startswith("given:")]
        assert given == ["given: P0"], (
            f"{name} restates its instance in `given:` again: {given!r}"
        )
        payload = problem.cert_payload
        assert isinstance(payload, str) and payload.startswith("b64:"), payload
        record = json.loads(base64.urlsafe_b64decode(payload[len("b64:"):]))
        assert record["surface"] in problem.question_template, (
            f"{name} dropped its `given:` echo but the question does not state "
            f"the instance, so the derivation now proceeds from data the model "
            f"cannot read:\n  surface : {record['surface']!r}\n"
            f"  question: {problem.question_template!r}"
        )


def test_restate_surface_defaults_to_on_for_every_other_breadth_stage():
    """The opt-out must not have moved any stage that did not ask for it."""
    for name in ("verified_goal_78_1", "verified_goal_78_3", "verified_goal_72_9",
                 "verified_goal_71_1", "verified_goal_84_1"):
        generator = GeneratorRegistry.get(name)
        problem = generator.generate(_rng=random.Random(11))
        given = [s.content for s in problem.steps if s.content.startswith("given:")]
        assert len(given) == 1, (
            f"{name} lost its `given:` surface restatement -- the "
            f"`restate_surface` default should leave it on: {given!r}"
        )
        assert "family=" not in given[0], (
            f"{name} names its generator in the trace again: {given[0]!r}"
        )
        record = json.loads(base64.urlsafe_b64decode(problem.cert_payload[len("b64:"):]))
        assert given[0] == f"given: {record['surface']}", given[0]
