"""The canned-instance detector has to be able to FAIL.

`scripts/audit_canned_instances.py` is the only thing standing between us and a
stage the model memorises in one pass. Until 2026-08-01 nobody had ever watched
it fire on a known input, and it turned out to be blind in exactly the size
range it exists to cover (D-12):

    saturated = seen_large <= seen_small * 1.10

compared distinct counts at 40 draws against 200. A 20-item pool needs ~72
draws to be fully seen (coupon-collector, 20*H_20 = 72), so 40 draws found ~16
and 200 found 20 -- and `20 > 16*1.10` read as *"still growing -> clean."* Run
at its defaults the detector reported 8 saturated pools across bands 2-84; run
at 400 samples on the same code it reported 134.

So this file does what no amount of re-reading the detector could: it hands it
generators whose pool size is KNOWN by construction and asserts the verdict, in
both directions --

  * a pool of exactly N is flagged, for the N that used to escape;
  * an open space is NOT flagged, so the repair cannot be "flag everything";
  * the OLD sample sizes still miss those same pools, which is the evidence
    that the sizes were the bug rather than a coincidence;
  * the detection CEILING is pinned, so the module docstring cannot drift into
    claiming coverage the sampling does not buy.

`test_the_old_sample_size_missed_these_pools` is the load-bearing one. If it
ever starts passing at 40 samples, the coupon-collector argument above is wrong
and this whole file needs rethinking.
"""
from __future__ import annotations

import base64
import json
import random
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

from audit_canned_instances import (  # noqa: E402
    CANNED_RATIO,
    DEFAULT_SAMPLES,
    SATURATION_TOLERANCE,
    instance_key,
    scan_generator,
)

# Unrelated rng calls before the pool index is drawn. NOT cosmetic: a bare
# `random.Random(seed).randrange(20)` over consecutive seeds is a
# low-discrepancy sequence, not an iid sample -- it covers a 20-item pool
# COMPLETELY in 20 draws, which no real generator does (every one of them burns
# rng state on shape, coefficients and phrasing first). With the raw form the
# old-settings control test below passes for the wrong reason: the pool looks
# saturated at 40 draws and the 40/200 detector flags it, hiding the very bug
# this file exists to demonstrate. Measured: 4 warm-up calls put the coverage
# curve within ~8% of the coupon-collector expectation.
_PRELUDE_DRAWS = 4


class _Problem:
    __slots__ = ("question_template", "cert_payload")

    def __init__(self, question_template: str, cert_payload: str | None = None) -> None:
        self.question_template = question_template
        self.cert_payload = cert_payload


class FixedPool:
    """Replays exactly `size` questions, chosen uniformly.

    The shape the detector exists to find: 64.9 had all five of its problem
    types hardcoded to a single instance, 64.3 three of four.
    """

    def __init__(self, size: int) -> None:
        self.size = size

    def generate(self, _rng: random.Random):
        for _ in range(_PRELUDE_DRAWS):
            _rng.random()
        return _Problem(f"canned instance #{_rng.randrange(self.size)}")


class OpenSpace:
    """A generator whose instance space is effectively unbounded.

    The counter-case. A detector that cannot tell this from a pool is useless in
    the other direction -- it would condemn every stage in the curriculum.
    """

    def generate(self, _rng: random.Random):
        for _ in range(_PRELUDE_DRAWS):
            _rng.random()
        return _Problem(f"instance {_rng.randrange(10 ** 9)}")


# The sizes D-12 measured escaping the old settings: 15.10, 15.11 and 26.4 at
# pool 20, 84.3 at 24, 9.4 at 27, 10.11 at 28.
ESCAPED_POOL_SIZES = (20, 24, 30)


def test_the_fixture_matches_the_coupon_collector_curve() -> None:
    """The synthetic pool must sample like a real generator, or it proves nothing.

    Every claim below rests on `seen(k) ~ N*(1 - (1-1/N)^k)`. If the fixture's
    draws were better spread than that, the "old settings missed it" tests would
    be measuring the fixture rather than the detector.
    """
    for size in ESCAPED_POOL_SIZES:
        expected = size * (1 - (1 - 1 / size) ** 40)
        seen = scan_generator(FixedPool(size), samples=40).seen_small
        assert abs(seen - expected) / expected < 0.20, (
            f"pool of {size}: fixture saw {seen} distinct in 40 draws against a "
            f"coupon-collector expectation of {expected:.1f}. Raise "
            f"_PRELUDE_DRAWS -- a fixture that covers its own pool faster than "
            f"chance makes the control test below vacuous."
        )


