"""Band 16 beside siblings (SIB-BESIDE-N16).

Each class is a NEW substage next to an old band-16 stage whose lanes are
defective; the old stage is never edited (maintainer ruling R1). Requirements are
the §8 rows of the band-16-23 trace-family files under
``docs/specs/02-track-b-curriculum-and-rl/traces/band-16-23-number-theory/``:

- 16.19 (beside 16.17) p-adic valuations: ``v2_power_difference`` asks
  v_2(b^e-1) at every exponent parity and writes that expression (B-A3,
  B-A4); ``lte_branch`` decides the odd-prime LTE branch with both outcomes
  drawn and the labels ``LTE applies`` / ``LTE invalid`` (B-A2, ruling P3);
  ``valuation_or_undefined`` asks v_p(v) with zero and nonzero v (B-A6).
- 16.20 (beside 16.13 target lanes) ``square_target``: one neutral bank,
  targets drawn from squares, non-squares and 0 (B-12, B-13, B-14).
- 16.21 (beside 16.14 reject lanes) ``pell_first_solution``: the fundamental
  solution by the continued fraction of √D, square D asked in the same wording
  with the outcome ``no solution`` (B-E4; B-E3's false bound is not reused).
- 16.22 (beside 16.11 ``wilson_prime``) ``factorial_mod_n``: (n-1)! mod n with
  the quantity written, for prime and composite n (B-9).
- 16.23 (beside 16.9) ``congruence_pair``: merge a congruence pair or answer
  ``no solution``, same-modulus pairs in the shared wording (B-1, B-2, B-3).
- 16.24 (beside 16.15) ``two_square_pairs``: every pair 0 <= x <= y with
  x^2+y^2=n, representable and non-representable n (B-E1, B-E7).

Every answer is in the canonical sibling notation (STYLE.md §3.1).
"""

from __future__ import annotations

import math
import random

from olympiad_data.core.types import Domain
from olympiad_data.generators.beside_siblings._common import Draw, SiblingGenerator, fmt_int, par
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace

import olympiad_data.generators.number_theory.theorem_families  # noqa: F401  (registers the nt trace ops)

NO_SOLUTION = "no solution"
_PRIMES_TO_300 = tuple(p for p in range(2, 300) if all(p % q for q in range(2, math.isqrt(p) + 1)))


def _is_prime(n: int) -> bool:
    return n in _PRIMES_TO_300 if n < 300 else n > 1 and all(n % q for q in range(2, math.isqrt(n) + 1))


def _v(p: int, n: int) -> int:
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def _two_adic(n: int) -> str:
    """`n=2^k·m` with m odd, k ≥ 1 (the factorization that exposes v_2)."""
    k = _v(2, n)
    return f"{fmt_int(n)}=2^{k}·{fmt_int(n >> k)}"


def _nums(values) -> str:
    return ",".join(fmt_int(v) for v in values)


class _NtSibling(SiblingGenerator):
    DOMAIN = Domain.NUMBER_THEORY


# --------------------------------------------------------------------------
# 16.19  p-adic valuations (beside 16.17)
# --------------------------------------------------------------------------

_V2_QUESTIONS = (
    "Compute v_2({b}^{e}-1), the exponent of 2 in {b}^{e}-1.",
    "Find the 2-adic valuation v_2({b}^{e}-1) for base {b} and exponent {e}.",
    "What is the largest k such that 2^k divides {b}^{e}-1? Give v_2({b}^{e}-1).",
)
_LTE_QUESTIONS = (
    "For p={p}, b={b}, e={e}, does the odd-prime LTE branch v_p(b^e-1)=v_p(b-1)+v_p(e) apply? Answer LTE applies or LTE invalid.",
    "Decide whether the lifting-the-exponent branch for p | b-1 applies to v_p(b^e-1) with p={p}, b={b}, e={e}: LTE applies or LTE invalid?",
    "Check the hypotheses of the odd-prime LTE lemma (p odd prime, p | b-1, p not dividing b, e > 0) for p={p}, b={b}, e={e}. Answer LTE applies or LTE invalid.",
)
_VAL_QUESTIONS = (
    "Compute v_{p}({v}), the exponent of {p} in {v}, or answer undefined if it has no finite value.",
    "Find the {p}-adic valuation v_{p}({v}); answer undefined when no finite valuation exists.",
    "What is the largest k with {p}^k dividing {v}? Answer undefined if every power of {p} divides it.",
)


