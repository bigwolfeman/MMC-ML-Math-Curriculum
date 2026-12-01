"""D-12: the c1/c3/c4 breadth clusters must GENERATE, not replay a pool.

`scripts/audit_canned_instances.py` measured 21 stages in bands 72-84 replaying
a fixed list of problems -- 83.5 produced exactly FOUR distinct problems at any
number of draws, the worst generator in the corpus. The audit is a sweep run by
hand; this is the always-on gate, and it pins four properties at once because
widening an instance space is exactly the change that can break the other three.

Per stage:

1. **Distinct surfaces.** Keyed on `cert_payload`'s `surface`, not on the
   question, because bands 71-84 spin their question so hard that the phrasing
   count says nothing about the instance count (one stage carried 18,109
   distinct questions over 29 instances). Same key as `audit_canned_instances`.
2. **Non-empty derivation.** The 2026-07-24 headline defect was
   `generate_reasoning()` returning `()`, leaving stages certified correct and
   unlearnable at the same time. A widened draw that reaches an op with no
   renderer regresses to exactly that.
3. **Same surface => byte-identical trace body.** The pretraining contract's
   Tier-1 rule: the question must fix the trace SHAPE. Two of these stages
   violated it before the repair (78.7 built its per-bin lines in a different
   order from the one the question listed; 83.6 appended a fourth eval line on
   40% of draws with nothing in the question to say so).
4. **The answer is not constant.** A wider pool of one-answer problems is not
   an improvement.

Three stages are pinned at a value the audit still calls canned, with the
argument in `EXPECTED_MINIMUM` below. They are bounded by the token ceiling or
by a renderer table, not by the draw ranges, and inventing variety to clear a
detector would be worse than recording the bound.

**Mutation-verified.** `tests/generators/_pre_repair_breadth_c134.py` restores
the pre-repair builders from git HEAD in-process. Loaded as a pytest plugin it
produces `22 failed, 62 passed`: every instance-space assertion except 84.3's
(which the repair did not widen, and whose row says why), plus the two
trace-shape assertions 78.7 and 83.6 were violating. Run:

    PYTHONPATH=tests ./.venv/bin/pytest \\
        tests/generators/test_verified_goal_breadth_c134_instance_space.py \\
        -p generators._pre_repair_breadth_c134 -q

(`tests/` has no `__init__.py`, so the plugin is addressed through `tests` on
the path rather than as `tests.generators.…`.)
"""
from __future__ import annotations

import base64
import json
import random

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 600

# Trace lines that every verified-goal stage emits regardless of its payload.
# What is left is the DERIVATION, which is what the renderers produce and what
# the 2026-07-24 audit found missing.
SCAFFOLD_OPS = frozenset({
    "given", "goal", "case", "route", "claim", "prove_leaf", "check",
    "verified_by", "answer", "lemma", "depends_on", "assemble",
})

# stage -> distinct surfaces required over DRAWS draws.
#
# Set at roughly 70% of the measured value on 2026-08-01, so ordinary drift in a
# draw range does not trip the gate while a collapse back toward a fixed pool
# does. The comment on each row is (pre-repair pool, measured at DRAWS after).
EXPECTED_MINIMUM = {
    "72.7": 300,   # 40 -> 441
    "73.2": 220,   # 40 -> 319
    "73.6": 260,   # 84 -> 384
    "77.3": 310,   # 48 -> 454
    "77.8": 230,   # 7 -> 343
    "78.7": 300,   # 80 -> 448
    "78.9": 350,   # 24 -> 504
    "79.2": 300,   # 48 -> 449
    "81.4": 110,   # 29 -> 157
    "81.7": 280,   # 9 -> 415
    # 83.1: 32 -> 251 -> 123 (2026-09-05). The one-operation-per-link renderer
    # (`_cov_matrix_psd` / `_eig_2x2_rational`) costs ~60 tokens more than the
    # fused trace the live run plateaued on, so the instance filters now admit
    # only integer covariance (zero-mean lane) and even a−b (comonotone lane)
    # under re-measured print budgets. 26 + 134 instances; measured 123 over
    # 600 draws, pinned at 85 (~70%).
    "83.1": 85,
    "83.4": 230,   # 50 -> 331
    "83.5": 240,   # 4 -> 347   (the corpus's worst generator before the repair)
    "83.6": 400,   # 80 -> 576
    # --- bounded, and pinned AT their real value rather than below it --------
    # 83.8: 6 -> 61. The moment/eigen/Rayleigh chain renders a fixed twelve-line
    # derivation and the stage measured 504 tokens of a 512 ceiling, so the
    # instance space is bounded by the DIGITS the derivation may print
    # (`_PM_ONE_PRINT_BUDGET`). A budget of 51 buys 68 instances and measured
    # 509; 55 buys 86 and goes over. Widening past that needs an asymmetric
    # support, which needs a rational discriminant AND a second question schema.
    # 2026-09-05: 22 under the one-operation-per-link renderer (integer c,
    # `_PM_ONE_PRINT_BUDGET` 54 -> 30, every admitted instance forced and
    # measured at 496 worst). Pinned at its full value.
    "83.8": 22,
    # 84.2: 10 -> 16, the complete space. The instance IS a (theorem,
    # evidence-subset) pair, and `verified_goal_steps_c4._CONCLUSION` maps
    # exactly three precondition sets, so there are 2**3 + 2**2 + 2**2 = 16 of
    # them. Two more honest ledgers over precondition names the renderer already
    # maps -- EVT on {continuous_on_ab}, Darboux on {differentiable_on_ab} --
    # would take it to 20, and need renderer entries this file does not own.
    "84.2": 16,
    # 84.3: 36, unchanged by the repair and already the complete space. The
    # trace replays three compositions with one eval line per domain element, so
    # n=4 costs ~68 tokens against 10 of headroom (measured 502). At n=3 the
    # space is |S_3| x |S_3| = 36 pairs exactly, and the question states both
    # tables, so 36 is the count and not an artifact of the draw.
    "84.3": 36,
    # ------------------------------------------------------------------------
    "84.5": 165,   # 108 -> 238
    "84.6": 300,   # 114 -> 445
    "84.7": 175,   # 30 -> 256
    "84.9": 200,   # 9 -> 298
}

