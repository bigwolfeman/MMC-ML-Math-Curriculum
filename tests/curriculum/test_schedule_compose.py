from pathlib import Path

from hydra import compose, initialize_config_dir
from omegaconf import OmegaConf

from olympiad_data.curriculum.schedule_compose import (
    compose_schedule_fragments,
    real_sample_stages,
)
from olympiad_data.curriculum.breadth_siblings import HELD_SIBLINGS
from olympiad_data.curriculum.phase_compose import production_coverage
from olympiad_data.curriculum.stages import MAX_STAGE, SIBLING_STAGE_IDS
from olympiad_data.vocab.runtime_resolver import enumerate_runtime_stage_ids


ROOT = Path(__file__).parents[2]


def test_production_fragments_compose_without_duplicate_or_missing_generators():
    with initialize_config_dir(config_dir=str(ROOT / "configs"), version_base=None):
        config = compose(config_name="train/morph_seed_512_math_v2")
    fragments = OmegaConf.to_container(config.curriculum.schedule_fragments, resolve=True)
    schedule = compose_schedule_fragments(
        fragments,
        config_root=ROOT / "configs",
        stage1_id=config.curriculum.stage1.stage_id,
    )
    real = real_sample_stages(schedule)
    assert schedule[0]["stage_id"] == "bundle.stage1_joint_prior_v1"
    assert schedule[0]["sample_stages"] == list(real)
    assert len(real) == len(set(real))
    assert "10.13" in real
    assert "2.32" in real
    assert "3.15.3.3" in real
    assert "11.19" in real
    assert "63.1" in real
    assert "70.6" in real
    # 2026-07-31: runs/stage71_84_breadth_bundled.yaml closes the schedule.
    # 84 is the highest band with registered generators, so `70.6` is no longer
    # the tail -- if a later band is ever added, this anchor and the parent
    # range below both have to move.
    assert "71.1" in real
    assert "84.10" in real
    # Stages 24-27 (ATOMS/REFUTE/DESCENT/GEO) are now REAL, registered
    # proof-machinery content (adopted topology, 2026-07-19) and ARE sampled by
    # the stage17_24 proof bundle between stage 23 and stage 28 (the renumbered
    # IMO-Style Multi-Lemma Proof Assembly, formerly 24). Two GEO substages,
    # 27.11 (spiral similarity/homothety) and 27.12 (inversion/radical axis),
    # were dropped from SUBSTAGE_CONFIGS 2026-07-19 (skipped by design in
    # proof_machinery_b3b -- they need new relation ops, deferred per Wave-B3
    # scope), so neither the resolver nor the schedule references them.
    assert {"24.1", "25.1", "26.1", "27.1"} <= set(real)
    assert not any(stage in real for stage in ("27.11", "27.12"))
    # Stage 57 (Formal Proof Atom Bootcamp) is RETIRED from the sequence
    # (folded into the 24-27 band, TRACES.md §2.3); its donor generators still
    # register but no production fragment schedules them.
    assert not any(stage.split(".", 1)[0] == "57" for stage in real)
    # Upper bound tracks MAX_STAGE rather than a literal, so adding a band moves
    # it automatically instead of failing here for a reason unrelated to the
    # change. The equality below is still exact, so an UNSCHEDULED new band
    # still fails -- which is the property this assertion is really for.
    # Sibling stages are registered under old bands but this schedule does not
    # own them: the SmolLM2 phased configs schedule them after the old stages
    # (the maintainer, 2026-09-27). The production-wide check is the next test.
    expected = {
        str(stage)
        for parent in (*range(2, 57), *range(58, MAX_STAGE + 1))
        for stage in enumerate_runtime_stage_ids([parent])
        if str(stage) not in SIBLING_STAGE_IDS
    }
    assert set(real) == expected
    assert not set(real) & SIBLING_STAGE_IDS


def test_every_registered_stage_is_owned_once_across_production_configs():
    """Old schedule + the sibling fragments of the phased configs own every
    registered stage exactly once; held siblings and retired bands are the only
    exclusions. The failure names each stage scheduled nowhere or twice."""
    coverage = production_coverage(ROOT / "configs")
    assert coverage.ok, coverage.describe()
    retired_band_57 = {str(stage) for stage in enumerate_runtime_stage_ids([57])}
    assert retired_band_57 and "78.12" in HELD_SIBLINGS
    # Stage generators retired by the phased configs (maintainer 2026-10-05, R-6;
    # configs/runs/smollm2_retired_stages.yaml, tests/curriculum/test_retired_stages.py).
    retired_generators = {"2.95", "2.96", "2.97", "2.98", "2.981", "2.982"}
    assert set(coverage.excluded) == set(HELD_SIBLINGS) | retired_band_57 | retired_generators
