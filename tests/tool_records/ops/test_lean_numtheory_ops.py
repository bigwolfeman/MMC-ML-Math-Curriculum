"""Spec 03 T-608 (W-L2): the Lean ops of bands 16 and 23 (`ops/lean_numtheory.py`).

`fixtures/lean_numtheory_pins.json` holds one draw per (lane block, op line, outcome) of the band-16/23 Lean op
lanes, seeds 1-400, from the parity run against the template lanes (`ignored/spec03/w-l2/parity/parity1623.py`,
kernel on the 3070), and, for the ops only the `beside` lanes use (no admitted row), one `beside` record of the
family files (`source: beside`), whose template body is the same record at HEAD 4e7a01c. Every pinned body is the template lane's body for the same draw, except the named fixes of the
module docstring (F-2: the Pell search names `k`, and is left out when y0 = 1; F-9: 16.25 drops the restating
`have`): `template_body` holds the template's body there.

The decision tests compare each op's decision and value with a route through sympy or a plain search, never with
the op's own helper. The value tests check that every op refuses a guess the question's numbers do not give, so a
false statement never reaches the kernel.
"""
from __future__ import annotations

import json
import random
from dataclasses import replace
from math import gcd, lcm
from pathlib import Path

import pytest
import sympy
from sympy.ntheory import factorint, multiplicity, n_order
from sympy.ntheory.primetest import is_square
from sympy.solvers.diophantine.diophantine import diop_DN

from olympiad_data.core.record_format import lean_answer_marks
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import lean_numtheory as N
from olympiad_data.tool_records.ops import lean_proof as P
from olympiad_data.tool_records.ops import transcribe as T

PIN_FILE = Path(__file__).parent / "fixtures" / "lean_numtheory_pins.json"
PINS = json.loads(PIN_FILE.read_text()) if PIN_FILE.is_file() else []
FIXED = {"pell_first": "F-2", "pell_fundamental_solution": "F-2", "pell_next": "F-2", "pell_residues": "F-2",
         "zero_term_square_x": "F-9", "zero_term_square_y": "F-9"}
# (op, outcome) no admitted draw of seeds 1-400 reaches; each is kernel-checked on a written question, with a broken
# variant that fails, in ignored/spec03/w-l2/parity/leantry1623.json
UNREACHED = {("crt_system_n", "no solution")}


def _numbers(*vals) -> list:
    """The `nN` atoms of a question that writes `vals` in order."""
    atoms = T.transcribe("Values " + " and ".join(str(v) for v in vals) + ".")
    return [atoms.ref(f"n{k}") for k in range(1, len(vals) + 1)]


def _lits(*vals) -> list:
    return [LL.Lit(str(v)) for v in vals]


def _build(op: str, args, outcome=None, value=None):
    if op in P.VERDICTS:
        return P.VERDICTS[op].build(args, outcome, value or [])
    return LL.LEAN_OPS[op].build(args, value)


def _code(fn) -> str:
    with pytest.raises(LL.LeanOpError) as exc:
        fn()
    return exc.value.code


# ---------------------------------------------------------------- the pinned records

def _pin_value(pin):
    op = LL.LEAN_OPS[pin["op"]]
    if pin["op"] in P.VERDICTS or op.comparator is LL.LANE_TYPED:
        return [LL.Lit(h) for h in pin["holes"]]
    return pin["value"] if op.comparator != "tuple" else tuple(pin["value"])


def _pin_build(pin):
    atoms = T.transcribe(pin["question"])
    args = [atoms.ref(r) for r in pin["refs"]]
    return _build(pin["op"], args, pin["outcome"], _pin_value(pin))


def _marks(built):
    st = built.statement
    body = st.body(list(built.proof))
    alts = [replace(o, holes=tuple(f"v{k}" for k in range(1, len(o.holes) + 1))).signature for _, o in built.others]
    holes = [(int(h[0]), int(h[1]), int(h[2])) for h in st.match.holes]
    return lean_answer_marks(body, st.kind, st.signature, holes=holes, alternatives=alts)