@GeneratorRegistry.register("padic_valuation_siblings_16_19")
class PadicValuationSiblingGenerator(_NtSibling):
    STAGE = "16.19"
    BESIDE_OF = "16.17"
    FAMILY = "padic_valuation_16_19"
    LANES = (
        ("v2_power_difference", "_v2_power_difference"),
        ("lte_branch", "_lte_branch"),
        ("valuation_or_undefined", "_valuation_or_undefined"),
    )

    def _v2_power_difference(self, rng: random.Random) -> Draw:
        b = rng.randrange(3, 100, 2)
        even = rng.random() < 0.5
        e = rng.randrange(2, 65, 2) if even else rng.randrange(1, 64, 2)
        q = rng.choice(_V2_QUESTIONS).format(b=b, e=e)
        v1, v2, ve = _v(2, b - 1), _v(2, b + 1), _v(2, e)
        t = Trace(q, max_lines=10).given(f"b={b}, e={e}").goal(f"v_2({b}^{e}−1)").route("valuation")
        if even:
            ans = v1 + v2 + ve - 1
            t = (t.atom("gate", f"b={b} odd, e={e} even → v_2(b^e−1)=v_2(b−1)+v_2(b+1)+v_2(e)−1")
                 .eval(f"{b}−1={_two_adic(b - 1)} → v_2={v1}")
                 .eval(f"{b}+1={_two_adic(b + 1)} → v_2={v2}")
                 .eval(f"{_two_adic(e)} → v_2={ve}")
                 .eval(f"{v1}+{v2}+{ve}−1={ans}"))
        else:
            ans = v1
            t = (t.atom("gate", f"b={b} odd, e={e} odd → v_2(b^e−1)=v_2(b−1)")
                 .inv("b^e−1=(b−1)(b^{e−1}+…+b+1); e odd terms, each odd → sum odd")
                 .eval(f"{b}−1={_two_adic(b - 1)} → v_2={v1}"))
        steps = t.check(f"v_2({b}^{e}−1)={ans} ✓").answer(fmt_int(ans)).build()
        return Draw(q, steps, fmt_int(ans), ["v2", b, e], "even" if even else "odd",
                    {"kind": "v2", "b": b, "e": e})

    def _lte_branch(self, rng: random.Random) -> Draw:
        p = rng.choice((3, 5, 7, 11, 13))
        applies = rng.random() < 0.5
        while True:
            b = rng.randint(2, 99)
            ok = (b - 1) % p == 0 and b % p != 0
            if ok == applies:
                break
        e = rng.randint(1, 40)
        q = rng.choice(_LTE_QUESTIONS).format(p=p, b=b, e=e)
        label = "LTE applies" if applies else "LTE invalid"
        div1 = (b - 1) % p == 0
        div0 = b % p == 0
        t = (Trace(q, max_lines=10).given(f"p={p}, b={b}, e={e}").goal("p odd prime ∧ p∣b−1 ∧ p∤b ∧ e≠0?")
             .route("valuation")
             .atom("gate", f"{p}∈ℙ, {p} \\bmod 2=1")
             .eval(f"({b}−1) \\bmod {p}={(b - 1) % p} → {p}{'∣' if div1 else '∤'}{b - 1}")
             .eval(f"{b} \\bmod {p}={b % p} → {p}{'∣' if div0 else '∤'}{b}")
             .eval(f"e={e}≠0"))
        marks = f"{p}{'∣' if div1 else '∤'}{b}−1 {'✓' if div1 else '✗'}, {p}{'∣' if div0 else '∤'}{b} {'✗' if div0 else '✓'}"
        steps = t.check(f"{marks} → {label}").answer(label).build()
        return Draw(q, steps, label, ["lte", p, b, e], label, {"kind": "lte", "p": p, "b": b, "e": e})

    def _valuation_or_undefined(self, rng: random.Random) -> Draw:
        p = rng.choice((2, 3, 5, 7, 11))
        if rng.random() < 1 / 3:
            v = 0
        else:
            while True:
                k = rng.randint(0, 6)
                m = rng.randint(1, 60)
                v = p ** k * m
                if m % p and v <= 20_000:
                    break
        q = rng.choice(_VAL_QUESTIONS).format(p=p, v=v)
        t = Trace(q, max_lines=8).given(f"p={p}, v={v}").goal(f"v_{p}(v) ∨ undefined").route("valuation")
        if v == 0:
            ans = "undefined"
            steps = (t.atom("gate", f"v=0 → {p}^k∣0 ∀k")
                     .check("no maximal k → undefined ✓").answer(ans).build())
            branch = "zero"
        else:
            chain, n, k = [], v, 0
            while n % p == 0:
                chain.append(f"{fmt_int(n)}÷{p}={fmt_int(n // p)}")
                n //= p
                k += 1
            chain.append(f"{fmt_int(n)} \\bmod {p}={n % p}≠0")
            ans = fmt_int(k)
            steps = (t.eval("; ".join(chain))
                     .check(f"v_{p}({fmt_int(v)})={k} ✓").answer(ans).build())
            branch = f"finite:{k}"
        return Draw(q, steps, ans, ["val", p, v], "zero" if v == 0 else "finite",
                    {"kind": "val", "p": p, "v": v, "trace_branch": branch})


