"""Python ops of the band 65-66 optimization stages (W-API; maintainer ruling 2026-10-06).

The maintainer ruled (2026-10-06) that `sympy.Max` and `sympy.Min` stay in the API manifest and get Python lanes in the
stages that ask for them and today train Lean only. These ops are the Python half of the dual lanes there
(STYLE §6.1, `lane_spec.DUAL_STAGES`; T-012: the question ends with `Use Python.` or `Use Lean.`). Each Lean half
keeps the Lean op of the same name (`ops/lean_analysis.py`), so one op line serves both blocks of a lane.

| op | question (stage, lane) | emitters (one program shape each) |
|---|---|---|
| `linear_max_icc(f, a, b)` | the maximum of a linear f on [a, b] and its point (65.5 `decreasing_endpoint_max`, `increasing_endpoint_max`: "use monotonicity") | `sympy.Max` of the two end values, the points by `solveset` on [a, b]; the same through a `sympy.Lambda`; the points by `solve` |
| `quadratic_min_icc(f, a, b)` | the minimum of a convex quadratic on [a, b] and its point (66.3 `boundary_no_stationary_min`: "using first-order gates") | the stationary point clamped into [a, b], `Min(Max(s, a), b)`; `Max(a, Min(s, b))` over the `Eq` form of f' = 0; the clamp, then the points by `solveset` |
| `max_affine_min_range(f)` | the minimum over the reals of `max(l1, l2)`, two lines of opposite slopes, and its point (66.4 `max_affine_subgradient`) | the crossing of the lines; the points where f equals the minimum (`solveset`); the sublevel set `f <= min` |
| `abs_min_range(f)` | the minimum over the reals of `c|x - a| + k`, c > 0, and its point (66.4 `absolute_shift_subgradient`) | the kink; the points where f equals the minimum; the sublevel set `f <= min` |

Why these hosts. The plan (api-stage-map.md) named 65.5 and 66.4. `sympy.Max` is natural in both: 65.5 asks the
maximum of a monotone function on a closed interval, which is the larger end value, and 66.4 writes `\\max(a, b)`
itself (the transcriber reads it as `sympy.Max`). No 65.5 or 66.4 draw asks for a minimum that `sympy.Min`
computes: 65.5 asks maxima only, and 66.4 minimizes over the reals, where the minimum is a crossing or a kink.
The plan's three `sympy.Min` examples were invented questions. 66.3 `boundary_no_stationary_min` asks the minimum
of a convex quadratic on [a, b] "using first-order gates": the minimizer is the stationary point projected onto
[a, b], `Min(Max(s, a), b)`, which is where a strong sympy user writes `sympy.Min` (W-API deviation, reported).
`abs_min_range` has no `Max`/`Min`: 66.4's template group "Minimize $ using subgradients." holds both record
lanes, and L53 gives a template group one tool set, so `absolute_shift_subgradient` needs a Python block too.

Every op reads the objective from its span (an expression, `f(x) = e` with f a declared function letter, or an
`Extremum` span `\\max e` whose mode is the op's), checks the instance the question states (linear, convex,
opposite slopes, a positive absolute-value coefficient, a < b) and refuses another; the result is
`(value, set of points)`, printed `(3, {-2})`, which the lanes' `read: $0 at x=$1 => ($0, {$1})` compares.
"""
from __future__ import annotations

import random
import re
from fractions import Fraction

import sympy

from olympiad_data.core.text_norm import RENDER_MINUS
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops.registry import (
    Arg,
    ArgumentTypeError,
    Case,
    Emitter,
    NotApplicable,
    Op,
    Prog,
    T,
    fresh,
    register,
)

RESULT = T("Tuple[Rational, FiniteSet]")
OBJECTIVE = T("Any")  # an `Expr`, an `Eq` `f(x) = e`, or an `Extremum` span; `_objective` refuses the rest
END = T("Rational")
_EXTREMUM_MODE = {"max": "max", "argmax": "max", "min": "min", "argmin": "min"}


