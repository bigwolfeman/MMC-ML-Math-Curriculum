"""Dual tool lanes (STYLE.md v2.4 §6.1, K2): in substages of bands 15, 16, 20
and 23 a lane may have a Python block beside its Lean block; the draw key
picks the tool.

Contract under test:
* the pick is sha256("stage|lane|seed") % 2 over [lean, python]: a pure
  function of the draw key; a lane with one block is never picked for;
* a second block (or coverage row) of a lane is allowed only in the dual bands,
  and never twice for one tool;
* admission sends each draw of a dual lane to the picked tool's block, rejects
  a picked tool the run does not admit (`tool_not_in_run`), and every row and
  reject carries its tool;
* the linter fails a sampler record whose tool the key does not pick (L83) and
  a template group whose record lanes have different tool sets (L53).
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/trace_design"))

import lint_records as lint  # noqa: E402

LEAN_BLOCK = """```lane
stage: {stage}
lane: phi_tau_sigma
tool: lean
kind: value
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
bind: #1=s1
signature: theorem t : Nat.totient #1 = ?1 ∧ (Nat.divisors #1).card = ?2 ∧ ∑ d ∈ Nat.divisors #1, d = ?3 := by
proof: (value) => decide +kernel
---
  intro v1 v2 v3 h
  exact ⟨h.1.symm.trans t.1, h.2.1.symm.trans t.2.1, h.2.2.symm.trans t.2.2⟩
```
"""

PY_BLOCK = """```lane
stage: {stage}
lane: phi_tau_sigma
tool: python
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
bind: #1=s1
---
import sympy
print((sympy.totient(#1), sympy.divisor_count(#1), sympy.divisor_sigma(#1)))
```
"""

COVERAGE = """```coverage
stages: {stage}
stage | lane | tool | status | note
{stage} | phi_tau_sigma | lean | record |
{stage} | phi_tau_sigma | python | record |
```
"""


def family_file(tmp_path: Path, stage: str = "16.12", blocks: str = "lean python", coverage: bool = True) -> Path:
    parts = [f"# {stage} dual lane (test fixture)\n"]
    if coverage:
        parts.append(COVERAGE.format(stage=stage))
    if "lean" in blocks:
        parts.append(LEAN_BLOCK.format(stage=stage))
    if "python" in blocks:
        parts.append(PY_BLOCK.format(stage=stage))
    p = tmp_path / f"fam-{stage}.md"
    p.write_text("\n".join(parts))
    return p


def picked(stage: str, lane: str, seed: int) -> str:
    return ["lean", "python"][int(hashlib.sha256(f"{stage}|{lane}|{seed}".encode()).hexdigest(), 16) % 2]


def test_dual_bands_allow_both_tools_and_no_other_band_changes():
    for st in ("15.1", "16.12", "20.3", "23.4"):
        assert F.band_tools(st) == {"lean", "python"} == lint.band_tool_rule(st)
    assert F.band_tools("17.1") == {"lean"} == lint.band_tool_rule("17.1")
    for st in ("17.3", "25.16", "26.15"):  # dual stages in Lean-only bands (maintainer ruling 6, W-API2)
        assert F.band_tools(st) == {"lean", "python"} == lint.band_tool_rule(st)
    assert F.band_tools("8.1") == {"python"} == lint.band_tool_rule("8.1")
    assert F.band_tools("32.1") == {"lean", "python"}


def test_the_draw_key_picks_the_tool_by_the_sha256_rule():
    tools = []
    for seed in list(range(1, 33)) + list(range(32, 0, -1)):
        k = LS.DrawKey("16.12", "phi_tau_sigma", seed, dual=True)
        assert k.tool() == picked("16.12", "phi_tau_sigma", seed)
        tools.append(k.tool())
    assert set(tools) == {"lean", "python"}


def test_in_a_dual_lane_the_variant_pick_is_independent_of_the_tool_pick():
    """DEVIATION from K1's `hash % k` inside dual lanes: with an even k the
    variant would be tied to the tool (Python draws have odd hashes). The
    dual rule (hash // 2) % k reaches every variant among Python draws."""
    py = [s for s in range(1, 200) if picked("16.12", "phi_tau_sigma", s) == "python"]
    naive = {LS.draw_hash("16.12", "phi_tau_sigma", s) % 2 for s in py}
    assert naive == {1}  # the flaw the dual rule avoids
    assert {LS.DrawKey("16.12", "phi_tau_sigma", s, dual=True).variant(2) for s in py} == {0, 1}
    assert all(LS.DrawKey("16.12", "phi_tau_sigma", s).variant(3) == LS.draw_hash("16.12", "phi_tau_sigma", s) % 3
               for s in range(1, 50))  # a lane that is not dual keeps K1's rule exactly


def test_family_loads_a_dual_lane_and_refuses_a_second_block_outside_the_dual_bands(tmp_path):
    fam = F.load_family([family_file(tmp_path)])
    assert set(fam.blocks[("16.12", "phi_tau_sigma")]) == {"lean", "python"}
    assert fam.is_dual("16.12", "phi_tau_sigma")
    assert ("16.12", "phi_tau_sigma") not in fam.lanes  # the single-block view never picks one of two
    assert set(fam.coverage_rows[("16.12", "phi_tau_sigma")]) == {"lean", "python"}
    with pytest.raises(F.FamilyError, match="only in bands"):
        F.load_family([family_file(tmp_path, stage="17.12")])
    sub = tmp_path / "one"
    sub.mkdir()
    one = F.load_family([family_file(sub, blocks="python")])
    assert not one.is_dual("16.12", "phi_tau_sigma") and one.lanes[("16.12", "phi_tau_sigma")].get("tool") == "python"


def _ctx(tmp_path: Path, tools: set) -> A.Context:
    fam = F.load_family([family_file(tmp_path)])
    return A.Context(fam, None, {}, frozenset(tools))


def test_gate_routes_each_draw_to_the_picked_tool(tmp_path):
    for tools in ({"python", "lean"}, {"python"}):
        ctx = _ctx(tmp_path, tools)
        for seed in range(1, 21):
            d = SimpleNamespace(stage="16.12", lane="phi_tau_sigma", seed=seed, question="Compute phi, tau, and sigma for n=25.", answer="")
            block, code = A.gate(ctx, d)
            want = picked("16.12", "phi_tau_sigma", seed)
            assert block.get("tool") == want
            assert code == (None if want in tools else "tool_not_in_run")


def test_admission_admits_the_python_half_of_a_dual_lane(tmp_path):
    fam = family_file(tmp_path)
    out = tmp_path / "adm"
    assert A.main(["admit", "--bands", "16-16", "--stages", "16.12", "--seeds", "1-40", "--tools", "python",
                   "--family", str(fam), "--out", str(out)]) == 0
    rows = [json.loads(ln) for ln in (out / "admitted" / "16.12.jsonl").read_text().splitlines()]
    rejects = [json.loads(ln) for ln in (out / "rejects.jsonl").read_text().splitlines()]
    mine = [r for r in rejects if r["lane"] == "phi_tau_sigma"]
    assert rows and all(r["tool"] == "python" and r["dual"] is True and r["lane"] == "phi_tau_sigma" for r in rows)
    assert all(picked("16.12", "phi_tau_sigma", r["seed"]) == "python" for r in rows)
    # W-ADM: a Python draw that repeats an admitted (question, program) pair leaves as `duplicate_row`
    assert all(r["tool"] == "python" for r in mine if r["code"] == "duplicate_row")
    lean_half = [r for r in mine if r["code"] != "duplicate_row"]
    assert lean_half and all(r["code"] == "tool_not_in_run" and r["tool"] == "lean" for r in lean_half)
    assert all(picked("16.12", "phi_tau_sigma", r["seed"]) == r["tool"] for r in mine)
    assert rows[0]["body"].startswith("import sympy\nprint((sympy.totient(")
    m = json.loads((out / "manifest.json").read_text())
    dups = len(mine) - len(lean_half)
    assert m["per_lane"]["16.12/phi_tau_sigma/python"] == {"admitted": len(rows), **({"duplicate_row": dups} if dups else {})}
    assert m["per_lane"]["16.12/phi_tau_sigma/lean"] == {"tool_not_in_run": len(lean_half)}


def _lint_record(tool: str, seed: int, body: str, lane) -> lint.Record:
    rec = lint.Record(Path("t.md"), 1, {"stage": "16.12", "lane": "phi_tau_sigma", "seed": str(seed), "source": "sampler",
                                        "tool": tool}, "")
    rec.body, rec.guess, rec.qtext, rec.lane = body, "phi=20, tau=3, sigma=31", "Compute phi, tau, and sigma for n=25.", lane
    return rec


def test_l83_fails_a_dual_lane_record_of_the_tool_the_key_does_not_pick(tmp_path):
    lanes = lint.index_lanes([LS.parse_lane(tmp_path, 1, t.split("\n", 1)[1].rsplit("```", 1)[0].rstrip("\n"))
                              for t in (LEAN_BLOCK.format(stage="16.12"), PY_BLOCK.format(stage="16.12"))], lint.Report())
    assert lint.is_dual(lanes, "16.12", "phi_tau_sigma")
    py_lane = lanes[("16.12", "phi_tau_sigma", "python")]
    body = "import sympy\nprint((sympy.totient(25), sympy.divisor_count(25), sympy.divisor_sigma(25)))"
    py_seed = next(s for s in range(1, 50) if picked("16.12", "phi_tau_sigma", s) == "python")
    lean_seed = next(s for s in range(1, 50) if picked("16.12", "phi_tau_sigma", s) == "lean")
    rep = lint.Report()
    lint.lint_record_fill(_lint_record("python", py_seed, body, py_lane), rep, dual=True)
    assert not rep.items, rep.items
    rep = lint.Report()
    lint.lint_record_fill(_lint_record("python", lean_seed, body, py_lane), rep, dual=True)
    assert [r for _, r, _ in rep.items] == ["L83"] and "picks lean" in rep.items[0][2]


def test_index_lanes_allows_two_tools_only_in_the_dual_bands(tmp_path):
    def blocks(stage):
        return [LS.parse_lane(tmp_path, 1, t.format(stage=stage).split("\n", 1)[1].rsplit("```", 1)[0].rstrip("\n"))
                for t in (LEAN_BLOCK, PY_BLOCK)]
    rep = lint.Report()
    lint.index_lanes(blocks("23.4"), rep)
    assert not [m for _, r, m in rep.items if "second lane block" in m]
    rep = lint.Report()
    lint.index_lanes(blocks("17.1"), rep)
    assert [m for _, r, m in rep.items if r == "L67" and "second lane block" in m]


def test_l53_a_template_group_has_one_tool_set():
    draws = [{"lane": "a", "template": "Find # of #.", "question": "q", "answer": "1", "seed": 1},
             {"lane": "b", "template": "Find # of #.", "question": "q", "answer": "2", "seed": 2},
             {"lane": "c", "template": "Other #.", "question": "q", "answer": "3", "seed": 3}]
    bad = lint.tool_set_findings(draws, {"a": {"lean", "python"}, "b": {"lean"}, "c": {"lean"}})
    assert len(bad) == 1 and bad[0][0] == ["a", "b"]
    assert lint.tool_set_findings(draws, {"a": {"lean", "python"}, "b": {"lean", "python"}, "c": {"lean"}}) == []
