"""One question, one target: the stages repaired for hidden choices (Q-DSL W3/W4, 2026-11-06).

Under the pretraining contract the question fixes the trace shape. A stage that prints one
question with two traces (a drawn factor order, a random distractor name, a random hypothesis
label, two notations of one sum) trains noise at the position where the traces part. This test
draws every generator of each stage over seeds 1..N exactly as the shard path does (first
attempt, spun question) and fails on any spun question that maps to two (trace, answer) targets.

Before the repair (seeds 1-400, ignored/spec03/audit/q-dsl/tools/collide.py) these stages had
between 1 (77.2, 78.8) and 82 (26.10) such questions.
"""
from __future__ import annotations

import collections

import pytest

from olympiad_data.datasets.sample_draw import draw_sample
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import create_spinner

SEEDS = range(1, 401)
STAGES = (
    "3.2", "8.1", "12.2", "12.3", "12.4", "12.7", "12.16", "14.6", "14.9", "17.4", "17.7", "21.15",
    "22.1", "22.2", "22.3", "22.4", "22.5", "22.6", "22.7", "22.9", "22.10", "23.2",
    "23.7", "23.8", "26.2", "26.3", "26.9", "26.10", "66.4", "77.2", "78.8",
)


@pytest.mark.parametrize("stage", STAGES)
def test_a_question_has_one_target(stage):
    spinner = create_spinner(seed=0)
    targets: dict[str, set[str]] = collections.defaultdict(set)
    for generator in GeneratorRegistry.for_stage(stage):
        for seed in SEEDS:
            problem, spun = draw_sample(generator, spinner, stage=stage, difficulty=1.0, sample_seed=seed)
            targets[spun.question].add("\n".join(step.content for step in problem.steps) + "\n=> " + str(problem.answer))
    conflicts = {question: sorted(found) for question, found in targets.items() if len(found) > 1}
    assert not conflicts, next(iter(conflicts.items()))
