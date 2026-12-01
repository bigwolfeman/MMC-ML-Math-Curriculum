"""The ``goal:`` line of bands 71-84 must state mathematics, not the generator.

Every substage in 71-84 used to emit ``goal: certify verified_<family>_<band>_<n>``
-- a line that named the generator that produced the problem. It was
byte-identical across every sample of a stage, it named nothing the derivation
aims at, and it put the stage index into the trace where the model can key off
it. It also made the trace's one mandatory statement-of-intent contentless,
which is the same class of defect as the ``generate_reasoning() -> ()`` bug that
made 246 stages unlearnable while they certified clean.

The goal now comes from ``verified_goal_steps.render_goal``, which joins the
objectives registered beside the renderers of the checks in the record. These
tests are what stop it regressing: they run against generated problems, not
against the registry alone, so a builder that emits an op with no goal, or a
goal that gives the answer away, fails here.
"""
from __future__ import annotations

import collections
import random
import re

import pytest

import olympiad_data.generators  # noqa: F401  -- registers every generator
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal_steps import GOAL_JOIN, _GOALS, _RENDERERS

DRAWS = 12
GOAL_BUDGET = 32  # characters; see renders() -- these traces sit on the 512 ceiling

# A stage identifier in any of its shapes: the family prefix, the `83_1` suffix
# the family carries, or the verb the old ceremony line used.
_IDENTIFIER = re.compile(r"verified|certify|\d+[._]\d+")


def _breadth_stages() -> list[str]:
    stages = [
        stage
        for stage in SUBSTAGE_CONFIGS
        if "." in stage
        and stage.replace(".", "").isdigit()
        and 71 <= int(stage.split(".", 1)[0]) <= 84
    ]
    return sorted(stages, key=lambda s: tuple(int(part) for part in s.split(".")))


def _draw(stage: str) -> list[tuple[str, str]]:
    """(goal payload, answer) for DRAWS seeded draws of a stage."""
    generator = GeneratorRegistry.for_stage(stage)[0]
    out = []
    for seed in range(DRAWS):
        problem = generator.generate(_rng=random.Random(seed))
        goals = [s.content for s in problem.steps if s.operation == "goal"]
        assert len(goals) == 1, f"{stage}: expected exactly one goal: line, got {goals}"
        out.append((goals[0].removeprefix("goal:").strip(), str(problem.answer)))
    return out


@pytest.fixture(scope="module")
def sampled() -> dict[str, list[tuple[str, str]]]:
    return {stage: _draw(stage) for stage in _breadth_stages()}


def test_every_renderer_registers_a_goal():
    """Structural: ``renders`` takes goal= as a required keyword, so a renderer
    without one cannot import. This asserts the two registries stayed in step --
    the failure mode being a future edit that adds to _RENDERERS directly."""
    assert set(_RENDERERS) == set(_GOALS)
    assert _RENDERERS, "no renderers registered -- import of the cluster modules failed"


def test_goal_never_names_the_generator(sampled):
    """The headline regression. `goal: certify verified_synth_83_1` and anything
    shaped like it is banned: the goal states what is being solved for, and the
    identity of the generator is not mathematics."""
    offenders = {
        stage: goal
        for stage, rows in sampled.items()
        for goal, _ in rows
        if _IDENTIFIER.search(goal)
    }
    assert not offenders, (
        "goal: lines naming the generator rather than the objective: "
        f"{sorted(offenders.items())}"
    )


def test_goal_is_never_empty(sampled):
    for stage, rows in sampled.items():
        for goal, _ in rows:
            assert goal, f"{stage}: emitted an empty goal: line"


def test_goal_does_not_select_the_answer(sampled):
    """A goal may name the predicate under test (`S compact?` is asked of both
    connected and disconnected instances -- CLAUDE.md's claim-echo category, and
    the whole job of a goal line). It may NOT be the thing that decides which
    answer comes out: if a stage produces several answers but each goal string
    it emits pins exactly one of them, the goal is disclosing the branch and the
    derivation below it is decorative."""
    leaking = []
    for stage, rows in sampled.items():
        answers = {answer for _, answer in rows}
        if len(answers) < 2:
            continue  # single-answer stage: a separate defect, not this one
        by_goal = collections.defaultdict(set)
        for goal, answer in rows:
            by_goal[goal].add(answer)
        if len(by_goal) > 1 and all(len(v) == 1 for v in by_goal.values()):
            leaking.append((stage, dict(by_goal)))
    assert not leaking, f"goal: line selects the answer in {leaking}"


def test_goal_value_is_not_in_the_goal(sampled):
    """Sharing a LABEL with the answer is correct -- `goal: B` for
    `brier=13/32` names the unknown. Carrying its VALUE is an answer leak.

    Single-character values are exempt, and deliberately: 74.4 answers `d(3)=0`
    while its goal states the positive-weight precondition as `δ(s,·), w>0`, and
    a substring test cannot tell that `0` from the answer's. The stronger
    detector below (does one goal string pin one answer?) covers what this
    exemption gives up -- it is the test that caught 84.8 -- so nothing is lost
    beyond a false positive that would have been silenced by weakening the real
    gate instead.
    """
    leaking = []
    for stage, rows in sampled.items():
        for goal, answer in rows:
            _, sep, value = answer.partition("=")
            if sep and len(value) > 1 and value in goal:
                leaking.append((stage, goal, answer))
    assert not leaking, f"goal: line carries the answer value in {leaking}"


@pytest.mark.parametrize("op", sorted(_GOALS))
def test_registered_goal_fits_its_budget(op):
    goal = _GOALS[op]
    assert goal.strip() == goal and goal, f"{op}: blank or padded goal {goal!r}"
    assert len(goal) <= GOAL_BUDGET, (
        f"{op}: goal {goal!r} is {len(goal)} chars; budget is {GOAL_BUDGET}. "
        "These traces sit on the 512-token ceiling and truncation is right-side, "
        "so an over-long goal eats the <|A|> block. Name the unknown, not the method."
    )
    assert GOAL_JOIN not in goal, (
        f"{op}: goal {goal!r} contains {GOAL_JOIN!r}, which render_goal uses to "
        "join the objectives of a multi-check record"
    )


def test_multi_check_records_state_every_objective():
    """71.1 answers `decreasing_bounded` because it checks monotonicity AND
    boundedness. Keying the goal off the last check alone announced only half of
    that -- and on 11 stages announced the wrong half, because the answer is
    bound to an earlier check than the final one."""
    rows = _draw("71.1")
    for goal, _ in rows:
        assert GOAL_JOIN in goal, (
            f"71.1 emits a two-check record; its goal should state both "
            f"objectives, got {goal!r}"
        )