# --------------------------------------------------------------------------
# 16.20  x^2 = c (mod m) (beside 16.13 small_table, legendre_reject, zero_residue)
# --------------------------------------------------------------------------

_SQ_QUESTIONS = (
    "Is there an integer x with x^2 ≡ {c} (mod {m})? Answer solution exists or no solution.",
    "Decide whether x^2 can hit {c} modulo {m}: solution exists or no solution?",
    "Does the congruence x^2 ≡ {c} (mod {m}) have a solution? Answer solution exists or no solution.",
)


@GeneratorRegistry.register("square_target_16_20")
class SquareTargetGenerator(_NtSibling):
    STAGE = "16.20"
    BESIDE_OF = "16.13"
    FAMILY = "square_target_16_20"
    LANES = (("square_target", "_square_target"),)

    def _square_target(self, rng: random.Random) -> Draw:
        m = rng.randint(5, 30)
        half = m // 2
        squares = [x * x % m for x in range(half + 1)]
        table = sorted(set(squares))
        non = [c for c in range(m) if c not in table]
        want = rng.random()
        if want < 0.1:
            c = 0
        elif want < 0.5:
            c = rng.choice([s for s in table if s != 0])
        else:
            c = rng.choice(non)
        exists = c in table
        label = "solution exists" if exists else NO_SOLUTION
        q = rng.choice(_SQ_QUESTIONS).format(c=c, m=m)
        t = (Trace(q, max_lines=9).given(f"x^2≡{c} (\\bmod {m})").goal("∃x?").route("residue_table")
             .inv(f"({m}−x)^2≡x^2 (\\bmod {m}) → x=0..{half}")
             .eval(f"x^2 = {_nums(x * x for x in range(half + 1))}")
             .eval(f"\\bmod {m} → {_nums(squares)}"))
        if exists:
            x = squares.index(c)
            t = t.check(f"x={x}: {x * x} \\bmod {m}={c} → solution exists ✓")
        else:
            t = t.check(f"{c}∉{{{_nums(table)}}} → no solution ✓")
        steps = t.answer(label).build()
        return Draw(q, steps, label, [m, c], "exists" if exists else "none",
                    {"m": m, "c": c, "witness": squares.index(c) if exists else None})


# --------------------------------------------------------------------------
# 16.21  fundamental Pell solution (beside 16.14 square_d_reject)
# --------------------------------------------------------------------------

_PELL_QUESTIONS = (
    "Find the fundamental (smallest positive) solution of x^2-{d}y^2=1, or answer no solution.",
    "Find the smallest positive integers x, y with x^2-{d}y^2=1, or answer no solution if none exist.",
    "Compute the minimal positive solution (x, y) of x^2-{d}y^2=1; answer no solution if there is none.",
)
PELL_MAX_Y = 300
PELL_MAX_STEPS = 3
PELL_D_MAX = 700


def pell_continued_fraction(d: int) -> list[tuple[int, int, int, int, int]]:
    """Rows (m, den, a, p, q) of √d's continued fraction until p²−d·q²=1."""
    a0 = math.isqrt(d)
    rows = [(0, 1, a0, a0, 1)]
    m, den, a = 0, 1, a0
    p0, p1, q0, q1 = 1, a0, 0, 1
    while p1 * p1 - d * q1 * q1 != 1:
        m = den * a - m
        den = (d - m * m) // den
        a = (a0 + m) // den
        p0, p1 = p1, a * p1 + p0
        q0, q1 = q1, a * q1 + q0
        rows.append((m, den, a, p1, q1))
    return rows


_PELL_POOL = tuple(
    d for d in range(2, PELL_D_MAX)
    if math.isqrt(d) ** 2 != d
    and len(pell_continued_fraction(d)) - 1 <= PELL_MAX_STEPS
    and pell_continued_fraction(d)[-1][4] <= PELL_MAX_Y
)
_SQUARE_POOL = tuple(a * a for a in range(1, 32))


