"""Bands 24-26 beside siblings of the proof-machinery ``core`` lanes (DIVERSITY-1 H4).

Requirement: proof-machinery family file §8 B-37
(``docs/specs/02-track-b-curriculum-and-rl/traces/band-24-27-proof-machinery/proof-machinery.md``).
The old core lanes draw 6-12 instances over 4,000 draws (k from 2 to 12,
c from 1 to 9, 6 moduli), and every draw of their stage lands on them, so a
135M model can pass them by memory (REVIEW-1 m-12). Each sibling keeps its
parent's statement and proof shape and widens the instance space:

=====  ======  ==========================================================
new    parent  instance space
=====  ======  ==========================================================
24.17  24.1    k in [2, 201]: k ∣ n ⇒ k² ∣ n², k² computed (B-28)
24.18  24.3    k in [2, 201]: n = k·m ⇒ n² = k²·m², k² computed (B-28)
24.19  24.4    k in [2, 201]: (a+kb)² − (a−kb)² = 4k·ab
24.20  24.5    k in [2, 201]: n ≥ k ⇒ n² ≥ k², n³ ≥ k³, powers computed (B-28)
24.21  24.7    even e in [2, 40], 6 variable names: ∀ v ∈ ℤ, v^e ≥ 0
25.17  25.1    every m ≤ 20 with −1 a non-residue (14 moduli): (n²+1) mod m ≠ 0
25.18  25.3    every non-residue t of every m ≤ 13 (43 pairs): x² mod m ≠ t
25.19  25.7    odd c in [1, 399]: 2 ∣ n(n+c)
25.20  25.9    every non-residue t of m ∈ {8, 9} (10 pairs, complete): new frames
26.17  26.3    c in [1, 200]: Σ_{i<n} c(2i+1) = c·n², by strong induction
=====  ======  ==========================================================

Non-blocking requirements applied (§8): no template forbids the proof (B-1),
every template states every fact the statement needs (B-2), k² and k³ are
not printed where they are the value (B-28), the ``given:`` line lists no
target as a precondition (B-18). Answers use the canonical sibling notation
(STYLE.md §3.1: `≠`, `≥`, `∣`, thousands groups).

The residue lanes (25.17, 25.18, 25.20) cannot reach 200 instances inside
their modulus range; that range is B-37's, and it fits the DSL 512 ceiling
(the largest, m = 20, is measured in the family file).
"""

from __future__ import annotations

import random

from olympiad_data.core.types import Domain
from olympiad_data.generators.beside_siblings._common import Draw, SiblingGenerator, fmt_int
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace

K_MIN, K_MAX = 2, 201
E_MIN, E_MAX = 2, 40
C_ODD_MAX = 399
C_SUM_MAX = 200
VARIABLE_NAMES = ("n", "m", "x", "t", "k", "y")


def _sq_residues(m: int) -> list[int]:
    return sorted({(r * r) % m for r in range(m)})


def minus_one_nonresidue_moduli(limit: int = 20) -> tuple[int, ...]:
    """Every m in [3, limit] where n² ≡ −1 (mod m) has no solution."""
    return tuple(m for m in range(3, limit + 1) if (m - 1) not in _sq_residues(m))


def nonresidue_pairs(moduli) -> tuple[tuple[int, int], ...]:
    """Every (m, t) with t in [0, m) not a square residue mod m."""
    return tuple((m, t) for m in moduli for t in range(m) if t not in _sq_residues(m))


MINUS_ONE_MODULI = minus_one_nonresidue_moduli(20)
PAIRS_UPTO_13 = nonresidue_pairs(range(2, 14))
PAIRS_8_9 = nonresidue_pairs((8, 9))


def _set(values) -> str:
    return "{" + ", ".join(fmt_int(v) for v in values) + "}"


def _table_lines(t: Trace, var: str, m: int, target: int) -> Trace:
    """r² mod m for every residue r, the square set, and the clash with target."""
    table = ",".join(str((r * r) % m) for r in range(m))
    squares = _sq_residues(m)
    return (
        t.eval(f"r=0..{m - 1}: r² \\bmod {m} = {table}")
        .eval(f"{{{var}² \\bmod {m}}} = {_set(squares)}")
        .check(f"{target} ∉ {_set(squares)} → ⊥ ✓")
    )


