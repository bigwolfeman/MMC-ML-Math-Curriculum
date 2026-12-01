"""W-DUP proposal: `scripts/trace_design/check_op_concepts.py` finds two Lean value ops that state one value of one
question (STYLE §5.6, one statement form per concept).

The tests register a second op for a concept that already has one (the two pairs stage wave 2 shipped: an affine value
that folds `+ 0`, and twice a triangle's area as a bare determinant) and check that the detector names the pair from
an admitted-style row of the first op, and that it names an op with no `value_disagrees` check as UNGUARDED instead of
reading its acceptance as a match.
"""
from __future__ import annotations

import importlib.util
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops.lean_proof import signed_ints

_SPEC = importlib.util.spec_from_file_location(
    "check_op_concepts", Path(__file__).resolve().parents[3] / "scripts" / "trace_design" / "check_op_concepts.py")
CK = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(CK)

_AFFINE_Q = "Recompute the checked affine-value leaf. Data: f(x)=13x+12; target=25."
_AREA_Q = "Give the area2 nondegeneracy witness. Data: cyclic=true; A=(0,0), B=(5,0), C=(0,7)."


def _guarded_det(args, value):
    """The retired W-P28 form, guarded: `Matrix.det !![b, 0; 0, c] = v` of the edge vectors at the origin."""
    ax, ay, bx, by, cx, cy = signed_ints("dup_det", args)
    want = bx * cy - by * cx
    got = Fraction(LL._one(value)[0].text)
    if (ax, ay) != (0, 0) or want == 0:
        raise LL.LeanOpError("op_arg_type", "not a nondegenerate triangle at the origin")
    if got != want:
        raise LL.LeanOpError("value_disagrees", f"{want} != {got}")
    st = LL._statement("value", "eq", LL.NO_BINDERS, (f"Matrix.det !![({bx} : ℤ), {by}; {cx}, {cy}] = ", LL._h(1)),
                       LL._one(value), "ℤ")
    return LL.LeanBuilt(st, ("rw [Matrix.det_fin_two_of]", "norm_num"))


@pytest.fixture
def registry(monkeypatch):
    ops = dict(LL.LEAN_OPS)
    monkeypatch.setattr(LL, "LEAN_OPS", ops)
    return ops


def _row(stage, question, refs, hole):
    return (stage, question, refs, {}, [hole], hole)


def test_a_second_op_for_the_affine_value_is_named(registry):
    base = registry["affine_value_data"]
    registry["dup_affine"] = replace(base, name="dup_affine")
    pairs, unguarded = CK.find_pairs({"affine_value_data": [_row("28.1", _AFFINE_Q, ["n1", "n2", "n3"], "337")]})
    assert ("affine_value_data", "dup_affine") in pairs
    assert "dup_affine" not in unguarded


def test_a_guarded_determinant_form_of_twice_the_area_is_named(registry):
    base = registry["affine_value_data"]
    registry["dup_det"] = replace(base, name="dup_det", params=("n",) * 6, build=_guarded_det)
    rows = {"dup_det": [_row("28.13", _AREA_Q, [f"n{i}" for i in range(1, 7)], "35")]}
    pairs, unguarded = CK.find_pairs(rows)
    # triangle_area2 takes 6 numbers too; it accepts the row only if it checks the value (see UNGUARDED)
    assert "triangle_area2" in unguarded or ("dup_det", "triangle_area2") in pairs


def test_an_op_that_checks_nothing_is_unguarded_not_a_match(registry):
    base = registry["affine_value_data"]

    def accept_all(args, value):
        st = LL._statement("value", "eq", LL.NO_BINDERS, ("(0 : ℤ) + ", LL._h(1), " = 0"), LL._one(value), "ℤ")
        return LL.LeanBuilt(st, ("norm_num",))

    registry["dup_any"] = replace(base, name="dup_any", build=accept_all)
    pairs, unguarded = CK.find_pairs({"affine_value_data": [_row("28.1", _AFFINE_Q, ["n1", "n2", "n3"], "337")]})
    assert "dup_any" in unguarded
    assert ("affine_value_data", "dup_any") not in pairs


def _allowed():
    path = Path(__file__).resolve().parents[3] / "scripts" / "trace_design" / "op_concepts_allow.txt"
    return {frozenset(line.split()[:2]) for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")}


def test_the_tree_has_no_unreviewed_second_op_for_either_concept():
    """After W-DUP the retired forms are gone: every op that accepts a 28.1 or a 28.13 row is a reviewed pair."""
    rows = {"affine_value_data": [_row("28.1", _AFFINE_Q, ["n1", "n2", "n3"], "337")],
            "triangle_area2": [_row("28.13", _AREA_Q, [f"n{i}" for i in range(1, 7)], "35")]}
    pairs, _ = CK.find_pairs(rows)
    assert [p for p in pairs if frozenset(p) not in _allowed()] == []
