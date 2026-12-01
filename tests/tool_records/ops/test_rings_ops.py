"""W-AA39: the Python ops of `ops/rings.py` (band 39 finite rings).

Parity (Spec 03 §3.3): every emitter of every op prints the same text, and that text equals the op's reference
oracle, which computes by another route (coefficient lists and schoolbook long division for the polynomial ops; the
multiplication table and repeated multiplication for the zero divisors and nilpotents). `OPS_PARITY_N=1000` is the
gate size. Each new op also has hand values, named refusals of the instances it does not describe, and the parity run has
two falsifications: a wrong emitter it must catch.
"""
from __future__ import annotations

import pytest

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import op_lane
from test_parity import N_INPUTS, diversity_bar, parity_failures, parity_run

MINE = sorted(op.name for op in R.all_ops() if op.module == "rings")


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def test_the_module_registers_its_ops():
    assert MINE == ["gf_poly_divmod", "gf_poly_irreducible", "gf_poly_sum_product", "gf_quotient_product",
                    "gf_quotient_product_linear", "zero_divisors_nilpotents", "zmod_group_hom_test", "zmod_ideal_test",
                    "zmod_ring_hom_test", "zmod_subgroup_test"]


@pytest.mark.parametrize("name", MINE)
def test_every_emitter_prints_the_same_and_the_reference(ex, name):
    op = R.lookup(name)
    failures, seen, _, n_questions = parity_run(op, ex)
    assert failures == [], failures[:3]
    assert max(seen) == len(op.python_emitters), (seen, len(op.python_emitters))
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions


# ---------------------------------------------------------------- hand values and refusals


def _lane(op_line: str, declare: str = ""):
    return op_lane("x.1", "t", *([f"declare: {declare}"] if declare else []), f"op: {op_line}")


def _reference(op_line: str, question: str, declare: str = "") -> str:
    op = R.lookup(op_line.split("(")[0])
    atoms = TR.transcribe(question, **_lane(op_line, declare).declarations())
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in LS.parse_op_line(op_line).refs()]
    return op.reference(*args)