# ---------------------------------------------------------------- reading the question


def _objective(op: str, f: Arg, mode: str | None) -> tuple:
    """(variable, body node) of the objective a span states: the span itself (an expression), the body of
    `f(x) = e` (a declared function letter), or the objective of an `Extremum` span (`\\max e`) whose mode is the
    op's. One variable. Any other span kind, or an extremum of the other mode, is the op's wrong argument."""
    kind = f.type.name
    if kind == "Extremum":
        asked = _EXTREMUM_MODE[f.atom.extremum]
        if mode is None:
            raise ArgumentTypeError(f"{op}: {f.atom.text!r} is an extremum over a domain; the op reads one objective")
        if asked != mode:
            raise ArgumentTypeError(f"{op}: {f.atom.text!r} asks for the {asked}imum; the op computes the {mode}imum")
        node = f.atom.parts[0].node
    elif kind == "Eq":
        _, _, node = f.function()
    elif kind == "Expr":
        node = f.node
    else:
        raise ArgumentTypeError(f"{op}: the objective is an expression, `f(x) = e` or an extremum span, not a {kind}")
    names = R.letters(node)
    if len(names) != 1:
        raise NotApplicable(f"{op}: the objective names {names}, not one variable")
    return names[0], node


def _ends(op: str, a: Arg, b: Arg) -> tuple:
    """The interval's ends as exact values; a < b, or the op line read the wrong numbers."""
    lo, hi = a.atom.value, b.atom.value
    if not lo < hi:
        raise ArgumentTypeError(f"{op}: the interval [{lo}, {hi}] is not a < b")
    return lo, hi


def _poly(node, x: str) -> sympy.Poly:
    try:
        return sympy.Poly(R.value(node), sympy.Symbol(x))
    except sympy.PolynomialError:
        raise NotApplicable(f"{R.src(node)!r} is not a polynomial in {x}") from None


def _linear(op: str, f: Arg, mode: str | None) -> tuple:
    """(variable, body source, body node) of a linear objective with a nonzero slope (monotone)."""
    x, node = _objective(op, f, mode)
    if _poly(node, x).degree() != 1:
        raise NotApplicable(f"{op}: {R.src(node)!r} is not linear in {x}: the end values need not hold the extremum")
    return x, R.src(node), node


def _convex_quadratic(op: str, f: Arg) -> tuple:
    x, node = _objective(op, f, "min")
    p = _poly(node, x)
    if p.degree() != 2 or not p.LC() > 0:
        raise NotApplicable(f"{op}: {R.src(node)!r} is not a convex quadratic in {x}")
    return x, R.src(node), node


def _max_affine(op: str, f: Arg) -> tuple:
    """(variable, body source, line 1 source, line 2 source, body node) of `max(l1, l2)`: two lines whose slopes
    have opposite signs, so the maximum has a least value, at the crossing."""
    x, node = _objective(op, f, None)
    if node.kind != "minmax" or node.text != "Max" or len(node.args) != 2:
        raise NotApplicable(f"{op}: {R.src(node)!r} is not the maximum of two expressions")
    slopes = [_poly(a, x) for a in node.args]
    if any(p.degree() != 1 for p in slopes) or not slopes[0].LC() * slopes[1].LC() < 0:
        raise NotApplicable(f"{op}: {R.src(node)!r} is not the maximum of two lines of opposite slopes")
    return x, R.src(node), R.src(node.args[0]), R.src(node.args[1]), node


