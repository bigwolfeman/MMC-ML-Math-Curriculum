"""Python ops of the number-theory dual lanes in Lean-only bands (W-API2; maintainer ruling 6, 2026-11-06).

Ruling 6 gives Python lanes to the library calls that the Lean-only number-theory stages teach in no record (or in
fewer than 3 program shapes). Each op is the Python half of a dual lane (STYLE §6.1, `lane_spec.DUAL_STAGES`; T-012:
the question ends with `Use Python.` or `Use Lean.`); the Lean half keeps its own op. A program checks the
definition, not the hand method the stage teaches (STYLE §4.3).

| op | asks for (stage) | emitters (one program shape each) |
|---|---|---|
| `smallest_prime_factor(N)` | the least prime dividing a composite N (26.15) | `sympy.primefactors(N)[0]`; `min(sympy.factorint(N))`; `sympy.divisors(N)[1]` |
| `least_nonprime_witness(f)` | the least natural n with f(n) not prime (25.16) | `next(n for n in itertools.count() if not sympy.isprime(f))`; the same with `sympy.divisor_count(f) != 2` |
| `subgroup_index(a, n)` | the index of ⟨a⟩ in the units mod n, φ(n) / ord(a) (50.2.3) | `sympy.totient(n) // sympy.n_order(a, n)`; the units counted by `math.gcd` over `n_order`; φ over the size of the set of powers of a |
| `tau_of_product(m, n)` | τ(m n) (51.4) | `sympy.divisor_count(m * n)`; `len(sympy.divisors(m * n))` |
| `sigma_of_product(m, n)` | σ(m n) (51.4) | `sympy.divisor_sigma(m * n)`; `sum(sympy.divisors(m * n))` |

W-LIBFIRST (2026-11-07): `smallest_prime_factor` keeps its three library calls; the two scans (the first prime of
`sympy.primerange(N)` that divides N, the first d = 2, 3, ... with `sympy.isprime(d)` that divides N) are gone. The
question asks for the least prime factor, not for a search, and the factorization calls return it.

The 51.4 question names the multiplicativity τ(m n) = τ(m) τ(n) as its method; the programs never split m n (the
definition, not the method; W-B3 `phi_tau_sigma_product` made the same choice). Every op has a `parity` generator
inside its stage's ranges and frames, and a `reference` by a route no emitter takes (N-54): trial division, a
primality test by trial division, the order by repeated multiplication, the divisor list by trial division.
"""
from __future__ import annotations

import functools
import math
import random

from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops.registry import Case, Emitter, NotApplicable, Op, Prog, T, register


def _op(name: str, params: tuple, result_type, emitters: tuple, comparator: str, why: str, words: tuple, parity,
        reference) -> Op:
    return Op(name=name, params=params, result_type=result_type, python_emitters=emitters, comparator=comparator,
              why=why, words=words, parity=parity, reference=reference, module="numtheory_b")


def _int(a, low: int) -> int:
    v = a.atom.value
    if not v.is_Integer or int(v) < low:
        raise NotApplicable(f"{a.atom.text!r} is not an integer >= {low}")
    return int(v)


def _is_prime(n: int) -> bool:
    """Trial division (the references' primality test; no emitter uses it)."""
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))


def _commas(n: int) -> str:
    return f"{n:,}"


# ---------------------------------------------------------------- 26.15: the smallest prime factor

def _spf_n(N) -> str:
    n = _int(N, 4)
    if _is_prime(n):
        raise NotApplicable(f"{n} is prime: the question states a composite")
    return N.py


def _spf_primefactors(N) -> Prog:
    return Prog((), f"sympy.primefactors({_spf_n(N)})[0]")


def _spf_factorint(N) -> Prog:
    return Prog((), f"min(sympy.factorint({_spf_n(N)}))")


def _spf_divisors(N) -> Prog:
    return Prog((), f"sympy.divisors({_spf_n(N)})[1]")


def _spf_reference(N) -> str:
    n = _int(N, 4)
    return str(next(d for d in range(2, n + 1) if n % d == 0))


_PRIMES_TO_47 = tuple(p for p in range(2, 48) if _is_prime(p))
_SPF_Q = ("Find the smallest prime factor of the composite number {n}.", "What is the least prime dividing {n}?",
          "The number {n} is composite. Give its smallest prime factor.",
          "Descend from the composite {n} to its smallest prime factor: which prime is it?")


def _spf_parity(rng: random.Random) -> Case:
    """`SmallestPrimeFactorGenerator`: p a prime to 47, q in [p, 211] with no prime factor below p, N = p q."""
    p = rng.choice(_PRIMES_TO_47)
    while True:
        q = rng.randint(p, 211)
        if all(q % r for r in _PRIMES_TO_47 if r < p):
            break
    return Case(rng.choice(_SPF_Q).format(n=_commas(p * q)), "smallest_prime_factor(n1)")


