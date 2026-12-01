"""The program shape and the API coverage gate (STYLE.md v2.4 §4.2, K4).

Contract under test: two draws of one program template have one shape (numbers,
signs, names and symbol letters are slots); a different program structure is
a different shape; a verdict label is part of the shape. `api_coverage.py`
counts distinct shapes per kept name over an admission snapshot and exits 1,
with a BELOW line, for each kept name under its `min_shapes`, and with a
NOTKEPT line for a name the manifest does not keep.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from olympiad_data.tool_records import api_surface as A

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/trace_design"))

import api_coverage  # noqa: E402


def test_two_draws_of_one_template_share_a_shape():
    a = "import sympy\nx = sympy.symbols('x')\nprint(sympy.solve(sympy.Eq(3 * x - 7, 20), x))"
    b = "import sympy\nr = sympy.symbols('r')\nprint(sympy.solve(sympy.Eq(12 * r - -4, 5), r))"
    assert A.program_shape(a) == A.program_shape(b) == (
        "import sympy\nn1 = sympy.symbols('n1')\nprint(sympy.solve(sympy.Eq(E, #), n1))")
    f1 = "from fractions import Fraction\nprint(Fraction('2.50') + Fraction(1, 4))"
    f2 = "from fractions import Fraction\nprint(Fraction('-13.125') + Fraction(7, 9))"
    assert A.program_shape(f1) == A.program_shape(f2)


def test_instance_literals_collapse_v31():
    """W-OPFIX (Q-PY audit `shape3`): a polynomial, a number constructor and a rational matrix are the instance."""
    f = ["import sympy\nx = sympy.symbols('x')\nprint(sympy.factor(x ** 2 + 5 * x + 6))",
         "import sympy\nt = sympy.symbols('t')\nprint(sympy.factor(3 * t ** 3 - 12 * t))",
         "import sympy\nx = sympy.symbols('x')\nprint(sympy.factor(-x ** 4 + 1))"]
    assert len({A.program_shape(b) for b in f}) == 1
    d = ["from decimal import Decimal\nprint(Decimal('2.50') + Decimal('1.2'))",
         "from decimal import Decimal\nprint(Decimal('2.50') * Decimal(3) - Decimal('1'))"]
    assert A.program_shape(d[0]) == A.program_shape(d[1]) == "from decimal import Decimal\nprint(E)"
    m = ["import sympy\nprint(sympy.Matrix([[sympy.Rational(1, 2), 3], [4, 5]]).charpoly())",
         "import sympy\nprint(sympy.Matrix([[1, -3], [4, 5]]).charpoly())"]
    assert A.program_shape(m[0]) == A.program_shape(m[1]) == "import sympy\nprint(sympy.Matrix(&).charpoly())"
    # an operator between calls is structure, not instance; and a name keeps its slot inside an expression
    assert A.program_shape("import math\nprint(math.gcd(4, 6) + 1)") != A.program_shape("import math\nprint(math.gcd(4, 6))")
    assert A.program_shape("a = 3\nb = 4\nprint(a + b, b)") != A.program_shape("a = 3\nb = 4\nprint(a + b, a)")


def test_a_different_structure_is_a_different_shape():
    base = "import sympy\nprint(sympy.factorint(360))"
    assert A.program_shape(base) != A.program_shape("import sympy\nprint(len(sympy.factorint(360)))")
    assert A.program_shape(base) != A.program_shape("import sympy\nprint(sympy.divisors(360))")
    # names in first-use order: a swapped use is a different program
    assert A.program_shape("import math\na = 3\nb = 4\nprint(math.gcd(a, b))") != A.program_shape(
        "import math\na = 3\nb = 4\nprint(math.gcd(b, a))")


def test_a_label_string_is_kept():
    yes = "import sympy\nprint('prime' if sympy.isprime(7) else 'composite')"
    other = "import sympy\nprint('odd prime' if sympy.isprime(7) else 'composite')"
    assert "'prime'" in A.program_shape(yes) and A.program_shape(yes) != A.program_shape(other)


def _snapshot(tmp_path: Path, bodies: list) -> Path:
    adm = tmp_path / "adm"
    (adm / "admitted").mkdir(parents=True)
    with open(adm / "admitted" / "16.1.jsonl", "w") as f:
        for i, body in enumerate(bodies):
            f.write(json.dumps({"stage": "16.1", "lane": "l", "seed": i + 1, "tool": "python", "body": body}) + "\n")
        f.write(json.dumps({"stage": "16.1", "lane": "l", "seed": 99, "tool": "lean", "body": "import Mathlib"}) + "\n")
    return adm


def _manifest(tmp_path: Path) -> Path:
    import yaml

    entries = [
        {"name": "sympy.factorint", "status": "keep", "reason": "B3", "bucket": "B3", "min_shapes": 3},
        {"name": "sympy.isprime", "status": "keep", "reason": "B3", "bucket": "B3", "min_shapes": 2},
        {"name": "sympy.nsimplify", "status": "drop", "reason": "D-FLOAT: float", "bucket": "none", "min_shapes": 0},
    ]
    p = tmp_path / "m.yaml"
    p.write_text(yaml.safe_dump({"sympy_version": __import__("sympy").__version__,
                                 "groups": {"D-FLOAT": "float"}, "entries": entries}))
    return p


FACTORINT_3 = [
    "import sympy\nprint(sympy.factorint(360))",
    "import sympy\nprint(sympy.factorint(84))",  # same shape as the first
    "import sympy\nprint(len(sympy.factorint(360)))",
    "import sympy\nprint(sorted(sympy.factorint(360)))",
]


def test_gate_passes_when_every_kept_name_reaches_min_shapes(tmp_path, capsys):
    isprime_2 = ["import sympy\nprint(sympy.isprime(7))", "import sympy\nprint(not sympy.isprime(7))"]
    rc = api_coverage.main([str(_snapshot(tmp_path, FACTORINT_3 + isprime_2)), "--manifest", str(_manifest(tmp_path))])
    out = capsys.readouterr().out
    assert rc == 0, out
    assert "CALL sympy.factorint shapes 3 records 4 stages 1" in out
    assert "CALL sympy.isprime shapes 2 records 2 stages 1" in out
    assert "BELOW" not in out


def test_gate_fails_with_below_under_min_shapes(tmp_path, capsys):
    rc = api_coverage.main([str(_snapshot(tmp_path, FACTORINT_3[:3] + ["import sympy\nprint(sympy.isprime(7))"])),
                            "--manifest", str(_manifest(tmp_path))])
    out = capsys.readouterr().out
    assert rc == 1
    assert "BELOW sympy.factorint shapes 2 < min_shapes 3" in out
    assert "BELOW sympy.isprime shapes 1 < min_shapes 2" in out


def test_gate_fails_on_a_name_the_manifest_does_not_keep(tmp_path, capsys):
    bodies = FACTORINT_3 + ["import sympy\nprint(sympy.isprime(7))", "import sympy\nprint(not sympy.isprime(7))",
                            "import sympy\nprint(sympy.nsimplify(sympy.factorint(4)[2]))"]
    rc = api_coverage.main([str(_snapshot(tmp_path, bodies)), "--manifest", str(_manifest(tmp_path))])
    out = capsys.readouterr().out
    assert rc == 1 and "NOTKEPT sympy.nsimplify records 1" in out


def test_check_manifest_prints_manifest_ok_for_the_repo_manifest(capsys):
    assert api_coverage.main(["--check-manifest"]) == 0
    assert capsys.readouterr().out.strip().splitlines()[-1].startswith("MANIFEST OK")


def test_bodies_mode_counts_honest_programs_by_group_and_skips_the_rest(tmp_path, capsys):
    """Spec 03 T-308: an op table's emitter output is not an admission snapshot. `--bodies` counts the
    shapes of the honest rows only (a program a design check failed does not count toward min_shapes),
    groups by op, and reports the skipped rows."""
    rows = [{"op": "factorint_op", "body": b} for b in FACTORINT_3[:3]]
    rows.append({"op": "factorint_op", "body": FACTORINT_3[3], "honest": False})  # the third shape, but dishonest
    rows += [{"op": "isprime_op", "body": "import sympy\nprint(sympy.isprime(7))"},
             {"op": "verdict_op", "body": "import sympy\nprint(not sympy.isprime(7))"}]
    src = tmp_path / "bodies.jsonl"
    src.write_text("".join(json.dumps(r) + "\n" for r in rows))
    rc = api_coverage.main(["--bodies", str(src), "--manifest", str(_manifest(tmp_path))])
    out = capsys.readouterr().out
    assert rc == 1, out
    assert "CALL sympy.factorint shapes 2 records 3 groups 1" in out
    assert "CALL sympy.isprime shapes 2 records 2 groups 2" in out
    assert "BELOW sympy.factorint shapes 2 < min_shapes 3" in out
    assert "SKIPPED factorint_op rows 1" in out and out.strip().splitlines()[-1].endswith("skipped 1")
