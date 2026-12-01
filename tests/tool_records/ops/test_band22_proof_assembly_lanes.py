"""W-I22 (2026-10-08): the band-22 family `band-22-inequality-fe-proofs/proof-assembly.md`.

22.2 and 22.3 are Lean op lanes over `eval_at_int` (`ops/lean_inequality.py`, W-I13); the other ten substages are
`none` with a measured reason (the family file's §8 B-1 to B-10). These tests hold the family to that:

- the pins: one real question per frame of 22.2 and 22.3 (seeds 1, 3, 4, 7 of 94d1225, copied as literal
  strings, DESIGN-GUIDE N-162), each compiled through the family's lane block to the body the lint and admission
  kernel-checked (`ignored/spec03/w-i22/lean_probe/`, lint §10);
- the oracle: (a − b)² at seeded (a, b) of every lane's range (1-99, the edge pools, a = b), built into each frame
  and compared with sympy substitution into the written expression, a route that is not the op's; the op refuses
  the oracle's value plus one (`value_disagrees`), so a false statement never reaches the kernel;
- the coverage: every lane of the ten other substages is `none` and has no lane block.
"""
from __future__ import annotations

import random

import pytest
import sympy

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.family import TRACES, load_family
from olympiad_data.tool_records.ops import lean as LL

FAM = load_family([TRACES / "band-22-inequality-fe-proofs/proof-assembly.md"])
LANES = ("core", "edge", "domain", "equality", "reject", "assembly")
RECORD_STAGES = ("22.2", "22.3")
NONE_STAGES = ("22.1", "22.4", "22.5", "22.6", "22.7", "22.8", "22.9", "22.10", "22.11", "22.12")

# the generator's question text (`olympiad_expansion.py` :1273-:1274) and its four frames (:1286-:1291)
CORE = {
    "22.2": "Normalize $a={a}$, $b={b}$ to $p=a+b$, $q=ab$ and report the reduced gap $(a-b)^2$.",
    "22.3": "Tangent-line trick at the vertex for $a={a}$, $b={b}$: report the convex gap $(a-b)^2$.",
}
TITLE = {"22.2": "Normalize then uvw", "22.3": "Jensen/Tangent Proof"}
FRAMES = ("{q}", "{title}. {q}", "Proof-leaf task ({title}): {q}", "{q} (checked leaf)")

PINS = [
    ("22.2", 1, "edge",
     "Proof-leaf task (Normalize then uvw): Normalize $a=100$, $b=1$ to $p=a+b$, $q=ab$ and report the reduced gap "
     "$(a-b)^2$.", "9,801", "((100 : ℤ) - 1) ^ 2 = 9801"),
    ("22.2", 3, "edge",
     "Normalize then uvw. Normalize $a=100$, $b=1,000$ to $p=a+b$, $q=ab$ and report the reduced gap $(a-b)^2$.",
     "810,000", "((100 : ℤ) - 1000) ^ 2 = 810000"),
    ("22.2", 4, "edge",
     "Normalize $a=10$, $b=1$ to $p=a+b$, $q=ab$ and report the reduced gap $(a-b)^2$. (checked leaf)", "81",
     "((10 : ℤ) - 1) ^ 2 = 81"),
    ("22.2", 7, "domain",
     "Normalize $a=20$, $b=51$ to $p=a+b$, $q=ab$ and report the reduced gap $(a-b)^2$.", "961",
     "((20 : ℤ) - 51) ^ 2 = 961"),
    ("22.3", 1, "edge",
     "Proof-leaf task (Jensen/Tangent Proof): Tangent-line trick at the vertex for $a=100$, $b=1$: report the convex "
     "gap $(a-b)^2$.", "9,801", "((100 : ℤ) - 1) ^ 2 = 9801"),
    ("22.3", 3, "edge",
     "Jensen/Tangent Proof. Tangent-line trick at the vertex for $a=100$, $b=1,000$: report the convex gap $(a-b)^2$.",
     "810,000", "((100 : ℤ) - 1000) ^ 2 = 810000"),
    ("22.3", 4, "edge",
     "Tangent-line trick at the vertex for $a=10$, $b=1$: report the convex gap $(a-b)^2$. (checked leaf)", "81",
     "((10 : ℤ) - 1) ^ 2 = 81"),
    ("22.3", 7, "domain",
     "Tangent-line trick at the vertex for $a=20$, $b=51$: report the convex gap $(a-b)^2$.", "961",
     "((20 : ℤ) - 51) ^ 2 = 961"),
]


