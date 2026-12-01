"""Spec 03 T-503 (W-R2, 2026-10-05): the 34.3 and 38.3 op lanes after ruling R-2, on the real draws.

- Every variant of every draw of seeds 1-400 is admitted the way admission admits it (`op_draws.judge_every_variant`:
  static checks, a pyexec run, `judge_python` against the DSL answer, `judge_response`), except the 34.3 frame the
  lane excludes.
- The stdout equals the op's reference oracle, which takes another route (N-53): `core.boolean_expr` for
  `formula_equiv`, nested loops with early exits for `group_table_audit`. This is parity over the real range of the
  R-2 generators (N-55): the ops' own parity generators in `discrete.py` still draw the pre-R-2 range (addition
  tables mod n, any formula pair), see `ignored/spec03/w-r2/needs/02-discrete-parity.md`.
- 38.2, 38.5 and 38.6 ask the same question with the same answer format and draw identity failures, which 38.3 never
  draws; the same op lane admits them, so the `fails:identity` branch runs on real draws (L85).
"""
from __future__ import annotations

import pytest

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane

FORMULA = ("type: record", "read: equivalent,trues=$0 => ('equivalent', $0)",
           "read: not_equivalent,mismatches=$0,wit=P=$1,Q=$2 => ('not_equivalent', $0, ($1, $2))",
           "exclude: search('^Decide this', q)", "op: formula_equiv(f1, f2)")
GROUP = ("type: record", "type: fails:identity => label", "read: group;n=$0 => ('group', $0)",
         "read: fails:closure@($0,$1) => ('fails:closure', ($0, $1))", "read: fails:inverse@$0 => ('fails:inverse', $0)",
         "read: fails:assoc@($0,$1,$2) => ('fails:assoc', ($0, $1, $2))", "op: group_table_audit(n1, d1)")
SEEDS = range(1, 401)


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def _reference(op_line: str, question: str) -> str:
    atoms = TR.transcribe(question)
    call = LS.parse_op_line(op_line)
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in call.refs()]
    return R.lookup(call.call[1]).reference(*args)


def _judge(drawer, ex, stage, lane_name, lines):
    lane = op_lane(stage, lane_name, *lines)
    excluded = [LS.compile_predicate(src) for src in lane.list("exclude")]
    seeds = [s for s in SEEDS if (d := drawer.draw_lane(stage, lane_name, s)) is not None
             and not any(hit(d.question) for hit in excluded)]
    return judge_every_variant(drawer, ex, lane, stage, lane_name, seeds)


@pytest.mark.parametrize("stage,lane_name,lines,low", [
    ("34.3", "implication_variants", FORMULA, 340),
    ("38.3", "abstract_group_38_3", GROUP, 300),
    ("38.3", "abstract_group_38_3_edge", GROUP, 50),
    ("38.2", "abstract_group_38_2", GROUP, 300),
    ("38.5", "abstract_group_38_5", GROUP, 300),
    ("38.6", "abstract_group_38_6", GROUP, 300),
])
def test_every_variant_of_every_draw_is_admitted_and_prints_the_reference(drawer, ex, stage, lane_name, lines, low):
    judged = _judge(drawer, ex, stage, lane_name, lines)
    assert len(judged) >= low, len(judged)
    bad = [(j.seed, j.variants[0][1:]) for j in judged if not j.admitted]
    assert bad == [], bad[:3]
    op_line = lines[-1][len("op: "):]
    bodies = {j.seed: [b for b, _, _ in j.variants] for j in judged}
    outs = dict(zip(sorted({b for bs in bodies.values() for b in bs}),
                    ex.run_many(sorted({b for bs in bodies.values() for b in bs}))))
    for j in judged:
        ref = _reference(op_line, j.question)
        assert {outs[b].out.rstrip("\n") for b in bodies[j.seed]} == {ref}, (j.seed, j.question, ref)


def test_the_identity_branch_runs_on_real_draws(drawer):
    """38.3 draws no identity failure; 38.2/38.5/38.6 do, so the admission test above runs the op's
    `fails:identity` branch and the lane's `type: fails:identity => label` on real draws."""
    for stage in ("38.2", "38.5", "38.6"):
        name = f"abstract_group_{stage.replace('.', '_')}"
        assert any(drawer.draw_lane(stage, name, s).answer == "fails:identity" for s in SEEDS
                   if drawer.draw_lane(stage, name, s) is not None), stage
