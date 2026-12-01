"""D-2 (assembly remainder): a band-40 `q_core` must not restate its `surface`.

`assembly._spin` composes every visible question as `q_core` + `surface`, so any
instance value a builder puts in BOTH halves is printed twice. `groups._spin`
and `rings._spin` were repaired first (bands 38/39, pinned by
`test_affirmative_lanes_discriminate.py::test_q_core_never_restates_the_instance_surface`);
`assembly.py` is the same shape and was the open remainder of the entry.

Measured 2026-08-01, 400 draws x 12 stages, longest repeated contiguous token
block in the question under the real augmented tokenizer:

    stage   before                 after
    40.10   17.1 / 61.1  (27.9%)   3.7 / 50.1  (7.5%)   <- band worst
    40.12    9.2 / 63.2  (14.5%)   1.1 / 44.7  (2.5%)
    40.11    3.8 / 24.6  (15.5%)   1.1 / 23.8  (4.6%)
    40.7     3.2 / 29.0  (11.0%)   2.2 / 27.6  (7.9%)
    band     4.4 / 38.0  (11.5%)   2.3 / 35.4  (6.4%)

Why it matters: question tokens compete with the derivation for the hard
512-token ceiling, and truncation is RIGHT-side, so an overrun costs the
`<|A|>...<|/A|>` block -- the tokens carrying the 10-15x answer weight -- first.

Two gates, because removing duplication has a failure mode of its own:

1. `q_core` states the TASK only -- no digit run may appear in both halves.
2. The composed question must still state every literal the trace's `given:`
   line consumes. Deleting text that was the question's ONLY grounding for a
   value is a worse defect than the duplication (it makes the answer
   underivable); this project has hit that regression before.

The residual after-numbers are intrinsic to the payloads, not a `_spin` defect:
40.7's `Z_n, |Z_n|=n` names the group twice by construction and 40.10's two
congruences necessarily repeat `x≡` and `(mod`. Both are inside `surface`, so
both pass gate 1 -- which is exactly why gate 1 keys on the halves and not on
the rendered string.
"""

from __future__ import annotations

import random
import re

import pytest

import olympiad_data.generators.abstract_algebra.assembly as _assembly

_DIGITS = re.compile(r"\d+")

# 40.1-40.6/40.8/40.9 import their builders from groups.py / rings.py. They are
# included anyway: the invariant is a property of `assembly._spin`'s composition,
# so a donor regression that reaches band 40 has to fail here too.
_BUILDERS = tuple((f"40.{i}", b) for i, b in sorted(_assembly._BUILDERS.items()))

# Builders DEFINED in assembly.py -- the four this repair actually touched.
_OWN = ("40.7", "40.10", "40.11", "40.12")


def _assert_q_core_is_data_free(stage: str, builder, draws: int = 200) -> None:
    """Gate 1, factored out so a mutation harness can drive it directly."""
    rng = random.Random(20260801)
    random.seed(20260801)
    for _ in range(draws):
        for lane in ("standard", "edge"):
            q_core, surface, _ans, _data, _steps = builder(lane, rng)
            shared = set(_DIGITS.findall(q_core)) & set(_DIGITS.findall(surface))
            assert not shared, (
                f"{stage}: q_core and surface both state {sorted(shared)}, so "
                f"assembly._spin prints it twice in the visible question.\n"
                f"  q_core : {q_core}\n  surface: {surface}"
            )


@pytest.mark.parametrize("stage,builder", _BUILDERS, ids=[s for s, _ in _BUILDERS])
def test_q_core_never_restates_the_instance_surface(stage, builder):
    _assert_q_core_is_data_free(stage, builder)


@pytest.mark.parametrize("stage", _OWN)
def test_the_composed_question_still_grounds_the_given_line(stage):
    """Gate 2: de-duplication must not delete INFORMATION.

    Every numeral the trace's `given:` line uses has to be readable off the
    composed question. `surface` is always present in the composition, so this
    passes iff `surface` really is the single source of the instance -- the
    other half of the contract the docstring in `_spin` states.
    """
    from olympiad_data.generators.registry import GeneratorRegistry
    import olympiad_data.generators  # noqa: F401  (populate the registry)

    generator = GeneratorRegistry.for_stage(stage)[0]
    rng = random.Random(4041)
    random.seed(4041)
    for _ in range(200):
        problem = generator.generate(_rng=rng)
        given = next(
            step.content for step in problem.steps
            if str(step.content).startswith("given:")
        )
        question_numbers = set(_DIGITS.findall(problem.question_template))
        missing = set(_DIGITS.findall(given)) - question_numbers
        assert not missing, (
            f"{stage}: the trace's given: line uses {sorted(missing)}, which the "
            f"question never states -- the derivation is ungrounded.\n"
            f"  Q     : {problem.question_template}\n  given : {given}"
        )