def _abs_parts(op: str, f: Arg) -> tuple:
    """(variable, body source, the inside of |.| source, body node) of `c|l| + k`: one absolute value of a line
    l, a positive coefficient c, nothing else in the variable. The minimum is k, where l = 0."""
    x, node = _objective(op, f, None)
    found = [n for n in _walk(node) if n.kind == "abs"]
    if len(found) != 1:
        raise NotApplicable(f"{op}: {R.src(node)!r} has {len(found)} absolute values, not one")
    inner = found[0].args[0]
    if _poly(inner, x).degree() != 1:
        raise NotApplicable(f"{op}: the inside of |.| in {R.src(node)!r} is not linear in {x}")
    t = sympy.Dummy("t")
    g = R.value(node).subs(sympy.Abs(R.value(inner)), t)
    if g.has(sympy.Symbol(x)) or not sympy.Poly(g, t).degree() == 1 or not sympy.Poly(g, t).LC() > 0:
        raise NotApplicable(f"{op}: {R.src(node)!r} is not c|l| + k with c > 0")
    return x, R.src(node), R.src(inner), node


def _walk(node):
    yield node
    for a in node.args:
        if isinstance(a, R.TR.Node):
            yield from _walk(a)


# ---------------------------------------------------------------- linear_max_icc (65.5)


def _lin_names(x: str) -> tuple:
    return fresh({x}, "f", "m")


def _linear_solveset(f, a, b) -> Prog:
    """The larger end value, `sympy.Max(f(a), f(b))`; its points on [a, b] by solveset."""
    x, body, _ = _linear("linear_max_icc", f, "max")
    _ends("linear_max_icc", a, b)
    fn, m = _lin_names(x)
    return Prog((f"{fn} = {body}", f"{m} = sympy.Max({fn}.subs({x}, {a.py}), {fn}.subs({x}, {b.py}))"),
                f"({m}, sympy.solveset(sympy.Eq({fn}, {m}), {x}, sympy.Interval({a.py}, {b.py})))")


def _linear_lambda(f, a, b) -> Prog:
    """f as a `sympy.Lambda`, called at the two ends; its points on [a, b] by solveset."""
    x, body, _ = _linear("linear_max_icc", f, "max")
    _ends("linear_max_icc", a, b)
    fn, m = _lin_names(x)
    return Prog((f"{fn} = sympy.Lambda({x}, {body})", f"{m} = sympy.Max({fn}({a.py}), {fn}({b.py}))"),
                f"({m}, sympy.solveset(sympy.Eq({fn}({x}), {m}), {x}, sympy.Interval({a.py}, {b.py})))")


def _linear_solve(f, a, b) -> Prog:
    """The larger end value; its point is the one solution of f = max (f is a line with a nonzero slope)."""
    x, body, _ = _linear("linear_max_icc", f, "max")
    _ends("linear_max_icc", a, b)
    fn, m = _lin_names(x)
    return Prog((f"{fn} = {body}", f"{m} = sympy.Max({fn}.subs({x}, {a.py}), {fn}.subs({x}, {b.py}))"),
                f"({m}, sympy.FiniteSet(*sympy.solve(sympy.Eq({fn}, {m}), {x})))")


def _argset(value, points) -> str:
    """The print of `(value, FiniteSet(points))`, as Python prints the tuple of the two sympy objects."""
    return str((sympy.Rational(value), sympy.FiniteSet(*points)))


def _fraction(v) -> Fraction:
    v = sympy.Rational(v)
    return Fraction(int(v.p), int(v.q))


def _linear_reference(f, a, b) -> str:
    """By another route: the slope and intercept as Fractions, the line evaluated at both ends, the larger kept."""
    x, node = _objective("linear_max_icc", f, "max")
    p = _poly(node, x)
    s, c = _fraction(p.coeff_monomial(sympy.Symbol(x))), _fraction(p.coeff_monomial(1))
    ends = [_fraction(a.atom.value), _fraction(b.atom.value)]
    vals = {e: s * e + c for e in ends}
    best = max(vals.values())
    return _argset(sympy.Rational(best.numerator, best.denominator),
                   [sympy.Rational(e.numerator, e.denominator) for e in ends if vals[e] == best])


def _signed_q(n: int) -> str:
    return f"{RENDER_MINUS}{abs(n)}" if n < 0 else str(n)


