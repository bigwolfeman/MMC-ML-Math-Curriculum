"""The number-theory ops W-NT added for the band 8, 16 and 23 migration (Spec 03 T-603).

`is_square_residue` (8.1 `converse_residue` asks a yes/no claim; `square_mod_solvable` prints the solvability
labels), `square_of_class` (8.1 `negative_residue` writes no polynomial: "normalize the negative class r mod m, then
square it"), `normalize_homogeneous` (16.6 a x + b y = 0: `normalize_by_gcd` now steps aside at c = 0, N-45) and
`valuation_or_undefined` (16.19 mixes n = 0, "every power divides it", with n ≠ 0). The real-draw
cases judge the lane block of the family file itself (`family.load_family`), so the test reads the one home of
the lane, never a copy of it.
"""
from __future__ import annotations

import pytest
from op_draws import judge_every_variant, op_lane

from olympiad_data.tool_records.family import load_family
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.pyexec import PyExecutor

# (stage, lane, seeds): one seed per question template of the lane at seeds 1-400, and for 16.19 the n = 0 draws.
# The lanes of the new ops, and the lanes whose typing W-NT changed (8.3, 16.8, 16.10).
CASES = [
    ("8.1", "converse_residue", (5, 7, 13, 16)),
    ("8.1", "negative_residue", (9, 12, 50)),
    ("8.3", "controlled_gap_gcd", (7, 12, 13)),
    ("16.6", "zero_rhs_normalize", (9, 11, 12)),
    ("16.8", "exponential_diophantine_bound", (9, 12, 24)),
    ("16.10", "inverse_exists", (3, 14, 18, 21, 39, 49, 128)),
    ("16.10", "inverse_blocked", (7, 11, 12, 13, 61, 64, 83)),
    ("16.10", "linear_congruence_many", (19, 42, 53, 74, 95, 105, 136)),
    ("16.19", "valuation_or_undefined", (5, 6, 19, 20, 38, 42, 157)),
]


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


@pytest.fixture(scope="module")
def fam():
    return load_family()


@pytest.mark.parametrize("case", CASES, ids=[f"{c[0]}-{c[1]}" for c in CASES])
def test_the_family_op_lane_admits_every_variant_on_real_draws(drawer, ex, fam, case):
    stage, lane_name, seeds = case
    lane = fam.blocks[(stage, lane_name)]["python"]
    assert lane.is_op_lane, (stage, lane_name)
    for j in judge_every_variant(drawer, ex, lane, stage, lane_name, seeds):
        assert j.admitted, (j.seed, j.question, j.answer, j.variants)


def _programs(question: str, op_line: str, *lines: str) -> list:
    lane = op_lane("x.1", "pinned", *lines, f"op: {op_line}")
    return [c.filled.body for c in OC.fill_variants(lane, question)]


def test_is_square_residue_prints_yes_no_by_three_shapes():
    """P-1 (DESIGN-GUIDE): the yes/no claim, byte for byte the raw lane's program as the first shape."""
    q = "Test the converse question: does residue 7 occur as $x^2$ mod 8?"
    assert _programs(q, "is_square_residue(n1, n3)") == [
        "print('yes' if any((x ** 2 - 7) % 8 == 0 for x in range(8)) else 'no')",
        "import sympy\nprint('yes' if sympy.sqrt_mod(7, 8) is not None else 'no')",
        "import sympy\nprint('yes' if sympy.is_quad_residue(7, 8) else 'no')",
    ]


def test_square_mod_solvable_keeps_its_solvability_labels():
    """The shared emitter factory must not leak one op's labels into the other."""
    q = "Decide whether $x^2\\equiv 5\\pmod{7}$ has an integer solution."
    bodies = _programs(q, "square_mod_solvable(n2, n3)")
    assert bodies[0] == "print('solution exists' if any((x ** 2 - 5) % 7 == 0 for x in range(7)) else 'no solution')"
    assert all("'yes'" not in b for b in bodies)