@register
def smallest_prime_factor() -> Op:
    return _op("smallest_prime_factor", (("N", T("Int")),), T("Int"),
               (Emitter("sympy.primefactors(N)[0]", _spf_primefactors),
                Emitter("min(sympy.factorint(N))", _spf_factorint),
                Emitter("sympy.divisors(N)[1]", _spf_divisors)),
               "int",
               "the `smallest prime factor` (the `least prime dividing`) of a composite N (26.15)",
               ("smallest prime factor", "least prime dividing"),
               _spf_parity, _spf_reference)


# ---------------------------------------------------------------- 25.16: the least n with f(n) not prime

def _witness_value(f):
    """The sympy value of f, a polynomial in the letter n alone."""
    e = R.value(f.node)
    if sorted(s.name for s in e.free_symbols) != ["n"] or not e.is_polynomial():
        raise NotApplicable(f"{f.atom.text!r} is not a polynomial in n alone")
    return e


def _witness_f(f) -> str:
    _witness_value(f)
    return f.py


def _lw_isprime(f) -> Prog:
    return Prog((), f"next(n for n in itertools.count() if not sympy.isprime({_witness_f(f)}))")


def _lw_divisor_count(f) -> Prog:
    return Prog((), f"next(n for n in itertools.count() if sympy.divisor_count({_witness_f(f)}) != 2)")


def _lw_reference(f) -> str:
    e = _witness_value(f)
    (sym,) = e.free_symbols
    return str(next(n for n in range(10_000) if not _is_prime(int(e.subs(sym, n)))))


_B_VALUES = tuple(range(1, 50, 2))
_K_PRIMES = tuple(p for p in range(3, 5000) if _is_prime(p))
_WITNESS_Q = ("Find the least natural number n for which {poly} is composite.",
              "The claim \"{poly} is prime for every natural n\" is false. Give the least natural n that refutes it.",
              "What is the smallest natural n such that {poly} is not prime?",
              "Refute \"{poly} is prime for all natural n\" by the least counterexample n.")


@functools.lru_cache(maxsize=1)
def _witness_pool() -> dict:
    """{w: [(b, k)]}: n² + b n + k with b odd < 50 and k an odd prime < 5000 whose least non-prime value is at n = w,
    1 <= w <= 6 (`beside_siblings/proof_machinery_24_27.witness_pool`)."""
    pool = {}
    for b in _B_VALUES:
        for k in _K_PRIMES:
            w = next(n for n in range(100) if not _is_prime(n * n + b * n + k))
            if 1 <= w <= 6:
                pool.setdefault(w, []).append((b, k))
    return pool


def _lw_parity(rng: random.Random) -> Case:
    b, k = rng.choice(_witness_pool()[rng.randint(1, 6)])
    poly = f"$n^2+{'' if b == 1 else b}n+{_commas(k)}$"
    return Case(rng.choice(_WITNESS_Q).format(poly=poly), "least_nonprime_witness(m1)")


@register
def least_nonprime_witness() -> Op:
    return _op("least_nonprime_witness", (("f", T("Expr")),), T("Int"),
               (Emitter("next(n for n in itertools.count() if not sympy.isprime(f))", _lw_isprime),
                Emitter("next(n for n in itertools.count() if sympy.divisor_count(f) != 2)", _lw_divisor_count)),
               "int",
               "the least `natural` n for which f(n) is not prime: the least counterexample to \"f(n) is prime\" "
               "(25.16)",
               ("natural",),
               _lw_parity, _lw_reference)


# ---------------------------------------------------------------- 50.2.3: the index of ⟨a⟩ in the units mod n

def _si(a, n) -> tuple:
    av, nv = _int(a, 1), _int(n, 2)
    if math.gcd(av, nv) != 1:
        raise NotApplicable(f"gcd({av}, {nv}) != 1: {av} is no unit mod {nv}")
    return a.py, n.py


def _si_order(a, n) -> Prog:
    x, m = _si(a, n)
    return Prog((), f"sympy.totient({m}) // sympy.n_order({x}, {m})")


def _si_units(a, n) -> Prog:
    x, m = _si(a, n)
    return Prog((), f"sum(1 for k in range(1, {m}) if math.gcd(k, {m}) == 1) // sympy.n_order({x}, {m})")


def _si_powers(a, n) -> Prog:
    x, m = _si(a, n)
    return Prog((), f"sympy.totient({m}) // len({{pow({x}, k, {m}) for k in range({m})}})")


