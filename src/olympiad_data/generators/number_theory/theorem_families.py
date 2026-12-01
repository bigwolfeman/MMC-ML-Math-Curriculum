"""Stage 16/23 number-theory theorem-family expansion generators.

2026-07-20 trace-grammar rewrite (ImplA4). The lane-constant ``signals:`` prose
and the ``legal_transform:`` liturgy skeleton (``_strategy_step``) are DELETED.
Every trace is now built through :class:`olympiad_data.generators.trace_dsl.Trace`
so the closed op vocabulary, groundedness (every literal stated in the question,
in {0,1,2}, or introduced on a line that shows its derivation), the prose guard
(no runs of 4+ English words — payloads must be symbolic), the structural
contract (``given:`` first, one ``goal:``, ``answer:`` last, a ``check:``/``qed:``
leaf) and citation validity are all enforced at build time.

The data-carrying, oracle-parsed proof-band surfaces (``choose_modulus:``,
``gate:`` (was ``precondition_check:``), ``reject:``, ``normalize:``, ``valuation:``,
``bound:``, ``descent_step:``, ``branch_exhaustive:``, ``construct:``, ``case:`` …) are kept
as registered typed ops (see :func:`_register_nt_ops`) — the exemplar brief
sanctions keeping oracle-parseable surfaces via ``register_op`` with payload
discipline applied. Magic-jump ``construct:`` lines (a materialised inverse /
Pell successor / residue with no derivation) now show the derivation first.

The certification oracle (certification/oracles/number_theory.py) dispatches by
problem_type and recomputes every answer from the honest ``given:`` line, so the
given-line formats below are preserved verbatim.
"""

from __future__ import annotations

