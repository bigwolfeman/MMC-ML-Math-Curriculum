"""One instance of a stage, drawn exactly as the training shards draw it.

`ShardManager._generate_shard` generates sample `idx` of a shard with
`_rng=Random(sample_seed)` (sample_seed = epoch_seed + idx [+ salt]) under the
stage's digit limits, and spins it with `WordSpinner.spin_problem_deterministic`
at `sample_seed + SPIN_SEED_OFFSET`. The tool-record emitter
(`tool_records/draw.py`) and the trace linter must produce the same question
for the same generator and sample seed, or an admitted tool record carries a
question the DSL channel never shows (REVIEW-2 M-3: 91 of 100 seeds differed
on 2.3 and 3.3 when the emitter spun with `spin_problem`). Every caller uses
these functions; `tests/datasets/test_sample_draw.py` checks the shard path
and the emitter path agree.

A stage trains on EVERY generator it registers: the shard builder assigns
each sample `rng.choice(GeneratorRegistry.for_stage(stage))`. The tool path
therefore draws every generator too (`stage_generator_names`): generator j of
a stage at sample seed s is `draw_sample(generator_j, stage=stage,
sample_seed=s)`, over the same seed range for every j. Generator 0's draws
are the draws of the old single-generator tool path, unchanged. A tool draw
is keyed by (stage, lane, seed): the generators of one stage emit disjoint
lanes, and `check_draw_keys` raises when two generators draw one lane at
one seed, since the key would then name two instances.
"""
from __future__ import annotations

import random
from typing import Any, Iterable

from olympiad_data.curriculum.stages import get_stage_config

SPIN_SEED_OFFSET = 0x5A17


class DrawKeyCollision(RuntimeError):
    """Two generators of one stage drew the same lane at the same seed, so
    (stage, lane, seed) does not name one instance."""


def stage_generator_names(stage) -> list:
    """The generators a training shard of `stage` draws from, in registry
    order. The position in this list is the generator index of the tool path
    (index 0 is the generator the single-generator tool path drew)."""
    from olympiad_data.generators.registry import GeneratorRegistry

    names = list(GeneratorRegistry.for_stage(stage, instantiate=False))
    if not names:
        raise KeyError(f"no generator registered for stage {stage}")
    return names


def check_draw_keys(stage, seed: int, lanes: Iterable) -> None:
    """Raise DrawKeyCollision when the lanes of one seed's draws (one lane per
    generator of `stage`, in generator order) repeat a lane."""
    seen: dict = {}
    for index, lane in enumerate(lanes):
        if lane in seen:
            raise DrawKeyCollision(
                f"stage {stage} seed {seed}: generators {seen[lane]} and {index} both draw lane {lane!r}; "
                "(stage, lane, seed) must name one instance")
        seen[lane] = index


def stage_digit_limits(stage) -> tuple:
    """(max_digits, min_digits) of a stage's config, None where unset."""
    try:
        cfg = get_stage_config(stage)
    except KeyError:
        return None, None
    return getattr(cfg, "max_digits", None), getattr(cfg, "min_digits", None)


def generate_sample(generator, *, stage, difficulty: float, rng: random.Random):
    """The generator's instance under the stage's digit limits."""
    max_digits, min_digits = stage_digit_limits(stage)
    return generator.generate(difficulty=difficulty, max_digits=max_digits, min_digits=min_digits, _rng=rng)


def spin_sample(spinner, problem: Any, *, sample_seed: int) -> Any:
    """The spun problem of one sample: a pure function of the problem and the
    sample seed. A spinner without the deterministic method (a test double)
    spins statelessly."""
    deterministic = getattr(spinner, "spin_problem_deterministic", None)
    if deterministic is not None:
        return deterministic(problem, seed=sample_seed + SPIN_SEED_OFFSET)
    return spinner.spin_problem(problem)


def draw_sample(generator, spinner, *, stage, difficulty: float, sample_seed: int) -> tuple:
    """(problem, spun problem) of the first attempt at one shard sample."""
    problem = generate_sample(generator, stage=stage, difficulty=difficulty, rng=random.Random(sample_seed))
    return problem, spin_sample(spinner, problem, sample_seed=sample_seed)