def test_valuation_or_undefined_searches_below_n_and_steps_aside_at_zero():
    zero = "What is the largest k with 3^k dividing 0? Answer undefined if every power of 3 divides it."
    assert _programs(zero, "valuation_or_undefined(n1, n2)") == [
        "print(next((k for k in range(0) if 0 % 3 ** (k + 1) != 0), 'undefined'))",
        "print(next((k for k in range(0) if 0 // 3 ** k % 3 != 0), 'undefined'))",
    ]
    nonzero = "Find the 5-adic valuation v_5(1250); answer undefined when no finite valuation exists."
    assert _programs(nonzero, "valuation_or_undefined(n1, n3)") == [
        "import sympy\nprint(sympy.multiplicity(5, 1250))",
        "print(next((k for k in range(1250) if 1250 % 5 ** (k + 1) != 0), 'undefined'))",
        "print(next((k for k in range(1250) if 1250 // 5 ** k % 5 != 0), 'undefined'))",
    ]


def test_valuation_or_undefined_refuses_a_composite_base():
    q = "What is the largest k with 4^k dividing 64? Answer undefined if every power of 4 divides it."
    with pytest.raises(OC.CompileError):
        _programs(q, "valuation_or_undefined(n1, n2)")


def test_square_of_class_squares_the_written_class():
    q = "Normalize the negative class -3 mod 8, then square it."
    assert _programs(q, "square_of_class(n1, n2)") == [
        "print((-3) ** 2 % 8)", "print(pow(-3, 2, 8))", "print((-3 % 8) ** 2 % 8)"]


def test_normalize_homogeneous_never_divides_the_zero_side():
    q = "Normalize the homogeneous equation $495x+693y=0$."
    assert _programs(q, "normalize_homogeneous(n1, n2)") == [
        "import math\ng = math.gcd(495, 693)\nprint((495 // g, 693 // g))",
        "import sympy\ng = sympy.igcd(495, 693)\nprint((495 // g, 693 // g))",
        "from fractions import Fraction\nf = Fraction(495, 693)\nprint((f.numerator, f.denominator))",
    ]
    with pytest.raises(OC.CompileError):  # the three-coefficient form steps aside at c = 0 (N-45)
        _programs(q, "normalize_by_gcd(n1, n2, n3)")


def test_the_new_ops_are_registered_with_a_reference_by_another_route():
    for name in ("is_square_residue", "valuation_or_undefined", "square_of_class", "normalize_homogeneous"):
        op = R.lookup(name)
        assert op.module == "numtheory" and op.parity is not None and op.reference is not None
        assert len(op.python_emitters) >= 2


def _stdout(body: str) -> str:
    import contextlib
    import io

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(body, {})
    return buf.getvalue().strip()


def test_boundary_residue_binds_the_beside_coefficient_question(fam):
    """N-36: the §8 B-1 beside exemplar writes `$n^2+4n$`, one more number than the 8.1 draw; the lane's first
    op line reads it, so the class is 8 and the modulus 9 (the T-603 rerender printed `.subs(n, 9) % 4`)."""
    lane = fam.blocks[("8.1", "boundary_residue")]["python"]
    for q, want in (("Reduce $n^2+4n$ modulo 9 from the boundary class $n\\equiv 8$.", "6"),
                    ("Reduce $n^2+7n$ modulo 1,000 from the boundary class $n\\equiv 999$.", "994"),
                    ("Reduce $n^2+n$ modulo 9 from the boundary class $n\\equiv 8$.", "0"),
                    ("If $n \\equiv 99 \\pmod{100}$, find $n^2+n \\pmod{100}$.", "0")):
        bodies = [c.filled.body for c in OC.fill_variants(lane, q)]
        assert bodies and all(_stdout(b) == want for b in bodies), (q, bodies)


def test_gcd_on_class_writes_one_period_of_the_class():
    """strategy.md §9 F-1 (W-OPFIX 2026-11-07): the gcds over one period of n ≡ r (mod m), every given written
    (the v1 representative form `math.gcd(1 + 96, 1 + 99)` dropped the modulus); r = 0 stays as the range start."""
    q = "Find the fixed gcd of $n+96$ and $n+99$ when $n \\equiv 1 \\pmod{3}$."
    assert _programs(q, "gcd_on_class(n1, n2, n3, n4)")[0] == (
        "import math\ng, = {math.gcd(n + 96, n + 99) for n in range(1, 3 * (99 - 96), 3)}\nprint(g)")
    q0 = "Accept or reject gcd 2 for $n+87$ and $n+95$ when $n \\equiv 0 \\pmod{8}$."
    assert _programs(q0, "gcd_on_class_is(n1, n2, n3, n4, n5)")[0] == (
        "import math\nprint('yes' if {math.gcd(n + 87, n + 95) for n in range(0, 8 * (95 - 87), 8)} == {2} else 'no')")