# The three above whose pinned minimum is their measured value. Recorded so the
# mutation run's "these did not go red" is a stated expectation, not a gap.
BOUNDED_BY_DESIGN = frozenset({"83.8", "84.2", "84.3"})


def _surface(problem) -> str:
    """The instance key `scripts/audit_canned_instances.py` uses."""
    payload = getattr(problem, "cert_payload", None)
    assert isinstance(payload, str) and payload.startswith("b64:"), (
        "verified-goal stages must carry a b64 cert_payload; without one the "
        "instance count degrades to a count of PHRASINGS"
    )
    data = json.loads(base64.urlsafe_b64decode(payload[4:]).decode("utf-8"))
    surface = data.get("surface")
    assert isinstance(surface, str) and surface, "cert_payload carries no surface"
    return surface


def _body(problem) -> str:
    return "\n".join(
        step.content for step in problem.steps
        if getattr(step, "operation", None) not in SCAFFOLD_OPS
    )


@pytest.fixture(scope="module")
def draws():
    """stage -> [(surface, body, answer), ...] over DRAWS seeded draws."""

    cache: dict[str, list[tuple[str, str, str]]] = {}

    def _draw(stage: str):
        if stage not in cache:
            names = GeneratorRegistry.for_stage(stage, instantiate=False)
            assert names, f"{stage} has no registered generator"
            generator = GeneratorRegistry.get(names[0])
            rows = []
            for seed in range(DRAWS):
                # NEVER pass problem_type: an explicit type routes some
                # generators to frozen smoke-test instances and makes a rich
                # stage read as canned.
                problem = generator.generate(_rng=random.Random(seed))
                rows.append((_surface(problem), _body(problem), problem.answer))
            cache[stage] = rows
        return cache[stage]

    return _draw


@pytest.mark.parametrize("stage", sorted(EXPECTED_MINIMUM))
def test_stage_draws_a_wide_instance_space(stage, draws):
    rows = draws(stage)
    surfaces = {surface for surface, _, _ in rows}
    assert len(surfaces) >= EXPECTED_MINIMUM[stage], (
        f"{stage} produced {len(surfaces)} distinct instances over {DRAWS} draws, "
        f"below the {EXPECTED_MINIMUM[stage]} this stage was repaired to. A "
        f"generator that replays a fixed list is memorised in one pass whatever "
        f"its answers look like. Widen the DRAW RANGES; do not widen the "
        f"question phrasing, which this measurement deliberately cannot see."
    )


@pytest.mark.parametrize("stage", sorted(EXPECTED_MINIMUM))
def test_every_draw_renders_a_derivation(stage, draws):
    empty = [surface for surface, body, _ in draws(stage) if not body.strip()]
    assert not empty, (
        f"{stage} rendered an empty derivation on {len(empty)} draws, e.g. "
        f"{empty[0]!r}. An op with no renderer emits no lines, which leaves the "
        f"stage certified correct and unlearnable at the same time -- the "
        f"2026-07-24 headline defect. Register the renderer, or do not emit the op."
    )


@pytest.mark.parametrize("stage", sorted(EXPECTED_MINIMUM))
def test_one_surface_yields_one_trace_body(stage, draws):
    seen: dict[str, str] = {}
    collisions: list[str] = []
    for surface, body, _ in draws(stage):
        if surface in seen:
            if seen[surface] != body:
                collisions.append(surface)
        else:
            seen[surface] = body
    assert not collisions, (
        f"{stage}: {len(set(collisions))} surfaces render more than one trace "
        f"body, e.g. {collisions[0]!r}. The pretraining contract requires the "
        f"question to fix the trace SHAPE -- at a position where two bodies are "
        f"both correct the target is non-unique and the stage is unlearnable. "
        f"Either disclose the hidden choice in the surface or make it canonical."
    )


@pytest.mark.parametrize("stage", sorted(EXPECTED_MINIMUM))
def test_the_answer_is_not_constant(stage, draws):
    answers = {answer for _, _, answer in draws(stage)}
    assert len(answers) > 1, (
        f"{stage} answered {answers} on every one of {DRAWS} draws. A single-"
        f"answer stage scores 100% for free and measures nothing; a wider pool "
        f"of instances that all answer the same thing is not an improvement."
    )
