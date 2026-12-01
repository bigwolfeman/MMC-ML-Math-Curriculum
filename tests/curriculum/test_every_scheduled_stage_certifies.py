"""Every DSL stage the SmolLM2 schedules draw produces a certified sample through the real shard path.

A stage that cannot certify one sample stops a training run: ``ShardManager._generate_shard``
raises ``RuntimeError: Certified shard generation failed`` and nothing above the sampler catches
it (26.2 and 26.3 did this for every draw until 2026-11-06: ``unsupported strategy key``). This
test builds the real manager (SmolLM2 tokenizer with the think_boxed record tokens, the run's
spinner, certification with the schedules' policy and attempt budget, the 512 length gate) and
generates one shard per stage, so any failure is the failure a run would hit.

Stage set: for each of ``smollm2_staged_ideal`` and ``smollm2_staged_practical``, the old
schedule's stages plus the sibling fragments. That is every stage whose DSL rows Phase A, the
Phase B sibling bundles and the Phase C recovery mix draw (Phase B tool stages draw tool rows
only). It is read from the YAML, so the test needs no tool pool.

Size: ``OLYMPIAD_CERTIFIED_SAMPLES_PER_STAGE`` samples per stage (default 1: 1,257 tests in about 15 s;
30 per stage, the 2026-11-06 audit draw, takes about 32 s; measured 2026-11-07 on the workstation).
"""
from __future__ import annotations

import functools
import os
from pathlib import Path

import pytest
import yaml

from olympiad_data.curriculum.phase_compose import (
    load_old_schedule,
    old_schedule_stages,
    sibling_fragment_members,
)
from olympiad_data.curriculum.schedule_compose import real_sample_stages

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = ROOT / "configs"
SCHEDULES = ("smollm2_staged_ideal", "smollm2_staged_practical")
SAMPLES = int(os.environ.get("OLYMPIAD_CERTIFIED_SAMPLES_PER_STAGE", "1"))
SEED = 20260930  # run.seed of the SmolLM2 pilot config


def _schedule(name: str) -> dict:
    return yaml.safe_load((CONFIGS / "curriculum" / f"{name}.yaml").read_text())


def scheduled_dsl_stages() -> list[str]:
    """Old-schedule stages plus sibling-fragment stages of both SmolLM2 schedules, deduplicated."""

    seen: dict[str, None] = {}
    for name in SCHEDULES:
        doc = _schedule(name)
        old = old_schedule_stages(load_old_schedule(CONFIGS, str(doc["old_schedule"])), CONFIGS)
        for stage in real_sample_stages(old):
            seen.setdefault(str(stage), None)
        for stage, _ in sibling_fragment_members(doc["sibling_fragments"], CONFIGS):
            seen.setdefault(str(stage), None)
    return list(seen)


@functools.lru_cache(maxsize=None)
def _manager():
    from olympiad_data.datasets.shard_manager import ShardConfig, ShardManager
    from olympiad_data.language import create_spinner
    from olympiad_data.tool_records.trained_form import THINK_BOXED, model_tokenizer_name
    from olympiad_data.vocab import build_augmented_tokenizer

    try:
        tokenizer, formatter = build_augmented_tokenizer(
            tokenizer_name=model_tokenizer_name(), record_format=THINK_BOXED, local_files_only=True
        )
    except OSError as exc:  # the SmolLM2 tokenizer is not in the local HF cache
        pytest.skip(f"SmolLM2 tokenizer not available offline: {exc}")
    certification = _schedule(SCHEDULES[0])["certification"]
    config = ShardConfig(
        shard_size=SAMPLES,
        max_seq_len=512,
        num_workers=1,
        generation_workers=1,
        require_certification=True,
        certification_policy=certification["policy"],
        max_certification_attempts=int(certification["max_attempts"]),
        certification_manifest=False,
    )
    return ShardManager(tokenizer, create_spinner(seed=SEED), formatter, config=config, seed=SEED)


def test_both_schedules_agree_on_the_certification_policy():
    policies = {(d["certification"]["policy"], d["certification"]["max_attempts"]) for d in map(_schedule, SCHEDULES)}
    assert len(policies) == 1, policies


def test_the_stage_set_is_the_schedules_dsl_stages():
    stages = scheduled_dsl_stages()
    assert len(stages) == len(set(stages))
    # Spot anchors: a Phase A old stage, the two stages that blocked the run, a sibling.
    for stage in ("2.1", "26.2", "26.3", "26.19"):
        assert stage in stages


@pytest.mark.parametrize("stage", scheduled_dsl_stages())
def test_every_scheduled_stage_yields_a_certified_sample(stage):
    manager = _manager()
    try:
        shard = manager._generate_shard(stage, generation_epoch=0)
    except RuntimeError as exc:
        # A file-backed stage (band 85 reads data/ir/, gitignored) cannot draw in a checkout
        # without its built pool. That is a missing build artifact, not a generator defect;
        # the skip names the file so it stays visible.
        if isinstance(exc.__cause__, FileNotFoundError):
            pytest.skip(f"stage {stage} needs a built data pool: {exc.__cause__}")
        raise
    finally:
        manager._shards.clear()
    assert len(shard) == SAMPLES
