"""Each admission gate has a test that fails when the gate is disabled
(REVIEW-2 M-13: the collision gate, the predicates, the stderr check, the
generator digest, Lean warnings and the minus rule could each be switched off
with the suite green). Also REVIEW-2 M-1 (a value lane with two signature
surfaces emits) and m-5 (a wrong statement that `t` accepts fails `u` on the
3070)."""
from __future__ import annotations

import os
from dataclasses import dataclass

import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records import lean_batch as LB


def lane_of(text: str):
    lane = LS.parse_lane("test", 1, text)
    assert not lane.errors, lane.errors
    return lane


@dataclass(frozen=True)
class FakeDraw:
    stage: str
    seed: int
    lane: str
    question: str
    answer: str
    template: str = ""


def _admitted(stage, seed, question, record):
    return A.Outcome(stage, seed, "l", None, "", {"stage": stage, "question": question, "record": record})


def test_collision_gate_rejects_every_side_across_stages():
    outs = [_admitted("16.11", 1, "Q", "R1"), _admitted("23.1", 7, "Q", "R2"),
            _admitted("16.11", 2, "P", "S"), _admitted("23.1", 9, "P", "S")]
    assert A.collision_gate(outs) == 2
    assert [o.code for o in outs] == ["collision", "collision", None, None]


def _py(stage, seed, question, body, response, tool="python"):
    return A.Outcome(stage, seed, "l", None, "", {"stage": stage, "question": question, "tool": tool,
                                                  "record": f"{question}|{body}|{response}", "response": response})


def test_collision_gate_admits_program_variants_with_one_response():
    """S3-DEC: the draw key picks a program variant per seed, so a repeated question may get two programs.
    The response is the answer target; the same response is not a collision, a different one is."""
    outs = [_py("3.14", 1, "Q", "print(Decimal(1) / 2)", "0.5"), _py("3.14", 9, "Q", "print(Decimal(1) / Decimal(2))", "0.5"),
            _py("4.2", 3, "P", "print(Decimal(3) / 4)", "0.75"), _py("4.2", 8, "P", "print(Fraction(3, 4))", "3/4")]
    assert A.collision_gate(outs) == 2
    assert [o.code for o in outs] == [None, None, "collision", "collision"]


def test_collision_gate_keeps_tools_apart():
    """A Python and a Lean record of one question never agree (the Lean row has no `response` target)."""
    lean = A.Outcome("16.11", 2, "l", None, "", {"stage": "16.11", "question": "Q", "tool": "lean", "record": "L"})
    outs = [_py("16.11", 1, "Q", "print(1)", "1"), lean]
    assert A.collision_gate(outs) == 2


def test_predicates_reject_with_their_codes():
    block = lane_of("stage: 8.1\nlane: l\ntool: python\ntype: int\n"
                    "exclude: search('skip', q)\ndegenerate: n[0] == 0\n---\nprint(#q1)")
    assert A.predicate_hit(block, FakeDraw("8.1", 1, "l", "please skip 5", "5")) == "template_excluded"
    assert A.predicate_hit(block, FakeDraw("8.1", 1, "l", "take 0", "0")) == "degenerate_instance"
    assert A.predicate_hit(block, FakeDraw("8.1", 1, "l", "take 5", "5")) is None


def test_stderr_output_is_an_exec_error():
    d = FakeDraw("2.3", 1, "l", "Q", "4")
    ok = {"rc": 0, "out": "4\n", "err": "", "exc": ""}
    assert A.judge_python(ok, d, ("int", None)) == (None, "")
    warned = dict(ok, err="DeprecationWarning: x")
    assert A.judge_python(warned, d, ("int", None))[0] == "exec_error"
    wrong = dict(ok, out="5\n")
    assert A.judge_python(wrong, d, ("int", None))[0] == "answer_mismatch"


def test_guess_uses_the_render_minus():
    assert E.guess_of("-5") == "−5"
    assert E.guess_of("x = -1/2, first-order") == "x = −1/2, first-order"
    rec = E.render_record("Q", "python", "print(-5)", E.guess_of("-5"))
    assert rec.endswith("<|A|>−5<|/A|><|endoftext|>")


def test_lean_warning_other_than_unused_variable_rejects():
    items = [LB.Item("import Mathlib\ntheorem t : 1 = 1 := by\n  rfl")]
    _, ranges = LB.build_file(items)
    a = ranges[0][0]
    ax = "'R0.t' depends on axioms: [propext]"
    unused = f"/tmp/x.lean:{a + 1}:10: warning: Variable name `h` is not explicitly referenced\n{ax}"
    other = f"/tmp/x.lean:{a + 2}:2: warning: this tactic is never executed\n{ax}"
    assert LB._verdicts(items, ranges, {"rc": 0, "out": unused})[0].ok
    assert not LB._verdicts(items, ranges, {"rc": 0, "out": other})[0].ok


def test_generator_digest_follows_a_helper_module_change():
    """The digest hashes the draws, so a change in a shared bank (not the
    generator's own module) changes it."""
    from olympiad_data.tool_records.draw import Drawer

    dr = Drawer(1.0)
    before = dr.generator_digest("2.3", seeds=8)
    banks = dr._spin._banks
    saved = {k: list(v) for k, v in banks.items()}
    try:
        for k in banks:
            banks[k] = ["ZZ"] * len(banks[k])
        assert dr.generator_digest("2.3", seeds=8) != before
    finally:
        for k, v in saved.items():
            banks[k] = v
    assert dr.generator_digest("2.3", seeds=8) == before


TWO_SURFACE = "\n".join([
    "stage: 16.9", "lane: c", "tool: lean", "kind: value", "type: int", "hole-type: ℕ",
    "bind: search('residue n', q) => #1=q1 #2=q2 surface=2",
    "bind: #1=q1 #2=q2",
    "signature: theorem t : #1 % #2 = ?1 := by",
    "signature: theorem t : (#1 : ℕ) % #2 = ?1 := by",
    "proof: (value) => decide +kernel",
    "---",
    "  intro v1 h",
    "  exact h.symm.trans t",
])


def test_value_lane_with_two_signature_surfaces_emits_each():
    lane = lane_of(TWO_SURFACE)
    a = E.emit(lane, "Reduce 17 mod 5.", "2")
    b = E.emit(lane, "Give the residue n of 17 mod 5.", "2")
    assert a.body.split("\n")[1] == "theorem t : 17 % 5 = 2 := by"
    assert b.body.split("\n")[1] == "theorem t : (17 : ℕ) % 5 = 2 := by"
    assert a.filled.surface == 0 and b.filled.surface == 1


NOT_PINNED = "\n".join([
    "stage: 16.9", "lane: m", "tool: lean", "kind: value", "type: int", "hole-type: ℕ",
    "signature: theorem t : #q1 ∣ ?1 := by",
    "proof: (value) => decide +kernel",
    "---",
    "  intro v1 h",
    "  omega",
])


@pytest.mark.skipif(os.environ.get("TOOLREC_LEAN") != "1", reason="needs the 3070 (set TOOLREC_LEAN=1)")
def test_u_rejects_a_statement_that_t_accepts():
    """REVIEW-2 m-5: `t` alone (3 ∣ 12) accepts the wrong guess 12 for a
    question whose statement does not pin its hole; only `u` fails."""
    lane = lane_of(NOT_PINNED)
    em = E.emit(lane, "Name a multiple of 3.", "12")
    extra, names = E.check_theorems(lane, em)
    assert names == ("t", "u", "ht")
    res = LB.run_batch([LB.Item(em.body, extra, names)])
    v = res.verdicts[0]
    assert not v.ok and v.theorem == "u", v