@pytest.mark.parametrize("question,op_line,declare,want", [
    # Z_12: zero divisors 2, 3, 4, 6, 8, 9, 10; nilpotents the multiples of 6
    ("List the zero divisors and the nilpotents of the stated ring. Data: Z_12.", "zero_divisors_nilpotents(n1)", "",
     "({2, 3, 4, 6, 8, 9, 10}, {0, 6})"),
    # Z_7 is a field: no zero divisor, the one nilpotent 0
    ("List the zero divisors and the nilpotents of the stated ring. Data: Z_7.", "zero_divisors_nilpotents(n1)", "",
     "(EmptySet, {0})"),
    # over F_3: (2 + x + x²) + (1 + 2x) = x², (2 + x + x²)(1 + 2x) = 2x³ + 2x + 2
    ("Add and multiply the polynomials f and g (low-endian coeffs). Here F_3, f=(2,1,1), g=(1,2).",
     "gf_poly_sum_product(n1, d1, d2)", "letters=x", "(x**2, 2*x**3 + 2*x + 2)"),
    # over F_3: 2x + 2x² = (x + 2)(2x + 1) + 1
    ("Divide f by g (low-endian coeffs). Values: F_3, f=(0,2,2), g=(1,2).", "gf_poly_divmod(n1, d1, d2)", "letters=x",
     "(x + 2, 1)"),
    # in F_5[x]/(x² + 3): (4 + 4x)(2) = 8 + 8x = 3x + 3
    ("Multiply a and b in the stated quotient field (low-endian coeffs). Values: F_5[x]/(x^2+3), a=(4,4), b=(2,0).",
     "gf_quotient_product(n1, n2, n3, d1, d2)", "letters=x", "3*x + 3"),
    # in F_2[x]/(x² + x + 1): x·x = x² = x + 1
    ("Multiply a and b in the stated quotient field (low-endian coeffs). Values: F_2[x]/(x^2+x+1), a=(0,1), b=(0,1).",
     "gf_quotient_product_linear(n1, n2, n3, d1, d2)", "letters=x", "x + 1"),
    # W-GFIX39 (the yes/no ops of the maintainer's ruling 4, 2026-11-06)
    # {0,3} in Z_6 is 3Z_6, an ideal; {0,3} in Z_12 is not closed under 2·3 = 6
    ("Is S an ideal of the stated ring? Data: Z_6, S={0,3}.", "zmod_ideal_test(n1, d1)", "", "True"),
    ("Is S an ideal of the stated ring? Data: Z_12, S={0,3}.", "zmod_ideal_test(n1, d1)", "", "False"),
    # {0,4,8} is 4Z_12, a subgroup; {0,5} misses 5 + 5 = 10
    ("Is H a subgroup of the ambient group? Data: Z_12, H={0,4,8}.", "zmod_subgroup_test(n1, d1)", "", "True"),
    ("Is H a subgroup of the ambient group? Data: Z_12, H={0,5}.", "zmod_subgroup_test(n1, d1)", "", "False"),
    # over F_2: 1 + x + x² has no root (1, 1 + 1 + 1 = 1); 1 + x² = (1 + x)² has the root 1
    ("Is the polynomial f irreducible over the stated field (low-endian coeffs)? Data: F_2, f=(1,1,1).",
     "gf_poly_irreducible(n1, d1)", "letters=x", "True"),
    ("Is the polynomial f irreducible over the stated field (low-endian coeffs)? Data: F_2, f=(1,0,1).",
     "gf_poly_irreducible(n1, d1)", "letters=x", "False"),
    # over F_3: 2 + 2x + x³ has no root (2, 2 + 2 + 1 = 5 ≡ 2, 2 + 4 + 8 = 14 ≡ 2)
    ("Is the polynomial f irreducible over the stated field (low-endian coeffs)? Data: F_3, f=(2,2,0,1).",
     "gf_poly_irreducible(n1, d1)", "letters=x", "True"),
    # x mod 3 on Z_6 is a ring map; x ↦ 2x mod 3 is additive but 2·2 = 4 ≡ 1 ≠ 2 (f(1)² ≠ f(1))
    ("Is the stated map f a ring homomorphism? Data: f:Z_6→Z_3, f=[0,1,2,0,1,2].", "zmod_ring_hom_test(n1, n2, d1)",
     "", "True"),
    ("Is the stated map f a ring homomorphism? Data: f:Z_6→Z_3, f=[0,2,1,0,2,1].", "zmod_ring_hom_test(n1, n2, d1)",
     "", "False"),
    ("Is the stated map f a homomorphism? Data: f:Z_6→Z_3, f=[0,2,1,0,2,1].", "zmod_group_hom_test(n1, n2, d1)", "",
     "True"),
    # a transposition of two images breaks additivity: f(1) + f(1) = 2 ≠ f(2) = 1
    ("Is the stated map f a homomorphism? Data: f:Z_6→Z_3, f=[0,2,1,0,1,2].", "zmod_group_hom_test(n1, n2, d1)", "",
     "False"),
])
def test_references_and_programs_agree_with_hand_values(ex, question, op_line, declare, want):
    assert _reference(op_line, question, declare) == want
    bodies = [c.filled.body for c in OC.fill_variants(_lane(op_line, declare), question)]
    assert bodies and [r.out for r in ex.run_many(bodies)] == [want + "\n"] * len(bodies)


