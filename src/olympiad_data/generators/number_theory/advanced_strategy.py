"""Stage 16 advanced number-theory strategy generators (16.1-16.8).

2026-07-20 trace-grammar rewrite (band A, ImplA3). The old ``signals:`` /
``legal_transform:`` liturgy skeleton and the proof-band pseudo-ops
(``choose_modulus:``, ``precondition_check:``, ``jump:``, ``bound:``,
``construct:`` as a bare assertion) are DELETED. Every trace is built through
:class:`olympiad_data.generators.trace_dsl.Trace` (closed canonical op
vocabulary, grounded literals, computed answers, a ``check:``/``qed:`` leaf).

Defect fixes landed here:

- **16.1 verdict collapse → solve-or-reject MIX.** Each modular-obstruction lane
  now samples solvable and unsolvable instances ~50/50. The answer is a computed
  witness (root set / pair) when solvable, ``no solution`` when the residue table
  or mod-4 argument rules it out. The model must run the table, not pattern-match
  the question frame.
- **16.3 magic jumps → powers shown.** Euler/Fermat reductions expose the reduced
  exponent AND a power ladder (t¹, t², …) reducing modulo the modulus; orders show
  the ascending powers until the first return.
- **16.7 inverse magic jump → derivation shown.** The modular inverse is exhibited
  with the product certificate ``value·u = k·m + 1`` rather than materialising.
- **16.8 magnitudes capped** (factor products ≤ 100) so the answer is a short pair
  list, not dozens of pairs.
- **16.4** keeps ImplA2's honest minimal-descent structure (no fabricated measure);
  the trace body is now canonical but retains the exact divisibility substrings the
  descent oracle recomputes.

The certification oracle (certification/oracles/number_theory.py) recomputes each
answer from the honest generated data and refutes wrong or out-of-range claims.
"""

from __future__ import annotations

import math
import random
from typing import Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace

__all__ = [
    "ModularObstructionGenerator",
    "ValuationLiftingGenerator",
    "OrderModuloGenerator",
    "InfiniteDescentGenerator",
    "VietaJumpingGenerator",
    "GcdNormalizationGenerator",
    "CrtConstructionGenerator",
    "BoundingIntegerSolutionsGenerator",
]


_BORDERS = (0, 1, 2, 3, 4, 5, 9, 10, 11, 24, 25, 99, 100, 101, 999, 1_000)
_POS_BORDERS = (1, 2, 3, 4, 5, 9, 10, 11, 24, 25, 99, 100, 101, 999, 1_000)

_SUP = {"0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹", "-": "⁻"}


def _sup(value: int) -> str:
    return "".join(_SUP[ch] for ch in str(value))


def _fmt(value: int) -> str:
    return f"{value:,}"


def _fmt_set(values) -> str:
    return "{" + ", ".join(_fmt(value) for value in sorted(values)) + "}"


def _fmt_pairs(pairs) -> str:
    return "{" + ", ".join(f"({_fmt(x)}, {_fmt(y)})" for x, y in pairs) + "}"


def _fmt_residue_ledger(pairs) -> str:
    return "{" + ", ".join(f"{_fmt(exponent)}->{_fmt(residue)}" for exponent, residue in pairs) + "}"


# Legacy helpers retained for the 16.9-18 theorem_families.py generators (not part
# of the 16.1-8 rewrite). Do NOT use in new 16.1-8 traces — they emit the old
# ``legal_transform:`` skeleton the canonical grammar deletes.
def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


_LEGALITY_PAYLOADS = {
    "bounding_integer_solutions": "legal_transform: finite range/witness bound checked",
    "crt_construction": "legal_transform: modulus compatibility gate checked",
    "gcd_normalization": "legal_transform: common-divisor normalization gate checked",
    "infinite_descent": "legal_transform: positive smaller-measure gate checked",
    "modular_obstruction": "legal_transform: residue classes exhausted",
    "order_modulo": "legal_transform: periodic reduction preconditions checked",
    "proof_assembly": "legal_transform: lemma dependencies checked",
    "theorem_recognition_mixed": "legal_transform: theorem preconditions checked",
    "valuation_lifting": "legal_transform: valuation domain/divisibility gate checked",
    "vieta_jumping": "legal_transform: positive-root descent gate checked",
}


def _strategy_step(key: str) -> ReasoningStep:
    return _step(_LEGALITY_PAYLOADS.get(key, "legal_transform: precondition gate checked"), "legal_transform")


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


def _choose_type(rng: random.Random, requested: Optional[str], choices: tuple[str, ...]) -> str:
    if requested is None:
        return rng.choice(choices)
    if requested not in choices:
        raise ValueError(f"unsupported problem_type {requested!r}; expected one of {choices!r}")
    return requested


def _choose_border(rng: random.Random, *, positive: bool = False, small: int = 80) -> int:
    pool = list(_POS_BORDERS if positive else _BORDERS)
    low = 1 if positive else 0
    pool.extend(rng.randint(low, small) for _ in range(8))
    return rng.choice(pool)


# ---- number theory helpers (kept: imported by tests / oracle mirrors) --------


def _prime_factorization(value: int) -> dict[int, int]:
    if value <= 0:
        raise ValueError("factorization requires a positive integer")
    factors: dict[int, int] = {}
    candidate = 2
    while candidate * candidate <= value:
        while value % candidate == 0:
            factors[candidate] = factors.get(candidate, 0) + 1
            value //= candidate
        candidate += 1 if candidate == 2 else 2
    if value > 1:
        factors[value] = factors.get(value, 0) + 1
    return factors


def _fmt_factorization(factors: dict[int, int]) -> str:
    return "*".join(f"{_fmt(p)}^{e}" if e > 1 else _fmt(p) for p, e in factors.items())


def _euler_phi(value: int) -> int:
    result = value
    for prime in _prime_factorization(value):
        result = result // prime * (prime - 1)
    return result


def _divisor_count(value: int) -> int:
    result = 1
    for exponent in _prime_factorization(value).values():
        result *= exponent + 1
    return result


def _valuation(value: int, prime: int) -> int:
    if prime < 2:
        raise ValueError("valuation prime must be at least 2")
    if value == 0:
        raise ValueError("valuation of zero is not finite in this generator")
    value = abs(value)
    count = 0
    while value % prime == 0:
        value //= prime
        count += 1
    return count