@GeneratorRegistry.register("pell_first_solution_16_21")
class PellFirstSolutionGenerator(_NtSibling):
    STAGE = "16.21"
    BESIDE_OF = "16.14"
    FAMILY = "pell_first_solution_16_21"
    LANES = (("pell_first_solution", "_pell_first_solution"),)

    def _pell_first_solution(self, rng: random.Random) -> Draw:
        square = rng.random() < 0.35
        d = rng.choice(_SQUARE_POOL if square else _PELL_POOL)
        q = rng.choice(_PELL_QUESTIONS).format(d=d)
        a0 = math.isqrt(d)
        t = Trace(q, max_lines=6 + PELL_MAX_STEPS + 2).given(f"x^2−{d}y^2=1, x,y>0").goal("least (x,y)")
        if square:
            t = (t.route("pell_square_d")
                 .atom("gate", f"{a0}^2={d} → D square")
                 .rw(f"(x−{a0}y)(x+{a0}y)=1")
                 .eval(f"x+{a0}y≥1 ∧ (x−{a0}y)(x+{a0}y)=1 → x−{a0}y=x+{a0}y=1 → y=0")
                 .check(f"y=0, y>0 ✗ → {NO_SOLUTION} ✓"))
            ans = NO_SOLUTION
            data = {"d": d, "x": None, "y": None}
            branch = "square"
        else:
            rows = pell_continued_fraction(d)
            t = (t.route("pell_continued_fraction")
                 .atom("gate", f"{a0}^2={a0 * a0}<{d}<{(a0 + 1) ** 2}={a0 + 1}^2 → a0={a0}"))
            m, den, a, p, qq = rows[0]
            t = t.eval(f"k=0: p/q={p}/1; {p}^2−{d}·1^2={fmt_int(p * p - d)}")
            pp, qp = 1, 0  # p_{k-2}, q_{k-2}
            last = len(rows) - 1
            for k, (m, den, a, p, qq) in enumerate(rows[1:], start=1):
                prev_m, prev_den, prev_a, prev_p, prev_q = rows[k - 1]
                # The last row's norm is the check line itself; stating it twice costs ~20 tokens.
                norm = "" if k == last else f"; {fmt_int(p)}^2−{d}·{fmt_int(qq)}^2={fmt_int(p * p - d * qq * qq)}"
                t = t.eval(
                    f"k={k}: m={prev_den}·{prev_a}−{prev_m}={m}, d=({d}−{m}^2)÷{prev_den}={den}, "
                    f"a=⌊({a0}+{m})/{den}⌋={a}; p={a}·{fmt_int(prev_p)}+{fmt_int(pp)}={fmt_int(p)}, "
                    f"q={a}·{fmt_int(prev_q)}+{fmt_int(qp)}={fmt_int(qq)}{norm}"
                )
                pp, qp = prev_p, prev_q
            x, y = rows[-1][3], rows[-1][4]
            t = t.check(f"{fmt_int(x)}^2−{d}·{fmt_int(y)}^2=1 ✓")
            ans = f"({fmt_int(x)}, {fmt_int(y)})"
            data = {"d": d, "x": x, "y": y}
            branch = f"cf:{len(rows) - 1}"
        steps = t.answer(ans).build()
        return Draw(q, steps, ans, [d], branch, data)


# --------------------------------------------------------------------------
# 16.22  (n-1)! mod n (beside 16.11 wilson_prime)
# --------------------------------------------------------------------------

_FACT_QUESTIONS = (
    "Compute (n-1)! modulo n for n={n}.",
    "Find the remainder of ({n}-1)! when divided by {n}.",
    "What is ({n}-1)! mod {n}?",
)
FACT_N_MAX = 250


