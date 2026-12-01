"""Half-drop siblings of five proof-machinery ``core`` lanes (HD-B, maintainer ruling 2026-09-27).

Requirement: ``docs/specs/02-track-b-curriculum-and-rl/traces/band-24-27-proof-machinery/proof-machinery.md``
§8 B-1, B-2, B-10, and the half-drop ruling of 2026-09-27: a lane whose
``exclude:`` predicate drops more than half of the old stage's draws is bad
data, so a new stage teaches the same mathematics with question templates
that are ALL good. The old stages are never edited (maintainer ruling R1).

=====  ======  ================================================================
new    parent  why the parent's dropped draws are bad, and what the sibling does
=====  ======  ================================================================
24.22  24.2    6 of 8 templates say "do not prove" / "leave the proof for later"
               while the tool channel proves (B-1). Every sibling template asks
               for the inequality a²+b² ≥ 2ab from (a−b)² ≥ 0 with both sides
               evaluated. a, b in [2, 99].
24.23  24.8    7 of 8 templates do not fix the witness ("find a witness n"), and
               every n ≡ 0, −1 (mod k) works, so the trace shape is not fixed
               by the question (B-10). Every sibling template states the witness
               n = w, drawn as w = j·k or w = j·k − 1 (j in 1..3), so the witness
               varies and the answer f(w) is computed, never printed.
24.24  24.15   3 of 4 templates do not define the normal form (B-2). Every
               sibling template defines it (kx = m, k > 0, gcd(k, m) = 1). The
               equation sits in a ``$…$`` span, coefficients in ±[2, 12].
26.19  26.2    6 of 8 templates do not say what S sums (B-2), and the 2 kept
               ones print the closed form (claim-echo). Every sibling template
               states the sum Σ_{i<n} (a + d·i); the closed form e·n² + f·n is
               computed, never printed. d even in [4, 40], |a − d/2| ≥ 2.
26.20  26.5    6 of 8 templates leave lpd undefined or do not state the process
               (B-2). Every sibling template defines the move n → n − lpd(n)
               with lpd(n) the largest divisor of n below n, and asks for the
               number of moves to 1. Start n in [6, 300].
=====  ======  ================================================================

Answers are in the canonical sibling notation (STYLE.md §3.1). Every value a
trace line states is computed from the question's numbers; no draw is
dropped, so the tool lanes need no ``exclude:`` or ``degenerate:`` predicate.
"""

from __future__ import annotations

import math
import random

from olympiad_data.core.types import Domain
from olympiad_data.generators.beside_siblings._common import MINUS, Draw, SiblingGenerator, fmt_int
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace

# Ranges (module constants so the tests read the same numbers).
AB_MIN, AB_MAX = 2, 99  # 24.22
K_MIN, K_MAX = 2, 99  # 24.23 constant term
J_MAX = 3  # 24.23 witness multiple
COEF_MAX = 12  # 24.24 |x-coefficient| in [2, COEF_MAX]
CONST_MAX = 30  # 24.24 constant magnitude in [1, CONST_MAX]
E_MIN, E_MAX = 2, 20  # 26.19 half the common difference
A_MAX = 60  # 26.19 first term in [1, A_MAX]
N_MIN, N_MAX = 6, 300  # 26.20 start value


def smallest_prime_factor(n: int) -> int:
    for p in range(2, math.isqrt(n) + 1):
        if n % p == 0:
            return p
    return n


def lpd_run(n0: int) -> list[tuple[int, int, int, int]]:
    """(n, spf(n), lpd(n), n − lpd(n)) for every move of n → n − lpd(n) until 1."""
    out = []
    n = n0
    while n > 1:
        p = smallest_prime_factor(n)
        d = n // p
        out.append((n, p, d, n - d))
        n -= d
    return out


def _signed(v: int) -> str:
    return (MINUS if v < 0 else "") + str(abs(v))


def _par(v: int) -> str:
    return f"({_signed(v)})" if v < 0 else str(v)


def _lin(a: int, b: int) -> str:
    """`ax ± |b|` with U+2212 for every minus (the question's equation side)."""
    op = "+" if b > 0 else MINUS
    return f"{_signed(a)}x {op} {abs(b)}"


def _kx(k: int) -> str:
    """`kx` with the coefficient 1 dropped (`x`, `−x`, `8x`, `−8x`)."""
    if k == 1:
        return "x"
    if k == -1:
        return f"{MINUS}x"
    return f"{_signed(k)}x"