@pytest.mark.parametrize("pin", PINS, ids=[f"{p['stage']}-{p['lane']}-{p['op']}-{p['outcome']}" for p in PINS])
def test_every_op_writes_its_pinned_record(pin):
    built = _pin_build(pin)
    st = built.statement
    assert st.kind == LS.outcome_kind(pin["outcome"])
    body = st.body(list(built.proof))
    assert body == pin["body"]
    op = E.LeanOp(st, dict(built.others), {k: tuple(v) for k, v in built.refutes}, built.witness,
                  built.uniqueness_proof)
    extra, names = E.lean_op_theorems(op)
    assert (extra, list(names)) == (pin["extra"], pin["names"])
    marks = _marks(built)
    assert marks.rule == pin["rule"]
    assert [body[a:b] for a, b in marks.spans] == pin["spans"]


def test_the_pins_cover_every_op_of_the_module_and_every_outcome_of_its_verdict_ops():
    assert PINS, f"{PIN_FILE.name} is missing"
    ops = {n for n, o in LL.LEAN_OPS.items() if o.build.__module__ == N.__name__}
    assert {p["op"] for p in PINS} == ops
    for name in (n for n in ops if n in P.VERDICTS):
        got = {p["outcome"] for p in PINS if p["op"] == name} | {o for n, o in UNREACHED if n == name}
        assert got == set(P.VERDICTS[name].outcomes), name
    assert not {(p["op"], p["outcome"]) for p in PINS} & UNREACHED, "a pinned outcome is listed as unreached"


def test_the_unreached_no_solution_of_the_n_surface_introduces_n():
    """16.9 `Merge the`: no admitted draw of seeds 1-400 has no solution; the statement names `n`, so the proof
    introduces `n` (the template wrote `intro x` on both surfaces)."""
    built = _build("crt_system_n", _numbers(1, 4, 2, 6), N._NO_SOLUTION, [])
    assert built.statement.signature == "theorem t : ∀ n : ℕ, n % 4 = 1 ∧ n % 6 = 2 ↔ False := by"
    assert built.proof == ("intro n", "exact iff_false_intro (by omega)")


def test_every_pin_body_is_the_template_body_except_the_named_fixes():
    for p in PINS:
        fixed = p["op"] in FIXED and not (p["op"] == "pell_first" and p["outcome"] != LS.VALUE_OUTCOME)
        assert (p["body"] == p["template_body"]) == (not fixed), (p["op"], p["outcome"], p["seed"])


def test_f2_the_pell_search_names_k_and_is_left_out_when_y0_is_1():
    pins = [p for p in PINS if p["op"] in ("pell_first", "pell_next", "pell_residues", "pell_fundamental_solution")
            and p["outcome"] == LS.VALUE_OUTCOME]
    assert {p["op"] for p in pins} == {"pell_first", "pell_next", "pell_residues", "pell_fundamental_solution"}
    for p in pins:
        assert "∀ y <" not in p["body"] and "∀ y <" in p["template_body"], (p["op"], p["seed"])
    residues = _build("pell_residues", _numbers(3, 5), LS.VALUE_OUTCOME, (2, 1))
    assert residues.proof == ("refine ⟨2, 1, ⟨by norm_num, ?_⟩, by decide +kernel⟩", "rintro ⟨x, y⟩ ⟨h1, h2⟩",
                              "exact ⟨by nlinarith, h1⟩")
    built = _build("pell_first", _numbers(3), LS.VALUE_OUTCOME, _lits(2, 1))
    assert built.proof == ("refine ⟨by norm_num, ?_⟩", "rintro ⟨x, y⟩ ⟨h1, h2⟩", "exact ⟨by nlinarith, h1⟩")


def test_f9_the_zero_term_proof_restates_nothing():
    for p in (p for p in PINS if p["op"].startswith("zero_term_square")):
        assert ":= h1" in p["template_body"] and ":= h1" not in p["body"]


# ---------------------------------------------------------------- decisions, against another route

def _crt_oracle(pairs):
    big = lcm(*(m for _, m in pairs))
    sols = [x for x in range(big) if all(x % m == r for r, m in pairs)]
    if not sols:
        return None
    period = next(d for d in range(1, big + 1) if big % d == 0 and all((s + d) % big in sols for s in sols))
    return sols[0], period


