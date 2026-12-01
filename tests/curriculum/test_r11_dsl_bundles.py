"""R-11 (maintainer 2026-09-30): Phase A of the SmolLM2 ideal schedule trains each
digit-ladder family as one stage a few orders of magnitude wide.

The bundles are ``configs/runs/smollm2_r11_dsl_bundles.yaml``; the composer is
``phase_compose.load_dsl_bundles`` / ``bundle_old_stages``. The contract: every
old stage trains exactly once in Phase A, a bundle sits at its first member's
place, and nothing outside Phase A moves. Spec:
docs/specs/03-tool-program-compiler/stage-collapse-R11.md.
"""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from olympiad_data.curriculum.phase_compose import (
    bundle_old_stages,
    compose_phases,
    load_dsl_bundles,
    load_old_schedule,
    old_schedule_stages,
)
from olympiad_data.curriculum.schedule_compose import real_sample_stages

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = ROOT / "configs"
OLD = "curriculum/stage1_joint_then_full.yaml"
FRAGMENT = "runs/smollm2_r11_dsl_bundles.yaml"


def _old_members() -> list[str]:
    """The old-schedule stages the SmolLM2 schedules train: the old schedule minus the retired stages (band 85,
    configs/runs/smollm2_retired_stages.yaml)."""
    from olympiad_data.curriculum.phase_compose import load_retired_stages

    retired = load_retired_stages("runs/smollm2_retired_stages.yaml", CONFIGS)
    return [m for m in real_sample_stages(old_schedule_stages(load_old_schedule(CONFIGS, OLD), CONFIGS))
            if m not in retired]


def _trained() -> list[str]:
    """The old stages Phase A trains: every old stage but the held-out ones (none ledger, maintainer 2026-11-06)."""
    held = set(yaml.safe_load((CONFIGS / "runs/smollm2_dsl_holdout.yaml").read_text())["stages"])
    return [m for m in _old_members() if m not in held]


def _doc(name: str) -> dict:
    return yaml.safe_load((CONFIGS / "curriculum" / f"{name}.yaml").read_text(encoding="utf-8"))


def _fragment() -> list[dict]:
    return yaml.safe_load((CONFIGS / FRAGMENT).read_text(encoding="utf-8"))["stages"]


def _expected_phase_a(old: list[str], bundles: list[dict]) -> list[tuple[str, tuple[str, ...]]]:
    """Phase A written out independently of the composer: walk the old schedule,
    put each bundle where its first member stood, drop its other members. A
    bundle keeps only members in `old`; one left with a single member is gone."""
    kept = set(old)
    bundles = [{**b, "sample_stages": [m for m in b["sample_stages"] if m in kept]} for b in bundles]
    bundles = [b for b in bundles if len(b["sample_stages"]) >= 2]
    owner = {m: b for b in bundles for m in b["sample_stages"]}
    out, done = [], set()
    for stage in old:
        if stage not in owner:
            out.append((stage, (stage,)))
        elif owner[stage]["stage_id"] not in done:
            done.add(owner[stage]["stage_id"])
            out.append((owner[stage]["stage_id"], tuple(owner[stage]["sample_stages"])))
    return out


@pytest.fixture(scope="module")
def composed(tmp_path_factory):
    """The ideal curriculum with a fixture pool (Phase B needs one; its rows do not matter here)."""
    import json

    old = _old_members()
    pool = tmp_path_factory.mktemp("pool")
    (pool / "admitted").mkdir()
    (pool / "manifest.json").write_text(json.dumps({"fixture": True}))
    for stage in old[:2]:
        (pool / "admitted" / f"{stage}.jsonl").write_text(
            "\n".join(json.dumps({"stage": stage, "seed": s, "split_key": format(s, "x")}) for s in range(1, 21)) + "\n"
        )
    doc = _doc("smollm2_staged_ideal")
    doc["tool_pool"]["dir"] = str(pool)
    return doc, compose_phases(doc, config_root=CONFIGS).stages


def test_phase_a_trains_every_old_stage_exactly_once(composed):
    """Every old stage that is not held out (test_dsl_holdout.py)."""
    _, stages = composed
    old = _trained()
    real = [m for s in stages if s["phase"] == "A" for m in s.get("sample_stages", [s["stage_id"]])]
    dropped = sorted(set(old) - set(real))
    twice = sorted({m for m in real if real.count(m) > 1})
    assert not dropped, f"old stages missing from Phase A: {dropped}"
    assert not twice, f"old stages trained twice in Phase A: {twice}"
    assert len(real) == len(old)


