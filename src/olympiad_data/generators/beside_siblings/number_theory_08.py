"""Band 8 beside siblings (tool channel: Python, STYLE.md §6.1).

Requirements: ``docs/specs/02-track-b-curriculum-and-rl/traces/band-08-number-theory/strategy.md``
§8. The old stages 8.1, 8.2, 8.5 and 8.7 are never edited (maintainer ruling R1).

- 8.8  ``boundary_residue_linear`` (beside 8.1 ``boundary_residue``, B-1). The
  old lane asks n²+n for n ≡ m−1, so the answer is 0 on every draw. The
  sibling draws the linear coefficient k of n²+kn; the answer (1−k) mod m
  varies, and k = 1 (answer 0) is a minority draw.
- 8.9  integer solvability (beside the four 8.2 lanes, B-2). One neutral
  question, ``Decide whether <equation> has an integer solution.``, and each
  of the four equation kinds draws both verdicts about half the time. Labels
  ``solution exists`` / ``no solution`` (family file §9 F-7).
- 8.10 ``candidate_class`` (beside 8.5 ``candidate_accept`` /
  ``candidate_reject``, B-5). One neutral yes/no wording; the verdict is drawn
  independently of the template. The shift r is never 0 (B-5a: no ``(n-0)``).
- 8.11 ``euclid_param_check`` (beside 8.7 ``reject_non_coprime_params`` /
  ``reject_same_parity_params``, B-9). Pairs are drawn from ranges, valid and
  invalid, under one neutral question; labels ``primitive triple`` /
  ``not primitive``. Tuples are written with ``, `` (B-10).

Traces keep the band's computational form (``$...$`` math lines with an
operation label, ``traces/computational.py``): band 8 is a computational
certification stage, so the strategy DSL does not apply here.
"""

from __future__ import annotations

import math
import random

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import ReasoningStep
from olympiad_data.generators.beside_siblings._common import Draw, SiblingGenerator, fmt_int
from olympiad_data.generators.registry import GeneratorRegistry

SOLUTION = "solution exists"
NO_SOLUTION = "no solution"


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _edge(rng: random.Random, edges: tuple[int, ...], low: int, high: int, p: float) -> int:
    return rng.choice(edges) if rng.random() < p else rng.randint(low, high)


def _signed(x: int) -> str:
    """A factor inside a product: parenthesised when negative."""
    return f"({x})" if x < 0 else str(x)


# ------------------------------------------------------------------ 8.8

_Q_88 = (
    "If $n \\equiv {r} \\pmod{{{m}}}$, find $n^2+{k}n \\pmod{{{m}}}$.",
    "Reduce $n^2+{k}n$ modulo {m} from the boundary class $n\\equiv {r}$.",
    "Given $n\\equiv {r}\\pmod{{{m}}}$, compute the residue of $n^2+{k}n$ modulo {m}.",
)


@GeneratorRegistry.register("boundary_residue_linear_8_8")
class BoundaryResidueLinearGenerator(SiblingGenerator):
    STAGE = "8.8"
    BESIDE_OF = "8.1"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "b8_boundary_residue_linear"
    LANES = (("boundary_residue_linear", "_boundary_residue_linear"),)

    def _boundary_residue_linear(self, rng: random.Random) -> Draw:
        while True:
            m = _edge(rng, (9, 10, 99, 100, 999, 1000), 7, 60, p=0.35)
            k = 1 if rng.random() < 0.15 else rng.randint(3, min(m - 1, 40))
            r = m - 1
            ans = (1 - k) % m
            # An answer equal to a question number would be a copy: k = 2 gives
            # r itself, 2k ≡ 1 gives k, and k = m − 1 gives the exponent 2.
            if ans not in (r, k, m, 2):
                break
        question = rng.choice(_Q_88).format(r=fmt_int(r), m=fmt_int(m), k=fmt_int(k))
        low = 1 - k
        steps = [
            _step(f"{fmt_int(r)}={fmt_int(m)}-1\\equiv -1 \\pmod{{{fmt_int(m)}}}", "boundary_residue"),
            _step(f"n^2+{k}n\\equiv (-1)^2+{k}(-1) \\pmod{{{fmt_int(m)}}}", "substitute_residue"),
            _step(f"(-1)^2+{k}(-1)=1-{k}={low}", "evaluate"),
        ]
        if low < 0:
            steps.append(_step(f"{low}+{fmt_int(m)}={fmt_int(ans)}", "reduce"))
        steps.append(_step(f"n^2+{k}n\\equiv {fmt_int(ans)} \\pmod{{{fmt_int(m)}}}", "conclude"))
        return Draw(
            question=question, steps=tuple(steps), answer=fmt_int(ans),
            instance=[m, k], branch="k=1" if k == 1 else "k>1",
            data={"m": m, "k": k, "r": r},
        )


