"""A `registry_parents` expansion emits a parent's own lanes, never its siblings.

Commit 1fef56f registered 170 sibling stages under their parent bands (8.8-8.11
beside band 8, 9.10-9.17 beside band 9, ...). The registry enumerates them with
the old lanes, so every schedule that expands `registry_parents: [.., 8]` or
`[9]` silently gained them mid-schedule: every later stage index moved, the
08-02 repair list stopped covering its own baseline, and the siblings' own
fragment (`runs/beside_siblings_bundled.yaml`, deliberately unwired) would
raise a duplicate-owner error the day it is wired.
"""
from __future__ import annotations

from pathlib import Path

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.curriculum.schedule_compose import (
    compose_schedule_fragments,
    real_sample_stages,
)
from olympiad_data.curriculum.stages import SIBLING_STAGE_IDS, SUBSTAGE_CONFIGS
from olympiad_data.vocab.runtime_resolver import enumerate_runtime_stage_ids

CONFIG_ROOT = Path(__file__).resolve().parents[2] / "configs"

# The lanes each band had at 61d66d2, the last commit before the siblings.
OLD_LANES = {
    8: [f"8.{index}" for index in range(1, 8)],
    9: [f"9.{index}" for index in range(1, 10)],
}


def _compose(fragments):
    return compose_schedule_fragments(fragments, config_root=CONFIG_ROOT, stage1_id="1")


def test_sibling_ids_name_registered_stages_the_registry_enumerates():
    """Keeps the next test from passing vacuously on an empty sibling set."""
    assert SIBLING_STAGE_IDS <= set(SUBSTAGE_CONFIGS)
    for band in OLD_LANES:
        enumerated = set(enumerate_runtime_stage_ids([band]))
        assert enumerated & SIBLING_STAGE_IDS, f"band {band} has no sibling to exclude"


@pytest.mark.parametrize("band", sorted(OLD_LANES))
def test_registry_expansion_is_the_old_lanes_exactly(band):
    schedule = _compose([{"registry_parents": [band]}])
    assert [str(stage["stage_id"]) for stage in schedule[1:]] == OLD_LANES[band]


def test_sibling_fragment_composes_beside_the_registry_expansion():
    schedule = _compose(
        [
            {"registry_parents": [2, 3, 4, 5, 6, 7, 8]},
            {"path": "runs/beside_siblings_bundled.yaml"},
        ]
    )
    members = real_sample_stages(schedule[1:])
    assert members.count("8.8") == 1
    bundle = next(s for s in schedule if s["stage_id"] == "bundle.8.beside_siblings")
    assert bundle["sample_stages"] == ["8.8", "8.9", "8.10", "8.11"]
