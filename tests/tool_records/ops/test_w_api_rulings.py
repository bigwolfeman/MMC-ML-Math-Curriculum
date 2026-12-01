"""W-API: the maintainer's API rulings of 2026-10-06 (docs/specs/03-tool-program-compiler/api-stage-map.md header).

- `sympy.Range`, `sympy.Symbol` and `sympy.Function` leave the API manifest: each is `drop`, with a reason that
  cites the ruling and starts with a rule group the manifest defines, and L94 refuses a program that uses it.
- The op compiler refuses, with the named code `undefined_function`, a program that reads a question function
  letter: before the ruling it declared the letter with `sympy.Function`.
- `sympy.Max` and `sympy.Min` get Python lanes beside the Lean lanes of 65.5, 66.3 and 66.4: those three stages
  (and no other stage of bands 65-66) may hold dual lanes (`lane_spec.DUAL_STAGES`), for the family loader and
  for lint L67.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

from olympiad_data.tool_records import api_surface as API
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R

from op_draws import op_lane

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/trace_design"))

import lint_records as lint  # noqa: E402

DROPPED = ("sympy.Range", "sympy.Symbol", "sympy.Function")


@pytest.mark.parametrize("name", DROPPED)
def test_the_three_names_leave_the_manifest(name):
    man = API.load_manifest()
    e = man.entries[name]
    assert (e.status, e.bucket, e.min_shapes) == ("drop", "none", 0)
    assert "maintainer ruling 2026-10-06" in e.reason
    assert e.reason.split(":", 1)[0] in man.groups


def test_the_manifest_checks():
    assert API.check_manifest() == []


@pytest.mark.parametrize("body", [
    "import sympy\nprint(len(sympy.Range(105, 1001, 7)))",
    "import sympy\nx = sympy.Symbol('x')\nprint(sympy.solve(x - 1, x))",
    "import sympy\nx = sympy.symbols('x')\nf = sympy.Function('f')\nprint(f(x))",
])
def test_l94_refuses_a_program_that_uses_one(body):
    assert API.l94_problems(body), body


def _reads_the_span() -> R.Op:
    """A probe op whose one emitter writes the span as the transcriber prints it: `f(x) = 2x + 1` prints
    `sympy.Eq(f(x), 2 * x + 1)`, which reads the function letter f."""
    return R.Op("probe_reads_span", (("e", R.T("Any")),), R.T("Expr"),
                (R.Emitter("the span", lambda e: R.Prog((), e.py)),), "expr",
                "a probe op; asked by `probe`", ("probe",))


def test_a_program_that_reads_a_function_letter_is_refused_by_name():
    try:
        R.register(_reads_the_span)
        lane = op_lane("x.1", "t", "declare: functions=f", "op: probe_reads_span(m1)")
        with pytest.raises(OC.CompileError) as exc:
            OC.fill_variants(lane, "Given $f(x)=2x+1$, write it.")
        assert exc.value.code == "undefined_function" and "'f'" in exc.value.detail
        # the refusal is specific: the same op on a span with no function letter compiles
        body = OC.fill_variants(lane, "Given $2x+1$, write it.")[0].filled.body
        assert "sympy.Function" not in body and "x = sympy.symbols('x')" in body
    finally:
        R.unregister("probe_reads_span")


def test_the_dual_stages_of_the_ruling():
    assert frozenset({"65.5", "66.3", "66.4"}) <= LS.DUAL_STAGES  # W-API2 adds the ruling-6 stages (test_linalg_b_ops)
    for st in ("65.5", "66.3", "66.4", "15.3", "16.12"):
        assert F.dual_allowed(st) and LS.dual_allowed(st)
    for st in ("65.4", "66.5", "66.6", "17.1", "32.1"):
        assert not F.dual_allowed(st) and not LS.dual_allowed(st)


BLOCK = """```lane
stage: {stage}
lane: probe_lane
tool: {tool}
kind: value
type: record
read: $0 at x=$1 => ($0, {{$1}})
{extra}declare: functions=f
op: max_affine_min_range(m1)
```
"""


def test_family_and_lint_allow_a_dual_lane_in_a_dual_stage_only(tmp_path):
    def fam_file(stage):
        p = tmp_path / f"fam-{stage}.md"
        p.write_text(f"# {stage}\n\n" + BLOCK.format(stage=stage, tool="lean", extra="hole-type: ℝ ; Set ℝ\n")
                     + "\n" + BLOCK.format(stage=stage, tool="python", extra=""))
        return p
    fam = F.load_family([fam_file("66.4")])
    assert fam.is_dual("66.4", "probe_lane")
    with pytest.raises(F.FamilyError, match="only in bands"):
        F.load_family([fam_file("66.5")])

    def blocks(stage):
        return [LS.parse_lane(tmp_path, 1, t.split("\n", 1)[1].rsplit("```", 1)[0].rstrip("\n"))
                for t in (BLOCK.format(stage=stage, tool="lean", extra="hole-type: ℝ ; Set ℝ\n"),
                          BLOCK.format(stage=stage, tool="python", extra=""))]
    rep = lint.Report()
    lint.index_lanes(blocks("66.4"), rep)
    assert not [m for _, r, m in rep.items if "second lane block" in m]
    rep = lint.Report()
    lint.index_lanes(blocks("66.5"), rep)
    assert [m for _, r, m in rep.items if r == "L67" and "second lane block" in m]


def test_the_band_65_66_family_has_exactly_the_five_dual_lanes():
    fam = F.load_family()
    dual = sorted(k for k in fam.blocks if k[0].split(".")[0] in {"65", "66"} and fam.is_dual(*k))
    assert dual == [("65.5", "decreasing_endpoint_max"), ("65.5", "increasing_endpoint_max"),
                    ("66.3", "boundary_no_stationary_min"), ("66.4", "absolute_shift_subgradient"),
                    ("66.4", "max_affine_subgradient")]