@pytest.mark.parametrize("question,op_line,declare", [
    # F_4 is no prime field
    ("Add and multiply the polynomials f and g (low-endian coeffs). Here F_4, f=(1,1), g=(1,2).",
     "gf_poly_sum_product(n1, d1, d2)", "letters=x"),
    # a coefficient 3 is not a representative of F_3
    ("Add and multiply the polynomials f and g (low-endian coeffs). Here F_3, f=(1,3), g=(1,2).",
     "gf_poly_sum_product(n1, d1, d2)", "letters=x"),
    # division by the zero polynomial
    ("Divide f by g (low-endian coeffs). Values: F_3, f=(0,2,2), g=(0,0).", "gf_poly_divmod(n1, d1, d2)", "letters=x"),
    # x² + 1 is reducible over F_5 (2² + 1 = 5): the quotient is not a field
    ("Multiply a and b in the stated quotient field (low-endian coeffs). Values: F_5[x]/(x^2+1), a=(1,1), b=(2,0).",
     "gf_quotient_product(n1, n2, n3, d1, d2)", "letters=x"),
    # an element of degree 2 is not a reduced representative modulo a quadratic
    ("Multiply a and b in the stated quotient field (low-endian coeffs). Values: F_5[x]/(x^2+3), a=(1,1,1), b=(2,0).",
     "gf_quotient_product(n1, n2, n3, d1, d2)", "letters=x"),
    # Z_1 has no nonzero element
    ("List the zero divisors and the nilpotents of the stated ring. Data: Z_1.", "zero_divisors_nilpotents(n1)", ""),
    # W-GFIX39: a residue outside Z_n, an element listed twice, a list where the question writes a set
    ("Is S an ideal of the stated ring? Data: Z_6, S={0,6}.", "zmod_ideal_test(n1, d1)", ""),
    ("Is H a subgroup of the ambient group? Data: Z_6, H={0,3,3}.", "zmod_subgroup_test(n1, d1)", ""),
    # degree 4: no root does not decide irreducibility ((x² + x + 1)² over F_2)
    ("Is the polynomial f irreducible over the stated field (low-endian coeffs)? Data: F_2, f=(1,0,1,0,1).",
     "gf_poly_irreducible(n1, d1)", "letters=x"),
    # a zero lead coefficient: the degree the tuple writes is not the polynomial's
    ("Is the polynomial f irreducible over the stated field (low-endian coeffs)? Data: F_3, f=(1,1,0).",
     "gf_poly_irreducible(n1, d1)", "letters=x"),
    # five images for Z_6, and an image outside Z_3
    ("Is the stated map f a homomorphism? Data: f:Z_6→Z_3, f=[0,1,2,0,1].", "zmod_group_hom_test(n1, n2, d1)", ""),
    ("Is the stated map f a ring homomorphism? Data: f:Z_6→Z_3, f=[0,1,2,0,1,3].", "zmod_ring_hom_test(n1, n2, d1)",
     ""),
])
def test_refusals_are_named(question, op_line, declare):
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(_lane(op_line, declare), question)
    assert exc.value.code == "no_emitter", exc.value


# ---------------------------------------------------------------- falsification of the parity run

def _variant(base: str, name: str, emitters: tuple) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, emitters, good.comparator, good.why, good.words, parity,
                good.reference, module="rings_test", fresh=good.fresh)