# --------------------------------------------------------------------- 24.17


@GeneratorRegistry.register("core_square_divisor_24_17")
class CoreSquareDivisorGenerator(SiblingGenerator):
    STAGE = "24.17"
    BESIDE_OF = "24.1"
    DOMAIN = Domain.COMPETITION
    FAMILY = "core_square_divisor"
    LANES = (("core", "_core"),)

    _QUESTIONS = (
        "Let n be an integer divisible by {k}. Squaring the hypothesis gives the target {k}^2 ∣ n^2. Evaluate {k}^2 and state the target.",
        "Normalize into a target atom: n is an integer and {k} divides n, so {k}^2 divides n^2. Write the target with {k}^2 evaluated.",
        "Given an integer n with {k} ∣ n, give the proof-state target {k}^2 ∣ n^2 with the square computed.",
        "Hypothesis: {k} ∣ n for an integer n. Target: {k}^2 ∣ n^2. Rewrite the target with {k}^2 as a number.",
        "An integer n is a multiple of {k}. State the divisibility target {k}^2 ∣ n^2 with {k}^2 written out as a number.",
        "For an integer n with {k} dividing n, what number does the target {k}^2 ∣ n^2 say divides n^2? State the target.",
    )

    def _core(self, rng: random.Random) -> Draw:
        k = rng.randint(K_MIN, K_MAX)
        k2 = k * k
        answer = f"{fmt_int(k2)} ∣ n^2"
        question = rng.choice(self._QUESTIONS).format(k=k)
        steps = (
            Trace(question, max_lines=8)
            .given(f"n∈ℤ; H1: {k}∣n")
            .goal(f"T1: {k}²∣n²")
            .route("normalize")
            .eval(f"{k}²={k}·{k}={fmt_int(k2)}")
            .sub(f"H1 → n={k}·m, m∈ℤ → n²={fmt_int(k2)}·m²")
            .check(f"{fmt_int(k2)}·m²÷{fmt_int(k2)}=m²∈ℤ ✓")
            .answer(answer)
            .build()
        )
        return Draw(question=question, steps=steps, answer=answer, instance=[k], branch="core", data={"k": k})


# --------------------------------------------------------------------- 24.18


@GeneratorRegistry.register("core_dependency_lemma_24_18")
class CoreDependencyLemmaGenerator(SiblingGenerator):
    STAGE = "24.18"
    BESIDE_OF = "24.3"
    DOMAIN = Domain.COMPETITION
    FAMILY = "core_dependency_lemma"
    LANES = (("core", "_core"),)

    _QUESTIONS = (
        "Let n be an integer with {k} ∣ n, and write n = {k}m with m an integer. Give the lemma L1 that writes n^2 as a number times m^2; the target {k}^2 ∣ n^2 depends on it.",
        "Build the dependency chain H1: {k} ∣ n, then L1, then T1: {k}^2 ∣ n^2, for an integer n = {k}m. State L1: n^2 as a number times m^2.",
        "An integer n equals {k}m for an integer m. Which equation n^2 = c·m^2 is the lemma the target {k}^2 ∣ n^2 depends on? Give it with c evaluated.",
        "For n = {k}m with m an integer, the target {k}^2 ∣ n^2 depends on one lemma: n^2 written as a multiple of m^2. State that lemma.",
        "The hypothesis {k} ∣ n gives n = {k}m for an integer m. Expand n^2 to the lemma that proves {k}^2 ∣ n^2, and state it.",
    )

    def _core(self, rng: random.Random) -> Draw:
        k = rng.randint(K_MIN, K_MAX)
        k2 = k * k
        answer = f"n^2 = {fmt_int(k2)}·m^2"
        question = rng.choice(self._QUESTIONS).format(k=k)
        steps = (
            Trace(question, max_lines=8)
            .given(f"H1: {k}∣n; n={k}·m, m∈ℤ")
            .goal(f"L1: n²=c·m²; T1: {k}²∣n² ← L1")
            .route("dependency_graph")
            .eval(f"n²=({k}·m)²={k}²·m²")
            .eval(f"{k}²={k}·{k}={fmt_int(k2)}")
            .eval(f"L1: n²={k}²·m²={fmt_int(k2)}·m²")
            .check(f"T1 ← L1: n²÷{fmt_int(k2)}=m²∈ℤ ✓")
            .answer(answer)
            .build()
        )
        return Draw(question=question, steps=steps, answer=answer, instance=[k], branch="core", data={"k": k})