def poly2(e: int, f: int, var: str = "n") -> str:
    """`e·var^2 ± |f|·var` in the sibling answer spelling (e ≥ 2, |f| ≥ 2)."""
    op = "+" if f > 0 else MINUS
    return f"{e}{var}^2 {op} {abs(f)}{var}"


def _poly2_trace(e: int, f: int, var: str) -> str:
    op = "+" if f > 0 else MINUS
    return f"{e}{var}²{op}{abs(f)}{var}"


# --------------------------------------------------------------------- 24.22


@GeneratorRegistry.register("square_nonneg_bound_24_22")
class SquareNonnegBoundGenerator(SiblingGenerator):
    STAGE = "24.22"
    BESIDE_OF = "24.2"
    DOMAIN = Domain.ALGEBRA
    FAMILY = "hd_square_nonneg_bound"
    LANES = (("square_nonneg_bound", "_lane"),)

    QUESTIONS = (
        "Let a = {a} and b = {b}. From (a − b)^2 ≥ 0, derive a^2 + b^2 ≥ 2ab and state it with both sides evaluated.",
        "For a = {a} and b = {b}, expand (a − b)^2 ≥ 0 into a^2 + b^2 ≥ 2ab and give both sides as numbers.",
        "Take a = {a} and b = {b}. Evaluate a^2 + b^2 and 2ab, and state the inequality between them that (a − b)^2 ≥ 0 proves.",
        "With a = {a} and b = {b}, prove a^2 + b^2 ≥ 2ab from (a − b)^2 = a^2 − 2ab + b^2 ≥ 0, with each side written as a number.",
    )

    def _lane(self, rng: random.Random) -> Draw:
        a = rng.randint(AB_MIN, AB_MAX)
        b = rng.randint(AB_MIN, AB_MAX)
        template = rng.randrange(len(self.QUESTIONS))
        question = self.QUESTIONS[template].format(a=a, b=b)
        diff = a - b
        sq = diff * diff
        lhs = a * a + b * b
        rhs = 2 * a * b
        answer = f"{fmt_int(lhs)} ≥ {fmt_int(rhs)}"
        steps = (
            Trace(question, max_lines=9)
            .given(f"a={a}, b={b}, a,b∈ℝ")
            .goal("a²+b²≥2ab, both sides evaluated")
            .route("square_nonneg")
            .eval(f"(a−b)²=({a}−{b})²={_par(diff)}²={fmt_int(sq)}≥0")
            .rw("(a−b)²=a²−2ab+b² → a²+b²=2ab+(a−b)²")
            .eval(f"a²+b²={fmt_int(a * a)}+{fmt_int(b * b)}={fmt_int(lhs)}")
            .eval(f"2ab=2·{a}·{b}={fmt_int(rhs)}")
            .check(f"{fmt_int(lhs)}−{fmt_int(rhs)}={fmt_int(sq)}=(a−b)²≥0 ✓")
            .answer(answer)
            .build()
        )
        return Draw(question=question, steps=steps, answer=answer, instance=[a, b], branch="core",
                    data={"a": a, "b": b, "template": template})


# --------------------------------------------------------------------- 24.23


@GeneratorRegistry.register("exists_witness_value_24_23")
class ExistsWitnessValueGenerator(SiblingGenerator):
    STAGE = "24.23"
    BESIDE_OF = "24.8"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "hd_exists_witness_value"
    LANES = (("exists_witness_value", "_lane"),)

    QUESTIONS = (
        "Prove that n^2 + n + {k} is composite for some natural n, using the witness n = {w}. Give its value at n = {w}.",
        "Show that n^2 + n + {k} is not prime for some natural n: evaluate it at the witness n = {w} and give the value.",
        "For f(n) = n^2 + n + {k}, compute f({w}) and factor it to prove that f(n) is composite for some natural n.",
        "The claim is that n^2 + n + {k} is composite for some natural n. Certify it with the witness n = {w} and state the value there.",
    )

    def _lane(self, rng: random.Random) -> Draw:
        k = rng.randint(K_MIN, K_MAX)
        j = rng.randint(1, J_MAX)
        shift = rng.randint(0, 1)  # w = j·k (shift 0) or w = j·k − 1 (shift 1)
        w = j * k - shift
        template = rng.randrange(len(self.QUESTIONS))
        question = self.QUESTIONS[template].format(k=k, w=w)
        value = w * w + w + k
        cof = value // k
        assert k * cof == value and cof >= 2
        mult = w if shift == 0 else w + 1
        mult_line = f"{w}={j}·{k}" if shift == 0 else f"{w}+1={mult}={j}·{k}"
        steps = (
            Trace(question, max_lines=9)
            .given(f"f(n)=n²+n+{k}, n∈ℕ; witness n={w}")
            .goal(f"∃n∈ℕ: f(n) composite; value f({w})")
            .route("exists_witness")
            .eval(f"f({w})={w}²+{w}+{k}={fmt_int(w * w)}+{w}+{k}={fmt_int(value)}")
            .rw(f"f({w})={w}·{w + 1}+{k}; {mult_line} → {k}∣{w}·{w + 1}")
            .eval(f"{fmt_int(value)}={k}·{fmt_int(cof)}")
            .check(f"1<{k}<{fmt_int(value)} ∧ 1<{fmt_int(cof)} → f({w}) composite ✓")
            .answer(fmt_int(value))
            .build()
        )
        return Draw(question=question, steps=steps, answer=fmt_int(value), instance=[k, w], branch="core",
                    data={"k": k, "w": w, "template": template})


