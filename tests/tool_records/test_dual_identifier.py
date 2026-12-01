"""The tool identifier of a dual-lane question (Spec 03 T-012, maintainer 2026-10-05:
"the question needs an identifier"; STYLE §2.1).

A dual lane (a Lean and a Python block; the draw key picks one tool per draw)
draws a question that may repeat at another seed with the other tool. With the
bare question (R-10) one question then had two records whose next token
differed at `<function=...>`, and the collision gate rejected both. The ruling:
the question of a dual-lane record ends with one fixed line naming its tool;
every other question stays bare.

Contract under test:
* `record_format.tool_question` adds `\\nUse Python.` / `\\nUse Lean.` to a
  dual-lane question and nothing to any other; `bare_question` inverts it and
  refuses a dual-lane question without its own tool's line;
* the line holds nothing the question readers take in (no number, letter span,
  structure or formula);
* admission writes the identifier into the question of every dual-lane row and
  of no single-tool row, and the stored record starts with that question;
* the collision gate keeps one bare question in two tools apart only through
  the identifier;
* lint L12 fails a dual-lane record without the line and a single-tool record
  with it.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

from olympiad_data.core import record_format as RF
from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import lane_spec as LS

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/trace_design"))

import lint_records as lint  # noqa: E402

STAGE, LANE = "16.12", "phi_tau_sigma"

LEAN_BLOCK = """```lane
stage: 16.12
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
stage: 16.12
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


def family_file(tmp_path: Path, tools: tuple) -> Path:
    rows = "\n".join(f"16.12 | phi_tau_sigma | {t} | record |" for t in tools)
    parts = ["# 16.12 identifier fixture\n", f"```coverage\nstages: 16.12\nstage | lane | tool | status | note\n{rows}\n```\n"]
    parts += [{"lean": LEAN_BLOCK, "python": PY_BLOCK}[t] for t in tools]
    p = tmp_path / f"fam-{'-'.join(tools)}.md"
    p.write_text("\n".join(parts))
    return p


def picked(seed: int) -> str:
    return ["lean", "python"][int(hashlib.sha256(f"{STAGE}|{LANE}|{seed}".encode()).hexdigest(), 16) % 2]


# ---------------------------------------------------------------- the identifier itself

def test_one_fixed_line_per_tool_and_only_on_a_dual_lane():
    assert RF.TOOL_IDENTIFIER == {"python": "Use Python.", "lean": "Use Lean."}
    q = "How many subsets of $\\{1, …, 6\\}$ contain $3$?"
    assert RF.tool_question(q, "python", True) == q + "\nUse Python."
    assert RF.tool_question(q, "lean", True) == q + "\nUse Lean."
    assert RF.tool_question(q, "python", False) == q == RF.tool_question(q, "lean", False)
    for tool in RF.TOOLS:
        for dual in (True, False):
            assert RF.bare_question(RF.tool_question(q, tool, dual), tool, dual) == q
    with pytest.raises(ValueError, match="not one of"):
        RF.tool_question(q, "sympy", False)


def test_bare_question_refuses_a_dual_question_without_its_own_line():
    q = "Find $x$."
    with pytest.raises(ValueError, match="does not end with"):
        RF.bare_question(q, "python", True)
    with pytest.raises(ValueError, match="does not end with"):
        RF.bare_question(q + "\nUse Lean.", "python", True)  # the other tool's line
    assert RF.bare_question(q + "\nUse Lean.", "python", False) == q + "\nUse Lean."  # single tool: nothing to strip


@pytest.mark.parametrize("q", ["Compute phi, tau, and sigma for $n=25$.", "Let $S=\\{1,2,3\\}$, $p=7$: find $|S|$.",
                               "For $\\phi=(a ∧ b)$ count the models."])
def test_the_line_adds_nothing_a_question_reader_takes_in(q):
    for tool in RF.TOOLS:
        line = RF.TOOL_IDENTIFIER[tool]
        assert not any(c.isdigit() or c in "$=:[](){}∈" for c in line)
        dq = RF.tool_question(q, tool, True)
        assert [x.text for x in LS.question_numbers(dq)] == [x.text for x in LS.question_numbers(q)]
        assert LS.question_letters(dq) == LS.question_letters(q)
        assert LS.question_structures(dq) == LS.question_structures(q)
        assert LS.question_formulas(dq) == LS.question_formulas(q)


# ---------------------------------------------------------------- admission

def _admit(tmp_path: Path, tools: tuple, run_tools: str) -> tuple:
    out = tmp_path / ("adm-" + "-".join(tools))
    assert A.main(["admit", "--bands", "16-16", "--stages", STAGE, "--seeds", "1-30", "--tools", run_tools,
                   "--family", str(family_file(tmp_path, tools)), "--out", str(out)]) == 0
    rows = [json.loads(ln) for ln in (out / "admitted" / f"{STAGE}.jsonl").read_text().splitlines()]
    return [r for r in rows if r["lane"] == LANE], json.loads((out / "manifest.json").read_text())


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def test_admission_names_the_tool_in_every_dual_lane_question(tmp_path, drawer):
    rows, _ = _admit(tmp_path, ("lean", "python"), "python")
    assert rows and all(r["dual"] is True and r["tool"] == "python" for r in rows)
    for r in rows:
        bare = drawer.draw_lane(STAGE, LANE, r["seed"]).question
        assert r["question"] == bare + "\nUse Python."
        assert r["record"].startswith(r["question"] + "\n<|tool|>python\n")
        assert picked(r["seed"]) == "python"


def test_admission_keeps_a_single_tool_question_bare(tmp_path, drawer):
    rows, _ = _admit(tmp_path, ("python",), "python")
    assert rows and all("dual" not in r for r in rows)
    assert any(picked(r["seed"]) == "lean" for r in rows)  # every draw of the lane, not only the key's Python half
    for r in rows:
        assert r["question"] == drawer.draw_lane(STAGE, LANE, r["seed"]).question
        assert not r["question"].endswith(tuple(RF.TOOL_IDENTIFIER.values()))


# ---------------------------------------------------------------- the collision gate

def _row(question: str, tool: str) -> A.Outcome:
    row = {"stage": STAGE, "question": question, "tool": tool, "record": f"{question}|{tool}"}
    if tool == "python":
        row["response"] = "(20, 3, 31)"
    return A.Outcome(STAGE, 1, LANE, None, "", row)


def test_one_question_in_two_tools_collides_bare_and_not_with_the_identifier():
    q = "Compute phi, tau, and sigma for $n=25$."
    bare = [_row(q, "python"), _row(q, "lean")]
    assert A.collision_gate(bare) == 2  # R-10 alone: one question, two next tokens at `<function=`
    named = [_row(RF.tool_question(q, "python", True), "python"), _row(RF.tool_question(q, "lean", True), "lean")]
    assert A.collision_gate(named) == 0 and all(o.code is None for o in named)


# ---------------------------------------------------------------- lint L12

class _StubSampler:
    def __init__(self, question: str) -> None:
        self.question = question

    def draw(self, stage, seed, lane=None):
        return {"lane": LANE, "question": self.question, "answer": "phi=20, tau=3, sigma=31"}

    def count(self, text: str) -> int:
        return 7


def _l12(question: str, tool: str, dual: bool, draw_q: str = "Compute phi, tau, and sigma for $n=25$.") -> list:
    body = "import sympy\nprint((sympy.totient(25), sympy.divisor_count(25), sympy.divisor_sigma(25)))" if tool == "python" else "theorem t : True := by\n  trivial"
    raw = f"{question}\n<|tool|>{tool}\n{body}\n<|/tool|>\n<|A|>phi=20, tau=3, sigma=31<|/A|>{lint.EOS}"
    header = {"stage": STAGE, "lane": LANE, "seed": "3", "source": "sampler", "tool": tool, "kind": "value", "tokens": "7"}
    rep = lint.Report()
    lint.lint_record_common(lint.Record(Path("t.md"), 1, header, raw), rep, _StubSampler(draw_q), {}, dual=dual)
    return [(r, m) for _, r, m in rep.items if r == "L12"]


def test_l12_fails_a_dual_lane_record_without_its_identifier():
    q = "Compute phi, tau, and sigma for $n=25$."
    assert _l12(q + "\nUse Python.", "python", True) == []
    assert _l12(q + "\nUse Lean.", "lean", True) == []
    bad = _l12(q, "python", True)
    assert len(bad) == 1 and "'Use Python.'" in bad[0][1]
    assert len(_l12(q + "\nUse Lean.", "python", True)) == 1  # the other tool's line


def test_l12_fails_a_single_tool_record_with_an_identifier():
    q = "Compute phi, tau, and sigma for $n=25$."
    assert _l12(q, "python", False) == []
    bad = _l12(q + "\nUse Python.", "python", False)
    assert len(bad) == 1 and "only a dual lane names its tool" in bad[0][1]


def test_make_record_and_the_linter_agree_on_the_dual_question():
    """make_record renders the question with `expected_question(..., dual=)`, the
    function L12 checks against: a dual lane of the repo gets the line."""
    import make_record

    stage, lane = next((s, ln) for (s, ln) in sorted(lint._repo_dual_lanes()))
    assert len(make_record.lane_tools(stage, lane)) == 2 and lint.repo_lane_is_dual(stage, lane)
    assert not lint.repo_lane_is_dual("2.3", "multiplication_1_2_digit")