# --------------------------------------------------------------------- 24.19


@GeneratorRegistry.register("core_rewrite_chain_24_19")
class CoreRewriteChainGenerator(SiblingGenerator):
    STAGE = "24.19"
    BESIDE_OF = "24.4"
    DOMAIN = Domain.ALGEBRA
    FAMILY = "core_rewrite_chain"
    LANES = (("core", "_core"),)

    _QUESTIONS = (
        "Expand (a+{k}b)^2-(a-{k}b)^2 one rewrite at a time and give the resulting monomial.",
        "Rewrite (a+{k}b)^2-(a-{k}b)^2 step by step until no square remains. Which monomial is left?",
        "Simplify the difference of squares (a+{k}b)^2-(a-{k}b)^2 to a single monomial in a and b.",
        "Which single monomial equals (a+{k}b)^2-(a-{k}b)^2 for all integers a and b? Show each expansion.",
        "For integers a and b, write (a+{k}b)^2-(a-{k}b)^2 as a number times ab.",
        "Certify each rewrite of (a+{k}b)^2-(a-{k}b)^2 and state the monomial it reduces to.",
    )

    def _core(self, rng: random.Random) -> Draw:
        k = rng.randint(K_MIN, K_MAX)
        c = 4 * k
        answer = f"{fmt_int(c)}ab"
        question = rng.choice(self._QUESTIONS).format(k=k)
        two_k, k2 = 2 * k, k * k
        steps = (
            Trace(question, max_lines=8)
            .given(f"(a+{k}b)²−(a−{k}b)², a,b∈ℤ")
            .goal("c·ab")
            .route("identity_construction")
            .rw(f"(a+{k}b)²=a²+2·{k}ab+{k}²b²=a²+{fmt_int(two_k)}ab+{fmt_int(k2)}b²")
            .rw(f"(a−{k}b)²=a²−2·{k}ab+{k}²b²=a²−{fmt_int(two_k)}ab+{fmt_int(k2)}b²")
            .rw(f"difference=({fmt_int(two_k)}+{fmt_int(two_k)})ab={fmt_int(c)}ab")
            .check(f"a=b=1: (1+{k})²−(1−{k})²={fmt_int((1 + k) ** 2)}−{fmt_int((1 - k) ** 2)}={fmt_int(c)} ✓")
            .answer(answer)
            .build()
        )
        return Draw(question=question, steps=steps, answer=answer, instance=[k], branch="core", data={"k": k})


# --------------------------------------------------------------------- 24.20