@GeneratorRegistry.register("factorial_mod_n_16_22")
class FactorialModNGenerator(_NtSibling):
    STAGE = "16.22"
    BESIDE_OF = "16.11"
    FAMILY = "factorial_mod_n_16_22"
    LANES = (("factorial_mod_n", "_factorial_mod_n"),)

    def _factorial_mod_n(self, rng: random.Random) -> Draw:
        roll = rng.random()
        if roll < 0.5:
            n = rng.choice([p for p in _PRIMES_TO_300 if 5 <= p <= FACT_N_MAX])
        elif roll < 0.53:
            n = 4
        else:
            n = rng.choice([c for c in range(6, FACT_N_MAX + 1) if not _is_prime(c)])
        q = rng.choice(_FACT_QUESTIONS).format(n=n)
        r = math.isqrt(n)
        small = [p for p in _PRIMES_TO_300 if p <= r]
        t = (Trace(q, max_lines=9).given(f"n={n}").goal(f"({n}−1)! \\bmod {n}").route("wilson_or_factor")
             .eval(f"⌊√{n}⌋={r}; " + ", ".join(f"{n} \\bmod {p}={n % p}" for p in small)))
        if _is_prime(n):
            ans = n - 1
            t = (t.atom("gate", f"no prime ≤{r} divides {n} → {n} prime")
                 .use("wilson", f"({n}−1)! ≡ −1 (\\bmod {n})")
                 .eval(f"−1+{n}={n - 1}"))
            branch = "prime"
        else:
            a = min(p for p in small if n % p == 0)
            b = n // a
            if n == 4:
                ans = 2
                t = (t.atom("gate", "4=2·2")
                     .eval("3!=1·2·3=6")
                     .eval("6 \\bmod 4=2"))
                branch = "four"
            elif a < b:
                ans = 0
                t = (t.atom("gate", f"{n}={a}·{b}, {a}<{b}≤{n}−1")
                     .eval(f"{a}·{b}∣({n}−1)! → {n}∣({n}−1)!"))
                branch = "distinct"
            else:
                ans = 0
                t = (t.atom("gate", f"{n}={a}·{a}, {a}<2·{a}={2 * a}≤{n}−1")
                     .eval(f"{a}·{2 * a}={2 * n}∣({n}−1)! → {n}∣({n}−1)!"))
                branch = "square"
        steps = t.check(f"({n}−1)! \\bmod {n}={ans} ✓").answer(fmt_int(ans)).build()
        return Draw(q, steps, fmt_int(ans), [n], branch, {"n": n})


# --------------------------------------------------------------------------
# 16.23  congruence pair (beside 16.9)
# --------------------------------------------------------------------------

_CRT_QUESTIONS = (
    "Solve the system x ≡ {a} (mod {m1}), x ≡ {b} (mod {m2}): give x mod lcm, or answer no solution.",
    "Merge the congruences x ≡ {a} (mod {m1}) and x ≡ {b} (mod {m2}) into one residue class R mod M, or answer no solution.",
    "Find all x with x ≡ {a} (mod {m1}) and x ≡ {b} (mod {m2}), as R mod M, or answer no solution if none exist.",
)


def _inverse(a: int, m: int) -> int:
    return pow(a, -1, m)


def _clean_merge(a: int, m1: int, b: int, m2: int) -> bool:
    """A solvable pair whose merged residue is neither given residue and whose
    second modulus does not divide the first (theorem-families §8 B-4: a merged
    residue equal to a given one is a partial copy)."""
    g = math.gcd(m1, m2)
    n2 = m2 // g
    if n2 == 1:
        return False
    t0 = (b - a) // g * _inverse(m1 // g % n2, n2) % n2
    r = a + m1 * t0
    return r not in (a, b)


