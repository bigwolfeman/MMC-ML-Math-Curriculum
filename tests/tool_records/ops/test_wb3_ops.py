"""W-B3 (Spec 03, bands 16 and 23): the Python halves of the dual lanes of B3 pass 3 and the API-map hosts.

The real-draw admission of every op is in test_numtheory_ops.py (`CASES`), parity in test_parity_arith_nt.py. This
file pins each new op's program shapes on one real question, and holds the checks that decide which shapes
apply: each test fails when its check breaks.
"""
from __future__ import annotations

import pytest
from op_draws import judge_every_variant, op_lane
from test_numtheory_ops import lane_of
from test_parity_arith_nt import _with_extra_emitter
from test_parity import parity_failures

from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import numtheory
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.pyexec import PyExecutor


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def _programs(question: str, *lines: str) -> list:
    lane = op_lane("x.1", "pinned", *(f"op: {ln}" for ln in lines))
    return [c.filled.body for c in OC.fill_variants(lane, question)]


# ---------------------------------------------------------------- pinned shapes (real questions of seeds 1-400)


def test_euler_residue_gates_then_computes():
    q = "Select the legal Euler/Fermat/Wilson move for base=2, exponent=99, modulus=24 and compute or reject it."
    gate = "if math.gcd(2, 24) == 1 else 'Euler invalid')"
    assert _programs(q, "euler_residue(n1, n2, n3)") == [
        f"import math\nprint(pow(2, 99, 24) {gate}",
        f"import math\nprint(2 ** 99 % 24 {gate}",
        f"import math\nimport sympy\nprint(sympy.Mod(2 ** 99, 24) {gate}",
    ]


def test_euler_residue_builds_no_power_past_ten_to_the_fifth():
    """`b ** e % m` builds b^e first; an exponent over 10^5 keeps the two shapes that never build it."""
    q = "Select the legal Euler/Fermat/Wilson move for base=2, exponent=100001, modulus=9 and compute or reject it."
    progs = _programs(q, "euler_residue(n1, n2, n3)")
    assert len(progs) == 2 and all("2 ** 100001 % 9" not in p for p in progs), progs


def test_phi_tau_sigma_product_binds_the_product_once():
    q = "Use coprime multiplicativity to compute phi, tau, sigma for 25*36."
    assert _programs(q, "phi_tau_sigma_product(n1, n2)") == [
        "import sympy\nn = 25 * 36\nprint((sympy.totient(n), sympy.divisor_count(n), sympy.divisor_sigma(n)))",
        "import sympy\nn = 25 * 36\nd = sympy.divisors(n)\nprint((sympy.totient(n), len(d), sum(d)))",
        "import math\nimport sympy\nn = 25 * 36\nd = sympy.divisors(n)\n"
        "print((sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1), len(d), sum(d)))",
    ]


def test_phi_tau_sigma_product_reads_a_comma_pair_as_two_numbers(drawer, ex):
    """16.12 seed 13 writes `gcd(25,36)`: the transcriber reads 25 and 36, not 25,036 (the answer is 25 * 36's)."""
    j, = judge_every_variant(drawer, ex, lane_of("16.12", "coprime_product"), "16.12", "coprime_product", (13,))
    assert "gcd(25,36)" in j.question and j.admitted, j
    assert all("n = 25 * 36" in body for body, _, _ in j.variants), j.variants


def test_pell_first_or_none_answers_a_square_d_by_the_label():
    convergents = ("import sympy\nprint(next(((sympy.numer(c), sympy.denom(c)) for c in sympy.continued_fraction_convergents("
                   "sympy.continued_fraction_periodic(0, 1, {d})) if sympy.numer(c) ** 2 - {d} * sympy.denom(c) ** 2 == 1), "
                   "'no solution'))")
    q = "Find the fundamental (smallest positive) solution of x^2-{d}y^2=1, or answer no solution."
    for d in (144, 579):
        progs = _programs(q.format(d=d), "pell_first_or_none(n2)")
        assert progs[0] == convergents.format(d=d) and len(progs) == 3, progs
        assert all(f"math.isqrt({d}) ** 2 == {d}" in p for p in progs[1:]), progs