# --------------------------------------------------------------------- 24.24


@GeneratorRegistry.register("linear_normal_form_24_24")
class LinearNormalFormGenerator(SiblingGenerator):
    STAGE = "24.24"
    BESIDE_OF = "24.15"
    DOMAIN = Domain.ALGEBRA
    FAMILY = "hd_linear_normal_form"
    LANES = (("linear_normal_form", "_lane"),)

    QUESTIONS = (
        "Rewrite ${eq}$ in the form kx = m with integers k > 0 and gcd(k, m) = 1.",
        "Normalize the linear equation ${eq}$: collect x on the left and the constants on the right, divide by the gcd, and make the x-coefficient positive. State the result as kx = m.",
        "The equation ${eq}$ holds for a rational x exactly when kx = m for integers k > 0 and m with gcd(k, m) = 1. Find kx = m.",
        "Bring ${eq}$ to the normal form kx = m: one x-term on the left, a constant on the right, no common factor, and a positive coefficient k.",
    )

    @staticmethod
    def _coef(rng: random.Random) -> int:
        return rng.choice((-1, 1)) * rng.randint(2, COEF_MAX)

    def _lane(self, rng: random.Random) -> Draw:
        a = self._coef(rng)
        c = self._coef(rng)
        while c == a:
            c = self._coef(rng)
        b = rng.choice((-1, 1)) * rng.randint(1, CONST_MAX)
        d = rng.choice((-1, 1)) * rng.randint(1, CONST_MAX)
        eq = f"{_lin(a, b)} = {_lin(c, d)}"
        template = rng.randrange(len(self.QUESTIONS))
        question = self.QUESTIONS[template].format(eq=eq)
        k0, m0 = a - c, d - b
        g = math.gcd(k0, m0)  # k0 ≠ 0, so g ≥ 1
        k1, m1 = k0 // g, m0 // g
        sgn = -1 if k1 < 0 else 1
        k, m = sgn * k1, sgn * m1
        answer = f"{_kx(k)} = {_signed(m)}"
        sign_line = (f"{_signed(k1)}<0 → ×({MINUS}1) → {_kx(k)}={_signed(m)}" if k1 < 0
                     else f"{k1}>0 → {_kx(k)}={_signed(m)}")
        steps = (
            Trace(question, max_lines=9)
            .given(f"{_lin(a, b)} = {_lin(c, d)}; x∈ℚ")
            .goal("kx=m; k>0; \\gcd(k,m)=1")
            .route("lean_normal_form")
            .rw(f"({_signed(a)}−{_par(c)})x={_signed(d)}−{_par(b)} → {_kx(k0)}={_signed(m0)}")
            .eval(f"\\gcd({abs(k0)},{abs(m0)})={g} → {_kx(k1)}={_signed(m1)}")
            .eval(sign_line)
            .check(f"k={k}>0; \\gcd({k},{abs(m)})=1 ✓")
            .answer(answer)
            .build()
        )
        return Draw(question=question, steps=steps, answer=answer, instance=[a, b, c, d], branch="core",
                    data={"a": a, "b": b, "c": c, "d": d, "template": template})


# --------------------------------------------------------------------- 26.19