import math
import random
from typing import Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.number_theory.advanced_strategy import (
    MAX_LADDER_RUNGS,
    _crt_residue,
    _divisor_count,
    _euler_phi,
    _exponential_solutions,
    _first_pell_solution,
    _fmt,
    _fmt_factorization,
    _fmt_set,
    _ladder_rungs,
    _legendre_symbol,
    _mod_inverse,
    _multiplicative_order,
    _power_ladder,
    _prime_factorization,
    _question,
    _sum_two_squares,
    _sup,
    _valuation,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import _OPS, Trace, _needs_relation, register_op

# trace_ops_assembly registers the proof-assembly ops (claim/lemma/depends_on/
# verified_by/assemble/prove_leaf) with real validators as an import side effect;
# the 23.12 multi-lemma assembly emits them.
import olympiad_data.generators.trace_ops_assembly  # noqa: F401


def _register_nt_ops() -> None:
    """Register (idempotently) the data-carrying number-theory proof-band ops.

    These are NOT liturgy: each carries computed data the certification oracle
    recomputes (a residue table, a gcd gate, a descent measure, an obstruction
    witness). The ``signals:`` prose atom and the ``legal_transform:`` skeleton
    are deliberately NOT registered — routing a trace that still emits them
    through ``Trace.build()`` raises, which is the regression guard.
    """
    # choose_modulus may be a bare modulus ("choose_modulus: 4"); descent_step
    # carries ASCII divisibility ledgers ("p|x then x=pz") the descent oracle
    # matches verbatim (ASCII '|' is not in the relational set). Both use the
    # unconstrained validator; groundedness is still enforced per line.
    for _name in ("choose_modulus", "descent_step"):
        if _name not in _OPS:
            register_op(_name)  # _no_constraint
    for _name in (
        "reject",
        "normalize",
        "valuation",
        "bound",
        "branch_exhaustive",
        "construct",
        "choice",
        "jump",
    ):
        if _name not in _OPS:
            register_op(_name, _needs_relation)


_register_nt_ops()

__all__ = [
    "NonCoprimeCrtGenerator",
    "ModularInverseGcdGenerator",
    "EulerFermatWilsonGenerator",
    "MultiplicativeFunctionsGenerator",
    "QuadraticResiduesGenerator",
    "PellTypeGenerator",
    "SumTwoSquaresGenerator",
    "ExponentialDiophantineGenerator",
    "PadicEdgeCasesGenerator",
    "NtRecognitionDistractorsGenerator",
    "EulerFermatWilsonProofGenerator",
    "NonCoprimeLinearCongruencesGenerator",
    "CrtCompatibilityGraphGenerator",
    "MultiplicativeFunctionsProofGenerator",
    "QuadraticResidueContradictionsGenerator",
    "LtePadicProofGenerator",
    "InfiniteDescentIiGenerator",
    "VietaJumpingIiGenerator",
    "PellRecurrenceSolutionsGenerator",
    "SumTwoSquaresObstructionsGenerator",
    "ExponentialDiophantineAssemblyGenerator",
    "NtMultiLemmaAssemblyGenerator",
    "_crt_system",
    "_linear_congruence_solutions",
    "_sigma",
    "_residue_table",
    "_lte_power_difference",
]


def _sigma(value: int) -> int:
    if value <= 0:
        raise ValueError("sigma requires a positive integer")
    total = 1
    for prime, exponent in _prime_factorization(value).items():
        total *= (prime ** (exponent + 1) - 1) // (prime - 1)
    return total


def _residue_table(power: int, modulus: int) -> set[int]:
    if modulus <= 1:
        raise ValueError("residue table modulus must be greater than 1")
    if power <= 0:
        raise ValueError("residue table power must be positive")
    return {pow(value, power, modulus) for value in range(modulus)}


def _linear_congruence_solutions(a: int, b: int, modulus: int) -> list[int]:
    if modulus <= 1:
        raise ValueError("linear congruence modulus must be greater than 1")
    gcd = math.gcd(a, modulus)
    if b % gcd != 0:
        return []
    reduced_a = a // gcd
    reduced_b = b // gcd
    reduced_modulus = modulus // gcd
    inverse = pow(reduced_a % reduced_modulus, -1, reduced_modulus)
    base_solution = (reduced_b * inverse) % reduced_modulus
    return sorted((base_solution + k * reduced_modulus) % modulus for k in range(gcd))


def _crt_system(congruences: tuple[tuple[int, int], ...]) -> tuple[int, int] | None:
    if not congruences:
        raise ValueError("CRT system requires at least one congruence")
    residue, modulus = congruences[0]
    if modulus <= 1:
        raise ValueError("CRT moduli must be greater than 1")
    residue %= modulus
    for next_residue, next_modulus in congruences[1:]:
        if next_modulus <= 1:
            raise ValueError("CRT moduli must be greater than 1")
        merged = _crt_residue(residue, modulus, next_residue % next_modulus, next_modulus)
        if merged is None:
            return None
        residue, modulus, _gcd = merged
    return residue, modulus


def _lte_power_difference(base: int, exponent: int, prime: int) -> int:
    if prime < 2:
        raise ValueError("LTE prime must be at least 2")
    if exponent <= 0:
        raise ValueError("LTE exponent must be positive")
    if base == 0:
        raise ValueError("LTE base must be nonzero")
    if prime == 2:
        if base % 2 == 0 or exponent % 2 == 1:
            raise ValueError("p=2 LTE branch requires odd base and even exponent")
        return _valuation(base - 1, 2) + _valuation(base + 1, 2) + _valuation(exponent, 2) - 1
    if (base - 1) % prime != 0:
        raise ValueError("odd-prime LTE branch requires prime dividing base-1")
    return _valuation(base - 1, prime) + _valuation(exponent, prime)


def _divisors(value: int) -> list[int]:
    if value <= 0:
        raise ValueError("divisors require a positive integer")
    return [candidate for candidate in range(1, value + 1) if value % candidate == 0]


def _is_prime(value: int) -> bool:
    if value < 2:
        return False
    return all(value % candidate for candidate in range(2, math.isqrt(value) + 1))


def _pell_next(x: int, y: int, d: int) -> tuple[int, int]:
    return x * x + d * y * y, 2 * x * y


def _small_square_nonresidue(modulus: int) -> int:
    residues = _residue_table(2, modulus)
    for candidate in range(modulus):
        if candidate not in residues:
            return candidate
    raise ValueError(f"every residue is a square modulo {modulus}")


class _NtExpansionBase(ProblemGenerator):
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


@GeneratorRegistry.register("non_coprime_crt_16_9")
class NonCoprimeCrtGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "16.9"

    @property
    def problem_types(self) -> list[str]:
        # same_residue_pair (merge two identical congruences) DIED: the answer just
        # echoed the question's residue class — guessable, taught nothing.
        return ["compatible_pair", "incompatible_pair", "same_modulus_conflict"]

    # Lane sampling weights (aligned to problem_types order). The two rejection
    # lanes (incompatible_pair, same_modulus_conflict) both emit the constant
    # "no solution"; unweighted 1/3-each made "no solution" a 63% base-rate free
    # win, so the model collapses onto emitting it unconditionally (answer-label
    # collapse, cf. stage-14). Weighting compatible_pair to the majority makes a
    # blind "no solution" guess wrong ~60% of the time while keeping enough
    # rejection exposure to teach the gcap ∤ / a≠b gate. Sums to 10.
    _LANE_WEIGHTS = {"compatible_pair": 6, "incompatible_pair": 2, "same_modulus_conflict": 2}

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is None:
            types = self.problem_types
            problem_type = rng.choices(
                types, weights=[self._LANE_WEIGHTS[t] for t in types], k=1
            )[0]
        if problem_type == "same_modulus_conflict":
            modulus = rng.choice((6, 10, 12, 18, 99, 100))
            a = rng.randrange(modulus)
            b = (a + rng.choice((1, 2, 5, 9, 10))) % modulus
            if b == a:
                b = (a + 1) % modulus
            question = _question(
                rng,
                (
                    "Reject or merge the same-modulus CRT pair {a} mod {modulus}, {b} mod {modulus}.",
                    "Check whether $x\\equiv {a}$ and $x\\equiv {b}$ modulo {modulus} are compatible.",
                    "Use the shared-modulus gate for x={a} mod {modulus} and x={b} mod {modulus}.",
                    "Decide if the congruences {a} mod {modulus} and {b} mod {modulus} can both hold.",
                ),
                a=_fmt(a),
                b=_fmt(b),
                modulus=_fmt(modulus),
            )
            t = Trace(question)
            t.given(f"congruences=(({_fmt(a)}, {_fmt(modulus)}), ({_fmt(b)}, {_fmt(modulus)}))")
            t.goal("merge ∨ none")
            t.route("crt_merge")
            t.atom("gate", f"gcd={_fmt(modulus)}, gap={_fmt(b)}−{_fmt(a)}={_fmt(b - a)}")
            t.gate(f"{_fmt(b - a)} ∤ {_fmt(modulus)} ✗")
            t.qed(f"x ≡ {_fmt(a)} ∧ x ≡ {_fmt(b)} (mod {_fmt(modulus)}) impossible")
            t.answer("no solution")
            return self._problem(question=question, steps=t.build(), answer="no solution", stage=self.stage, problem_type=problem_type)

        m1, m2 = rng.choice(((6, 8), (10, 15), (12, 18), (18, 24), (27, 99), (40, 100)))
        gcd = math.gcd(m1, m2)
        a = rng.randrange(m1)
        if problem_type == "compatible_pair":
            b = (a + gcd * rng.randrange(m2 // gcd)) % m2
            residue, modulus, _ = _crt_residue(a, m1, b, m2) or (None, None, None)
            if residue is None or modulus is None:
                raise ValueError("compatible CRT sample failed compatibility")
            question = _question(
                rng,
                (
                    "Analyze the non-coprime CRT system $x\\equiv {a}\\pmod{{{m1}}}$, $x\\equiv {b}\\pmod{{{m2}}}$.",
                    "Use the shared-gcd CRT gate to merge $x\\equiv {a}$ mod {m1} and $x\\equiv {b}$ mod {m2}.",
                    "Merge the congruence pair ({a} mod {m1}, {b} mod {m2}).",
                ),
                a=_fmt(a),
                b=_fmt(b),
                m1=_fmt(m1),
                m2=_fmt(m2),
            )
            t = Trace(question)
            t.given(f"congruences=(({_fmt(a)}, {_fmt(m1)}), ({_fmt(b)}, {_fmt(m2)}))")
            t.goal("merged class ∨ none")
            t.route("crt_merge")
            t.atom("gate", f"gcd({_fmt(m1)},{_fmt(m2)})={_fmt(gcd)}")
            t.gate(f"{_fmt(b)}−{_fmt(a)}={_fmt(b - a)}, {_fmt(gcd)} ∣ {_fmt(b - a)} ✓")
            t.rw(f"x = {_fmt(a)}+{_fmt(m1)}t ≡ {_fmt(b)} (mod {_fmt(m2)}) → x ≡ {_fmt(residue)} (mod {_fmt(modulus)})")
            t.atom("construct", f"x=={_fmt(residue)} mod {_fmt(modulus)}")
            t.check(f"{_fmt(residue)} ≡ {_fmt(a)} (mod {_fmt(m1)}) ∧ {_fmt(residue)} ≡ {_fmt(b)} (mod {_fmt(m2)}) ✓")
            answer = f"{_fmt(residue)} mod {_fmt(modulus)}"
            t.answer(answer)
        else:
            b = (a + rng.choice([delta for delta in range(1, m2) if delta % gcd != 0])) % m2
            question = _question(
                rng,
                (
                    "Analyze the non-coprime CRT system $x\\equiv {a}\\pmod{{{m1}}}$, $x\\equiv {b}\\pmod{{{m2}}}$.",
                    "Use the shared-gcd CRT gate on residues {a} mod {m1} and {b} mod {m2}.",
                    "Decide the congruence pair ({a} mod {m1}, {b} mod {m2}).",
                ),
                a=_fmt(a),
                b=_fmt(b),
                m1=_fmt(m1),
                m2=_fmt(m2),
            )
            t = Trace(question)
            t.given(f"congruences=(({_fmt(a)}, {_fmt(m1)}), ({_fmt(b)}, {_fmt(m2)}))")
            t.goal("merged class ∨ none")
            t.route("crt_merge")
            t.atom("gate", f"gcd({_fmt(m1)},{_fmt(m2)})={_fmt(gcd)}")
            t.gate(f"{_fmt(b)}−{_fmt(a)}={_fmt(b - a)}, {_fmt(gcd)} ∤ {_fmt(b - a)} ✗")
            t.qed(f"residues disagree mod {_fmt(gcd)}")
            answer = "no solution"
            t.answer(answer)
        return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("modular_inverse_gcd_16_10")
class ModularInverseGcdGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "16.10"

    @property
    def problem_types(self) -> list[str]:
        return ["inverse_exists", "inverse_blocked", "linear_congruence_many"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "linear_congruence_many":
            modulus = rng.choice((8, 10, 12, 18, 24, 36, 100))
            a = rng.choice([value for value in (2, 4, 6, 8, 10, 12, 24) if math.gcd(value, modulus) > 1])
            gcd = math.gcd(a, modulus)
            b = gcd * rng.choice((0, 1, 2, 5, 9))
            solutions = _linear_congruence_solutions(a, b, modulus)
            given = f"solve {_fmt(a)}x=={_fmt(b)} mod {_fmt(modulus)}"
            answer = _fmt_set(solutions)

            def _build(question: str) -> Problem:
                t = Trace(question)
                t.given(given)
                t.goal(f"all x mod {_fmt(modulus)}")
                t.route("gcd_normalize")
                t.atom("gate", f"gcd({_fmt(a)},{_fmt(modulus)})={_fmt(gcd)} ∣ {_fmt(b)} ✓")
                t.atom("normalize", f"÷{_fmt(gcd)} → {_fmt(a // gcd)}x≡{_fmt(b // gcd)} (mod {_fmt(modulus // gcd)})")
                t.atom("construct", f"solutions mod {_fmt(modulus)} = {_fmt_set(solutions)}")
                t.check(f"each x ∈ {_fmt_set(solutions)}: {_fmt(a)}x ≡ {_fmt(b)} (mod {_fmt(modulus)}) ✓")
                t.answer(answer)
                return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)
        elif problem_type == "inverse_blocked":
            modulus = rng.choice((8, 10, 12, 18, 24, 99, 100))
            a = rng.choice([value for value in (2, 4, 6, 9, 10, 24, 99) if math.gcd(value, modulus) > 1])
            gcd = math.gcd(a, modulus)
            given = f"solve {_fmt(a)}u==1 mod {_fmt(modulus)}"
            answer = "no inverse"

            def _build(question: str) -> Problem:
                t = Trace(question)
                t.given(given)
                t.goal("inverse ∨ none")
                t.route("gcd_normalize")
                t.atom("gate", f"gcd({_fmt(a)},{_fmt(modulus)})={_fmt(gcd)}")
                t.atom("reject", f"gcd={_fmt(gcd)}≠1 ✗")
                t.check(f"{_fmt(gcd)} ∣ {_fmt(a)}u but {_fmt(gcd)} ∤ 1")
                t.answer(answer)
                return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)
        else:
            modulus = rng.choice((7, 9, 11, 13, 25, 40, 101))
            a = rng.choice([value for value in (2, 3, 7, 9, 11, 24, 99) if math.gcd(value, modulus) == 1])
            inverse = _mod_inverse(a, modulus)
            if inverse is None:
                raise ValueError("inverse_exists sample must be coprime")
            product = a * inverse
            k = (product - 1) // modulus
            given = f"solve {_fmt(a)}u==1 mod {_fmt(modulus)}"
            answer = _fmt(inverse)

            def _build(question: str) -> Problem:
                t = Trace(question)
                t.given(given)
                t.goal("modular inverse")
                t.route("gcd_normalize")
                t.atom("gate", f"gcd({_fmt(a)},{_fmt(modulus)})=1 ✓")
                # Derivation shown (no magic jump): a·u = k·m+1 certificate.
                t.eval(f"{_fmt(a)}·{_fmt(inverse)} = {_fmt(product)} = {_fmt(k)}·{_fmt(modulus)}+1 → u ≡ {_fmt(inverse)}")
                t.atom("construct", f"u={_fmt(inverse)}")
                t.check(f"{_fmt(a)}·{_fmt(inverse)} mod {_fmt(modulus)} = 1 ✓")
                t.answer(answer)
                return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)
        rhs_text = "1" if "u==1" in given else _fmt(b)
        question_templates = (
            "Apply the gcd gate to ${a}x\\equiv {b}\\pmod{{{modulus}}}$.",
            "Solve or reject the modular equation ${a}x={b}$ mod {modulus}.",
            "Use the coefficient-modulus gcd to resolve ${a}x\\equiv {b}$ modulo {modulus}.",
            "List the valid residue classes for ${a}x\\equiv {b}$ modulo {modulus}.",
            "Check whether ${a}x\\equiv {b}$ has zero, one, or many classes modulo {modulus}.",
            "Audit the inverse legality before solving ${a}x\\equiv {b}\\pmod{{{modulus}}}$.",
            "Reduce the congruence ${a}x\\equiv {b}$ by the coefficient gcd modulo {modulus}.",
            "Find the solution set for ${a}x={b}$ after the gcd divisibility check mod {modulus}.",
        )
        question = rng.choice(question_templates).format(
            a=_fmt(a),
            b=rhs_text,
            modulus=_fmt(modulus),
        )
        return _build(question)


def _fermat_exponents(prime: int) -> tuple[int, ...]:
    """Exponent pool for the 16.11/23.1 `fermat_prime` lane.

    Named because the lane consults it twice: once to decide whether a prime has
    any exponent that both fits the token ceiling and does real work, and once to
    draw. See `MAX_LADDER_RUNGS` in advanced_strategy.py.
    """
    return (prime - 1, 2 * (prime - 1) + 1, 99, 100)


@GeneratorRegistry.register("euler_fermat_wilson_16_11")
class EulerFermatWilsonGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "16.11"

    @property
    def problem_types(self) -> list[str]:
        return ["euler_valid", "euler_invalid", "fermat_prime", "wilson_prime"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "euler_invalid":
            modulus = rng.choice((8, 10, 12, 18, 24, 100))
            base = rng.choice([value for value in (2, 4, 6, 10, 24) if math.gcd(value, modulus) > 1])
            exponent = rng.choice((10, 24, 99, 100))
            gcd = math.gcd(base, modulus)
            given = f"base={_fmt(base)}, exponent={_fmt(exponent)}, modulus={_fmt(modulus)}"
            answer = "Euler invalid"

            def _build(question: str) -> Problem:
                t = Trace(question)
                t.given(given)
                t.goal("Euler legality")
                t.route("euler_reduce")
                t.atom("gate", f"gcd({_fmt(base)},{_fmt(modulus)})={_fmt(gcd)}")
                t.atom("reject", f"gcd={_fmt(gcd)}≠1 → φ-reduction illegal")
                t.check(f"{_fmt(gcd)} ∤ 1 → φ-reduction blocked")
                t.answer(answer)
                return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)
        elif problem_type == "fermat_prime":
            # Prime 101 drops out here, and the filter says why rather than
            # hardcoding the shorter list. Its exponents reduce to {0, 1, 99, 0}
            # -> ladders of {100, 1, 99, 100}: three blow the token ceiling
            # (up to 1,361 tokens, answer block truncated away) and the only
            # survivor is the 1-rung one, whose answer is base¹ = base, a
            # verbatim copy of a question literal. Capping alone would therefore
            # have made every prime-101 draw a copy and pushed this lane's
            # answer-in-question rate 20.4% -> 32.8%; a ceiling repair must not
            # buy headroom with a leak. A prime earns its place only if some
            # affordable exponent does real work (>=2 rungs).
            prime = rng.choice([
                p
                for p in (5, 7, 11, 13, 17, 101)
                if any(
                    2 <= _ladder_rungs(e % (p - 1), p - 1) <= MAX_LADDER_RUNGS
                    for e in _fermat_exponents(p)
                )
            ])
            base = rng.choice([value for value in (2, 3, 7, 10, 24, 99) if value % prime != 0])
            # Within a retained prime the 1-rung exponent stays: for base > prime
            # (24 and 99 here) base¹ mod p is a real reduction, and this keeps
            # the surviving lanes byte-identical to what they rendered before.
            exponent = rng.choice([
                e
                for e in _fermat_exponents(prime)
                if _ladder_rungs(e % (prime - 1), prime - 1) <= MAX_LADDER_RUNGS
            ])
            reduced = exponent % (prime - 1)
            answer_value = pow(base, exponent, prime)
            ladder, _res = _power_ladder(base, reduced if reduced > 0 else (prime - 1), prime)
            given = f"prime={_fmt(prime)}, base={_fmt(base)}, exponent={_fmt(exponent)}"
            answer = _fmt(answer_value)

            def _build(question: str) -> Problem:
                t = Trace(question)
                t.given(given)
                t.goal(f"{_fmt(base)}^{_fmt(exponent)} mod {_fmt(prime)}")
                t.route("fermat_reduce")
                t.gate(f"{_fmt(prime)}∤{_fmt(base)} ✓ → {_fmt(base)}^{_fmt(prime - 1)} ≡ 1 (mod {_fmt(prime)})")
                t.rw(f"exponent mod {_fmt(prime - 1)}={_fmt(reduced)}: {_fmt(exponent)} = {_fmt(prime - 1)}·{_fmt(exponent // (prime - 1))}+{_fmt(reduced)} → {_fmt(base)}^{_fmt(reduced)}")
                t.eval(ladder)
                t.check(f"{_fmt(base)}^{_fmt(exponent)} mod {_fmt(prime)} = {_fmt(answer_value)}, residue={_fmt(answer_value)} ✓")
                t.answer(answer)
                return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=float(answer_value))
        elif problem_type == "wilson_prime":
            prime = rng.choice((5, 7, 11, 13, 17, 101))
            answer_value = prime - 1
            given = f"prime={_fmt(prime)}"
            answer = _fmt(answer_value)

            def _build(question: str) -> Problem:
                t = Trace(question)
                t.given(given)
                t.goal(f"({_fmt(prime)}−1)! mod {_fmt(prime)}")
                t.use("wilson", f"({_fmt(prime)}−1)! ≡ −1 (mod {_fmt(prime)})")
                t.rw(f"−1 ≡ {_fmt(prime)}−1 = {_fmt(answer_value)} (mod {_fmt(prime)})")
                t.check(f"residue is {_fmt(answer_value)} ✓")
                t.answer(answer)
                return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=float(answer_value))
        else:
            modulus = rng.choice((9, 10, 25, 27, 49, 100, 101))
            base = rng.choice([value for value in (2, 3, 7, 11, 24, 99) if math.gcd(value, modulus) == 1])
            phi = _euler_phi(modulus)
            # Drop exponents whose φ-reduction would render more than
            # MAX_LADDER_RUNGS rungs: modulus 101 loses e ∈ {99, 100, 999}
            # (99, 100 and 99 rungs, up to 1,343 tokens), modulus 49 loses
            # e=999 (33) and modulus 100 loses e ∈ {100, 999} (40, 39).
            # `phi` is computed before the draw but consumes no rng, so the
            # draw order the other lanes see is unchanged.
            exponent = rng.choice([
                e
                for e in (24, 99, 100, 101, 999)
                if _ladder_rungs(e % phi, phi) <= MAX_LADDER_RUNGS
            ])
            reduced = exponent % phi
            answer_value = pow(base, exponent, modulus)
            ladder, _res = _power_ladder(base, reduced if reduced > 0 else phi, modulus)
            given = f"base={_fmt(base)}, exponent={_fmt(exponent)}, modulus={_fmt(modulus)}"
            answer = _fmt(answer_value)

            def _build(question: str) -> Problem:
                t = Trace(question)
                t.given(given)
                t.goal(f"{_fmt(base)}^{_fmt(exponent)} mod {_fmt(modulus)}")
                t.route("euler_reduce")
                t.gate(f"gcd({_fmt(base)},{_fmt(modulus)}) = 1 ✓ → phi={_fmt(phi)}")
                t.rw(f"exponent mod phi={_fmt(reduced)}: {_fmt(exponent)} = {_fmt(phi)}·{_fmt(exponent // phi)}+{_fmt(reduced)} → {_fmt(base)}^{_fmt(reduced)}")
                t.eval(ladder)
                t.check(f"{_fmt(base)}^{_fmt(exponent)} mod {_fmt(modulus)} = {_fmt(answer_value)}, residue={_fmt(answer_value)} ✓")
                t.answer(answer)
                return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=float(answer_value))
        question = _question(
            rng,
            (
                "Select the legal Euler/Fermat/Wilson move for {given} and compute or reject it.",
                "Resolve the modular theorem gate for {given} before computing the residue.",
                "Audit the theorem preconditions in {given}, then finish the modular calculation or rejection.",
            ),
            given=given,
        )
        return _build(question)