def _line_text(s: int, c: int) -> str:
    """A line as the 65.5/66.4 questions write it: `−5x−7`, `x+3`, `−x`, `4x`."""
    head = {1: "x", -1: f"{RENDER_MINUS}x"}.get(s, f"{_signed_q(s)}x")
    if c == 0:
        return head
    return f"{head}{'+' if c > 0 else RENDER_MINUS}{abs(c)}"


def _numerals(text: str) -> int:
    """How many numbers a question span writes (the transcriber's `nN` count over it)."""
    return len(re.findall(r"\d+", text))


def _linear_parity(rng: random.Random) -> Case:
    s = rng.choice([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6])
    c = rng.choice([v for v in range(-8, 9) if v != 0])
    lo = rng.randint(-6, 5)
    hi = rng.randint(lo + 1, 8)
    line, ends = _line_text(s, c), f"[{_signed_q(lo)},{_signed_q(hi)}]"
    form = rng.randrange(3)
    if form == 0:
        return Case(f"For ${ends}$, compute $\\max({line})$.", "linear_max_icc(m2, n1, n2)",
                    declare="functions=f pairs=interval")
    k = _numerals(line)
    refs = f"n{k + 1}, n{k + 2}"
    q = (f"Use monotonicity to find the maximum of ${line}$ on ${ends}$." if form == 1
         else f"Maximize $f(x)={line}$ on ${ends}$.")
    return Case(q, f"linear_max_icc(m1, {refs})", declare="functions=f pairs=interval")


@register
def linear_max_icc() -> Op:
    return Op(
        name="linear_max_icc",
        params=(("f", OBJECTIVE), ("a", END), ("b", END)),
        result_type=RESULT,
        python_emitters=(Emitter("Max(f(a), f(b)); solveset(Eq(f, m), x, Interval(a, b))", _linear_solveset),
                         Emitter("f = Lambda(x, e); Max(f(a), f(b)); solveset on Interval(a, b)", _linear_lambda),
                         Emitter("Max(f(a), f(b)); FiniteSet(*solve(Eq(f, m), x))", _linear_solve)),
        comparator="record",
        why="the maximum of a linear (monotone) function on a closed interval and the point that attains it: the "
            "larger of the two end values, `sympy.Max(f(a), f(b))`, then the points where f takes it; asked by "
            "`use monotonicity to find the maximum`, `maximize f(x) on [a, b]`, `compute max(e)` for [a, b]",
        words=("use monotonicity to find the maximum", "maximize f(x) on [a, b]", "compute max(e)"),
        parity=_linear_parity,
        reference=_linear_reference,
        module="optimization",
    )


# ---------------------------------------------------------------- quadratic_min_icc (66.3)


def _quad_names(x: str) -> tuple:
    return fresh({x}, "f", "p", "m")


def _clamp_min_max(f, a, b) -> Prog:
    """The stationary point s (f' = 0) projected onto [a, b]: `Min(Max(s, a), b)`; the minimum is f there."""
    x, body, _ = _convex_quadratic("quadratic_min_icc", f)
    _ends("quadratic_min_icc", a, b)
    fn, p, _ = _quad_names(x)
    return Prog((f"{fn} = {body}",
                 f"{p} = sympy.Min(sympy.Max(sympy.solve(sympy.diff({fn}, {x}), {x})[0], {a.py}), {b.py})"),
                f"({fn}.subs({x}, {p}), sympy.FiniteSet({p}))")


def _clamp_max_min(f, a, b) -> Prog:
    """The same projection written `Max(a, Min(s, b))`, with s from the equation f' = 0."""
    x, body, _ = _convex_quadratic("quadratic_min_icc", f)
    _ends("quadratic_min_icc", a, b)
    fn, p, _ = _quad_names(x)
    return Prog((f"{fn} = {body}",
                 f"{p} = sympy.Max({a.py}, sympy.Min(sympy.solve(sympy.Eq(sympy.diff({fn}, {x}), 0), {x})[0], {b.py}))"),
                f"({fn}.subs({x}, {p}), sympy.FiniteSet({p}))")