def test_crt_systems_merge_or_fail_like_a_search():
    rng = random.Random(7)
    seen = set()
    for _ in range(400):
        pairs = [(lambda m: (rng.randrange(m), m))(rng.randint(2, 21)) for _ in range(rng.choice((2, 3)))]
        want = _crt_oracle(pairs)
        assert N.crt_system(pairs) == want, pairs
        outcome = LS.VALUE_OUTCOME if want else N._NO_SOLUTION
        seen.add(outcome)
        args = _numbers(*[v for p in pairs for v in p])
        value = _lits(*want) if want else []
        built = _build("crt_system", args, outcome, value)
        assert built.statement.kind == LS.outcome_kind(outcome)
        other = N._NO_SOLUTION if want else LS.VALUE_OUTCOME
        assert _code(lambda: _build("crt_system", args, other, _lits(0, 1) if other == LS.VALUE_OUTCOME else [])) \
            == "verdict_disagrees"
        if want:
            assert _code(lambda: _build("crt_system", args, outcome, _lits(want[0], want[1] * 2))) == "value_disagrees"
    assert seen == {LS.VALUE_OUTCOME, N._NO_SOLUTION}


@pytest.mark.parametrize("b, e, m", [(3, 100, 35), (6, 17, 21), (7, 12, 7), (10, 5, 12), (2, 9, 9)])
def test_euler_is_legal_exactly_when_base_and_modulus_are_coprime(b, e, m):
    args = _numbers(b, e, m)
    if sympy.gcd(b, m) == 1:
        built = _build("euler_residue", args, LS.VALUE_OUTCOME, _lits(pow(b, e, m)))
        assert built.statement.holes == (str(pow(b, e, m)),)
        assert _code(lambda: _build("euler_residue", args, "Euler invalid", [])) == "verdict_disagrees"
        assert _code(lambda: _build("euler_residue", args, LS.VALUE_OUTCOME, _lits(pow(b, e, m) + 1))) \
            == "value_disagrees"
    else:
        assert _build("euler_residue", args, "Euler invalid", []).statement.kind == "verdict"
        assert _code(lambda: _build("euler_residue", args, LS.VALUE_OUTCOME, _lits(0))) == "verdict_disagrees"


def test_a_square_modulo_m_is_decided_like_sympy():
    for m in range(2, 40):
        for a in range(m):
            exists = sympy.ntheory.residue_ntheory.sqrt_mod(a, m) is not None
            want = "solution exists" if exists else N._NO_SOLUTION
            built = _build("square_mod_verdict", _numbers(a, m), want, [])
            assert built.statement.signature.startswith("theorem t : ¬" if not exists else "theorem t : ∃")
            other = N._NO_SOLUTION if exists else "solution exists"
            assert _code(lambda: _build("square_mod_verdict", _numbers(a, m), other, [])) == "verdict_disagrees"


@pytest.mark.parametrize("d", [2, 3, 7, 13, 34, 55, 61, 4, 9, 49])
def test_pell_first_is_sympys_fundamental_solution_or_no_solution_for_a_square(d):
    args = _numbers(d)
    if is_square(d):
        assert _build("pell_first", args, N._NO_SOLUTION, []).statement.signature.endswith("= ∅ := by")
        assert _code(lambda: _build("pell_first", args, LS.VALUE_OUTCOME, _lits(1, 0))) == "verdict_disagrees"
        return
    x, y = diop_DN(d, 1)[0]
    _build("pell_first", args, LS.VALUE_OUTCOME, _lits(x, y))
    assert _code(lambda: _build("pell_first", args, LS.VALUE_OUTCOME, _lits(x * x + d * y * y, 2 * x * y))) \
        == "value_disagrees"
    assert _code(lambda: _build("pell_first", args, N._NO_SOLUTION, [])) == "verdict_disagrees"


@pytest.mark.parametrize("d", [2, 3, 5, 6, 7, 11])
def test_the_next_pell_solution_is_the_next_one_a_search_finds(d):
    x0, y0 = diop_DN(d, 1)[0]
    y1 = next(y for y in range(y0 + 1, 10 ** 6) if is_square(d * y * y + 1))
    x1 = sympy.integer_nthroot(d * y1 * y1 + 1, 2)[0]
    built = _build("pell_next", _numbers(x0, y0, d), value=_lits(x1, y1))
    assert built.statement.holes == (str(x1), str(y1))
    assert _code(lambda: _build("pell_next", _numbers(x0, y0, d), value=_lits(x1 + 1, y1))) == "value_disagrees"
    assert _code(lambda: _build("pell_next", _numbers(x1, y1, d), value=_lits(x1, y1))) == "op_arg_type"


@pytest.mark.parametrize("p, b, e", [(3, 4, 5), (3, 10, 2), (5, 11, 3), (2, 3, 4), (9, 10, 3), (3, 4, 0), (3, 3, 2),
                                     (7, 8, 1), (5, 6, 0)])
