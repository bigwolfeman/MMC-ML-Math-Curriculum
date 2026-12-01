"""emit.py routing (Spec 03 T-244): an op lane goes to the compiler, a
template lane takes the unchanged template path, and a raw template lane of
a family file marked `Op lanes: migrated` must state `why-raw:`."""
from __future__ import annotations

from pathlib import Path

import pytest

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC

RAW = """```lane
stage: 6.2.1
lane: foil_basic
tool: python
type: expr
bind: #1=s1 #2=s2 @1=o1 @2=o2{why}
---
import sympy
x = sympy.symbols('x')
print(sympy.expand((x @1 #1) * (x @2 #2)))
```
"""
Q = "Write $(x + 3)(x + 2)$ in standard polynomial form."
BODY = "import sympy\nx = sympy.symbols('x')\nprint(sympy.expand((x + 3) * (x + 2)))"


def family_lane(tmp_path: Path, header: str, why: str = ""):
    path = tmp_path / "band-06-algebra" / "probe.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"# Trace family: probe\n\n{header}\n\n" + RAW.format(why=f"\nwhy-raw: {why}" if why else ""))
    fam = F.load_family([path])
    return fam.lanes[("6.2.1", "foil_basic")], path


# A raw block that stays raw after T-602 (W-56): 6.21.1 model_age_zero_years, `why-raw: NOT` (an equation read from
# prose). 6.2.x are op lanes since T-504, and 6.3.2 factor_trinomial_pos since T-602. Its seed-3 draw:
AGE_Q = "A parent is 32 now, a child is $x$, and the parent is 4 times the child now. Find $x$."
AGE_BODY = "import sympy\nx = sympy.symbols('x')\nprint(sympy.solve(sympy.Eq(32, 4 * x), x)[0])"


def test_the_template_path_is_unchanged_on_a_real_family_lane():
    """A real raw block (6.21.1 model_age_zero_years; see AGE_Q): `emit` returns
    the lane-spec fill, as before Spec 03."""
    fam = F.load_family([F.TRACES / "band-06-algebra" / "modeling-scale.md"])
    lane = fam.lanes[("6.21.1", "model_age_zero_years")]
    assert not lane.is_op_lane
    key = LS.DrawKey("6.21.1", "model_age_zero_years", 3)
    em = E.emit(lane, AGE_Q, "8", key)
    f = LS.fill_record_body(lane, AGE_Q, "8", key)
    assert (em.body, em.typing, em.filled.template, em.filled.bind.text) == (f.body, LS.outcome_typing(lane, f.outcome, "8"), f.template, f.bind.text)
    assert em.body == AGE_BODY


def test_the_migrated_6_2_1_lane_emits_the_template_programs_bytes():
    """T-504: the real 6.2.1 block is an op lane (`expand(m1)`, no `type:`),
    and it writes, byte for byte, the program its template wrote (BODY), typed
    by the op's comparator (`expr`)."""
    fam = F.load_family([F.TRACES / "band-06-algebra" / "algebra-core.md"])
    lane = fam.lanes[("6.2.1", "foil_basic")]
    assert lane.is_op_lane and lane.list("type") == []
    em = E.emit(lane, Q, "x^2 + 5x + 6", LS.DrawKey("6.2.1", "foil_basic", 1))
    assert (em.body, em.typing) == (BODY, ("expr", None))


def test_an_op_lane_goes_to_the_compiler_and_emits_the_same_program():
    lane = LS.parse_lane(None, 1, "stage: 6.2.1\nlane: foil_basic\ntool: python\ntype: expr\nop: expand(m1)\n---")
    em = E.emit(lane, Q, "x^2 + 5x + 6")
    assert em.body == BODY and em.tool == "python" and em.kind == "value" and em.typing == ("expr", None)
    assert em.filled.bind.text == "expand(m1)" and em.filled.bind_index == 0