@GeneratorRegistry.register("multiplicative_functions_16_12")
class MultiplicativeFunctionsGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "16.12"

    @property
    def problem_types(self) -> list[str]:
        return ["phi_tau_sigma", "n_equals_one", "coprime_product", "noncoprime_product_gate"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "coprime_product":
            a, b = rng.choice(((9, 25), (16, 27), (25, 36), (49, 100), (81, 101)))
            phi_a, phi_b = _euler_phi(a), _euler_phi(b)
            tau_a, tau_b = _divisor_count(a), _divisor_count(b)
            sigma_a, sigma_b = _sigma(a), _sigma(b)
            phi, tau, sigma = phi_a * phi_b, tau_a * tau_b, sigma_a * sigma_b
            answer = f"phi={_fmt(phi)}, tau={_fmt(tau)}, sigma={_fmt(sigma)}"
            question = _question(
                rng,
                (
                    "Use coprime multiplicativity to compute phi, tau, sigma for {a}*{b}.",
                    "Check gcd({a},{b}) before evaluating arithmetic functions of their product.",
                    "Find phi(ab), tau(ab), sigma(ab) for coprime a={a}, b={b}.",
                    "Multiply local arithmetic-function values for the coprime product {a}*{b}.",
                ),
                a=_fmt(a),
                b=_fmt(b),
            )
            t = Trace(question, extra_literals=(a, b))
            t.given(f"a={_fmt(a)}, b={_fmt(b)}, gcd(a,b)=1")
            t.goal(f"φ,τ,σ of {_fmt(a)}·{_fmt(b)}")
            t.route("multiplicative")
            t.atom("gate", "gcd(a,b)=1 ✓")
            t.eval(f"φ({_fmt(a)})={_fmt(phi_a)}, φ({_fmt(b)})={_fmt(phi_b)} → φ={_fmt(phi_a)}·{_fmt(phi_b)}={_fmt(phi)}")
            t.eval(f"τ={_fmt(tau_a)}·{_fmt(tau_b)}={_fmt(tau)}, σ={_fmt(sigma_a)}·{_fmt(sigma_b)}={_fmt(sigma)}")
            t.atom("construct", answer)
            t.check(f"gcd({_fmt(a)},{_fmt(b)})=1 → supports disjoint ✓")
            t.answer(answer)
            return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "noncoprime_product_gate":
            a, b = rng.choice(((12, 18), (16, 24), (25, 100), (36, 72)))
            n = a * b
            gcd = math.gcd(a, b)
            phi, tau, sigma = _euler_phi(n), _divisor_count(n), _sigma(n)
            factors = _fmt_factorization(_prime_factorization(n))
            answer = f"phi={_fmt(phi)}, tau={_fmt(tau)}, sigma={_fmt(sigma)}"
            question = _question(
                rng,
                (
                    "Audit non-coprime multiplicativity for a={a}, b={b}.",
                    "Compute arithmetic functions of {a}*{b} after rejecting the coprime shortcut.",
                    "Check the shared prime factor before evaluating phi, tau, sigma of {a}*{b}.",
                    "Merge prime exponents for the non-coprime product {a}*{b}.",
                ),
                a=_fmt(a),
                b=_fmt(b),
            )
            t = Trace(question, extra_literals=(a, b, n))
            t.given(f"a={_fmt(a)}, b={_fmt(b)}")
            t.goal(f"φ,τ,σ of {_fmt(a)}·{_fmt(b)}")
            t.route("multiplicative")
            t.atom("gate", f"gcd({_fmt(a)},{_fmt(b)})={_fmt(gcd)} > 1")
            t.atom("reject", f"φ(ab)=φ(a)φ(b) invalid (gcd={_fmt(gcd)}>1)")
            t.rw(f"ab={_fmt(n)}={factors}")
            t.atom("construct", answer)
            t.check(f"φ={_fmt(phi)}, τ={_fmt(tau)}, σ={_fmt(sigma)} from merged exponents ✓")
            t.answer(answer)
            return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)

        n = 1 if problem_type == "n_equals_one" else rng.choice((16, 25, 36, 72, 81, 99, 100, 101, 1_000))
        phi, tau, sigma = _euler_phi(n), _divisor_count(n), _sigma(n)
        factors = "1" if n == 1 else _fmt_factorization(_prime_factorization(n))
        answer = f"phi={_fmt(phi)}, tau={_fmt(tau)}, sigma={_fmt(sigma)}"
        question = _question(
            rng,
            (
                "Compute phi, tau, and sigma for n={n}.",
                "Factor n={n}, then evaluate phi(n), tau(n), and sigma(n).",
                "Find the three multiplicative-function values at n={n}.",
                "Use the prime-power formulae for phi, tau, sigma at n={n}.",
                "Evaluate the arithmetic-function triple attached to n={n}.",
                "Derive phi(n), tau(n), sigma(n) from the factorization of n={n}.",
            ),
            n=_fmt(n),
        )
        t = Trace(question)
        t.given(f"n={_fmt(n)}")
        t.goal(f"φ,τ,σ of {_fmt(n)}")
        t.route("multiplicative")
        t.atom("gate", f"n>0, factorization={factors}")
        if n == 1:
            t.eval("φ(1)=1, τ(1)=1, σ(1)=1")
        else:
            local = "; ".join(
                f"p={_fmt(p)}^{e}: φ={_fmt(p ** e - p ** (e - 1))}, τ={_fmt(e + 1)}, σ={_fmt((p ** (e + 1) - 1) // (p - 1))}"
                for p, e in _prime_factorization(n).items()
            )
            t.eval(local)
        t.atom("construct", answer)
        t.check(f"φ={_fmt(phi)}, τ={_fmt(tau)}, σ={_fmt(sigma)} ✓")
        t.answer(answer)
        return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("quadratic_residues_16_13")
class QuadraticResiduesGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "16.13"

    @property
    def problem_types(self) -> list[str]:
        return ["small_table", "legendre_reject", "zero_residue", "full_residue_table"]

    # Three of four lanes emit a constant answer: small_table + legendre_reject
    # both → "no solution", zero_residue → "solution exists". Only full_residue_table
    # yields a varied residue set. Unweighted 1/4-each made verdict base-rate 57%
    # ("no solution") — a guessable free win on the 10x answer token (answer-label
    # collapse, cf. 16.9). Give the only high-entropy lane (full_residue_table) the
    # majority weight and keep each constant lane modest, so no single answer string
    # (verdict OR affirmative) dominates. Sums to 6: "no solution" → 1/3, "solution
    # exists" → 1/6, varied sets → 1/2 (spread across distinct primes).
    _LANE_WEIGHTS = {
        "small_table": 1,
        "legendre_reject": 1,
        "zero_residue": 1,
        "full_residue_table": 3,
    }

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is None:
            types = self.problem_types
            problem_type = rng.choices(
                types, weights=[self._LANE_WEIGHTS[t] for t in types], k=1
            )[0]
        if problem_type == "zero_residue":
            modulus = rng.choice((4, 8, 9, 16, 25))
            residues = _residue_table(2, modulus)
            question = _question(
                rng,
                (
                    "Check whether 0 is a quadratic residue modulo {modulus}.",
                    "Use the square table to handle x^2==0 mod {modulus}.",
                    "Find a witness for the zero residue modulo {modulus}.",
                    "Audit the target 0 row in the quadratic-residue table modulo {modulus}.",
                ),
                modulus=_fmt(modulus),
            )
            t = Trace(question, extra_literals=(modulus,))
            t.given(f"x^2==0 mod {_fmt(modulus)}")
            t.goal("witness ∨ none")
            t.route("residue_table")
            t.atom("choose_modulus", f"{_fmt(modulus)} with square_residues={_fmt_set(residues)}")
            t.atom("case", "target=0 ∈ table")
            t.wit(f"x ≡ 0 → x² ≡ 0 (mod {_fmt(modulus)})")
            t.check("0² = 0 ✓")
            t.answer("solution exists")
            return self._problem(question=question, steps=t.build(), answer="solution exists", stage=self.stage, problem_type=problem_type)

        if problem_type == "full_residue_table":
            modulus = rng.choice((5, 7, 8, 9, 11, 16))
            residues = _residue_table(2, modulus)
            answer = _fmt_set(residues)
            question = _question(
                rng,
                (
                    "List all square residues modulo {modulus}.",
                    "Enumerate the quadratic-residue table modulo {modulus}.",
                    "Square every residue class modulo {modulus} and collect the outputs.",
                    "Build the complete square table for modulus {modulus}.",
                ),
                modulus=_fmt(modulus),
            )
            t = Trace(question, extra_literals=(modulus,))
            t.given(f"modulus={_fmt(modulus)}")
            t.goal(f"squares mod {_fmt(modulus)}")
            t.route("residue_table")
            t.atom("branch_exhaustive", f"modulus={_fmt(modulus)}, residues={_fmt_set(set(range(modulus)))}")
            # Table shown compactly; answer pinned via the \in membership marker.
            t.eval("; ".join(f"{value}²≡{pow(value, 2, modulus)}" for value in range(modulus)))
            t.atom("construct", f"squares mod {_fmt(modulus)} \\in square_residues={_fmt_set(residues)}")
            t.check(f"all {_fmt(modulus)} classes squared ✓")
            t.answer(answer)
            return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "legendre_reject":
            prime = rng.choice((7, 11, 13, 17, 19))
            target = rng.choice([value for value in range(1, prime) if _legendre_symbol(value, prime) == -1])
            residues = _residue_table(2, prime)
            exponent = (prime - 1) // 2
            euler_val = pow(target, exponent, prime)  # == prime-1 (≡ -1) for a nonresidue
            question = _question(
                rng,
                (
                    "Reject x^2 == {target} mod {prime}.",
                    "Show {target} is a quadratic nonresidue modulo {prime}.",
                    "Use the prime-modulus residue test on x^2 == {target} mod {prime}.",
                    "Check Euler's square-residue criterion for target {target} modulo {prime}.",
                ),
                target=_fmt(target),
                prime=_fmt(prime),
            )
            t = Trace(question, extra_literals=(target, prime))
            t.given(f"x^2=={_fmt(target)} mod {_fmt(prime)}")
            t.goal("solve ∨ reject")
            t.use("euler_criterion", f"({_fmt(target)}∣{_fmt(prime)}) ≡ {_fmt(target)}^{_fmt(exponent)} (mod {_fmt(prime)})")
            t.eval(f"{_fmt(target)}^{_fmt(exponent)} ≡ {_fmt(euler_val)} = {_fmt(prime)}−1 ≡ −1 (mod {_fmt(prime)})")
            t.atom("case", "Legendre_symbol=-1")
            t.check(f"{_fmt(target)} ∉ square_residues={_fmt_set(residues)}")
            t.answer("no solution")
            return self._problem(question=question, steps=t.build(), answer="no solution", stage=self.stage, problem_type=problem_type)

        modulus = rng.choice((7, 8, 9, 11, 16))
        target = _small_square_nonresidue(modulus)
        residues = _residue_table(2, modulus)
        question = _question(
            rng,
            (
                "Use a residue table to reject x^2 == {target} mod {modulus}.",
                "Enumerate square residues modulo {modulus} and test {target}.",
                "Decide whether x^2 can hit {target} modulo {modulus}.",
                "Compare target {target} against the complete square table modulo {modulus}.",
            ),
            target=_fmt(target),
            modulus=_fmt(modulus),
        )
        t = Trace(question, extra_literals=(target, modulus))
        t.given(f"x^2=={_fmt(target)} mod {_fmt(modulus)}")
        t.goal("solve ∨ reject")
        t.route("residue_table")
        t.atom("choose_modulus", f"{_fmt(modulus)} with square_residues={_fmt_set(residues)}")
        t.atom("case", f"target={_fmt(target)} ∉ table")
        t.check(f"no x: x² ≡ {_fmt(target)} (mod {_fmt(modulus)})")
        t.answer("no solution")
        return self._problem(question=question, steps=t.build(), answer="no solution", stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("pell_type_16_14")
class PellTypeGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "16.14"

    @property
    def problem_types(self) -> list[str]:
        return ["first_solution", "next_solution", "square_d_reject", "negative_d_reject"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "square_d_reject":
            a = rng.choice((2, 3, 5, 10))
            d = a * a
            question = _question(
                rng,
                (
                    "Check whether D={d} is legal for a Pell recurrence.",
                    "Reject the Pell shortcut for $x^2-{d}y^2=1$ if D is square.",
                    "Audit the nonsquare-D gate before solving $x^2-{d}y^2=1$.",
                    "Factor the square-D equation $x^2-{d}y^2=1$.",
                ),
                d=_fmt(d),
            )
            t = Trace(question, extra_literals=(d, a))
            t.given(f"x^2-{_fmt(d)}y^2=1")
            t.goal("Pell legality")
            t.route("pell")
            t.atom("gate", f"√D={_fmt(a)} ∈ ℤ → D={_fmt(d)} square")
            t.rw(f"(x-{_fmt(a)}y)(x+{_fmt(a)}y)=1")
            t.atom("reject", "square-D Pell recurrence ✗")
            t.check(f"x∓{_fmt(a)}y=±1 → y=0, no recurrence")
            t.answer("Pell recurrence invalid")
            return self._problem(question=question, steps=t.build(), answer="Pell recurrence invalid", stage=self.stage, problem_type=problem_type)

        if problem_type == "negative_d_reject":
            d = -rng.choice((1, 2, 3, 5, 10))
            question = _question(
                rng,
                (
                    "Audit the positive-D gate for $x^2-({d})y^2=1$.",
                    "Decide whether a Pell recurrence applies when D={d}.",
                    "Use the sign of D={d} before trying a Pell solution.",
                    "Resolve $x^2-({d})y^2=1$ without using the positive Pell branch.",
                ),
                d=_fmt(d),
            )
            t = Trace(question, extra_literals=(d, abs(d)))
            t.given(f"x^2-{_fmt(d)}y^2=1")
            t.goal("positive-D legality")
            t.route("pell")
            t.atom("gate", f"D={_fmt(d)} < 0")
            t.rw(f"x^2+{_fmt(abs(d))}y^2=1")
            t.atom("bound", "y>0 → x²+ky²≥k+1>1 ✗")
            t.check("positive-D branch = ∅")
            t.answer("positive-D branch invalid")
            return self._problem(question=question, steps=t.build(), answer="positive-D branch invalid", stage=self.stage, problem_type=problem_type)

        d = rng.choice((2, 3, 5, 6, 7, 10, 11, 13))
        x, y = _first_pell_solution(d)
        if problem_type == "next_solution":
            next_x, next_y = _pell_next(x, y, d)
            answer = f"({_fmt(next_x)}, {_fmt(next_y)})"
            question = _question(
                rng,
                (
                    "Given the fundamental solution ({x}, {y}) of x^2-{d}y^2=1, find the next larger positive solution.",
                    "From the minimal Pell solution ({x}, {y}) for D={d}, construct the next positive solution of x^2-{d}y^2=1.",
                    "The smallest positive solution of x^2-{d}y^2=1 is ({x}, {y}); find the next positive solution.",
                ),
                d=_fmt(d),
                x=_fmt(x),
                y=_fmt(y),
            )
            t = Trace(question, extra_literals=(d, x, y, next_x, next_y))
            t.given(f"minimal Pell solution ({_fmt(x)}, {_fmt(y)}) for D={_fmt(d)}")
            t.goal("next positive solution")
            t.use("pell_unit", f"({_fmt(x)}+{_fmt(y)}√{_fmt(d)})² = ({_fmt(x)}²+{_fmt(d)}·{_fmt(y)}²) + 2·{_fmt(x)}·{_fmt(y)}√{_fmt(d)}")
            t.eval(f"x'={_fmt(x)}²+{_fmt(d)}·{_fmt(y)}²={_fmt(next_x)}; y'=2·{_fmt(x)}·{_fmt(y)}={_fmt(next_y)}")
            t.atom("construct", f"next=({_fmt(next_x)}, {_fmt(next_y)})")
            t.check(f"{_fmt(next_x)}²-{_fmt(d)}·{_fmt(next_y)}²=1 ✓")
            t.answer(answer)
        else:
            answer = f"({_fmt(x)}, {_fmt(y)})"
            question = _question(
                rng,
                (
                    "Find the fundamental (smallest positive) solution of x^2-{d}y^2=1.",
                    "Compute the minimal positive solution of the Pell equation x^2-{d}y^2=1.",
                    "Find the smallest positive integers x,y with x^2-{d}y^2=1.",
                ),
                d=_fmt(d),
            )
            t = Trace(question, extra_literals=(d, x, y))
            t.given(f"x^2-{_fmt(d)}y^2=1, x,y>0")
            t.goal("first Pell solution")
            t.route("pell")
            t.atom("gate", f"D={_fmt(d)} nonsquare")
            t.atom("bound", f"minimality_ledger: ∀y'<{_fmt(y)}: 1+{_fmt(d)}y'²∉squares")
            t.atom("construct", f"candidate=({_fmt(x)}, {_fmt(y)})")
            t.check(f"{_fmt(x)}²-{_fmt(d)}·{_fmt(y)}²=1, y minimal ✓")
            t.answer(answer)
        return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("sum_two_squares_16_15")
class SumTwoSquaresGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "16.15"

    @property
    def problem_types(self) -> list[str]:
        return ["construct", "obstruct", "zero_construct", "prime_3_mod4_obstruct"]

    # obstruct and prime_3_mod4_obstruct both emit the constant "no representation";
    # unweighted 1/4-each made verdict base-rate 50% — guessable on the 10x answer
    # token (answer-label collapse, cf. 16.9). Promote the two constructive lanes
    # (construct, zero_construct → an actual (x, y) witness) and demote the two
    # obstruction lanes so a blind "no representation" guess is wrong ~2/3 of the
    # time while keeping obstruction exposure. Sums to 6; verdict share → 1/3.
    _LANE_WEIGHTS = {
        "construct": 2,
        "obstruct": 1,
        "zero_construct": 2,
        "prime_3_mod4_obstruct": 1,
    }

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is None:
            types = self.problem_types
            problem_type = rng.choices(
                types, weights=[self._LANE_WEIGHTS[t] for t in types], k=1
            )[0]
        if problem_type == "zero_construct":
            n = rng.choice((0, 1, 4, 9, 100))
            x = math.isqrt(n)
            answer = f"({_fmt(x)}, 0)"
            question = _question(
                rng,
                (
                    "Represent square n={n} as a sum of two squares with one zero term.",
                    "Find a zero-term square-sum witness for {n}.",
                    "Construct x,y with x^2+y^2={n} using y=0.",
                    "Check the boundary square-sum representation for n={n}.",
                ),
                n=_fmt(n),
            )
            t = Trace(question, extra_literals=(n, x))
            t.given(f"n={_fmt(n)}")
            t.goal(f"x²+y²={_fmt(n)}, y=0")
            t.route("two_squares")
            t.eval(f"√{_fmt(n)}={_fmt(x)} → x={_fmt(x)}")
            t.atom("construct", f"x={_fmt(x)}, y=0")
            t.check(f"{_fmt(x)}²+0²={_fmt(n)} ✓")
            t.answer(answer)
            return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "prime_3_mod4_obstruct":
            p = rng.choice((3, 7, 11, 19, 43, 103))
            question = _question(
                rng,
                (
                    "Reject x^2+y^2={p} for prime p={p}.",
                    "Use residues modulo 4 on the prime square-sum target {p}.",
                    "Show why a prime {p} congruent to 3 mod 4 is not x^2+y^2.",
                    "Audit the square-residue table before representing p={p}.",
                ),
                p=_fmt(p),
            )
            t = Trace(question, extra_literals=(p,))
            t.given(f"prime p={_fmt(p)} and x^2+y^2=p")
            t.goal("witness ∨ none")
            t.route("two_squares")
            t.atom("choose_modulus", "4 with square_residues={0, 1}")
            t.atom("case", f"p mod 4={_fmt(p % 4)}")
            t.atom("reject", "x²+y² ∈ {0,1,2} mod 4, ≠3")
            t.check(f"{_fmt(p)} ≡ 3 (mod 4) → no representation")
            t.answer("no representation")
            return self._problem(question=question, steps=t.build(), answer="no representation", stage=self.stage, problem_type=problem_type)

        if problem_type == "obstruct":
            q = rng.choice((3, 7, 11, 19, 27, 99))
            n = 4 * q + 3
            question = _question(
                rng,
                (
                    "Use residues to reject x^2+y^2={n}.",
                    "Show that {n} is impossible as a sum of two integer squares.",
                    "Apply the modulo 4 square-sum obstruction to x^2+y^2={n}.",
                    "Compare x^2+y^2 modulo 4 against target {n}.",
                ),
                n=_fmt(n),
            )
            t = Trace(question, extra_literals=(n,))
            t.given(f"x^2+y^2={_fmt(n)}")
            t.goal("witness ∨ none")
            t.route("two_squares")
            t.atom("choose_modulus", "4 with square_residues={0, 1}")
            t.atom("case", f"right_side mod 4={_fmt(n % 4)}")
            t.check(f"x²+y² ∈ {{0,1,2}} mod 4 ≠ {_fmt(n % 4)} → {_fmt(n)} impossible")
            t.answer("no representation")
            return self._problem(question=question, steps=t.build(), answer="no representation", stage=self.stage, problem_type=problem_type)

        n = rng.choice((5, 13, 25, 29, 37, 41, 65, 97, 101))
        x, y = _sum_two_squares(n) or (None, None)
        if x is None or y is None:
            raise ValueError("construct sample must be a sum of two squares")
        x, y = min(x, y), max(x, y)
        answer = f"({_fmt(x)}, {_fmt(y)})"
        question = _question(
            rng,
            (
                "Represent {n} as a sum of two squares.",
                "Find an integer square-sum witness for {n}.",
                "Construct x,y with x^2+y^2={n}.",
                "Search bounded squares to witness x^2+y^2={n}.",
            ),
            n=_fmt(n),
        )
        t = Trace(question, extra_literals=(n, x, y))
        t.given(f"n={_fmt(n)}")
        t.goal(f"x²+y²={_fmt(n)}")
        t.route("two_squares")
        t.rw(f"x ≤ √{_fmt(n)} → x ≤ {math.isqrt(n)}")
        t.eval(f"{_fmt(n)}−{_fmt(x)}²={_fmt(n - x * x)}={_fmt(y)}² ✓")
        t.atom("construct", f"x={_fmt(x)}, y={_fmt(y)}")
        t.check(f"{_fmt(x)}²+{_fmt(y)}²={_fmt(n)} ✓")
        t.answer(answer)
        return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("exponential_diophantine_16_16")
class ExponentialDiophantineGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "16.16"

    @property
    def problem_types(self) -> list[str]:
        return ["bounded_unique", "parity_reject", "mod3_reject", "mod4_reject"]

    # Three of the four lanes (parity_reject, mod3_reject, mod4_reject) all emit
    # the constant "no solution"; unweighted 1/4-each made verdict base-rate 72% —
    # the dominant answer-label collapse in this file (cf. 16.9). Promote the real
    # solving lane (bounded_unique → an actual (x, y) pair) to the majority so a
    # blind "no solution" guess is wrong ~5/8 of the time, while keeping all three
    # obstruction moduli (2, 3, 4) exposed. Sums to 8; verdict share → 3/8.
    _LANE_WEIGHTS = {
        "bounded_unique": 5,
        "parity_reject": 1,
        "mod3_reject": 1,
        "mod4_reject": 1,
    }

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is None:
            types = self.problem_types
            problem_type = rng.choices(
                types, weights=[self._LANE_WEIGHTS[t] for t in types], k=1
            )[0]
        if problem_type == "parity_reject":
            target = rng.choice((3, 5, 9, 99, 999))
            given = f"2^x+2^y={_fmt(target)} with x,y>=1"

            def _build(question: str) -> Problem:
                t = Trace(question, extra_literals=(target,))
                t.given(given)
                t.goal("solutions ∨ none")
                t.route("modular_obstruct")
                t.atom("choose_modulus", "2")
                t.atom("case", "left_side==0 mod 2")
                t.check(f"right_side={_fmt(target)} ≡ 1 (mod 2) ✗")
                t.answer("no solution")
                return self._problem(question=question, steps=t.build(), answer="no solution", stage=self.stage, problem_type=problem_type)
        elif problem_type == "mod3_reject":
            target = rng.choice((2, 5, 8, 11, 101))
            given = f"3^x+3^y={_fmt(target)} with x,y>=1"

            def _build(question: str) -> Problem:
                t = Trace(question, extra_literals=(target,))
                t.given(given)
                t.goal("solutions ∨ none")
                t.route("modular_obstruct")
                t.atom("choose_modulus", "3")
                t.atom("case", "left_side==0 mod 3")
                t.atom("reject", f"right_side mod 3={_fmt(target % 3)}≠0")
                t.check(f"3 ∤ {_fmt(target)} ✗")
                t.answer("no solution")
                return self._problem(question=question, steps=t.build(), answer="no solution", stage=self.stage, problem_type=problem_type)
        elif problem_type == "mod4_reject":
            target = rng.choice((3, 7, 11, 99))
            given = f"4^x+2^y={_fmt(target)} with x>=1,y>=2"

            def _build(question: str) -> Problem:
                t = Trace(question, extra_literals=(target,))
                t.given(given)
                t.goal("solutions ∨ none")
                t.route("modular_obstruct")
                t.atom("choose_modulus", "4")
                t.atom("case", "left_side==0 mod 4")
                t.atom("reject", f"right_side mod 4={_fmt(target % 4)}≠0")
                t.check(f"4 ∤ {_fmt(target)} ✗")
                t.answer("no solution")
                return self._problem(question=question, steps=t.build(), answer="no solution", stage=self.stage, problem_type=problem_type)
        else:
            x, y = rng.choice(((2, 1), (3, 2), (4, 1), (5, 2), (6, 1)))
            target = 2**x + 3**y
            max_x = math.floor(math.log(target - 1, 2))
            max_y = math.floor(math.log(target - 1, 3))
            solutions = sorted(_exponential_solutions(2, 3, target, max_x, max_y))
            sol = solutions[0]
            # Clean single-pair answer when the bounded search is genuinely unique;
            # otherwise the full solution list (the target can admit >1 pair, e.g.
            # 2^3+3^2=2^4+3^0=17).
            answer = f"({_fmt(sol[0])}, {_fmt(sol[1])})" if len(solutions) == 1 else str(solutions)
            given = f"2^x+3^y={_fmt(target)} with x,y>=0"

            def _build(question: str) -> Problem:
                t = Trace(question, extra_literals=(target, max_x, max_y))
                t.given(given)
                t.goal("all (x,y)")
                t.route("exponent_bound")
                t.atom("bound", f"0<=x<={_fmt(max_x)}, 0<=y<={_fmt(max_y)}")
                t.atom("case", f"solution_candidates={solutions}")
                t.check(f"candidates {solutions} verified against 2^x+3^y={_fmt(target)} ✓")
                t.answer(answer)
                return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)
        question = _question(
            rng,
            (
                "Analyze the bounded exponential Diophantine equation {given}.",
                "Use parity or finite exponent bounds to resolve {given}.",
                "Determine the integer solutions, or reject them, after auditing {given}.",
                "Check the residue or bound gates for {given}.",
                "Resolve {given} by the first legal finite obstruction.",
                "Find all integer pairs after validating the natural bounds in {given}.",
                "Reject or solve {given} with the explicit modulus/bound gate.",
                "Audit the exponential equation {given} before listing solutions.",
            ),
            given=given,
        )
        return _build(question)


@GeneratorRegistry.register("padic_edge_cases_16_17")
class PadicEdgeCasesGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "16.17"

    @property
    def problem_types(self) -> list[str]:
        return ["p2_lte", "zero_reject", "lte_invalid", "p2_odd_exponent_invalid"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "zero_reject":
            prime = rng.choice((2, 3, 5))
            given = f"prime={_fmt(prime)}, value=0"

            def _build(question: str) -> Problem:
                t = Trace(question, extra_literals=(prime,))
                t.given(given)
                t.goal("finite valuation ∨ none")
                t.route("valuation")
                t.atom("gate", f"prime={_fmt(prime)} valid, input=0")
                t.atom("valuation", f"0 ≡ 0 (mod {_fmt(prime)}^k) ∀k → unbounded")
                t.atom("reject", "finite valuation = undefined")
                t.check(f"no maximal k: {_fmt(prime)}^k ∣ 0")
                t.answer("undefined")
                return self._problem(question=question, steps=t.build(), answer="undefined", stage=self.stage, problem_type=problem_type)
        elif problem_type == "lte_invalid":
            prime = rng.choice((3, 5, 7))
            base = rng.choice([value for value in (2, 4, 8, 10, 11) if (value - 1) % prime != 0])
            exponent = rng.choice((2, 3, 10, 24))
            given = f"prime={_fmt(prime)}, base={_fmt(base)}, exponent={_fmt(exponent)}"

            def _build(question: str) -> Problem:
                t = Trace(question, extra_literals=(prime, base, exponent))
                t.given(given)
                t.goal("LTE branch legality")
                t.route("valuation")
                t.atom("gate", f"{_fmt(base)}−1={_fmt(base - 1)}, {_fmt(prime)} ∤ {_fmt(base - 1)}")
                t.atom("reject", "odd-prime LTE branch ✗ (branch only)")
                t.check(f"{_fmt(prime)} ∤ base−1 → LTE p∣a−1 branch inapplicable")
                t.answer("odd-prime branch invalid")
                return self._problem(question=question, steps=t.build(), answer="odd-prime branch invalid", stage=self.stage, problem_type=problem_type)
        elif problem_type == "p2_odd_exponent_invalid":
            base = rng.choice((3, 5, 7, 9, 25, 99))
            exponent = rng.choice((1, 3, 5, 9, 99))
            given = f"prime=2, base={_fmt(base)}, exponent={_fmt(exponent)}"

            def _build(question: str) -> Problem:
                t = Trace(question, extra_literals=(base, exponent))
                t.given(given)
                t.goal("p=2 LTE branch legality")
                t.route("valuation")
                t.atom("gate", f"base={_fmt(base)} odd, exponent={_fmt(exponent)} odd")
                t.atom("reject", "p=2 even-exponent branch ✗")
                t.check("odd exponent → p=2 difference formula inapplicable")
                t.answer("LTE invalid")
                return self._problem(question=question, steps=t.build(), answer="LTE invalid", stage=self.stage, problem_type=problem_type)
        else:
            base = rng.choice((3, 5, 7, 9, 25, 99))
            exponent = rng.choice((2, 4, 6, 10, 24, 100))
            v1, v2, ve = _valuation(base - 1, 2), _valuation(base + 1, 2), _valuation(exponent, 2)
            answer_value = _lte_power_difference(base, exponent, 2)
            given = f"prime=2, base={_fmt(base)}, exponent={_fmt(exponent)}"
            answer = _fmt(answer_value)

            def _build(question: str) -> Problem:
                t = Trace(question, extra_literals=(base, exponent))
                t.given(given)
                t.goal(f"v_2({_fmt(base)}^{_fmt(exponent)}−1)")
                t.route("valuation")
                t.atom("gate", f"base={_fmt(base)} odd, exponent={_fmt(exponent)} even")
                t.eval(f"v_2({_fmt(base)}−1)={_fmt(v1)}, v_2({_fmt(base)}+1)={_fmt(v2)}, v_2({_fmt(exponent)})={_fmt(ve)}; {_fmt(v1)}+{_fmt(v2)}+{_fmt(ve)}−1={_fmt(answer_value)}")
                t.atom("valuation", f"result={_fmt(answer_value)}")
                t.check(f"v_2 = {_fmt(answer_value)} ✓")
                t.answer(answer)
                return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=float(answer_value))
        if problem_type == "lte_invalid":
            question = _question(
                rng,
                (
                    "Check only the odd-prime LTE branch for {given}.",
                    "Audit whether the $p\\mid a-1$ LTE branch applies to {given}.",
                    "Decide the branch legality, not the finite valuation, for {given}.",
                ),
                given=given,
            )
        else:
            question = _question(
                rng,
                (
                    "Check the p-adic edge case for {given}.",
                    "Audit the valuation preconditions before resolving {given}.",
                    "Decide whether the p-adic branch is legal, then finish {given}.",
                    "Split the p-adic legality cases for {given}.",
                    "Resolve the valuation gate attached to {given}.",
                    "Test whether the LTE branch is valid before computing {given}.",
                    "Handle the zero or p=2 exception in {given}.",
                    "Compute or reject the finite valuation request {given}.",
                ),
                given=given,
            )
        return _build(question)


@GeneratorRegistry.register("nt_recognition_distractors_16_18")
class NtRecognitionDistractorsGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "16.18"

    @property
    def problem_types(self) -> list[str]:
        return ["choose_crt", "choose_valuation", "choose_residue", "choose_inverse"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        # Sampled recognition (replaces the old 4-hardcoded-instance lookup table):
        # each lane draws fresh data, and the leaf recomputes the route-selecting
        # invariant so the model learns data-shape → route, not four memorized rows.
        route_field = "route"
        if problem_type == "choose_crt":
            m1, m2 = rng.choice(((6, 9), (6, 8), (10, 15), (12, 18), (18, 24), (27, 99)))
            gcd = math.gcd(m1, m2)
            a = rng.randrange(m1)
            b = rng.randrange(m2)
            given = f"task=crt_pair; congruences=(({_fmt(a)}, {_fmt(m1)}), ({_fmt(b)}, {_fmt(m2)}))"
            first_move = "non-coprime CRT compatibility"
            route, rej = "crt_merge", "euler"
            reject_reason = f"euler ✗: gcd({_fmt(m1)},{_fmt(m2)})={_fmt(gcd)}≠1"
            leaf = f"nt_theorem_choice choice:crt rejected=euler; gcd={_fmt(gcd)}; residue_gap={_fmt(b - a)}"
            lits = (a, m1, b, m2)
        elif problem_type == "choose_valuation":
            base = rng.choice((3, 5, 7, 9, 11, 25, 99))
            exponent = rng.choice((2, 4, 6, 10, 24, 100))
            given = f"task=valuation; prime=2, base={_fmt(base)}, exponent={_fmt(exponent)}"
            first_move = "p=2 LTE branch"
            route, rej = "p2_lte", "crt"
            reject_reason = "crt ✗: single congruence, no modulus pair"
            leaf = f"nt_theorem_choice choice:p2_lte rejected=crt; prime=2; base={_fmt(base)}; exponent={_fmt(exponent)}"
            lits = (base, exponent)
        elif problem_type == "choose_inverse":
            m = rng.choice((8, 10, 12, 18, 24, 100))
            a = rng.choice([v for v in (2, 4, 6, 8, 10, 24) if math.gcd(v, m) > 1])
            gcd = math.gcd(a, m)
            given = f"task=inverse; solve {_fmt(a)}u==1 mod {_fmt(m)}"
            first_move = "gcd invertibility gate"
            route, rej = "inverse_gcd", "wilson"
            reject_reason = "wilson ✗: modulus not prime"
            leaf = f"nt_theorem_choice choice:inverse_gcd rejected=wilson; gcd={_fmt(gcd)}; rhs=1"
            lits = (a, m)
        else:
            modulus = rng.choice((4, 7, 8, 9, 11, 16))
            residues = _residue_table(2, modulus)
            target = _small_square_nonresidue(modulus)
            given = f"task=residue; target={_fmt(target)}, modulus={_fmt(modulus)}"
            first_move = "square residue table"
            route, rej = "residue_table", "vieta"
            reject_reason = "vieta ✗: no quadratic structure"
            leaf = f"nt_theorem_choice choice:residue_table rejected=vieta; target={_fmt(target)}; modulus={_fmt(modulus)}; residues={_fmt_set(residues)}"
            lits = (target, modulus)
        question = _question(
            rng,
            (
                "Choose the correct first move and reject the distractor for {given}.",
                "Pick the legal number-theory leaf from the competing cues: {given}.",
                "Identify which theorem family fits the givens and which one fails ({given}).",
                "Select the first legal gate for the stated number-theory data {given}.",
                "Reject the theorem whose preconditions do not match the givens {given}.",
                "Match the givens to the valid number-theory check: {given}.",
                "Choose between competing modular, valuation, and descent moves for {given}.",
                "Name the legal first computation after auditing preconditions {given}.",
            ),
            given=given,
        )
        t = Trace(question, extra_literals=lits)
        t.given(given)
        t.goal("first legal move + reject distractor")
        t.route(route)
        t.atom("reject", reject_reason)
        t.check(leaf)
        t.answer(first_move)
        return self._problem(question=question, steps=t.build(), answer=first_move, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("euler_fermat_wilson_23_1")
class EulerFermatWilsonProofGenerator(EulerFermatWilsonGenerator):
    @property
    def stage(self) -> str:
        return "23.1"


@GeneratorRegistry.register("non_coprime_linear_congruences_23_2")
class NonCoprimeLinearCongruencesGenerator(ModularInverseGcdGenerator):
    @property
    def stage(self) -> str:
        return "23.2"

    @property
    def problem_types(self) -> list[str]:
        return ["linear_congruence_many", "linear_congruence_none", "inverse_blocked", "inverse_exists"]

    # Two lanes emit verdict constants (linear_congruence_none → "no solution",
    # inverse_blocked → "no inverse"); unweighted 1/4-each made aggregate verdict
    # base-rate 50% (no solution 28% + no inverse 13%). The two verdicts are
    # distinct strings so single-constant guessability was already mild, but the
    # combined rejection share is a free win on the 10x answer token. Promote the
    # two real-answer lanes (linear_congruence_many → residue set, inverse_exists →
    # a concrete inverse) so aggregate verdict share → 1/4. Sums to 8.
    _LANE_WEIGHTS = {
        "linear_congruence_many": 3,
        "linear_congruence_none": 1,
        "inverse_blocked": 1,
        "inverse_exists": 3,
    }

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is None:
            types = self.problem_types
            problem_type = rng.choices(
                types, weights=[self._LANE_WEIGHTS[t] for t in types], k=1
            )[0]
        if problem_type != "linear_congruence_none":
            return super().generate(problem_type=problem_type, difficulty=difficulty, max_digits=max_digits, min_digits=min_digits, **kwargs)

        modulus = rng.choice((8, 10, 12, 18, 24, 36, 100))
        a = rng.choice([value for value in (2, 4, 6, 8, 10, 12, 24) if math.gcd(value, modulus) > 1])
        gcd = math.gcd(a, modulus)
        # Exclude b=1: the inverse-blocked branch answers "no inverse" for a·x≡1, so keeping 1
        # here made "no solution" collide with "no inverse" on the identical a·x≡1 signature.
        # gcd is even (a and modulus are both even), so all odd rhs values survive the filter.
        b = rng.choice([value for value in (5, 7, 11, 17, 25) if value % gcd != 0])
        question = _question(
            rng,
            (
                "Reject ${a}x\\equiv {b}\\pmod{{{modulus}}}$ using the gcd gate.",
                "Check whether the non-coprime congruence ${a}x={b}$ mod {modulus} has any class.",
                "Audit divisibility before normalizing ${a}x\\equiv {b}$ modulo {modulus}.",
                "Use the coefficient gcd to reject ${a}x\\equiv {b}$ modulo {modulus}.",
                "Decide whether rhs {b} is compatible with gcd({a},{modulus}).",
                "Test the non-coprime linear congruence ${a}x\\equiv {b}\\pmod{{{modulus}}}$ before trying an inverse.",
                "Show that the congruence ${a}x={b}$ has no legal normalization mod {modulus}.",
                "Run the gcd divisibility check for ${a}x\\equiv {b}\\pmod{{{modulus}}}$.",
            ),
            a=_fmt(a),
            b=_fmt(b),
            modulus=_fmt(modulus),
        )
        t = Trace(question, extra_literals=(a, b, modulus))
        t.given(f"solve {_fmt(a)}x=={_fmt(b)} mod {_fmt(modulus)}")
        t.goal("all x ∨ none")
        t.route("gcd_normalize")
        t.atom("gate", f"gcd({_fmt(a)},{_fmt(modulus)})={_fmt(gcd)}, {_fmt(gcd)} ∤ {_fmt(b)}")
        t.atom("reject", f"gcd={_fmt(gcd)} ∤ rhs={_fmt(b)} ✗")
        t.check(f"{_fmt(gcd)} ∣ {_fmt(a)}x always, but {_fmt(gcd)} ∤ {_fmt(b)}")
        t.answer("no solution")
        return self._problem(question=question, steps=t.build(), answer="no solution", stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("crt_compatibility_graph_23_3")
class CrtCompatibilityGraphGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "23.3"

    @property
    def problem_types(self) -> list[str]:
        return ["compatible_graph", "incompatible_graph", "duplicate_node", "shared_gcd_chain"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "incompatible_graph":
            congruences = ((2, 6), (8, 9), (5, 12))
            merged = _crt_system(congruences)
            compatible = False
            answer = "no solution"
        elif problem_type == "duplicate_node":
            base = rng.choice((2, 8, 14, 20))
            congruences = ((base % 6, 6), (base % 6, 6), (base % 9, 9))
            merged = _crt_system(congruences)
            if merged is None:
                raise ValueError("duplicate CRT graph sample must merge")
            compatible = True
            answer = f"{_fmt(merged[0])} mod {_fmt(merged[1])}"
        elif problem_type == "shared_gcd_chain":
            base = rng.choice((14, 26, 38, 50))
            congruences = ((base % 8, 8), (base % 12, 12), (base % 18, 18))
            merged = _crt_system(congruences)
            if merged is None:
                raise ValueError("shared-gcd CRT chain sample must merge")
            compatible = True
            answer = f"{_fmt(merged[0])} mod {_fmt(merged[1])}"
        else:
            base = rng.choice((8, 14, 20, 26))
            congruences = ((base % 6, 6), (base % 9, 9), (base % 10, 10))
            merged = _crt_system(congruences)
            if merged is None:
                raise ValueError("compatible CRT graph sample must merge")
            compatible = True
            answer = f"{_fmt(merged[0])} mod {_fmt(merged[1])}"
        edge_checks = [
            (i, j, (congruences[j][0] - congruences[i][0]) % math.gcd(congruences[i][1], congruences[j][1]) == 0)
            for i in range(len(congruences))
            for j in range(i + 1, len(congruences))
        ]
        given = f"congruences={congruences}; case:{problem_type}"
        question = _question(
            rng,
            (
                "Audit a three-node CRT compatibility graph for {given}.",
                "Check pairwise shared-gcd compatibility for the CRT system {given}.",
                "Decide whether the three congruence nodes merge into one residue class: {given}.",
                "Build the shared-gcd compatibility ledger for the congruence graph {given}.",
                "Reject or merge a CRT graph after checking every edge ({given}).",
                "Use pairwise residue gaps to certify the CRT graph {given}.",
                "Test duplicate and shared-modulus nodes before merging the system {given}.",
                "Resolve the three congruence nodes using the compatibility graph {given}.",
            ),
            given=given,
        )
        lits = [v for pair in congruences for v in pair]
        t = Trace(question, extra_literals=lits)
        t.given(given)
        t.goal("merged class ∨ none")
        t.route("crt_graph")
        t.atom("gate", "every modulus > 1")
        t.atom("case", f"pairwise_compatibility={edge_checks}")
        if compatible:
            t.atom("construct", f"merged = {answer}")
            t.check("every shared-gcd edge agrees → global merge ✓")
        else:
            t.atom("reject", "incompatible edge → gap ∤ gcd ✗")
            t.check("some shared-gcd edge disagrees → no global class")
        t.answer(answer)
        return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)


@GeneratorRegistry.register("multiplicative_functions_proofs_23_4")
class MultiplicativeFunctionsProofGenerator(MultiplicativeFunctionsGenerator):
    @property
    def stage(self) -> str:
        return "23.4"


@GeneratorRegistry.register("quadratic_residue_contradictions_23_5")
class QuadraticResidueContradictionsGenerator(QuadraticResiduesGenerator):
    @property
    def stage(self) -> str:
        return "23.5"


@GeneratorRegistry.register("lte_padic_proofs_23_6")
class LtePadicProofGenerator(PadicEdgeCasesGenerator):
    @property
    def stage(self) -> str:
        return "23.6"


_DESCENT_II_QUESTIONS: dict[str, tuple[str, ...]] = {
    "squarefree_descent": (
        "Positive integers satisfy $x^2={prime}y^2$ with y={minimal} assumed minimal. Show {prime}|x, write x={prime}z, show {prime}|y, and give the smaller y'.",
        "Descend in $x^2={prime}y^2$ from the minimal y={minimal}: {prime} divides x, then y. Report the smaller y'.",
    ),
    "even_descent": (
        "Positive integers satisfy $x^2=2y^2$ with y={minimal} assumed minimal. Use parity (x^2 even forces x even) to give the smaller y'.",
        "Run the parity descent on $x^2=2y^2$ from the minimal y={minimal} and report the smaller y'.",
    ),
    "coprime_descent": (
        "Coprime positive integers satisfy $x^2={prime}y^2$, gcd(x,y)=1, with y={minimal} assumed minimal. Show {prime} divides x and y, and give the smaller y'.",
        "Assume gcd(x,y)=1 and $x^2={prime}y^2$ with minimal y={minimal}. Derive {prime}|x and {prime}|y and report the smaller y'.",
    ),
    "residue_descent": (
        "Positive integers satisfy $x^2={prime}y^2$ with y={minimal} assumed minimal. Work mod {prime} (x^2≡0) and give the smaller y'.",
        "Reduce $x^2={prime}y^2$ modulo {prime} to descend from the minimal y={minimal}; report the smaller y'.",
    ),
}


@GeneratorRegistry.register("infinite_descent_ii_23_7")
class InfiniteDescentIiGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "23.7"

    @property
    def problem_types(self) -> list[str]:
        return ["squarefree_descent", "even_descent", "coprime_descent", "residue_descent"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        # even_descent's parity argument (x even from x^2 even) is specific to
        # multiplier 2; the trace below hardcodes x^2=2y^2, so the sampled
        # prime must match it or the question would state data the trace ignores.
        prime = 2 if problem_type == "even_descent" else rng.choice((2, 3, 5, 7))
        # The substage's stated deliverable is "produce smaller positive objects
        # from assumed minimal solutions". We sample the assumed-minimal size and
        # the descent step (divide both variables by the descent factor) produces
        # a strictly smaller positive object y'=minimal//prime -- the computed
        # answer, replacing the old constant "no positive integer solutions".
        descended = rng.choice((3, 5, 8, 12, 20, 37, 50, 99))
        minimal = prime * descended  # assumed-minimal y; descent divides by prime
        measure = (
            "descent_step",
            f"measure_before={_fmt(minimal)}; measure_after={_fmt(descended)}",
        )
        if problem_type == "even_descent":
            given = f"positive integers x,y satisfy x^2=2y^2, assume minimal y={_fmt(minimal)}"
            body = [
                ("case", "x even from x^2 even"),
                ("descent_step", "x=2z forces y even"),
                measure,
                ("check", f"(z,y/2) smaller, y'=y/2={_fmt(descended)}"),
            ]
        elif problem_type == "coprime_descent":
            given = f"gcd(x,y)=1 and x^2={_fmt(prime)}y^2, assume minimal y={_fmt(minimal)}"
            body = [
                ("descent_step", f"{_fmt(prime)}|x from square divisibility"),
                ("descent_step", f"{_fmt(prime)}|y after substitution"),
                measure,
                ("check", f"(x/{_fmt(prime)},y/{_fmt(prime)}) smaller, y'={_fmt(descended)}, contradicts gcd=1"),
            ]
        elif problem_type == "residue_descent":
            given = f"positive integers x,y satisfy x^2={_fmt(prime)}y^2, assume minimal y={_fmt(minimal)}"
            body = [
                ("choose_modulus", f"{_fmt(prime)}"),
                ("case", "x^2==0 mod prime"),
                measure,
                ("check", f"residue gate → smaller y'=y/{_fmt(prime)}={_fmt(descended)}"),
            ]
        else:
            given = f"positive integers x,y satisfy x^2={_fmt(prime)}y^2, assume minimal y={_fmt(minimal)}"
            body = [
                ("descent_step", f"{_fmt(prime)}|x then x={_fmt(prime)}z"),
                ("descent_step", f"equation forces {_fmt(prime)}|y"),
                measure,
                ("check", f"(x/{_fmt(prime)},y/{_fmt(prime)}) smaller, y'={_fmt(descended)}"),
            ]
        # Each lane has its own questions naming its descent move (and the gcd premise of
        # the coprime lane): a lane-agnostic pool left the trace undecided by the question
        # (2026-11-06, the 23.8 defect; 54 of 225 questions had two targets).
        question = _question(
            rng,
            _DESCENT_II_QUESTIONS[problem_type],
            prime=_fmt(prime),
            minimal=_fmt(minimal),
        )
        t = Trace(question, extra_literals=(prime, minimal, descended))
        t.given(given)
        t.goal("smaller descended y'")
        t.route("descent")
        for op, payload in body:
            t.atom(op, payload)
        t.answer(_fmt(descended))
        return self._problem(question=question, steps=t.build(), answer=_fmt(descended), stage=self.stage, problem_type=problem_type, numeric_answer=float(descended))


# Each lane names its own gate, so the question fixes the trace body (one question, one
# target; Q-DSL W3). The numbers keep the order the 23.8 lean op lane reads
# (diophantine.md §5.5): sum, product, root for the default op, `root of` + the equation
# for the least-root op, and root sum then root after `move from root`.
_VIETA_II_QUESTIONS: dict[str, tuple[str, ...]] = {
    "second_root_descent": (
        "Given one root of $t^2-{total}t+{product}=0$, jump by the Vieta sum to the smaller second root.",
        "Use the root sum {total} to move from root {large} to its smaller partner by the Vieta jump.",
    ),
    "positive_gate": (
        "Two positive roots have sum {total} and product {product}, and one of them is {large}. Jump to the other root by the sum and pass the positivity gate.",
        "Roots with sum {total} and product {product} include {large}. Find the partner root from the sum, then check it is positive.",
    ),
    "integrality_gate": (
        "Roots with sum {total} and product {product} include {large}. Get the other root from the product and pass the integrality gate.",
        "With sum {total}, product {product} and root {large}, divide the product by the root to reach the partner and confirm the sum.",
    ),
    "minimality_contradiction": (
        "Roots with sum {total} and product {product} include {large}, assumed minimal. Jump to the partner by the sum and refute minimality.",
        "Sum {total}, product {product}: suppose the root {large} is minimal. Use the Vieta sum jump to find a smaller root and reject the assumption.",
    ),
}


@GeneratorRegistry.register("vieta_jumping_ii_23_8")
class VietaJumpingIiGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "23.8"

    @property
    def problem_types(self) -> list[str]:
        return ["second_root_descent", "positive_gate", "integrality_gate", "minimality_contradiction"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        small = rng.choice((1, 2, 3, 9, 10, 99))
        large = small + rng.choice((1, 2, 9, 10, 99))
        total = small + large
        product = small * large
        if problem_type == "positive_gate":
            given = f"positive roots: sum={_fmt(total)}, product={_fmt(product)}"
            body = [
                ("jump", f"t'={_fmt(total)}-{_fmt(large)}={_fmt(small)}"),
                ("gate", f"t'={_fmt(small)}>0 ✓"),
                ("check", f"{_fmt(small)}·{_fmt(large)}={_fmt(product)} ✓"),
            ]
        elif problem_type == "integrality_gate":
            given = f"monic quadratic t^2-{_fmt(total)}t+{_fmt(product)}=0"
            body = [
                ("jump", f"t'={_fmt(product)}//{_fmt(large)}={_fmt(small)}"),
                ("gate", f"{_fmt(large)} ∣ {_fmt(product)} ✓"),
                ("check", f"{_fmt(small)}+{_fmt(large)}={_fmt(total)} ✓"),
            ]
        elif problem_type == "minimality_contradiction":
            given = f"minimal root candidate {_fmt(large)} in t^2-{_fmt(total)}t+{_fmt(product)}=0"
            body = [
                ("jump", f"t'={_fmt(total)}-{_fmt(large)}={_fmt(small)}"),
                ("reject", f"minimality ✗: {_fmt(small)}<{_fmt(large)}"),
                ("check", f"{_fmt(small)}·{_fmt(large)}={_fmt(product)} ✓"),
            ]
        else:
            given = f"t^2-{_fmt(total)}t+{_fmt(product)}=0 has root {_fmt(large)}"
            body = [
                ("jump", f"t'={_fmt(total)}-{_fmt(large)}={_fmt(small)}"),
                ("check", f"{_fmt(small)}·{_fmt(large)}={_fmt(product)}, {_fmt(small)}<{_fmt(large)} ✓"),
            ]
        # The lane decides the given line, the jump rule and the gate, so each lane has its own
        # questions that state that procedure; one lane-agnostic pool left the trace shape
        # undecided by the question (Q-DSL W3: 56/252 questions had two targets).
        question = _question(
            rng,
            _VIETA_II_QUESTIONS[problem_type],
            total=_fmt(total),
            product=_fmt(product),
            large=_fmt(large),
        )
        t = Trace(question, extra_literals=(total, product, large, small))
        t.given(given)
        t.goal("smaller Vieta root")
        t.route("vieta")
        for op, payload in body:
            t.atom(op, payload)
        t.answer(_fmt(small))
        return self._problem(question=question, steps=t.build(), answer=_fmt(small), stage=self.stage, problem_type=problem_type, numeric_answer=float(small))


@GeneratorRegistry.register("pell_recurrence_solutions_23_9")
class PellRecurrenceSolutionsGenerator(PellTypeGenerator):
    @property
    def stage(self) -> str:
        return "23.9"


@GeneratorRegistry.register("sum_two_squares_obstructions_23_10")
class SumTwoSquaresObstructionsGenerator(SumTwoSquaresGenerator):
    @property
    def stage(self) -> str:
        return "23.10"

    @property
    def problem_types(self) -> list[str]:
        return ["obstruct", "prime_3_mod4_obstruct", "factor_3mod4_obstruct", "residue_sum_obstruct"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        # Every lane now carries a COMPUTED witness of the obstruction (replacing
        # the old constant "no representation"): the residue lanes report the
        # forbidden residue r=n mod m absent from pairwise square-sum residues
        # (genuine low-entropy {3,6,7}, computed); the factor/prime lanes report
        # the blocking Fermat prime p (== 3 mod 4 to an odd power), computed by
        # factorization. Reimplemented locally so the shared stage-16.15 base and
        # its oracle pins are untouched.
        if problem_type in {"prime_3_mod4_obstruct", "factor_3mod4_obstruct"}:
            if problem_type == "prime_3_mod4_obstruct":
                p = rng.choice((3, 7, 11, 19, 43, 103))
                exponent = 1
                n = p
                given = f"prime p={_fmt(p)} and x^2+y^2=p"
                data = f"prime p={_fmt(p)}"
            else:
                p = rng.choice((3, 7, 11, 19, 43))
                exponent = rng.choice((1, 3, 5))
                cofactor = rng.choice((1, 2, 5, 10))  # no 3 mod 4 prime, so p is the sole blocker
                n = (p ** exponent) * cofactor
                given = f"x^2+y^2=n with n={_fmt(n)}"
                data = f"n={_fmt(n)}"
            lits = (p, exponent, n)
            body = [
                ("gate", f"p={_fmt(p)} ≡ 3 (mod 4), exponent={_fmt(exponent)} odd"),
                ("reject", f"fermat_prime={_fmt(p)} exponent={_fmt(exponent)} in n={_fmt(n)}"),
                ("check", f"{_fmt(p)} ≡ 3 (mod 4), odd power → x²+y²≠n"),
            ]
            answer = _fmt(p)
            numeric = float(p)
        else:  # residue lanes: obstruct (concrete n) and residue_sum_obstruct (congruence)
            modulus = rng.choice((4, 8))
            square_sums = sorted({(a * a + b * b) % modulus for a in range(modulus) for b in range(modulus)})
            forbidden = [r for r in range(modulus) if r not in square_sums]
            r = rng.choice(forbidden)
            k = rng.choice((1, 2, 3, 5, 8, 12, 20))
            n = modulus * k + r
            if problem_type == "obstruct":
                given = f"x^2+y^2=n with n={_fmt(n)}"
                case = f"n mod {_fmt(modulus)}={_fmt(r)}"
                data = f"n={_fmt(n)}"
            else:  # residue_sum_obstruct
                given = f"x^2+y^2=={_fmt(r)} mod {_fmt(modulus)}"
                case = f"target {_fmt(r)} mod {_fmt(modulus)}"
                data = f"x^2+y^2=={_fmt(r)} mod {_fmt(modulus)}"
            lits = (modulus, r, n)
            body = [
                ("choose_modulus", f"{_fmt(modulus)} with square_sum_residues={_fmt_set(square_sums)}"),
                ("case", case),
                ("reject", f"forbidden_residue={_fmt(r)} mod {_fmt(modulus)} absent from square_sum_residues={_fmt_set(square_sums)}"),
                ("check", f"{_fmt(r)} ∉ square_sum_residues mod {_fmt(modulus)}"),
            ]
            answer = _fmt(r)
            numeric = float(r)
        # The witness TYPE (a 3-mod-4 prime factor vs a forbidden residue) and the
        # residue MODULUS are both answer-determining, so each must be named in the
        # question. The old single bank asked generically for "the witness", so the
        # same n={n} rendered under two lanes gave two different answers (prime p vs
        # residue r) — an unguessable coin flip. Split into lane-specific banks.
        if problem_type in {"prime_3_mod4_obstruct", "factor_3mod4_obstruct"}:
            question = _question(
                rng,
                (
                    "Report the blocking 3-mod-4 prime factor that obstructs the two-square representation ({given}).",
                    "Audit the sum-of-two-squares obstruction and name the blocking Fermat prime (≡3 mod 4, odd power) for {given}.",
                    "Use factor parity to name the 3-mod-4 prime that blocks every x,y with {given}.",
                    "Show {given} fails the two-square test and report the blocking 3-mod-4 prime factor.",
                ),
                given=data,
            )
        else:  # residue lanes: disclose the modulus the forbidden residue is taken over
            question = _question(
                rng,
                (
                    "Report the forbidden residue modulo {modulus} that obstructs the two-square representation ({given}).",
                    "Audit the sum-of-two-squares obstruction and give the forbidden residue mod {modulus} for {given}.",
                    "Use modular square sums to name the residue mod {modulus} absent from x²+y² ({given}).",
                    "Show {given} hits a forbidden residue mod {modulus} and report that residue.",
                ),
                given=data,
                modulus=_fmt(modulus),
            )
        t = Trace(question, extra_literals=lits)
        t.given(given)
        t.goal("obstruction witness")
        t.route("two_squares_obstruct")
        for op, payload in body:
            t.atom(op, payload)
        t.answer(answer)
        return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type, numeric_answer=numeric)


@GeneratorRegistry.register("exponential_diophantine_assembly_23_11")
class ExponentialDiophantineAssemblyGenerator(ExponentialDiophantineGenerator):
    @property
    def stage(self) -> str:
        return "23.11"


# 23.12 `crt_then_euler` (D-73): coprime moduli pairs of the drawn CRT system, both at least 3 so the merge is
# not a copy of one congruence; the product (the power's modulus) stays at most 72. The products 12, 20, 24, 30
# and 40 are left out: their unit groups have exponent 2 or 4, so most powers there are 1 (answer `1` on 94 of
# 400 draws with them, 76 of 400 without; measured 2026-10-06).
_CRT_EULER_MODULI = ((3, 5), (3, 7), (3, 11), (4, 7), (4, 9), (5, 7), (5, 9), (5, 11), (7, 8), (7, 9), (7, 10),
                     (8, 9))
_CRT_EULER_MAX_EXPONENT = 300
# The two techniques each 23.12 lane assembles (D-73: the old shared surface "Assemble valuation, residue,
# descent, or CRT leaves" named four techniques and every lane uses two).
_ASSEMBLY_TECHNIQUES = {
    "crt_then_euler": "CRT and Euler",
    "residue_then_descent": "residue and descent",
    "lte_then_residue": "LTE and residue",
    "pell_then_modular": "Pell and parity",
}


@GeneratorRegistry.register("nt_multi_lemma_assembly_23_12")
class NtMultiLemmaAssemblyGenerator(_NtExpansionBase):
    @property
    def stage(self) -> str:
        return "23.12"

    @property
    def problem_types(self) -> list[str]:
        return ["crt_then_euler", "residue_then_descent", "lte_then_residue", "pell_then_modular"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "residue_then_descent":
            prime = rng.choice((3, 7))
            given = f"positive integers x,y satisfy x^2={_fmt(prime)}y^2"
            lits = (prime,)
            body = [
                ("lemma", f"L1 prime_divides_square -> {_fmt(prime)}|x"),
                ("verified_by", "L1 <- nt_prime_square_descent"),
                ("lemma", f"L2 substituting x={_fmt(prime)}z forces {_fmt(prime)}|y"),
                ("depends_on", "L2 <- {L1}"),
                ("verified_by", "L2 <- nt_prime_square_descent"),
                ("assemble", "target <- {L1,L2}"),
                ("check", f"infinite_descent scale_factor={_fmt(prime)}; deps={{L1,L2}}"),
            ]
            answer = "no positive-integer solutions"
        elif problem_type == "lte_then_residue":
            base = rng.choice((3, 5, 9, 25))
            exponent = rng.choice((2, 4, 10, 24))
            value = _lte_power_difference(base, exponent, 2)
            given = f"prime=2, base={_fmt(base)}, exponent={_fmt(exponent)}, target residue mod 4"
            lits = (base, exponent, value)
            body = [
                ("claim", "P0: p=2 LTE, mod-4 target"),
                ("lemma", f"L_lte v_2(base^exponent-1)={_fmt(value)}"),
                ("depends_on", "L_lte <- {P0}"),
                ("lemma", "L_res residue mod 4 from v_2 bound"),
                ("depends_on", "L_res <- {P0,L_lte}"),
                ("assemble", "target <- {L_lte,L_res}"),
                ("check", "deps={L_lte,L_res}; residue leaf follows v_2 bound"),
            ]
            answer = _fmt(value)
        elif problem_type == "pell_then_modular":
            d = rng.choice((2, 3, 5, 6))
            x, y = _first_pell_solution(d)
            given = f"x^2-{_fmt(d)}y^2=1, y-parity target"
            lits = (d, x, y)
            body = [
                ("claim", "P0: D nonsquare, parity target"),
                ("lemma", f"L_pell first witness ({_fmt(x)},{_fmt(y)}) solves x²-Dy²=1"),
                ("depends_on", "L_pell <- {P0}"),
                ("lemma", f"L_parity y mod 2={_fmt(y % 2)}"),
                ("depends_on", "L_parity <- {P0,L_pell}"),
                ("assemble", "target <- {L_pell,L_parity}"),
                ("check", "deps={L_pell,L_parity}; witness ∧ parity agree"),
            ]
            answer = f"({_fmt(x)}, {_fmt(y)})"
        else:
            # D-73 (maintainer go-ahead 2026-10-06): the CRT residue is the base of the power, so the CRT leaf
            # feeds the Euler leaf. The pair is drawn (the old fixed pair x==2 mod 5, x==3 mod 7 sat beside
            # a power of an unrelated base and was never used), and x is the least natural in the class.
            while True:
                m1, m2 = rng.choice(_CRT_EULER_MODULI)
                a1, a2 = rng.randrange(m1), rng.randrange(m2)
                residue, modulus = _crt_system(((a1, m1), (a2, m2))) or (None, None)
                if residue is None or modulus is None:
                    raise ValueError("CRT assembly sample must merge (the moduli are coprime)")
                if residue > 1 and math.gcd(residue, modulus) == 1:
                    break
            phi = _euler_phi(modulus)
            exponent = rng.randint(phi + 1, _CRT_EULER_MAX_EXPONENT)
            while exponent % phi == 0:
                exponent = rng.randint(phi + 1, _CRT_EULER_MAX_EXPONENT)
            reduced = exponent % phi
            value = pow(residue, exponent, modulus)
            given = (f"the least x with x=={_fmt(a1)} mod {_fmt(m1)}, x=={_fmt(a2)} mod {_fmt(m2)}, "
                     f"compute x^{_fmt(exponent)} mod {_fmt(modulus)}")
            lits = (residue, phi, reduced, value)
            body = [
                ("claim", "P0: CRT + coprime-power target"),
                ("lemma", f"L_crt CRT gives x=={_fmt(residue)} mod {_fmt(modulus)}"),
                ("verified_by", "L_crt <- nt_crt_pair"),
                ("lemma", f"L_euler gcd({_fmt(residue)}, {_fmt(modulus)})=1 and phi={_fmt(phi)}, "
                          f"exponent mod phi={_fmt(exponent)} mod {_fmt(phi)}={_fmt(reduced)}"),
                ("verified_by", "L_euler <- nt_euler_power"),
                ("assemble", "target <- {L_crt,L_euler}"),
                ("check", f"{_fmt(residue)}^{_fmt(reduced)} mod {_fmt(modulus)}={_fmt(value)}; deps={{L_crt,L_euler}}"),
            ]
            answer = _fmt(value)
        question = _question(
            rng,
            (
                "Assemble a two-lemma number-theory proof for {given}.",
                "Link the certified number-theory leaves into the target claim ({given}).",
                "Finish the number-theory proof after checking the lemma dependencies ({given}).",
                "Join the {lane} number-theory leaves after checking dependencies: {given}.",
                "Build the theorem-family proof ledger for lane {lane}, data {given}.",
                "Assemble the {techniques} leaves for {given}.",
                "Close the multi-lemma number-theory trace after dependency checks ({given}).",
                "Verify the {lane} proof graph before the final assembly step ({given}).",
            ),
            lane=problem_type.replace("_", " "),
            techniques=_ASSEMBLY_TECHNIQUES[problem_type],
            given=given,
        )
        t = Trace(question, extra_literals=lits, max_lines=12)
        t.given(given)
        t.goal("assemble target proof")
        t.route("proof_assembly")
        for op, payload in body:
            t.atom(op, payload)
        t.answer(answer)
        return self._problem(question=question, steps=t.build(), answer=answer, stage=self.stage, problem_type=problem_type)
