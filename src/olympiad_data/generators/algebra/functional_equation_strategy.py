"""Stage 14 functional equation strategy generators.

Rewritten 2026-07-19 (Teens trace-grammar wave, band A). Every trace is built
through :class:`olympiad_data.generators.trace_dsl.Trace`; the old prose
skeleton (``signals:``/``legal_transform:``/``claim:``/``prove_leaf:``/
``derive_property:``/``use_property:``/``domain:``/``codomain:``) is gone.

Fixes over the working-tree baseline (which is honored — ``_weighted_lane`` and
``_MULT_PAIRS`` are kept):
- 14.5 ``zero_solution_degeneracy`` **ungrounded-n bug FIXED**: the query point n
  is now stated in the question (was `n>0` with a hidden sampled n).
- 14.3/14.6 hardcoded tables → SAMPLED permutations.
- 14.6 iterate: the cycle length and k mod L reduction are SHOWN (big k is now a
  feature, not a hidden Python loop).
- 14.7 continuity boundary moved off 0 so c is COMPUTED, not a question literal.
- magnitudes capped (anchors/intercepts ≤|24|, slopes ≤|12|, telescoping n ≤12).
"""

from __future__ import annotations

import random
from fractions import Fraction
from typing import Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace, _Line
from olympiad_data.generators.trace_notation import MINUS as _MINUS

__all__ = [
    "PlugIdentityValuesGenerator",
    "CompareSubstitutionsGenerator",
    "InjectiveSurjectiveGenerator",
    "ParityAdditivityGenerator",
    "ConstrainedCauchyGenerator",
    "FiniteDomainTableGenerator",
    "BranchConstraintsGenerator",
    "ProveUniquenessGenerator",
]


def _weighted_lane(rng, weighted: tuple[tuple[str, int], ...]) -> str:
    """Pick a problem_type with integer weights (one rng.choice draw).

    Keeps each stage's one degenerate/edge lane (f(0)=0, f(0)=1, f(n)=0,
    "undefined") as genuine exposure without letting its constant answer
    dominate the 10x-weighted answer token (label collapse / low SNR).
    """
    pool = [name for name, weight in weighted for _ in range(weight)]
    return rng.choice(pool)


# Multiplicative Cauchy f(n)=f(1)^n: cap answers to <=4 digits so the stage
# teaches the exponent rule with clean edge numbers (2,4,9,16,25,81,243,...).
_MULT_ANSWER_CAP = 9_999
# n=0 dropped: f(1)^0=1 collided with the nonzero_f0_forced edge lane's constant
# "1", pushing the aggregate answer "1" over 15%. n>=1 keeps the exponent rule.
_MULT_PAIRS = tuple(
    (base, n)
    for base in (2, 3, 5, 9, 10)
    for n in (1, 2, 3, 4, 5, 9, 10)
    if base**n <= _MULT_ANSWER_CAP
)


# -- formatting helpers -----------------------------------------------------

def _u(value: int) -> str:
    return f"{_MINUS}{abs(value):,}" if value < 0 else f"{value:,}"


def _pt(value: int) -> str:
    if value == 0:
        return ""
    return f"+{value:,}" if value > 0 else f"{_MINUS}{abs(value):,}"


def _uf(value: Fraction | int) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return _u(value.numerator)
    sign = _MINUS if value < 0 else ""
    return f"{sign}{abs(value.numerator):,}/{value.denominator:,}"


def _ai(value: int) -> str:
    return f"-{abs(value):,}" if value < 0 else f"{value:,}"


def _af(value: Fraction | int) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return _ai(value.numerator)
    sign = "-" if value < 0 else ""
    return f"{sign}{abs(value.numerator):,}/{value.denominator:,}"


def _qxplus(k: int) -> str:
    """Question rhs ``x+k`` / ``x-|k|`` / ``x`` (ASCII, for LaTeX questions)."""
    if k == 0:
        return "x"
    return f"x+{k:,}" if k > 0 else f"x-{abs(k):,}"


def _txplus(k: int) -> str:
    """Trace rhs with UTF-8 minus."""
    if k == 0:
        return "x"
    return f"x+{k:,}" if k > 0 else f"x{_MINUS}{abs(k):,}"


def _tlinear(coeff: int, const: int) -> str:
    """Trace linear rule ``ax+b`` (UTF-8)."""
    if coeff == 0:
        return _u(const)
    if coeff == 1:
        head = "x"
    elif coeff == -1:
        head = f"{_MINUS}x"
    else:
        head = f"{_u(coeff)}x"
    return f"{head}{_pt(const)}"


def _qlinear(coeff: int, const: int) -> str:
    """Question linear rule (ASCII)."""
    if coeff == 0:
        return _ai(const)
    if coeff == 1:
        head = "x"
    elif coeff == -1:
        head = "-x"
    else:
        head = f"{_ai(coeff)}x"
    tail = "" if const == 0 else (f"+{const:,}" if const > 0 else f"-{abs(const):,}")
    return f"{head}{tail}"


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


