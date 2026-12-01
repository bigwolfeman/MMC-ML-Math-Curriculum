"""Band 23 beside siblings (SIB-BESIDE-N23).

Requirements: the §8 tables of
``docs/specs/02-track-b-curriculum-and-rl/traces/band-16-23-number-theory/``
(theorem-families.md, recognition-descent-assembly.md) and DIVERSITY-1 H3:
a band-23 stage adds a composition of two steps, not the band-16 step again.

23.13 ``crt_graph_*`` (beside 23.3). theorem-families §8 B-16, B-17, B-18.
    Three congruences written as congruences (no ``case:`` tag, no tuple),
    drawn per draw from a pool of moduli with shared factors; one question
    bank for the four lanes, which differ only in the shape of the drawn
    system (the verdict is computed: only an incompatible edge answers
    ``no solution``). Trace: the three pairwise gcd edges, then two merges by
    listing the arithmetic progression of the first class until it meets the
    second.

23.14 two-step compositions (beside 23.12). recognition §8 B-R4..B-R7, H3.
    ``crt_then_euler``: the least x of a drawn coprime CRT pair, then x^e
        modulo m1·m2 by Euler reduction and square-and-multiply (B-R7: the pair
        is drawn and the merged residue is a computed value the answer needs).
    ``lte_then_order``: the least e ≥ 1 with 2^t ∣ b^e − 1: v₂(b − 1), v₂(b + 1),
        then the lifting-the-exponent formula solved for v₂(e) (B-R4: the
        question names the quantity; H3: LTE composed with a least-exponent
        step, so the lane is not 16.17's valuation again).
    ``pell_then_residue``: the fundamental solution of x² − Dy² = 1, then its
        residues modulo m (B-R5: the question names the value; H3's "Pell
        fundamental solution then its residue").
    ``square_multiplier``: every positive solution of x² = ny² (B-R6): n prime
        (p ∣ x, then p ∣ y, descent), n a square k² (x = ky), n another
        non-square (a prime with an odd exponent in n gives a parity clash).

23.15 ``noncoprime_linear_congruence`` (beside 23.2). theorem-families §8 B-15.
    a·x ≡ b (mod m) with gcd(a, m) > 1, one question bank with every operand,
    solvable and unsolvable draws 50/50; the answer is the solution set modulo
    m or ``no solution``.
"""

from __future__ import annotations

import math
import random

from olympiad_data.core.types import Domain
from olympiad_data.generators.beside_siblings._common import Draw, SiblingGenerator, fmt_int
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace



_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def _v(p: int) -> str:
    """The p-adic valuation symbol with a subscript prime: v₂, v₁₃."""
    return "v" + str(p).translate(_SUB)


def _v2(n: int) -> int:
    k = 0
    while n % 2 == 0:
        n //= 2
        k += 1
    return k


def _cong(a: int, m: int, latex: bool) -> str:
    return f"$x\\equiv {a}\\pmod{{{m}}}$" if latex else f"x ≡ {a} (mod {m})"