def test_two_square_pairs_shapes():
    """The set of pairs, or the label the question names when there is none (W-OPFIX 2026-11-07: v1 printed
    `EmptySet` though the question says "answer no solution")."""
    q = "Find all pairs of integers 0 <= x <= y with x^2+y^2=185, or answer no solution."
    tail = "\nprint(S if S else 'no solution')"
    assert _programs(q, "two_square_pairs(n4)") == [
        "import itertools\nimport math\nimport sympy\nS = sympy.FiniteSet(*((x, y) for x, y in "
        "itertools.combinations_with_replacement(range(math.isqrt(185) + 1), 2) if x ** 2 + y ** 2 == 185))" + tail,
        "import math\nimport sympy\nS = sympy.FiniteSet(*((x, y) for y in range(math.isqrt(185) + 1) "
        "for x in range(y + 1) if x ** 2 + y ** 2 == 185))" + tail,
        "import math\nimport sympy\nS = sympy.FiniteSet(*((x, math.isqrt(185 - x ** 2)) for x in "
        "range(math.isqrt(185 // 2) + 1) if math.isqrt(185 - x ** 2) ** 2 == 185 - x ** 2))" + tail,
    ]


def test_zero_term_square_writes_the_zero_the_question_names():
    qx = "Is x^2+y^2=11,236 solvable in natural numbers with y=0? Answer (x, y), or no solution."
    qy = "In x^2+y^2=7,569, set x=0. Which natural number y solves it? Answer (x, y), or no solution."
    lines = ("search('y=0', q) => zero_term_square_x(n3)", "zero_term_square_y(n3)")
    assert _programs(qx, *lines) == [
        "import math\nr = math.isqrt(11236)\nprint((r, 0) if r ** 2 == 11236 else 'no solution')",
        "import sympy\nr, exact = sympy.integer_nthroot(11236, 2)\nprint((r, 0) if exact else 'no solution')",
    ]
    assert _programs(qy, *lines) == [
        "import math\nr = math.isqrt(7569)\nprint((0, r) if r ** 2 == 7569 else 'no solution')",
        "import sympy\nr, exact = sympy.integer_nthroot(7569, 2)\nprint((0, r) if exact else 'no solution')",
    ]


def test_blocking_prime_shapes_and_the_one_prime_guard():
    q = "Show n={n} fails the two-square test and report the blocking 3-mod-4 prime factor."
    assert _programs(q.format(n="161,051"), "blocking_prime(n1, n2, n3)") == [
        "import sympy\nf = sympy.factorint(161051)\nprint(next(p for p in f if p % 4 == 3 and f[p] % 2 == 1))",
        "import sympy\nprint(next(p for p in sympy.primefactors(161051) if p % 4 == 3 and "
        "sympy.multiplicity(p, 161051) % 2 == 1))",
    ]
    # 21 = 3 · 7 has two blocking primes: "the blocking prime" names none of them, so no shape applies
    with pytest.raises(OC.CompileError) as err:
        _programs(q.format(n="21"), "blocking_prime(n1, n2, n3)")
    assert "2 blocking primes" in str(err.value)


def test_power_order_shapes():
    q = "Find the least positive integer e with 2^8 ∣ 35^e − 1."
    assert _programs(q, "power_order_mod_two_power(n1, n2, n3)") == [
        "import sympy\nprint(sympy.n_order(35, 2 ** 8))",
        "import itertools\nprint(next(e for e in itertools.count(1) if (35 ** e - 1) % 2 ** 8 == 0))",
        "import itertools\nprint(next(e for e in itertools.count(1) if pow(35, e, 2 ** 8) == 1))",
    ]


def test_pell_residues_binds_the_solution_once():
    q = "The smallest positive solution of x^2 − 34y^2 = 1 is (x, y). Compute (x mod 13, y mod 13)."
    progs = _programs(q, "pell_residues(n2, n6)")
    assert len(progs) == 3 and all(p.endswith("print((x % 13, y % 13))") for p in progs), progs
    assert "sympy.continued_fraction_periodic(0, 1, 34)" in progs[0]


def test_pell_residues_refuses_a_square_d():
    """A square D has no positive solution, so the pair the question asks for does not exist: no shape applies."""
    q = "The smallest positive solution of x^2 − 36y^2 = 1 is (x, y). Compute (x mod 13, y mod 13)."
    with pytest.raises(OC.CompileError):
        _programs(q, "pell_residues(n2, n6)")


# ---------------------------------------------------------------- the API-map emitters on shared ops


