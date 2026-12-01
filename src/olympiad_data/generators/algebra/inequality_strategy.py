"""Stage 13 inequality and bounding strategy generators.

Rewritten 2026-07-19 (Teens trace-grammar wave, band A). Every trace is built
through :class:`olympiad_data.generators.trace_dsl.Trace` so groundedness,
prose, magic-jump and step-budget contracts are enforced on every ``generate``.

Superseded defects (family_13.1-8 doc): the dead ``_lane`` rng-ignoring helper
and the ``signals:``/``legal_transform:`` prose skeleton are gone; the constant-4
homogenized lane is replaced by a varied ratio lane; the ``jensen`` lane folds
into the fixed-sum square lane as its n=3 axis; magic jumps (unextracted roots,
uncomputed pairings/endpoints) are decomposed; magnitudes are capped so the
skill — not arithmetic size — is the target; 13.8 states the EXPANDED quadratic
so completing the square is actually exercised (answer derived, not copied).
"""

from __future__ import annotations

import random
from fractions import Fraction
from typing import Optional

from olympiad_data.core.symbol_spin import spin_ge, spin_le
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace
from olympiad_data.generators.trace_notation import MINUS as _MINUS

__all__ = [
    "AmGmDirectGenerator",
    "CauchyEngelGenerator",
    "RearrangementOrderingGenerator",
    "MonotonicBoundGenerator",
    "EqualityCaseTrackingGenerator",
    "SymmetricReductionInequalityGenerator",
    "IntervalSplittingGenerator",
    "ProveExtremumGenerator",
]


# -- formatting helpers -----------------------------------------------------

def _u(value: int) -> str:
    """Trace integer with UTF-8 minus and thousands separators."""
    return f"{_MINUS}{abs(value):,}" if value < 0 else f"{value:,}"


def _pt(value: int) -> str:
    """Trailing additive term: ``+3`` / ``−3`` / ```` (empty when 0)."""
    if value == 0:
        return ""
    return f"+{value:,}" if value > 0 else f"{_MINUS}{abs(value):,}"


def _uf(value: Fraction | int) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return _u(value.numerator)
    sign = _MINUS if value < 0 else ""
    return f"{sign}{abs(value.numerator):,}/{value.denominator:,}"


def _ans_int(value: int) -> str:
    return f"-{abs(value):,}" if value < 0 else f"{value:,}"


def _ans_frac(value: Fraction | int) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return _ans_int(value.numerator)
    sign = "-" if value < 0 else ""
    return f"{sign}{abs(value.numerator):,}/{value.denominator:,}"


def _shifted_square(var: str, center: int) -> str:
    """``(x−3)²`` / ``(x+3)²`` / ``x²`` for f-centered squares."""
    if center == 0:
        return f"{var}²"
    if center > 0:
        return f"({var}{_MINUS}{center:,})²"
    return f"({var}+{abs(center):,})²"