def _clamp_solveset(f, a, b) -> Prog:
    """The minimum at the projected stationary point; the points of [a, b] where f takes it, by solveset."""
    x, body, _ = _convex_quadratic("quadratic_min_icc", f)
    _ends("quadratic_min_icc", a, b)
    fn, _, m = _quad_names(x)
    return Prog((f"{fn} = {body}",
                 f"{m} = {fn}.subs({x}, sympy.Min(sympy.Max(sympy.solve(sympy.diff({fn}, {x}), {x})[0], {a.py}), {b.py}))"),
                f"({m}, sympy.solveset(sympy.Eq({fn}, {m}), {x}, sympy.Interval({a.py}, {b.py})))")


def _quad_reference(f, a, b) -> str:
    """By another route: the candidates are the two ends and the vertex -B/(2A) when it lies inside; the least
    value among them, by Fraction arithmetic on the coefficients."""
    x, node = _objective("quadratic_min_icc", f, "min")
    p = _poly(node, x)
    X = sympy.Symbol(x)
    A, B, C = (_fraction(p.coeff_monomial(m)) for m in (X ** 2, X, 1))
    lo, hi = _fraction(a.atom.value), _fraction(b.atom.value)
    v = -B / (2 * A)
    cands = [lo, hi] + ([v] if lo < v < hi else [])
    vals = {c: A * c * c + B * c + C for c in cands}
    best = min(vals.values())
    return _argset(sympy.Rational(best.numerator, best.denominator),
                   [sympy.Rational(c.numerator, c.denominator) for c in cands if vals[c] == best])


def _quad_parity(rng: random.Random) -> Case:
    h = rng.choice([v for v in range(-8, 9) if v != 0])  # (x - h)^2: the stationary point is h
    width = rng.randint(1, 6)
    if rng.random() < 0.5:  # the interval right of the stationary point, or left of it (the lane: none inside)
        lo = h + rng.randint(1, 6)
        hi = lo + width
    else:
        hi = h - rng.randint(1, 6)
        lo = hi - width
    sq = f"(x{RENDER_MINUS if h > 0 else '+'}{abs(h)})^2"
    ends = f"[{_signed_q(lo)},{_signed_q(hi)}]"
    q = (f"Minimize $f(x)={sq}$ on ${ends}$ using first{RENDER_MINUS}order gates." if rng.random() < 0.6
         else f"For convex ${sq}$ on ${ends}$, find the global minimum.")
    return Case(q, "quadratic_min_icc(m1, n3, n4)", declare="functions=f")


@register
def quadratic_min_icc() -> Op:
    return Op(
        name="quadratic_min_icc",
        params=(("f", OBJECTIVE), ("a", END), ("b", END)),
        result_type=RESULT,
        python_emitters=(Emitter("p = Min(Max(solve(diff(f, x), x)[0], a), b); (f(p), {p})", _clamp_min_max),
                         Emitter("p = Max(a, Min(solve(Eq(diff(f, x), 0), x)[0], b)); (f(p), {p})", _clamp_max_min),
                         Emitter("m = f(Min(Max(s, a), b)); solveset(Eq(f, m), x, Interval(a, b))", _clamp_solveset)),
        comparator="record",
        why="the minimum of a convex quadratic on a closed interval and its point by the first-order gate: the "
            "stationary point of f' = 0 projected onto [a, b] with `sympy.Max` and `sympy.Min` (an end when the "
            "stationary point lies outside); asked by `minimize f(x) on [a, b] using first-order gates`, "
            "`for convex f on [a, b], find the global minimum`",
        words=("minimize f(x) on [a, b] using first-order gates", "for convex f on [a, b], find the global minimum"),
        parity=_quad_parity,
        reference=_quad_reference,
        module="optimization",
    )


# ---------------------------------------------------------------- max_affine_min_range (66.4)