def _merge_line(a: int, m: int, b: int, n: int) -> tuple[str, int, int]:
    """List a + m·k, k = 0, 1, …, with each residue mod n, until one is b.

    Returns (payload, merged residue, merged modulus). The caller guarantees
    the pair is compatible, so a match comes within n / gcd(m, n) terms.
    """
    g = math.gcd(m, n)
    lcm = m * n // g
    terms = []
    for k in range(n // g):
        c = a + m * k
        terms.append(f"{c}→{c % n}")
        if c % n == b:
            return f"{a}+{m}k \\bmod {n}: " + ", ".join(terms) + f" ⇒ x≡{c} (mod {lcm})", c, lcm
    raise ValueError(f"incompatible merge {a} mod {m} with {b} mod {n}")


# ---------------------------------------------------------------- 23.13

# Moduli with small shared factors, so edges carry a real gcd test.
_CRT_MODULI = (4, 6, 8, 9, 10, 12, 14, 15, 18, 20, 21)

_CRT_QUESTIONS = (
    "Solve the system {sys}. Give the combined class x mod M, or no solution.",
    "Do the congruences {sys} have a common solution? Give it as one residue class, or answer no solution.",
    "Check every pair of {sys} for compatibility, then give the combined residue class or no solution.",
    "Find all x with {sys}, as one residue class, or show there is none.",
    "Combine {sys} into a single congruence, or answer no solution.",
)


def _crt_edge(ai: int, mi: int, aj: int, mj: int, i: int, j: int) -> tuple[str, bool]:
    g = math.gcd(mi, mj)
    gap = abs(aj - ai)
    ok = gap % g == 0
    rel = "∣" if ok else "∤"
    mark = "✓" if ok else "✗"
    return f"e{i}{j}: \\gcd({mi},{mj})={g}, |{aj}−{ai}|={gap}, {g}{rel}{gap} {mark}", ok


# ---------------------------------------------------------------- 23.14

# Moduli m1·m2 ≤ 55 keep φ ≤ 40, so the square-and-multiply lines fit the
# 512-token DSL ceiling (with 7·11 = 77 the worst record was 585 tokens,
# with 13 in the pool it was 720; 5·11 alone still reached 562 before the
# merge stepped along the larger modulus and the ladder dropped its suffix).
_CRT_POW_PAIRS = ((3, 5), (3, 7), (3, 11), (5, 7), (5, 11))

_CRT_POW_QUESTIONS = (
    "Let x be the least natural number with {c1} and {c2}. Compute x^{e} mod {M}.",
    "The least natural number x satisfies {c1} and {c2}. Find the remainder of x^{e} on division by {M}.",
    "Take the smallest natural x with {c1}, {c2}. What is x^{e} modulo {M}?",
    "For the least natural x with {c1} and {c2}, find x^{e} mod {M}.",
)

_LTE_QUESTIONS = (
    "Find the least positive integer e with 2^{t} ∣ {b}^e − 1.",
    "What is the smallest e ≥ 1 such that {b}^e ≡ 1 (mod 2^{t})?",
    "Determine the least positive exponent e for which 2^{t} divides {b}^e − 1.",
    "For b = {b}, find the least e ≥ 1 with b^e − 1 divisible by 2^{t}.",
)

_PELL_QUESTIONS = (
    "Let (x, y) be the fundamental (least positive) solution of x^2 − {D}y^2 = 1. Give (x mod {m}, y mod {m}).",
    "Find the fundamental solution (x, y) of x^2 − {D}y^2 = 1 with x, y > 0 least, and report (x mod {m}, y mod {m}).",
    "The smallest positive solution of x^2 − {D}y^2 = 1 is (x, y). Compute (x mod {m}, y mod {m}).",
)

_SQ_QUESTIONS = (
    "Find all positive integers x, y with x^2 = {n}y^2.",
    "Determine every pair of positive integers (x, y) such that x^2 = {n}y^2.",
    "Which positive integers x, y satisfy x^2 = {n}y^2? Describe all of them, or answer no solution.",
    "Solve x^2 = {n}y^2 in positive integers x, y.",
)

_SMALL_PRIMES = tuple(p for p in range(2, 200) if all(p % d for d in range(2, math.isqrt(p) + 1)))


def _factor(n: int) -> list[tuple[int, int]]:
    out = []
    for p in _SMALL_PRIMES:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            out.append((p, e))
    if n != 1:
        raise ValueError("factor outside the small-prime table")
    return out


def pell_fundamental(d: int, y_max: int) -> tuple[int, int] | None:
    for y in range(1, y_max + 1):
        x2 = d * y * y + 1
        x = math.isqrt(x2)
        if x * x == x2:
            return x, y
    return None


# Non-square D ≤ 60 whose fundamental solution has y ≤ 12, so the DSL trace's
# "no square below y" line summarises at most 11 cases and the Lean record's
# bounded search stays small.
PELL_Y_MAX = 12
_PELL_D = tuple(d for d in range(2, 61) if math.isqrt(d) ** 2 != d and pell_fundamental(d, PELL_Y_MAX) is not None)

# ---------------------------------------------------------------- 23.15

_LIN_MODULI = tuple(range(8, 61))

_LIN_QUESTIONS = (
    "Find all x modulo {m} with {a}x ≡ {b} (mod {m}), or answer no solution.",
    "Solve ${a}x\\equiv {b}\\pmod{{{m}}}$: list every residue x modulo {m}, or answer no solution.",
    "Which residues x modulo {m} satisfy {a}·x ≡ {b} (mod {m})?",
    "Determine every solution x (mod {m}) of the congruence {a}x ≡ {b} (mod {m}).",
    "List all x mod {m} such that {m} divides {a}x − {b}, or say no solution.",
)


def _fmt_set(values: list[int]) -> str:
    return "{" + ", ".join(fmt_int(v) for v in sorted(values)) + "}"


@GeneratorRegistry.register("crt_graph_drawn_23_13")
class CrtGraphDrawnGenerator(SiblingGenerator):
    STAGE = "23.13"
    BESIDE_OF = "23.3"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "crt_three_system"
    LANES = (
        ("compatible_graph", "_compatible_graph"),
        ("incompatible_graph", "_incompatible_graph"),
        ("duplicate_node", "_duplicate_node"),
        ("shared_gcd_chain", "_shared_gcd_chain"),
    )

    # -- draws: each returns the system as ((a1, m1), (a2, m2), (a3, m3))

    @staticmethod
    def _residues(rng, moduli):
        lcm = math.lcm(*moduli)
        x0 = rng.randrange(lcm)
        return tuple((x0 % m, m) for m in moduli)

    def _compatible_graph(self, rng):
        while True:
            moduli = rng.sample(_CRT_MODULI, 3)
            gcds = [math.gcd(moduli[i], moduli[j]) for i, j in ((0, 1), (0, 2), (1, 2))]
            if sum(g > 1 for g in gcds) >= 2 and not all(g > 1 for g in gcds):
                return self._draw(rng, self._residues(rng, moduli), "compatible_graph")

    def _shared_gcd_chain(self, rng):
        while True:
            moduli = rng.sample(_CRT_MODULI, 3)
            if all(math.gcd(moduli[i], moduli[j]) > 1 for i, j in ((0, 1), (0, 2), (1, 2))):
                return self._draw(rng, self._residues(rng, moduli), "shared_gcd_chain")

    def _duplicate_node(self, rng):
        while True:
            m, n = rng.sample(_CRT_MODULI, 2)
            if math.gcd(m, n) > 1:
                break
        a, _, (b, _) = self._residues(rng, (m, m, n))
        system = [a, a, (b, n)]
        rng.shuffle(system)
        return self._draw(rng, tuple(system), "duplicate_node")

    def _incompatible_graph(self, rng):
        while True:
            moduli = rng.sample(_CRT_MODULI, 3)
            pairs = [(i, j) for i, j in ((0, 1), (0, 2), (1, 2)) if math.gcd(moduli[i], moduli[j]) > 1]
            if pairs:
                break
        system = list(self._residues(rng, moduli))
        i, j = rng.choice(pairs)
        g = math.gcd(moduli[i], moduli[j])
        a, m = system[j]
        shifts = [s for s in range(1, m) if s % g != 0]
        system[j] = ((a + rng.choice(shifts)) % m, m)
        return self._draw(rng, tuple(system), "incompatible_graph")

    def _draw(self, rng, system, lane) -> Draw:
        latex = rng.random() < 0.5
        sys_text = ", ".join(_cong(a, m, latex) for a, m in system)
        question = rng.choice(_CRT_QUESTIONS).format(sys=sys_text)
        (a1, m1), (a2, m2), (a3, m3) = system
        t = (
            Trace(question, max_lines=10)
            .given(f"x≡{a1} (mod {m1}), x≡{a2} (mod {m2}), x≡{a3} (mod {m3})")
            .goal("x \\bmod M ∨ no solution")
            .route("crt_graph")
        )
        oks = []
        for i, j in ((0, 1), (0, 2), (1, 2)):
            payload, ok = _crt_edge(system[i][0], system[i][1], system[j][0], system[j][1], i + 1, j + 1)
            t = t.eval(payload)
            oks.append(ok)
        if not all(oks):
            bad = [f"e{i + 1}{j + 1}" for (i, j), ok in zip(((0, 1), (0, 2), (1, 2)), oks) if not ok]
            answer = "no solution"
            steps = t.check(f"{bad[0]} ✗ → no solution ✓").answer(answer).build()
            branch = "no solution"
            merged = None
        else:
            line1, r12, l12 = _merge_line(a1, m1, a2, m2)
            line2, r, lcm = _merge_line(r12, l12, a3, m3)
            answer = f"{fmt_int(r)} mod {fmt_int(lcm)}"
            steps = (
                t.eval(line1)
                .eval(line2)
                .check(f"{r} \\bmod {m1}={r % m1}, {r} \\bmod {m2}={r % m2}, {r} \\bmod {m3}={r % m3} ✓")
                .answer(answer)
                .build()
            )
            branch = "merge"
            merged = [r, lcm]
        return Draw(
            question=question,
            steps=steps,
            answer=answer,
            instance=[list(c) for c in system],
            branch=branch,
            data={"system": [list(c) for c in system], "merged": merged},
        )


@GeneratorRegistry.register("two_step_compositions_23_14")
class TwoStepCompositionsGenerator(SiblingGenerator):
    STAGE = "23.14"
    BESIDE_OF = "23.12"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "nt_two_step"
    LANES = (
        ("crt_then_euler", "_crt_then_euler"),
        ("lte_then_order", "_lte_then_order"),
        ("pell_then_residue", "_pell_then_residue"),
        ("square_multiplier", "_square_multiplier"),
    )

    # -- CRT pair, then Euler reduction of a power modulo m1·m2

    def _crt_then_euler(self, rng) -> Draw:
        while True:
            p, q = rng.choice(_CRT_POW_PAIRS)
            a1, a2 = rng.randrange(p), rng.randrange(q)
            modulus = p * q
            x = next(v for v in range(modulus) if v % p == a1 and v % q == a2)
            if math.gcd(x, modulus) != 1 or x == 1:
                continue
            phi = (p - 1) * (q - 1)
            e = rng.randint(phi + 2, 300)
            if e % phi == 0:
                continue
            break
        if rng.random() < 0.5:
            p, q, a1, a2 = q, p, a2, a1
        latex = rng.random() < 0.5
        question = rng.choice(_CRT_POW_QUESTIONS).format(
            c1=_cong(a1, p, latex), c2=_cong(a2, q, latex), e=e, M=modulus)
        r = e % phi
        answer_value = pow(x, e, modulus)
        t = (
            Trace(question, max_lines=24)
            .given(f"x≡{a1} (mod {p}), x≡{a2} (mod {q}), x least; x^{e} \\bmod {modulus}")
            .goal(f"x^{e} \\bmod {modulus}")
            .route("crt_then_euler")
        )
        # Step along the larger modulus, so the list has at most min(p, q) terms.
        hi, lo = ((a1, p), (a2, q)) if p > q else ((a2, q), (a1, p))
        merge, x_found, lcm = _merge_line(hi[0], hi[1], lo[0], lo[1])
        assert x_found == x and lcm == modulus
        t = (
            t.eval(merge.replace(" ⇒ x≡", " ⇒ x=").replace(f" (mod {lcm})", ""))
            .eval(f"\\gcd({x},{modulus})=1")
            .eval(f"φ({modulus})=({p}−1)·({q}−1)={phi}")
            .eval(f"{e}={e // phi}·{phi}+{r} → x^{e}≡{x}^{r} (mod {modulus})")
        )
        # square-and-multiply over the binary digits of r; the modulus is fixed
        # by the line above, so the ladder lines drop the (mod m1·m2) suffix
        powers = {1: x % modulus}
        k = 1
        while 2 * k <= r:
            prev = powers[k]
            powers[2 * k] = prev * prev % modulus
            t = t.eval(f"{x}^{2 * k}≡{prev}²={prev * prev}≡{powers[2 * k]}")
            k *= 2
        bits = [b for b in sorted(powers) if r & b]
        acc = powers[bits[0]]
        exp = bits[0]
        for b in bits[1:]:
            nxt = acc * powers[b] % modulus
            t = t.eval(f"{x}^{exp + b}≡{acc}·{powers[b]}={acc * powers[b]}≡{nxt}")
            acc, exp = nxt, exp + b
        assert acc == answer_value
        steps = (
            t.check(f"{x} \\bmod {p}={x % p}, {x} \\bmod {q}={x % q}; {x}^{r}≡{answer_value} (mod {modulus}) ✓")
            .answer(fmt_int(answer_value))
            .build()
        )
        return Draw(
            question=question, steps=steps, answer=fmt_int(answer_value),
            instance=["crt_then_euler", a1, p, a2, q, e],
            branch=f"crt_then_euler:r_bits={bin(r)[2:]}",
            data={"a1": a1, "m1": p, "a2": a2, "m2": q, "e": e, "M": modulus, "x": x},
        )

    # -- LTE (p = 2), then the least exponent

    def _lte_then_order(self, rng) -> Draw:
        b = rng.randrange(3, 100, 2)
        t_exp = rng.randint(2, 9)
        alpha, beta = _v2(b - 1), _v2(b + 1)
        if alpha >= t_exp:
            e_min, branch = 1, "e=1"
        else:
            gamma = max(1, t_exp - alpha - beta + 1)
            e_min, branch = 2 ** gamma, "even"
        assert pow(b, e_min, 2 ** t_exp) == 1 and all(pow(b, e, 2 ** t_exp) != 1 for e in range(1, e_min))
        question = rng.choice(_LTE_QUESTIONS).format(b=b, t=t_exp)
        odd_b1 = (b - 1) >> alpha
        odd_b2 = (b + 1) >> beta
        t = (
            Trace(question, max_lines=12)
            .given(f"b={b}, 2^{t_exp} ∣ b^e−1, e≥1 least")
            .goal("least e")
            .route("lte_then_order")
            .eval(f"{b}−1={b - 1}=2^{alpha}·{odd_b1} → v₂({b}−1)={alpha}")
        )
        if branch == "e=1":
            steps = (
                t.check(f"v₂({b}^1−1)={alpha}≥{t_exp} → e=1 ✓")
                .answer("1")
                .build()
            )
        else:
            need = t_exp - alpha - beta + 1
            steps = (
                t.eval(f"{b}+1={b + 1}=2^{beta}·{odd_b2} → v₂({b}+1)={beta}")
                .case(f"e odd: v₂({b}^e−1)=v₂({b}−1)={alpha}<{t_exp} ✗")
                .eval(f"e even → v₂({b}^e−1)={alpha}+{beta}+v₂(e)−1 ≥ {t_exp} ⇔ v₂(e) ≥ {t_exp}−{alpha}−{beta}+1={need}")
                .eval(f"v₂(e) ≥ max(1,{need})={max(1, need)} → e=2^{max(1, need)}={e_min}")
                .check(f"v₂({b}^{e_min}−1)={alpha}+{beta}+{max(1, need)}−1={alpha + beta + max(1, need) - 1}≥{t_exp} ✓")
                .answer(fmt_int(e_min))
                .build()
            )
        return Draw(
            question=question, steps=steps, answer=fmt_int(e_min),
            instance=["lte_then_order", b, t_exp], branch=f"lte_then_order:{branch}",
            data={"b": b, "t": t_exp},
        )

    # -- Pell fundamental solution, then its residues

    def _pell_then_residue(self, rng) -> Draw:
        d = rng.choice(_PELL_D)
        m = rng.randint(3, 13)
        x, y = pell_fundamental(d, PELL_Y_MAX)
        question = rng.choice(_PELL_QUESTIONS).format(D=d, m=m)
        answer = f"({x % m}, {y % m})"
        t = (
            Trace(question, max_lines=10)
            .given(f"x²−{d}y²=1, x,y>0 least; (x \\bmod {m}, y \\bmod {m})")
            .goal(f"(x \\bmod {m}, y \\bmod {m})")
            .route("pell_then_residue")
        )
        if y > 1:
            t = t.eval(f"y<{y}: {d}y²+1 ∉ □")
        steps = (
            t.eval(f"y={y}: {d}·{y}²+1={d * y * y + 1}={x}² → (x,y)=({x},{y})")
            .eval(f"{x}={x // m}·{m}+{x % m}, {y}={y // m}·{m}+{y % m}")
            .check(f"{x}²−{d}·{y}²={x * x}−{d * y * y}=1 ✓")
            .answer(answer)
            .build()
        )
        return Draw(
            question=question, steps=steps, answer=answer,
            instance=["pell_then_residue", d, m], branch=f"pell_then_residue:{'search' if y > 1 else 'y=1'}",
            data={"D": d, "m": m},
        )

    # -- every positive solution of x^2 = n y^2

    def _square_multiplier(self, rng) -> Draw:
        # Half the draws are squares, so each outcome ("x = ky" or "no
        # solution") is half the lane (B-R6: both outcomes under one wording).
        kind = rng.choice(("square", "square", "prime", "nonsquare"))
        if kind == "prime":
            n = rng.choice(_SMALL_PRIMES)
        elif kind == "square":
            n = rng.randint(2, 14) ** 2
        else:
            while True:
                n = rng.randint(6, 199)
                if math.isqrt(n) ** 2 != n and n not in _SMALL_PRIMES:
                    break
        question = rng.choice(_SQ_QUESTIONS).format(n=n)
        t = (
            Trace(question, max_lines=10)
            .given(f"x²={n}y², x,y∈ℤ⁺")
            .goal("all (x,y)")
            .route("residue_then_descent")
        )
        if kind == "square":
            k = math.isqrt(n)
            answer = f"x = {k}y"
            steps = (
                t.eval(f"{n}={k}² → x²=({k}y)²")
                .eval(f"x,{k}y>0 → x={k}y")
                .check(f"({k}y)²={n}y² ✓ ∀ y≥1")
                .answer(answer)
                .build()
            )
            data = {"n": n, "k": k}
        elif kind == "prime":
            answer = "no solution"
            steps = (
                t.eval(f"{n} prime, {n}∣x² → {n}∣x → x={n}z")
                .eval(f"{n}²z²={n}y² → y²={n}z² → {n}∣y")
                .eval(f"(x,y) → (z,y/{n}): y/{n}<y, same equation")
                .check(f"least y>0 descends to smaller y>0 ✗ → no solution ✓")
                .answer(answer)
                .build()
            )
            data = {"n": n, "k": None}
        else:
            q, eq = next((p, e) for p, e in _factor(n) if e % 2 == 1)
            vq = _v(q)
            answer = "no solution"
            steps = (
                t.eval(f"{n}=" + "·".join(f"{p}^{e}" if e > 1 else f"{p}" for p, e in _factor(n)))
                .eval(f"{vq}({n})={eq} odd")
                .eval(f"{vq}(x²)=2{vq}(x) even; {vq}({n}y²)={eq}+2{vq}(y) odd")
                .check(f"even≠odd ✗ → no solution ✓")
                .answer(answer)
                .build()
            )
            data = {"n": n, "k": None}
        return Draw(
            question=question, steps=steps, answer=answer,
            instance=["square_multiplier", n], branch=f"square_multiplier:{kind}", data=data,
        )


@GeneratorRegistry.register("noncoprime_linear_congruence_23_15")
class NoncoprimeLinearCongruenceGenerator(SiblingGenerator):
    STAGE = "23.15"
    BESIDE_OF = "23.2"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "noncoprime_linear_congruence"
    LANES = (("noncoprime_linear_congruence", "_noncoprime_linear_congruence"),)

    def _noncoprime_linear_congruence(self, rng) -> Draw:
        solvable = rng.random() < 0.5
        while True:
            m = rng.choice(_LIN_MODULI)
            a = rng.randint(2, m - 1)
            g = math.gcd(a, m)
            if g == 1 or g > 6 or m // g < 2:
                continue
            pool = [b for b in range(1, m) if (b % g == 0) == solvable]
            if pool:
                b = rng.choice(pool)
                break
        question = rng.choice(_LIN_QUESTIONS).format(a=a, b=b, m=m)
        t = (
            Trace(question, max_lines=10)
            .given(f"{a}x≡{b} (mod {m})")
            .goal(f"all x \\bmod {m}")
            .route("gcd_normalize")
            .eval(f"\\gcd({a},{m})={g}")
        )
        if not solvable:
            answer = "no solution"
            steps = (
                t.check(f"{b} \\bmod {g}={b % g}≠0 → {g}∤{b} → no solution ✓")
                .answer(answer)
                .build()
            )
            solutions: list[int] = []
        else:
            a1, b1, m1 = a // g, b // g, m // g
            inv = pow(a1, -1, m1) if m1 > 1 else 0
            x0 = b1 * inv % m1
            solutions = [x0 + k * m1 for k in range(g)]
            answer = _fmt_set(solutions)
            steps = (
                t.eval(f"{g}∣{b} → {a1}x≡{b1} (mod {m1})")
                .eval(f"{a1}·{inv}={a1 * inv}={a1 * inv // m1}·{m1}+1 → {a1}⁻¹≡{inv} (mod {m1})")
                .eval(f"x≡{b1}·{inv}={b1 * inv}≡{x0} (mod {m1})")
                .eval(f"x∈{{{x0}+{m1}k, k<{g}}}={{{', '.join(str(s) for s in solutions)}}}")
                .check(f"{a}·{x0}={a * x0}={a * x0 // m}·{m}+{a * x0 % m} ✓")
                .answer(answer)
                .build()
            )
        return Draw(
            question=question, steps=steps, answer=answer,
            instance=[a, b, m], branch="solvable" if solvable else "none",
            data={"a": a, "b": b, "m": m, "solutions": solutions},
        )