def test_the_odd_lte_branch_applies_exactly_when_its_hypotheses_hold(p, b, e):
    holds = sympy.isprime(p) and p % 2 == 1 and (b - 1) % p == 0 and b % p != 0 and e != 0
    outcome = "LTE applies" if holds else "LTE invalid"
    built = _build("lte_odd_branch", _numbers(p, b, e), outcome, [])
    assert built.statement.signature.startswith("theorem t : ¬ (") != holds
    other = "LTE invalid" if holds else "LTE applies"
    assert _code(lambda: _build("lte_odd_branch", _numbers(p, b, e), other, [])) == "verdict_disagrees"


@pytest.mark.parametrize("k", [16, 61, 32, 49, 191, 1, 100])
def test_x2_eq_ky2_has_the_line_x_eq_sy_exactly_when_k_is_a_square(k):
    args = _numbers(k)
    if is_square(k):
        s = sympy.integer_nthroot(k, 2)[0]
        _build("square_multiplier_set", args, LS.VALUE_OUTCOME, _lits(s))
        assert _code(lambda: _build("square_multiplier_set", args, LS.VALUE_OUTCOME, _lits(s + 1))) \
            == "value_disagrees"
        assert _code(lambda: _build("square_multiplier_set", args, N._NO_SOLUTION, [])) == "verdict_disagrees"
    else:
        _build("square_multiplier_set", args, N._NO_SOLUTION, [])
        assert _code(lambda: _build("square_multiplier_set", args, LS.VALUE_OUTCOME, _lits(1))) == "verdict_disagrees"


# ---------------------------------------------------------------- values, against another route

def _set(values, typ):
    return _lits(LS.lean_literal(set(values), typ))


VALUE_CASES = [
    # (op, question numbers, the value by another route, a wrong value)
    ("linear_congruence_set", (21, 6, 24),
     _set({x for x in range(24) if (21 * x - 6) % 24 == 0}, "Finset ℕ"), _set({6}, "Finset ℕ")),
    ("linear_congruence_set", (6, 2, 12), _set(set(), "Finset ℕ"), _set({1}, "Finset ℕ")),
    ("fermat_residue", (13, 5, 100), pow(5, 100, 13), 1 + pow(5, 100, 13)),
    ("factorial_mod", (28,), sympy.factorial(27) % 28, 1),
    ("factorial_mod", (101,), sympy.factorial(100) % 101, 0),
    ("phi_tau_sigma", (360,), _lits(sympy.totient(360), sympy.divisor_count(360), sympy.divisor_sigma(360)),
     _lits(96, 24, 1171)),
    ("phi_tau_sigma_product", (25, 36), _lits(sympy.totient(900), sympy.divisor_count(900), sympy.divisor_sigma(900)),
     _lits(240, 27, 2820)),
    ("square_residue_table", (12,), _set({k * k % 12 for k in range(12)}, "Finset ℕ"), _set({0, 1, 4}, "Finset ℕ")),
    ("p2_lte_valuation", (2, 49, 18), multiplicity(2, 49 ** 18 - 1), 1),
    ("power_difference_valuation", (2, 13, 22), multiplicity(2, 13 ** 22 - 1), 4),
    ("multiplicity", (3, 162), _lits(multiplicity(3, 162)), _lits(3)),
    ("multiplicity", (5, 0), _lits("⊤"), _lits(0)),
    ("power_order_mod_two_power", (2, 8, 35), n_order(35, 2 ** 8), 32),
    ("pell_residues", (34, 13), tuple(v % 13 for v in diop_DN(34, 1)[0]), (9, 7)),
    ("two_square_pairs", (185,), _set({(4, 13), (8, 11)}, "Set (ℕ × ℕ)"), _set({(4, 13)}, "Set (ℕ × ℕ)")),
    ("two_square_pairs", (203,), _set(set(), "Set (ℕ × ℕ)"), _set({(1, 14)}, "Set (ℕ × ℕ)")),
    ("zero_term_square_x", (17222,), _set(set(), "Set ℕ"), _set({131}, "Set ℕ")),
    ("zero_term_square_y", (17161,), _set({131}, "Set ℕ"), _set(set(), "Set ℕ")),
    ("two_square_residue_obstruction", (23, 4), 23 % 4, 1),
    ("two_square_prime_obstruction", (63, 3, 4),       # 3 divides 63 to an even power: it blocks nothing
     _set({p for p, k in factorint(63).items() if p % 4 == 3 and k % 2}, "Finset ℕ"), _set({3, 7}, "Finset ℕ")),
    ("linear_congruence_set", (6, 14, 8),               # b ≥ m: the statement reduces b mod m
     _set({x for x in range(8) if (6 * x - 14) % 8 == 0}, "Finset ℕ"), _set(set(), "Finset ℕ")),
    ("two_square_prime_obstruction", (86, 3, 4),
     _set({p for p, k in factorint(86).items() if p % 4 == 3 and k % 2}, "Finset ℕ"), _set({2}, "Finset ℕ")),
    ("exp_pairs", (2, 3, 17), _set({(x, y) for x in range(6) for y in range(4) if 2 ** x + 3 ** y == 17},
                                    "Set (ℕ × ℕ)"), _set(set(), "Set (ℕ × ℕ)")),
    ("exp_pairs_none_from", (1, 1, 2, 2, 7), _set(set(), "Set (ℕ × ℕ)"), _set({(1, 1)}, "Set (ℕ × ℕ)")),
    ("vieta_second_root", (28, 171, 19), min(sympy.roots(sympy.Poly([1, -28, 171], sympy.Symbol("v")))), 19),
    ("vieta_partner_root", (13, 11), 13 - 11, 11),
    ("least_crt_power", (4, 5, 3, 7, 224, 35), pow(next(x for x in range(35) if x % 5 == 4 and x % 7 == 3), 224, 35),
     0),
    ("crt_then_power", (2, 5, 3, 7, 3, 100, 35), pow(3, 100, 35), 0),
    ("wilson_residue", (17, 1), sympy.factorial(16) % 17, 15),
    ("p2_odd_exponent_valuation", (2, 25, 9), multiplicity(2, 25 ** 9 - 1), 1),
    ("p2_lte_valuation_c", (2, 25, 24, 1), multiplicity(2, 25 ** 24 - 1), 5),
    ("pell_fundamental_solution", (5,), _lits(*diop_DN(5, 1)[0]), _lits(161, 72)),
    ("prime_multiplier_set", (7,), _set(set(), "Set (ℕ × ℕ)"), _set({(7, 1)}, "Set (ℕ × ℕ)")),
    ("exp_pairs_from", (1, 2, 4, 2, 20), _set({(x, y) for x in range(1, 4) for y in range(2, 6) if 4 ** x + 2 ** y == 20},
                                              "Set (ℕ × ℕ)"), _set({(1, 4)}, "Set (ℕ × ℕ)")),
    ("exp_pairs_from", (2, 0, 2, 3, 11), _set({(3, 1)}, "Set (ℕ × ℕ)"),   # 2^1 + 3^2 = 11 is below x ≥ 2
     _set({(1, 2), (3, 1)}, "Set (ℕ × ℕ)")),
]


