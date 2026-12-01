"""The API manifest (STYLE.md v2.4 §4.2, K3) and lint L94 (K5).

Contract under test: `configs/api_surface/manifest.yaml` lists every public
name of sympy (top level), math, itertools and fractions with keep/drop, a
reason and a bucket; every name the family files use today is kept; a program
uses only kept names (L94, in the linter on every record and in the emitter on
every draw). Each test fails when that part of the contract breaks.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

from olympiad_data.tool_records import api_surface as A
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/trace_design"))

import lint_records as lint  # noqa: E402


@pytest.fixture(scope="module")
def man():
    return A.load_manifest()


def small_manifest(tmp_path: Path, entries: list, groups: dict | None = None) -> Path:
    import yaml

    p = tmp_path / "m.yaml"
    p.write_text(yaml.safe_dump({"sympy_version": __import__("sympy").__version__,
                                 "groups": groups or {"D-X": "a test group"}, "entries": entries}))
    return p


# ---------------------------------------------------------------- K3 the manifest

def test_manifest_lists_every_public_name_and_keeps_every_used_name(man):
    assert A.check_manifest(man) == []
    live = A.live_public_names()
    for mod in ("sympy", "math", "itertools", "fractions"):
        for n in live[mod]:
            e = man.entries[f"{mod}.{n}"]
            assert e.status in {"keep", "drop"} and e.reason.strip()


def test_bucket_calls_are_kept_with_three_shapes(man):
    for name, bucket in [("sympy.factorint", "B3"), ("math.comb", "B4"), ("itertools.combinations", "B4"),
                         ("sympy.linsolve", "B2"), ("sympy.ntheory.modular.crt", "B3"), ("builtins.pow", "B3"),
                         (".limit_denominator", "B1"), ("sympy.Matrix", "B5")]:
        e = man.entries[name]
        assert (e.status, e.bucket, e.min_shapes) == ("keep", bucket, 3), e


def test_float_path_and_printing_are_dropped_with_their_group(man):
    for name, group in [("math.sqrt", "D-FLOAT"), ("sympy.nsimplify", "D-FLOAT"), (".from_float", "D-FLOAT"),
                        ("sympy.latex", "D-PRINT"), ("sympy.sympify", "D-NAMES"), ("fractions.Decimal", "D-IMPORT")]:
        e = man.entries[name]
        assert e.status == "drop" and e.reason.startswith(group + ":"), e


def test_check_manifest_names_a_missing_public_name(man, tmp_path):
    entries = [{"name": e.name, "status": e.status, "reason": e.reason, "bucket": e.bucket, "min_shapes": e.min_shapes}
               for e in man.entries.values() if e.name != "sympy.primorial"]
    probs = A.check_manifest(A.load_manifest(small_manifest(tmp_path, entries, man.groups)))
    assert probs == ["public name sympy.primorial has no manifest entry"]


def test_check_manifest_names_a_used_name_that_is_dropped(man, tmp_path):
    entries = [{"name": e.name, "status": e.status, "reason": e.reason, "bucket": e.bucket, "min_shapes": e.min_shapes}
               for e in man.entries.values()]
    for e in entries:
        if e["name"] == "sympy.solve":  # used by hundreds of records today
            e.update(status="drop", bucket="none", min_shapes=0, reason="D-NOBUCKET: test")
    probs = A.check_manifest(A.load_manifest(small_manifest(tmp_path, entries, man.groups)))
    assert len(probs) == 1 and probs[0].startswith("sympy.solve is used by the family files"), probs


@pytest.mark.parametrize("entry, err", [
    ({"name": "sympy.a", "status": "drop", "reason": "D-X: r", "bucket": "B3", "min_shapes": 0}, "bucket none"),
    ({"name": "sympy.a", "status": "keep", "reason": "r", "bucket": "B3", "min_shapes": 0}, "at least 1"),
    ({"name": "sympy.a", "status": "drop", "reason": "no group", "bucket": "none", "min_shapes": 0}, "rule group"),
    ({"name": "sympy.a", "status": "maybe", "reason": "r", "bucket": "none", "min_shapes": 0}, "keep or drop"),
    ({"name": "sympy.a", "status": "keep", "reason": "r", "bucket": "B3"}, "keys are exactly"),
])
def test_schema_errors_raise(tmp_path, entry, err):
    with pytest.raises(A.ManifestError, match=err):
        A.load_manifest(small_manifest(tmp_path, [entry]))


# ---------------------------------------------------------------- what a program uses

def test_uses_resolve_the_longest_listed_prefix_and_members(man):
    body = ("import sympy\nprint(sympy.ntheory.modular.crt([3, 5], [2, 3]), sympy.S.Reals, sympy.Interval.open(1, 2), "
            "sympy.Matrix([[1]]).rref()[0].T, pow(2, 3, 5))")
    got = [(u.name, u.kind, u.call) for u in A.uses(body, man)]
    assert ("sympy.ntheory.modular.crt", "module", True) in got
    assert ("sympy.S.Reals", "module", False) in got
    assert ("sympy.Interval", "module", False) in got and (".open", "member", True) in got
    assert (".rref", "member", True) in got and (".T", "member", False) in got
    assert ("builtins.pow", "builtin", True) in got
    assert ("fractions.Fraction", "module", True) in [(u.name, u.kind, u.call) for u in A.uses("from fractions import Fraction\nprint(Fraction(1, 2))", man)]


# ---------------------------------------------------------------- K5 L94

def test_l94_passes_kept_names_and_names_dropped_or_unknown(man):
    assert A.l94_problems("import sympy\nprint(sympy.factorint(360))", man) == []
    assert A.l94_problems("import sympy\nx = sympy.symbols('x')\nprint((x ** 2).subs(x, 3))", man) == []
    p = A.l94_problems("import sympy\nprint(sympy.nsimplify(sympy.Rational(1, 3)))", man)
    assert len(p) == 1 and "sympy.nsimplify" in p[0] and "D-FLOAT" in p[0]
    p = A.l94_problems("import sympy\nprint(sympy.frobnicate(3))", man)
    assert len(p) == 1 and "not in the API manifest" in p[0]
    p = A.l94_problems("import sympy\nprint(sympy.Rational(1, 3).evalf())", man)
    assert len(p) == 1 and "`.evalf`" in p[0]
    assert A.l94_problems("import sympy\nprint(sympy.ntheory.modular.crt([3, 5], [2, 3]))", man) == []
    assert A.l94_problems("import sympy\nprint(sympy.ntheory.primetest.isprime(7))", man) != []  # sympy.ntheory is a dropped module


def _record(body: str) -> lint.Record:
    rec = lint.Record(Path("t.md"), 1, {"stage": "8.1", "tool": "python"}, "")
    rec.body = body
    return rec


def test_linter_reports_l94_on_a_record():
    rep = lint.Report()
    lint.lint_python_static(_record("import sympy\nprint(sympy.nsimplify(sympy.Rational(1, 3)))"), rep)
    assert [r for _, r, _ in rep.items if r == "L94"], rep.items
    rep = lint.Report()
    lint.lint_python_static(_record("import sympy\nprint(sympy.factorint(360))"), rep)
    assert not [r for _, r, _ in rep.items if r == "L94"], rep.items


def test_emitter_rejects_a_dropped_name_as_api_not_kept():
    lane = LS.parse_lane("t", 1, "stage: 8.1\nlane: x\ntool: python\ntype: int\n---\nimport sympy\nprint(sympy.acot(#q1))")
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane, "Compute the inverse cotangent of $5$.", "30")
    assert exc.value.code == "api_not_kept"
    ok = LS.parse_lane("t", 1, "stage: 8.1\nlane: x\ntool: python\ntype: int\n---\nimport sympy\nprint(sympy.prime(#q1))")
    assert E.emit(ok, "Compute the prime number $5$.", "11").body == "import sympy\nprint(sympy.prime(5))"