def _si_reference(a, n) -> str:
    av, nv = _int(a, 1), _int(n, 2)
    units = sum(1 for k in range(1, nv) if math.gcd(k, nv) == 1)
    order, x = 1, av % nv
    while x != 1 % nv:
        x, order = x * av % nv, order + 1
    return str(units // order)


_ORDER_MODULI = (5, 7, 9, 11, 14, 15, 18)
_RC_FRAMES = ("{core} Data: {surface}.", "{title}. {core} Given {surface}.", "Work the exact case. {core} Setup: {surface}.",
              "{core} Here {surface}.", "Task ({subject}): {core} Inputs: {surface}.",
              "{core} Use the stated data: {surface}.", "Compute exactly. {core} Values: {surface}.",
              "{Subject} — {core} With {surface}.")


def _rc_frame(rng: random.Random, core: str, title: str, surface: str) -> str:
    """`rounded_closure_bandc._spin`."""
    subject = title[:1].lower() + title[1:]
    return rng.choice(_RC_FRAMES).format(core=core, title=title, subject=subject, Subject=subject.capitalize(),
                                         surface=surface)


def _si_parity(rng: random.Random) -> Case:
    """`_b_50_2_3`: n from the order moduli, a a unit in [2, n)."""
    n = rng.choice(_ORDER_MODULI)
    a = rng.choice([x for x in range(2, n) if math.gcd(x, n) == 1])
    q = _rc_frame(rng, f"Index of the subgroup generated by {a} modulo {n}.", "Order Divisibility", f"a={a}, n={n}")
    return Case(q, "subgroup_index(n1, n2)")


@register
def subgroup_index() -> Op:
    return _op("subgroup_index", (("a", T("Int")), ("n", T("Int"))), T("Int"),
               (Emitter("totient(n) // n_order(a, n)", _si_order),
                Emitter("the units by math.gcd // n_order(a, n)", _si_units),
                Emitter("totient(n) // len({a^k mod n})", _si_powers)),
               "int",
               "the `Index of the subgroup generated by` a in the units modulo n: φ(n) / ord_n(a) (50.2.3)",
               ("Index of the subgroup generated by",),
               _si_parity, _si_reference)


# ---------------------------------------------------------------- 51.4: τ and σ of a coprime product

def _mn(m, n) -> str:
    mv, nv = _int(m, 1), _int(n, 1)
    if math.gcd(mv, nv) != 1:
        raise NotApplicable(f"gcd({mv}, {nv}) != 1: the question states a coprime product")
    return f"{m.py} * {n.py}"


def _tau_count(m, n) -> Prog:
    return Prog((), f"sympy.divisor_count({_mn(m, n)})")


def _tau_divisors(m, n) -> Prog:
    return Prog((), f"len(sympy.divisors({_mn(m, n)}))")


def _divisors_by_trial(k: int) -> list:
    return [d for d in range(1, k + 1) if k % d == 0]


def _tau_reference(m, n) -> str:
    return str(len(_divisors_by_trial(_int(m, 1) * _int(n, 1))))


def _sigma_function(m, n) -> Prog:
    return Prog((), f"sympy.divisor_sigma({_mn(m, n)})")


def _sigma_divisors(m, n) -> Prog:
    return Prog((), f"sum(sympy.divisors({_mn(m, n)}))")


def _sigma_reference(m, n) -> str:
    return str(sum(_divisors_by_trial(_int(m, 1) * _int(n, 1))))


def _mn_parity(op: str, glyph: str):
    def parity(rng: random.Random) -> Case:
        """`_b_51_4`: m in {4, 8, 9, 25, 27}, n in {5, 7, 11, 13, 49}, coprime."""
        m = rng.choice([4, 8, 9, 25, 27])
        n = rng.choice([5, 7, 11, 13, 49])
        while math.gcd(m, n) != 1:
            n = rng.choice([5, 7, 11, 13, 49])
        q = _rc_frame(rng, f"Compute {glyph} of the coprime product m·n.", "Multiplicative Function Proofs",
                      f"m={m}, n={n} (coprime)")
        return Case(q, f"{op}(n1, n2)")
    return parity


@register
def tau_of_product() -> Op:
    return _op("tau_of_product", (("m", T("Int")), ("n", T("Int"))), T("Int"),
               (Emitter("sympy.divisor_count(m * n)", _tau_count),
                Emitter("len(sympy.divisors(m * n))", _tau_divisors)),
               "int",
               "`Compute τ of the coprime product m·n`: the number of divisors of m n (51.4)",
               ("Compute τ of the coprime product m·n",),
               _mn_parity("tau_of_product", "τ"), _tau_reference)


@register
def sigma_of_product() -> Op:
    return _op("sigma_of_product", (("m", T("Int")), ("n", T("Int"))), T("Int"),
               (Emitter("sympy.divisor_sigma(m * n)", _sigma_function),
                Emitter("sum(sympy.divisors(m * n))", _sigma_divisors)),
               "int",
               "`Compute σ of the coprime product m·n`: the sum of the divisors of m n (51.4)",
               ("Compute σ of the coprime product m·n",),
               _mn_parity("sigma_of_product", "σ"), _sigma_reference)
