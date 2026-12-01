"""Stage 12 algebraic strategy generators (12.1-12.8).

Rewritten 2026-07-19 (Teens trace-grammar wave, band A). Every trace is built
through :class:`olympiad_data.generators.trace_dsl.Trace`; the old
signals:/recognize:/prove_leaf: prose skeleton and the ASCII sqrt() surface are
gone. Magic jumps are decomposed (sum/product ledger, completed square,
synthetic division, identity expansion), magnitudes are capped so the skill is
the target, and duplicate lanes are folded per family_12.1-8 doc.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction
from typing import Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace
from olympiad_data.generators.trace_notation import MINUS as _MINUS

__all__ = [
    "HiddenFactorizationStage12Generator",
    "SubstitutionChoiceStage12Generator",
    "VietaTransformStage12Generator",
    "SymmetricExpressionStage12Generator",
    "ParameterCasesStage12Generator",
    "RationalizationConjugatesStage12Generator",
    "PolynomialRootConstraintsStage12Generator",
    "IdentityConstructionStage12Generator",
]


def _um(v: int) -> str:
    return f"{_MINUS}{abs(v):,}" if v < 0 else f"{v:,}"


def _pt(v: int) -> str:
    if v == 0:
        return ""
    return f"+{v:,}" if v > 0 else f"{_MINUS}{abs(v):,}"


def _ai(v: int) -> str:
    return f"-{abs(v):,}" if v < 0 else f"{v:,}"


def _mono(coef: int, var: str) -> str:
    """Signed monomial term ``+3x`` / ``−x`` / ``+x`` / `` `` (empty when 0)."""
    if coef == 0:
        return ""
    if coef == 1:
        return f"+{var}"
    if coef == -1:
        return f"{_MINUS}{var}"
    return f"{_pt(coef)}{var}"


def _uset(vals) -> str:
    return "{" + ",".join(_um(v) for v in sorted(vals)) + "}"


def _aset(vals) -> str:
    return "{" + ",".join(_ai(v) for v in sorted(vals)) + "}"


def _fac(v: int) -> str:
    """Operand token, parenthesized when negative: ``(−2)`` else ``4``."""
    return f"({_MINUS}{abs(v):,})" if v < 0 else f"{v:,}"


def _factor(r: int) -> str:
    if r == 0:
        return "x"
    return f"(x−{r})" if r > 0 else f"(x+{-r})"


def _sq_shift(h: int) -> str:
    """(x+h)^2 style for completing the square (h is the +b/2 shift)."""
    if h == 0:
        return "x²"
    return f"(x+{h})²" if h > 0 else f"(x−{-h})²"


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


class _Stage12Base(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    def generate_reasoning(self, problem_data):
        return ()

    def _emit(self, *, question: str, trace: Trace, answer: str, problem_type: str, numeric: float | None = None) -> Problem:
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
# 12.1 hidden factorization
# ==========================================================================

@GeneratorRegistry.register("hidden_factorization_12_1")
class HiddenFactorizationStage12Generator(_Stage12Base):
    @property
    def stage(self) -> str:
        return "12.1"

    @property
    def problem_types(self) -> list[str]:
        return ["hidden_factorization", "hidden_difference_square"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        r1, r2 = sorted(rng.sample([v for v in range(-12, 13)], 2))
        if problem_type == "hidden_difference_square" and (r1 + r2) % 2 != 0:
            r2 = r1 + 2 * ((r2 - r1) // 2 or 1)
            if r2 > 12:
                r2 = r1 - 2
            r1, r2 = sorted((r1, r2))
        b, c = -(r1 + r2), r1 * r2
        quad = f"x²{_mono(b, 'x')}{_pt(c)}"
        if problem_type == "hidden_difference_square":
            h = b // 2
            k = h * h - c  # = ((r2-r1)/2)^2, a perfect square
            root = int(math.isqrt(k))
            q = _question(rng, (
                "The expanded form ${e}=0$ hides a difference of squares; find all real roots.",
                "Complete the square to solve ${e}=0$.",
                "Solve ${e}=0$ by writing it as a difference of squares.",
            ), e=quad.replace(_MINUS, "-").replace("²", "^2"))
            t = Trace(q)
            t.given(f"{quad}=0")
            t.goal("solve x")
            t.route("complete_square")
            t.rw(f"{quad} = {_sq_shift(h)}{_pt(-(h * h))}{_pt(c)} = {_sq_shift(h)}{_pt(-k)}")
            t.rw(f"{_sq_shift(h)} = {k} → x{_pt(h)} = ±{root}")
            t.eval(f"x = {_um(-h)}±{root} = {_um(r1)}, {_um(r2)}")
            t.check(f"{r1 * r1:,}{_pt(b * r1)}{_pt(c)} = 0 ✓; {r2 * r2:,}{_pt(b * r2)}{_pt(c)} = 0 ✓")
            t.answer(_uset((r1, r2)))
            return self._emit(question=q, trace=t, answer=_aset((r1, r2)), problem_type=problem_type)
        q = _question(rng, (
            "Solve ${e}=0$ by factoring.",
            "Find all roots of ${e}=0$ using the sum/product ledger.",
            "Factor and solve ${e}=0$.",
        ), e=quad.replace(_MINUS, "-").replace("²", "^2"))
        t = Trace(q)
        t.given(f"{quad}=0")
        t.goal("solve x")
        t.route("factor")
        t.rw(f"p+q={_um(-b)}, p·q={_um(c)} → p={_um(r1)}, q={_um(r2)}")
        t.rw(f"{quad} = {_factor(r1)}{_factor(r2)}")
        t.case(f"{_factor(r1)}=0 → x={_um(r1)}; {_factor(r2)}=0 → x={_um(r2)}")
        t.check(f"{r1 * r1:,}{_pt(b * r1)}{_pt(c)} = 0 ✓; {r2 * r2:,}{_pt(b * r2)}{_pt(c)} = 0 ✓")
        t.answer(_uset((r1, r2)))
        return self._emit(question=q, trace=t, answer=_aset((r1, r2)), problem_type=problem_type)


# ==========================================================================
# 12.2 substitution choice
# ==========================================================================

_PS = (1, 4, 9, 16, 25, 36)


@GeneratorRegistry.register("substitution_choice_12_2")
class SubstitutionChoiceStage12Generator(_Stage12Base):
    @property
    def stage(self) -> str:
        return "12.2"

    @property
    def problem_types(self) -> list[str]:
        return ["biquadratic_substitution", "shift_substitution", "biquadratic_domain_filter"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "shift_substitution":
            h = rng.choice([v for v in range(-6, 7) if v != 0])
            k = rng.choice(_PS)
            root = int(math.isqrt(k))
            b, c = 2 * h, h * h - k
            r1, r2 = sorted((-h - root, -h + root))
            expr = f"x²{_mono(b, 'x')}{_pt(c)}"
            q = _question(rng, (
                "Use $u=x{sh}$ to solve ${e}=0$.",
                "Solve ${e}=0$ by the shift substitution $u=x{sh}$.",
                "Complete the square via $u=x{sh}$ and solve ${e}=0$.",
            ), e=expr.replace(_MINUS, "-").replace("²", "^2"), sh=(f"+{h}" if h > 0 else f"-{-h}"))
            t = Trace(q)
            t.given(f"{expr}=0")
            t.goal("solve x over R")
            t.route("substitute")
            t.sub(f"u=x{_pt(h)} → u²={k}")
            t.inv(f"u=±{root} → x={_um(-h)}±{root}")
            t.eval(f"x = {_um(r1)}, {_um(r2)}")
            t.check(f"{r1 * r1:,}{_pt(b * r1)}{_pt(c)} = 0 ✓")
            t.answer(_uset((r1, r2)))
            return self._emit(question=q, trace=t, answer=_aset((r1, r2)), problem_type=problem_type)

        u1 = rng.choice(_PS)
        if problem_type == "biquadratic_domain_filter":
            u2 = rng.choice([v for v in range(-9, 0)])  # negative -> rejected
        else:
            u2 = rng.choice([v for v in _PS if v != u1])
        b, c = -(u1 + u2), u1 * u2
        # One target per question: the factors, the gate and the inverse step list the
        # u-roots in ascending order (the draw order was a hidden choice, Q-DSL W3).
        u1, u2 = sorted((u1, u2))
        expr = f"x⁴{_mono(b, 'x²')}{_pt(c)}"
        q = _question(rng, (
            "Solve the equation ${e}=0$ over the reals.",
            "Use $u=x^2$ to solve ${e}=0$ (include the domain audit).",
            "Find all real roots of ${e}=0$.",
        ), e=expr.replace(_MINUS, "-").replace("⁴", "^4").replace("²", "^2"))
        t = Trace(q)
        t.given(f"{expr}=0")
        t.goal("solve x over R")
        t.route("substitute")
        uf1 = f"(u−{u1})" if u1 > 0 else f"(u+{-u1})"
        uf2 = f"(u−{u2})"
        t.sub(f"u=x² → u²{_mono(b, 'u')}{_pt(c)}=0")
        t.rw(f"u²{_mono(b, 'u')}{_pt(c)} = {uf1}{uf2}; {_um(u1)}{_pt(u2)}={_um(-b)}, {_fac(u1)}·{_fac(u2)}={_um(c)}")
        if problem_type == "biquadratic_domain_filter":
            root1 = int(math.isqrt(u2))
            t.gate(f"u=x²≥0: u={_um(u1)}<0 ✗ reject; u={_um(u2)}≥0 ✓")
            t.inv(f"x²={_um(u2)} → x=±{root1}")
            roots = sorted((-root1, root1))
        else:
            root1, root2 = int(math.isqrt(u1)), int(math.isqrt(u2))
            t.gate(f"u=x²≥0: {_um(u1)}≥0 ✓, {_um(u2)}≥0 ✓")
            t.inv(f"x²={_um(u1)} → x=±{root1}; x²={_um(u2)} → x=±{root2}")
            roots = sorted((-root1, root1, -root2, root2))
        r0 = roots[-1]
        t.check(f"{r0 ** 4:,}{_pt(b * r0 * r0)}{_pt(c)} = 0 ✓")
        t.answer(_uset(roots))
        return self._emit(question=q, trace=t, answer=_aset(roots), problem_type=problem_type)


# ==========================================================================
# 12.3 Vieta transform (shifted_product only)
# ==========================================================================

@GeneratorRegistry.register("vieta_transform_12_3")
class VietaTransformStage12Generator(_Stage12Base):
    @property
    def stage(self) -> str:
        return "12.3"

    @property
    def problem_types(self) -> list[str]:
        return ["shifted_product"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        # The roots are symmetric in the question; the check line lists them ascending.
        r, s = sorted(rng.sample([v for v in range(-9, 10)], 2))
        b, c = -(r + s), r * s
        t_shift = rng.choice([v for v in range(-5, 6) if v != 0])
        ans = c + t_shift * (r + s) + t_shift * t_shift  # (α+t)(β+t)
        quad = f"x²{_mono(b, 'x')}{_pt(c)}"
        goal_expr = f"(α{_pt(t_shift)})(β{_pt(t_shift)})"
        q = _question(rng, (
            "Let $\\alpha,\\beta$ be the roots of ${e}=0$. Find ${g}$.",
            "If $\\alpha,\\beta$ are roots of ${e}=0$, compute ${g}$.",
            "For the roots $\\alpha,\\beta$ of ${e}=0$, evaluate ${g}$.",
        ), e=quad.replace(_MINUS, "-").replace("²", "^2"), g=goal_expr.replace(_MINUS, "-"))
        t = Trace(q)
        t.given(f"α,β roots of {quad}=0")
        t.goal(goal_expr)
        t.use(f"vieta({quad})", f"α+β={_um(r + s)}, αβ={_um(c)}")
        t.rw(f"{goal_expr} = αβ+({_um(t_shift)})(α+β)+({_um(t_shift)})²")
        t.eval(f"{_um(c)}+({_um(t_shift)})·({_um(r + s)})+{t_shift * t_shift} = {_um(c)}{_pt(t_shift * (r + s))}+{t_shift * t_shift} = {_um(ans)}")
        t.check(f"roots {_um(r)},{_um(s)}: ({_um(r + t_shift)})({_um(s + t_shift)}) = {_um(ans)} ✓")
        t.answer(_um(ans))
        return self._emit(question=q, trace=t, answer=_ai(ans), problem_type="shifted_product", numeric=float(ans))


# ==========================================================================
# 12.4 symmetric expression
# ==========================================================================

@GeneratorRegistry.register("symmetric_expression_12_4")
class SymmetricExpressionStage12Generator(_Stage12Base):
    @property
    def stage(self) -> str:
        return "12.4"

    @property
    def problem_types(self) -> list[str]:
        return ["cubic_sum", "difference_square"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        # x and y are symmetric in the question; the check line names x the smaller value.
        x0, y0 = sorted(rng.sample([v for v in range(-6, 7)], 2))
        s, p = x0 + y0, x0 * y0
        if problem_type == "difference_square":
            ans = s * s - 4 * p
            goal = "(x−y)²"
            q = _question(rng, (
                "Given $x+y={s}$ and $xy={p}$, evaluate $(x-y)^2$.",
                "If $x+y={s}$, $xy={p}$, find $(x-y)^2$.",
                "For $x+y={s}$ and $xy={p}$, compute $(x-y)^2$.",
            ), s=_ai(s), p=_ai(p))
            t = Trace(q)
            t.given(f"x+y={_um(s)}, xy={_um(p)}")
            t.goal(goal)
            t.use("sym_id(x,y)", "(x−y)² = (x+y)²−4xy")
            t.eval(f"({_um(s)})²−4·({_um(p)}) = {s * s:,}{_pt(-4 * p)} = {_um(ans)}")
            t.check(f"x={_um(x0)}, y={_um(y0)}: ({_um(x0 - y0)})² = {_um(ans)} ✓")
            t.answer(_um(ans))
            return self._emit(question=q, trace=t, answer=_ai(ans), problem_type=problem_type, numeric=float(ans))
        ans = s ** 3 - 3 * p * s
        q = _question(rng, (
            "Given $x+y={s}$ and $xy={p}$, evaluate $x^3+y^3$.",
            "If $x+y={s}$, $xy={p}$, find $x^3+y^3$.",
            "For $x+y={s}$ and $xy={p}$, compute $x^3+y^3$.",
        ), s=_ai(s), p=_ai(p))
        t = Trace(q)
        t.given(f"x+y={_um(s)}, xy={_um(p)}")
        t.goal("x³+y³")
        t.use("sym_id(x,y)", "x³+y³ = (x+y)³−3xy(x+y)")
        t.eval(f"({_um(s)})³−3·({_um(p)})·({_um(s)}) = {s ** 3:,}{_pt(-3 * p * s)} = {_um(ans)}")
        t.check(f"x={_um(x0)}, y={_um(y0)}: {x0 ** 3:,}{_pt(y0 ** 3)} = {_um(ans)} ✓")
        t.answer(_um(ans))
        return self._emit(question=q, trace=t, answer=_ai(ans), problem_type=problem_type, numeric=float(ans))


# ==========================================================================
# 12.5 parameter cases (all-real boundary / no-solution boundary)
# ==========================================================================

@GeneratorRegistry.register("parameter_cases_12_5")
class ParameterCasesStage12Generator(_Stage12Base):
    @property
    def stage(self) -> str:
        return "12.5"

    @property
    def problem_types(self) -> list[str]:
        return ["all_real_boundary", "no_solution_boundary"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        m0 = rng.choice([v for v in range(-9, 10) if v != 0])
        div = f"m−{m0}" if m0 > 0 else f"m+{-m0}"
        mv = m0 + 1  # test value m != m0
        if problem_type == "all_real_boundary":
            rhs = f"m²{_pt(-m0 * m0)}"
            xval = f"m+{m0}" if m0 > 0 else f"m−{-m0}"
            ans = f"m≠{m0}: x={xval}; m={m0}: all x"
            q = _question(rng, (
                "Solve $({d})x=m^2{pc}$ for $x$, recording the boundary value of $m$ separately.",
                "Give the generic solution and the exceptional $m$ for $({d})x=m^2{pc}$.",
            ), d=div.replace(_MINUS, "-"), pc=(f"-{m0 * m0}" if m0 * m0 > 0 else ""))
            t = Trace(q)
            t.given(f"({div})x = {rhs}")
            t.goal("solve x, cases in m")
            t.route("parameter_cases")
            t.case(f"m≠{m0} → x = ({rhs})÷({div})")
            t.rw(f"{rhs} = ({div})({xval}) → x = {xval}")
            xt = mv + m0
            t.case(f"m={m0} → 0·x = {m0 * m0}−{m0 * m0} = 0 → all x")
            t.check(f"m={mv}: x={xt}; ({mv}−{m0})·{xt} = {xt} = {mv * mv}−{m0 * m0} ✓")
            t.answer(ans)
            return self._emit(question=q, trace=t, answer=ans, problem_type=problem_type)
        k = rng.choice([v for v in range(1, 10)])  # rhs = m^2 + k, k != -m0^2 (k>0) so boundary != 0
        rhs = f"m²+{k}"
        ans = f"m≠{m0}: x=(m²+{k})/({div}); m={m0}: no solution"
        q = _question(rng, (
            "Give the generic solution and the exceptional value for $({d})x=m^2+{k}$.",
            "Solve $({d})x=m^2+{k}$, stating the exceptional $m$.",
        ), d=div.replace(_MINUS, "-"), k=k)
        t = Trace(q)
        t.given(f"({div})x = {rhs}")
        t.goal("solve x, cases in m")
        t.route("parameter_cases")
        t.case(f"m≠{m0} → x = (m²+{k})÷({div})")
        t.case(f"m={m0} → 0·x = {m0 * m0}+{k} = {m0 * m0 + k}")
        t.rw(f"0≠{m0 * m0 + k} → no solution")
        xt = Fraction(mv * mv + k, mv - m0)
        t.check(f"m={mv}: ({mv}−{m0})·x = {mv * mv}+{k} → x={xt.numerator}/{xt.denominator} ✓" if xt.denominator != 1 else f"m={mv}: x={xt.numerator} ✓")
        t.answer(ans)
        return self._emit(question=q, trace=t, answer=ans, problem_type=problem_type)


# ==========================================================================
# 12.6 rationalization
# ==========================================================================

_RADICANDS = (2, 3, 5, 6, 7, 10, 11, 13, 15)


@GeneratorRegistry.register("rationalization_conjugates_12_6")
class RationalizationConjugatesStage12Generator(_Stage12Base):
    @property
    def stage(self) -> str:
        return "12.6"

    @property
    def problem_types(self) -> list[str]:
        return ["radical_denominator"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        a, b = sorted(rng.sample(_RADICANDS, 2), reverse=True)
        d = a - b
        if d == 1 or rng.random() < 0.5:
            n = d * rng.randint(1, 6)  # cancels (d=1 divides every n)
        else:
            n = rng.randint(2, 12)
            while n % d == 0:  # d>=2 here, so a non-multiple always exists in 2..12
                n = rng.randint(2, 12)
        conj = f"√{a}−√{b}"
        if n % d == 0:
            coeff = n // d
            simplified = f"√{a}−√{b}" if coeff == 1 else f"{coeff}({conj})"
        else:
            simplified = f"{n}({conj})/{d}"
        q = _question(rng, (
            "Rewrite $\\frac{{{n}}}{{\\sqrt{{{a}}}+\\sqrt{{{b}}}}}$ with no radical in the denominator.",
            "Simplify $\\frac{{{n}}}{{\\sqrt{{{a}}}+\\sqrt{{{b}}}}}$ by multiplying by the conjugate.",
            "Rationalize the denominator of $\\frac{{{n}}}{{\\sqrt{{{a}}}+\\sqrt{{{b}}}}}$.",
        ), n=n, a=a, b=b)
        t = Trace(q)
        t.given(f"{n}/(√{a}+√{b})")
        t.goal("rational denominator")
        t.route("conjugate")
        t.rw(f"×({conj})/({conj}) → {n}({conj})/((√{a})²−(√{b})²)")
        t.eval(f"(√{a})²−(√{b})² = {a}−{b} = {d}")
        t.rw(f"{n}({conj})/{d} = {simplified}")
        t.check(f"(√{a}+√{b})({conj}) = {a}−{b} = {d}; denominator now rational ✓")
        t.answer(simplified)
        return self._emit(question=q, trace=t, answer=simplified, problem_type="radical_denominator")


# ==========================================================================
# 12.7 polynomial root constraints
# ==========================================================================

@GeneratorRegistry.register("polynomial_root_constraints_12_7")
class PolynomialRootConstraintsStage12Generator(_Stage12Base):
    @property
    def stage(self) -> str:
        return "12.7"

    @property
    def problem_types(self) -> list[str]:
        return ["integer_roots_monic_cubic", "root_multiplicity_taxonomy", "factor_theorem_chain"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "root_multiplicity_taxonomy":
            rep = rng.choice([v for v in range(-4, 5) if v != 0])
            simple = rng.choice([v for v in range(-4, 5) if v not in (0, rep)])
            roots = [rep, rep, simple]
        else:
            roots = rng.sample([v for v in range(-5, 6) if v != 0], 3)
        r1, r2, r3 = roots
        A = -(r1 + r2 + r3)
        B = r1 * r2 + r1 * r3 + r2 * r3
        C = -(r1 * r2 * r3)
        cubic = f"x³{_mono(A, 'x²')}{_mono(B, 'x')}{_pt(C)}"
        # candidate divisors of |C|
        divs = sorted({d for d in range(1, abs(C) + 1) if C % d == 0}) if C else [0]
        cand = "±" + ",±".join(str(d) for d in divs[:6]) if C else "0"
        # The first certified root is the first candidate, in the gate line's order
        # (±1, ±2, ...; + before −), that is a root: one target per question (the
        # draw order of the roots was a hidden choice, Q-DSL W3).
        first = min(set(roots), key=lambda r: (abs(r), r < 0))
        Pf = first ** 3 + A * first ** 2 + B * first + C
        # synthetic division of cubic by (x - first): coeffs [1, A, B, C]
        q1 = A + first          # x^2 coeff of quotient
        q2 = B + first * q1     # x coeff
        q3 = C + first * q2     # remainder (0)
        if problem_type == "root_multiplicity_taxonomy":
            ans = f"{rep} multiplicity 2; {simple} multiplicity 1"
            goal = "roots with multiplicity"
        else:
            ans = _aset(set(roots))
            goal = "integer roots"
        rest = list(roots)
        rest.remove(first)
        fac = _factor(first) + "".join(_factor(r) for r in sorted(rest))
        q = _question(rng, (
            "Find all integer roots of $P(x)={e}$ using one certified divisor at a time." if problem_type != "root_multiplicity_taxonomy"
            else "Classify the integer roots and multiplicities of $P(x)={e}$.",
            "For $P(x)={e}$, determine its integer roots." if problem_type != "root_multiplicity_taxonomy"
            else "State the roots and multiplicities of $P(x)={e}$.",
        ), e=cubic.replace(_MINUS, "-").replace("³", "^3").replace("²", "^2"))
        t = Trace(q)
        t.given(f"P(x)={cubic}")
        t.goal(goal)
        t.route("rational_root")
        t.gate(f"integer root ∣ {abs(C):,} → candidates {cand}")
        # _um: a negative cube printed an ASCII hyphen beside the U+2212 terms after it.
        t.eval(f"P({_um(first)}) = {_um(first ** 3)}{_pt(A * first * first)}{_pt(B * first)}{_pt(C)} = 0 → root {_um(first)}")
        t.eval(f"div{_factor(first)}: 1 | {_um(A)}{_pt(first)}={_um(q1)} | {_um(B)}{_pt(first * q1)}={_um(q2)} | {_um(C)}{_pt(first * q2)}=0")
        t.rw(f"P(x) = {_factor(first)}(x²{_mono(q1, 'x')}{_pt(q2)}) = {fac}")
        if problem_type == "root_multiplicity_taxonomy":
            t.check(f"P({_um(simple)}) = 0 ✓; double root at x={_um(rep)}")
        else:
            t.check(f"roots sum = {_um(r1 + r2 + r3)} = −(coeff x²) ✓")
        t.answer(ans)
        return self._emit(question=q, trace=t, answer=ans, problem_type=problem_type)


# ==========================================================================
# 12.8 reciprocal identities (square / cube)
# ==========================================================================

@GeneratorRegistry.register("identity_construction_12_8")
class IdentityConstructionStage12Generator(_Stage12Base):
    @property
    def stage(self) -> str:
        return "12.8"

    @property
    def problem_types(self) -> list[str]:
        return ["reciprocal_square", "reciprocal_cube"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        # CANNED-INSTANCE REPAIR 2026-08-01: |s| <= 12 gave 22 values x 2 lanes
        # x 3 phrasings = 132 instances, replayed at every seed. The reciprocal
        # identity holds for any s; the bound was arbitrary.
        s = rng.choice([v for v in range(-99, 100) if abs(v) >= 2])
        if problem_type == "reciprocal_cube":
            ans = s ** 3 - 3 * s
            q = _question(rng, (
                "Given $x+1/x={s}$ and $x\\ne 0$, evaluate $x^3+1/x^3$.",
                "Do not solve for $x$; derive $x^3+1/x^3$ from $x+1/x={s}$.",
                "If $x+1/x={s}$ ($x\\ne0$), find $x^3+1/x^3$.",
            ), s=_ai(s))
            t = Trace(q)
            t.given(f"x+1/x={_um(s)}, x≠0")
            t.goal("x³+1/x³")
            t.route("reciprocal_power")
            t.rw("(x+1/x)³ = x³+1/x³+3(x+1/x)")
            t.rw(f"x³+1/x³ = ({_um(s)})³−3·({_um(s)})")
            t.eval(f"{s ** 3:,}{_pt(-3 * s)} = {_um(ans)}")
            t.check("t=2: (2+1/2)³ = 125/8 = 8+1/8+15/2 ✓")
            t.answer(_um(ans))
            return self._emit(question=q, trace=t, answer=_ai(ans), problem_type=problem_type, numeric=float(ans))
        ans = s * s - 2
        q = _question(rng, (
            "Given $x+1/x={s}$ and $x\\ne 0$, evaluate $x^2+1/x^2$.",
            "From $x+1/x={s}$ ($x\\ne0$), derive $x^2+1/x^2$.",
            "If $x+1/x={s}$ and $x\\ne0$, find $x^2+1/x^2$.",
        ), s=_ai(s))
        t = Trace(q)
        t.given(f"x+1/x={_um(s)}, x≠0")
        t.goal("x²+1/x²")
        t.route("reciprocal_power")
        t.rw("(x+1/x)² = x²+2+1/x²")
        t.rw(f"x²+1/x² = ({_um(s)})²−2")
        t.eval(f"{s * s:,}−2 = {_um(ans)}")
        t.check("t=2: (2+1/2)² = 25/4 = 4+1/4+2 ✓")
        t.answer(_um(ans))
        return self._emit(question=q, trace=t, answer=_ai(ans), problem_type=problem_type, numeric=float(ans))