@GeneratorRegistry.register("core_conjunction_bounds_24_20")
class CoreConjunctionBoundsGenerator(SiblingGenerator):
    STAGE = "24.20"
    BESIDE_OF = "24.5"
    DOMAIN = Domain.COMPETITION
    FAMILY = "core_conjunction_bounds"
    LANES = (("core", "_core"),)

    _QUESTIONS = (
        "An integer n satisfies n ≥ {k}. Split the goal n^2 ≥ {k}^2 ∧ n^3 ≥ {k}^3 into two subgoals, close each, and state both bounds with the powers evaluated.",
        "Given n ≥ {k} for an integer n, prove n^2 ≥ {k}^2 and n^3 ≥ {k}^3 as separate subgoals. Give the two bounds as numbers.",
        "From n ≥ {k}, close the conjunction n^2 ≥ {k}^2 ∧ n^3 ≥ {k}^3 one half at a time; report each half with {k}^2 and {k}^3 evaluated.",
        "For an integer n with n ≥ {k}, evaluate the bounds in n^2 ≥ {k}^2 and n^3 ≥ {k}^3 and state both.",
        "Let n be an integer at least {k}. Push the target n^2 ≥ {k}^2 ∧ n^3 ≥ {k}^3 onto the goal stack, close both halves, and give them with the powers computed.",
    )

    def _core(self, rng: random.Random) -> Draw:
        k = rng.randint(K_MIN, K_MAX)
        k2, k3 = k * k, k ** 3
        answer = f"n^2 ≥ {fmt_int(k2)}, n^3 ≥ {fmt_int(k3)}"
        question = rng.choice(self._QUESTIONS).format(k=k)
        steps = (
            Trace(question, max_lines=9)
            .given(f"n∈ℤ; H1: n≥{k}")
            .goal(f"T1: n²≥{k}² ∧ n³≥{k}³")
            .route("conjunction_split")
            .eval(f"{k}²={k}·{k}={fmt_int(k2)}")
            .eval(f"{k}³={fmt_int(k2)}·{k}={fmt_int(k3)}")
            .case(f"T1a: n≥{k}>0 → n²≥{k}²={fmt_int(k2)}")
            .case(f"T1b: n≥{k}>0 → n³≥{k}³={fmt_int(k3)}")
            .check(f"T1a: n²≥{fmt_int(k2)} ∧ T1b: n³≥{fmt_int(k3)} → T1 ✓")
            .answer(answer)
            .build()
        )
        return Draw(question=question, steps=steps, answer=answer, instance=[k], branch="core", data={"k": k})


# --------------------------------------------------------------------- 24.21