@pytest.mark.parametrize("op, nums, want, wrong", VALUE_CASES, ids=[f"{c[0]}-{c[1]}" for c in VALUE_CASES])
def test_every_value_op_takes_the_right_value_and_refuses_another(op, nums, want, wrong):
    args = _numbers(*nums)
    built = _build(op, args, value=want if isinstance(want, list) else int(want) if not isinstance(want, tuple)
                   else want)
    assert built.statement.kind == "value"
    assert _code(lambda: _build(op, args, value=wrong)) == "value_disagrees"


def test_the_monic_quadratic_reads_its_variable_and_its_numbers_from_the_question():
    q = "Given one root of $t^2-207t+10,692=0$, produce the smaller second root."
    atoms = T.transcribe(q)
    args = [atoms.ref(r) for r in ("v1", "n1", "n2", "n3", "n4")]
    built = _build("monic_quadratic_least_root", args, value=99)
    assert built.statement.signature == "theorem t : IsLeast {t : ℤ | t ^ 2 - 207 * t + 10692 = 0} 99 := by"
    assert _code(lambda: _build("monic_quadratic_least_root", args, value=108)) == "value_disagrees"


@pytest.mark.parametrize("op, nums", [
    ("crt_then_power", (2, 5, 3, 7, 11, 100, 36)),     # the system merges mod 35, not 36
    ("crt_then_power", (2, 5, 3, 7, 5, 100, 35)),      # 5 is not coprime to 35
    ("fermat_residue", (15, 2, 4)),                    # 15 is not prime
    ("p2_lte_valuation", (2, 49, 17)),                 # an odd exponent is the other branch
    ("p2_lte_valuation", (3, 49, 18)),                 # the branch is p = 2
    ("two_square_residue_obstruction", (21, 4)),       # 21 ≡ 1 (mod 4) is a sum of two squares mod 4
    ("two_square_prime_obstruction", (85, 3, 4)),      # 85 = 5·17 has no 3-mod-4 prime
    ("two_square_prime_obstruction", (86, 1, 4)),      # the criterion is p ≡ 3 (mod 4)
    ("exp_pairs_none_from", (1, 2, 2, 3, 7)),          # two different lower bounds
    ("vieta_second_root", (28, 170, 19)),              # 19 is not a root
    ("vieta_partner_root", (13, 2)),                   # the partner 11 is not below the given root
    ("power_order_mod_two_power", (2, 3, 6)),          # an even base has no order mod 2^k
    ("factorial_mod", (1,)),                           # (n − 1)! mod n needs n ≥ 2
    ("pell_residues", (49, 10)),                       # a square D
    ("wilson_residue", (15, 1)),                       # 15 is not prime
    ("wilson_residue", (17, 2)),                       # (p − 2)! is not Wilson's
    ("p2_odd_exponent_valuation", (2, 25, 8)),         # an even exponent is the LTE branch
    ("p2_lte_valuation_c", (2, 25, 24, 3)),            # bᵉ − 3 is not the LTE form
    ("prime_multiplier_set", (9,)),                    # 9 is not prime
    ("pell_fundamental_solution", (9,)),               # a square D
    ("exp_pairs_from", (-1, 2, 4, 2, 20)),             # a negative lower bound
])
def test_an_instance_the_statement_does_not_describe_is_refused(op, nums):
    assert _code(lambda: _build(op, _numbers(*nums), value=_lits(0) if LL.LEAN_OPS[op].comparator is LL.LANE_TYPED
                                else (0, 0) if op == "pell_residues" else 0)) == "op_arg_type"