class _Stage14Base(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    def generate_reasoning(self, problem_data):
        return ()

    _TACTIC_OPS = frozenset({"use", "route", "recognize", "strategy", "legal_transform"})
    # A lane name that spells its own verdict (`domain_gap_reject`) is a token
    # that is not the answer but decides it (D-16). The route line names the
    # technique; the verdict is derived below it. 2026-09-04.
    _ROUTE_LABELS = {
        "domain_gap_reject": "domain_gap",
        "zero_solution_degeneracy": "zero_solution",
        "affine_degeneracy_branch": "affine_degeneracy",
    }

    def _emit(self, *, question: str, trace: Trace, answer: str, problem_type: str, numeric: float | None) -> Problem:
        # The runtime validator requires a declared tactic. Plug-and-evaluate FE
        # lanes (substitution/telescope/branch-select) name their tactic with a
        # route: line; inject one iff the trace has no use:/route: already.
        if not any(line.op in self._TACTIC_OPS for line in trace._lines):
            trace._lines.insert(
                min(2, len(trace._lines)),
                _Line(op="route", payload=self._ROUTE_LABELS.get(problem_type, problem_type)),
            )
        return Problem(
            question_template=question,
            steps=trace.build(),
            answer=answer,
            stage=self.stage,
            domain=Domain.ALGEBRA,
            problem_type=problem_type,
            difficulty=1.0,
            numeric_answer=numeric,
            symbolic_answer=answer,
        )


# ==========================================================================
# 14.1 plug identity values
# ==========================================================================

@GeneratorRegistry.register("plug_identity_values_14_1")
class PlugIdentityValuesGenerator(_Stage14Base):
    @property
    def stage(self) -> str:
        return "14.1"

    @property
    def problem_types(self) -> list[str]:
        return ["zero_reveals_constant", "integer_codomain_check", "positive_domain_legality"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "positive_domain_legality":
            k = rng.randint(1, 24)
            answer = Fraction(k + 1, 2)
            q = _question(rng, (
                "For $f:(0,\\infty)\\to R$, $f(x)+f(1)={rhs}$ for all $x>0$. Find $f(1)$.",
                "On the positive reals, $f(x)+f(1)={rhs}$. Determine $f(1)$.",
                "Given $f:(0,\\infty)\\to R$ and $f(x)+f(1)={rhs}$, find the value forced at 1.",
                "Use the legal identity input in $f(x)+f(1)={rhs}$ ($x>0$) to compute $f(1)$.",
            ), rhs=_qxplus(k))
            t = Trace(q)
            t.given(f"f:(0,∞)→R, f(x)+f(1)={_txplus(k)} ∀x>0")
            t.goal("f(1)")
            t.sub(f"x=1 → f(1)+f(1) = 1+{k:,}")
            t.rw(f"2f(1) = {k + 1:,} → f(1) = {k + 1:,}/2 = {_uf(answer)}")
            t.check(f"f(2) = 2+{k:,}−{_uf(answer)} = {_uf(Fraction(k + 2) - answer)}; {_uf(Fraction(k + 2) - answer)}+{_uf(answer)} = {k + 2:,} = 2+{k:,} ✓")
            t.answer(_uf(answer))
            return self._emit(question=q, trace=t, answer=_af(answer), problem_type=problem_type, numeric=float(answer))

        if problem_type == "integer_codomain_check":
            # bias toward even k so the numeric answer distribution dominates; the
            # odd-k "no integer solution" reject stays a ~20% stratum.
            k = 2 * rng.randint(-12, 12) if rng.random() < 0.8 else 2 * rng.randint(-12, 11) + 1
            q = _question(rng, (
                "For $f:Z\\to Z$, $f(x)+f(0)={rhs}$ for all integers $x$. Determine $f(0)$ or prove none exists.",
                "Given $f:Z\\to Z$ and $f(x)+f(0)={rhs}$, find $f(0)$ if it exists.",
                "Use the integer codomain in $f(x)+f(0)={rhs}$ to decide whether $f(0)$ exists.",
            ), rhs=_qxplus(k))
            t = Trace(q)
            t.given(f"f:Z→Z, f(x)+f(0)={_txplus(k)} ∀x∈Z")
            t.goal("f(0) ∨ none")
            t.sub(f"x=0 → 2f(0) = {_u(k)}")
            if k % 2 == 0:
                answer = Fraction(k, 2)
                t.rw(f"f(0) = {_u(k)}/2 = {_uf(answer)}")
                t.check(f"2·{_uf(answer)} = {_u(k)} ✓ ∈ Z")
                t.answer(_uf(answer))
                return self._emit(question=q, trace=t, answer=_af(answer), problem_type=problem_type, numeric=float(answer))
            t.rw(f"f(0) = {_u(k)}/2")
            t.gate(f"{_u(k)}/2 ∈ Z? {_u(k)} = 2·{(k - (k % 2 and (1 if k > 0 else -1))) // 2}{'+1' if k > 0 else '−1'} ✗")
            t.qed(f"2∤{_u(k)} → no integer solution")
            t.answer("no integer solution")
            return self._emit(question=q, trace=t, answer="no integer solution", problem_type=problem_type, numeric=None)

        k = rng.randint(-24, 24)
        answer = Fraction(k, 2)
        q = _question(rng, (
            "For all real $x$, $f(x)+f(0)={rhs}$. Find $f(0)$.",
            "Given $f(x)+f(0)={rhs}$ for every real $x$, compute $f(0)$.",
            "Use the identity input in $f(x)+f(0)={rhs}$ to determine $f(0)$.",
            "Evaluate $f(x)+f(0)={rhs}$ at the legal zero input to find $f(0)$.",
            "Determine the value forced at 0 by $f(x)+f(0)={rhs}$.",
        ), rhs=_qxplus(k))
        t = Trace(q)
        t.given(f"f(x)+f(0)={_txplus(k)} ∀x∈R")
        t.goal("f(0)")
        t.sub(f"x=0 → f(0)+f(0) = 0+{_u(k)}")
        t.rw(f"2f(0) = {_u(k)} → f(0) = {_u(k)}/2 = {_uf(answer)}")
        t.check(f"f(2) = 2+{_u(k)}−{_uf(answer)} = {_uf(Fraction(k + 2) - answer)}; {_uf(Fraction(k + 2) - answer)}+{_uf(answer)} = {k + 2:,} = 2+{_u(k)} ✓")
        t.answer(_uf(answer))
        return self._emit(question=q, trace=t, answer=_af(answer), problem_type="zero_reveals_constant", numeric=float(answer))


# ==========================================================================
# 14.2 compare substitutions
# ==========================================================================

@GeneratorRegistry.register("compare_substitutions_14_2")
class CompareSubstitutionsGenerator(_Stage14Base):
    @property
    def stage(self) -> str:
        return "14.2"

    @property
    def problem_types(self) -> list[str]:
        return ["shift_difference_telescopes", "two_anchor_linear_value", "backward_shift_legality"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "two_anchor_linear_value":
            a = rng.randint(-6, 6)
            gap = rng.choice((1, 2, 3, 4, 5))
            b = a + gap
            target = b + rng.choice((1, 2, 3, 4))
            fa = rng.randint(-20, 20)
            slope = rng.choice([v for v in range(-9, 10) if v != 0])
            fb = fa + slope * gap
            answer = fa + slope * (target - a)
            q = _question(rng, (
                "For affine-step $f$ on integers, $f({a})={fa}$ and $f({b})={fb}$. Find $f({target})$.",
                "Compare the anchors $f({a})={fa}$, $f({b})={fb}$ of a constant-step integer function and compute $f({target})$.",
                "A function on integers has constant first difference, $f({a})={fa}$ and $f({b})={fb}$. Find $f({target})$.",
                "Use the two anchors $f({a})={fa}$, $f({b})={fb}$ to evaluate $f({target})$.",
            ), a=_ai(a), b=_ai(b), fa=_ai(fa), fb=_ai(fb), target=_ai(target))
            t = Trace(q)
            t.given(f"f affine on Z, f({_u(a)})={_u(fa)}, f({_u(b)})={_u(fb)}")
            t.goal(f"f({_u(target)})")
            t.eval(f"step = ({_u(fb)}−{_u(fa)})/({_u(b)}−{_u(a)}) = {_u(fb - fa)}/{_u(gap)} = {_u(slope)}")
            t.rw(f"f({_u(target)}) = f({_u(b)})+{_u(slope)}·({_u(target)}−{_u(b)})")
            t.eval(f"{_u(fb)}+{_u(slope)}·{_u(target - b)} = {_u(fb)}+{_u(slope * (target - b))} = {_u(answer)}")
            t.check(f"f({_u(a)})+{_u(slope)}·({_u(target)}−{_u(a)}) = {_u(fa)}+{_u(slope * (target - a))} = {_u(answer)} ✓")
            t.answer(_u(answer))
            return self._emit(question=q, trace=t, answer=_ai(answer), problem_type=problem_type, numeric=float(answer))

        if problem_type == "backward_shift_legality":
            n = rng.choice((1, 2, 3, 4, 5, 6))
            start = rng.randint(-20, 20)
            delta = rng.choice([v for v in range(-9, 10) if v != 0])
            answer = start - n * delta
            q = _question(rng, (
                "If $f(0)={start}$ and $f(x)-f(x-1)={delta}$ for integers $x\\ge 1$, find $f(-{n})$.",
                "With $f(0)={start}$ and $f(x)-f(x-1)={delta}$, use the inverse recurrence to evaluate $f(-{n})$.",
                "Audit the backward substitutions from $f(0)={start}$ with step {delta} to compute $f(-{n})$.",
                "For integer $x$ with $f(0)={start}$ and $f(x)-f(x-1)={delta}$, find $f(-{n})$.",
            ), start=_ai(start), delta=_ai(delta), n=n)
            t = Trace(q)
            t.given(f"f(x)−f(x−1)={_u(delta)}, f(0)={_u(start)}")
            t.goal(f"f(−{n})")
            t.use("inverse_recurrence", f"f(x−1) = f(x)−{_u(delta)} legal on Z")
            t.rw(f"f(−{n}) = f(0)−{n}·{_u(delta)}")
            t.eval(f"{_u(start)}−{n}·{_u(delta)} = {_u(start)}−{_u(n * delta)} = {_u(answer)}")
            t.check(f"f(−1) = {_u(start)}−{_u(delta)} = {_u(start - delta)}; {_u(start - delta)}−{_u((n - 1) * delta)} = {_u(answer)} ✓")
            t.answer(_u(answer))
            return self._emit(question=q, trace=t, answer=_ai(answer), problem_type=problem_type, numeric=float(answer))

        start = rng.randint(-20, 20)
        delta = rng.choice([v for v in range(-9, 10) if v != 0])
        n = rng.choice((2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12))
        answer = start + n * delta
        q = _question(rng, (
            "If $f(0)={start}$ and $f(x+1)-f(x)={delta}$ for integers $x\\ge 0$, find $f({n})$.",
            "Use telescoping from $f(0)={start}$ with $f(x+1)-f(x)={delta}$ to find $f({n})$.",
            "With $f(0)={start}$ and $f(x+1)-f(x)={delta}$, add the consecutive equations from 0 to {n} for $f({n})$.",
            "Determine $f({n})$ from $f(0)={start}$ and $f(x+1)-f(x)={delta}$.",
            "Track the adjacent-difference ledger from $f(0)={start}$, $f(x+1)-f(x)={delta}$ to evaluate $f({n})$.",
        ), start=_ai(start), delta=_ai(delta), n=n)
        t = Trace(q)
        t.given(f"f(0)={_u(start)}, f(x+1)−f(x)={_u(delta)}")
        t.goal(f"f({n})")
        t.rw(f"f({n})−f(0) = Σ₀{'⁰¹²³⁴⁵⁶⁷⁸⁹'[(n - 1) % 10] if n <= 10 else str(n - 1)}(f(x+1)−f(x)) = {n}·{_u(delta)}")
        t.eval(f"{n}·{_u(delta)} = {_u(n * delta)}")
        t.rw(f"f({n}) = {_u(start)}+{_u(n * delta)} = {_u(answer)}")
        t.check(f"f(1) = {_u(start)}+{_u(delta)} = {_u(start + delta)}; {_u(start + delta)}+{_u((n - 1) * delta)} = {_u(answer)} ✓")
        t.answer(_u(answer))
        return self._emit(question=q, trace=t, answer=_ai(answer), problem_type="shift_difference_telescopes", numeric=float(answer))


# ==========================================================================
# 14.3 injective / surjective
# ==========================================================================

_PERMS3 = ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0))


@GeneratorRegistry.register("injective_surjective_14_3")
class InjectiveSurjectiveGenerator(_Stage14Base):
    @property
    def stage(self) -> str:
        return "14.3"

    @property
    def problem_types(self) -> list[str]:
        return ["injective_collapse", "surjective_missing_preimage", "bijective_inverse_lookup"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "bijective_inverse_lookup":
            perm = rng.choice(_PERMS3)
            table = {i: perm[i] for i in range(3)}
            target = rng.choice((0, 1, 2))
            pre = perm.index(target)
            facts = ", ".join(f"f({i})={table[i]}" for i in range(3))
            q = _question(rng, (
                "A bijection $f:\\{{0,1,2\\}}\\to\\{{0,1,2\\}}$ has {facts}. Find the preimage of {target}.",
                "Use the finite bijection {facts} to solve $f(x)={target}$.",
                "For the one-to-one, onto table {facts}, determine $f^{{-1}}({target})$.",
                "Find the unique input mapped to {target} by the bijection {facts}.",
            ), facts=facts, target=target)
            t = Trace(q)
            t.given(f"f:{{0,1,2}}→{{0,1,2}} bijective, {facts}")
            t.goal(f"f(x)={target}")
            t.use("inj(f)", "f(a)=f(b) → a=b")
            t.rw(f"f({pre})={target} → x={pre}")
            t.check(f"f({pre}) = {target} ✓")
            t.answer(str(pre))
            return self._emit(question=q, trace=t, answer=str(pre), problem_type=problem_type, numeric=float(pre))

        if problem_type == "surjective_missing_preimage":
            perm = rng.choice(_PERMS3)
            table = {i: perm[i] for i in range(3)}
            missing_input = rng.choice((0, 1, 2))
            missing_output = table[missing_input]
            known = [(i, table[i]) for i in range(3) if i != missing_input]
            facts = ", ".join(f"f({i})={v}" for i, v in known)
            used = "{" + ",".join(str(v) for _, v in known) + "}"
            q = _question(rng, (
                "A surjective $f:\\{{0,1,2\\}}\\to\\{{0,1,2\\}}$ has {facts}. Find $f({mi})$.",
                "Given surjective $f$ on $\\{{0,1,2\\}}$ with {facts}, determine $f({mi})$.",
                "Use onto-ness for $f:\\{{0,1,2\\}}\\to\\{{0,1,2\\}}$ with {facts} to find $f({mi})$.",
                "Complete the finite onto table {facts} by filling in $f({mi})$.",
            ), facts=facts, mi=missing_input)
            t = Trace(q)
            t.given(f"f:{{0,1,2}}→{{0,1,2}} onto, {facts}")
            t.goal(f"f({missing_input})")
            t.fact("F1", f"used={used}, missing={{{missing_output}}}")
            t.gate("onto → every value hit", cites=["F1"])
            t.rw(f"f({missing_input}) = {missing_output}")
            t.check(f"ran = {{{known[0][1]},{known[1][1]},{missing_output}}} = {{0,1,2}} ✓")
            t.answer(str(missing_output))
            return self._emit(question=q, trace=t, answer=str(missing_output), problem_type=problem_type, numeric=float(missing_output))

        a = rng.randint(-9, 9)
        b = rng.randint(-9, 9)
        m = rng.choice([v for v in range(-9, 10) if v != a])
        value = Fraction(b - a, m - a)
        left = _qlinear(a, b)
        right = _qlinear(m, a)
        tleft = _tlinear(a, b)
        tright = _tlinear(m, a)
        q = _question(rng, (
            "An injective function satisfies $f({left})=f({right})$. Solve for $x$.",
            "Use injectivity to solve $f({left})=f({right})$.",
            "If $f$ is one-to-one and $f({left})=f({right})$, find $x$.",
            "Given the one-to-one condition, solve the input equality in $f({left})=f({right})$.",
        ), left=left, right=right)
        t = Trace(q)
        t.given(f"f injective, f({tleft})=f({tright})")
        t.goal("x")
        t.use("inj(f)", "f(a)=f(b) → a=b")
        t.rw(f"{tleft} = {tright}")
        t.rw(f"{_tlinear(a - m, b - a)} = 0 → x = {_uf(value)}")
        t.check(f"{tleft.replace('x', f'({_uf(value)})') if a else _uf(b)} = {tright.replace('x', f'({_uf(value)})') if m else _uf(a)} ✓")
        t.answer(_uf(value))
        return self._emit(question=q, trace=t, answer=_af(value), problem_type="injective_collapse", numeric=float(value))


# ==========================================================================
# 14.4 parity / additivity
# ==========================================================================

@GeneratorRegistry.register("parity_additivity_14_4")
class ParityAdditivityGenerator(_Stage14Base):
    @property
    def stage(self) -> str:
        return "14.4"

    @property
    def problem_types(self) -> list[str]:
        return ["additive_integer_value", "odd_function_negation", "zero_from_additivity"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or _weighted_lane(rng, (
            ("additive_integer_value", 6),
            ("odd_function_negation", 6),
            ("zero_from_additivity", 2),
        ))

        if problem_type == "zero_from_additivity":
            c = rng.choice([v for v in range(-12, 13) if v != 0])
            q = _question(rng, (
                "If $f$ is additive on integers and $f({c})={c}$, find $f(0)$.",
                "For integer-additive $f$ with $f({c})={c}$, compute the forced value at 0.",
                "Evaluate the additive law at $0+0$ to find $f(0)$ (given $f({c})={c}$).",
            ), c=_ai(c))
            t = Trace(q)
            t.given(f"f(a+b)=f(a)+f(b), f({_u(c)})={_u(c)}")
            t.goal("f(0)")
            t.sub("a=0, b=0 → f(0) = f(0)+f(0)")
            t.rw("f(0) = 0")
            t.check("0+0 = 0 ✓")
            t.answer("0")
            return self._emit(question=q, trace=t, answer="0", problem_type=problem_type, numeric=0.0)

        if problem_type == "odd_function_negation":
            v = rng.randint(1, 24)
            g = rng.choice([x for x in range(-24, 25) if x != 0])
            answer = -g
            q = _question(rng, (
                "An odd function has $f({v})={g}$. Find $f(-{v})$.",
                "Use parity to evaluate $f(-{v})$ from $f({v})={g}$.",
                "Given odd $f$ and $f({v})={g}$, compute the reflected value $f(-{v})$.",
                "Apply the oddness law to $f({v})={g}$ to determine $f(-{v})$.",
            ), v=v, g=_ai(g))
            t = Trace(q)
            t.given(f"f odd, f({v})={_u(g)}")
            t.goal(f"f(−{v})")
            t.use("odd(f)", "f(−x)=−f(x)")
            t.rw(f"f(−{v}) = −f({v}) = −({_u(g)}) = {_u(answer)}")
            t.check(f"f(−{v})+f({v}) = {_u(answer)}+{_u(g)} = 0 ✓")
            t.answer(_u(answer))
            return self._emit(question=q, trace=t, answer=_ai(answer), problem_type=problem_type, numeric=float(answer))

        c = rng.choice([v for v in range(-12, 13) if v != 0])
        n = rng.choice((2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12))
        answer = c * n
        q = _question(rng, (
            "If $f$ is additive on integers and $f(1)={c}$, find $f({n})$.",
            "Use additivity to evaluate $f({n})$ from $f(1)={c}$.",
            "For integer-additive $f$, compute $f({n})$ given $f(1)={c}$.",
            "Expand {n} as repeated 1s to evaluate the additive function, given $f(1)={c}$.",
        ), c=_ai(c), n=n)
        t = Trace(q)
        t.given(f"f(a+b)=f(a)+f(b), f(1)={_u(c)}")
        t.goal(f"f({n})")
        t.rw(f"f({n}) = f({'+'.join(['1'] * n)}) = {n}·f(1)")
        t.eval(f"{n}·{_u(c)} = {_u(answer)}")
        t.check(f"f(2) = 2·{_u(c)} = {_u(2 * c)}; f(2)+f({n - 2 if n > 2 else 1}) = {_u(2 * c)}+{_u((n - 2 if n > 2 else 1) * c)} = {_u(answer if n > 2 else 3 * c)} ✓" if n > 2 else f"f(2) = 2·{_u(c)} = {_u(answer)} ✓")
        t.answer(_u(answer))
        return self._emit(question=q, trace=t, answer=_ai(answer), problem_type="additive_integer_value", numeric=float(answer))


# ==========================================================================
# 14.5 constrained Cauchy  (multiplicative)
# ==========================================================================

@GeneratorRegistry.register("constrained_cauchy_14_5")
class ConstrainedCauchyGenerator(_Stage14Base):
    @property
    def stage(self) -> str:
        return "14.5"

    @property
    def problem_types(self) -> list[str]:
        return ["multiplicative_from_addition", "nonzero_f0_forced", "zero_solution_degeneracy"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or _weighted_lane(rng, (
            ("multiplicative_from_addition", 5),
            ("nonzero_f0_forced", 1),
            ("zero_solution_degeneracy", 1),
        ))

        if problem_type == "zero_solution_degeneracy":
            # ungrounded-n FIX: the query point n is now STATED in the question.
            n = rng.choice((2, 3, 4, 5, 6, 7, 8, 9, 10))
            q = _question(rng, (
                "On nonnegative integers, $f(a+b)=f(a)f(b)$ and $f(1)=0$. Find $f({n})$.",
                "For $f(a+b)=f(a)f(b)$ with $f(1)=0$, determine $f({n})$.",
                "Given $f(a+b)=f(a)f(b)$ on $N$ and $f(1)=0$, compute $f({n})$.",
                "Use the zero value $f(1)=0$ in $f(a+b)=f(a)f(b)$ to find $f({n})$.",
            ), n=n)
            t = Trace(q)
            t.given("f(a+b)=f(a)f(b) on N, f(1)=0")
            t.goal(f"f({n})")
            t.rw(f"f({n}) = f(1)·f({n - 1}) = 0·f({n - 1})")
            t.eval(f"0·f({n - 1}) = 0")
            t.check("f(2) = 0·0 = 0; f(3) = 0·f(2) = 0 ✓")
            t.answer("0")
            return self._emit(question=q, trace=t, answer="0", problem_type=problem_type, numeric=0.0)

        if problem_type == "nonzero_f0_forced":
            base = rng.choice([v for v in range(-12, 13) if v not in (0,)])
            q = _question(rng, (
                "On integers, $f(a+b)=f(a)f(b)$ and $f(1)={base}$. If $f(1)\\ne0$, find $f(0)$.",
                "Use the nonzero value $f(1)={base}$ in $f(a+b)=f(a)f(b)$ to compute $f(0)$.",
                "For $f(a+b)=f(a)f(b)$ with nonzero $f(1)={base}$, determine $f(0)$.",
                "Substitute the additive identity into $f(a+b)=f(a)f(b)$ (with $f(1)={base}\\ne0$) to find $f(0)$.",
            ), base=_ai(base))
            t = Trace(q)
            t.given(f"f(a+b)=f(a)f(b), f(1)={_u(base)} != 0")
            t.goal("f(0)")
            t.sub(f"a=0, b=1 → f(1) = f(0)·f(1)")
            t.gate(f"f(1)={_u(base)} ≠ 0 → ÷f(1)")
            t.rw(f"f(0) = f(1)/f(1) = 1")
            t.check(f"f(0)·f(1) = 1·{_u(base)} = {_u(base)} = f(1) ✓")
            t.answer("1")
            return self._emit(question=q, trace=t, answer="1", problem_type=problem_type, numeric=1.0)

        base, n = rng.choice(_MULT_PAIRS)
        answer = base ** n
        q = _question(rng, (
            "On nonnegative integers, $f(a+b)=f(a)f(b)$ and $f(1)={base}$. Find $f({n})$.",
            "Solve $f(a+b)=f(a)f(b)$ with $f(1)={base}$ for $f({n})$.",
            "Build the repeated-product ledger for $f({n})$ from $f(1)={base}$.",
            "Evaluate the nonnegative-integer recurrence $f(a+b)=f(a)f(b)$, $f(1)={base}$, at {n}.",
        ), base=_ai(base), n=n)
        t = Trace(q)
        t.given(f"f(a+b)=f(a)f(b) on N, f(1)={_u(base)}")
        t.goal(f"f({n})")
        if n == 0:
            t.sub("a=0,b=0 → f(0) = f(0)² → f(0) = 1")
            t.rw("f(0) = 1")
            t.check(f"f(1) = f(1)·f(0) = {_u(base)}·1 = {_u(base)} ✓")
            t.answer("1")
            return self._emit(question=q, trace=t, answer="1", problem_type="multiplicative_from_addition", numeric=1.0)
        t.rw(f"f({n}) = f(1){('' if n == 1 else _sup(n))} = {_u(base)}{('' if n == 1 else _sup(n))}")
        half = n // 2
        t.eval(f"{_u(base)}{_sup(2) if n >= 2 else ''} = {_u(base * base)}; {_u(base)}{_sup(n)} = {_u(answer)}" if n >= 2 else f"{_u(base)}{_sup(1)} = {_u(base)}")
        t.check(f"f({half}) = {_u(base ** half)}; f({n}) = f({half})·f({n - half}) = {_u(base ** half)}·{_u(base ** (n - half))} = {_u(answer)} ✓")
        t.answer(_u(answer))
        return self._emit(question=q, trace=t, answer=_ai(answer), problem_type="multiplicative_from_addition", numeric=float(answer))


def _sup(n: int) -> str:
    return str(n).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))


# ==========================================================================
# 14.6 finite tables  (all tables SAMPLED)
# ==========================================================================

@GeneratorRegistry.register("finite_domain_table_14_6")
class FiniteDomainTableGenerator(_Stage14Base):
    @property
    def stage(self) -> str:
        return "14.6"

    @property
    def problem_types(self) -> list[str]:
        return ["iterate_finite_table", "compose_two_tables", "fixed_point_orbit", "inverse_table_lookup"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "inverse_table_lookup":
            perm = rng.choice(_PERMS3)
            table = {i: perm[i] for i in range(3)}
            target = rng.choice((0, 1, 2))
            pre = perm.index(target)
            facts = ", ".join(f"f({i})={table[i]}" for i in range(3))
            q = _question(rng, (
                "For the finite table {facts}, solve $f(x)={target}$.",
                "Use the finite table {facts} to find the unique preimage of {target}.",
                "Find the domain entry whose image is {target} in the table {facts}.",
                "Read the inverse value from {facts}: determine $x$ with $f(x)={target}$.",
            ), facts=facts, target=target)
            t = Trace(q)
            t.given(f"domain={{0,1,2}}, {facts}")
            t.goal(f"f(x)={target}")
            t.route("inverse_lookup")
            t.rw(f"f({pre})={target} → x={pre}")
            t.check(f"f({pre}) = {target} ✓")
            t.answer(str(pre))
            return self._emit(question=q, trace=t, answer=str(pre), problem_type=problem_type, numeric=float(pre))

        if problem_type == "compose_two_tables":
            fperm = rng.choice(_PERMS3)
            gperm = rng.choice(_PERMS3)
            f_table = {i: fperm[i] for i in range(3)}
            g_table = {i: gperm[i] for i in range(3)}
            start = rng.choice((0, 1, 2))
            middle = g_table[start]
            value = f_table[middle]
            f_text = ", ".join(f"f({i})={f_table[i]}" for i in range(3))
            g_text = ", ".join(f"g({i})={g_table[i]}" for i in range(3))
            q = _question(rng, (
                "For domain $\\{{0,1,2\\}}$, {f_text} and {g_text}. Find $f(g({start}))$.",
                "Compute $f(g({start}))$ from {f_text} and {g_text}.",
                "Use the two finite tables {f_text}; {g_text} to evaluate $f(g({start}))$.",
                "For {f_text} and {g_text}, evaluate the inner table first, then the outer, for $f(g({start}))$.",
            ), f_text=f_text, g_text=g_text, start=start)
            t = Trace(q)
            t.given(f"domain={{0,1,2}}, {f_text}; {g_text}")
            t.goal(f"f(g({start}))")
            t.inv(f"g({start})={middle}")
            t.inv(f"f({middle})={value}")
            t.check(f"{value} ∈ {{0,1,2}} ✓")
            t.answer(str(value))
            return self._emit(question=q, trace=t, answer=str(value), problem_type=problem_type, numeric=float(value))

        # iterate_finite_table / fixed_point_orbit
        perm = rng.choice(_PERMS3)
        table = {i: perm[i] for i in range(3)}
        start = rng.choice((0, 1, 2))
        k = rng.choice((2, 3, 4, 9, 10, 50, 99, 100, 500, 1_000))
        orbit = [start]
        cur = table[start]
        while cur != start:
            orbit.append(cur)
            cur = table[cur]
        L = len(orbit)
        value = orbit[k % L]
        facts = ", ".join(f"f({i})={table[i]}" for i in range(3))
        chain = "→".join(str(v) for v in orbit + [start])
        q = _question(rng, (
            "For domain $\\{{0,1,2\\}}$ with {facts}, find $f^{{{k}}}({start})$.",
            "Iterate the finite function {facts}; find $f^{{{k}}}({start})$.",
            "Use the cycle length of {facts} to compute $f^{{{k}}}({start})$.",
            "Reduce the finite orbit of {facts} before evaluating $f^{{{k}}}({start})$.",
        ), facts=facts, k=k, start=start)
        t = Trace(q)
        t.given(f"domain={{0,1,2}}, {facts}")
        t.goal(f"f^{k}({start})")
        # Both lanes ask the same question and run the same orbit reduction, so they
        # share one route name (the lane name used to be the route: a hidden choice, Q-DSL W3).
        t.route("orbit_cycle")
        t.rw(f"orbit({start}): {chain}, cycle len {L}")
        t.eval(f"{k} = {L}·{k // L}+{k % L} → {k} ≡ {k % L} (mod {L})")
        t.rw(f"f^{k}({start}) = f^{k % L}({start}) = {value}")
        t.check(f"f^{L}({start}) = {start} ✓; {L}·{k // L}+{k % L} = {k} ✓")
        t.answer(str(value))
        ptype = problem_type if problem_type in ("iterate_finite_table", "fixed_point_orbit") else "iterate_finite_table"
        return self._emit(question=q, trace=t, answer=str(value), problem_type=ptype, numeric=float(value))


# ==========================================================================
# 14.7 branch constraints
# ==========================================================================

@GeneratorRegistry.register("branch_constraints_14_7")
class BranchConstraintsGenerator(_Stage14Base):
    @property
    def stage(self) -> str:
        return "14.7"

    @property
    def problem_types(self) -> list[str]:
        return ["piecewise_continuity_parameter", "piecewise_branch_value", "domain_gap_reject"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or _weighted_lane(rng, (
            ("piecewise_continuity_parameter", 6),
            ("piecewise_branch_value", 6),
            ("domain_gap_reject", 2),
        ))

        if problem_type == "domain_gap_reject":
            q = _question(rng, (
                "Let $f(x)=x+1$ for $x<0$ and $f(x)=x-1$ for $x>0$. Decide whether $f(0)$ is defined.",
                "For a function defined only on $x<0$ and $x>0$ (rules $x+1$ and $x-1$), determine the value at 0.",
                "Check the piecewise domain $x<0$ or $x>0$ before evaluating $f(0)$ for $f(x)=x+1$/$x-1$.",
            ))
            t = Trace(q)
            t.given("f(x)=x+1 for x<0; f(x)=x−1 for x>0")
            t.goal("f(0)")
            t.gate("0<0 ✗, 0>0 ✗")
            t.qed("no branch contains 0")
            t.answer("undefined")
            return self._emit(question=q, trace=t, answer="undefined", problem_type=problem_type, numeric=None)

        if problem_type == "piecewise_branch_value":
            ls = rng.choice([v for v in range(-9, 10) if v != 0])
            rs = rng.choice([v for v in range(-9, 10) if v != 0])
            li = rng.randint(-12, 12)
            ri = rng.randint(-12, 12)
            x = rng.choice([v for v in range(-12, 13) if v != 0])
            if x < 0:
                branch, slope, inter = "x<0", ls, li
            else:
                branch, slope, inter = "x≥0", rs, ri
            answer = slope * x + inter
            lrule, rrule = _qlinear(ls, li), _qlinear(rs, ri)
            tl, tr = _tlinear(ls, li), _tlinear(rs, ri)
            q = _question(rng, (
                "Let $f(x)={lr}$ for $x<0$ and $f(x)={rr}$ for $x\\ge 0$. Find $f({x})$.",
                "Evaluate $f({x})$ when $f(x)={lr}$ on $x<0$ and $f(x)={rr}$ on $x\\ge 0$.",
                "Check the sign of {x}, then use $f(x)={lr}$ ($x<0$) or $f(x)={rr}$ ($x\\ge 0$).",
                "Find the correct branch for {x} in $f(x)={lr}$ ($x<0$), $f(x)={rr}$ ($x\\ge 0$), then compute $f({x})$.",
            ), lr=lrule, rr=rrule, x=_ai(x))
            t = Trace(q)
            t.given(f"f(x)={tl} (x<0), f(x)={tr} (x≥0)")
            t.goal(f"f({_u(x)})")
            t.case(f"{_u(x)}{'<0' if x < 0 else '≥0'} → f({_u(x)}) = {_tlinear(slope, inter).replace('x', f'({_u(x)})')}")
            t.eval(f"{_u(slope)}·{_u(x)}{_pt(inter)} = {_u(slope * x)}{_pt(inter)} = {_u(answer)}")
            t.check(f"{_u(x)} in branch {branch} ✓")
            t.answer(_u(answer))
            return self._emit(question=q, trace=t, answer=_ai(answer), problem_type=problem_type, numeric=float(answer))

        # piecewise_continuity_parameter : boundary a != 0 so c is COMPUTED
        a = rng.choice([v for v in range(-3, 4) if v != 0])
        ls = rng.choice([v for v in range(-9, 10) if v != 0])
        rs = rng.choice([v for v in range(-9, 10) if v != 0])
        li = rng.randint(-12, 12)
        left_at = ls * a + li
        c = left_at - rs * a
        lrule = _qlinear(ls, li)
        tl = _tlinear(ls, li)
        q = _question(rng, (
            "Let $f(x)={lr}$ for $x<{a}$ and $f(x)={rs}x+c$ for $x\\ge {a}$. If $f$ is continuous at ${a}$, find $c$.",
            "Find $c$ so $f(x)={lr}$ ($x<{a}$) and $f(x)={rs}x+c$ ($x\\ge {a}$) match at ${a}$.",
            "Use continuity at ${a}$ of $f(x)={lr}$ ($x<{a}$), $f(x)={rs}x+c$ ($x\\ge {a}$) to solve for $c$.",
            "Match the left limit of $f(x)={lr}$ and the right value ${rs}x+c$ at ${a}$ to determine $c$.",
        ), lr=lrule, rs=_ai(rs), a=_ai(a))
        t = Trace(q)
        t.given(f"f(x)={tl} (x<{_u(a)}), f(x)={_u(rs)}x+c (x≥{_u(a)}), continuous at {_u(a)}")
        t.goal("c")
        t.eval(f"left({_u(a)}) = {_u(ls)}·{_u(a)}{_pt(li)} = {_u(ls * a)}{_pt(li)} = {_u(left_at)}")
        t.rw(f"{_u(rs)}·{_u(a)}+c = {_u(left_at)} → {_u(rs * a)}+c = {_u(left_at)} → c = {_u(c)}")
        t.check(f"right({_u(a)}) = {_u(rs * a)}+{_u(c)} = {_u(left_at)} = left({_u(a)}) ✓")
        t.answer(_u(c))
        return self._emit(question=q, trace=t, answer=_ai(c), problem_type=problem_type, numeric=float(c))


# ==========================================================================
# 14.8 prove uniqueness
# ==========================================================================

@GeneratorRegistry.register("prove_uniqueness_14_8")
class ProveUniquenessGenerator(_Stage14Base):
    @property
    def stage(self) -> str:
        return "14.8"

    @property
    def problem_types(self) -> list[str]:
        return ["linear_function_unique", "affine_degeneracy_branch"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "affine_degeneracy_branch":
            branch_kind = _weighted_lane(rng, (("unique", 6), ("not_unique", 1), ("inconsistent", 1)))
            f0 = rng.randint(-12, 12)
            n = rng.choice([v for v in range(-12, 13) if v != 0])
            if branch_kind == "unique":
                t_in = rng.choice((1, 2, 3, 4, 5, 6))
                slope = rng.choice([v for v in range(-9, 10) if v != 0])
                ft = f0 + slope * t_in
                answer = f0 + slope * n
                q = _question(rng, (
                    "An affine function satisfies $f(0)={f0}$ and $f({t})={ft}$. Find $f({n})$.",
                    "Use the affine data $f(0)={f0}$, $f({t})={ft}$ to determine $f({n})$.",
                    "For affine $f$ with $f(0)={f0}$ and $f({t})={ft}$, evaluate $f({n})$.",
                ), f0=_ai(f0), t=t_in, ft=_ai(ft), n=_ai(n))
                t = Trace(q)
                t.given(f"f affine, f(0)={_u(f0)}, f({t_in})={_u(ft)}")
                t.goal(f"f({_u(n)})")
                t.eval(f"slope = ({_u(ft)}−{_u(f0)})/{t_in} = {_u(ft - f0)}/{t_in} = {_u(slope)}")
                t.rw(f"f(x) = {_tlinear(slope, f0)}")
                t.eval(f"f({_u(n)}) = {_u(slope)}·{_u(n)}{_pt(f0)} = {_u(slope * n)}{_pt(f0)} = {_u(answer)}")
                t.check(f"f(0) = {_u(f0)} ✓; f({t_in}) = {_u(slope * t_in)}{_pt(f0)} = {_u(ft)} ✓")
                t.answer(_u(answer))
                return self._emit(question=q, trace=t, answer=_ai(answer), problem_type=problem_type, numeric=float(answer))
            if branch_kind == "not_unique":
                q = _question(rng, (
                    "Two measurements of an affine $f$ both read $f(0)={f0}$. Is $f({n})$ determined?",
                    "An affine $f$ is only known to satisfy $f(0)={f0}$ (measured twice). Decide $f({n})$.",
                    "Given only $f(0)={f0}$ for an affine $f$, determine whether $f({n})$ is forced.",
                ), f0=_ai(f0), n=_ai(n))
                t = Trace(q)
                t.given(f"f affine, f(0)={_u(f0)} (only datum)")
                t.goal(f"f({_u(n)})?")
                t.gate("1 datum < 2 needed for affine")
                t.qed("slope free → f not forced")
                t.answer("not unique")
                return self._emit(question=q, trace=t, answer="not unique", problem_type=problem_type, numeric=None)
            delta = rng.choice([v for v in range(-9, 10) if v != 0])
            fb = f0 + delta
            q = _question(rng, (
                "Two measurements of an affine $f$ at 0 give $f(0)={f0}$ and $f(0)={fb}$. Find $f({n})$ if possible.",
                "An affine $f$ is reported to satisfy both $f(0)={f0}$ and $f(0)={fb}$. Decide $f({n})$.",
                "Given the conflicting data $f(0)={f0}$ and $f(0)={fb}$ for affine $f$, determine $f({n})$.",
            ), f0=_ai(f0), fb=_ai(fb), n=_ai(n))
            t = Trace(q)
            t.given(f"f affine, f(0)={_u(f0)}, f(0)={_u(fb)}")
            t.goal(f"f({_u(n)})?")
            t.gate(f"{_u(f0)} ≠ {_u(fb)} ✗")
            t.qed(f"f(0) = {_u(f0)} ∧ f(0) = {_u(fb)} contradictory")
            t.answer("no affine solution")
            return self._emit(question=q, trace=t, answer="no affine solution", problem_type=problem_type, numeric=None)

        f0 = rng.randint(-12, 12)
        f1 = rng.randint(-12, 12)
        n = rng.choice([v for v in range(-12, 13) if v != 0])
        slope = f1 - f0
        answer = f0 + slope * n
        q = _question(rng, (
            "A linear function satisfies $f(0)={f0}$ and $f(1)={f1}$. Find $f({n})$ and justify uniqueness.",
            "Use $f(0)={f0}$, $f(1)={f1}$ of a linear function to determine the unique $f({n})$.",
            "For linear $f$, prove the value at {n} is forced by $f(0)={f0}$ and $f(1)={f1}$.",
            "Use existence + uniqueness for the line through $f(0)={f0}$ and $f(1)={f1}$ to find $f({n})$.",
        ), f0=_ai(f0), f1=_ai(f1), n=_ai(n))
        t = Trace(q)
        t.given(f"f linear, f(0)={_u(f0)}, f(1)={_u(f1)}")
        t.goal(f"f({_u(n)})")
        t.eval(f"slope = {_u(f1)}−{_u(f0)} = {_u(slope)}")
        t.rw(f"f(x) = {_tlinear(slope, f0)}")
        t.eval(f"f({_u(n)}) = {_u(slope)}·{_u(n)}{_pt(f0)} = {_u(slope * n)}{_pt(f0)} = {_u(answer)}")
        t.check(f"f(0) = {_u(f0)} ✓; f(1) = {_u(slope)}{_pt(f0)} = {_u(f1)} ✓")
        t.answer(_u(answer))
        return self._emit(question=q, trace=t, answer=_ai(answer), problem_type="linear_function_unique", numeric=float(answer))
