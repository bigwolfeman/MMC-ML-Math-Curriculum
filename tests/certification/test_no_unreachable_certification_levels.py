"""No stage may require a certification level it cannot structurally reach.

Background (2026-07-25): every band in 71-84 had exactly one substage whose
TITLE contained the word "Assembly". `verified_goal_breadth._problem_type` used
that title to append `_proof_assembly`, which trips the
`problem_type_min_levels` blanket in `certification/policy.py` and requires
C3_PROOF_ASSEMBLY. But the breadth builders emit ONE leaf and use the legacy
single-payload oracle path, so C3 is unreachable. All 14 required C3, achieved
C2, and failed certification on 100% of samples.

That is not cosmetic. Under `require_certification` the shard builder
quarantines, retries to `max_attempts`, then RAISES -- so these stages would
hard-crash shard generation the moment bands 71-84 are scheduled. They were
latent only because the composed run stops at 70.6, which is exactly the kind of
bug that waits until a curriculum extension to detonate.

A stage that cannot certify produces no training data at best and kills the run
at worst, so this is checked for every registered stage, not just the ones we
happened to find.
"""
from __future__ import annotations

import random

import pytest

import mmc.generators  # noqa: F401  registers every generator
from mmc.certification import build_certification_report
from mmc.curriculum.stages import SUBSTAGE_CONFIGS
from mmc.generators.registry import GeneratorRegistry
from mmc.core.local_data import LocalDataMissing

# The 14 that were broken. Named explicitly so a regression names itself rather
# than showing up as an anonymous count.
FORMERLY_UNREACHABLE = (
    "71.10", "72.10", "73.8", "74.10", "75.8", "76.8", "77.8",
    "78.9", "79.8", "80.8", "81.8", "82.8", "83.8", "84.9",
)


def _generator(stage: str):
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    return GeneratorRegistry.get(names[0]) if names else None


@pytest.mark.parametrize("stage", FORMERLY_UNREACHABLE)
def test_formerly_unreachable_assembly_stages_certify(stage):
    gen = _generator(stage)
    if gen is None:
        pytest.skip(f"{stage} has no registered generator")
    for seed in range(4):
        problem = gen.generate(_rng=random.Random(seed))
        report = build_certification_report(problem, policy="curriculum_certified", use_z3=False)
        assert report.accepted, (
            stage, seed, report.required_level, report.achieved_level,
            "required a level it cannot reach",
        )


@pytest.mark.parametrize("stage", FORMERLY_UNREACHABLE)
def test_single_leaf_stages_do_not_claim_assembly(stage):
    """A one-leaf stage must not emit assembly ceremony.

    `lemma:`/`depends_on:`/`assemble:` over a single leaf is assembly ritual
    with no assembly -- the decorative-fake pattern policy.py ruled on for
    24.14 and 28.9. Certifying is not enough; the trace must also stop claiming
    a structure it does not have.
    """
    gen = _generator(stage)
    if gen is None:
        pytest.skip(f"{stage} has no registered generator")
    problem = gen.generate(_rng=random.Random(0))
    lines = [step.content for step in problem.steps]
    leaves = [ln for ln in lines if ln.startswith("prove_leaf:")]
    if len(leaves) >= 2:
        return  # a genuine multi-leaf assembly may legitimately assemble
    for marker in ("assemble:", "depends_on:"):
        assert not any(ln.startswith(marker) for ln in lines), (
            f"{stage}: single-leaf stage emits {marker!r} ceremony:\n" + "\n".join(lines)
        )


def test_no_registered_stage_requires_an_unreachable_level():
    """Sweep: certification must be reachable everywhere, not just where we looked."""
    failures = []
    for stage, config in sorted(SUBSTAGE_CONFIGS.items()):
        if "." not in stage or not stage.replace(".", "").isdigit():
            continue
        if config.parent_stage < 37:
            continue  # <=36 is frozen curriculum; audited separately
        gen = _generator(stage)
        if gen is None:
            continue
        try:
            problem = gen.generate(_rng=random.Random(0))
        except LocalDataMissing:  # a file-backed stage on a clone without its local data
            continue
        except Exception as exc:  # a stage that cannot generate is also broken
            failures.append((stage, f"generate raised {type(exc).__name__}: {exc}"))
            continue
        report = build_certification_report(problem, policy="curriculum_certified", use_z3=False)
        if not report.accepted:
            failures.append((stage, f"required={report.required_level} achieved={report.achieved_level}"))
    assert not failures, f"{len(failures)} stages cannot certify: {failures[:12]}"