@GeneratorRegistry.register("core_forall_even_power_24_21")
class CoreForallEvenPowerGenerator(SiblingGenerator):
    STAGE = "24.21"
    BESIDE_OF = "24.7"
    DOMAIN = Domain.COMPETITION
    FAMILY = "core_forall_even_power"
    LANES = (("core", "_core"),)

    _QUESTIONS = (
        "Introduce the binder of: for every integer {v}, {v}^{e} ≥ 0, and close the open goal.",
        "Prove that {v}^{e} ≥ 0 for every integer {v}, by introducing {v} and closing the goal.",
        "For all integers {v}, show {v}^{e} ≥ 0: introduce a fresh {v} and discharge the goal.",
        "Over the integers, certify the universal claim {v}^{e} ≥ 0 for all {v} by forall-introduction.",
        "State and close the goal left by introducing {v} in: every integer {v} has {v}^{e} ≥ 0.",
    )

    def _core(self, rng: random.Random) -> Draw:
        v = rng.choice(VARIABLE_NAMES)
        e = 2 * rng.randint(E_MIN // 2, E_MAX // 2)
        half = e // 2
        answer = f"{v}^{e} ≥ 0"
        question = rng.choice(self._QUESTIONS).format(v=v, e=e)
        steps = (
            Trace(question, max_lines=7)
            .given(f"∀ {v}∈ℤ: {v}^{e} ≥ 0")
            .goal(f"intro {v}; close {v}^{e} ≥ 0")
            .route("forall_intro")
            .eval(f"{e}=2·{half} → {v}^{e}=({v}^{half})²")
            .check(f"({v}^{half})² ≥ 0 ✓")
            .answer(answer)
            .build()
        )
        return Draw(question=question, steps=steps, answer=answer, instance=[v, e], branch="core",
                    data={"v": v, "e": e})


# --------------------------------------------------------------------- 25.17


@GeneratorRegistry.register("core_minus_one_nonresidue_25_17")
class CoreMinusOneNonresidueGenerator(SiblingGenerator):
    STAGE = "25.17"
    BESIDE_OF = "25.1"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "core_minus_one_nonresidue"
    LANES = (("core", "_core"),)

    _QUESTIONS = (
        "Show that no integer n satisfies n^2+1 ≡ 0 (mod {m}), by comparing with the square residues mod {m}.",
        "Prove that n^2+1 is never divisible by {m} for an integer n, from the table of squares mod {m}.",
        "Assume n^2+1 ≡ 0 (mod {m}) for an integer n and derive a contradiction from the square residues mod {m}.",
        "Why can n^2+1 never be a multiple of {m}? Use every residue class of n mod {m}.",
        "For every integer n, show (n^2+1) mod {m} ≠ 0 by exhausting the residues of n mod {m}.",
    )

    def _core(self, rng: random.Random) -> Draw:
        m = rng.choice(MINUS_ONE_MODULI)
        answer = f"(n^2 + 1) mod {m} ≠ 0"
        question = rng.choice(self._QUESTIONS).format(m=m)
        t = (
            Trace(question, max_lines=8)
            .given(f"n∈ℤ; H: (n²+1) \\bmod {m} = 0")
            .goal("⊥")
            .route("square_residue_table")
            .rw(f"H → n² \\bmod {m} = {m}−1 = {m - 1}")
        )
        steps = _table_lines(t, "n", m, m - 1).answer(answer).build()
        return Draw(question=question, steps=steps, answer=answer, instance=[m], branch="core", data={"m": m})


# --------------------------------------------------------------------- 25.18 / 25.20


class _NonresidueBase(SiblingGenerator):
    DOMAIN = Domain.NUMBER_THEORY
    LANES = (("core", "_core"),)
    _PAIRS: tuple[tuple[int, int], ...] = ()
    _QUESTIONS: tuple[str, ...] = ()
    _ROUTE = ""

    def _core(self, rng: random.Random) -> Draw:
        m, target = rng.choice(self._PAIRS)
        answer = f"x^2 mod {m} ≠ {target}"
        question = rng.choice(self._QUESTIONS).format(m=m, t=target)
        t = (
            Trace(question, max_lines=8)
            .given("x∈ℤ")
            .goal(f"x² \\bmod {m} ≠ {target}")
            .route(self._ROUTE)
            .gate(f"¬(x² \\bmod {m} ≠ {target}) → x² \\bmod {m} = {target}")
        )
        steps = _table_lines(t, "x", m, target).answer(answer).build()
        return Draw(question=question, steps=steps, answer=answer, instance=[m, target], branch="core",
                    data={"m": m, "t": target})


@GeneratorRegistry.register("core_nonresidue_raa_25_18")
class CoreNonresidueRaaGenerator(_NonresidueBase):
    STAGE = "25.18"
    BESIDE_OF = "25.3"
    FAMILY = "core_nonresidue_raa"
    _PAIRS = PAIRS_UPTO_13
    _ROUTE = "by_contra"
    _QUESTIONS = (
        "Prove by contradiction that x^2 mod {m} ≠ {t} for every integer x: assume x^2 mod {m} = {t} and exhaust the residues.",
        "Suppose some integer x has x^2 ≡ {t} (mod {m}). Derive a contradiction, then discharge the double negation.",
        "Show that {t} is not a square residue mod {m}: no integer x has x^2 mod {m} = {t}. Argue by contradiction.",
        "By classical contradiction, rule out x^2 ≡ {t} (mod {m}) for every integer x.",
        "Assume the negation of x^2 mod {m} ≠ {t} for an integer x and reach a contradiction over the residues mod {m}.",
    )


@GeneratorRegistry.register("core_nonresidue_mod89_25_20")
class CoreNonresidueMod89Generator(_NonresidueBase):
    STAGE = "25.20"
    BESIDE_OF = "25.9"
    FAMILY = "core_nonresidue_mod89"
    _PAIRS = PAIRS_8_9
    _ROUTE = "square_residue_table"
    _QUESTIONS = (
        "Is there an integer x with x^2 ≡ {t} (mod {m})? Prove there is none from the squares mod {m}.",
        "List the squares mod {m} and conclude that x^2 mod {m} ≠ {t} for every integer x.",
        "Show that x^2 − {t} is never divisible by {m} for an integer x.",
        "Prove that no perfect square leaves remainder {t} on division by {m}.",
        "For every integer x, show x^2 mod {m} ≠ {t} by checking each residue of x mod {m}.",
    )


# --------------------------------------------------------------------- 25.19


@GeneratorRegistry.register("core_parity_product_25_19")
class CoreParityProductGenerator(SiblingGenerator):
    STAGE = "25.19"
    BESIDE_OF = "25.7"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "core_parity_product"
    LANES = (("core", "_core"),)

    _QUESTIONS = (
        "Show that n(n+{c}) is even for every integer n, by splitting on n mod 2.",
        "Assume n(n+{c}) is odd for some integer n and derive a contradiction from the two parity cases.",
        "Why is n(n+{c}) divisible by 2 for every integer n? Check both parities of n.",
        "Prove that 2 divides n(n+{c}) for all integers n, case by case on the parity of n.",
        "For every integer n, decide the parity of n(n+{c}) from the two cases n even and n odd, and state the result.",
    )

    def _core(self, rng: random.Random) -> Draw:
        c = 2 * rng.randint(0, (C_ODD_MAX - 1) // 2) + 1
        answer = f"2 ∣ n(n+{c})"
        question = rng.choice(self._QUESTIONS).format(c=c)
        steps = (
            Trace(question, max_lines=8)
            .given(f"n∈ℤ; c={c}")
            .goal(f"2 ∣ n(n+{c})")
            .route("parity_case_split")
            .eval(f"{c} \\bmod 2 = 1")
            .case(f"n≡0 (\\bmod 2) → n(n+{c}) ≡ 0·(0+1) = 0")
            .case(f"n≡1 (\\bmod 2) → n(n+{c}) ≡ 1·(1+1) = 2 ≡ 0")
            .check(f"n≡0 → 0; n≡1 → 2≡0 (\\bmod 2) → 2 ∣ n(n+{c}) ✓")
            .answer(answer)
            .build()
        )
        return Draw(question=question, steps=steps, answer=answer, instance=[c], branch="core", data={"c": c})


# --------------------------------------------------------------------- 26.17


@GeneratorRegistry.register("core_scaled_odd_sum_26_17")
class CoreScaledOddSumGenerator(SiblingGenerator):
    STAGE = "26.17"
    BESIDE_OF = "26.3"
    DOMAIN = Domain.NUMBER_THEORY
    FAMILY = "core_scaled_odd_sum"
    LANES = (("core", "_core"),)

    _QUESTIONS = (
        "Let S(n) be the sum of {c}(2i+1) over i = 0, …, n−1. Find a closed form for S(n) and prove it by strong induction on n.",
        "Prove by strong induction a closed form of S(n) = Σ_{{i=0}}^{{n−1}} {c}(2i+1) for natural n, and state it.",
        "S(n) adds {c}(2i+1) for i from 0 to n−1. Which closed form does strong induction on n certify?",
        "Give and certify, by strong induction, the closed form of the scaled odd sum S(n) = Σ_{{i=0}}^{{n−1}} {c}(2i+1).",
        "For natural n, S(n) = {c}(2·0+1) + {c}(2·1+1) + … + {c}(2(n−1)+1). State the closed form and prove it by strong induction.",
    )

    def _core(self, rng: random.Random) -> Draw:
        c = rng.randint(1, C_SUM_MAX)
        coeff = "" if c == 1 else fmt_int(c)
        answer = f"S(n) = {coeff}n^2"
        question = rng.choice(self._QUESTIONS).format(c=c)
        s2 = c + 3 * c
        steps = (
            Trace(question, max_lines=9)
            .given(f"S(n)=Σ_{{i<n}} {c}(2i+1), n∈ℕ")
            .goal("closed form of S(n)")
            .route("strong_induction")
            .eval(f"S(1)={c}·1={c}; S(2)={c}+{c}·3={fmt_int(s2)}={c}·2²")
            .gate(f"IH: S(j)={c}j² ∀ j≤k")
            .eval(f"S(k+1)=S(k)+{c}(2k+1)={c}k²+{c}(2k+1)={c}(k²+2k+1)={c}(k+1)²")
            .check(f"S(0)=0={c}·0² ✓")
            .answer(answer)
            .build()
        )
        return Draw(question=question, steps=steps, answer=answer, instance=[c], branch="core", data={"c": c})