def _block(stage: str, lane: str = "core"):
    return FAM.blocks[(stage, lane)]["lean"]


def _dsl(n: int) -> str:
    """The DSL answer of an integer: thousands joined by `,` (the generator's `f"{gap:,}"`)."""
    return f"{n:,}"


@pytest.mark.parametrize("stage,seed,lane,question,answer,statement", PINS,
                         ids=[f"{p[0]}-s{p[1]}" for p in PINS])
def test_every_frame_writes_its_kernel_checked_body(stage, seed, lane, question, answer, statement):
    em = E.emit(_block(stage, lane), question, answer, LS.DrawKey(stage, lane, seed, False))
    assert em.body == f"import Mathlib\ntheorem t : {statement} := by\n  decide +kernel"
    assert em.outcome == LS.VALUE_OUTCOME
    extra, names = E.lean_op_theorems(em.lean_op)
    lhs, value = statement.rsplit(" = ", 1)
    assert list(names) == ["t", "u", "ht"]
    assert extra == (f"theorem u : ∀ (v1 : ℤ), ({lhs} = v1) → v1 = {value} := by\n  intro v1 h\n  exact h.symm.trans t\n"
                     f"theorem ht : type_of% (fun v1 => {lhs} = v1) = (ℤ → Prop) := rfl")


def _instances(rng: random.Random):
    """(lane, a, b) over every lane's range: 1-99 for core, domain, reject and assembly, the edge pools, a = b."""
    for _ in range(40):
        yield "core", rng.randint(1, 99), rng.randint(1, 99)
        yield "edge", rng.choice((1, 9, 10, 99, 100)), rng.choice((1, 2, 10, 100, 1000))
        a = rng.randint(1, 99)
        yield "equality", a, a


@pytest.mark.parametrize("stage", RECORD_STAGES)
def test_the_op_value_is_the_written_expression_and_a_wrong_guess_is_refused(stage):
    rng = random.Random(f"w-i22 {stage}")
    a_, b_ = sympy.symbols("a b")
    expr = sympy.sympify("(a-b)**2")
    checked = 0
    for lane, a, b in _instances(rng):
        frame = FRAMES[checked % len(FRAMES)]
        question = frame.format(q=CORE[stage].format(a=_dsl(a), b=_dsl(b)), title=TITLE[stage])
        want = int(expr.subs({a_: a, b_: b}))
        built = LL.compile_lean_lane(_block(stage, lane), question, _dsl(want))
        assert f" = {want} := by" in built[0].body.splitlines()[1]
        with pytest.raises(LL.LeanOpError) as exc:
            LL.compile_lean_lane(_block(stage, lane), question, _dsl(want + 1))
        assert exc.value.code == "value_disagrees"
        checked += 1
    assert checked == 120


@pytest.mark.parametrize("stage", RECORD_STAGES)
def test_one_block_holds_every_lane_of_a_record_stage(stage):
    blocks = {id(_block(stage, lane)) for lane in LANES}
    assert len(blocks) == 1
    assert [line.text.strip() for line in _block(stage).op_lines] == [
        "eval_at_int(m5, m1, m2)" if stage == "22.2" else "eval_at_int(m3, m1, m2)"]
    for lane in LANES:
        assert FAM.coverage_rows[(stage, lane)]["lean"].status == "record"


@pytest.mark.parametrize("stage", NONE_STAGES)
def test_the_other_substages_are_none_with_no_block(stage):
    lanes = ("domain", "equality", "reject") if stage == "22.11" else LANES
    for lane in lanes:
        assert FAM.coverage_rows[(stage, lane)]["lean"].status == "none"
        assert (stage, lane) not in FAM.blocks
    assert {ln for (st, ln) in FAM.coverage_rows if st == stage} == set(lanes)
