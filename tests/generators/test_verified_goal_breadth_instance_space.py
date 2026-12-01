"""Band-71 generators must GENERATE, not replay a fixed pool (D-12).

`scripts/audit_canned_instances.py` measures how many DISTINCT instances a
generator produces across seeds. On 2026-08-01 it ranked eight of band 71's ten
substages as saturated fixed pools, three of them among the ten thinnest in the
whole corpus:

    71.10   5 instances    (N drawn from five round numbers)
    71.3    8              (coef in {2,3,4,5} x eps_den in {50,100})
    71.5    9
    71.7   11              (six hand-picked ratios + five hand-picked exponents)
    71.8   36
    71.9   45
    71.4   49              (subsequential limits were integers in [-3,3])
    71.6   49

A five-instance stage is memorised in one pass no matter how many ways its
question is phrased, and these bands phrase HARD -- that is exactly why the
detector missed them for so long. It keyed on `question_template` until
2026-08-01; band 71's spin turns 8 instances into thousands of question
strings, so the stage read clean. This module keys on the same thing the
repaired detector does: the `surface` field of `cert_payload`, which is the
instance AND is what `verified_goal._question` interpolates into the visible
question.

**Why a threshold rather than "> the old pool".** The numbers below are set at
roughly two thirds of the measured distinct-surface count so that a shrunken
draw range fails here before it reaches the corpus, while ordinary
coupon-collector noise does not. They are floors on a MEASUREMENT, not targets:
raising a range should raise the measurement, never this table.

**Scope.** Band 71 only, because that is the band whose data builder lives in
`verified_goal_breadth.py`. The other 21 generators the same audit flags --
72.7, 73.2, 73.6 (`verified_goal_breadth_c1.py`); 77.3, 77.8, 78.7, 78.9, 79.2
(`_c3.py`); 81.4, 81.7, 83.1, 83.4, 83.5, 83.6, 83.8, 84.2, 84.3, 84.5, 84.6,
84.7, 84.9 (`_c4.py`) -- are unrepaired and deliberately NOT asserted here. Add
them to `MIN_DISTINCT_SURFACES` as each is widened; do not add them before, or
this file becomes a red build nobody reads.
"""
from __future__ import annotations

import base64
import collections
import json
import random

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

# Matches `scripts/audit_canned_instances.py`'s small checkpoint, so a number
# measured here is directly comparable to one the audit prints.
DRAWS = 400

# stage -> minimum distinct `surface` values required across DRAWS seeded draws.
# The parenthetical is the pre-repair pool followed by the count measured after
# the 2026-08-01 widening.
MIN_DISTINCT_SURFACES: dict[str, int] = {
    "71.3": 200,   # 8 -> 287     coef 1..30 x 21 reciprocal epsilons
    "71.4": 250,   # 49 -> 342    rational limits, printed non-canonically
    "71.5": 200,   # 9 -> 287
    "71.6": 250,   # 49 -> 342
    "71.7": 180,   # 11 -> 273    full reduced-fraction ratio/exponent grids
    "71.8": 250,   # 36 -> 367    a x b x N grid
    "71.9": 200,   # 45 -> 293    centre x ratio denominator x variant
    "71.10": 220,  # 5 -> 333     N in 2..999
}

# The two band-71 stages the audit never flagged. Pinned at their measured
# floors so a future edit cannot quietly narrow them into the same defect.
MIN_DISTINCT_SURFACES.update({"71.1": 150, "71.2": 120})


def _surface(problem) -> str:
    payload = getattr(problem, "cert_payload", None)
    assert isinstance(payload, str) and payload.startswith("b64:"), (
        f"{problem.stage} has no b64 cert_payload; the instance cannot be identified"
    )
    data = json.loads(base64.urlsafe_b64decode(payload[4:]).decode("utf-8"))
    surface = data.get("surface")
    assert isinstance(surface, str) and surface, f"{problem.stage} payload has no surface"
    return surface