def _legendre_symbol(value: int, prime: int) -> int:
    residue = value % prime
    if residue == 0:
        return 0
    euler_value = pow(residue, (prime - 1) // 2, prime)
    return -1 if euler_value == prime - 1 else euler_value


def _multiplicative_order(base: int, modulus: int) -> int:
    if math.gcd(base, modulus) != 1:
        raise ValueError("multiplicative order requires coprime base and modulus")
    value = 1
    for order in range(1, modulus * modulus + 1):
        value = (value * base) % modulus
        if value == 1:
            return order
    raise ValueError(f"could not find order for {base} mod {modulus}")


def _divisor_pairs(product: int) -> list[tuple[int, int]]:
    pairs: list[tuple[int, int]] = []
    limit = math.isqrt(product)
    for x in range(1, limit + 1):
        if product % x == 0:
            pairs.append((x, product // x))
    return pairs


def _crt_residue(a: int, m1: int, b: int, m2: int) -> tuple[int, int, int] | None:
    if m1 <= 0 or m2 <= 0:
        raise ValueError("CRT moduli must be positive")
    gcd = math.gcd(m1, m2)
    if (b - a) % gcd != 0:
        return None
    reduced_m1 = m1 // gcd
    reduced_m2 = m2 // gcd
    inverse = pow(reduced_m1, -1, reduced_m2)
    t = ((b - a) // gcd * inverse) % reduced_m2
    lcm = m1 * reduced_m2
    return (a + m1 * t) % lcm, lcm, gcd


def _mod_inverse(value: int, modulus: int) -> int | None:
    if modulus <= 1:
        raise ValueError("modular inverse modulus must be greater than 1")
    if math.gcd(value, modulus) != 1:
        return None
    return pow(value % modulus, -1, modulus)


def _first_pell_solution(d: int) -> tuple[int, int]:
    if d <= 0 or math.isqrt(d) ** 2 == d:
        raise ValueError("Pell D must be positive and nonsquare")
    for y in range(1, 2_000):
        x_squared = 1 + d * y * y
        x = math.isqrt(x_squared)
        if x * x == x_squared:
            return x, y
    raise ValueError(f"no small Pell solution found for D={d}")


def _sum_two_squares(value: int) -> tuple[int, int] | None:
    for x in range(math.isqrt(value) + 1):
        y_squared = value - x * x
        y = math.isqrt(y_squared)
        if y * y == y_squared:
            return x, y
    return None


def _exponential_solutions(base_a: int, base_b: int, target: int, max_x: int, max_y: int) -> list[tuple[int, int]]:
    return [
        (x, y)
        for x in range(max_x + 1)
        for y in range(max_y + 1)
        if base_a**x + base_b**y == target
    ]


def _squares_mod(modulus: int) -> list[int]:
    return [r * r % modulus for r in range(modulus)]


def _square_roots(target: int, modulus: int) -> list[int]:
    return [x for x in range(modulus) if x * x % modulus == target]


# --- power-ladder instance ceiling (D-13 repair, 2026-08-01) -----------------
#
# `_power_ladder` renders EVERY rung base¹..base^e, so its cost is linear in the
# reduced exponent at ~12 StarCoder2 tokens per rung. Measured on the real
# spin+format path (`ProblemFormatter.format(WordSpinner.spin_problem(...))`):
#
#     rungs    1    16    20    24    25    33    39    99   100
#     tokens 201   345   400   450   441   545   626  1345  1361
#
# 16.3 / 16.11 / 23.1 drew moduli 100 and 101, whose reduced exponents reach
# 100, so a slice of their draws rendered a ~100-rung ladder and blew through
# the 512-token ceiling. Truncation is RIGHT-side, so every one of those draws
# taught a scratchpad with the `<|A|>` block amputated -- 27/400 on 16.11 and
# 23.1, 6/400 on 16.3, all of them answerless at 10-15x answer weighting.
#
# The repair is an INSTANCE bound. Draws whose ladder would exceed this cap are
# filtered out of the candidate pool BEFORE the rng picks, so no derivation line
# moves and every surviving draw renders exactly as it did before. 32 rungs
# measures at most ~450 tokens, leaving ~60 for the spun question, and no lane's
# realised ladder length falls between 25 and 33 -- any cap in [25, 32] selects
# the same instances, so the bound is not perched on a cliff.
#
# Do NOT answer a future overflow here by shortening the ladder itself. Every
# rung is one modular multiplication; dropping rungs is precisely the magic jump
# this curriculum exists to prevent. Shrink the instance.
#
# The cheaper lever D-11/D-14 reach for first -- dropping the `given:` line that
# restates the question -- is NOT available on these three stages. It was
# checked, not assumed: `certification/oracles/number_theory.py::
# _euler_fermat_wilson_checks` parses `given:` to recover (base, exponent,
# modulus) for its independent recompute, so removing the restatement downgrades
# the whole family to `unknown`.
MAX_LADDER_RUNGS = 32


def _ladder_rungs(reduced: int, period: int) -> int:
    """Rungs `_power_ladder` will render for a reduction to ``reduced``.

    A reduced exponent of 0 renders as the FULL period (base^period ≡ 1), not as
    an empty ladder -- so it is the most expensive case, not the cheapest. That
    inversion is why the naive bound ``reduced <= cap`` is wrong, and it is the
    case that produced 16.11's 1361-token draws (exponent 100, φ=100).
    """
    return reduced if reduced > 0 else period


def _power_ladder(base: int, exponent: int, modulus: int) -> tuple[str, int]:
    """Return (display of base¹≡r₁, …, base^e≡r_e (mod m), final residue)."""
    terms: list[str] = []
    value = 1
    residue = 1
    for i in range(1, exponent + 1):
        value = (value * base) % modulus
        residue = value
        terms.append(f"{base}{_sup(i)}≡{value}")
    body = ", ".join(terms) if terms else f"{base}⁰≡1"
    return f"{body} (mod {modulus})", residue


class _Stage16Base(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.NUMBER_THEORY

    def generate_reasoning(self, problem_data):
        return ()

    @staticmethod
    def _problem(
        *,
        question: str,
        steps: tuple[ReasoningStep, ...],
        answer: str,
        stage: str,
        problem_type: str,
        numeric_answer: float | None = None,
    ) -> Problem:
        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=stage,
            domain=Domain.NUMBER_THEORY,
            problem_type=problem_type,
            difficulty=1.0,
            numeric_answer=numeric_answer,
            symbolic_answer=answer,
        )


# --------------------------------------------------------------------------
# 16.1 modular obstruction — solve-or-reject MIX
# --------------------------------------------------------------------------
@GeneratorRegistry.register("modular_obstruction_16_1")
class ModularObstructionGenerator(_Stage16Base):
    @property
    def stage(self) -> str:
        return "16.1"

    @property
    def problem_types(self) -> list[str]:
        return ["square_obstruction", "sum_two_squares_obstruction", "legendre_lite_nonresidue"]

    # Answer-label collapse fix: each lane naturally emits "no solution" ~50-60%
    # of the time (a uniform residue target is a QR under half the time). We bias
    # instance construction toward the SOLVABLE case ("decide the answer, then
    # build the problem") so the constant verdict is a minority. The trace still
    # runs the residue table and derives the outcome honestly; asking about a QR
    # target is a fully valid problem, so no math is distorted.
    _SOLVABLE_P = 0.68

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "square_obstruction": self._square_mod,
            "sum_two_squares_obstruction": self._two_squares,
            "legendre_lite_nonresidue": self._legendre,
        }[selected](rng)

    def _square_mod(self, rng: random.Random) -> Problem:
        modulus = rng.choice((4, 8, 9, 16))
        squares = _squares_mod(modulus)
        square_set = sorted(set(squares))
        square_members = set(square_set)
        nonsquares = [r for r in range(modulus) if r not in square_members]
        if (rng.random() < self._SOLVABLE_P) or not nonsquares:
            target = rng.choice(square_set)
        else:
            target = rng.choice(nonsquares)
        q = _question(
            rng,
            (
                "Determine all solutions of $x^2 \\equiv {t} \\pmod{{{m}}}$, or show none exist.",
                "Solve $x^2 \\equiv {t} \\pmod{{{m}}}$ over the residues mod {m}, or prove there is no solution.",
                "Find every $x$ with $x^2 \\equiv {t} \\pmod{{{m}}}$, or show the congruence is unsolvable.",
            ),
            t=_fmt(target),
            m=_fmt(modulus),
        )
        t = Trace(q)
        t.given(f"x² ≡ {_fmt(target)} (mod {_fmt(modulus)})")
        t.goal("solve ∨ prove none")
        t.route("residue_table")
        t.eval(f"squares mod {_fmt(modulus)} = {','.join(str(s) for s in squares)} → {_fmt_set(square_set)}")
        if target in square_set:
            roots = _square_roots(target, modulus)
            r = roots[0]
            k = (r * r - target) // modulus
            ans = _fmt_set(roots) + f" mod {_fmt(modulus)}"
            t.gate(f"{_fmt(target)} ∈ {_fmt_set(square_set)} ✓")
            t.inv(f"{_fmt(r)}² = {_fmt(r * r)} = {_fmt(modulus)}·{_fmt(k)}+{_fmt(target)} → x ≡ {_fmt(r)}")
            t.check(f"roots {_fmt_set(roots)}: each² ≡ {_fmt(target)} (mod {_fmt(modulus)}) ✓")
            t.answer(ans)
            return self._problem(question=q, steps=t.build(), answer=ans, stage=self.stage, problem_type="square_obstruction")
        t.gate(f"{_fmt(target)} ∈ {_fmt_set(square_set)} ✗")
        t.qed(f"{_fmt(target)} ∉ squares mod {_fmt(modulus)}")
        t.answer("no solution")
        return self._problem(question=q, steps=t.build(), answer="no solution", stage=self.stage, problem_type="square_obstruction")

    def _two_squares(self, rng: random.Random) -> Problem:
        solvable_pool = (2, 4, 5, 8, 9, 10, 13, 16, 17, 18, 20, 25, 26, 29, 34, 37, 40, 41, 45, 50, 52, 65, 85, 100)
        unsolvable_pool = (3, 7, 11, 19, 23, 31, 43, 47, 59, 67, 71, 79, 83)
        solvable = rng.random() < self._SOLVABLE_P
        n = rng.choice(solvable_pool if solvable else unsolvable_pool)
        q = _question(
            rng,
            (
                "Represent {n} as a sum of two squares $x^2+y^2$, or show it is impossible.",
                "Can $x^2+y^2={n}$ be solved in integers? Give a solution or prove none exists.",
                "Find nonnegative integers with $x^2+y^2={n}$, or show the equation has no solution.",
            ),
            n=_fmt(n),
        )
        t = Trace(q)
        t.given(f"x²+y² = {_fmt(n)}, integers")
        t.goal("solve ∨ prove none")
        t.route("two_squares")
        pair = _sum_two_squares(n)
        if pair is not None:
            x, y = sorted(pair)
            root = math.isqrt(n)
            t.rw(f"x ≤ √{_fmt(n)} → x ≤ {_fmt(root)}")
            t.eval(f"{_fmt(n)} − {_fmt(x)}² = {_fmt(n - x * x)} = {_fmt(y)}² ✓")
            t.wit(f"x = {_fmt(x)}, y = {_fmt(y)}")
            t.check(f"{_fmt(x * x)} + {_fmt(y * y)} = {_fmt(n)} ✓")
            ans = f"({_fmt(x)}, {_fmt(y)})"
            t.answer(ans)
            return self._problem(question=q, steps=t.build(), answer=ans, stage=self.stage, problem_type="sum_two_squares_obstruction")
        r = n % 4
        quotient = n // 4
        t.eval(f"{_fmt(n)} = 4·{_fmt(quotient)}+{_fmt(r)} → {_fmt(n)} ≡ {_fmt(r)} (mod 4)")
        t.eval("squares mod 4 ∈ {0, 1} → sums ∈ {0, 1, 2}")
        t.gate(f"{_fmt(r)} ∈ {{0, 1, 2}} ✗")
        t.qed(f"x²+y² ≢ {_fmt(r)} (mod 4)")
        t.answer("no solution")
        return self._problem(question=q, steps=t.build(), answer="no solution", stage=self.stage, problem_type="sum_two_squares_obstruction")

    def _legendre(self, rng: random.Random) -> Problem:
        prime = rng.choice((5, 7, 11, 13))
        square_members = set(_squares_mod(prime))
        residues = [r for r in range(1, prime) if r in square_members]
        nonresidues = [r for r in range(1, prime) if r not in square_members]
        if (rng.random() < self._SOLVABLE_P) or not nonresidues:
            target = rng.choice(residues)
        else:
            target = rng.choice(nonresidues)
        q = _question(
            rng,
            (
                "Solve $x^2 \\equiv {t} \\pmod{{{p}}}$, or show it has no solution.",
                "Is {t} a quadratic residue modulo {p}? Solve $x^2 \\equiv {t} \\pmod{{{p}}}$ or prove none exists.",
                "Determine whether $x^2 \\equiv {t} \\pmod{{{p}}}$ is solvable, and if so give the roots.",
            ),
            t=_fmt(target),
            p=_fmt(prime),
        )
        squares = _squares_mod(prime)
        square_set = sorted(set(squares))
        t = Trace(q)
        t.given(f"x² ≡ {_fmt(target)} (mod {_fmt(prime)})")
        t.goal("solve ∨ prove none")
        t.route("euler_criterion")
        t.gate(f"gcd({_fmt(target)}, {_fmt(prime)}) = 1 ✓")
        if target in square_set:
            roots = _square_roots(target, prime)
            r = roots[0]
            k = (r * r - target) // prime
            ans = _fmt_set(roots) + f" mod {_fmt(prime)}"
            t.eval(f"squares mod {_fmt(prime)} = {','.join(str(s) for s in squares)} → {_fmt_set(square_set)}")
            t.gate(f"{_fmt(target)} ∈ {_fmt_set(square_set)} ✓")
            t.inv(f"{_fmt(r)}² = {_fmt(r * r)} = {_fmt(prime)}·{_fmt(k)}+{_fmt(target)} → x ≡ {_fmt(r)}")
            t.check(f"roots {_fmt_set(roots)}: each² ≡ {_fmt(target)} (mod {_fmt(prime)}) ✓")
            t.answer(ans)
            return self._problem(question=q, steps=t.build(), answer=ans, stage=self.stage, problem_type="legendre_lite_nonresidue")
        exponent = (prime - 1) // 2
        ladder, residue = _power_ladder(target, exponent, prime)
        t.eval(ladder)
        t.gate(f"{_fmt(residue)} = {_fmt(prime)}−1 → ≡ −1 (mod {_fmt(prime)}) → nonresidue")
        t.qed(f"{_fmt(target)} nonresidue mod {_fmt(prime)}")
        t.answer("no solution")
        return self._problem(question=q, steps=t.build(), answer="no solution", stage=self.stage, problem_type="legendre_lite_nonresidue")


# --------------------------------------------------------------------------
# 16.2 valuation / LTE
# --------------------------------------------------------------------------
@GeneratorRegistry.register("valuation_lifting_16_2")
class ValuationLiftingGenerator(_Stage16Base):
    @property
    def stage(self) -> str:
        return "16.2"

    @property
    def problem_types(self) -> list[str]:
        return ["lte_minus_one", "lte_p2_minus_one", "zero_valuation_invalid", "lte_precondition_invalid"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "lte_minus_one": self._lte_odd,
            "lte_p2_minus_one": self._lte_p2,
            "zero_valuation_invalid": self._zero,
            "lte_precondition_invalid": self._precondition,
        }[selected](rng)

    def _lte_odd(self, rng: random.Random) -> Problem:
        prime = rng.choice((3, 5, 7, 11))
        c = rng.choice((1, 2, 9, 10, 24, 99))
        while c % prime == 0:
            c += 1
        base = 1 + prime * c
        exponent = rng.choice((1, 2, 3, 5, 9, 10, 25, 99, 100, 999, 1_000))
        v_base = _valuation(base - 1, prime)
        v_exp = _valuation(exponent, prime)
        ans = v_base + v_exp
        q = _question(
            rng,
            (
                "Find $v_{{{p}}}({a}^{{{e}}}-1)$ using lifting-the-exponent.",
                "Compute the exponent of {p} dividing ${a}^{{{e}}}-1$.",
                "Use the $p\\mid a-1$ LTE branch to find $v_{{{p}}}({a}^{{{e}}}-1)$.",
            ),
            p=_fmt(prime),
            a=_fmt(base),
            e=_fmt(exponent),
        )
        t = Trace(q)
        t.given(f"prime={_fmt(prime)}, base={_fmt(base)}, exponent={_fmt(exponent)}")
        t.goal(f"compute v_{_fmt(prime)}({_fmt(base)}^{_fmt(exponent)}−1)")
        t.gate(f"{_fmt(base)}−1 = {_fmt(base - 1)}, {_fmt(prime)}∣{_fmt(base - 1)} ✓")
        t.use("lte", f"v_{_fmt(prime)}({_fmt(base)}^{_fmt(exponent)}−1) = v_{_fmt(prime)}({_fmt(base)}−1)+v_{_fmt(prime)}({_fmt(exponent)})")
        t.eval(f"v_{_fmt(prime)}({_fmt(base - 1)}) = {_fmt(v_base)}; v_{_fmt(prime)}({_fmt(exponent)}) = {_fmt(v_exp)}")
        t.eval(f"{_fmt(v_base)}+{_fmt(v_exp)} = {_fmt(ans)}")
        t.check(f"LTE gives v_{_fmt(prime)} = {_fmt(v_base)}+{_fmt(v_exp)} = {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="lte_minus_one", numeric_answer=float(ans))

    def _lte_p2(self, rng: random.Random) -> Problem:
        base = rng.choice((3, 5, 7, 9, 11, 25, 99, 101))
        exponent = rng.choice((2, 4, 6, 10, 24, 100, 1_000))
        v_minus = _valuation(base - 1, 2)
        v_plus = _valuation(base + 1, 2)
        v_exp = _valuation(exponent, 2)
        ans = v_minus + v_plus + v_exp - 1
        q = _question(
            rng,
            (
                "Use the $p=2$ LTE branch to compute $v_2({a}^{{{e}}}-1)$.",
                "Find the 2-adic valuation of ${a}^{{{e}}}-1$.",
                "Compute $v_2({a}^{{{e}}}-1)$ for odd base and even exponent.",
            ),
            a=_fmt(base),
            e=_fmt(exponent),
        )
        t = Trace(q)
        t.given(f"prime=2, base={_fmt(base)}, exponent={_fmt(exponent)}")
        t.goal(f"compute v_2({_fmt(base)}^{_fmt(exponent)}−1)")
        t.gate(f"base {_fmt(base)} odd, exponent {_fmt(exponent)} even ✓ → p=2 branch")
        t.use("lte2", f"v_2({_fmt(base)}^{_fmt(exponent)}−1) = v_2({_fmt(base)}−1)+v_2({_fmt(base)}+1)+v_2({_fmt(exponent)})−1")
        t.eval(f"v_2({_fmt(base - 1)}) = {_fmt(v_minus)}; v_2({_fmt(base + 1)}) = {_fmt(v_plus)}; v_2({_fmt(exponent)}) = {_fmt(v_exp)}")
        t.eval(f"{_fmt(v_minus)}+{_fmt(v_plus)}+{_fmt(v_exp)}−1 = {_fmt(ans)}")
        t.check(f"p=2 LTE gives {_fmt(ans)} ✓")
        t.answer(_fmt(ans))
        return self._problem(question=q, steps=t.build(), answer=_fmt(ans), stage=self.stage, problem_type="lte_p2_minus_one", numeric_answer=float(ans))

    def _zero(self, rng: random.Random) -> Problem:
        prime = rng.choice((2, 3, 5, 7))
        q = _question(
            rng,
            (
                "Explain why $v_{{{p}}}(0)$ is not a finite p-adic valuation.",
                "Determine whether $v_{{{p}}}(0)$ is defined as a finite integer.",
                "Apply the valuation domain check to $v_{{{p}}}(0)$.",
            ),
            p=_fmt(prime),
        )
        t = Trace(q)
        t.given(f"prime={_fmt(prime)}, value=0")
        t.goal("decide finite valuation")
        t.route("valuation_domain")
        t.gate(f"{_fmt(prime)}ᵏ ∣ 0 ∀k ≥ 0 → no maximal k")
        t.qed(f"{_fmt(prime)}ᵏ ∣ 0 unbounded → undefined")
        t.answer("undefined")
        return self._problem(question=q, steps=t.build(), answer="undefined", stage=self.stage, problem_type="zero_valuation_invalid")

    def _precondition(self, rng: random.Random) -> Problem:
        prime = rng.choice((3, 5, 7, 11))
        base = rng.choice([value for value in (2, 4, 8, 10, 12, 24, 99) if (value - 1) % prime != 0])
        exponent = rng.choice((2, 3, 10, 24, 100))
        residue = (base - 1) % prime
        q = _question(
            rng,
            (
                "Check whether the odd-prime LTE branch $p\\mid a-1$ is legal for base {a}, exponent {e}, prime {p}.",
                "Audit only the LTE prime-divisibility gate for base {a}, exponent {e}, prime {p}.",
                "Decide whether the $p\\mid a-1$ valuation-lifting branch applies to base {a}, exponent {e}, prime {p}.",
            ),
            p=_fmt(prime),
            a=_fmt(base),
            e=_fmt(exponent),
        )
        t = Trace(q)
        t.given(f"prime={_fmt(prime)}, base={_fmt(base)}, exponent={_fmt(exponent)}")
        t.goal("audit p∤(a−1) branch")
        t.route("lte_gate")
        t.gate(f"{_fmt(base)}−1 ≡ {_fmt(residue)} (mod {_fmt(prime)}), {_fmt(prime)}∤{_fmt(base - 1)} ✗")
        t.qed(f"branch only rejected: {_fmt(prime)}∤({_fmt(base)}−1)")
        t.answer("LTE invalid")
        return self._problem(question=q, steps=t.build(), answer="LTE invalid", stage=self.stage, problem_type="lte_precondition_invalid")


# --------------------------------------------------------------------------
# 16.3 order / Euler / Fermat / Wilson
# --------------------------------------------------------------------------
@GeneratorRegistry.register("order_modulo_16_3")
class OrderModuloGenerator(_Stage16Base):
    @property
    def stage(self) -> str:
        return "16.3"

    @property
    def problem_types(self) -> list[str]:
        return ["multiplicative_order", "euler_phi_reduction", "fermat_little_theorem", "wilson_factorial", "phi_divisor_count"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "multiplicative_order": self._order,
            "euler_phi_reduction": self._euler,
            "fermat_little_theorem": self._fermat,
            "wilson_factorial": self._wilson,
            "phi_divisor_count": self._phi,
        }[selected](rng)

    def _order(self, rng: random.Random) -> Problem:
        modulus = rng.choice((5, 7, 9, 10, 11, 13, 17, 19, 25, 100, 101))
        # The ladder runs base¹..base^order, so the ORDER is the rung count here
        # (and also the answer). Bases of order > MAX_LADDER_RUNGS are dropped:
        # only modulus 101 has any, where 5 of its 8 bases are primitive roots
        # of order 100 and cost 1,321 tokens. See MAX_LADDER_RUNGS.
        base = rng.choice([
            a
            for a in (2, 3, 5, 7, 10, 11, 24, 99)
            if math.gcd(a, modulus) == 1
            and _multiplicative_order(a, modulus) <= MAX_LADDER_RUNGS
        ])
        order = _multiplicative_order(base, modulus)
        ladder, _ = _power_ladder(base, order, modulus)
        q = _question(
            rng,
            (
                "Find the multiplicative order of {b} modulo {m}.",
                "What is the least positive $k$ with ${b}^k \\equiv 1 \\pmod{{{m}}}$?",
                "Track powers to determine the order of {b} mod {m}.",
            ),
            b=_fmt(base),
            m=_fmt(modulus),
        )
        t = Trace(q)
        t.given(f"base={_fmt(base)}, modulus={_fmt(modulus)}, gcd=1")
        t.goal(f"least k>0 with {_fmt(base)}^k ≡ 1 (mod {_fmt(modulus)})")
        t.route("order_search")
        t.gate(f"gcd({_fmt(base)},{_fmt(modulus)}) = 1 ✓")
        t.eval(ladder)
        t.rw(f"{_fmt(base)}^{_fmt(order)} ≡ 1, no earlier → candidate_order={_fmt(order)}")
        t.check(f"{_fmt(order)} ∣ φ({_fmt(modulus)}) = {_fmt(_euler_phi(modulus))} ✓")
        t.answer(_fmt(order))
        return self._problem(question=q, steps=t.build(), answer=_fmt(order), stage=self.stage, problem_type="multiplicative_order", numeric_answer=float(order))

    def _euler(self, rng: random.Random) -> Problem:
        modulus = rng.choice((9, 10, 12, 25, 27, 49, 100))
        base = rng.choice([a for a in (2, 3, 7, 11, 13) if math.gcd(a, modulus) == 1])
        phi = _euler_phi(modulus)
        # Exponents whose φ-reduction would render more than MAX_LADDER_RUNGS
        # rungs are dropped. Only (m=49, e=1000) -> 34 rungs and (m=100,
        # e=1000) -> reduced 0 -> the full φ=40 rungs qualify; every modulus
        # keeps at least four exponents, and `phi + 2` always reduces to 2.
        exponent = rng.choice([
            e
            for e in (phi + 2, 2 * phi + 3, 99, 100, 1_000)
            if _ladder_rungs(e % phi, phi) <= MAX_LADDER_RUNGS
        ])
        reduced = exponent % phi
        ladder, residue = _power_ladder(base, reduced if reduced > 0 else phi, modulus)
        answer = pow(base, exponent, modulus)
        q = _question(
            rng,
            (
                "Use Euler reduction to compute ${b}^{{{e}}} \\pmod{{{m}}}$.",
                "Reduce the exponent modulo $\\varphi({m})$ and compute ${b}^{{{e}}}$ mod {m}.",
                "Find ${b}^{{{e}}} \\bmod {m}$ using Euler's theorem.",
            ),
            b=_fmt(base),
            e=_fmt(exponent),
            m=_fmt(modulus),
        )
        t = Trace(q)
        t.given(f"base={_fmt(base)}, exponent={_fmt(exponent)}, modulus={_fmt(modulus)}")
        t.goal(f"compute {_fmt(base)}^{_fmt(exponent)} mod {_fmt(modulus)}")
        t.route("euler_reduce")
        t.gate(f"gcd({_fmt(base)},{_fmt(modulus)}) = 1 ✓ → phi={_fmt(phi)}")
        t.rw(f"{_fmt(exponent)} = {_fmt(phi)}·{_fmt(exponent // phi)}+{_fmt(reduced)} → {_fmt(base)}^{_fmt(exponent)} ≡ {_fmt(base)}^{_fmt(reduced)}")
        t.eval(ladder)
        t.check(f"{_fmt(base)}^{_fmt(exponent)} mod {_fmt(modulus)} = {_fmt(answer)}, residue={_fmt(answer)} ✓")
        t.answer(_fmt(answer))
        return self._problem(question=q, steps=t.build(), answer=_fmt(answer), stage=self.stage, problem_type="euler_phi_reduction", numeric_answer=float(answer))

    def _fermat(self, rng: random.Random) -> Problem:
        prime = rng.choice((5, 7, 11, 13))
        base = rng.choice([a for a in (2, 3, 5, 7, 10) if a % prime != 0])
        # A no-op on today's pool -- every (prime, exponent) pair here renders at
        # most 12 rungs -- kept as a structural guard so that widening `prime`
        # (the way 16.11 got to 101) cannot silently reintroduce the overflow.
        exponent = rng.choice([
            e
            for e in (prime + 3, 2 * (prime - 1) + 2, 99, 100, 1_000)
            if _ladder_rungs(e % (prime - 1), prime - 1) <= MAX_LADDER_RUNGS
        ])
        reduced = exponent % (prime - 1)
        ladder, residue = _power_ladder(base, reduced if reduced > 0 else (prime - 1), prime)
        answer = pow(base, exponent, prime)
        q = _question(
            rng,
            (
                "Use Fermat's little theorem to compute ${b}^{{{e}}} \\pmod{{{p}}}$.",
                "Reduce ${b}^{{{e}}}$ modulo prime {p}.",
                "Find the Fermat reduction of ${b}^{{{e}}}$ mod {p}.",
            ),
            b=_fmt(base),
            e=_fmt(exponent),
            p=_fmt(prime),
        )
        t = Trace(q)
        t.given(f"prime={_fmt(prime)}, base={_fmt(base)}, exponent={_fmt(exponent)}")
        t.goal(f"compute {_fmt(base)}^{_fmt(exponent)} mod {_fmt(prime)}")
        t.route("fermat_reduce")
        t.gate(f"{_fmt(prime)}∤{_fmt(base)} ✓ → {_fmt(base)}^{_fmt(prime - 1)} ≡ 1 (mod {_fmt(prime)})")
        t.rw(f"exponent mod {_fmt(prime - 1)}={_fmt(reduced)}: {_fmt(exponent)} = {_fmt(prime - 1)}·{_fmt(exponent // (prime - 1))}+{_fmt(reduced)} → {_fmt(base)}^{_fmt(reduced)}")
        t.eval(ladder)
        t.check(f"{_fmt(base)}^{_fmt(exponent)} mod {_fmt(prime)} = {_fmt(answer)}, residue={_fmt(answer)} ✓")
        t.answer(_fmt(answer))
        return self._problem(question=q, steps=t.build(), answer=_fmt(answer), stage=self.stage, problem_type="fermat_little_theorem", numeric_answer=float(answer))

    def _wilson(self, rng: random.Random) -> Problem:
        prime = rng.choice((5, 7, 11, 13, 17, 19, 101))
        answer = prime - 1
        q = _question(
            rng,
            (
                "Use Wilson's theorem to compute $({p}-1)! \\pmod{{{p}}}$.",
                "Find the residue of $({p}-1)!$ modulo prime {p}.",
                "Evaluate the Wilson factorial for prime {p}.",
            ),
            p=_fmt(prime),
        )
        t = Trace(q)
        t.given(f"prime={_fmt(prime)}")
        t.goal(f"compute ({_fmt(prime)}−1)! mod {_fmt(prime)}")
        t.use("wilson", f"({_fmt(prime)}−1)! ≡ −1 (mod {_fmt(prime)})")
        t.rw(f"−1 ≡ {_fmt(prime)}−1 = {_fmt(answer)} (mod {_fmt(prime)})")
        t.check(f"residue is {_fmt(answer)} ✓")
        t.answer(_fmt(answer))
        return self._problem(question=q, steps=t.build(), answer=_fmt(answer), stage=self.stage, problem_type="wilson_factorial", numeric_answer=float(answer))

    def _phi(self, rng: random.Random) -> Problem:
        value = rng.choice((12, 24, 25, 36, 72, 99, 100, 101, 1_000))
        factors = _prime_factorization(value)
        phi = _euler_phi(value)
        local = []
        product = 1
        for p, e in factors.items():
            term = p ** e - p ** (e - 1)
            local.append(f"φ({_fmt(p)}{_sup(e) if e > 1 else ''}) = {_fmt(term)}")
            product *= term
        q = _question(
            rng,
            (
                "Compute $\\varphi({n})$ using the prime factorization of {n}.",
                "Find Euler's totient $\\varphi({n})$.",
                "Use the multiplicative formula to compute $\\varphi({n})$.",
            ),
            n=_fmt(value),
        )
        t = Trace(q)
        t.given(f"n={_fmt(value)}")
        t.goal(f"compute φ({_fmt(value)})")
        t.route("totient_formula")
        t.rw(f"{_fmt(value)} = {_fmt_factorization(factors)}")
        t.eval("; ".join(local))
        t.eval(f"φ({_fmt(value)}) = {'·'.join(_fmt(p ** e - p ** (e - 1)) for p, e in factors.items())} = {_fmt(phi)}")
        t.check(f"φ({_fmt(value)}) = {_fmt(phi)} ✓")
        t.answer(_fmt(phi))
        return self._problem(question=q, steps=t.build(), answer=_fmt(phi), stage=self.stage, problem_type="phi_divisor_count", numeric_answer=float(phi))


# --------------------------------------------------------------------------
# 16.4 infinite descent (honest minimal descent; canonical body, ASCII descent
# substrings retained for the descent oracle)
# --------------------------------------------------------------------------
@GeneratorRegistry.register("infinite_descent_16_4")
class InfiniteDescentGenerator(_Stage16Base):
    @property
    def stage(self) -> str:
        return "16.4"

    @property
    def problem_types(self) -> list[str]:
        return ["squarefree_descent", "coprime_squarefree_descent", "square_multiplier_reject", "zero_measure_reject"]

    # Answer-label collapse fix: the two descent-refutation lanes share a
    # "no ... solutions" verdict shape (uniform selection put them at 56% combined).
    # Infinite descent is inherently a non-existence method, so there is no honest
    # affirmative-solution lane to add. Instead we down-weight the two refutation
    # lanes and promote the (equally legitimate) gate-audit lanes so the combined
    # verdict share drops below 0.40. All four lanes stay mathematically correct.
    _LANE_WEIGHTS = {
        "squarefree_descent": 3,
        "coprime_squarefree_descent": 3,
        "square_multiplier_reject": 5,
        "zero_measure_reject": 5,
    }

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is None:
            types = self.problem_types
            problem_type = rng.choices(types, weights=[self._LANE_WEIGHTS[t] for t in types], k=1)[0]
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "squarefree_descent": self._squarefree,
            "coprime_squarefree_descent": self._coprime,
            "square_multiplier_reject": self._square_reject,
            "zero_measure_reject": self._zero_reject,
        }[selected](rng)

    def _squarefree(self, rng: random.Random) -> Problem:
        prime = rng.choice((2, 3, 5, 7))
        q = _question(
            rng,
            (
                "Show $x^2={p}y^2$ has no positive integer solution by forced divisibility.",
                "Prove there are no positive integers $x,y$ satisfying $x^2={p}y^2$.",
                "Find the descent obstruction in $x^2={p}y^2$.",
                "Track the smaller positive pair forced by $x^2={p}y^2$.",
            ),
            p=_fmt(prime),
        )
        t = Trace(q)
        t.given(f"x,y>0, x^2={_fmt(prime)}y^2")
        t.goal("no positive solution, minimal x+y")
        t.route("descent")
        t.rw(f"{_fmt(prime)}|x^2 -> {_fmt(prime)}|x -> x={_fmt(prime)}z")
        t.rw(f"{_fmt(prime)}²z^2 = {_fmt(prime)}y^2 -> y^2 = {_fmt(prime)} z^2")
        t.rw(f"{_fmt(prime)}|y^2 -> {_fmt(prime)}|y -> (z,w)=(x/{_fmt(prime)},y/{_fmt(prime)})")
        t.check(f"(z,w) positive, (x+y)/{_fmt(prime)} < x+y -> contradicts minimal x+y")
        t.answer("no positive solutions")
        return self._problem(question=q, steps=t.build(), answer="no positive solutions", stage=self.stage, problem_type="squarefree_descent")

    def _coprime(self, rng: random.Random) -> Problem:
        prime = rng.choice((2, 3, 5, 7))
        q = _question(
            rng,
            (
                "Reject primitive positive solutions of $x^2={p}y^2$.",
                "Use the coprime gate to test $x^2={p}y^2$ in positive integers.",
                "Show why a primitive pair cannot satisfy $x^2={p}y^2$.",
                "Track prime divisibility through the primitive-pair descent for multiplier {p}.",
            ),
            p=_fmt(prime),
        )
        t = Trace(q)
        t.given(f"gcd(x,y)=1, x^2={_fmt(prime)}y^2, x,y>0")
        t.goal("reject primitive solution")
        t.route("descent")
        t.rw(f"{_fmt(prime)}|x^2 -> {_fmt(prime)}|x -> x={_fmt(prime)}z")
        t.rw(f"{_fmt(prime)}z^2 = y^2 -> {_fmt(prime)}|y^2 -> {_fmt(prime)}|y")
        t.qed(f"{_fmt(prime)}|y contradicts gcd(x,y)=1")
        t.answer("no primitive solutions")
        return self._problem(question=q, steps=t.build(), answer="no primitive solutions", stage=self.stage, problem_type="coprime_squarefree_descent")

    def _square_reject(self, rng: random.Random) -> Problem:
        root = rng.choice((2, 3, 5, 10))
        mult = root * root
        q = _question(
            rng,
            (
                "Test the descent legality for $x^2={m}y^2$.",
                "Decide whether $x^2={m}y^2$ can be rejected by a squarefree descent.",
                "Find the missing precondition before trying to descend $x^2={m}y^2$.",
                "Audit the positive-solution obstruction for multiplier {m}.",
            ),
            m=_fmt(mult),
        )
        t = Trace(q)
        t.given(f"x,y>0, x^2={_fmt(mult)}y^2")
        t.goal("test descent legality")
        t.route("descent")
        t.gate(f"squarefree({_fmt(mult)})=false, {_fmt(mult)}={_fmt(root)}² ✓")
        t.wit(f"x={_fmt(root)}y solves x^2={_fmt(mult)}y^2")
        t.qed("witness family blocks a no-solution claim")
        t.answer("descent invalid")
        return self._problem(question=q, steps=t.build(), answer="descent invalid", stage=self.stage, problem_type="square_multiplier_reject")

    def _zero_reject(self, rng: random.Random) -> Problem:
        prime = rng.choice((2, 3, 5, 7))
        q = _question(
            rng,
            (
                "Audit the positivity gate for $x^2={p}y^2$ when zero is allowed.",
                "Why does allowing $(0,0)$ block the descent contradiction for multiplier {p}?",
                "Check the measure precondition in $x^2={p}y^2$ over all integers.",
                "Decide whether a smaller positive solution can be forced when zero is permitted.",
            ),
            p=_fmt(prime),
        )
        t = Trace(q)
        t.given(f"x^2={_fmt(prime)}y^2, x=y=0 allowed")
        t.goal("test descent contradiction")
        t.route("descent")
        t.wit("(x,y)=(0,0) -> measure=0")
        t.gate("measure=0 → no minimum")
        t.qed("0 blocks the descent")
        t.answer("positive precondition missing")
        return self._problem(question=q, steps=t.build(), answer="positive precondition missing", stage=self.stage, problem_type="zero_measure_reject")


# --------------------------------------------------------------------------
# 16.5 Vieta jumping
# --------------------------------------------------------------------------
@GeneratorRegistry.register("vieta_jumping_16_5")
class VietaJumpingGenerator(_Stage16Base):
    @property
    def stage(self) -> str:
        return "16.5"

    @property
    def problem_types(self) -> list[str]:
        return ["second_root_jump", "integral_root_gate", "smaller_positive_root", "nonmonic_gate_reject"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "second_root_jump": self._second_root,
            "integral_root_gate": self._integral_gate,
            "smaller_positive_root": self._smaller,
            "nonmonic_gate_reject": self._nonmonic,
        }[selected](rng)

    def _second_root(self, rng: random.Random) -> Problem:
        small = rng.choice((1, 2, 3, 9, 10, 99, 100))
        large = small + rng.choice((1, 2, 9, 10, 99, 900))
        total = small + large
        product = small * large
        q = _question(
            rng,
            (
                "In the Vieta jump for $t^2-{s}t+{q}=0$, one root is {r}. Find the other root.",
                "Use the second-root jump on $t^2-{s}t+{q}=0$ from root {r}.",
                "A monic integer quadratic has one root {r}: $t^2-{s}t+{q}=0$. What root does Vieta jumping produce?",
            ),
            s=_fmt(total),
            q=_fmt(product),
            r=_fmt(large),
        )
        t = Trace(q)
        t.given(f"t^2-{_fmt(total)}t+{_fmt(product)}=0 has root t={_fmt(large)}")
        t.goal("other root")
        t.use("vieta", f"t+t′ = {_fmt(total)}")
        t.rw(f"t′ = {_fmt(total)}−{_fmt(large)} = {_fmt(small)}")
        t.check(f"{_fmt(large)}·{_fmt(small)} = {_fmt(product)} and {_fmt(small)} < {_fmt(large)} ✓")
        t.answer(_fmt(small))
        return self._problem(question=q, steps=t.build(), answer=_fmt(small), stage=self.stage, problem_type="second_root_jump", numeric_answer=float(small))

    def _integral_gate(self, rng: random.Random) -> Problem:
        small = rng.choice((1, 2, 5, 10, 99))
        large = small + rng.choice((2, 9, 10, 100))
        total = small + large
        product = small * large
        q = _question(
            rng,
            (
                "Check the integer-root gate for $t^2-{s}t+{q}=0$.",
                "Use Vieta data to decide whether both roots of $t^2-{s}t+{q}=0$ are integral.",
                "Audit the root sum and product for $t^2-{s}t+{q}=0$.",
            ),
            s=_fmt(total),
            q=_fmt(product),
        )
        t = Trace(q)
        t.given(f"t^2-{_fmt(total)}t+{_fmt(product)}=0 over integers")
        t.goal("test integral roots")
        t.route("vieta")
        t.gate(f"root_sum={_fmt(total)}, root_product={_fmt(product)}")
        t.rw(f"roots t′={_fmt(small)}, t″={_fmt(large)}")
        t.check(f"{_fmt(small)}+{_fmt(large)}={_fmt(total)} and {_fmt(small)}·{_fmt(large)}={_fmt(product)} ✓")
        ans = f"({_fmt(small)}, {_fmt(large)})"
        t.answer(ans)
        return self._problem(question=q, steps=t.build(), answer=ans, stage=self.stage, problem_type="integral_root_gate")

    def _smaller(self, rng: random.Random) -> Problem:
        small = rng.choice((1, 2, 3, 9, 10, 99, 100))
        large = small + rng.choice((1, 2, 9, 10, 99, 900))
        total = small + large
        product = small * large
        q = _question(
            rng,
            (
                "Find the smaller positive root paired with {r} in $t^2-{s}t+{q}=0$.",
                "Use the root-sum gate to move from {r} to the smaller root of $t^2-{s}t+{q}=0$.",
                "Compute the positive partner of root {r} for $t^2-{s}t+{q}=0$.",
            ),
            s=_fmt(total),
            q=_fmt(product),
            r=_fmt(large),
        )
        t = Trace(q)
        t.given(f"t^2-{_fmt(total)}t+{_fmt(product)}=0 include {_fmt(large)}")
        t.goal("smaller positive root")
        t.route("vieta")
        t.gate(f"{_fmt(total)} > {_fmt(large)} > 0")
        t.rw(f"t′={_fmt(total)}-{_fmt(large)}={_fmt(small)}")
        t.check(f"0 < {_fmt(small)} < {_fmt(large)} and {_fmt(small)}·{_fmt(large)}={_fmt(product)} ✓")
        t.answer(_fmt(small))
        return self._problem(question=q, steps=t.build(), answer=_fmt(small), stage=self.stage, problem_type="smaller_positive_root", numeric_answer=float(small))

    def _nonmonic(self, rng: random.Random) -> Problem:
        a = rng.choice((2, 3, 5))
        known = rng.choice((1, 2, 3, 10))
        other = rng.choice((1, 5, 7, 11))
        while other % a == 0:
            other += 2
        total = a * known + other
        product = known * other
        q = _question(
            rng,
            (
                "Audit the nonmonic root gate for ${a}t^2-{s}t+{q}=0$ with known root {r}.",
                "Decide if the partner of root {r} is an integer in ${a}t^2-{s}t+{q}=0$.",
                "Check the denominator of ${a}t^2-{s}t+{q}=0$ before the second-root jump from root {r}.",
            ),
            a=_fmt(a),
            s=_fmt(total),
            q=_fmt(product),
            r=_fmt(known),
        )
        t = Trace(q)
        t.given(f"{_fmt(a)}t^2-{_fmt(total)}t+{_fmt(product)}=0 has root {_fmt(known)}")
        t.goal("integer partner root")
        t.route("vieta")
        t.gate(f"{_fmt(a)}∤{_fmt(other)}")
        t.rw(f"t′={_fmt(other)}/{_fmt(a)} ∉ ℤ")
        t.qed(f"{_fmt(a)}∤{_fmt(other)} → non-integer jump")
        t.answer("integer jump invalid")
        return self._problem(question=q, steps=t.build(), answer="integer jump invalid", stage=self.stage, problem_type="nonmonic_gate_reject")


# --------------------------------------------------------------------------
# 16.6 gcd normalization
# --------------------------------------------------------------------------
@GeneratorRegistry.register("gcd_normalization_16_6")
class GcdNormalizationGenerator(_Stage16Base):
    @property
    def stage(self) -> str:
        return "16.6"

    @property
    def problem_types(self) -> list[str]:
        return ["linear_diophantine_normalize", "linear_diophantine_obstruction", "coprime_linear_gate", "zero_rhs_normalize"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "linear_diophantine_normalize": self._normalize,
            "linear_diophantine_obstruction": self._obstruction,
            "coprime_linear_gate": self._coprime,
            "zero_rhs_normalize": self._zero_rhs,
        }[selected](rng)

    def _normalize(self, rng: random.Random) -> Problem:
        g = rng.choice((2, 3, 6, 9, 10))
        a0 = rng.choice((1, 2, 5, 9, 11))
        b0 = rng.choice((1, 3, 4, 7, 13))
        while math.gcd(a0, b0) != 1:
            b0 += 1
        a = g * a0
        b = g * b0
        reduced_c = rng.choice((1, 2, 5, 9, 10))
        c = g * reduced_c
        wx, wy = 1, 1  # witness placeholder recomputed below
        # find a small witness for a0 x + b0 y = reduced_c
        for x in range(-20, 21):
            if (reduced_c - a0 * x) % b0 == 0:
                wx, wy = x, (reduced_c - a0 * x) // b0
                break
        q = _question(
            rng,
            (
                "Normalize the integer equation ${a}x+{b}y={c}$, or show no solution exists.",
                "Use the coefficient gcd to analyze ${a}x+{b}y={c}$ over the integers.",
                "Apply gcd normalization to ${a}x+{b}y={c}$.",
            ),
            a=_fmt(a),
            b=_fmt(b),
            c=_fmt(c),
        )
        ans = f"{_fmt(a0)}x+{_fmt(b0)}y={_fmt(reduced_c)}"
        t = Trace(q)
        t.given(f"equation={_fmt(a)}x+{_fmt(b)}y={_fmt(c)} over integers")
        t.goal("normalize ∨ reject")
        t.route("gcd_normalize")
        t.eval(f"gcd({_fmt(a)}, {_fmt(b)}) = {_fmt(g)}")
        t.gate(f"{_fmt(g)} ∣ {_fmt(c)}: {_fmt(c)} = {_fmt(g)}·{_fmt(reduced_c)} ✓")
        t.rw(f"÷{_fmt(g)} → {ans}")
        t.check(f"prove_leaf: linear_diophantine_gcd a={_fmt(a)}, b={_fmt(b)}, c={_fmt(c)}, gcd={_fmt(g)}, normalized={ans}; gcd({_fmt(a0)},{_fmt(b0)})=1 ✓; ({_fmt(wx)},{_fmt(wy)}): {_fmt(a0 * wx + b0 * wy)}={_fmt(reduced_c)} ✓")
        t.answer(ans)
        return self._problem(question=q, steps=t.build(), answer=ans, stage=self.stage, problem_type="linear_diophantine_normalize")

    def _obstruction(self, rng: random.Random) -> Problem:
        g = rng.choice((2, 3, 6, 9, 10))
        a0 = rng.choice((1, 2, 5, 9, 11))
        b0 = rng.choice((1, 3, 4, 7, 13))
        while math.gcd(a0, b0) != 1:
            b0 += 1
        a = g * a0
        b = g * b0
        remainder = rng.choice([r for r in range(1, g)])
        c = g * rng.choice((1, 2, 5, 9, 10)) + remainder
        q = _question(
            rng,
            (
                "Normalize the integer equation ${a}x+{b}y={c}$, or show no solution exists.",
                "Use the coefficient gcd to analyze ${a}x+{b}y={c}$ over the integers.",
                "Apply gcd normalization to ${a}x+{b}y={c}$.",
            ),
            a=_fmt(a),
            b=_fmt(b),
            c=_fmt(c),
        )
        t = Trace(q)
        t.given(f"equation={_fmt(a)}x+{_fmt(b)}y={_fmt(c)} over integers")
        t.goal("normalize ∨ reject")
        t.route("gcd_normalize")
        t.eval(f"gcd({_fmt(a)}, {_fmt(b)}) = {_fmt(g)}")
        t.gate(f"{_fmt(c)} = {_fmt(g)}·{_fmt(c // g)}+{_fmt(c % g)}, {_fmt(g)} ∤ {_fmt(c)} ✗")
        t.qed(f"{_fmt(g)} ∣ lhs but {_fmt(g)} ∤ {_fmt(c)}")
        t.check(f"prove_leaf: linear_diophantine_gcd a={_fmt(a)}, b={_fmt(b)}, c={_fmt(c)}, gcd={_fmt(g)}, verdict=no_solution ✓")
        t.answer("no integer solutions")
        return self._problem(question=q, steps=t.build(), answer="no integer solutions", stage=self.stage, problem_type="linear_diophantine_obstruction")

    def _coprime(self, rng: random.Random) -> Problem:
        a = rng.choice((5, 7, 11, 13, 24))
        b = rng.choice((2, 3, 10, 25))
        while math.gcd(a, b) != 1:
            b += 1
        c = rng.choice((1, 9, 10, 99, 100))
        wx, wy = 0, 0
        for x in range(-40, 41):
            if (c - a * x) % b == 0:
                wx, wy = x, (c - a * x) // b
                break
        q = _question(
            rng,
            (
                "Check the coefficient gcd gate for ${a}x+{b}y={c}$.",
                "Decide whether ${a}x+{b}y={c}$ needs normalization.",
                "Audit solvability of ${a}x+{b}y={c}$ from the coefficient gcd.",
            ),
            a=_fmt(a),
            b=_fmt(b),
            c=_fmt(c),
        )
        t = Trace(q)
        t.given(f"equation={_fmt(a)}x+{_fmt(b)}y={_fmt(c)} over integers")
        t.goal("coefficient gcd gate")
        t.route("gcd_normalize")
        t.eval(f"gcd({_fmt(a)}, {_fmt(b)}) = 1")
        t.gate(f"1 ∣ {_fmt(c)} ✓ → no division needed")
        t.check(f"({_fmt(wx)},{_fmt(wy)}): {_fmt(a * wx + b * wy)} = {_fmt(c)} ✓")
        t.answer("integer solutions exist")
        return self._problem(question=q, steps=t.build(), answer="integer solutions exist", stage=self.stage, problem_type="coprime_linear_gate")

    def _zero_rhs(self, rng: random.Random) -> Problem:
        g = rng.choice((2, 3, 9, 10, 99))
        a0 = rng.choice((1, 2, 5, 11))
        b0 = rng.choice((3, 4, 7, 13))
        while math.gcd(a0, b0) != 1:
            b0 += 1
        a = g * a0
        b = g * b0
        q = _question(
            rng,
            (
                "Normalize the homogeneous equation ${a}x+{b}y=0$.",
                "Check the zero-rhs gcd gate for ${a}x+{b}y=0$.",
                "Find the primitive homogeneous form of ${a}x+{b}y=0$.",
            ),
            a=_fmt(a),
            b=_fmt(b),
        )
        ans = f"{_fmt(a0)}x+{_fmt(b0)}y=0"
        t = Trace(q)
        t.given(f"equation={_fmt(a)}x+{_fmt(b)}y=0 over integers")
        t.goal("normalize homogeneous equation")
        t.route("gcd_normalize")
        t.eval(f"gcd({_fmt(a)}, {_fmt(b)}) = {_fmt(g)}")
        t.gate(f"{_fmt(g)} ∣ 0 ✓")
        t.rw(f"÷{_fmt(g)} → {ans}")
        t.check(f"gcd({_fmt(a0)},{_fmt(b0)}) = 1, homogeneous solutions preserved ✓")
        t.answer(ans)
        return self._problem(question=q, steps=t.build(), answer=ans, stage=self.stage, problem_type="zero_rhs_normalize")


# --------------------------------------------------------------------------
# 16.7 CRT construction / modular inverse (inverse derivation shown)
# --------------------------------------------------------------------------
@GeneratorRegistry.register("crt_construction_16_7")
class CrtConstructionGenerator(_Stage16Base):
    @property
    def stage(self) -> str:
        return "16.7"

    @property
    def problem_types(self) -> list[str]:
        return ["two_modulus_crt", "compatible_non_coprime_crt", "incompatible_non_coprime_crt", "modular_inverse_exists", "modular_inverse_blocked"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "two_modulus_crt": self._crt,
            "compatible_non_coprime_crt": self._compatible,
            "incompatible_non_coprime_crt": self._incompatible,
            "modular_inverse_exists": self._inverse_exists,
            "modular_inverse_blocked": self._inverse_blocked,
        }[selected](rng)

    def _crt(self, rng: random.Random) -> Problem:
        moduli = (5, 7, 9, 10, 11, 13, 99, 100, 101)
        m1 = rng.choice(moduli)
        m2 = rng.choice([m for m in moduli if math.gcd(m1, m) == 1])
        a = rng.randrange(m1)
        b = rng.randrange(m2)
        crt = _crt_residue(a, m1, b, m2)
        assert crt is not None
        x, product, _ = crt
        inverse = pow(m1, -1, m2)
        t_val = ((b - a) * inverse) % m2
        q = _question(
            rng,
            (
                "Find the CRT solution to $x \\equiv {a} \\pmod{{{m1}}}$ and $x \\equiv {b} \\pmod{{{m2}}}$.",
                "Construct the residue class satisfying $x={a}$ mod {m1} and $x={b}$ mod {m2}.",
                "Use CRT to solve $x \\equiv {a} \\pmod{{{m1}}}$ and $x \\equiv {b} \\pmod{{{m2}}}$.",
            ),
            a=_fmt(a),
            b=_fmt(b),
            m1=_fmt(m1),
            m2=_fmt(m2),
        )
        t = Trace(q)
        t.given(f"x=={_fmt(a)} mod {_fmt(m1)}, x=={_fmt(b)} mod {_fmt(m2)}")
        t.goal(f"x mod {_fmt(m1)}·{_fmt(m2)}")
        t.route("crt")
        t.rw(f"x = {_fmt(a)}+{_fmt(m1)}t → {_fmt(a)}+{_fmt(m1)}t ≡ {_fmt(b)} (mod {_fmt(m2)}) → t ≡ {_fmt(t_val)}")
        t.eval(f"x = {_fmt(a)}+{_fmt(m1)}·{_fmt(t_val)} = {_fmt(x)}; modulus = {_fmt(m1)}·{_fmt(m2)} = {_fmt(product)}")
        t.check(f"{_fmt(x)} mod {_fmt(m1)} = {_fmt(a)} and {_fmt(x)} mod {_fmt(m2)} = {_fmt(b)} ✓")
        ans = f"{_fmt(x)} mod {_fmt(product)}"
        t.answer(ans)
        return self._problem(question=q, steps=t.build(), answer=ans, stage=self.stage, problem_type="two_modulus_crt", numeric_answer=float(x))

    def _compatible(self, rng: random.Random) -> Problem:
        m1, m2 = rng.choice(((6, 8), (10, 15), (12, 18), (18, 24), (99, 27), (100, 40)))
        gcd = math.gcd(m1, m2)
        a = rng.randrange(m1)
        b = (a + gcd * rng.randrange(m2 // gcd)) % m2
        crt = _crt_residue(a, m1, b, m2)
        assert crt is not None
        x, lcm, _ = crt
        q = _question(
            rng,
            (
                "Solve the compatible non-coprime CRT system $x={a}$ mod {m1}, $x={b}$ mod {m2}.",
                "Merge $x \\equiv {a} \\pmod{{{m1}}}$ and $x \\equiv {b} \\pmod{{{m2}}}$.",
                "Use the non-coprime CRT gate on residues {a} mod {m1} and {b} mod {m2}.",
            ),
            a=_fmt(a),
            b=_fmt(b),
            m1=_fmt(m1),
            m2=_fmt(m2),
        )
        t = Trace(q)
        t.given(f"x=={_fmt(a)} mod {_fmt(m1)}, x=={_fmt(b)} mod {_fmt(m2)}")
        t.goal("merged residue class")
        t.route("crt")
        t.eval(f"gcd({_fmt(m1)}, {_fmt(m2)}) = {_fmt(gcd)}")
        t.gate(f"{_fmt(b)}−{_fmt(a)} = {_fmt(b - a)}, {_fmt(gcd)} ∣ {_fmt(b - a)} ✓")
        t.rw(f"x=={_fmt(x)} mod {_fmt(lcm)}")
        t.check(f"{_fmt(x)} mod {_fmt(m1)} = {_fmt(a)} and {_fmt(x)} mod {_fmt(m2)} = {_fmt(b)} ✓")
        ans = f"{_fmt(x)} mod {_fmt(lcm)}"
        t.answer(ans)
        return self._problem(question=q, steps=t.build(), answer=ans, stage=self.stage, problem_type="compatible_non_coprime_crt", numeric_answer=float(x))

    def _incompatible(self, rng: random.Random) -> Problem:
        m1, m2 = rng.choice(((6, 8), (10, 15), (12, 18), (18, 24), (99, 27), (100, 40)))
        gcd = math.gcd(m1, m2)
        a = rng.randrange(m1)
        b = (a + rng.choice([delta for delta in range(1, m2) if delta % gcd != 0])) % m2
        q = _question(
            rng,
            (
                "Show the non-coprime CRT system $x={a}$ mod {m1}, $x={b}$ mod {m2} is incompatible.",
                "Use the shared-gcd gate on $x \\equiv {a} \\pmod{{{m1}}}$ and $x \\equiv {b} \\pmod{{{m2}}}$.",
                "Decide whether residues {a} mod {m1} and {b} mod {m2} can be merged.",
            ),
            a=_fmt(a),
            b=_fmt(b),
            m1=_fmt(m1),
            m2=_fmt(m2),
        )
        t = Trace(q)
        t.given(f"congruences=(({_fmt(a)}, {_fmt(m1)}), ({_fmt(b)}, {_fmt(m2)}))")
        t.goal("merge ∨ reject")
        t.route("crt")
        t.eval(f"gcd({_fmt(m1)}, {_fmt(m2)}) = {_fmt(gcd)}")
        t.gate(f"{_fmt(b)}−{_fmt(a)} = {_fmt(b - a)}, {_fmt(gcd)} ∤ {_fmt(b - a)} ✗")
        t.qed(f"contradiction mod {_fmt(gcd)}")
        t.answer("no solution")
        return self._problem(question=q, steps=t.build(), answer="no solution", stage=self.stage, problem_type="incompatible_non_coprime_crt")

    def _inverse_exists(self, rng: random.Random) -> Problem:
        modulus = rng.choice((7, 9, 10, 11, 13, 25, 100, 101))
        value = rng.choice([c for c in (2, 3, 7, 9, 11, 24, 99) if math.gcd(c, modulus) == 1])
        inverse = _mod_inverse(value, modulus)
        assert inverse is not None
        product = value * inverse
        k = product // modulus
        q = _question(
            rng,
            (
                "Find the inverse of {v} modulo {m}.",
                "Solve ${v}u \\equiv 1 \\pmod{{{m}}}$.",
                "Use the gcd gate to invert {v} modulo {m}.",
            ),
            v=_fmt(value),
            m=_fmt(modulus),
        )
        t = Trace(q)
        t.given(f"solve {_fmt(value)}u==1 mod {_fmt(modulus)}")
        t.goal("modular inverse")
        t.route("modular_inverse")
        t.gate(f"gcd({_fmt(value)}, {_fmt(modulus)}) = 1 ✓")
        t.eval(f"{_fmt(value)}·{_fmt(inverse)} = {_fmt(product)} = {_fmt(modulus)}·{_fmt(k)}+1 → u={_fmt(inverse)}")
        t.check(f"{_fmt(value)}·{_fmt(inverse)} mod {_fmt(modulus)} = 1 ✓")
        t.answer(_fmt(inverse))
        return self._problem(question=q, steps=t.build(), answer=_fmt(inverse), stage=self.stage, problem_type="modular_inverse_exists", numeric_answer=float(inverse))

    def _inverse_blocked(self, rng: random.Random) -> Problem:
        modulus = rng.choice((8, 10, 12, 18, 24, 99, 100))
        value = rng.choice([c for c in (2, 4, 6, 9, 10, 24, 99) if math.gcd(c, modulus) > 1])
        gcd = math.gcd(value, modulus)
        q = _question(
            rng,
            (
                "Decide whether {v} has an inverse modulo {m}.",
                "Can ${v}u \\equiv 1 \\pmod{{{m}}}$ be solved?",
                "Use the gcd gate on the inverse problem for {v} modulo {m}.",
            ),
            v=_fmt(value),
            m=_fmt(modulus),
        )
        t = Trace(q)
        t.given(f"solve {_fmt(value)}u==1 mod {_fmt(modulus)}")
        t.goal("decide inverse exists")
        t.route("modular_inverse")
        t.eval(f"gcd({_fmt(value)}, {_fmt(modulus)}) = {_fmt(gcd)}")
        t.gate(f"{_fmt(gcd)} ∣ lhs but {_fmt(gcd)} ∤ 1 → reject inverse")
        t.qed(f"gcd = {_fmt(gcd)} ≠ 1")
        t.answer("no inverse")
        return self._problem(question=q, steps=t.build(), answer="no inverse", stage=self.stage, problem_type="modular_inverse_blocked")


# --------------------------------------------------------------------------
# 16.8 bounding integer solutions
# --------------------------------------------------------------------------
@GeneratorRegistry.register("bounding_integer_solutions_16_8")
class BoundingIntegerSolutionsGenerator(_Stage16Base):
    @property
    def stage(self) -> str:
        return "16.8"

    @property
    def problem_types(self) -> list[str]:
        return ["factor_pair_bound", "pell_first_solution", "sum_two_squares_representation", "exponential_diophantine_bound"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = _choose_type(rng, problem_type, tuple(self.problem_types))
        return {
            "factor_pair_bound": self._factor_pairs,
            "pell_first_solution": self._pell,
            "sum_two_squares_representation": self._two_squares,
            "exponential_diophantine_bound": self._exponential,
        }[selected](rng)

    def _factor_pairs(self, rng: random.Random) -> Problem:
        product = rng.choice((12, 18, 24, 30, 36, 40, 48, 60, 72, 84, 90, 96, 100))
        pairs = _divisor_pairs(product)
        limit = math.isqrt(product)
        candidates = [x for x, _ in pairs]
        q = _question(
            rng,
            (
                "List all positive integer pairs $(x,y)$ with $x \\le y$ and $xy={p}$.",
                "Use a bound on the smaller factor to solve $xy={p}$ in positive integers with $x \\le y$.",
                "Find all ordered factor pairs with smaller factor first for product {p}.",
            ),
            p=_fmt(product),
        )
        ans = _fmt_pairs(pairs)
        t = Trace(q)
        t.given(f"x≤y positive, xy={_fmt(product)}")
        t.goal("all pairs")
        t.route("bounding")
        t.rw(f"x ≤ √{_fmt(product)} = {_fmt(limit)}")
        t.eval(f"divisors x ≤ {_fmt(limit)}: {_fmt_set(set(candidates))}")
        t.check(f"pairs {ans}: each x·y = {_fmt(product)}, count {_fmt(len(pairs))} ✓")
        t.answer(ans)
        return self._problem(question=q, steps=t.build(), answer=ans, stage=self.stage, problem_type="factor_pair_bound")

    def _pell(self, rng: random.Random) -> Problem:
        d = rng.choice((2, 3, 5, 6, 7, 10, 11, 13))
        x, y = _first_pell_solution(d)
        q = _question(
            rng,
            (
                "Find the smallest positive solution to $x^2-{d}y^2=1$.",
                "Use bounded search to solve the first Pell solution for $D={d}$.",
                "Determine the minimal positive Pell pair for $x^2-{d}y^2=1$.",
            ),
            d=_fmt(d),
        )
        t = Trace(q)
        t.given(f"x^2-{_fmt(d)}y^2=1 with x,y>0")
        t.goal("smallest positive solution")
        t.route("bounding")
        t.rw(f"test 1≤y<{_fmt(y)}: 1+{_fmt(d)}y² not a square")
        t.eval(f"candidate=({_fmt(x)}, {_fmt(y)})")
        t.check(f"{_fmt(x)}²−{_fmt(d)}·{_fmt(y)}² = {_fmt(x * x - d * y * y)} = 1, y minimal ✓")
        ans = f"({_fmt(x)}, {_fmt(y)})"
        t.answer(ans)
        return self._problem(question=q, steps=t.build(), answer=ans, stage=self.stage, problem_type="pell_first_solution")

    def _two_squares(self, rng: random.Random) -> Problem:
        value = rng.choice((5, 13, 17, 25, 29, 37, 41, 65, 97, 101))
        pair = _sum_two_squares(value)
        assert pair is not None
        x, y = sorted(pair)
        q = _question(
            rng,
            (
                "Represent {n} as a sum of two squares.",
                "Find nonnegative integers $x,y$ with $x^2+y^2={n}$.",
                "Use bounded square testing to solve $x^2+y^2={n}$.",
            ),
            n=_fmt(value),
        )
        t = Trace(q)
        t.given(f"x^2+y^2={_fmt(value)}")
        t.goal("nonnegative x, y")
        t.route("bounding")
        t.rw(f"0 ≤ x ≤ √{_fmt(value)} = {_fmt(math.isqrt(value))}")
        t.eval(f"case: x={_fmt(x)}, y={_fmt(y)}")
        t.check(f"{_fmt(x * x)}+{_fmt(y * y)} = {_fmt(value)} ✓")
        ans = f"({_fmt(x)}, {_fmt(y)})"
        t.answer(ans)
        return self._problem(question=q, steps=t.build(), answer=ans, stage=self.stage, problem_type="sum_two_squares_representation")

    def _exponential(self, rng: random.Random) -> Problem:
        base_a, base_b = 2, 3
        candidates = ((2, 1), (2, 2), (2, 3), (4, 1), (4, 2), (5, 2), (6, 1), (7, 2))
        x, y = rng.choice(candidates)
        target = base_a**x + base_b**y
        max_x = math.floor(math.log(target - 1, base_a))
        max_y = math.floor(math.log(target - 1, base_b))
        solutions = _exponential_solutions(base_a, base_b, target, max_x, max_y)
        if len(solutions) != 1:
            x, y = 6, 1
            target = base_a**x + base_b**y
            max_x = math.floor(math.log(target - 1, base_a))
            max_y = math.floor(math.log(target - 1, base_b))
            solutions = _exponential_solutions(base_a, base_b, target, max_x, max_y)
        answer_x, answer_y = solutions[0]
        q = _question(
            rng,
            (
                "Solve $2^x+3^y={t}$ for nonnegative integers within the natural bounds.",
                "Use exponent bounds to solve $2^x+3^y={t}$.",
                "Find the bounded exponential Diophantine solution to $2^x+3^y={t}$.",
            ),
            t=_fmt(target),
        )
        t = Trace(q)
        t.given(f"2^x+3^y={_fmt(target)} with x,y>=0")
        t.goal("all nonnegative solutions")
        t.route("bounding")
        t.rw(f"2^x ≤ {_fmt(target - 1)} → x ≤ {_fmt(max_x)}; 3^y ≤ {_fmt(target - 1)} → y ≤ {_fmt(max_y)}")
        t.eval(f"0<=x<={_fmt(max_x)}, 0<=y<={_fmt(max_y)}")
        t.eval(f"only candidate: x={_fmt(answer_x)}, y={_fmt(answer_y)}")
        t.check(f"2^{_fmt(answer_x)}+3^{_fmt(answer_y)} = {_fmt(2 ** answer_x)}+{_fmt(3 ** answer_y)} = {_fmt(target)} ✓")
        ans = f"({_fmt(answer_x)}, {_fmt(answer_y)})"
        t.answer(ans)
        return self._problem(question=q, steps=t.build(), answer=ans, stage=self.stage, problem_type="exponential_diophantine_bound")