@pytest.mark.parametrize("size", ESCAPED_POOL_SIZES)
def test_detector_flags_a_known_pool(size: int) -> None:
    scan = scan_generator(FixedPool(size), samples=DEFAULT_SAMPLES)
    assert scan.seen_large == size, (
        f"a pool of {size} should be fully enumerated by {DEFAULT_SAMPLES * 5} "
        f"draws; saw {scan.seen_large}"
    )
    assert scan.saturated, (
        f"pool of {size}: {scan.seen_small} distinct at {scan.small} draws vs "
        f"{scan.seen_large} at {scan.large} -- not read as saturated"
    )
    assert scan.flagged, f"pool of {size} not flagged: {scan}"


@pytest.mark.parametrize("size", ESCAPED_POOL_SIZES)
def test_the_old_sample_size_missed_these_pools(size: int) -> None:
    """The D-12 diagnosis, executed rather than argued.

    At 40/200 draws the small checkpoint has not finished collecting the pool,
    so the large sample legitimately finds MORE -- and "found more" is the
    detector's own definition of a healthy, still-growing space.
    """
    scan = scan_generator(FixedPool(size), samples=40)
    assert scan.seen_small < scan.seen_large, (
        f"pool of {size} was already saturated at 40 draws, so the old sample "
        f"size was adequate for it and it does not belong in this list"
    )
    assert not scan.flagged, (
        f"pool of {size} IS flagged at the old 40/200 sample sizes "
        f"({scan.seen_small} -> {scan.seen_large}); the D-12 diagnosis that the "
        f"sizes were the bug no longer holds and this file needs rewriting"
    )


def test_a_single_instance_generator_is_flagged() -> None:
    """The original 64.9 shape: one hardcoded instance, replayed forever."""
    scan = scan_generator(FixedPool(1), samples=DEFAULT_SAMPLES)
    assert scan.seen_large == 1 and scan.flagged, scan


def test_detector_does_not_flag_an_open_space() -> None:
    scan = scan_generator(OpenSpace(), samples=DEFAULT_SAMPLES)
    assert not scan.flagged, f"an unbounded generator was called canned: {scan}"


def test_the_documented_detection_ceiling_is_the_real_one() -> None:
    """Pin the limit, so the docstring cannot quietly over-claim.

    At 400/2,000 the saturation rule catches pools up to ~150 and stops there:
    a 200-item pool is still growing at the small checkpoint (177 -> 200) and
    reads as clean. That is a measured blind spot, and it stays visible only if
    something asserts it.
    """
    assert scan_generator(FixedPool(150), samples=DEFAULT_SAMPLES).flagged, (
        "a 150-item pool no longer flags; the ceiling moved DOWN and the "
        "docstring's table is now wrong"
    )
    above = scan_generator(FixedPool(200), samples=DEFAULT_SAMPLES)
    assert not above.flagged, (
        f"a 200-item pool now flags ({above.seen_small} -> {above.seen_large}); "
        f"the ceiling moved UP, which is good -- raise it in the script's "
        f"docstring table and here rather than deleting this test"
    )



class SpunPool:
    """A canned instance pool behind a freshly-worded question every draw.

    The verified-goal shape, and the THIRD D-12 hole. `verified_goal._question`
    picks a template, a `flavor` and a `view` per draw, so `question_template`
    is nearly unique even when the instance underneath repeats: 79.3 replayed 29
    instances behind ~2,000 distinct questions and read clean at every sample
    size this detector had ever run at, because it was counting phrasings.
    """

    def __init__(self, size: int) -> None:
        self.size = size

    def generate(self, _rng: random.Random):
        for _ in range(_PRELUDE_DRAWS):
            _rng.random()
        surface = f"instance {_rng.randrange(self.size)}"
        payload = base64.urlsafe_b64encode(
            json.dumps({"surface": surface}).encode("utf-8")
        ).decode("ascii")
        return _Problem(
            f"Resolve the ledger case {_rng.randrange(10 ** 9)}: {surface}.",
            cert_payload="b64:" + payload,
        )


def test_a_pool_hidden_behind_spun_phrasing_is_flagged() -> None:
    scan = scan_generator(SpunPool(29), samples=DEFAULT_SAMPLES)
    assert scan.seen_large == 29, (
        f"the detector counted {scan.seen_large} instances for a 29-instance "
        f"pool, so it is measuring the phrasing again rather than `surface`"
    )
    assert scan.flagged, scan