@GeneratorRegistry.register("congruence_pair_16_23")
class CongruencePairGenerator(_NtSibling):
    STAGE = "16.23"
    BESIDE_OF = "16.9"
    FAMILY = "congruence_pair_16_23"
    LANES = (("congruence_pair", "_congruence_pair"),)

    def _congruence_pair(self, rng: random.Random) -> Draw:
        roll = rng.random()
        while True:
            if roll < 0.15:
                m1 = m2 = rng.randint(3, 40)
                a, b = rng.sample(range(m1), 2)
                kind = "same_modulus"
            else:
                m1, m2 = rng.randint(2, 40), rng.randint(2, 40)
                g = math.gcd(m1, m2)
                if m1 == m2:
                    continue
                if roll < 0.25:
                    if g != 1:
                        continue
                    kind = "coprime"
                else:
                    if g == 1:
                        continue
                    kind = "compatible" if roll < 0.62 else "incompatible"
                a, b = rng.randrange(m1), rng.randrange(m2)
                if kind == "compatible" and (b - a) % g:
                    continue
                if kind in ("compatible", "coprime") and not _clean_merge(a, m1, b, m2):
                    continue
                if kind == "incompatible" and (b - a) % g == 0:
                    continue
            break
        g = math.gcd(m1, m2)
        q = rng.choice(_CRT_QUESTIONS).format(a=a, b=b, m1=m1, m2=m2)
        diff = b - a
        t = (Trace(q, max_lines=12)
             .given(f"x≡{a} (\\bmod {m1}), x≡{b} (\\bmod {m2})").goal("x \\bmod M or ∅").route("crt_merge")
             .eval(f"\\gcd({m1},{m2})={g}")
             .eval(f"{b}−{a}={fmt_int(diff)}; {fmt_int(diff)} \\bmod {g}={diff % g}"))
        if diff % g:
            steps = t.check(f"{g}∤{fmt_int(diff)} → {NO_SOLUTION} ✓").answer(NO_SOLUTION).build()
            return Draw(q, steps, NO_SOLUTION, [a, m1, b, m2], "none",
                        {"a": a, "m1": m1, "b": b, "m2": m2, "kind": kind})
        big_m = m1 * m2 // g
        n1, n2, dg = m1 // g, m2 // g, diff // g
        t = t.eval(f"M={m1}·{m2}÷{g}={big_m}").rw(f"x={a}+{m1}t, {n1}t≡{fmt_int(dg)} (\\bmod {n2})")
        inv = _inverse(n1 % n2, n2)
        t0 = dg * inv % n2
        t = (t.eval(f"{n1}^{{−1}} \\bmod {n2}={inv}")
             .eval(f"t={par(dg)}·{inv} \\bmod {n2}={t0}"))
        r = a + m1 * t0
        ans = f"{fmt_int(r)} mod {fmt_int(big_m)}"
        steps = (t.eval(f"R={a}+{m1}·{t0}={r}")
                 .check(f"{r} \\bmod {m1}={r % m1}, {r} \\bmod {m2}={r % m2} ✓").answer(ans).build())
        return Draw(q, steps, ans, [a, m1, b, m2], "merge",
                    {"a": a, "m1": m1, "b": b, "m2": m2, "kind": kind})


# --------------------------------------------------------------------------
# 16.24  all pairs 0 <= x <= y with x^2+y^2=n (beside 16.15)
# --------------------------------------------------------------------------

_TSQ_QUESTIONS = (
    "Find all pairs of integers 0 <= x <= y with x^2+y^2={n}, or answer no solution.",
    "List every pair (x, y) of integers with 0 <= x <= y and x^2+y^2={n}; answer no solution if there is none.",
    "Which pairs of integers 0 <= x <= y satisfy x^2+y^2={n}? Answer no solution if none do.",
)
TSQ_N_MAX = 300


def two_square_pairs(n: int) -> list[tuple[int, int]]:
    out = []
    for x in range(math.isqrt(n // 2) + 1):
        y = math.isqrt(n - x * x)
        if y * y == n - x * x and x <= y:
            out.append((x, y))
    return out


@GeneratorRegistry.register("two_square_pairs_16_24")
class TwoSquarePairsGenerator(_NtSibling):
    STAGE = "16.24"
    BESIDE_OF = "16.15"
    FAMILY = "two_square_pairs_16_24"
    LANES = (("two_square_pairs", "_two_square_pairs"),)

    def _two_square_pairs(self, rng: random.Random) -> Draw:
        want = rng.random() < 0.5
        while True:
            n = rng.randint(1, TSQ_N_MAX)
            if bool(two_square_pairs(n)) == want:
                break
        pairs = two_square_pairs(n)
        q = rng.choice(_TSQ_QUESTIONS).format(n=n)
        xmax = math.isqrt(n // 2)
        rests = [n - x * x for x in range(xmax + 1)]
        t = (Trace(q, max_lines=8).given(f"x^2+y^2={n}, 0≤x≤y").goal("all (x,y)").route("two_squares")
             .atom("bound", f"x≤y → 2x^2≤{n} → x≤{xmax}")
             .eval(f"x=0..{xmax}: {n}−x^2 = {_nums(rests)}")
             .eval(", ".join(f"x={x} → {r}={math.isqrt(r)}^2" for x, r in enumerate(rests) if math.isqrt(r) ** 2 == r)
                   or f"{{{_nums(rests)}}}∩{{k^2}}=∅"))
        if pairs:
            ans = "{" + ", ".join(f"({x}, {y})" for x, y in pairs) + "}"
            t = t.check(" ".join(f"{x}^2+{y}^2={n}" for x, y in pairs) + " ✓")
        else:
            ans = NO_SOLUTION
            t = t.check(f"no {n}−x^2 square → {NO_SOLUTION} ✓")
        steps = t.answer(ans).build()
        return Draw(q, steps, ans, [n], "some" if pairs else "none",
                    {"n": n, "pairs": [list(p) for p in pairs]})