# ------------------------------------------------------------------ 8.9

_Q_89 = (
    "Decide whether {eq} has an integer solution.",
    "Does {eq} have an integer solution?",
    "Is there an integer solution of {eq}?",
)


def _factor(n: int) -> list[tuple[int, int]]:
    out, p = [], 2
    while p * p <= n:
        e = 0
        while n % p == 0:
            n //= p
            e += 1
        if e:
            out.append((p, e))
        p += 1
    if n > 1:
        out.append((n, 1))
    return out


def _two_square_witness(n: int) -> tuple[int, int] | None:
    for a in range(math.isqrt(n) + 1):
        b2 = n - a * a
        b = math.isqrt(b2)
        if b * b == b2 and a <= b:
            return a, b
    return None


@GeneratorRegistry.register("integer_solvability_8_9")
class IntegerSolvabilityGenerator(SiblingGenerator):
    STAGE = "8.9"
    BESIDE_OF = "8.2"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "b8_integer_solvability"
    LANES = (
        ("sum_two_squares", "_sum_two_squares"),
        ("square_congruence", "_square_congruence"),
        ("linear_congruence", "_linear_congruence"),
        ("crt_pair", "_crt_pair"),
    )

    @staticmethod
    def _ask(rng: random.Random, eq: str) -> str:
        return rng.choice(_Q_89).format(eq=eq)

    def _sum_two_squares(self, rng: random.Random) -> Draw:
        want = rng.random() < 0.5
        while True:
            n = rng.randint(10, 2000)
            if (_two_square_witness(n) is not None) == want:
                break
        question = self._ask(rng, f"$x^2+y^2={fmt_int(n)}$")
        fac = _factor(n)
        fac_text = "\\cdot ".join(f"{fmt_int(p)}^{{{e}}}" if e > 1 else fmt_int(p) for p, e in fac)
        bad = [(p, e) for p, e in fac if p % 4 == 3]
        listed = ", ".join(f"v_{{{p}}}={e}" for p, e in bad) if bad else "\\varnothing"
        head = f"{fmt_int(n)}\\in \\mathbb{{P}}" if len(fac) == 1 and fac[0][1] == 1 else f"{fmt_int(n)}={fac_text}"
        steps = [
            _step(head, "factor"),
            _step(f"p\\equiv 3 \\pmod{{4}}:\\ {listed}", "classify_primes"),
        ]
        odd = [(p, e) for p, e in bad if e % 2 == 1]
        if odd:
            p, e = odd[0]
            steps.append(_step(f"v_{{{p}}}({fmt_int(n)})={e}\\equiv 1 \\pmod{{2}} \\Rightarrow \\bot", "contradiction"))
            answer, witness = NO_SOLUTION, None
        else:
            a, b = _two_square_witness(n)
            steps.append(_step("v_{p}\\equiv 0 \\pmod{2}\\ \\forall p\\equiv 3 \\pmod{4}", "criterion"))
            steps.append(_step(f"{a}^2+{b}^2={fmt_int(a * a)}+{fmt_int(b * b)}={fmt_int(n)}", "witness"))
            answer, witness = SOLUTION, [a, b]
        return Draw(question=question, steps=tuple(steps), answer=answer, instance=["sum_two_squares", n],
                    branch=answer, data={"kind": "sum_two_squares", "n": n, "witness": witness})

    def _square_congruence(self, rng: random.Random) -> Draw:
        want = rng.random() < 0.5
        while True:
            m = rng.randint(5, 24)
            squares = sorted({x * x % m for x in range(m)})
            pool = [t for t in range(2, m) if (t in squares) == want]
            if pool:
                break
        t = rng.choice(pool)
        question = self._ask(rng, f"$x^2\\equiv {t}\\pmod{{{m}}}$")
        half = m // 2
        table = ", ".join(f"{x}^2\\equiv {x * x % m}" for x in range(half + 1))
        sq_set = "\\{" + ", ".join(str(s) for s in squares) + "\\}"
        steps = [
            _step(f"({m}-x)^2\\equiv x^2 \\pmod{{{m}}}", "symmetry"),
            _step(f"{table} \\pmod{{{m}}}", "residue_table"),
            _step(f"x^2 \\bmod {m}\\in {sq_set}", "collect"),
        ]
        if want:
            w = next(x for x in range(half + 1) if x * x % m == t)
            steps.append(_step(f"{t}\\in {sq_set}:\\ {w}^2\\equiv {t} \\pmod{{{m}}}", "witness"))
            answer = SOLUTION
        else:
            steps.append(_step(f"{t}\\notin {sq_set} \\Rightarrow \\bot", "contradiction"))
            answer = NO_SOLUTION
        return Draw(question=question, steps=tuple(steps), answer=answer, instance=["square_congruence", m, t],
                    branch=answer, data={"kind": "square_congruence", "m": m, "t": t})

    def _linear_congruence(self, rng: random.Random) -> Draw:
        want = rng.random() < 0.5
        while True:
            m = _edge(rng, (100, 1000), 6, 60, p=0.1)
            a = rng.randint(2, m - 1)
            g = math.gcd(a, m)
            if g == 1 and (not want or rng.random() < 0.6):
                continue  # a unit coefficient always solves; keep it a minority of yes draws
            pool = [b for b in range(1, m) if (b % g == 0) == want and b != a]
            if pool:
                break
        b = rng.choice(pool)
        question = self._ask(rng, f"${fmt_int(a)}x\\equiv {fmt_int(b)}\\pmod{{{fmt_int(m)}}}$")
        q, rem = divmod(b, g)
        steps = [
            _step(f"g=\\gcd({fmt_int(a)}, {fmt_int(m)})={g}", "gcd"),
            _step(f"\\exists x \\Leftrightarrow {g}\\mid {fmt_int(b)}", "divisibility_gate"),
            _step(f"{fmt_int(b)}={g}\\cdot {fmt_int(q)}+{rem}", "divide"),
        ]
        if rem == 0:
            steps.append(_step(f"{g}\\mid {fmt_int(b)}", "accept"))
            answer = SOLUTION
        else:
            steps.append(_step(f"{g}\\nmid {fmt_int(b)} \\Rightarrow \\bot", "contradiction"))
            answer = NO_SOLUTION
        return Draw(question=question, steps=tuple(steps), answer=answer,
                    instance=["linear_congruence", a, b, m], branch=answer,
                    data={"kind": "linear_congruence", "a": a, "b": b, "m": m})

    def _crt_pair(self, rng: random.Random) -> Draw:
        want = rng.random() < 0.5
        while True:
            m, n = rng.randint(4, 40), rng.randint(4, 40)
            g = math.gcd(m, n)
            if m == n or (g == 1 and (not want or rng.random() < 0.6)):
                continue
            a, b = rng.randint(0, m - 1), rng.randint(0, n - 1)
            if a != b and ((b - a) % g == 0) == want:
                break
        question = self._ask(rng, f"the system $x\\equiv {a}\\pmod{{{m}}}$, $x\\equiv {b}\\pmod{{{n}}}$")
        d = b - a
        q, rem = divmod(d, g)
        steps = [
            _step(f"g=\\gcd({m}, {n})={g}", "gcd"),
            _step(f"\\exists x \\Leftrightarrow {g}\\mid {b}-{a}", "compatibility_gate"),
            _step(f"{b}-{a}={d}={g}\\cdot {_signed(q)}+{rem}", "divide"),
        ]
        if rem == 0:
            steps.append(_step(f"{g}\\mid {d}", "accept"))
            answer = SOLUTION
        else:
            steps.append(_step(f"{g}\\nmid {d} \\Rightarrow \\bot", "contradiction"))
            answer = NO_SOLUTION
        return Draw(question=question, steps=tuple(steps), answer=answer,
                    instance=["crt_pair", a, m, b, n], branch=answer,
                    data={"kind": "crt_pair", "a": a, "m": m, "b": b, "n": n})