def test_gcdex_solves_only_a_written_linear_congruence(drawer, ex):
    """The gcdex shape applies to `a x ≡ b (mod m)` only: 8.5's divisibility forms keep their two variants
    (search, gcd lift; a5a25a8), so their draw keys pick the same programs as before (band 8's rows stay
    byte-identical)."""
    for stage, lane, seeds, k in (("8.5", "linear_factor_constraint", (2, 6, 10, 37), 2),
                                  ("8.5", "zero_boundary_constraint", (1, 3, 4, 21), 2),
                                  ("16.10", "inverse_exists", (1, 2, 3, 4), 4)):
        for j in judge_every_variant(drawer, ex, lane_of(stage, lane), stage, lane, seeds):
            assert j.admitted and len(j.variants) == k, (stage, j.seed, [v[0] for v in j.variants])
            assert (k == 4) == any("sympy.gcdex(" in v[0] for v in j.variants), (stage, j.seed)


def test_quadratic_congruence_is_the_fourth_square_root_shape():
    q = "Solve $x^2 \\equiv 10 \\pmod{11}$, or show it has no solution."
    progs = _programs(q, "square_roots_mod(m1, n3)")
    assert progs[-1] == ("import sympy\nS = sympy.FiniteSet(*sympy.quadratic_congruence(1, 0, -10, 11))\n"
                         "print(S if S else 'no solution')"), progs
    q0 = "Find every $x$ with $x^2 \\equiv 0 \\pmod{4}$, or show the congruence is unsolvable."
    assert "sympy.quadratic_congruence(1, 0, 0, 4))\n" in _programs(q0, "square_roots_mod(m2, n3)")[-1]


def test_square_residue_table_adds_the_library_table_and_legendre_for_an_odd_prime():
    prime = _programs("List all square residues modulo 7.", "square_residue_table(n1)")
    composite = _programs("List all square residues modulo 8.", "square_residue_table(n1)")
    assert prime[4:] == ["import sympy\nprint(sympy.FiniteSet(*sympy.quadratic_residues(7)))",
                         "import sympy\nprint(sympy.FiniteSet(*(r for r in range(7) if sympy.legendre_symbol(r, 7) != -1)))"]
    assert len(prime) == 6 and len(composite) == 5 and "legendre_symbol" not in "".join(composite), composite
    # the first four are band 8's `square_residues` shapes, unchanged
    assert prime[:4] == _programs("List the square residues modulo 7.", "square_residues(n1)")


def test_square_mod_verdict_adds_nthpow_and_legendre_for_an_odd_prime():
    q = "Is there an integer x with x^2 ≡ {a} (mod {m})? Answer solution exists or no solution."
    prime, composite = _programs(q.format(a=7, m=23), "square_mod_verdict(n2, n3)"), \
        _programs(q.format(a=7, m=24), "square_mod_verdict(n2, n3)")
    assert prime[3:] == [
        "import sympy\nprint('solution exists' if sympy.is_nthpow_residue(7, 2, 23) else 'no solution')",
        "import sympy\nprint('solution exists' if sympy.legendre_symbol(7, 23) != -1 else 'no solution')"]
    assert len(composite) == 4 and "legendre_symbol" not in "".join(composite), composite
    assert prime[:3] == _programs(q.format(a=7, m=23), "square_mod_solvable(n2, n3)")


def test_compile_reads_an_underscore_tuple_component_as_unread():
    """STYLE §4.3 / L28 (v2.1 item h): `_` is a tuple component the program does not read. The compiler's
    statement check agrees with the linter: never read, may repeat; a single `_ = ...` is still dead."""
    assert OC.statement_problems(("s, _, g = sympy.gcdex(a, m)",), "s % g") == []
    assert OC.statement_problems(("s, _, g = f(1)", "t, _, h = f(2)"), "s + g + t + h") == []
    assert OC.statement_problems(("_ = f(1)",), "1") != []


# ---------------------------------------------------------------- the parity harness catches a wrong shape


def test_parity_catches_a_two_square_search_that_drops_x_equal_y(ex):
    """A strict x < y search loses 2 · 7^2 = 98 = 7^2 + 7^2; the parity run must flag it against the others."""
    def strict(n):
        numtheory._bounded(n)
        return R.Prog((), R.expr(f"{{(x, y) for y in range(math.isqrt({n.py}) + 1) for x in range(y) "
                                 f"if x ** 2 + y ** 2 == {n.py}}}"), consumed=("0",))
    try:
        R.register(lambda: _with_extra_emitter("two_square_pairs", "two_square_pairs_strict", R.Emitter("x < y", strict)))
        failures, _, _ = parity_failures(R.lookup("two_square_pairs_strict"), ex, n=200)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("two_square_pairs_strict")
