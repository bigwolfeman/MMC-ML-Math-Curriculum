"""The two pool rules of the maintainer's 2026-11-06 rulings (D-83), in admission's gate.

* Ruling 1, `instance_floor`: a lane with fewer than N distinct instances over seeds 1-400 is held out
  (`tool_records.instances`: the instance is the draw's canonical scratchpad and its answer).
* Ruling 5, `stage_untrained`: a stage no production schedule trains is held out
  (`phase_compose.production_trained_stages`, derived from the composer), and the composer refuses a pool
  that holds one.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from olympiad_data.curriculum.phase_compose import (
    PRODUCTION_CURRICULA,
    compose_phases,
    load_curriculum_doc,
    production_coverage,
    production_trained_stages,
    scheduled_stages,
)
from olympiad_data.curriculum.stages import _get_deprecated_stages
from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import instances as I

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = ROOT / "configs"
DEPRECATED_PARENTS = ("50.2", "50.3", "51.2", "51.3", "51.5")  # ruling 5 names these


# ---------------------------------------------------------------------------
# The instance
# ---------------------------------------------------------------------------

def _fmt(lines: list[str]) -> str:
    body = "\n".join(f"<|{i}|> {ln}" for i, ln in enumerate(lines))
    return f"Question?\n<|S|>\n{body}\n<|/S|>\n<|A|>\nX\n<|/A|>"


def test_canonical_names_renames_one_letter_words_by_first_appearance():
    assert I.canonical_names("H = πe², 2πr, given: abc x0 θ=3") == "‹0› = π‹1›², 2π‹2›, given: abc ‹3›0 ‹4›=3"
    assert I.canonical_names("b + a = c") == I.canonical_names("y + x = z")
    assert I.canonical_names("a + b = a") != I.canonical_names("a + b = b")


def test_instance_ignores_names_the_answer_does_not_carry():
    """5.9.3: `H = πe²` and `K = πl²` at 10 are one instance; another radius is another."""
    a = I.instance_key(_fmt(["$H = π × e²$", "$e = 10$", "$H = 100π$"]), "100π")
    b = I.instance_key(_fmt(["$K = π × l²$", "$l = 10$", "$K = 100π$"]), "100π")
    c = I.instance_key(_fmt(["$K = π × l²$", "$l = 9$", "$K = 81π$"]), "81π")
    assert a == b != c


def test_instance_keeps_the_answer_as_written():
    """5.8.1: the answer carries the names, so `G − i` and `ω − T` are two instances (a lane never counts fewer
    instances than distinct answers)."""
    a = I.instance_key(_fmt(["$r + i = G$", "$r = G − i$"]), "G − i")
    b = I.instance_key(_fmt(["$G + T = ω$", "$G = ω − T$"]), "ω − T")
    assert a != b


def test_instance_ignores_step_tokens_and_needs_a_scratchpad():
    text = _fmt(["$x = 2$", "$y = 3$"])
    assert I.instance_key(text, "5") == I.instance_key(text.replace("<|1|>", "<|7|>"), "5")
    with pytest.raises(ValueError, match="no <\\|S\\|>"):
        I.instance_key("Question?\n<|A|>\n5\n<|/A|>", "5")


def test_the_drawer_stamps_every_draw_with_its_instance():
    from olympiad_data.tool_records.draw import Drawer

    dr = Drawer(1.0)
    d = dr.draw("5.9.3", 6)
    assert d.instance and len(d.instance) == 16
    assert d.instance == dr.draw("5.9.3", 6).instance


# ---------------------------------------------------------------------------
# The floor
# ---------------------------------------------------------------------------

STAGE = "5.9.2"
LANE = "formula_physics_power_exact_boundary"  # 9 distinct instances over seeds 1-400 at 7ffa52a (W-D83 D1)


def _admit(tmp: Path, name: str, *extra: str, seeds: str = "1-20", stage: str = STAGE) -> tuple[dict, list, list]:
    out = tmp / name
    band = stage.split(".")[0]
    assert A.main(["admit", "--bands", f"{band}-{band}", "--stages", stage, "--seeds", seeds, "--tools", "python",
                   "--out", str(out), *extra]) == 0
    manifest = json.loads((out / "manifest.json").read_text())
    rows = [json.loads(ln) for f in (out / "admitted").glob("*.jsonl") for ln in f.read_text().splitlines()]
    rejects = [json.loads(ln) for ln in (out / "rejects.jsonl").read_text().splitlines()]
    return manifest, rows, rejects


@pytest.fixture(scope="module")
def floor_runs(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("floor")
    off = _admit(tmp, "off", "--instance-floor", "0")
    n = off[0]["pool_rules"]["instances_per_lane"][f"{STAGE}/{LANE}"]
    return tmp, n, off, _admit(tmp, "at", "--instance-floor", str(n)), _admit(tmp, "above", "--instance-floor", str(n + 1))


def test_the_floor_counts_seeds_1_to_400_whatever_the_run_seeds(floor_runs):
    tmp, n, off, at, _ = floor_runs
    assert n == 9
    longer = _admit(tmp, "longer", "--instance-floor", "0", seeds="1-60")
    assert longer[0]["pool_rules"]["instances_per_lane"] == off[0]["pool_rules"]["instances_per_lane"]
    assert off[0]["pool_rules"]["floor_seeds"] == "1-400"


def test_a_lane_at_the_floor_is_admitted_and_one_below_is_held_out(floor_runs):
    _, n, off, at, above = floor_runs
    lane_rows = lambda run: [r for r in run[1] if r["lane"] == LANE]  # noqa: E731
    assert lane_rows(off) and len(lane_rows(at)) == len(lane_rows(off))  # floor n: the lane holds n instances
    assert not lane_rows(above)  # floor n+1: the lane holds n+1-1 instances
    held = [r for r in above[2] if r["lane"] == LANE]
    assert held and {r["code"] for r in held} == {"instance_floor"}
    assert len(held) == len(lane_rows(off))  # exactly the rows the lane had admitted, nothing else
    assert above[0]["pool_rules"]["held_lanes"][f"{STAGE}/{LANE}"] == n
    # every other lane follows its own count: a lane at or above the floor is untouched (same admitted keys, same
    # rejects), a lane below it loses exactly its admitted rows to `instance_floor`
    counts = off[0]["pool_rules"]["instances_per_lane"]
    for run, floor in ((at, n), (above, n + 1)):
        for lane in {r["lane"] for r in off[1]} - {LANE}:
            before = sorted(r["seed"] for r in off[1] if r["lane"] == lane)
            after = sorted(r["seed"] for r in run[1] if r["lane"] == lane)
            moved = sorted(r["seed"] for r in run[2] if r["lane"] == lane and r["code"] == "instance_floor")
            if counts[f"{STAGE}/{lane}"] >= floor:
                assert after == before and not moved, (lane, floor)
            else:
                assert after == [] and moved == before, (lane, floor)
        rej = lambda r_: sorted((r["lane"], r["seed"], r["code"]) for r in r_[2] if r["code"] != "instance_floor")  # noqa: E731
        assert rej(run) == rej(off)


def test_a_predicate_code_wins_over_the_floor(floor_runs):
    """The floor only holds out draws the lane lets through: an `exclude:`/`degenerate:` draw keeps its code."""
    _, _, off, _, above = floor_runs
    pred = lambda run: sorted((r["lane"], r["seed"], r["code"]) for r in run[2]  # noqa: E731
                              if r["code"] in ("template_excluded", "degenerate_instance"))
    assert pred(above) == pred(off)


def test_the_floor_counts_only_the_draws_the_lane_lets_through(tmp_path):
    """6.22.3 `large_formula_eval`: its `degenerate:` cap drops 393 of 400 draws (all distinct), 7 stay. The floor
    counts the 7, not the 400: a predicate-dropped draw never reaches the pool, so it cannot widen the lane."""
    manifest, _, _ = _admit(tmp_path, "cap", "--instance-floor", "8", stage="6.22.3", seeds="1-5")
    assert manifest["pool_rules"]["instances_per_lane"]["6.22.3/large_formula_eval"] == 7
    assert manifest["pool_rules"]["held_lanes"].get("6.22.3/large_formula_eval", 7) == 7


def test_the_default_floor_is_the_documented_one():
    """N is stated where the rule lives (instances.py) and in pool-T609.md; the CLI default is that constant."""
    doc = (ROOT / "docs/specs/03-tool-program-compiler/pool-T609.md").read_text()
    assert f"`INSTANCE_FLOOR = {I.INSTANCE_FLOOR}`" in doc
    assert I.INSTANCE_FLOOR >= 2 and I.FLOOR_SEEDS == (1, 400)


@pytest.mark.parametrize("stage, lane, count", [
    ("5.9.2", "formula_physics_velocity_zero_initial", 6),  # N - 1: held out
    ("8.1", "square_residue_set", 7),  # N: admitted
    ("5.9.2", LANE, 9),  # above N: admitted
])
def test_the_default_floor_on_real_lanes(tmp_path, stage, lane, count):
    """The default N (7) on lanes measured at 7ffa52a (W-D83 D1): a lane at N - 1 is held out, at N admitted."""
    manifest, rows, rejects = _admit(tmp_path, "default", stage=stage)
    rules = manifest["pool_rules"]
    assert rules["instance_floor"] == I.INSTANCE_FLOOR == 7
    assert rules["instances_per_lane"][f"{stage}/{lane}"] == count
    held = count < I.INSTANCE_FLOOR
    assert bool([r for r in rows if r["lane"] == lane]) is not held
    assert bool([r for r in rejects if r["lane"] == lane and r["code"] == "instance_floor"]) is held
    assert (f"{stage}/{lane}" in rules["held_lanes"]) is held


# ---------------------------------------------------------------------------
# Stages no schedule trains
# ---------------------------------------------------------------------------

def test_trained_stages_come_from_the_composer_and_hold_no_deprecated_parent():
    trained = production_trained_stages(CONFIGS)
    union = set()
    for rel in PRODUCTION_CURRICULA:
        union |= set(scheduled_stages(load_curriculum_doc(CONFIGS, rel), CONFIGS))
    assert trained == union
    # the coverage audit derives the owned stages by its own path: the two must agree
    coverage = production_coverage(CONFIGS)
    assert coverage.ok, coverage.describe()
    assert trained == set(coverage.owners)
    assert not trained & set(DEPRECATED_PARENTS)
    assert not trained & {str(s) for s in _get_deprecated_stages()}
    for parent in DEPRECATED_PARENTS:  # their sub-substages are what the schedules train
        assert any(s.startswith(parent + ".") for s in trained), parent
    # "and any other": 2.10 has no stage config, so `_get_deprecated_stages` misses it, but the composer trains
    # 2.10.1-2.10.3 in its place; 55.5 (lane blocks from W-RC53) is a parent whose fragment lists only 55.5.1-4
    assert "2.10" not in {str(s) for s in _get_deprecated_stages()}
    assert "2.10" not in trained and {"2.10.1", "2.10.2", "2.10.3"} <= trained
    assert "55.5" not in trained and {"55.5.1", "55.5.2", "55.5.3", "55.5.4"} <= trained


def test_an_exemplar_a_pool_rule_holds_out_is_held_not_rejected():
    from types import SimpleNamespace

    exs = [SimpleNamespace(source="sampler", stage="50.2", lane="a", seed=3, raw="R", tool="lean"),
           SimpleNamespace(source="sampler", stage="10.12", lane="b", seed=4, raw="R", tool="lean"),
           SimpleNamespace(source="sampler", stage="10.12", lane="c", seed=5, raw="R", tool="lean")]
    ctx = SimpleNamespace(fam=SimpleNamespace(exemplars=exs),
                          lanes={("50.2", "a"): {"lean": object()}, ("10.12", "b"): {"lean": object()},
                                 ("10.12", "c"): {"lean": object()}})
    outs = [A.Outcome("50.2", 3, "a", "stage_untrained"), A.Outcome("10.12", 4, "b", "instance_floor"),
            A.Outcome("10.12", 5, "c", "template_excluded")]
    rep = A.exemplar_report(ctx, A.outcome_index(outs), (1, 10))
    assert [(h["stage"], h["code"]) for h in rep["held"]] == [("50.2", "stage_untrained"), ("10.12", "instance_floor")]
    assert [r["code"] for r in rep["rejected"]] == ["template_excluded"]


def test_admission_holds_out_every_draw_of_a_stage_no_schedule_trains(tmp_path):
    manifest, rows, rejects = _admit(tmp_path, "untrained", stage="50.2", seeds="1-5")
    assert rows == []
    assert rejects and {r["code"] for r in rejects} == {"stage_untrained"}
    assert manifest["pool_rules"]["untrained_stages"] == ["50.2"]
    assert manifest["admitted"] == 0 and manifest["by_code"] == {"stage_untrained": len(rejects)}


def test_a_trained_stage_is_not_held_out(floor_runs):
    _, _, off, _, _ = floor_runs
    assert off[0]["pool_rules"]["untrained_stages"] == []
    assert "stage_untrained" not in off[0]["by_code"]


def _write_pool(root: Path, seeds_by_stage: dict) -> Path:
    (root / "admitted").mkdir(parents=True)
    (root / "manifest.json").write_text(json.dumps({"fixture": True}))
    for stage, seeds in seeds_by_stage.items():
        (root / "admitted" / f"{stage}.jsonl").write_text("".join(json.dumps({"stage": stage, "seed": s, "split_key": format(s, "x")}) + "\n" for s in seeds))
    return root


@pytest.mark.parametrize("name", ("smollm2_staged_ideal", "smollm2_staged_practical"))
def test_the_composer_refuses_a_pool_that_holds_an_untrained_stage(tmp_path, name):
    doc = yaml.safe_load((CONFIGS / "curriculum" / f"{name}.yaml").read_text())
    good = {"5.9.2": list(range(1, 21))}
    doc["tool_pool"]["dir"] = str(_write_pool(tmp_path / "good", good))
    compose_phases(doc, config_root=CONFIGS)  # a pool of trained stages composes
    doc["tool_pool"]["dir"] = str(_write_pool(tmp_path / "bad", {**good, "50.2": list(range(1, 21))}))
    with pytest.raises(ValueError, match=r"tool pool holds rows of stage\(s\) \['50.2'\] that this schedule does not train"):
        compose_phases(doc, config_root=CONFIGS)