# ------------------------------------------------------------------ 8.10

_Q_810 = (
    "Does $n\\equiv {c}\\pmod{{{m}}}$ satisfy ${m}\\mid {a}(n-{r})$?",
    "Is ${m}\\mid {a}(n-{r})$ true for every $n\\equiv {c}\\pmod{{{m}}}$?",
    "For $n\\equiv {c}\\pmod{{{m}}}$, decide whether ${m}\\mid {a}(n-{r})$.",
)


@GeneratorRegistry.register("candidate_class_8_10")
class CandidateClassGenerator(SiblingGenerator):
    STAGE = "8.10"
    BESIDE_OF = "8.5"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "b8_candidate_class"
    LANES = (("candidate_class", "_candidate_class"),)

    def _candidate_class(self, rng: random.Random) -> Draw:
        want = rng.random() < 0.5
        while True:
            m = _edge(rng, (12, 24, 100, 1000), 6, 60, p=0.35)
            a = rng.randint(2, min(18, m - 1))
            g = math.gcd(a, m)
            r = rng.randint(1, m - 1)
            reduced = m // g
            pool = [c for c in range(m) if c != r and ((c - r) % reduced == 0) == want]
            if pool:
                break
        c = rng.choice(pool)
        question = rng.choice(_Q_810).format(c=fmt_int(c), m=fmt_int(m), a=fmt_int(a), r=fmt_int(r))
        d = c - r
        q, rem = divmod(d, reduced)
        steps = [
            _step(f"g=\\gcd({a}, {fmt_int(m)})={g}", "gcd"),
            _step(f"{fmt_int(m)}\\div {g}={fmt_int(reduced)}", "reduce_modulus"),
            _step(f"{fmt_int(m)}\\mid {a}(n-{fmt_int(r)}) \\Leftrightarrow n\\equiv {fmt_int(r)} \\pmod{{{fmt_int(reduced)}}}",
                  "reduced_gate"),
            _step(f"{fmt_int(c)}-{fmt_int(r)}={fmt_int(d).replace('−', '-')}={fmt_int(reduced)}\\cdot {_signed(q)}+{fmt_int(rem)}",
                  "remainder"),
        ]
        if rem == 0:
            steps.append(_step(f"{fmt_int(rem)}=0", "accept"))
            answer = "yes"
        else:
            steps.append(_step(f"{fmt_int(rem)}\\ne 0 \\Rightarrow \\bot", "reject"))
            answer = "no"
        return Draw(question=question, steps=tuple(steps), answer=answer, instance=[c, m, a, r],
                    branch=answer, data={"c": c, "m": m, "a": a, "r": r})