@GeneratorRegistry.register("arith_sum_closed_form_26_19")
class ArithSumClosedFormGenerator(SiblingGenerator):
    STAGE = "26.19"
    BESIDE_OF = "26.2"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "hd_arith_sum_closed_form"
    LANES = (("arith_sum_closed_form", "_lane"),)

    QUESTIONS = (
        "Let S(n) be the sum of {a} + {d}i over i = 0, 1, …, n − 1. Find S(n) as a polynomial in n and prove it by weak induction on n ≥ 1.",
        "S(n) is the sum of the first n terms of the arithmetic progression with first term {a} and common difference {d}. Give S(n) as a polynomial in n and prove it by weak induction from n = 1.",
        "The terms {a} + {d}i for i from 0 to n − 1 add up to S(n). State S(n) as a polynomial in n and prove it by weak induction, with base case n = 1.",
        "For S(n) = Σ_{{i<n}} ({a} + {d}i), prove a closed form by weak induction on n ≥ 1 and state it as a polynomial in n.",
    )

    def _lane(self, rng: random.Random) -> Draw:
        e = rng.randint(E_MIN, E_MAX)
        d = 2 * e
        a = rng.randint(1, A_MAX)
        while abs(a - e) < 2:
            a = rng.randint(1, A_MAX)
        f = a - e
        template = rng.randrange(len(self.QUESTIONS))
        question = self.QUESTIONS[template].format(a=a, d=d)
        answer = f"S(n) = {poly2(e, f)}"
        k1 = 2 * e + f  # coefficient of k in S(k+1) after collecting
        const = e + f  # = a
        steps = (
            Trace(question, max_lines=10)
            .given(f"S(n)=Σ_{{i<n}} ({a}+{d}i), n≥1")
            .goal("S(n)=e·n²+f·n")
            .route("weak_induction")
            .eval(f"S(n)={a}n+{d}·n(n−1)/2={a}n+{e}n²−{e}n={_poly2_trace(e, f, 'n')}")
            .atom("induct_on", "var=n; base=1; step_var=k; hyp=weak")
            .atom("base_case", f"S(1)={a}={e}·1²{'+' if f > 0 else MINUS}{abs(f)}·1 ✓")
            .atom("ind_hyp", f"range=k: S(k)={_poly2_trace(e, f, 'k')}")
            .atom("ind_step", f"S(k+1)={_poly2_trace(e, f, 'k')}+({a}+{d}k)={e}k²+{k1}k+{const}"
                  f"={e}(k+1)²{'+' if f > 0 else MINUS}{abs(f)}(k+1) ✓")
            .check(f"S(n)={_poly2_trace(e, f, 'n')} ∀n≥1 ✓")
            .answer(answer)
            .build()
        )
        return Draw(question=question, steps=steps, answer=answer, instance=[a, d], branch="core",
                    data={"a": a, "d": d, "template": template})


# --------------------------------------------------------------------- 26.20


@GeneratorRegistry.register("lpd_move_count_26_20")
class LpdMoveCountGenerator(SiblingGenerator):
    STAGE = "26.20"
    BESIDE_OF = "26.5"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "hd_lpd_move_count"
    LANES = (("lpd_move_count", "_lane"),)

    QUESTIONS = (
        "Start at n = {n0}. A move replaces n by n − lpd(n), where lpd(n) is the largest divisor of n that is less than n. How many moves bring n to 1?",
        "Let lpd(n) be the largest proper divisor of n, the largest divisor below n. Starting from {n0}, apply n → n − lpd(n) until n = 1 and count the moves.",
        "From {n0}, repeatedly subtract the largest divisor of the current number that is smaller than the number itself. How many subtractions reach 1?",
        "Starting at {n0}, the map n → n − lpd(n), with lpd(n) the largest divisor of n below n, strictly decreases n. After how many moves is n = 1?",
    )

    def _lane(self, rng: random.Random) -> Draw:
        n0 = rng.randint(N_MIN, N_MAX)
        template = rng.randrange(len(self.QUESTIONS))
        question = self.QUESTIONS[template].format(n0=n0)
        run = lpd_run(n0)
        moves = len(run)
        trace = (
            Trace(question, max_lines=len(run) + 6)
            .given(f"start={n0}; n → n−lpd(n); lpd(n)=n÷p, p=\\min\\{{q∈ℙ: q∣n\\}}")
            .goal("moves until n=1")
            .route("monovariant")
            .atom("inv", "μ(n)=n∈ℕ; lpd(n)≥1 → n−lpd(n)<n")
        )
        for n, p, d, nxt in run:
            trace = trace.eval(f"{n}={p}·{d} → {n}−{d}={nxt}")
        steps = trace.check(f"n=1 after {moves} moves ✓").answer(str(moves)).build()
        return Draw(question=question, steps=steps, answer=str(moves), instance=[n0], branch="core",
                    data={"n0": n0, "template": template})