def test_a_crt_system_with_a_zero_modulus_or_a_negative_residue_is_refused():
    for nums in ((1, 0, 2, 5), (-1, 4, 2, 5)):
        assert _code(lambda: _build("crt_system", _numbers(*nums), N._NO_SOLUTION, [])) == "op_arg_type", nums


def test_an_exponential_bound_at_an_exact_power_is_strict():
    """N = 9 = 3²: the bound on y is the least k with 3^k > 9, so y < 3; `y < 2` would need 3^y < 9, which the
    proof's `Nat.zero_le (2 ^ x)` does not give."""
    built = _build("exp_pairs", _numbers(2, 3, 9), value=_set({(3, 0)}, "Set (ℕ × ℕ)"))
    assert any(ln.startswith("  have h3 : y < 3 :=") for ln in built.proof), built.proof
    assert any(ln.startswith("  have h2 : x < 4 :=") for ln in built.proof), built.proof


@pytest.mark.parametrize("question", ["Given one root of $t^3-5t+6=0$, produce the smaller second root.",
                                      "Given one root of $t^2-5t+6=1$, produce the smaller second root."])
def test_the_monic_quadratic_refuses_another_exponent_or_right_side(question):
    atoms = T.transcribe(question)
    args = [atoms.ref(r) for r in ("v1", "n1", "n2", "n3", "n4")]
    assert _code(lambda: _build("monic_quadratic_least_root", args, value=2)) == "op_arg_type"


def test_the_negative_pell_coefficient_is_the_only_instance_with_no_solution_decided():
    assert _build("pell_negative_d", _numbers(-10), N._NO_SOLUTION, []).statement.signature == (
        "theorem t : {(x, y) : ℤ × ℤ | 0 < x ∧ 0 < y ∧ x ^ 2 - (-10) * y ^ 2 = 1} = ∅ := by")
    assert _code(lambda: _build("pell_negative_d", _numbers(10), N._NO_SOLUTION, [])) == "verdict_undecided"


def test_the_crt_ops_name_the_unknown_the_question_names():
    args = _numbers(2, 5, 3, 7)
    assert _build("crt_system", args, LS.VALUE_OUTCOME, _lits(17, 35)).statement.signature.startswith(
        "theorem t : (∀ x : ℕ, x % 5 = 2 ∧ x % 7 = 3 ↔ x % 35 = 17)")
    assert _build("crt_system_n", args, LS.VALUE_OUTCOME, _lits(17, 35)).statement.signature.startswith(
        "theorem t : (∀ n : ℕ, n % 5 = 2 ∧ n % 7 = 3 ↔ n % 35 = 17)")