class _Stage13Base(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    def generate_reasoning(self, problem_data):
        return ()

    @staticmethod
    def _pick(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
        return rng.choice(templates).format(**kwargs)

    def _problem(
        self,
        *,
        question: str,
        trace: Trace,
        answer: str,
        problem_type: str,
        numeric_answer: float | None,
    ) -> Problem:
        steps: tuple[ReasoningStep, ...] = trace.build()
        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=Domain.ALGEBRA,
            problem_type=problem_type,
            difficulty=1.0,
            numeric_answer=numeric_answer,
            symbolic_answer=answer,
        )


# ==========================================================================
# 13.1  AM-GM direct
# ==========================================================================

@GeneratorRegistry.register("am_gm_direct_13_1")
class AmGmDirectGenerator(_Stage13Base):
    @property
    def stage(self) -> str:
        return "13.1"

    @property
    def problem_types(self) -> list[str]:
        return ["positive_reciprocal_minimum", "weighted_am_gm_minimum", "ratio_pair_minimum"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "weighted_am_gm_minimum":
            m = rng.randint(2, 10)
            k = m ** 3
            msq = m * m
            answer = 3 * m
            expr = f"2x + {k:,}/x²"
            q = self._pick(
                rng,
                (
                    "For $x>0$, use weighted AM-GM to minimize ${expr}$.",
                    "Find the sharp lower bound of ${expr}$ for positive $x$.",
                    "Minimize ${expr}$ by balancing two copies of $x$ against one reciprocal-square term.",
                    "For positive $x$, find the attainable AM-GM floor of ${expr}$.",
                    "Determine where ${expr}$ is smallest for $x>0$ and its value.",
                ),
                expr=expr.replace("²", "^2"),
            )
            t = Trace(q)
            t.given(f"x>0, f(x)=2x+{k:,}/x²")
            t.goal("min f")
            t.rw(f"2x+{k:,}/x² = x+x+{k:,}/x²")
            t.use(f"am_gm(x, x, {k:,}/x²)", f"x+x+{k:,}/x² ≥ 3∛(x·x·{k:,}/x²) = 3∛{k:,}")
            t.eval(f"3∛{k:,} = 3·{_u(m)} = {_u(answer)}")
            t.eq_iff(f"x={k:,}/x² ← x³={k:,} → x={_u(m)}")
            t.check(f"f({_u(m)}) = 2·{_u(m)}+{k:,}/{_u(msq)} = {_u(2 * m)}+{_u(m)} = {_u(answer)} ✓")
            t.answer(_u(answer))
            return self._problem(question=q, trace=t, answer=_ans_int(answer), problem_type=problem_type, numeric_answer=float(answer))

        if problem_type == "ratio_pair_minimum":
            c = rng.randint(1, 40)
            answer = c + 2
            q = self._pick(
                rng,
                (
                    "For $x,y>0$, minimize $x/y + y/x + {c}$.",
                    "Find the minimum of $x/y + y/x + {c}$ for positive $x,y$.",
                    "For positive $x,y$, find the sharp lower bound of $x/y + y/x + {c}$.",
                    "Minimize the scale-free expression $x/y + y/x + {c}$ ($x,y>0$).",
                    "For $x,y>0$, where is $x/y + y/x + {c}$ smallest and what is its value?",
                ),
                c=c,
            )
            t = Trace(q)
            t.given(f"x,y>0, f=x/y+y/x+{c:,}")
            t.goal("min f")
            t.sub(f"t=x/y → f = t+1/t+{c:,}, t>0")
            t.use("am_gm(t, 1/t)", "t+1/t ≥ 2√(t·1/t) = 2")
            t.eval(f"min f = 2+{c:,} = {_u(answer)}")
            t.eq_iff("t=1 ← t²=1, t>0 → x=y")
            t.check(f"x=y: 1+1+{c:,} = {_u(answer)} ✓")
            t.answer(_u(answer))
            return self._problem(question=q, trace=t, answer=_ans_int(answer), problem_type=problem_type, numeric_answer=float(answer))

        # positive_reciprocal_minimum
        m = rng.randint(2, 12)
        k = m * m
        answer = 2 * m
        expr = f"x + {k:,}/x"
        q = self._pick(
            rng,
            (
                "For $x>0$, find the minimum of ${expr}$.",
                "Use a direct AM-GM bound to minimize ${expr}$ for positive $x$.",
                "Determine the sharp lower bound of ${expr}$ when $x>0$.",
                "For positive $x$, find where ${expr}$ attains its minimum and its value.",
                "Find the smallest value of ${expr}$ over $x>0$.",
            ),
            expr=expr,
        )
        t = Trace(q)
        t.given(f"x>0, f(x)=x+{k:,}/x")
        t.goal("min f")
        t.use(f"am_gm(x, {k:,}/x)", f"x+{k:,}/x ≥ 2√(x·{k:,}/x) = 2√{k:,}")
        t.eval(f"2√{k:,} = 2·{_u(m)} = {_u(answer)}")
        t.eq_iff(f"x={k:,}/x ← x²={k:,} → x={_u(m)} (x>0)")
        t.check(f"f({_u(m)}) = {_u(m)}+{k:,}/{_u(m)} = {_u(m)}+{_u(m)} = {_u(answer)} ✓")
        t.answer(_u(answer))
        return self._problem(question=q, trace=t, answer=_ans_int(answer), problem_type=problem_type, numeric_answer=float(answer))


# ==========================================================================
# 13.2  Cauchy / Engel form
# ==========================================================================

def _ratio_piece(val: int, den: int) -> str:
    return f"{_u(val)}" if den == 1 else f"{_u(val)}/{den:,}"


def _sq_over(valsq: int, den: int) -> str:
    return f"{valsq:,}" if den == 1 else f"{valsq:,}/{den:,}"


@GeneratorRegistry.register("cauchy_engel_13_2")
class CauchyEngelGenerator(_Stage13Base):
    @property
    def stage(self) -> str:
        return "13.2"

    @property
    def problem_types(self) -> list[str]:
        return ["weighted_two_variable_minimum", "three_variable_engel_minimum"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "three_variable_engel_minimum":
            a, b, c = rng.sample(range(1, 7), 3)
            s = rng.randint(2, 6)
            total = s * (a + b + c)
            answer = s * s * (a + b + c)
            x, y, z = s * a, s * b, s * c
            expr_q = f"x^2/{a} + y^2/{b} + z^2/{c}"
            q = self._pick(
                rng,
                (
                    "For positive $x,y,z$ with $x+y+z={total}$, find the minimum of ${expr}$.",
                    "Apply the 3-variable Engel form to minimize ${expr}$ under $x+y+z={total}$.",
                    "Find the sharp lower bound for ${expr}$ with positive variables and $x+y+z={total}$.",
                    "For positive $x,y,z$ summing to {total}, minimize ${expr}$.",
                    "Find the proportional equality case and minimum of ${expr}$ when $x+y+z={total}$.",
                ),
                total=total,
                expr=expr_q,
            )
            t = Trace(q)
            t.given(f"x,y,z>0, x+y+z={total:,}, f=x²/{a}+y²/{b}+z²/{c}")
            t.goal("min f")
            t.gate(f"{a}>0, {b}>0, {c}>0")
            t.use(f"engel(x²/{a}, y²/{b}, z²/{c})", f"x²/{a}+y²/{b}+z²/{c} ≥ (x+y+z)²/({a}+{b}+{c})")
            t.eval(f"{total:,}²/{a + b + c} = {total * total:,}/{a + b + c} = {answer:,}")
            t.eq_iff(
                f"x/{a}=y/{b}=z/{c} ← x={x:,}, y={y:,}, z={z:,}: "
                f"{_ratio_piece(x, a)} = {_ratio_piece(y, b)} = {_ratio_piece(z, c)} ✓"
            )
            t.check(
                f"f({x:,},{y:,},{z:,}) = {_sq_over(x * x, a)}+{_sq_over(y * y, b)}+{_sq_over(z * z, c)} = "
                f"{s * s * a:,}+{s * s * b:,}+{s * s * c:,} = {answer:,} ✓"
            )
            t.answer(f"{answer:,}")
            return self._problem(question=q, trace=t, answer=_ans_int(answer), problem_type=problem_type, numeric_answer=float(answer))

        # weighted_two_variable_minimum
        a, b = rng.sample(range(1, 9), 2)
        s = rng.randint(2, 6)
        total = s * (a + b)
        answer = s * s * (a + b)
        x, y = s * a, s * b
        expr_q = f"x^2/{a} + y^2/{b}"
        q = self._pick(
            rng,
            (
                "For positive $x,y$ with $x+y={total}$, find the minimum of ${expr}$.",
                "Apply the Engel form to minimize ${expr}$ when $x+y={total}$.",
                "Find the sharp lower bound for ${expr}$ under $x+y={total}$.",
                "For positive $x,y$ summing to {total}, minimize ${expr}$.",
                "Find the proportional equality value and minimum of ${expr}$ with $x+y={total}$.",
            ),
            total=total,
            expr=expr_q,
        )
        t = Trace(q)
        t.given(f"x,y>0, x+y={total:,}, f=x²/{a}+y²/{b}")
        t.goal("min f")
        t.gate(f"{a}>0, {b}>0")
        t.use(f"engel(x²/{a}, y²/{b})", f"x²/{a}+y²/{b} ≥ (x+y)²/({a}+{b})")
        t.eval(f"{total:,}²/{a + b} = {total * total:,}/{a + b} = {answer:,}")
        t.eq_iff(
            f"x/{a}=y/{b} ← x={x:,}, y={y:,}: {_ratio_piece(x, a)} = {_ratio_piece(y, b)} ✓"
        )
        t.check(
            f"f({x:,},{y:,}) = {_sq_over(x * x, a)}+{_sq_over(y * y, b)} = "
            f"{s * s * a:,}+{s * s * b:,} = {answer:,} ✓"
        )
        t.answer(f"{answer:,}")
        return self._problem(question=q, trace=t, answer=_ans_int(answer), problem_type=problem_type, numeric_answer=float(answer))


# ==========================================================================
# 13.3  Rearrangement
# ==========================================================================

@GeneratorRegistry.register("rearrangement_ordering_13_3")
class RearrangementOrderingGenerator(_Stage13Base):
    @property
    def stage(self) -> str:
        return "13.3"

    @property
    def problem_types(self) -> list[str]:
        return ["max_pairing", "min_pairing"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        pool = range(-9, 13)
        a = tuple(sorted(rng.sample(list(pool), 3)))
        b = tuple(sorted(rng.sample(list(pool), 3)))

        if problem_type == "min_pairing":
            partners = (b[2], b[1], b[0])  # opposite order
            goal_word = "min"
            tactic_instance = "opposite-order pairing → min"
            direction = "≥"  # swap raises the value above the minimum
        else:
            partners = b  # same order
            goal_word = "max"
            tactic_instance = "same-order pairing → max"
            direction = "≤"

        prods = tuple(a[i] * partners[i] for i in range(3))
        value = sum(prods)
        # adjacent swap of the first two partners = concrete exchange argument
        alt_prods = (a[0] * partners[1], a[1] * partners[0], a[2] * partners[2])
        alt = sum(alt_prods)

        a_str = ",".join(_u(v) for v in a)
        b_str = ",".join(_u(v) for v in b)
        q = self._pick(
            rng,
            (
                "Given sorted triples $({a})$ and $({b})$, find the {word}imum possible sum of paired products.",
                "Use ordering (not brute force) to find the {word}imum dot-product pairing of $({a})$ and $({b})$.",
                "Choose the pairing giving the {word}imum value for the ordered triples $({a})$ and $({b})$.",
                "For ordered triples $({a})$ and $({b})$, find the {word}imum paired-product sum.",
                "After confirming both triples are sorted, find the {word}imum paired-product value of $({a})$ and $({b})$.",
            ),
            a=a_str,
            b=b_str,
            word=goal_word,
        )
        t = Trace(q)
        t.given(f"({a_str}) ↑, ({b_str}) ↑")
        t.goal(f"{goal_word} Σ paired products")
        t.use("rearrangement", tactic_instance)
        t.eval(", ".join(f"{_u(a[i])}·{_u(partners[i])} = {_u(prods[i])}" for i in range(3)))
        t.eval(f"{_u(prods[0])}+{_u(prods[1])}+{_u(prods[2])} = {_u(value)}")
        t.check(
            f"swap {_u(a[0])}↔{_u(a[1])} partners: "
            f"{_u(a[0])}·{_u(partners[1])}+{_u(a[1])}·{_u(partners[0])}+{_u(a[2])}·{_u(partners[2])} = "
            f"{_u(alt_prods[0])}+{_u(alt_prods[1])}+{_u(alt_prods[2])} = {_u(alt)} {direction} {_u(value)} ✓"
        )
        t.answer(_u(value))
        return self._problem(question=q, trace=t, answer=_ans_int(value), problem_type=problem_type, numeric_answer=float(value))


# ==========================================================================
# 13.4  Monotonic bounds
# ==========================================================================

@GeneratorRegistry.register("monotonic_bound_13_4")
class MonotonicBoundGenerator(_Stage13Base):
    @property
    def stage(self) -> str:
        return "13.4"

    @property
    def problem_types(self) -> list[str]:
        return ["linear_endpoint_bound", "negative_reciprocal_endpoint"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "negative_reciprocal_endpoint":
            left, right = sorted(rng.sample(range(-24, -1), 2))  # left < right <= -2
            value = Fraction(1, left)
            le1, le2 = spin_le(rng), spin_le(rng)
            q = self._pick(
                rng,
                (
                    "For ${left} {le1} x {le2} {right}$, find the maximum of $1/x$.",
                    "Use sign-aware monotonicity to maximize $1/x$ on $[{left},{right}]$.",
                    "Find the endpoint controlling the maximum of $1/x$ for $x$ in $[{left},{right}]$.",
                    "After confirming $0$ is excluded, maximize $1/x$ on $[{left},{right}]$.",
                    "For the negative interval $[{left},{right}]$, find the attained maximum of $1/x$.",
                ),
                left=left,
                right=right,
                le1=le1,
                le2=le2,
            )
            t = Trace(q)
            t.given(f"{_u(left)}≤x≤{_u(right)}, f(x)=1/x")
            t.goal("max f")
            t.gate(f"0∉[{_u(left)},{_u(right)}] ✓")
            t.use("monotonicity", f"x<0 → 1/x decreasing → max at x={_u(left)}")
            t.eval(f"f({_u(left)}) = 1/{_u(left)} = {_uf(value)}")
            t.check(f"{_uf(value)} > f({_u(right)}) = {_uf(Fraction(1, right))} ✓")
            t.answer(_uf(value))
            return self._problem(question=q, trace=t, answer=_ans_frac(value), problem_type=problem_type, numeric_answer=float(value))

        # linear_endpoint_bound
        slope = rng.choice([v for v in range(-12, 13) if v != 0])
        intercept = rng.randint(-24, 24)
        left, right = sorted(rng.sample(range(-24, 25), 2))
        endpoint = right if slope > 0 else left
        other = left if endpoint == right else right
        value = slope * endpoint + intercept
        other_val = slope * other + intercept
        expr = f"{_u(slope)}x{_pt(intercept)}"
        q = self._pick(
            rng,
            (
                "For ${left} {le1} x {le2} {right}$, find the maximum of ${expr}$.",
                "Use monotonicity to find the maximum of ${expr}$ on $[{left},{right}]$.",
                "Find the endpoint value controlling the maximum of ${expr}$ for ${left} {le1} x {le2} {right}$.",
                "After checking the slope sign, maximize ${expr}$ on $[{left},{right}]$.",
                "For the closed interval $[{left},{right}]$, compute the attained maximum of ${expr}$.",
            ),
            left=left,
            right=right,
            expr=expr.replace(_MINUS, "-"),
            le1=spin_le(rng),
            le2=spin_le(rng),
        )
        direction = "increasing" if slope > 0 else "decreasing"
        rel = ">" if slope > 0 else "<"
        t = Trace(q)
        t.given(f"{_u(left)}≤x≤{_u(right)}, f(x)={expr}")
        t.goal("max f")
        t.use("monotonicity", f"slope {_u(slope)}{rel}0 → f {direction} → max at x={_u(endpoint)}")
        t.eval(f"f({_u(endpoint)}) = {_u(slope)}·{_u(endpoint)}{_pt(intercept)} = {_u(slope * endpoint)}{_pt(intercept)} = {_u(value)}")
        t.check(f"f({_u(other)}) = {_u(slope)}·{_u(other)}{_pt(intercept)} = {_u(slope * other)}{_pt(intercept)} = {_u(other_val)} < {_u(value)} ✓")
        t.answer(_u(value))
        return self._problem(question=q, trace=t, answer=_ans_int(value), problem_type=problem_type, numeric_answer=float(value))


# ==========================================================================
# 13.5  Equality-case tracking (fixed-sum square; n in {2,3})
# ==========================================================================

@GeneratorRegistry.register("equality_case_tracking_13_5")
class EqualityCaseTrackingGenerator(_Stage13Base):
    @property
    def stage(self) -> str:
        return "13.5"

    @property
    def problem_types(self) -> list[str]:
        return ["fixed_sum_square_minimum"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or "fixed_sum_square_minimum"
        n = rng.choice((2, 3))
        total = rng.choice([v for v in range(-20, 21) if v != 0])
        answer = Fraction(total * total, n)
        w = Fraction(total, n)
        wsq = w * w

        if n == 2:
            sum_expr, sq_expr, vars_expr = "x+y", "x²+y²", "x,y"
            q_sum = "x+y"
        else:
            sum_expr, sq_expr, vars_expr = "x+y+z", "x²+y²+z²", "x,y,z"
            q_sum = "x+y+z"
        q = self._pick(
            rng,
            (
                "Given real ${q_sum}={total}$, find the minimum of ${sq}$.",
                "For real numbers with ${q_sum}={total}$, minimize ${sq}$.",
                "Track the equality case while proving the sharp lower bound of ${sq}$ under ${q_sum}={total}$.",
                "Find the attained square-sum minimum for real ${q_sum}={total}$.",
                "For ${q_sum}={total}$, where is ${sq}$ smallest and what is its value?",
            ),
            q_sum=q_sum,
            total=total,
            sq=sq_expr.replace("²", "^2"),
        )
        t = Trace(q)
        t.given(f"{vars_expr}∈R, {sum_expr}={_u(total)}")
        t.goal(f"min {sq_expr}")
        t.use(f"qm_am({vars_expr})", f"{sq_expr} ≥ ({sum_expr})²/{n}")
        t.eval(f"{_u(total)}²/{n} = {total * total:,}/{n} = {_uf(answer)}")
        t.eq_iff(f"{'='.join(vars_expr.split(','))} ← {'='.join(vars_expr.split(','))}={_u(total)}/{n}={_uf(w)}")
        if w.denominator == 1:
            terms = "+".join([f"{_u(w.numerator)}²"] * n)
            mids = "+".join([f"{wsq.numerator:,}"] * n)
            t.check(f"{terms} = {mids} = {_uf(answer)} ✓")
        else:
            t.check(f"{n}·({_uf(w)})² = {n}·{_uf(wsq)} = {_uf(answer)} ✓")
        t.answer(_uf(answer))
        return self._problem(question=q, trace=t, answer=_ans_frac(answer), problem_type=problem_type, numeric_answer=float(answer))


# ==========================================================================
# 13.6  Symmetric reduction
# ==========================================================================

@GeneratorRegistry.register("symmetric_reduction_13_6")
class SymmetricReductionInequalityGenerator(_Stage13Base):
    @property
    def stage(self) -> str:
        return "13.6"

    @property
    def problem_types(self) -> list[str]:
        return ["fixed_sum_product_maximum", "uvw_pairwise_sum_maximum"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "uvw_pairwise_sum_maximum":
            total = rng.randint(1, 20)
            answer = Fraction(total * total, 3)
            w = Fraction(total, 3)
            pert = answer - 1  # (w-1, w, w+1): pairwise sum = 3w^2 - 1
            q = self._pick(
                rng,
                (
                    "For nonnegative $x,y,z$ with $x+y+z={total}$, find the maximum of $xy+yz+zx$.",
                    "Use symmetric reduction to bound $xy+yz+zx$ when $x+y+z={total}$ ($x,y,z\\ge 0$).",
                    "Find the sharp pairwise-product bound under $x+y+z={total}$ with $x,y,z\\ge 0$.",
                    "For nonnegative $x,y,z$ summing to {total}, maximize $xy+yz+zx$.",
                    "Find the equal-variable maximum of $xy+yz+zx$ at $x+y+z={total}$, $x,y,z\\ge 0$.",
                ),
                total=total,
            )
            t = Trace(q)
            t.given(f"x,y,z≥0, x+y+z={total:,}")
            t.goal("max xy+yz+zx")
            t.rw("(x+y+z)² = x²+y²+z²+2(xy+yz+zx)")
            t.use("sos(x,y,z)", "x²+y²+z² ≥ xy+yz+zx")
            t.rw(f"{total:,}² = {total * total:,} ≥ 3(xy+yz+zx) → xy+yz+zx ≤ {total * total:,}/3 = {_uf(answer)}")
            t.eq_iff(f"x=y=z ← x=y=z={total:,}/3={_uf(w)}")
            t.check(f"3·({_uf(w)})² = {_uf(answer)}; ({_uf(w)}−1,{_uf(w)},{_uf(w)}+1) → xy+yz+zx = {_uf(answer)}−1 = {_uf(pert)} < {_uf(answer)} ✓")
            t.answer(_uf(answer))
            return self._problem(question=q, trace=t, answer=_ans_frac(answer), problem_type=problem_type, numeric_answer=float(answer))

        # fixed_sum_product_maximum
        total = rng.choice([v for v in range(-20, 21) if v != 0])
        answer = Fraction(total * total, 4)
        w = Fraction(total, 2)
        pert = answer - 1  # (w-1)(w+1) = w^2 - 1
        q = self._pick(
            rng,
            (
                "For real $x,y$ with $x+y={total}$, find the maximum of $xy$.",
                "Reduce the constraint $x+y={total}$ to bound $xy$ from above.",
                "Find the sharp upper bound for $xy$ using only $x+y={total}$.",
                "For real $x,y$ summing to {total}, where is $xy$ largest and what is its value?",
                "Use the squared-gap identity to maximize $xy$ at $x+y={total}$.",
            ),
            total=total,
        )
        t = Trace(q)
        t.given(f"x,y∈R, x+y={_u(total)}")
        t.goal("max xy")
        t.rw("(x+y)²−(x−y)² = 4xy")
        t.use("sq_nonneg(x−y)", "(x−y)² ≥ 0 → 4xy ≤ (x+y)² → xy ≤ (x+y)²/4")
        t.eval(f"{_u(total)}²/4 = {total * total:,}/4 = {_uf(answer)}")
        t.eq_iff(f"x=y ← x=y={_u(total)}/2={_uf(w)}")
        t.check(f"{_uf(w)}·{_uf(w)} = {_uf(answer)}; ({_uf(w)}−1)·({_uf(w)}+1) = {_uf(answer)}−1 = {_uf(pert)} < {_uf(answer)} ✓")
        t.answer(_uf(answer))
        return self._problem(question=q, trace=t, answer=_ans_frac(answer), problem_type=problem_type, numeric_answer=float(answer))


# ==========================================================================
# 13.7  Interval splitting (|x - center|)
# ==========================================================================

@GeneratorRegistry.register("interval_splitting_13_7")
class IntervalSplittingGenerator(_Stage13Base):
    @property
    def stage(self) -> str:
        return "13.7"

    @property
    def problem_types(self) -> list[str]:
        return ["absolute_value_interval_maximum"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        center = rng.randint(-24, 24)
        left_gap = rng.randint(1, 24)
        right_gap = rng.randint(1, 24)
        left = center - left_gap
        right = center + right_gap
        value = max(left_gap, right_gap)
        endpoint = left if left_gap >= right_gap else right
        abs_expr = _shifted_square("x", center).replace("²", "")  # |x-c| shell below
        # |x - center| display
        if center == 0:
            expr = "|x|"
            left_branch, right_branch = "−x", "x"
        elif center > 0:
            expr = f"|x−{center:,}|"
            left_branch = f"{center:,}−x"
            right_branch = f"x−{center:,}"
        else:
            expr = f"|x+{abs(center):,}|"
            left_branch = f"{_MINUS}{abs(center):,}−x"
            right_branch = f"x+{abs(center):,}"
        left_val = abs(left - center)
        right_val = abs(right - center)
        q = self._pick(
            rng,
            (
                "For ${left} {le1} x {le2} {right}$, find the maximum of ${expr}$.",
                "Split at the absolute-value corner to maximize ${expr}$ on $[{left},{right}]$.",
                "Use interval splitting to bound ${expr}$ for ${left} {le1} x {le2} {right}$.",
                "Compare endpoint distances from the corner to maximize ${expr}$ on $[{left},{right}]$.",
                "Check both pieces of ${expr}$ and select the endpoint on $[{left},{right}]$.",
            ),
            left=left,
            right=right,
            expr=expr.replace(_MINUS, "-"),
            le1=spin_le(rng),
            le2=spin_le(rng),
        )
        t = Trace(q)
        t.given(f"{_u(left)}≤x≤{_u(right)}, f(x)={expr}")
        t.goal("max f")
        t.route(f"interval_split at corner x={_u(center)}")
        t.case(f"x≤{_u(center)} → f={left_branch}, max at x={_u(left)}: {left_branch.replace('x', f'({_u(left)})')} = {_u(left_val)}")
        t.case(f"x≥{_u(center)} → f={right_branch}, max at x={_u(right)}: {right_branch.replace('x', f'({_u(right)})')} = {_u(right_val)}")
        t.eval(f"max({_u(left_val)},{_u(right_val)}) = {_u(value)}")
        t.check(f"|{_u(endpoint)}−{_u(center)}| = {_u(value)} ≥ |{_u(left if endpoint != left else right)}−{_u(center)}| = {_u(left_val if endpoint != left else right_val)} ✓")
        t.answer(_u(value))
        return self._problem(question=q, trace=t, answer=_ans_int(value), problem_type="absolute_value_interval_maximum", numeric_answer=float(value))


# ==========================================================================
# 13.8  Prove extremum — question states the EXPANDED quadratic
# ==========================================================================

@GeneratorRegistry.register("prove_extremum_13_8")
class ProveExtremumGenerator(_Stage13Base):
    @property
    def stage(self) -> str:
        return "13.8"

    @property
    def problem_types(self) -> list[str]:
        return ["completed_square_minimum", "completed_square_maximum", "sos_two_variable_minimum"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "sos_two_variable_minimum":
            p = rng.choice([v for v in range(-12, 13) if v != 0])
            qv = rng.choice([v for v in range(-12, 13) if v != 0])
            r = rng.randint(-12, 12)
            bx, by, c0 = -2 * p, -2 * qv, p * p + qv * qv + r
            expr = f"x²{_pt(bx)}x+y²{_pt(by)}y{_pt(c0)}"
            q = self._pick(
                rng,
                (
                    "Find the minimum of ${expr}$ and where it occurs.",
                    "Write ${expr}$ as a sum of squares and give its minimum.",
                    "Find the sharp lower bound of ${expr}$ and the equality point.",
                    "Minimize ${expr}$ over real $x,y$ and state where equality holds.",
                    "Complete the square in $x$ and $y$ to find the minimum of ${expr}$.",
                ),
                expr=expr.replace(_MINUS, "-").replace("²", "^2"),
            )
            t = Trace(q)
            t.given(f"f={expr}")
            t.goal("min f")
            t.rw(
                f"f = {_shifted_square('x', p)}{_pt(-p * p)}+{_shifted_square('y', qv)}{_pt(-qv * qv)}{_pt(c0)} = "
                f"{_shifted_square('x', p)}+{_shifted_square('y', qv)}{_pt(r)}"
            )
            t.use("sq_nonneg", f"{_shifted_square('x', p)}≥0, {_shifted_square('y', qv)}≥0 → f ≥ {_u(r)}")
            t.eq_iff(f"x={_u(p)}, y={_u(qv)} ← both squares =0")
            t.check(f"f({_u(p)},{_u(qv)}) = {p * p:,}{_pt(bx * p)}{_pt(qv * qv)}{_pt(by * qv)}{_pt(c0)} = {_u(r)} ✓")
            t.answer(_u(r))
            return self._problem(question=q, trace=t, answer=_ans_int(r), problem_type=problem_type, numeric_answer=float(r))

        h = rng.choice([v for v in range(-12, 13) if v != 0])
        r = rng.randint(-12, 12)
        if problem_type == "completed_square_maximum":
            bcoef, ccoef = 2 * h, r - h * h  # f = -x^2 + b x + c = -(x-h)^2 + r
            expr = f"−x²{_pt(bcoef)}x{_pt(ccoef)}"
            word = "maximum"
            t_goal = "max f"
            q = self._pick(
                rng,
                (
                    "Find the maximum of ${expr}$ and where it occurs.",
                    "Complete the square to find the maximum of ${expr}$.",
                    "Find the sharp upper bound of ${expr}$ and the equality point.",
                    "Maximize ${expr}$ over real $x$ and state where equality holds.",
                    "Use the square sign to find the maximum of ${expr}$.",
                ),
                expr=expr.replace(_MINUS, "-").replace("²", "^2"),
            )
            t = Trace(q)
            t.given(f"f(x)={expr}")
            t.goal(t_goal)
            t.rw(f"{expr} = −{_shifted_square('x', h)}+{h * h:,}{_pt(ccoef)} = −{_shifted_square('x', h)}{_pt(r)}")
            t.use(f"sq_nonneg(x{_MINUS if h > 0 else '+'}{abs(h):,})", f"−{_shifted_square('x', h)} ≤ 0 → f ≤ {_u(r)}")
            t.eq_iff(f"x={_u(h)} ← {_shifted_square('x', h)}=0")
            t.check(f"f({_u(h)}) = {_u(-h * h)}{_pt(bcoef * h)}{_pt(ccoef)} = {_u(r)} ✓")
            t.answer(_u(r))
            return self._problem(question=q, trace=t, answer=_ans_int(r), problem_type=problem_type, numeric_answer=float(r))

        # completed_square_minimum : f = x^2 + b x + c = (x-h)^2 + r
        bcoef, ccoef = -2 * h, r + h * h
        expr = f"x²{_pt(bcoef)}x{_pt(ccoef)}"
        q = self._pick(
            rng,
            (
                "Find the minimum of ${expr}$ and where it occurs.",
                "Complete the square to find the minimum of ${expr}$.",
                "Find the sharp lower bound of ${expr}$ and the equality point.",
                "Minimize ${expr}$ over real $x$ and state where equality holds.",
                "Use the square sign to find the minimum of ${expr}$.",
            ),
            expr=expr.replace(_MINUS, "-").replace("²", "^2"),
        )
        t = Trace(q)
        t.given(f"f(x)={expr}")
        t.goal("min f")
        t.rw(f"{expr} = {_shifted_square('x', h)}{_pt(-h * h)}{_pt(ccoef)} = {_shifted_square('x', h)}{_pt(r)}")
        t.use(f"sq_nonneg(x{_MINUS if h > 0 else '+'}{abs(h):,})", f"{_shifted_square('x', h)} ≥ 0 → f ≥ {_u(r)}")
        t.eq_iff(f"x={_u(h)} ← {_shifted_square('x', h)}=0")
        t.check(f"f({_u(h)}) = {h * h:,}{_pt(bcoef * h)}{_pt(ccoef)} = {_u(r)} ✓")
        t.answer(_u(r))
        return self._problem(question=q, trace=t, answer=_ans_int(r), problem_type=problem_type, numeric_answer=float(r))