def test_phase_a_is_the_old_schedule_with_each_bundle_at_its_first_member(composed):
    _, stages = composed
    phase_a = [(s["stage_id"], tuple(s.get("sample_stages", [s["stage_id"]]))) for s in stages if s["phase"] == "A"]
    assert phase_a == _expected_phase_a(_trained(), _fragment())
    bundles = [s for s in stages if s["phase"] == "A" and s["stage_id"].startswith("bundle.r11.")]
    assert len(_fragment()) == 33
    trained = set(_trained())
    kept = [[m for m in b["sample_stages"] if m in trained] for b in _fragment()]
    kept = [k for k in kept if len(k) >= 2]  # a bundle left with one member by the holdout is dropped
    assert len(bundles) == len(kept)
    for stage in bundles:
        assert stage["eval_stages"] == stage["sample_stages"]
        assert stage["completion"]["mode"] == "loss"
    # 1,075 old stages, 50 absorbed into 33 bundles, minus the held-out stages.
    assert len(phase_a) == len(_trained()) - sum(len(k) - 1 for k in kept)


def test_only_phase_a_changes(composed):
    """Phase B and C compose exactly as without the bundles (their replay pool and
    recovery list are the old members in the old order)."""
    doc, stages = composed
    plain = dict(doc)
    plain["phases"] = [dict(p) for p in doc["phases"]]
    plain["phases"][0].pop("bundles")
    without = compose_phases(plain, config_root=CONFIGS).stages
    assert [s for s in stages if s["phase"] != "A"] == [s for s in without if s["phase"] != "A"]
    assert [s["stage_id"] for s in without if s["phase"] == "A"] == _trained()


def test_practical_and_d512_schedules_do_not_read_the_bundles():
    assert all("bundles" not in phase for phase in _doc("smollm2_staged_practical")["phases"])
    for path in (CONFIGS / "curriculum").glob("stage1_joint_then_full*.yaml"):
        assert FRAGMENT not in path.read_text(encoding="utf-8"), path


def _write(tmp_path: Path, stages: list[dict]) -> str:
    (tmp_path / "runs").mkdir(exist_ok=True)
    (tmp_path / "runs" / "b.yaml").write_text(yaml.safe_dump({"stages": stages}))
    return "runs/b.yaml"


@pytest.mark.parametrize(
    ("stages", "match"),
    [
        ([{"stage_id": "bundle.r11.x", "sample_stages": ["2.1", "2.6"]},
          {"stage_id": "bundle.r11.y", "sample_stages": ["2.6", "2.8"]}], "2.6 is in both"),
        ([{"stage_id": "bundle.r11.x", "sample_stages": ["2.1", "2.1"]}], "2.1 is in both"),
        ([{"stage_id": "bundle.r11.x", "sample_stages": ["2.1", "8.8"]}], "8.8, which is not a stage of the old schedule"),
        ([{"stage_id": "bundle.r11.x", "sample_stages": ["2.1"]}], "two or more members"),
        ([{"stage_id": "2.1", "sample_stages": ["2.1", "2.6"]}], "must start with 'bundle.'"),
        ([{"stage_id": "bundle.r11.x", "sample_stages": ["2.1", "2.6"]},
          {"stage_id": "bundle.r11.x", "sample_stages": ["2.8", "2.9"]}], "bundle id bundle.r11.x twice"),
    ],
)
def test_bundle_fragment_rejects_a_member_twice_a_foreign_member_and_a_lone_member(tmp_path, stages, match):
    path = _write(tmp_path, stages)
    with pytest.raises(ValueError, match=match):
        load_dsl_bundles(path, tmp_path, _old_members())


def test_bundling_raises_when_a_member_would_be_dropped():
    """A member the old stage list never reaches (here: an old stage removed from
    the list) leaves its bundle short; the composer refuses rather than training less."""
    old = load_old_schedule(CONFIGS, OLD)
    stages = old_schedule_stages(old, CONFIGS)
    bundles = load_dsl_bundles(FRAGMENT, CONFIGS, _old_members())
    short = [s for s in stages if s["stage_id"] != "2.8"]
    with pytest.raises(ValueError, match="2.8"):
        bundle_old_stages(short, bundles, completion={"mode": "loss", "loss_threshold": 0.001}, phase="A")