def _affine_crossing(f) -> Prog:
    """The least value of max(l1, l2) is at the crossing l1 = l2 (the subgradient 0 lies between the slopes)."""
    x, body, l1, l2, _ = _max_affine("max_affine_min_range", f)
    (x0,) = fresh({x}, "x0")
    return Prog((f"{x0} = sympy.solve(sympy.Eq({l1}, {l2}), {x})[0]",),
                f"(({body}).subs({x}, {x0}), sympy.FiniteSet({x0}))")


def _affine_level(f) -> Prog:
    """f at the crossing is the minimum; the points where f equals it, over the reals, by solveset."""
    x, body, l1, l2, _ = _max_affine("max_affine_min_range", f)
    fn, m = fresh({x}, "f", "m")
    return Prog((f"{fn} = {body}", f"{m} = {fn}.subs({x}, sympy.solve(sympy.Eq({l1}, {l2}), {x})[0])"),
                f"({m}, sympy.solveset(sympy.Eq({fn}, {m}), {x}, sympy.S.Reals))")


def _affine_sublevel(f) -> Prog:
    """The minimum at the crossing; its points are the sublevel set f <= min (no point lies below it)."""
    x, body, l1, l2, _ = _max_affine("max_affine_min_range", f)
    fn, m = fresh({x}, "f", "m")
    return Prog((f"{fn} = {body}", f"{m} = {fn}.subs({x}, sympy.solve(sympy.Eq({l1}, {l2}), {x})[0])"),
                f"({m}, sympy.solveset({fn} <= {m}, {x}, sympy.S.Reals))")


def _affine_reference(f) -> str:
    """By another route: the two lines' slopes and intercepts as Fractions, the crossing (b2 - b1) / (s1 - s2)."""
    x, node = _objective("max_affine_min_range", f, None)
    X = sympy.Symbol(x)
    (s1, b1), (s2, b2) = ((_fraction(p.coeff_monomial(X)), _fraction(p.coeff_monomial(1)))
                          for p in (_poly(a, x) for a in node.args))
    c = (b2 - b1) / (s1 - s2)
    v = s1 * c + b1
    return _argset(sympy.Rational(v.numerator, v.denominator), [sympy.Rational(c.numerator, c.denominator)])


def _affine_parity(rng: random.Random) -> Case:
    b1, b2 = rng.randint(-6, 6), rng.randint(-6, 6)
    span = f"\\max({_line_text(1, b1)},{_line_text(-1, b2)})"
    q = rng.choice([f"Use the max{RENDER_MINUS}affine subgradient gate for ${span}$.",
                    f"Find the global minimum of ${span}$ exactly.",
                    f"Minimize $f(x)={span}$ using subgradients."])
    return Case(q, "max_affine_min_range(m1)", declare="functions=f")


@register
def max_affine_min_range() -> Op:
    return Op(
        name="max_affine_min_range",
        params=(("f", OBJECTIVE),),
        result_type=RESULT,
        python_emitters=(Emitter("x0 = solve(Eq(l1, l2), x)[0]; (Max(l1, l2)(x0), {x0})", _affine_crossing),
                         Emitter("m = f(crossing); solveset(Eq(f, m), x, Reals)", _affine_level),
                         Emitter("m = f(crossing); solveset(f <= m, x, Reals)", _affine_sublevel)),
        comparator="record",
        why="the least value over the reals of the maximum of two lines of opposite slopes, `sympy.Max(l1, l2)`, "
            "and its point: the crossing l1 = l2, where 0 is a subgradient; asked by `the max-affine subgradient "
            "gate`, `find the global minimum of max(l1, l2)`, `minimize f(x) using subgradients`",
        words=("the max-affine subgradient gate", "find the global minimum of max(l1, l2)",
               "minimize f(x) using subgradients"),
        parity=_affine_parity,
        reference=_affine_reference,
        module="optimization",
    )


# ---------------------------------------------------------------- abs_min_range (66.4)


