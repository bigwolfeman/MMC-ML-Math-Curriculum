"""Forward lookback, and the shard set it implies.

`lookback_all_stages` exists for a repair pass over an ALREADY-COMPLETED
schedule: retraining 24.3.3 with the default backward-only review drops 80.1
out of the mix entirely, so the repair buys a fix in one band and pays for it
in forgetting in another.

Two claims, both about `_get_required_stages` -- which drives SHARD WARMUP, not
just sampling:

* with the flag on, review reaches stages numerically AHEAD of the current one;
* required stages honour `excluded_lookback_stages`, because a shard that the
  review draw will never select is pure tokenizer cost. That was negligible
  while the exclusion list was `["1"]`. On a repair re-run the list is every
  stage being retrained -- 433 of 1,070 scheduled as of 2026-08-01 -- and the
  waste becomes the majority of the warmup.

The current stage is exempt from the second rule: on a repair re-run it is
itself in the exclusion list (the schedule and the exclusion set are the same
set by construction), and it is drawn from the current-focus bucket.
"""
from __future__ import annotations

from olympiad_data.datasets.curriculum_sampler import CurriculumSampler, SamplerConfig


class _Shards:
    """Minimal stand-in: the sampler only needs shard bookkeeping to exist."""

    def __init__(self):
        self.config = type("C", (), {"max_cached_shards": 15})()

    def is_stage_ready(self, stage):  # pragma: no cover - not exercised here
        return False


def _sampler(current: str, **config_kwargs) -> CurriculumSampler:
    return CurriculumSampler(
        shard_manager=_Shards(),
        current_stage=current,
        config=SamplerConfig(**config_kwargs),
    )


def _required(current: str, **config_kwargs) -> list[str]:
    sampler = _sampler(current, **config_kwargs)
    return [str(stage) for stage in sampler._get_required_stages()]


def test_default_lookback_reaches_only_backward():
    required = _required("24.3")
    assert "24.3" in required
    ahead = [s for s in required if s.split(".")[0].isdigit() and int(s.split(".")[0]) > 24]
    # Preview may add the immediate next stage below band 11; nothing from 80.
    assert not any(s.startswith("80.") for s in ahead), ahead[:10]


def test_forward_lookback_reaches_ahead_of_the_current_stage():
    required = _required("24.3", lookback_all_stages=True)
    assert "24.3" in required
    assert any(s.startswith("80.") for s in required), (
        "lookback_all_stages did not reach band 80; a repair pass at band 24 "
        "would train 24.x while band 80 leaves the mixture entirely"
    )
    assert any(s.startswith("2.") for s in required), "backward review was lost"


def test_required_stages_drop_what_review_can_never_draw():
    everything = _required("24.3", lookback_all_stages=True)
    excluded = frozenset(s for s in everything if s.startswith("80."))
    assert excluded, "fixture precondition: band 80 must be reachable"
    trimmed = _required(
        "24.3", lookback_all_stages=True, excluded_lookback_stages=excluded
    )
    assert not (set(trimmed) & excluded), (
        "excluded stages are still warmed as required shards: "
        f"{sorted(set(trimmed) & excluded)[:5]}"
    )
    assert len(trimmed) == len(everything) - len(excluded)


def test_the_current_stage_survives_its_own_exclusion():
    """A repair re-run excludes every stage it schedules, including this one."""
    required = _required(
        "24.3",
        lookback_all_stages=True,
        excluded_lookback_stages=frozenset({"24.3", "80.1"}),
    )
    assert "24.3" in required, (
        "the current stage was filtered out of its own required set; the "
        "repair re-run excludes every scheduled stage from lookback, so this "
        "would leave the stage being trained with no shard"
    )
    assert "80.1" not in required