def _draw(stage: str, draws: int = DRAWS):
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    assert names, f"{stage} has no registered generator"
    generator = GeneratorRegistry.get(names[0])
    # Never pass `problem_type`: it routes some generators to frozen smoke-test
    # instances and makes a rich stage look canned.
    return [generator.generate(_rng=random.Random(seed)) for seed in range(draws)]


@pytest.mark.parametrize("stage", sorted(MIN_DISTINCT_SURFACES))
def test_stage_instance_space_is_not_a_fixed_pool(stage):
    floor = MIN_DISTINCT_SURFACES[stage]
    surfaces = {_surface(problem) for problem in _draw(stage)}
    assert len(surfaces) >= floor, (
        f"{stage} produced only {len(surfaces)} distinct instances across {DRAWS} "
        f"seeds, below the {floor} floor. A saturated pool is memorised in one "
        f"pass regardless of how hard the question is spun -- widen the parameter "
        f"draw in verified_goal_breadth.py rather than lowering this number. "
        f"Cross-check with: scripts/audit_canned_instances.py --bands 71 71"
    )


def _trace_body(problem) -> tuple[str, ...]:
    """The rendered derivation: everything between `route:` and `check:`.

    Since 2026-09-04 the breadth envelope is given/goal/case/route, the
    derivation, then `check: recompute` and `answer:`; the `claim:`,
    `prove_leaf:` and `verified_by:` lines that named the oracle are gone.
    """
    contents = [step.content for step in problem.steps]
    start = next(i for i, c in enumerate(contents) if c.startswith("route:")) + 1
    end = next(i for i, c in enumerate(contents) if c.startswith("check:"))
    return tuple(contents[start:end])


@pytest.mark.parametrize("stage", sorted(MIN_DISTINCT_SURFACES))
def test_every_instance_renders_a_derivation(stage):
    """No draw may reach the answer without shown work.

    Widening a parameter range is the classic way to walk an op into a corner
    its renderer does not handle: the renderer returns `()`, the certificate
    scaffold still renders, and the stage silently becomes a magic jump from
    `given:` to `answer:` while certifying perfectly. This is the band-71 half
    of what `test_verified_goal_steps_coverage.py` guards structurally.
    """
    for problem in _draw(stage):
        assert _trace_body(problem), (
            f"{stage} rendered no derivation lines for surface {_surface(problem)!r}; "
            f"the answer {problem.answer!r} is a magic jump from the given data"
        )


@pytest.mark.parametrize("stage", sorted(MIN_DISTINCT_SURFACES))
def test_the_question_determines_the_trace_shape(stage):
    """Same instance => same trace, token for token (the pretraining contract).

    At each position there is exactly one correct next token, so an instance
    that admits two derivations is an unlearnable target no matter how correct
    both are. Widening a draw range is precisely the edit that can introduce a
    branch the surface does not disclose, which is why this rides alongside the
    instance-space floor rather than in a file of its own.
    """
    by_surface: dict[str, set[tuple[str, ...]]] = collections.defaultdict(set)
    for problem in _draw(stage):
        by_surface[_surface(problem)].add(_trace_body(problem))
    ambiguous = {s: bodies for s, bodies in by_surface.items() if len(bodies) > 1}
    assert not ambiguous, (
        f"{stage}: {len(ambiguous)} instance(s) produced more than one trace. "
        f"First: {next(iter(ambiguous.items()))}"
    )


@pytest.mark.parametrize("stage", sorted(MIN_DISTINCT_SURFACES))
def test_the_answer_is_not_constant(stage):
    """A widened instance space that still answers one thing taught nothing.

    Cheap, but it is the failure mode the sibling audit
    (`scripts/audit_answer_distribution.py`) exists for, and a stage can pass
    the surface floor above while collapsing here.
    """
    answers = collections.Counter(problem.answer for problem in _draw(stage))
    assert len(answers) > 1, f"{stage} has a single answer across {DRAWS} draws"
