"""Spec 03 T-405 L-3: the theorems beside a Lean op lane's record come from the
builder statements (`Statement.uniqueness`, `lean.exclusivity`, `Statement.witness`).

An op lane has no slot map, so `lane_spec.check_theorems` cannot build its
`u`, refutations and witness. `emit.check_theorems` routes an op lane to
`emit.lean_op_theorems` over the `LeanOp` the (future, T-403) compiler hands
it. Each case here is a real draw of an existing Lean lane block: the op lane
is a fixture (`op:` line, `tool: lean`) whose `LeanOp` is built by the
builder cases of `test_lean_builders.py` (the op half of a future op lane),
and its theorem set must equal the template lane's `lane_spec.check_theorems`
byte for byte, the set admission already kernel-checks for those draws.
"""
from __future__ import annotations

import pytest
from test_lean_builders import crt_checks, op_crt, op_right_angle, op_square_of_divisor  # noqa: F401

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops.transcribe import transcribe


@pytest.fixture(scope="module")
def family():
    import lean_templates  # the pre-T-606 template lanes of bands 24-27 (S3-LQ)

    return lean_templates.family()


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def op_lane(stage: str, lane: str, op: str):
    """A Lean op-lane fixture. Its `op:` line is refused today (L99: no Lean
    ops before T-403), but it parses as an op lane, which is what routes."""
    parsed = LS.parse_lane(None, 1, f"stage: {stage}\nlane: {lane}\ntool: lean\nop: {op}\n---")
    assert parsed.is_op_lane
    return parsed


def emitted(lane_op: E.LeanOp | None, outcome: str) -> E.Emitted:
    return E.Emitted(body="", tool="lean", outcome=outcome, kind="", typing=(None, None), filled=None, lean_op=lane_op)


def test_crt_value_and_no_solution_records_get_the_lane_theorems(family, drawer):
    lane = family.blocks[("16.23", "congruence_pair")]["lean"]
    ops = op_lane("16.23", "congruence_pair", "crt(n1)")
    seen = set()
    for seed in (1, 2):
        d = drawer.draw_lane("16.23", "congruence_pair", seed)
        filled = LS.fill_lean(lane, d.question, d.answer)
        own = op_crt(d.question, d.answer, lane)
        if filled.outcome == LS.VALUE_OUTCOME:
            other_label, other = "no solution", op_crt(d.question, "no solution", lane)
        else:
            other_label, other = LS.VALUE_OUTCOME, op_crt(d.question, "0 mod 1", lane)
        lean_op = E.LeanOp(own, {other_label: other}, {other_label: tuple(lane.refutes()[other_label])},
                           uniqueness_proof=lane.body)
        got = E.check_theorems(ops, emitted(lean_op, filled.outcome))
        want = LS.check_theorems(lane, filled.outcome, filled.surface, filled.signature, filled.match, filled.holes)
        assert got == want, (seed, got[1], want[1])
        assert got == crt_checks(lane, d)[1]
        seen.add(filled.outcome)
    assert seen == {LS.VALUE_OUTCOME, "no solution"}


def test_a_rel_negation_pair_needs_no_refutation(family, drawer):
    """10.18 writes its outcomes `∠ … = π / 2` and `∠ … ≠ π / 2`: a negation
    pair in the Mathlib spelling (T-405 L-2), so neither path writes `r1`."""
    lane = family.blocks[("10.18", "right_angle_at_c")]["lean"]
    ops = op_lane("10.18", "right_angle_at_c", "right_angle(n1)")
    d = drawer.draw_lane("10.18", "right_angle_at_c", 1)
    filled = LS.fill_lean(lane, d.question, d.answer)
    other_label = next(k for k in lane.label_outcomes() if k != filled.outcome)
    lean_op = E.LeanOp(op_right_angle(d.question, d.answer, lane),
                       {other_label: op_right_angle(d.question, other_label, lane)},
                       {other_label: tuple(lane.refutes()[other_label])})
    got = E.check_theorems(ops, emitted(lean_op, filled.outcome))
    assert got == LS.check_theorems(lane, filled.outcome, filled.surface, filled.signature, filled.match, [])
    assert got == ("", ("t",))


def test_a_claim_with_hypotheses_gets_the_witness(family, drawer):
    lane = family.blocks[("24.17", "core")]["lean"]
    ops = op_lane("24.17", "core", "square_of_divisor(n1)")
    d = drawer.draw_lane("24.17", "core", 2)
    filled = LS.fill_lean(lane, d.question, d.answer)
    div = transcribe(d.question).numbers[0].value
    own = op_square_of_divisor(d.question, d.answer, lane)
    got = E.check_theorems(ops, emitted(E.LeanOp(own, witness=(f"exact ⟨0, dvd_zero {div}⟩",)), filled.outcome))
    assert got == LS.check_theorems(lane, filled.outcome, filled.surface, filled.signature, filled.match, filled.holes)
    assert got[1] == ("t", "w")
    with pytest.raises(E.EmitError, match="no_witness"):
        E.check_theorems(ops, emitted(E.LeanOp(own), filled.outcome))


def test_an_op_lane_without_builder_statements_is_refused(family, drawer):
    """No silent pass: a Lean op record with no `LeanOp` cannot be checked, an
    outcome with no refutation is refused, and `emit` refuses a Lean op lane
    whose op `ops.lean.LEAN_OPS` does not hold, never writing it as a Python
    record."""
    lane = family.blocks[("16.23", "congruence_pair")]["lean"]
    ops = op_lane("16.23", "congruence_pair", "crt(n1)")
    with pytest.raises(E.EmitError, match="lean_op_uncompiled"):
        E.check_theorems(ops, emitted(None, "no solution"))
    d = drawer.draw_lane("16.23", "congruence_pair", 1)
    own = op_crt(d.question, d.answer, lane)
    other_label = "no solution" if own.kind == "value" else LS.VALUE_OUTCOME
    other = op_crt(d.question, "no solution" if own.kind == "value" else "0 mod 1", lane)
    with pytest.raises(E.EmitError, match="no_refutation"):
        E.check_theorems(ops, emitted(E.LeanOp(own, {other_label: other}, uniqueness_proof=lane.body), d.answer))
    with pytest.raises(E.EmitError, match="unknown_op"):  # `crt` is a builder, not a Lean op of LEAN_OPS
        E.emit(ops, d.question, d.answer, LS.DrawKey("16.23", "congruence_pair", 1))