def _abs_kink(f) -> Prog:
    """The least value of c|l| + k (c > 0) is at the kink l = 0, the one point where 0 is a subgradient."""
    x, body, inner, _ = _abs_parts("abs_min_range", f)
    (x0,) = fresh({x}, "x0")
    return Prog((f"{x0} = sympy.solve({inner}, {x})[0]",), f"(({body}).subs({x}, {x0}), sympy.FiniteSet({x0}))")


def _abs_level(f) -> Prog:
    """f at the kink is the minimum; the points where f equals it, over the reals, by solveset."""
    x, body, inner, _ = _abs_parts("abs_min_range", f)
    fn, m = fresh({x}, "f", "m")
    return Prog((f"{fn} = {body}", f"{m} = {fn}.subs({x}, sympy.solve({inner}, {x})[0])"),
                f"({m}, sympy.solveset(sympy.Eq({fn}, {m}), {x}, sympy.S.Reals))")


def _abs_sublevel(f) -> Prog:
    """The minimum at the kink; its points are the sublevel set f <= min."""
    x, body, inner, _ = _abs_parts("abs_min_range", f)
    fn, m = fresh({x}, "f", "m")
    return Prog((f"{fn} = {body}", f"{m} = {fn}.subs({x}, sympy.solve({inner}, {x})[0])"),
                f"({m}, sympy.solveset({fn} <= {m}, {x}, sympy.S.Reals))")


def _abs_reference(f) -> str:
    """By another route: with |l| replaced by a fresh t, f is c t + k; the least value is k, where l = 0
    (l = s x + d, so x = -d / s), from the coefficients as Fractions."""
    x, node = _objective("abs_min_range", f, None)
    inner = next(n for n in _walk(node) if n.kind == "abs").args[0]
    X, t = sympy.Symbol(x), sympy.Dummy("t")
    lp = _poly(inner, x)
    s, d = _fraction(lp.coeff_monomial(X)), _fraction(lp.coeff_monomial(1))
    k = _fraction(sympy.Poly(R.value(node).subs(sympy.Abs(R.value(inner)), t), t).coeff_monomial(1))
    c = -d / s
    return _argset(sympy.Rational(k.numerator, k.denominator), [sympy.Rational(c.numerator, c.denominator)])


def _abs_parity(rng: random.Random) -> Case:
    c, a = rng.randint(1, 6), rng.choice([0] + [v for v in range(-7, 8) if v != 0])
    k = rng.choice([0] + [v for v in range(-7, 8) if v != 0])
    inner = "x" if a == 0 else f"x{RENDER_MINUS if a > 0 else '+'}{abs(a)}"
    body = f"{'' if c == 1 else c}|{inner}|" + ("" if k == 0 else f"{'+' if k > 0 else RENDER_MINUS}{abs(k)}")
    q = rng.choice([f"Minimize $f(x)={body}$ using subgradients.", f"Use a subgradient gate to optimize ${body}$.",
                    f"Find the global minimum of ${body}$ exactly."])
    return Case(q, "abs_min_range(m1)", declare="functions=f")


@register
def abs_min_range() -> Op:
    return Op(
        name="abs_min_range",
        params=(("f", OBJECTIVE),),
        result_type=RESULT,
        python_emitters=(Emitter("x0 = solve(l, x)[0]; (f(x0), {x0})", _abs_kink),
                         Emitter("m = f(kink); solveset(Eq(f, m), x, Reals)", _abs_level),
                         Emitter("m = f(kink); solveset(f <= m, x, Reals)", _abs_sublevel)),
        comparator="record",
        why="the least value over the reals of c|l| + k with c > 0 and its point: the kink l = 0, the one point "
            "where 0 is a subgradient; asked by `minimize f(x) using subgradients`, `a subgradient gate`, "
            "`find the global minimum of c|x - a| + k`",
        words=("minimize f(x) using subgradients", "a subgradient gate", "find the global minimum of c|x - a| + k"),
        parity=_abs_parity,
        reference=_abs_reference,
        module="optimization",
    )
