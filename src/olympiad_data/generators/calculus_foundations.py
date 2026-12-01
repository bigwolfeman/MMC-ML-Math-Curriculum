"""Stage 36 exact calculus and analysis-foundation generators.

Rewritten under the 2026-07-19 teens-band trace grammar
(.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/band_C/F36-calculus-foundations.md):

- Polynomials are SAMPLED (deg <=3, |coeff|<=9) and rendered as EXPRESSIONS via
  ``fmt_polynomial`` (the old little-endian coefficient-tuple answers are gone).
- Traces SHOW the computation: one derivative term per line, factor-and-cancel
  limits, FTC antiderivative checks, geometric-series partial sums, ε/|m|.
- 36.2 is the factor-and-cancel redesign (was: answer = a given slope).
  36.6 exposes the vertex split point. 36.10 is a sampled threshold-index atom.
- 36.13 is a GENUINE 2-leaf assembly (derivative leaf + max leaf, each
  independently recomputed by the oracle) per the honest-C3 policy.
- The verifier data travels off-trace on ``Problem.cert_payload``; answers come
  from ``problem.answer``.

Every trace carries a ``route:`` tactic atom; the question states all data.
"""

from __future__ import annotations

import base64
import json
import random
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from typing import Optional

import olympiad_data.generators.trace_ops_assembly  # noqa: F401 (assembly ops)
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.utils import exact_polynomial as xp
from olympiad_data.utils.exact_linear import fmt
from olympiad_data.generators.trace_dsl import Trace

__all__: list[str] = []

_CASE_TYPES = ("edge", "zero", "left", "boundary", "wide")
_EDGE_WEIGHT = 0.15