def test_the_spun_fixture_really_does_hide_its_pool_from_the_question() -> None:
    """The fixture has to reproduce the defect, or the test above proves nothing."""
    questions = {
        SpunPool(29).generate(random.Random(seed)).question_template
        for seed in range(400)
    }
    assert len(questions) > 350, (
        f"SpunPool only produced {len(questions)} distinct questions in 400 "
        f"draws; it is not standing in for a heavily-spun verified-goal stage"
    )


def test_keying_falls_back_to_the_question_without_a_payload() -> None:
    """Non-verified-goal generators must measure exactly as they did before."""
    assert instance_key(_Problem("plain question")) == "plain question"
    assert instance_key(_Problem("q", cert_payload="not-base64")) == "q"
    assert instance_key(_Problem("q", cert_payload="b64:@@@corrupt@@@")) == "q"


def test_the_shipped_default_is_large_enough_for_the_pools_above() -> None:
    """Pin the constants, not just the behaviour.

    Every assertion above is parameterised on `DEFAULT_SAMPLES`, so lowering the
    default back toward 40 would quietly turn this file into a test of a
    detector nobody runs.
    """
    assert DEFAULT_SAMPLES >= 400, DEFAULT_SAMPLES
    assert SATURATION_TOLERANCE == pytest.approx(1.10)
    assert CANNED_RATIO == pytest.approx(0.25)


class _StageConfig:
    """The one field `scan_stages` reads off a substage config."""

    __slots__ = ("parent_stage",)

    def __init__(self, parent_stage: int) -> None:
        self.parent_stage = parent_stage


class _StubRegistry:
    """A registry holding one stage whose FIRST generator is the rich one.

    This is the exact shape of the bug: `for_stage("6.10.5")` returned three
    names, index 0 rich and indices 1-2 replaying 8 questions each, so a walk
    that stopped at `names[0]` called the stage clean.
    """

    def __init__(self, mapping: dict[str, list[str]], generators: dict) -> None:
        self._mapping = mapping
        self._generators = generators

    def for_stage(self, stage: str, instantiate: bool = True) -> list[str]:
        return list(self._mapping.get(stage, ()))

    def get(self, name: str):
        return self._generators[name]


def test_every_generator_is_scanned_not_just_the_first() -> None:
    """The second D-12 hole: `names[0]` hid canned siblings.

    **Injected, deliberately.** The first version of this gate asserted that the
    REAL stage 6.10.5 still measured as canned -- which made its green light
    depend on that defect staying unfixed, and it duly inverted the moment 6.10.5
    was repaired (2026-08-01). A gate that fails when the bug is fixed is not a
    gate. The property under test is how `scan_stages` WALKS a registry, so the
    registry is stubbed and the pool sizes are known by construction.
    """
    from audit_canned_instances import scan_stages

    generators = {
        "rich_first": OpenSpace(),
        "canned_sibling_a": FixedPool(8),
        "canned_sibling_b": FixedPool(8),
    }
    registry = _StubRegistry(
        {"6.10.5": ["rich_first", "canned_sibling_a", "canned_sibling_b"]},
        generators,
    )
    configs = {"6.10.5": _StageConfig(parent_stage=6)}

    rows, scanned = scan_stages(
        6, 6, samples=DEFAULT_SAMPLES, stage_configs=configs, registry=registry
    )
    flagged = {name for _, name, _ in rows}

    assert scanned == 3, (
        f"scan_stages examined {scanned} generators on a 3-generator stage; it "
        f"is skipping siblings again"
    )
    assert flagged == {"canned_sibling_a", "canned_sibling_b"}, flagged
    assert "rich_first" not in flagged, (
        "the open-space generator was flagged, so the walk is condemning "
        "everything rather than finding pools"
    )

    # ...and the regression itself: a names[0]-only walk sees nothing at all.
    first_only = _StubRegistry({"6.10.5": ["rich_first"]}, generators)
    rows_first, _ = scan_stages(
        6, 6, samples=DEFAULT_SAMPLES, stage_configs=configs, registry=first_only
    )
    assert not rows_first, (
        "scanning only names[0] flagged something, so this fixture no longer "
        "reproduces the hole -- make rich_first genuinely open-ended"
    )