# ------------------------------------------------------------------ 8.11

_Q_811 = (
    "Do Euclid parameters $m={m}, n={n}$ produce a primitive triple?",
    "Is the triple $(m^2-n^2, 2mn, m^2+n^2)$ for $m={m}, n={n}$ primitive?",
    "Decide whether $m={m}, n={n}$ in Euclid's formula give a primitive Pythagorean triple.",
)


@GeneratorRegistry.register("euclid_param_check_8_11")
class EuclidParamCheckGenerator(SiblingGenerator):
    STAGE = "8.11"
    BESIDE_OF = "8.7"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "b8_euclid_param_check"
    LANES = (("euclid_param_check", "_euclid_param_check"),)

    def _euclid_param_check(self, rng: random.Random) -> Draw:
        roll = rng.random()
        kind = "valid" if roll < 0.5 else "non_coprime" if roll < 0.75 else "same_parity"
        while True:
            m = rng.randint(2, 60)
            n = rng.randint(1, m - 1)
            g, d = math.gcd(m, n), m - n
            got = "valid" if g == 1 and d % 2 == 1 else "non_coprime" if g > 1 else "same_parity"
            if got == kind:
                break
        question = rng.choice(_Q_811).format(m=m, n=n)
        big_a, big_b, big_c = m * m - n * n, 2 * m * n, m * m + n * n
        steps = [
            _step(f"\\gcd({m}, {n})={g}", "gcd"),
            _step(f"{m}-{n}={d}\\equiv {d % 2} \\pmod{{2}}", "parity"),
            _step(f"(m^2-n^2, 2mn, m^2+n^2)=({fmt_int(big_a)}, {fmt_int(big_b)}, {fmt_int(big_c)})", "euclid_formula"),
        ]
        if kind == "valid":
            steps.append(_step(f"g=1\\wedge {d}\\equiv 1 \\pmod{{2}} \\Rightarrow \\gcd({fmt_int(big_a)}, {fmt_int(big_b)}, "
                               f"{fmt_int(big_c)})=1", "criterion"))
            answer = "primitive triple"
        elif kind == "non_coprime":
            steps.append(_step(f"{g}^2={g * g}\\mid {fmt_int(big_a)}, {fmt_int(big_b)}, {fmt_int(big_c)}", "common_factor"))
            answer = "not primitive"
        else:
            steps.append(_step(f"2\\mid {fmt_int(big_a)}, {fmt_int(big_b)}, {fmt_int(big_c)}", "common_factor"))
            answer = "not primitive"
        return Draw(question=question, steps=tuple(steps), answer=answer, instance=[m, n], branch=kind,
                    data={"m": m, "n": n})