def _payload(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _ser(poly) -> tuple[str, ...]:
    return xp.serialize(tuple(poly))


def P(poly) -> str:
    """Render a polynomial as an expression, e.g. x^2 - 3x + 2."""
    return xp.fmt_polynomial(tuple(poly))


def _rand_poly(rng, deg, lo=-9, hi=9):
    coeffs = [rng.randint(lo, hi) for _ in range(deg)]
    lead = rng.randint(1, hi)
    lead = lead if rng.random() < 0.7 else -lead
    return xp.poly([str(c) for c in coeffs] + [str(lead)])


def _eval_show(poly, v):
    """Return ('t0+t1+...=total', total) showing p(v) term arithmetic."""
    total = xp.eval_poly(poly, v)
    parts = []
    for power, c in enumerate(poly):
        if c == 0:
            continue
        tv = c * (v ** power)
        parts.append(fmt(tv))
    if not parts:
        return "0", Fraction(0)
    expr = parts[0]
    for p in parts[1:]:
        expr += ("−" + p[1:]) if p.startswith("-") else ("+" + p)
    return f"{expr}={fmt(total)}", total


def _spin(q_core, surface, title, lane, rng):
    subject = title[:1].lower() + title[1:]
    variants = [
        f"{q_core} Data: {surface}.",
        f"{title}. {q_core} Given {surface}.",
        f"Compute this {subject}. Values: {surface}.",
        f"{q_core} Here {surface}.",
        f"Work the exact case. {q_core} Data: {surface}.",
        f"Task ({subject}): {q_core} Setup: {surface}.",
        f"{q_core} Use the stated data: {surface}.",
        f"Compute symbolically. {q_core} Inputs: {surface}.",
    ]
    if lane == "edge":
        variants += [f"Edge case — {q_core} Check: {surface}.", f"Boundary {subject}: {q_core} Data: {surface}."]
    return rng.choice(variants)


# --------------------------------------------------------------------------
def _b_difference_quotient(lane, rng):  # 36.1
    p = _rand_poly(rng, 2)
    x0 = Fraction(rng.randint(-4, 4))
    h = Fraction(rng.choice([-2, -1, 1, 2]))
    e1, v1 = _eval_show(p, x0 + h)
    e0, v0 = _eval_show(p, x0)
    val = (v1 - v0) / h
    surface = f"p(x)={P(p)}, x0={fmt(x0)}, h={fmt(h)}"
    ans = fmt(val)
    data = {"family": "difference_quotient", "p": _ser(p), "x0": fmt(x0), "h": fmt(h)}

    def steps(qs):
        return (Trace(qs).given(surface).goal("Δp/h").route("difference_quotient")
                .eval(f"p({fmt(x0 + h)})={e1}")
                .eval(f"p({fmt(x0)})={e0}")
                .gate(f"h={fmt(h)}≠0 → ÷{fmt(h)}")
                .rw(f"({fmt(v1)}−{fmt(v0)})/{fmt(h)}={ans}")
                .check(f"{ans}·{fmt(h)}={fmt(v1)}−{fmt(v0)} ✓")
                .answer(ans).build())
    return "Compute the difference quotient (p(x0+h)−p(x0))/h.", surface, ans, data, steps


def _b_limit(lane, rng):  # 36.2 factor-and-cancel (redesign)
    a = rng.randint(-6, 6)
    b = rng.randint(-6, 6)
    # numerator = (x-a)(x-b) = x^2 -(a+b)x + ab ; /(x-a) -> x-b ; limit x->a = a-b
    val = a - b
    surface = f"lim_{{x→{a}}} (x^2−{a + b}x+{a * b})/(x−{a})"
    ans = str(val)
    data = {"family": "factored_quadratic_limit", "a": a, "b": b}

    def steps(qs):
        return (Trace(qs).given(surface).goal("limit value").route("factor_cancel")
                .gate(f"x→{a}, x≠{a} → ÷(x−{a}) legal")
                .rw(f"x^2−{a + b}x+{a * b}=(x−{a})(x−{b})")
                .rw(f"(x−{a})(x−{b})/(x−{a})=x−{b}")
                .sub(f"x={a} → {a}−{b}={val}")
                .check(f"(x−{a})≠0 near {a} ✓")
                .answer(ans).build())
    return "Evaluate the limit by factoring and cancelling.", surface, ans, data, steps


def _b_derivative_power(lane, rng):  # 36.3
    p = _rand_poly(rng, rng.choice([2, 3]))
    d = xp.derivative(p)
    v = Fraction(1)
    dv = xp.eval_poly(d, v)
    surface = f"p(x)={P(p)}"
    ans = P(d)
    data = {"family": "derivative_polynomial", "p": _ser(p)}
    term_lines = []
    for power, c in enumerate(p):
        if power == 0 or c == 0:
            continue
        term = xp.poly([str(0)] * (power) + [str(c)])
        dterm = xp.derivative(term)
        term_lines.append(f"d/dx {P(term)}={P(dterm)}")

    def steps(qs):
        t = Trace(qs).given(surface).goal("p′(x)").route("power_rule")
        for tl in term_lines[:3]:
            t.eval(tl)
        t.rw(f"p′(x)={ans}")
        t.check(f"p′(1)={fmt(dv)} ✓")
        return t.answer(ans).build()
    return "Compute p′(x) by the power rule.", surface, ans, data, steps


def _b_product(lane, rng):  # 36.4 product rule
    f = _rand_poly(rng, 1)
    g = _rand_poly(rng, rng.choice([1, 2]))
    prod = xp.mul(f, g)
    d = xp.derivative(prod)
    surface = f"f(x)={P(f)}, g(x)={P(g)}"
    ans = P(d)
    data = {"family": "product_rule_polynomial", "f": _ser(f), "g": _ser(g)}
    df, dg = xp.derivative(f), xp.derivative(g)

    def steps(qs):
        return (Trace(qs).given(surface).goal("(fg)′").route("product_rule")
                .eval(f"f′={P(df)}, g′={P(dg)}")
                .rw(f"(fg)′=f′g+fg′")
                .eval(f"f′g+fg′={P(d)}")
                .check(f"(fg)′={ans} ✓")
                .answer(ans).build())
    return "Compute (f·g)′ by the product rule.", surface, ans, data, steps


def _b_tangent(lane, rng):  # 36.5
    p = _rand_poly(rng, 2)
    x0 = Fraction(rng.randint(-3, 3))
    d = xp.derivative(p)
    slope = xp.eval_poly(d, x0)
    y0 = xp.eval_poly(p, x0)
    intercept = y0 - slope * x0
    _, _ = _eval_show(p, x0)
    surface = f"p(x)={P(p)}, x0={fmt(x0)}"
    ans = f"y={fmt(slope)}x{'+' if intercept >= 0 else '-'}{fmt(abs(intercept))}"
    data = {"family": "tangent_line", "p": _ser(p), "x0": fmt(x0)}
    ye, _ = _eval_show(p, x0)

    def steps(qs):
        return (Trace(qs).given(surface).goal(f"tangent at x0={fmt(x0)}").route("tangent")
                .eval(f"p({fmt(x0)})={ye}")
                .eval(f"p′(x)={P(d)}")
                .eval(f"m=p′({fmt(x0)})={fmt(slope)}")
                .rw(f"y={fmt(y0)}+{fmt(slope)}(x−{fmt(x0)})={ans}")
                .check(f"{fmt(slope)}·{fmt(x0)}+{fmt(intercept)}={fmt(y0)} ✓")
                .answer(ans).build())
    return "Find the tangent line to p at x0.", surface, ans, data, steps


def _b_monotonicity(lane, rng):  # 36.6 split point (redesign)
    a = rng.choice([-3, -2, -1, 1, 2, 3])
    b = rng.randint(-8, 8)
    c = rng.randint(-6, 6)
    p = xp.poly([str(c), str(b), str(a)])
    d = xp.derivative(p)  # 2a x + b
    split = Fraction(-b, 2 * a)
    direction = "dec_then_inc" if a > 0 else "inc_then_dec"
    ans = f"{direction}(split={fmt(split)})"
    surface = f"p(x)={P(p)}"
    data = {"family": "monotonicity_split", "p": _ser(p)}
    left = xp.eval_poly(d, split - 1)
    right = xp.eval_poly(d, split + 1)

    def steps(qs):
        return (Trace(qs).given(surface).goal("monotonicity split").route("monotonicity")
                .eval(f"p′(x)={P(d)}")
                .rw(f"p′=0 → x={fmt(split)}")
                .eval(f"p′({fmt(split - 1)})={fmt(left)}{'<0' if left < 0 else '>0'}, p′({fmt(split + 1)})={fmt(right)}{'<0' if right < 0 else '>0'}")
                .check(f"sign change at x={fmt(split)} ✓")
                .answer(ans).build())
    return "Give the monotonicity split point and direction.", surface, ans, data, steps


def _b_optimization(lane, rng):  # 36.7
    p = _rand_poly(rng, 2)
    cands = sorted({rng.randint(-4, 4) for _ in range(rng.randint(3, 4))})
    while len(cands) < 3:
        cands = sorted({rng.randint(-4, 4) for _ in range(4)})
    vals = [(x, xp.eval_poly(p, Fraction(x))) for x in cands]
    best = max(v for _, v in vals)
    surface = f"p(x)={P(p)}, candidates={_lst(cands)}"
    ans = fmt(best)
    data = {"family": "interval_optimization", "p": _ser(p), "candidates": [str(x) for x in cands], "mode": "max"}

    def steps(qs):
        t = Trace(qs).given(surface).goal("max p over candidates").route("optimize")
        for x, v in vals:
            t.eval(f"p({x})={fmt(v)}")
        t.rw(f"max({','.join(fmt(v) for _, v in vals)})={ans}")
        t.check(f"{ans}≥ all candidate values ✓")
        return t.answer(ans).build()
    return "Maximize p over the candidate points.", surface, ans, data, steps


def _b_antiderivative(lane, rng):  # 36.8
    p = _rand_poly(rng, rng.choice([1, 2]))
    anti = xp.integral(p)
    surface = f"p(x)={P(p)}"
    ans = f"{P(anti)}+C"
    data = {"family": "antiderivative_polynomial", "p": _ser(p)}

    def steps(qs):
        return (Trace(qs).given(surface).goal("∫p dx").route("antiderivative")
                .eval(f"∫p dx={P(anti)}+C")
                .check(f"d/dx({P(anti)}+C)={P(p)} ✓")
                .answer(ans).build())
    return "Find the antiderivative ∫p dx (+C).", surface, ans, data, steps


def _b_definite_integral(lane, rng):  # 36.9
    p = _rand_poly(rng, rng.choice([1, 2]))
    a = Fraction(rng.randint(-3, 2))
    b = a + Fraction(rng.randint(1, 4))
    anti = xp.integral(p)
    Fb = xp.eval_poly(anti, b)
    Fa = xp.eval_poly(anti, a)
    val = Fb - Fa
    surface = f"∫_{{{fmt(a)}}}^{{{fmt(b)}}} ({P(p)}) dx"
    ans = fmt(val)
    data = {"family": "definite_integral_polynomial", "p": _ser(p), "a": fmt(a), "b": fmt(b)}

    def steps(qs):
        return (Trace(qs).given(surface).goal("integral value").route("ftc")
                .eval(f"F(x)={P(anti)}")
                .eval(f"F({fmt(b)})={fmt(Fb)}")
                .eval(f"F({fmt(a)})={fmt(Fa)}")
                .rw(f"{fmt(Fb)}−{fmt(Fa)}={ans}")
                .check(f"F′={P(p)} ✓")
                .answer(ans).build())
    return "Compute the definite integral via FTC.", surface, ans, data, steps


def _b_sequence(lane, rng):  # 36.10 threshold index (redesign)
    cn = rng.randint(2, 9)
    cd = cn + rng.randint(1, 5)  # c = cn/cd < 1
    c = Fraction(cn, cd)
    # least n with n/(n+1) > c  <=>  n > c/(1-c)
    thr = c / (1 - c)
    n = int(thr) + 1
    surface = f"a_n=n/(n+1), c={cn}/{cd}"
    ans = str(n)
    data = {"family": "sequence_threshold", "cn": cn, "cd": cd}

    def steps(qs):
        return (Trace(qs).given(surface).goal("least n: a_n>c").route("threshold")
                .rw(f"n/(n+1)>{cn}/{cd} ⟺ n>{cn}/{cd - cn}")
                .eval(f"{cn}/{cd - cn}={fmt(thr)}")
                .rw(f"least n={n}")
                .check(f"{n}/{n + 1}>{cn}/{cd} ✓")
                .answer(ans).build())
    return "Find the least n with a_n>c.", surface, ans, data, steps


def _b_geometric_series(lane, rng):  # 36.11
    rn = rng.choice([1, 1, 2, 3])
    rd = rng.choice([2, 3, 4])
    if rn >= rd:
        rn = 1
    sign = rng.choice([1, -1])
    r = Fraction(sign * rn, rd)
    n = rng.randint(3, 5)
    val = sum((r ** k for k in range(n)), Fraction(0))
    rn_val = r ** n
    surface = f"r={fmt(r)}, n={n}"
    ans = fmt(val)
    data = {"family": "finite_geometric_series", "r": fmt(r), "n": n}

    def steps(qs):
        return (Trace(qs).given(surface).goal(f"Σ r^k, k<{n}").route("geometric_series")
                .rw("S=(1−r^n)/(1−r)")
                .eval(f"r^{n}={fmt(rn_val)}")
                .eval(f"S=(1−{fmt(rn_val)})/(1−{fmt(r)})={ans}")
                .check(f"Σ={ans} ✓")
                .answer(ans).build())
    return "Sum the finite geometric series.", surface, ans, data, steps


def _b_epsilon(lane, rng):  # 36.12
    m = Fraction(rng.choice([-9, -8, -5, -4, -3, -2, 2, 3, 4, 5, 8, 9]))
    ed = rng.choice([3, 4, 5, 10])
    eps = Fraction(1, ed)
    delta = eps / abs(m)
    surface = f"f(x)={fmt(m)}x, ε=1/{ed}"
    ans = fmt(delta)
    data = {"family": "linear_epsilon_delta", "m": fmt(m), "epsilon": fmt(eps)}

    def steps(qs):
        return (Trace(qs).given(surface).goal("δ").route("epsilon_delta")
                .rw(f"|{fmt(m)}x−{fmt(m)}a|={fmt(abs(m))}|x−a|")
                .gate(f"|{fmt(m)}|={fmt(abs(m))}≠0 → ÷{fmt(abs(m))}")
                .rw(f"δ=ε/{fmt(abs(m))}={ans}")
                .check(f"{fmt(abs(m))}·{ans}=1/{ed}=ε ✓")
                .answer(ans).build())
    return "Find δ for the linear ε–δ atom.", surface, ans, data, steps


def _b_assembly(lane, rng):  # 36.13 GENUINE 2-leaf assembly (honest C3)
    p = _rand_poly(rng, 2)
    d = xp.derivative(p)
    cands = sorted({rng.randint(-3, 3) for _ in range(4)})
    while len(cands) < 3:
        cands = sorted({rng.randint(-3, 3) for _ in range(4)})
    vals = [xp.eval_poly(p, Fraction(x)) for x in cands]
    mx = max(vals)
    surface = f"p(x)={P(p)}, candidates={_lst(cands)}"
    ans = f"derivative={P(d)},max={fmt(mx)}"
    data = {"family": "calculus_assembly", "p": _ser(p), "candidates": [str(x) for x in cands],
            "leaves": ["L_d", "L_m"], "answer": ans}

    def steps(qs):
        return (Trace(qs, max_lines=11).given(surface).goal("p′ and max").route("assembly")
                .atom("lemma", f"L_d p′(x)={P(d)}")
                .atom("lemma", f"L_m max{{p(c)}}={fmt(mx)}")
                .atom("depends_on", "L_m <- {L_d}")
                .atom("verified_by", "L_d <- calc_derivative")
                .atom("verified_by", "L_m <- calc_maximum")
                .atom("assemble", "target <- {L_d,L_m}")
                .qed("assembled L_d,L_m")
                .answer(ans).build())
    return "Assemble p′ and the max of p over the candidates.", surface, ans, data, steps


def _lst(xs):
    return "[" + ",".join(str(x) for x in xs) + "]"


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    problem_type: str
    check_id: str
    builder: Callable


class _CalculusBase(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> list[str]:
        return [self._spec.problem_type, *_CASE_TYPES]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is None:
            lane = "edge" if rng.random() < _EDGE_WEIGHT else "standard"
        elif problem_type in _CASE_TYPES:
            lane = "edge"
        elif problem_type == self._spec.problem_type:
            lane = "standard"
        else:
            raise ValueError(f"unsupported problem_type {problem_type!r}; expected {self.problem_types!r}")
        q_core, surface, answer, data, steps_fn = self._spec.builder(lane, rng)
        question = _spin(q_core, surface, self._spec.title, lane, rng)
        steps = steps_fn(question)
        payload = _payload({**data, "answer": answer, "stage": self._spec.stage})
        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self._spec.stage,
            domain=Domain.ALGEBRA,
            problem_type=self._spec.problem_type if lane != "edge" else f"{self._spec.problem_type}_edge",
            difficulty=difficulty,
            symbolic_answer=answer,
            cert_payload=payload,
        )


_SPECS: tuple[_Spec, ...] = (
    _Spec("36.1", "stage36_difference_quotient_36_1", "Stage36DifferenceQuotientGenerator", "Slope and Difference Quotient", "stage36_difference_quotient", "calculus_difference_quotient", _b_difference_quotient),
    _Spec("36.2", "stage36_limit_simplification_36_2", "Stage36LimitSimplificationGenerator", "Limits by Simplification", "stage36_limit_simplification", "calculus_limit_simplification", _b_limit),
    _Spec("36.3", "stage36_derivative_power_36_3", "Stage36DerivativePowerGenerator", "Derivative Power Rule", "stage36_derivative_power", "calculus_derivative_power", _b_derivative_power),
    _Spec("36.4", "stage36_product_chain_36_4", "Stage36ProductChainGenerator", "Product and Chain Rule", "stage36_product_chain", "calculus_product_rule", _b_product),
    _Spec("36.5", "stage36_tangent_line_36_5", "Stage36TangentLineGenerator", "Tangent Line", "stage36_tangent_line", "calculus_tangent_line", _b_tangent),
    _Spec("36.6", "stage36_monotonicity_36_6", "Stage36MonotonicityGenerator", "Monotonicity Intervals", "stage36_monotonicity", "calculus_monotonicity", _b_monotonicity),
    _Spec("36.7", "stage36_interval_optimization_36_7", "Stage36IntervalOptimizationGenerator", "Optimization on Interval", "stage36_interval_optimization", "calculus_interval_optimization", _b_optimization),
    _Spec("36.8", "stage36_antiderivative_36_8", "Stage36AntiderivativeGenerator", "Antiderivatives", "stage36_antiderivative", "calculus_antiderivative", _b_antiderivative),
    _Spec("36.9", "stage36_definite_integral_36_9", "Stage36DefiniteIntegralGenerator", "Definite Integrals", "stage36_definite_integral", "calculus_definite_integral", _b_definite_integral),
    _Spec("36.10", "stage36_sequence_bounds_36_10", "Stage36SequenceBoundsGenerator", "Sequences and Convergence Intuition", "stage36_sequence_bounds", "calculus_sequence_bound", _b_sequence),
    _Spec("36.11", "stage36_geometric_series_36_11", "Stage36GeometricSeriesGenerator", "Geometric Series", "stage36_geometric_series", "calculus_geometric_series", _b_geometric_series),
    _Spec("36.12", "stage36_epsilon_atom_36_12", "Stage36EpsilonAtomGenerator", "Epsilon Inequality Atoms", "stage36_epsilon_atom", "calculus_epsilon_atom", _b_epsilon),
    _Spec("36.13", "stage36_calculus_assembly_36_13", "Stage36CalculusAssemblyGenerator", "Calculus Assembly", "stage36_calculus_assembly", "calculus_assembly", _b_assembly),
)


def _register(spec: _Spec) -> None:
    cls = type(spec.class_name, (_CalculusBase,), {"_spec": spec})
    GeneratorRegistry.register(spec.registry)(cls)
    globals()[spec.class_name] = cls
    __all__.append(spec.class_name)


for _spec in _SPECS:
    _register(_spec)