def test_an_op_lane_gets_the_python_static_checks():
    """A compiled body goes through the same checks: L94 refuses a name the manifest drops."""
    from olympiad_data.tool_records.ops import registry as R

    try:
        @R.register
        def probe_dropped() -> R.Op:
            return R.Op("probe_dropped", (("e", R.T("Expr")),), R.T("Expr"),
                        (R.Emitter("expand_mul", lambda e: R.Prog((), f"sympy.expand_mul({e.py})")),), "expr",
                        "a probe of the manifest check; asked by `probe`", ("probe",))

        lane = LS.parse_lane(None, 1, "stage: 6.2.1\nlane: foil_basic\ntool: python\nop: probe_dropped(m1)\n---")
        with pytest.raises(E.EmitError) as exc:
            E.emit(lane, Q, "x^2 + 5x + 6")
        assert exc.value.code == "api_not_kept"
    finally:
        R.unregister("probe_dropped")


def test_a_raw_lane_in_an_unmigrated_file_emits(tmp_path):
    lane, _ = family_lane(tmp_path, "Status: PILOT.")
    assert E.emit(lane, Q, "x^2 + 5x + 6").body == BODY


def test_a_raw_lane_in_a_migrated_file_needs_why_raw(tmp_path):
    lane, path = family_lane(tmp_path, "Op lanes: migrated (2026-09-30, probe)")
    assert OC.file_migrated(path)
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane, Q, "x^2 + 5x + 6")
    assert exc.value.code == "raw_lane_unexplained" and "why-raw" in exc.value.detail


def test_a_raw_lane_with_why_raw_in_a_migrated_file_emits(tmp_path):
    lane, _ = family_lane(tmp_path, "Op lanes: migrated", why="no op for this shape yet (probe)")
    assert E.emit(lane, Q, "x^2 + 5x + 6").body == BODY


def test_the_migrated_mark_counts_in_the_header_only(tmp_path):
    """A line in the body (after the first fenced block) does not migrate a file."""
    path = tmp_path / "band-06-algebra" / "late.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("# Trace family: late\n\n" + RAW.format(why="") + "\nOp lanes: migrated\n")
    assert not OC.file_migrated(path)


def test_a_lane_whose_path_is_no_file_is_not_migrated(tmp_path):
    """A lane parsed with a directory path (test_dual_tool.py builds lanes
    that way), a missing path or none: no family file header, so no
    migration mark, and the template path emits as before."""
    lane = LS.parse_lane(tmp_path, 1, RAW.split("\n", 1)[1].rsplit("```", 1)[0].format(why=""))
    assert lane.errors == []
    assert OC.raw_lane_problem(lane) is None
    assert E.emit(lane, Q, "x^2 + 5x + 6").body == BODY
    for path in (None, tmp_path / "missing.md"):
        lane.path = path
        assert OC.raw_lane_problem(lane) is None


def test_an_op_lane_rows_compiler_version_tracks_the_op_compiler(monkeypatch):
    """An op-lane program is a function of the op compiler, printer, transcriber
    and op modules (`OC.op_table_digest`); admission folds that digest into
    `compiler_version` for op-lane rows only (S3-PL need 07)."""
    from olympiad_data.tool_records import admission as A

    fam = F.load_family([F.TRACES / "band-06-algebra" / "algebra-core.md", F.TRACES / "band-06-algebra" / "modeling-scale.md"])
    op_lane = fam.lanes[("6.2.1", "foil_basic")]
    raw_lane = fam.lanes[("6.21.1", "model_age_zero_years")]
    op_em = E.emit(op_lane, Q, "x^2 + 5x + 6", LS.DrawKey("6.2.1", "foil_basic", 1))
    raw_em = E.emit(raw_lane, AGE_Q, "8", LS.DrawKey("6.21.1", "model_age_zero_years", 3))
    monkeypatch.setattr(OC, "op_table_digest", lambda: "a" * 16)
    before = (A.compiler_version(op_lane, op_em), A.compiler_version(raw_lane, raw_em))
    monkeypatch.setattr(OC, "op_table_digest", lambda: "b" * 16)
    after = (A.compiler_version(op_lane, op_em), A.compiler_version(raw_lane, raw_em))
    assert before[0] != after[0] and before[1] == after[1]