def test_parity_catches_the_symmetric_remainder(ex):
    """Falsification: `sympy.rem` without `symmetric=False` prints x - 1 for x + 2 over F_3, which the
    coefficient-list oracle refuses."""
    def symmetric(p, e, c, a, b, x):
        prog = R.lookup("gf_quotient_product").python_emitters[0].build(p, e, c, a, b, x)
        return R.Prog(prog.lines, prog.result.replace(", symmetric=False", ""))
    try:
        R.register(lambda: _variant("gf_quotient_product", "gf_quotient_product_broken",
                                    (R.Emitter("symmetric", symmetric),)))
        failures, _, _ = parity_failures(R.lookup("gf_quotient_product_broken"), ex, n=40)
        assert any("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("gf_quotient_product_broken")


def test_parity_catches_a_zero_divisor_set_with_zero(ex):
    """Falsification: counting 0 as a zero divisor makes the definitions emitter disagree with the gcd emitter."""
    def with_zero(n):
        prog = R.lookup("zero_divisors_nilpotents").python_emitters[0].build(n)
        return R.Prog(prog.lines, prog.result.replace("if a != 0 and any", "if any"))
    try:
        R.register(lambda: _variant("zero_divisors_nilpotents", "zero_divisors_nilpotents_broken",
                                    R.lookup("zero_divisors_nilpotents").python_emitters[1:] +
                                    (R.Emitter("with zero", with_zero),)))
        failures, _, _ = parity_failures(R.lookup("zero_divisors_nilpotents_broken"), ex, n=20)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("zero_divisors_nilpotents_broken")


def test_parity_catches_an_ideal_test_that_steps_by_the_least_element(ex):
    """Falsification (W-GFIX39): stepping by the least nonzero element of S in place of gcd(n, S) calls {0, 4} an
    ideal of Z_6 (it is not closed under 4 + 4 = 2)."""
    def wrong_step(n, s):
        prog = R.lookup("zmod_ideal_test").python_emitters[1].build(n, s)
        name = prog.lines[0].split(" = ")[0]
        return R.Prog(prog.lines, R.expr(f"{name} == set(range(0, {n.py}, min({name} - {{0}}, default={n.py})))"))
    try:
        R.register(lambda: _variant("zmod_ideal_test", "zmod_ideal_test_broken",
                                    R.lookup("zmod_ideal_test").python_emitters[:1] +
                                    (R.Emitter("least nonzero element as the step", wrong_step),)))
        failures, _, _ = parity_failures(R.lookup("zmod_ideal_test_broken"), ex, n=60)
        assert any("emitters disagree" in f[2] or "reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("zmod_ideal_test_broken")


def test_parity_catches_a_root_test_that_skips_zero(ex):
    """Falsification (W-GFIX39): testing the roots 1 … p − 1 only calls x² + x (root 0) irreducible."""
    def skip_zero(p, f, x):
        prog = R.lookup("gf_poly_irreducible").python_emitters[1].build(p, f, x)
        return R.Prog(prog.lines, prog.result.replace("in range(", "in range(1, "))
    try:
        R.register(lambda: _variant("gf_poly_irreducible", "gf_poly_irreducible_broken",
                                    R.lookup("gf_poly_irreducible").python_emitters[:1] +
                                    (R.Emitter("roots 1 … p − 1", skip_zero),)))
        failures, _, _ = parity_failures(R.lookup("gf_poly_irreducible_broken"), ex, n=80)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("gf_poly_irreducible_broken")


def test_parity_catches_a_ring_hom_test_without_the_idempotent(ex):
    """Falsification (W-GFIX39): the generator theorem without f(1)² = f(1) is the group test, and calls
    x ↦ 2x mod 3 a ring homomorphism."""
    def no_idempotent(n, d, f):
        prog = R.lookup("zmod_ring_hom_test").python_emitters[2].build(n, d, f)
        return R.Prog(prog.lines, prog.result.split(" and f[1] * f[1]")[0])
    try:
        R.register(lambda: _variant("zmod_ring_hom_test", "zmod_ring_hom_test_broken",
                                    R.lookup("zmod_ring_hom_test").python_emitters[:2] +
                                    (R.Emitter("no idempotent", no_idempotent),)))
        failures, _, _ = parity_failures(R.lookup("zmod_ring_hom_test_broken"), ex, n=80)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("zmod_ring_hom_test_broken")


def test_parity_catches_a_subgroup_test_that_trusts_zero(ex):
    """Falsification (W-GFIX39): a subgroup test that checks 0 ∈ H and membership alone calls {0, k} a subgroup
    of Z_n when k + k ∉ {0, k}."""
    def zero_only(n, s):
        prog = R.lookup("zmod_subgroup_test").python_emitters[0].build(n, s)
        name = prog.lines[0].split(" = ")[0]
        return R.Prog(prog.lines, R.expr(f"0 in {name} and all(a % {n.py} in {name} for a in {name})"))
    try:
        R.register(lambda: _variant("zmod_subgroup_test", "zmod_subgroup_test_broken",
                                    R.lookup("zmod_subgroup_test").python_emitters[1:] +
                                    (R.Emitter("0 in H", zero_only),)))
        failures, _, _ = parity_failures(R.lookup("zmod_subgroup_test_broken"), ex, n=40)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("zmod_subgroup_test_broken")
