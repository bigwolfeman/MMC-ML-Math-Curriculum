"""Algebra ops (Spec 03 §3.3, task T-302; design: op-table.md §2.1).

The op table designs twenty ops here; this module registers twenty-two. It
differs from the table in three places (S3-3A notes in op-table §2.1; W-56):
`vieta_shift` is `vieta_transform`, because the 6.19.2 lane also squares and
inverts the roots; and `domain` answers the 6.17.3 `domain restriction`
questions, whose answer (`x ≠ 999`) is the reals minus the singularities; and
`compose_at` (T-602, W-56) answers 6.14.1 `f(g(a))` with two stated definitions. Each
emitter is the program a careful engineer writes for the question, from the
typed atoms only (registry.py). The compiler applies the canonical print.

    expand, factor, cancel, divide, simplify, rationalize      one expression
    line_relation, line_point_slope                            lines (band 5.10)
    critical_x, vertex, y_intercept, function_range            a quadratic `q(x) = ...` (6.17.1)
    vertical_asymptotes, domain, horizontal_asymptote, hole    a rational `r(x) = ...` (6.17.3)
    poly_from_roots, vieta_transform                           roots and coefficients (6.19.2)
    compose_at                                                 a composition at a number (6.14.1)
    series_coeff                                               a series coefficient (15.14)
    matmul, rref                                               matrices (32.4, 32.6)

A rewrite op (expand, factor, cancel, simplify, rationalize) is not applicable
when sympy's construction of the question's expression already is the result:
the call would do no work (DESIGN-GUIDE N-5, N-28). Such a question is the
`evaluate` op's (module `arith`).

Emitters the op table lists that are not registered, and why:
- `(e).expand()`, `(e).factor()`, `prod(...).expand()`: the API manifest does
  not keep the members `.expand` and `.factor` (L94 would refuse every program).
- matmul through `.tolist()` and `.shape`: not kept either. Both matrix ops
  print the `Matrix` as sympy prints it, which the `matrix` comparator reads.
- matmul by rows and columns in plain Python: it prints a list, the sympy
  emitters print a `Matrix`; one op prints one form.
- matmul's reject branch (`... if A.cols == B.rows else 'rejected:...'`): the
  question states both matrices, so every filled program has one dead branch
  (DESIGN-GUIDE N-35), and the reject label is a generator string the question
  never states. Matrices whose shapes do not chain are not this op's question.
"""
from __future__ import annotations

import ast
import random

import sympy

from olympiad_data.core.text_norm import RENDER_MINUS as _MINUS
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops.registry import Emitter, NotApplicable, Op, Prog, T, register


# ---------------------------------------------------------------- shared helpers


def _rewrite(call: str, e: R.Arg, fn) -> Prog:
    """`sympy.<call>(e)`, not applicable when the call returns its argument
    unchanged: sympy already built the result, so the call does no work (N-5, N-28)."""
    v = e.atom.value
    if fn(v) == v:
        raise NotApplicable(f"sympy builds {v} already in the form `{call}` returns: a no-op call (N-5, N-28)")
    return Prog((), f"sympy.{call}({e.py})")


def _quotient(e: R.Arg) -> tuple:
    """(numerator, denominator) nodes of a span written `p/d`."""
    n = e.node
    if n.kind != "div":
        raise NotApplicable(f"not a quotient: {n.kind}")
    return n.args


_LETTERS = "xymntabkpw"


# ---------------------------------------------------------------- expand


def _expand_call(e) -> Prog:
    return _rewrite("expand", e, sympy.expand)


def _expand_multinomial(e) -> Prog:
    """`sympy.expand_multinomial` expands a power of a sum; the question writes one."""
    n = e.node
    if n.kind != "pow" or n.args[0].kind not in {"add", "sub"} or n.args[1].kind != "int":
        raise NotApplicable("not a power of a sum with a whole-number exponent")
    return _rewrite("expand_multinomial", e, sympy.expand_multinomial)


def _expand_reference(e) -> str:
    return str(sympy.expand(e.atom.value))


def _linear(rng: random.Random, v: str) -> str:
    """One linear factor as a question writes it: `3x − 2`, `x + 1/4`, `−x + 0.5`."""
    a = rng.choice(["", "", "−", "2", "3", "−4", "10", "1/2", "0.5"])
    b = rng.choice(["1", "2", "3", "7", "9", "12", "100", "1/3", "3/4", "0.25", "2.5"])
    sign = rng.choice(["+", "−"])
    return f"{a}{v} {sign} {b}"


def _expand_parity(rng: random.Random) -> tuple:
    v = rng.choice(_LETTERS)
    kind = rng.randrange(5)
    if kind == 0:
        span = f"({_linear(rng, v)})({_linear(rng, v)})"
    elif kind == 1:
        span = f"({_linear(rng, v)})^{rng.choice([2, 3])}"
    elif kind == 2:
        span = f"{rng.choice(['2', '−3', '99'])}{v}({v}^2 {rng.choice(['+', '−'])} {rng.choice([1, 9, 10])}{v} + {rng.choice([1, 7])})"
    elif kind == 3:
        span = f"({_linear(rng, v)})({v}^2 {rng.choice(['+', '−'])} {rng.choice([1, 4, 6])})"
    else:
        span = f"{rng.choice(['10', '−2', ''])}{v}^2({_MINUS}{v}^3 + {v})"
    return R.Case(f"Expand ${span}$.", "expand(m1)", declare="functions=none")


@register
def expand() -> Op:
    return Op(
        name="expand",
        params=(("e", T("Expr")),),
        result_type=T("Expr"),
        python_emitters=(Emitter("sympy.expand(e)", _expand_call),
                         Emitter("sympy.expand_multinomial(e)", _expand_multinomial)),
        comparator="expr",
        why="multiply out a product or a power of polynomials into a sum of monomials; asked by "
            "`expand`, `multiply out`, `distribute and combine`, `standard polynomial form`, `simplify` or "
            "`write in simplest form` over a product",
        words=("expand", "multiply out", "distribute and combine", "standard polynomial form", "simplify",
               "simplest form"),
        parity=_expand_parity,
        reference=_expand_reference,
        module="algebra",
    )


# ---------------------------------------------------------------- factor


def _factor_call(e) -> Prog:
    return _rewrite("factor", e, sympy.factor)


def _factor_parity(rng: random.Random) -> tuple:
    v = rng.choice(_LETTERS)
    r, s = rng.randint(-12, 12), rng.randint(-12, 12)
    kind = rng.randrange(5)
    if kind == 0:  # a monic trinomial from two integer roots
        coeffs = [1, -(r + s), r * s]
    elif kind == 1:  # a gcf times a linear factor
        g = rng.randint(2, 9)
        coeffs = [g * rng.randint(2, 30), -g * rng.randint(1, 20), 0]
    elif kind == 2:  # a difference of squares
        coeffs = [rng.randint(1, 5) ** 2, 0, -rng.randint(1, 30) ** 2]
    elif kind == 3:  # a sum or a difference of cubes
        coeffs = [1, 0, 0, rng.choice([1, -1]) * rng.randint(2, 12) ** 3]
    else:  # a leading coefficient: (a v + b)(v + s)
        a, b = rng.randint(2, 6), rng.choice([k for k in range(-9, 10) if k])
        coeffs = [a, a * s + b, b * s]
    return f"Factor the polynomial ${R.poly_text(v, coeffs)}$.", "factor(m1)"


@register
def factor() -> Op:
    return Op(
        name="factor",
        params=(("e", T("Expr")),),
        result_type=T("Expr"),
        python_emitters=(Emitter("sympy.factor(e)", _factor_call),),
        comparator="expr",
        why="write a polynomial as a product of irreducible factors over the rationals; asked by "
            "`factor`, `factorise` or `factor completely`",
        words=("factor", "factorise"),
        parity=_factor_parity,
        reference=lambda e: str(sympy.factor(e.atom.value)),
        module="algebra",
    )


# ---------------------------------------------------------------- cancel


def _cancel_call(e) -> Prog:
    return _rewrite("cancel", e, sympy.cancel)


def _cancel_parity(rng: random.Random) -> tuple:
    kind = rng.randrange(4)
    v = "x"
    r, s = rng.randint(-12, 12), rng.choice([k for k in range(-12, 13) if k != 0])
    if kind == 0:  # a trinomial over one of its factors
        span = f"\\frac{{x^2{R.plus_term(-(r + s))}x{R.plus_term(r * s)}}}{{x{R.plus_term(-s)}}}"
    elif kind == 1:  # same denominator, a sum of two fractions
        a, b, c, d = rng.randint(1, 9), rng.randint(-9, 9), rng.randint(1, 9), rng.randint(-9, 9)
        den = f"x{R.plus_term(s)}"
        span = f"\\frac{{{a}x{R.plus_term(b)}}}{{{den}}} + \\frac{{{c}x{R.plus_term(d)}}}{{{den}}}"
    elif kind == 2:  # two fractions over different linear denominators
        a, c = rng.choice([k for k in range(-9, 10) if k]), rng.choice([k for k in range(-9, 10) if k])
        t = r if r != s else r + 1
        op = rng.choice(["+", _MINUS])
        span = f"\\frac{{{R.signed(a)}}}{{x{R.plus_term(s)}}} {op} \\frac{{{R.signed(c)}}}{{x{R.plus_term(t)}}}"
    else:  # a sum or difference of cubes over its linear factor
        k = rng.randint(2, 12)
        sign = rng.choice([1, -1])
        span = f"({v}^3 {'+' if sign > 0 else _MINUS} {k ** 3})/({v} {'+' if sign > 0 else _MINUS} {k})"
    return f"Write in lowest terms ${span}$.", "cancel(m1)"


@register
def cancel() -> Op:
    return Op(
        name="cancel",
        params=(("e", T("Expr")),),
        result_type=T("Expr"),
        python_emitters=(Emitter("sympy.cancel(e)", _cancel_call),),
        comparator="expr",
        why="a rational expression in lowest terms, one numerator over one denominator with no common factor; "
            "asked by `lowest terms`, `simplest form`, `remove the removable factor`, `combine` over fractions. "
            "One shape: simplify is not cancel (op-table C-1), factor prints a factored form, cancel(together(e)) "
            "is a wrapper",
        words=("lowest terms", "simplest form", "remove the removable factor", "combine"),
        parity=_cancel_parity,
        reference=lambda e: str(sympy.cancel(e.atom.value)),
        module="algebra",
    )


# ---------------------------------------------------------------- divide


def _divide_div(e) -> Prog:
    p, d = _quotient(e)
    dn, q, r = R.fresh(R.letters(e.node), "d", "q", "r")
    return Prog((f"{dn} = {R.src(d)}", f"{q}, {r} = sympy.div({R.src(p)}, {dn})"), f"{q} + {r} / {dn}")


def _divide_quo_rem(e) -> Prog:
    p, d = _quotient(e)
    pn, dn = R.fresh(R.letters(e.node), "p", "d")
    return Prog((f"{pn} = {R.src(p)}", f"{dn} = {R.src(d)}"), f"sympy.quo({pn}, {dn}) + sympy.rem({pn}, {dn}) / {dn}")


def _divide_apart(e) -> Prog:
    """apart splits a proper fraction over a linear divisor into the remainder term;
    over a quadratic divisor it splits further, which is another answer."""
    _, d = _quotient(e)
    vs = R.letters(d)
    if len(vs) != 1 or sympy.degree(R.value(d), sympy.Symbol(vs[0])) != 1:
        raise NotApplicable("the divisor is not linear in one letter")
    return Prog((), f"sympy.apart({e.py}, {vs[0]})")


def _divide_reference(e) -> str:
    p, d = (R.value(x) for x in _quotient(e))
    q, r = sympy.div(p, d)
    return str(q + r / d)


def _divide_parity(rng: random.Random) -> tuple:
    v = rng.choice("xyt")
    deg = rng.randint(2, 4)
    if rng.random() < 0.5:
        d = [1, rng.choice([k for k in range(-12, 13) if k])]
    else:
        d = [1, rng.randint(-12, 12), rng.choice([k for k in range(-12, 13) if k])]
        deg = max(deg, 3)
    p = [rng.choice([1, 2, 3, 10, -1])] + [rng.randint(-12, 12) for _ in range(deg)]
    return f"{rng.choice(['Compute', 'Evaluate', 'Find the value of'])} $({R.poly_text(v, p)})/({R.poly_text(v, d)})$.", "divide(m1)"


@register
def divide() -> Op:
    return Op(
        name="divide",
        params=(("e", T("Expr")),),
        result_type=T("Expr"),
        python_emitters=(Emitter("q, r = sympy.div(p, d); q + r / d", _divide_div),
                         Emitter("sympy.quo(p, d) + sympy.rem(p, d) / d", _divide_quo_rem),
                         Emitter("sympy.apart(e, x) (linear divisor)", _divide_apart)),
        comparator="expr",
        why="polynomial long division: the quotient plus the remainder over the divisor; asked by "
            "`compute`, `evaluate`, `find the value of` a polynomial over a polynomial",
        words=("compute", "evaluate", "find the value of"),
        parity=_divide_parity,
        reference=_divide_reference,
        module="algebra",
    )


# ---------------------------------------------------------------- simplify, rationalize


def _simplify_call(e) -> Prog:
    return _rewrite("simplify", e, sympy.simplify)


def _simplify_parity(rng: random.Random) -> tuple:
    while True:  # a quotient sympy leaves as it is: the base is no power of b and b no power of the base
        b, base, k = rng.randint(2, 9), rng.randint(2, 12), rng.randint(2, 6)
        if not (sympy.log(b ** k, base) / sympy.log(b, base)).is_Integer:
            break
    return f"Simplify change-of-base $\\frac{{\\log_{{{base}}}{b ** k}}}{{\\log_{{{base}}}{b}}}$", "simplify(m1)"


@register
def simplify() -> Op:
    return Op(
        name="simplify",
        params=(("e", T("Expr")),),
        result_type=T("Expr"),
        python_emitters=(Emitter("sympy.simplify(e)", _simplify_call),),
        comparator="expr",
        why="put in simplest form an expression sympy does not evaluate by itself (a quotient of logs of one "
            "base); asked by `simplify` a `change-of-base` quotient",
        words=("simplify", "change-of-base"),
        parity=_simplify_parity,
        reference=lambda e: str(sympy.simplify(e.atom.value)),
        module="algebra",
    )


def _radsimp_call(e) -> Prog:
    return _rewrite("radsimp", e, sympy.radsimp)


def _rationalize_parity(rng: random.Random) -> tuple:
    a = rng.randint(2, 12)
    s = rng.choice([k for k in range(2, 80) if int(k ** 0.5) ** 2 != k and k != a * a])
    return f"Rationalize conjugate-denominator $\\frac{{{rng.randint(1, 40)}}}{{{a} + \\sqrt{{{s}}}}}$", "rationalize(m1)"


@register
def rationalize() -> Op:
    return Op(
        name="rationalize",
        params=(("e", T("Expr")),),
        result_type=T("Expr"),
        python_emitters=(Emitter("sympy.radsimp(e)", _radsimp_call),),
        comparator="expr",
        why="clear a binomial radical from a denominator (sympy keeps it; a monomial radical it rationalizes when "
            "it builds the value); asked by `rationalize` the `denominator`. One shape: the conjugate by hand "
            "prints a distributed form, radsimp prints one fraction",
        words=("rationalize", "denominator"),
        parity=_rationalize_parity,
        reference=lambda e: str(sympy.radsimp(e.atom.value)),
        module="algebra",
    )


# ---------------------------------------------------------------- lines (5.10)


def _slope_parts(a, b) -> tuple:
    """(right side 1, right side 2, x): two lines written `y = ...` in one pair of letters."""
    (l1, r1), (l2, r2) = a.node.args, b.node.args
    if a.node.kind != "rel" or b.node.kind != "rel" or l1.kind != "sym" or l2.kind != "sym" or l1.text != l2.text:
        raise NotApplicable("the lines are not both written `y = ...` in one letter")
    xs = [v for v in dict.fromkeys(R.letters(r1) + R.letters(r2)) if v != l1.text]
    if len(xs) != 1:
        raise NotApplicable(f"the right sides name {len(xs)} letters besides {l1.text}")
    return r1, r2, xs[0]


_CLASSIFY = "'parallel' if {m1} == {m2} else 'perpendicular' if {m1} * {m2} == -1 else 'neither'"


def _lines(a, b, how) -> Prog:
    r1, r2, x = _slope_parts(a, b)
    m1, m2 = R.fresh(R.letters(a.node) + R.letters(b.node), "m1", "m2")
    return Prog((f"{m1} = {how(R.src(r1), x)}", f"{m2} = {how(R.src(r2), x)}"), _CLASSIFY.format(m1=m1, m2=m2))


def _lines_diff(a, b) -> Prog:
    return _lines(a, b, lambda rhs, x: f"sympy.diff({rhs}, {x})")


def _both_hold(a, b) -> str:
    """The `.coeff` and `LC` slopes need the letter in both right sides AFTER evaluation: `0Y − 1` names Y,
    but its value is -1, whose LC is -1 (1,000-input parity caught LC calling it parallel to a slope of -1)."""
    r1, r2, x = _slope_parts(a, b)
    if any(sympy.degree(R.value(r), sympy.Symbol(x)) != 1 for r in (r1, r2)):
        raise NotApplicable("a right side is constant in the letter; its slope is not a coefficient of the letter")
    return x


def _lines_coeff(a, b) -> Prog:
    _both_hold(a, b)
    return _lines(a, b, lambda rhs, x: R.expr(f"({rhs}).coeff({x})"))


def _lines_lc(a, b) -> Prog:
    _both_hold(a, b)
    return _lines(a, b, lambda rhs, x: f"sympy.LC({rhs}, {x})")


def _line_reference(a, b) -> str:
    r1, r2, x = _slope_parts(a, b)
    s1, s2 = (sympy.diff(R.value(r), sympy.Symbol(x)) for r in (r1, r2))
    return "parallel" if s1 == s2 else "perpendicular" if s1 * s2 == -1 else "neither"


def _slope_text(rng: random.Random) -> tuple:
    p, q = rng.randint(1, 6), rng.randint(1, 6)
    sign = rng.choice([1, -1])
    return sympy.Rational(sign * p, q)


def _line_text(m, y: str, x: str, b: int) -> str:
    if m == 1:
        mx = x
    elif m == -1:
        mx = f"{_MINUS}{x}"
    else:
        mx = f"{_MINUS if m < 0 else ''}{abs(m.p)}{'/' + str(m.q) if m.q != 1 else ''}{x}"
    return f"{y} = {mx}{R.plus_term(b)}" if b else f"{y} = {mx}"


def _line_parity(rng: random.Random) -> tuple:
    y, x = rng.sample("yYkmρWQJx", 2)
    m1 = _slope_text(rng)
    kind = rng.randrange(3)
    m2 = m1 if kind == 0 else (-1 / m1 if kind == 1 else m1 + rng.choice([1, 2, sympy.Rational(1, 3)]))
    b1, b2 = rng.randint(-9, 9), rng.randint(-9, 9)
    if kind == 0 and b1 == b2:
        b2 += 1
    return (f"Classify the pair ${_line_text(m1, y, x, b1)}$ and ${_line_text(m2, y, x, b2)}$ as parallel, "
            "perpendicular, or neither?", "line_relation(m1, m2)")


@register
def line_relation() -> Op:
    return Op(
        name="line_relation",
        params=(("a", T("Eq")), ("b", T("Eq"))),
        result_type=T("Label"),
        python_emitters=(Emitter("slopes by sympy.diff", _lines_diff),
                         Emitter("slopes by .coeff", _lines_coeff),
                         Emitter("slopes by sympy.LC", _lines_lc)),
        comparator="label",
        why="classify two lines by their slopes: equal slopes are `parallel`, slopes whose product is -1 "
            "`perpendicular`, else `neither`; asked by `classify` or the `relationship` of two lines",
        words=("parallel", "perpendicular", "neither", "classify", "relationship"),
        parity=_line_parity,
        reference=_line_reference,
        module="algebra",
    )


def _point(point) -> tuple:
    """The (x0, y0) nodes of a point span."""
    n = point.node
    if n.kind != "tuple" or len(n.args) != 2:
        raise NotApplicable("the point is not a pair (x0, y0)")
    return n.args


def _point_slope(point, slope, y, x, rhs) -> Prog:
    """The data line `x0, y0, m = <point>, <slope>`, then the line through it."""
    (px, py_), m = _point(point), slope.py
    x0, y0, mm = R.fresh({y.atom.name, x.atom.name}, "x0", "y0", "m")
    data = f"{x0}, {y0}, {mm} = {R.src(px)}, {R.src(py_)}, {m}"
    return Prog((data,), rhs(x0, y0, mm, y.atom.name, x.atom.name))


def _ps_formula(point, slope, y, x) -> Prog:
    return _point_slope(point, slope, y, x, lambda x0, y0, m, Y, X: f"sympy.Eq({Y}, {m} * ({X} - {x0}) + {y0})")


def _ps_solve(point, slope, y, x) -> Prog:
    return _point_slope(point, slope, y, x,
                        lambda x0, y0, m, Y, X: f"sympy.Eq({Y}, sympy.solve(sympy.Eq({Y} - {y0}, {m} * ({X} - {x0})), {Y})[0])")


def _ps_intercept(point, slope, y, x) -> Prog:
    return _point_slope(point, slope, y, x, lambda x0, y0, m, Y, X: f"sympy.Eq({Y}, {m} * {X} + {y0} - {m} * {x0})")


def _ps_reference(point, slope, y, x) -> str:
    px, py_ = _point(point)
    Y, X = sympy.Symbol(y.atom.name), sympy.Symbol(x.atom.name)
    m = slope.atom.value
    return str(sympy.Eq(Y, m * (X - R.value(px)) + R.value(py_)))


def _ps_parity(rng: random.Random) -> tuple:
    y, x = rng.sample("PWEkpτxoh", 2)
    m = _slope_text(rng)
    mtext = (f"{_MINUS}" if m < 0 else "") + (str(abs(m.p)) + (f"/{m.q}" if m.q != 1 else ""))
    x0, y0 = rng.randint(-12, 12), rng.randint(-30, 30)
    return R.Case(f"Write the equation through $({R.signed(x0)}, {R.signed(y0)})$ using slope ${mtext}$ expressing "
            f"${y}$ in terms of ${x}$?", "line_point_slope(m1, m2, v1, v2)", declare="pairs=tuple")


@register
def line_point_slope() -> Op:
    return Op(
        name="line_point_slope",
        params=(("point", T("Seq")), ("slope", T("Expr")), ("y", T("Symbol")), ("x", T("Symbol"))),
        result_type=T("Eq"),
        python_emitters=(Emitter("Eq(y, m (x - x0) + y0)", _ps_formula),
                         Emitter("solve y - y0 = m (x - x0) for y", _ps_solve),
                         Emitter("Eq(y, m x + (y0 - m x0)): the intercept", _ps_intercept)),
        comparator="lexpr",
        why="the line `through` a point with a given `slope`, y - y0 = m (x - x0), written as y `in terms of` x",
        words=("through", "slope", "in terms of"),
        parity=_ps_parity,
        reference=_ps_reference,
        module="algebra",
    )


# ---------------------------------------------------------------- a quadratic q(x) = ... (6.17.1)


def _critical_solve(f) -> Prog:
    _, x, body = f.function()
    return Prog((), f"sympy.solve(sympy.diff({R.src(body)}, {x}), {x})[0]")


def _critical_solve_eq(f) -> Prog:
    _, x, body = f.function()
    return Prog((), f"sympy.solve(sympy.Eq(sympy.diff({R.src(body)}, {x}), 0), {x})[0]")


def _quadratic(f) -> tuple:
    """(x symbol, body value) of a quadratic `q(x) = ...`."""
    _, x, body = f.function()
    X = sympy.Symbol(x)
    v = R.value(body)
    if sympy.degree(v, X) != 2:
        raise NotApplicable("the function is not a quadratic")
    return X, v


def _quadratic_text(rng: random.Random, name: str = "q") -> str:
    """`q(x) = a(x − h)² + k` or `q(x) = ax² + bx + c`, numbers as 6.17.1 writes them."""
    a = rng.choice([1, -1, 2, -2, 3, -4, 7, -9, 10, 12])
    h = rng.choice([0, 1, -1, 10, -10, 99, -99, 100, 999, -1000])
    k = rng.choice([0, 1, -1, 26, -28, 100, -101, 1001, 10000, -1000000])
    lead = "" if a == 1 else (_MINUS if a == -1 else R.signed(a))
    if rng.random() < 0.5 and h:
        inner = f"(x{R.plus_term(-h)})²"
        tail = "" if k == 0 else f" {'+' if k > 0 else _MINUS} {R.signed(abs(k))}"
        return f"{name}(x) = {lead}{inner}{tail}"
    b, c = -2 * a * h, a * h * h + k
    text = f"{name}(x) = {lead}x²"
    if b:
        text += f" {'+' if b > 0 else _MINUS} {R.signed(abs(b))}x"
    if c:
        text += f" {'+' if c > 0 else _MINUS} {R.signed(abs(c))}"
    return text


def _feature_parity(words: str, op: str):
    def parity(rng: random.Random) -> tuple:
        return R.Case(f"Find the {words} of ${_quadratic_text(rng)}$?", f"{op}(m1)", declare="functions=all")
    return parity


@register
def critical_x() -> Op:
    return Op(
        name="critical_x",
        params=(("f", T("Eq")),),
        result_type=T("Expr"),
        python_emitters=(Emitter("solve(diff(q, x), x)[0]", _critical_solve),
                         Emitter("solve(Eq(diff(q, x), 0), x)[0]", _critical_solve_eq)),
        comparator="realset",
        why="the x where a quadratic's derivative vanishes: its `axis of symmetry`",
        words=("axis of symmetry",),
        parity=_feature_parity("axis of symmetry", "critical_x"),
        reference=lambda f: str(sympy.solve(sympy.diff(*reversed(_quadratic(f))), _quadratic(f)[0])[0]),
        module="algebra",
    )


def _vertex_critical(f) -> Prog:
    name, x, body = f.function()
    (h,) = R.fresh(R.letters(body) + [name], "h")
    return Prog((f"{name} = {R.src(body)}", f"{h} = sympy.solve(sympy.diff({name}, {x}), {x})[0]"),
                f"({h}, {name}.subs({x}, {h}))")


def _vertex_formula(f) -> Prog:
    _, x, body = f.function()
    _quadratic(f)
    a, b, c = R.fresh(R.letters(body), "a", "b", "c")
    return Prog((f"{a}, {b}, {c} = sympy.Poly({R.src(body)}, {x}).all_coeffs()",),
                f"(-{b} / (2 * {a}), {c} - {b} ** 2 / (4 * {a}))")


def _vertex_reference(f) -> str:
    X, v = _quadratic(f)
    h = sympy.solve(sympy.diff(v, X), X)[0]
    return str((h, v.subs(X, h)))


@register
def vertex() -> Op:
    return Op(
        name="vertex",
        params=(("f", T("Eq")),),
        result_type=T("Tuple[Expr, Expr]"),
        python_emitters=(Emitter("h = solve(diff(q)); (h, q(h))", _vertex_critical),
                         Emitter("(-b / 2a, c - b^2 / 4a) from Poly.all_coeffs", _vertex_formula)),
        comparator="point",
        why="the `vertex` (h, q(h)) of a quadratic, h its critical point",
        words=("vertex",),
        parity=_feature_parity("vertex", "vertex"),
        reference=_vertex_reference,
        module="algebra",
    )


def _y_intercept_subs(f) -> Prog:
    _, x, body = f.function()
    return Prog((), f"(0, ({R.src(body)}).subs({x}, 0))")


def _y_intercept_constant(f) -> Prog:
    """The constant term of the polynomial; expand first when the question writes a product or a power."""
    _, x, body = f.function()
    v = R.value(body)
    poly = R.src(body) if sympy.expand(v) == v else f"sympy.expand({R.src(body)})"
    return Prog((), R.expr(f"(0, ({poly}).coeff({x}, 0))"))


@register
def y_intercept() -> Op:
    return Op(
        name="y_intercept",
        params=(("f", T("Eq")),),
        result_type=T("Tuple[Expr, Expr]"),
        python_emitters=(Emitter("(0, q.subs(x, 0))", _y_intercept_subs),
                         Emitter("(0, the constant term)", _y_intercept_constant)),
        comparator="point",
        why="the `y-intercept` is the point (0, q(0)), and q(0) is the constant term of the polynomial "
            "(DESIGN-GUIDE N-9's fix of the nonlinsolve tour)",
        words=("y-intercept",),
        parity=_feature_parity("y-intercept", "y_intercept"),
        reference=lambda f: str((0, _quadratic(f)[1].subs(_quadratic(f)[0], 0))),
        module="algebra",
    )


def _range_call(f) -> Prog:
    _, x, body = f.function()
    return Prog((), f"sympy.calculus.util.function_range({R.src(body)}, {x}, sympy.S.Reals)")


@register
def function_range() -> Op:
    return Op(
        name="function_range",
        params=(("f", T("Eq")),),
        result_type=T("RealSet"),
        python_emitters=(Emitter("function_range(q, x, Reals)", _range_call),),
        comparator="realset",
        why="the `range` of a function over the reals, printed as the interval (never its `.args`, N-27). One "
            "shape: the vertex bound needs the sign of the leading coefficient as a branch (N-11)",
        words=("range",),
        parity=_feature_parity("range", "function_range"),
        reference=lambda f: str(sympy.calculus.util.function_range(*reversed(_quadratic(f)), sympy.S.Reals)),
        module="algebra",
    )


# ---------------------------------------------------------------- a rational r(x) = ... (6.17.3)


def _rational(f) -> tuple:
    """(x, numerator node, denominator node) of `r(x) = <p>/<d>`."""
    _, x, body = f.function()
    if body.kind != "div":
        raise NotApplicable("the function is not written as a quotient")
    return x, body.args[0], body.args[1]


def _singularities(f) -> Prog:
    _, x, body = f.function()
    return Prog((), f"sympy.singularities({R.src(body)}, {x})")


def _denominator_zeros(f) -> Prog:
    """The real zeros of the denominator (`sympy.denom` of the function); they are
    the asymptotes only when the numerator shares no factor with it (a shared
    factor is a hole), a property of the question's two polynomials."""
    x, p, d = _rational(f)
    if sympy.gcd(R.value(p), R.value(d)).free_symbols:
        raise NotApplicable("the numerator and the denominator share a factor: a zero of it is a hole")
    _, _, body = f.function()
    return Prog((), f"sympy.solveset(sympy.denom({R.src(body)}), {x}, sympy.S.Reals)")


def _rational_text(rng: random.Random, shared_root: bool = True) -> str:
    """`r(x) = (p)/(d)` with p, d linear and different; `shared_root=False` also refuses p and d with one zero."""
    def lin():
        a = rng.choice([1, -1, 2, -2, 4, 7, -9, 10, 11, -12])
        b = rng.choice([0, 1, -1, 10, -10, 90, 99, -100, 999, -1000, 9990])
        lead = "x" if a == 1 else (f"{_MINUS}x" if a == -1 else f"{R.signed(a)}x")
        return (lead if b == 0 else f"{lead} {'+' if b > 0 else _MINUS} {R.signed(abs(b))}"), sympy.Rational(-b, a)
    while True:
        (p, zp), (d, zd) = lin(), lin()
        if p != d and (shared_root or zp != zd):
            return f"r(x) = ({p})/({d})"


def _asymptote_parity(rng: random.Random) -> tuple:
    return R.Case(f"Determine the vertical asymptote of ${_rational_text(rng)}$?", "vertical_asymptotes(m1)",
                  declare="functions=all")


def _singular_reference(f) -> str:
    _, x, body = f.function()
    return str(sympy.singularities(R.value(body), sympy.Symbol(x)))


@register
def vertical_asymptotes() -> Op:
    return Op(
        name="vertical_asymptotes",
        params=(("f", T("Eq")),),
        result_type=T("RealSet"),
        python_emitters=(Emitter("singularities(r, x)", _singularities),
                         Emitter("solveset(denom(r), x, Reals), no shared factor", _denominator_zeros)),
        comparator="realset",
        why="the x values where a rational function is singular: its `vertical asymptote` (the `domain` op "
            "answers a domain restriction, the reals minus these points)",
        words=("vertical asymptote",),
        parity=_asymptote_parity,
        reference=_singular_reference,
        module="algebra",
    )


def _no_shared_factor(f) -> tuple:
    """(x, p, d) of a quotient whose numerator and denominator share no factor. With a shared factor sympy cancels
    it when it builds the quotient (`(-9x)/(-2x)` is built as 9/2), so neither `singularities` nor `denom` of the
    built quotient sees the removable point that the domain of the written expression excludes, and a program that
    solves the denominator alone drops the numerator's numbers (L30). No domain emitter applies: the draw is a
    named `no_emitter` reject, never a wrong domain (S3-PC T-309; no real draw of seeds 1-400 has a shared factor)."""
    x, p, d = _rational(f)
    if sympy.gcd(R.value(p), R.value(d)).free_symbols:
        raise NotApplicable("the numerator and the denominator share a factor: the quotient cancels it when built")
    return x, p, d


def _domain_singular(f) -> Prog:
    x, _, _ = _no_shared_factor(f)
    _, _, body = f.function()
    return Prog((), f"sympy.Complement(sympy.S.Reals, sympy.singularities({R.src(body)}, {x}))")


def _domain_denominator(f) -> Prog:
    """The reals minus the zeros of the denominator: the domain when the numerator shares no factor with it."""
    x, _, _ = _no_shared_factor(f)
    _, _, body = f.function()
    return Prog((), f"sympy.Complement(sympy.S.Reals, sympy.solveset(sympy.denom({R.src(body)}), {x}, sympy.S.Reals))")


def _domain_reference(f) -> str:
    """From the denominator as the question writes it, not from the built quotient: a correct oracle on a shared
    factor too, where the emitters' route is blind (DESIGN-GUIDE proposal N-53)."""
    x, _, d = _rational(f)
    return str(sympy.Complement(sympy.S.Reals, sympy.solveset(R.value(d), sympy.Symbol(x), sympy.S.Reals)))


def _domain_parity(rng: random.Random) -> tuple:
    # no shared factor: no real domain draw has one, and no emitter applies to it (`_no_shared_factor`)
    return R.Case(f"Find the domain restriction of ${_rational_text(rng, shared_root=False)}$?", "domain(m1)",
                  declare="functions=all")


@register
def domain() -> Op:
    return Op(
        name="domain",
        params=(("f", T("Eq")),),
        result_type=T("RealSet"),
        python_emitters=(Emitter("Complement(Reals, singularities(r, x)), no shared factor", _domain_singular),
                         Emitter("Complement(Reals, solveset(denom(r), x, Reals)), no shared factor", _domain_denominator)),
        comparator="realset",
        why="the `domain restriction` of a rational function: the reals minus the points where it is singular "
            "(the DSL writes `x ≠ c`, which reads as that set)",
        words=("domain restriction",),
        parity=_domain_parity,
        reference=_domain_reference,
        module="algebra",
    )


def _limit_at(sign: str):
    def build(f) -> Prog:
        _, x, body = f.function()
        return Prog((), f"sympy.limit({R.src(body)}, {x}, {sign}sympy.oo)")
    return build


def _leading_ratio(f) -> Prog:
    """The ratio of the leading coefficients, the asymptote when the degrees are equal."""
    x, p, d = _rational(f)
    X = sympy.Symbol(x)
    if sympy.degree(R.value(p), X) != sympy.degree(R.value(d), X):
        raise NotApplicable("numerator and denominator are of different degrees")
    return Prog((), f"sympy.LC({R.src(p)}, {x}) / sympy.LC({R.src(d)}, {x})")


def _horizontal_parity(rng: random.Random) -> tuple:
    return R.Case(f"Find the horizontal asymptote of ${_rational_text(rng)}$?", "horizontal_asymptote(m1)",
                  declare="functions=all")


def _limit_reference(f) -> str:
    _, x, body = f.function()
    return str(sympy.limit(R.value(body), sympy.Symbol(x), sympy.oo))


@register
def horizontal_asymptote() -> Op:
    return Op(
        name="horizontal_asymptote",
        params=(("f", T("Eq")),),
        result_type=T("Expr"),
        python_emitters=(Emitter("limit at +oo", _limit_at("")),
                         Emitter("limit at -oo", _limit_at("-")),
                         Emitter("LC(p) / LC(d), equal degrees", _leading_ratio)),
        comparator="realset",
        why="the `horizontal asymptote` of a rational function: its limit at infinity, the ratio of the leading "
            "coefficients when the degrees are equal",
        words=("horizontal asymptote",),
        parity=_horizontal_parity,
        reference=_limit_reference,
        module="algebra",
    )


def _hole_parts(f) -> tuple:
    """The data lines of the hole programs. Not applicable unless the numerator and the
    denominator share exactly one zero: `the hole` of a question with two is not one point."""
    x, p, d = _rational(f)
    shared = sympy.gcd(R.value(p), R.value(d))
    if sympy.degree(shared, sympy.Symbol(x)) != 1:
        raise NotApplicable(f"numerator and denominator share {shared}: not one hole")
    n, dn, h = R.fresh(R.letters(p) + R.letters(d), "n", "d", "h")
    lines = (f"{n} = {R.src(p)}", f"{dn} = {R.src(d)}", f"{h} = sympy.solve(sympy.gcd({n}, {dn}), {x})[0]")
    return x, n, dn, h, lines


def _hole_limit(f) -> Prog:
    x, n, dn, h, lines = _hole_parts(f)
    return Prog(lines, f"({h}, sympy.limit({n} / {dn}, {x}, {h}))")


def _hole_reference(f) -> str:
    x, p, d = _rational(f)
    X = sympy.Symbol(x)
    n, dv = R.value(p), R.value(d)
    h = sympy.solve(sympy.gcd(n, dv), X)[0]
    return str((h, sympy.limit(n / dv, X, h)))


def _hole_parity(rng: random.Random) -> tuple:
    c = rng.choice([1, -1, 10, -10, 34, 99, -1000])
    common = f"(x{R.plus_term(-c)})"
    a, b = rng.choice([1, 7, -9, 10]), rng.choice([0, -1, 99, 105, 1000])
    e, g = rng.choice([1, 8, -6, 9, -10]), rng.choice([0, 800, 9, -9, 900])
    def lin(k, m):
        lead = "x" if k == 1 else f"{R.signed(k)}x"
        return lead if m == 0 else f"{lead}{R.plus_term(m)}"
    # one hole: the other two factors share no zero, and the denominator's is not the common one
    while sympy.Rational(-b, a) == sympy.Rational(-g, e) or e * c + g == 0:
        g += 1
    return R.Case(f"Find the hole of $r(x) = {common}({lin(a, b)})/{common}({lin(e, g)})$?", "hole(m1)",
                  declare="functions=all divisor_product=yes")


@register
def hole() -> Op:
    return Op(
        name="hole",
        params=(("f", T("Eq")),),
        result_type=T("Tuple[Expr, Expr]"),
        # No `cancel` emitter: the question writes the shared factor verbatim in both products, sympy cancels it
        # when it builds `n / d`, and `sympy.cancel` never runs (200 of 200 parity inputs, every real 6.17.3 draw).
        python_emitters=(Emitter("zero of gcd(n, d), then the limit there", _hole_limit),),
        comparator="point",
        why="a `hole`, a removable discontinuity: the zero shared by numerator and denominator, with the value "
            "the function approaches there",
        words=("hole",),
        parity=_hole_parity,
        reference=_hole_reference,
        module="algebra",
    )


# ---------------------------------------------------------------- roots and coefficients (6.19.2)


def _factor_of_root(v: str, r) -> str:
    """`v - r` for a root `r`, written `v + 9` for the root -9 (never `v - -9`, N-38)."""
    n = r.node
    if n.kind == "neg":
        return f"{v} + {R.src(n.args[0])}"
    return R.expr(f"{v} - ({r.py})")


def _pfr_expand(v, r1, r2) -> Prog:
    x = v.atom.name
    return Prog((), R.expr(f"sympy.expand(({_factor_of_root(x, r1)}) * ({_factor_of_root(x, r2)}))"))


def _pfr_vieta(v, r1, r2) -> Prog:
    """v^2 - (r1 + r2) v + r1 r2, with a negative root's sign folded (`2 - 9`, never `2 + -9`, N-38)."""
    if 0 in (r1.atom.value, r2.atom.value):
        raise NotApplicable("a root is 0: r1 r2 is a product with 0 (N-45); the expand emitter serves")
    x = v.atom.name
    total = R.plus(r1.py, r2.py)
    return Prog((), R.plus(f"{x} ** 2 - ({total}) * {x}", f"{r1.py} * {r2.py}"))


def _pfr_reference(v, r1, r2) -> str:
    x = sympy.Symbol(v.atom.name)
    return str(sympy.expand((x - r1.atom.value) * (x - r2.atom.value)))


def _pfr_parity(rng: random.Random) -> tuple:
    v = rng.choice("xynt")
    r1, r2 = rng.randint(-12, 12), rng.randint(-12, 12)
    return (f"Construct the monic quadratic in ${v}$ with roots ${R.signed(r1)}$ and ${R.signed(r2)}$.",
            "poly_from_roots(v1, m2, m3)")


@register
def poly_from_roots() -> Op:
    return Op(
        name="poly_from_roots",
        params=(("v", T("Symbol")), ("r1", T("Expr")), ("r2", T("Expr"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("expand((v - r1)(v - r2))", _pfr_expand),
                         Emitter("Vieta: v^2 - (r1 + r2) v + r1 r2", _pfr_vieta)),
        comparator="expr",
        why="`construct the monic quadratic` in a letter with the given `roots` (the polynomial; the DSL adds ` = 0`)",
        words=("construct the monic quadratic", "roots"),
        parity=_pfr_parity,
        reference=_pfr_reference,
        module="algebra",
    )


def _transform_of(item, root) -> tuple:
    """How one transformed root is written: ("shift", "+" | "-", k node) for `α ± k`,
    ("square",) for `α^2`, ("reciprocal",) for `1/α`."""
    sym = R.TR.Node("sym", (), root)
    if item.kind in {"add", "sub"} and item.args[0] == sym and not R.letters(item.args[1]):
        return ("shift", "+" if item.kind == "add" else "-", item.args[1])
    if item.kind == "pow" and item.args[0] == sym and item.args[1] == R.TR.Node("int", (), "2"):
        return ("square",)
    if item.kind == "div" and item.args[0] == R.TR.Node("int", (), "1") and item.args[1] == sym:
        return ("reciprocal",)
    raise NotApplicable(f"{R.src(item)} is not `root ± k`, `root^2` or `1/root`")


def _vieta(roots, s, p, transformed) -> tuple:
    """(root letters, s name, s node, p name, p node, transform) of `if roots α, β have s = .., p = ..,
    find sum/product of T(α), T(β)`, one transform T on both roots, in the order the question names them."""
    rn, tn = roots.node, transformed.node
    if rn.kind not in {"list", "tuple"} or len(rn.args) != 2 or any(a.kind != "sym" for a in rn.args):
        raise NotApplicable("the roots are not two letters")
    stated = []
    for e in (s, p):
        n = e.node
        if n.kind != "rel" or n.text != "=" or n.args[0].kind != "sym" or R.letters(n.args[1]):
            raise NotApplicable("the sum and the product are not stated as `letter = number`")
        stated += [n.args[0].text, n.args[1]]
    if tn.kind not in {"list", "tuple"} or len(tn.args) != 2:
        raise NotApplicable("the transformed roots are not a pair")
    ts = [_transform_of(item, root.text) for item, root in zip(tn.args, rn.args)]
    if ts[0] != ts[1]:
        raise NotApplicable("the two roots are transformed differently")
    if ts[0] == ("reciprocal",) and R.value(stated[3]) == 0:
        raise NotApplicable("a root is 0: its reciprocal does not exist")
    return [a.text for a in rn.args], stated[0], stated[1], stated[2], stated[3], ts[0]


def _vieta_closed(roots, s, p, transformed) -> Prog:
    """Vieta's identities: a shift by k gives (s ± 2k, p ± k s + k^2), squares (s^2 - 2p, p^2),
    reciprocals (s / p, 1 / p). The data line binds the question's own names s and p."""
    _, sn, sv, pn, pv, t = _vieta(roots, s, p, transformed)
    data = f"{sn}, {pn} = {R.src(sv)}, {R.src(pv)}"
    if t[0] == "shift":
        k = R.src(t[2])
        return Prog((data,), f"({sn} {t[1]} 2 * {k}, {pn} {t[1]} {k} * {sn} + {k} ** 2)")
    if t[0] == "square":
        return Prog((data,), f"({sn} ** 2 - 2 * {pn}, {pn} ** 2)")
    return Prog((data,), f"(sympy.Rational({sn}, {pn}), sympy.Rational(1, {pn}))")


def _vieta_solve(roots, s, p, transformed) -> Prog:
    """Solve α + β = s, αβ = p for the roots, then transform them. Exact without a
    simplification only for rational roots (s^2 - 4p a square), a property of the question's numbers."""
    (a_, b_), _, sv, _, pv, t = _vieta(roots, s, p, transformed)
    if not sympy.sqrt(R.value(sv) ** 2 - 4 * R.value(pv)).is_Rational:
        raise NotApplicable("the roots are irrational: the transformed sum and product would need a simplification")
    a, b = R.fresh([a_, b_], "a", "b")
    solve = f"sympy.solve([sympy.Eq({a_} + {b_}, {R.src(sv)}), sympy.Eq({a_} * {b_}, {R.src(pv)})], [{a_}, {b_}])[0]"
    if t[0] == "shift":
        ta, tb = f"({a} {t[1]} {R.src(t[2])})", f"({b} {t[1]} {R.src(t[2])})"
    elif t[0] == "square":
        ta, tb = f"{a} ** 2", f"{b} ** 2"
    else:
        ta, tb = f"(1 / {a})", f"(1 / {b})"
    return Prog((f"{a}, {b} = {solve}",), R.expr(f"({ta} + {tb}, {ta} * {tb})"))


def _vieta_reference(roots, s, p, transformed) -> str:
    _, _, sv, _, pv, t = _vieta(roots, s, p, transformed)
    x = sympy.Symbol("x")
    a, b = sympy.roots(x ** 2 - R.value(sv) * x + R.value(pv), x, multiple=True)
    if t[0] == "shift":
        k = R.value(t[2]) if t[1] == "+" else -R.value(t[2])
        ta, tb = a + k, b + k
    elif t[0] == "square":
        ta, tb = a ** 2, b ** 2
    else:
        ta, tb = 1 / a, 1 / b
    return str((sympy.simplify(ta + tb), sympy.simplify(ta * tb)))


def _vieta_parity(rng: random.Random) -> tuple:
    r1, r2 = rng.randint(-120, 120), rng.randint(-120, 120)
    if rng.random() < 0.2:
        r1 = 0
    kind = rng.randrange(3)
    if kind == 0:
        k = rng.randint(1, 12)
        sign = rng.choice(["+", _MINUS])
        pair = f"α {sign} {k}, β {sign} {k}"
    elif kind == 1:
        pair = "α^2, β^2"
    else:  # no zero root: a reciprocal needs both roots nonzero
        r1, r2 = r1 or 1, r2 or -1
        pair = "1/α, 1/β"
    return (f"If roots $α,β$ have $s = {R.signed(r1 + r2)}$, $p = {R.signed(r1 * r2)}$, find sum/product of "
            f"${pair}$.", "vieta_transform(m1, m2, m3, m4)")


@register
def vieta_transform() -> Op:
    return Op(
        name="vieta_transform",
        params=(("roots", T("Seq")), ("s", T("Eq")), ("p", T("Eq")), ("transformed", T("Seq"))),
        result_type=T("Tuple[Expr, Expr]"),
        python_emitters=(Emitter("Vieta's identities on s and p", _vieta_closed),
                         Emitter("solve α + β = s, αβ = p; transform the roots", _vieta_solve)),
        comparator="point",
        why="`if roots` α, β have sum s and product p, the `sum/product` of the transformed roots "
            "(α ± k, α^2 or 1/α on both) by Vieta's identities",
        words=("if roots", "sum/product"),
        parity=_vieta_parity,
        reference=_vieta_reference,
        module="algebra",
    )


# ---------------------------------------------------------------- a composition at a number (6.14.1)


def _composition(f, g, call) -> tuple:
    """(outer definition, inner definition, the number) of `f(g(2))` over the definitions `f(x) = ...`, `g(x) = ...`.
    Each definition is used once, by name: a call that names one function twice (`f(f(2))`) or a name the
    definitions do not hold leaves a definition span out of the program, so the op steps aside."""
    defs = {}
    for d in (f, g):
        n = d.node
        if n.kind != "rel" or n.text != "=" or n.args[0].kind != "call" or len(n.args[0].args) != 1 \
                or n.args[0].args[0].kind != "sym":
            raise NotApplicable(f"{d.atom.text!r} is not a one-letter function definition `f(x) = ...`")
        defs[n.args[0].text] = (n.args[0].args[0].text, n.args[1])
    c = call.node
    if len(defs) != 2 or c.kind != "call" or len(c.args) != 1 or c.args[0].kind != "call" or len(c.args[0].args) != 1:
        raise NotApplicable(f"{call.atom.text!r} is not one function applied to the other at a value")
    outer, inner, at = c.text, c.args[0].text, c.args[0].args[0]
    if {outer, inner} != set(defs):
        raise NotApplicable(f"{call.atom.text!r} does not apply each definition once ({sorted(defs)})")
    if R.letters(at):
        raise NotApplicable(f"the value {R.src(at)!r} is not a number")
    return defs[outer], defs[inner], at


def _compose_lambda(f, g, call) -> Prog:
    (xo, bo), (xi, bi), at = _composition(f, g, call)
    return Prog((), R.expr(f"sympy.Lambda({xo}, {R.src(bo)})(sympy.Lambda({xi}, {R.src(bi)})({R.src(at)}))"))


def _compose_subs(f, g, call) -> Prog:
    (xo, bo), (xi, bi), at = _composition(f, g, call)
    return Prog((), R.expr(f"({R.src(bo)}).subs({xo}, ({R.src(bi)}).subs({xi}, {R.src(at)}))"))


def _compose_reference(f, g, call) -> str:
    """Replace each undefined function in sympy's own value of the call by the Lambda of its definition
    (sympy's `replace`, not the emitters' parse-node walk)."""
    v = call.atom.value
    for d in (f, g):
        lhs, rhs = d.atom.value.lhs, d.atom.value.rhs
        v = v.replace(lhs.func, sympy.Lambda(lhs.args, rhs))
    return str(v)


def _compose_parity(rng: random.Random) -> R.Case:
    """6.14.1's shape and ranges: linear f and g (slopes -5..5 but 0, intercepts -9..9), the value -5..5."""
    x = rng.choice("xyz")

    def linear() -> str:
        a, b = rng.choice([k for k in range(-5, 6) if k]), rng.randint(-9, 9)
        head = {1: x, -1: f"{_MINUS}{x}"}.get(a, f"{R.signed(a)}{x}")
        return head + (R.plus_term(b) if b else "")

    outer, inner = rng.choice([("f", "g"), ("g", "f")])
    return R.Case(f"Work out $f({x}) = {linear()}$, $g({x}) = {linear()}$, ${outer}({inner}({R.signed(rng.randint(-5, 5))}))$?",
                  "compose_at(m1, m2, m3)", declare="functions=f,g")


@register
def compose_at() -> Op:
    return Op(
        name="compose_at",
        params=(("f", T("Eq")), ("g", T("Eq")), ("call", T("Expr"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("sympy.Lambda(x, f)(sympy.Lambda(x, g)(a))", _compose_lambda),
                         Emitter("f.subs(x, g.subs(x, a))", _compose_subs)),
        comparator="expr",
        why="the value of one function of the other, `f(g(a))`, where the question states both definitions; the "
            "inner value goes into the outer definition (sympy.compose is dropped: Poly objects only)",
        words=("f(g(a))",),
        parity=_compose_parity,
        reference=_compose_reference,
        module="algebra",
    )


# ---------------------------------------------------------------- a series coefficient (15.14)


def _series_parts(e, mono) -> tuple:
    """(x, k) of `the coefficient of x^k in <e>`."""
    m = mono.node
    if m.kind == "sym":
        return m.text, "1"
    if m.kind == "pow" and m.args[0].kind == "sym" and m.args[1].kind == "int":
        x = m.args[0].text
        if x not in R.letters(e.node):
            raise NotApplicable(f"the expression has no {x}")
        return x, m.args[1].text
    raise NotApplicable("not a monomial x^k")


def _series_call(e, mono) -> Prog:
    x, k = _series_parts(e, mono)
    return Prog((), f"sympy.series({e.py}, {x}, 0, {k} + 1).coeff({x}, {k})")


def _series_taylor(e, mono) -> Prog:
    x, k = _series_parts(e, mono)
    return Prog((), f"sympy.diff({e.py}, {x}, {k}).subs({x}, 0) / sympy.factorial({k})")


def _series_stars_bars(e, mono) -> Prog:
    """(1 - x)^(-m) = sum over k of C(k + m - 1, m - 1) x^k (stars and bars)."""
    x, k = _series_parts(e, mono)
    n = e.node
    one_minus_x = R.TR.Node("sub", (R.TR.Node("int", (), "1"), R.TR.Node("sym", (), x)))
    if n.kind != "pow" or n.args[0] != one_minus_x or n.args[1].kind != "neg" or n.args[1].args[0].kind != "int":
        raise NotApplicable("not (1 - x)^(-m) with a whole m")
    m = n.args[1].args[0].text
    return Prog((), f"math.comb({k} + {m} - 1, {m} - 1)")


def _series_reference(e, mono) -> str:
    x, k = _series_parts(e, mono)
    X = sympy.Symbol(x)
    return str(sympy.series(e.atom.value, X, 0, int(k) + 1).removeO().coeff(X, int(k)))


def _series_parity(rng: random.Random) -> tuple:
    k, m = rng.randint(1, 30), rng.randint(1, 8)  # k = 0 makes `diff(e, x, 0)` the identity; real 15.14 asks k = 2..12
    q = rng.choice([f"What is the coefficient of $x^{{{k}}}$ in $(1-x)^{{-{m}}}$?",
                    f"Extract the coefficient of $x^{{{k}}}$ in the expansion of $(1-x)^{{-{m}}}$."])
    return q, "series_coeff(m2, m1)"


@register
def series_coeff() -> Op:
    return Op(
        name="series_coeff",
        params=(("e", T("Expr")), ("mono", T("Expr"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("series(e, x, 0, k + 1).coeff(x, k)", _series_call),
                         Emitter("the k-th derivative at 0 over k! (Taylor)", _series_taylor),
                         Emitter("comb(k + m - 1, m - 1) for (1 - x)^(-m)", _series_stars_bars)),
        comparator="int",
        why="the `coefficient of` x^k in the series `expansion` of an expression at 0",
        words=("coefficient of", "expansion"),
        parity=_series_parity,
        reference=_series_reference,
        module="algebra",
    )


# ---------------------------------------------------------------- matrices (32.4, 32.6)


def _matrix(a) -> tuple:
    """(rows, columns, Python rows) of a structure written as a rectangular list of number rows."""
    node = a.atom.node if isinstance(a.atom, R.TR.StructureAtom) else None
    if node is None or node[0] != "group" or node[1] != "[" or node[2] or not node[3]:
        raise NotApplicable("not a list of rows")
    rows = node[3]
    if any(r[0] != "group" or r[1] != "[" or r[2] or not r[3] or any(x[:2] != ("atom", "number") for x in r[3]) for r in rows):
        raise NotApplicable("a row is not a list of numbers")
    if len({len(r[3]) for r in rows}) != 1:
        raise NotApplicable("the rows differ in length")
    return len(rows), len(rows[0][3]), a.ordered()


def _chain(A, B) -> tuple:
    ra, ca, a = _matrix(A)
    rb, cb, b = _matrix(B)
    if ca != rb:
        raise NotApplicable(f"a {ra}x{ca} matrix times a {rb}x{cb} matrix is not defined")
    return a, b


def _matmul_star(A, B) -> Prog:
    a, b = _chain(A, B)
    return Prog((), f"sympy.Matrix({a}) * sympy.Matrix({b})")


def _matmul_at(A, B) -> Prog:
    a, b = _chain(A, B)
    return Prog((), f"sympy.Matrix({a}) @ sympy.Matrix({b})")


def _matmul_reference(A, B) -> str:
    a, b = _chain(A, B)
    return str(sympy.Matrix(ast.literal_eval(a)) * sympy.Matrix(ast.literal_eval(b)))


def _matrix_text(rng: random.Random, r: int, c: int) -> str:
    return "[" + ",".join("[" + ",".join(R.signed(rng.randint(-9, 9)) for _ in range(c)) + "]" for _ in range(r)) + "]"


def _matmul_parity(rng: random.Random) -> tuple:
    r, k, c = rng.randint(1, 3), rng.randint(1, 3), rng.randint(1, 3)
    return (f"Compute the matrix product AB. Data: A={_matrix_text(rng, r, k)}, B={_matrix_text(rng, k, c)}.",
            "matmul(d1, d2)")


@register
def matmul() -> Op:
    return Op(
        name="matmul",
        params=(("A", T("Structure")), ("B", T("Structure"))),
        result_type=T("Matrix"),
        python_emitters=(Emitter("sympy.Matrix(A) * sympy.Matrix(B)", _matmul_star),
                         Emitter("sympy.Matrix(A) @ sympy.Matrix(B)", _matmul_at)),
        comparator="matrix",
        why="`compute the matrix product` AB of two matrices whose shapes chain",
        words=("compute the matrix product",),
        parity=_matmul_parity,
        reference=_matmul_reference,
        module="algebra",
    )


def _rref_first(A) -> Prog:
    _, _, a = _matrix(A)
    return Prog((), f"sympy.Matrix({a}).rref()[0]")


def _rref_no_pivots(A) -> Prog:
    _, _, a = _matrix(A)
    return Prog((), f"sympy.Matrix({a}).rref(pivots=False)")


def _rref_parity(rng: random.Random) -> tuple:
    r, c = rng.randint(1, 3), rng.randint(1, 3)
    return f"Row-reduce A to reduced row echelon form. Data: A={_matrix_text(rng, r, c)}.", "rref(d1)"


@register
def rref() -> Op:
    return Op(
        name="rref",
        params=(("A", T("Structure")),),
        result_type=T("Matrix"),
        python_emitters=(Emitter("Matrix(A).rref()[0]", _rref_first),
                         Emitter("Matrix(A).rref(pivots=False)", _rref_no_pivots)),
        comparator="matrix",
        why="`row-reduce` a matrix to `reduced row echelon form`",
        words=("row-reduce", "reduced row echelon form"),
        parity=_rref_parity,
        reference=lambda A: str(sympy.Matrix(ast.literal_eval(_matrix(A)[2])).rref()[0]),
        module="algebra",
    )


# ---------------------------------------------------------------- band 7 algebraic strategy (W-B7, 2026-10-08)
#
#     symmetric_value, symmetric_value_sp     a symmetric expression from x + y and xy (7.3)
#     root_image_equation                     the monic quadratic whose roots are T(α), T(β) (7.4)
#     quadratic_min                           the minimum of a quadratic over the reals and its point (7.5)
#     max_product_fixed_sum                   the maximum of xy when x + y is fixed, and its point (7.5)
#
# The band-7 generators draw their integers from the border values below or a small range
# (`strategy_bridge._choose_weighted_int`); the parity generators draw from the same pools (N-55).

_B7_BORDERS = (-1000, -999, -100, -99, -10, -9, -1, 0, 1, 9, 10, 99, 100, 999, 1000)


def _b7_int(rng: random.Random, small: int = 24, zero: bool = True) -> int:
    pool = [v for v in _B7_BORDERS + tuple(rng.randint(-small, small) for _ in range(8)) if zero or v]
    return rng.choice(pool)


def _b7_pair(rng: random.Random, zero: bool = True) -> tuple:
    """Two roots as the band-7 generators draw them (`_choose_root_pair`): a repeated root, a border pair, or two small ones."""
    kind = rng.randrange(4)
    if kind == 0:
        a = _b7_int(rng, zero=zero)
        return a, a
    if kind == 1:
        a = rng.choice([v for v in (-1000, -100, -10, -1, 9, 10, 99, 100, 999) if zero or v])
        return a, (a + rng.choice([-1, 1])) or 1
    if kind == 2:
        return tuple(rng.sample([v for v in _B7_BORDERS if zero or v], 2))
    return rng.choice([v for v in range(-18, 19) if zero or v]), rng.choice([v for v in range(-18, 19) if zero or v])


def _sym_target(t) -> tuple:
    """(x, y) of a target symmetric in two letters, in the order it names them (`x³ + y³`, `(x − y)²`)."""
    names = R.letters(t.node)
    if len(names) != 2:
        raise NotApplicable(f"the target {t.atom.text!r} names {names}, not two letters")
    X, Y = (sympy.Symbol(n) for n in names)
    v = t.atom.value
    if sympy.expand(v - v.subs({X: Y, Y: X}, simultaneous=True)) != 0:
        raise NotApplicable(f"the target {t.atom.text!r} is not symmetric in {names}")
    return names[0], names[1]


def _sum_product(t, e1, e2) -> tuple:
    """(x, y, s, p) of a target and the two stated equations `x + y = s`, `xy = p`, in either order."""
    x, y = _sym_target(t)
    X, Y = sympy.Symbol(x), sympy.Symbol(y)
    got = {}
    for e in (e1, e2):
        eq = e.atom.value
        if not isinstance(eq, sympy.Equality) or eq.rhs.free_symbols:
            raise NotApplicable(f"{e.atom.text!r} is not `expression = number`")
        if sympy.expand(eq.lhs - (X + Y)) == 0:
            got["s"] = eq.rhs
        elif sympy.expand(eq.lhs - X * Y) == 0:
            got["p"] = eq.rhs
        else:
            raise NotApplicable(f"{e.atom.text!r} states neither {x} + {y} nor {x}{y}")
    if set(got) != {"s", "p"}:
        raise NotApplicable("the equations do not state both the sum and the product")
    return x, y, got["s"], got["p"]


def _sym_dict(t, e1, e2) -> Prog:
    """Solve the system for one solution (a dict) and expand the target there; both solutions give one value."""
    x, y, _, _ = _sum_product(t, e1, e2)
    return Prog((), R.expr(f"sympy.expand(({t.py}).subs(sympy.solve([{e1.py}, {e2.py}], [{x}, {y}], dict=True)[0]))"))


def _sym_pair(t, e1, e2) -> Prog:
    """Solve the system as (x, y) pairs, take one pair, simplify the target there."""
    x, y, _, _ = _sum_product(t, e1, e2)
    a, b = R.fresh([x, y], "a", "b")
    return Prog((f"{a}, {b} = sympy.solve([{e1.py}, {e2.py}], [{x}, {y}])[0]",),
                R.expr(f"sympy.simplify(({t.py}).subs({{{x}: {a}, {y}: {b}}}))"))


def _sym_value(t, s, p) -> str:
    """By another route: the target written in the elementary symmetric polynomials (`symmetrize`), at s and p."""
    x, y = _sym_target(t)
    sym, rem, defs = sympy.symmetrize(t.atom.value, sympy.Symbol(x), sympy.Symbol(y), formal=True)
    if rem != 0:
        raise AssertionError(f"{t.atom.text!r} has a non-symmetric remainder {rem}")
    return str(sym.subs({defs[0][0]: s, defs[1][0]: p}))


def _sym_reference(t, e1, e2) -> str:
    _, _, s, p = _sum_product(t, e1, e2)
    return _sym_value(t, s, p)


_SYM_TARGETS = ("x² + y²", "x³ + y³", f"(x {_MINUS} y)²")


def _sym_parity(rng: random.Random) -> R.Case:
    """7.3's shapes: the sum and the product of two border-drawn integers, stated as `x + y = s` and `xy = p`."""
    a, b = _b7_pair(rng)
    s, p, target = R.signed(a + b), R.signed(a * b), rng.choice(_SYM_TARGETS)
    form = rng.randrange(3)
    if form == 0:
        return R.Case(f"Given $x + y = {s}$ and $xy = {p}$, find the value of ${target}$?", "symmetric_value(m3, m1, m2)")
    if form == 1:
        return R.Case(f"Find the value of ${target}$ when $x + y = {s}$ and $xy = {p}$?", "symmetric_value(m1, m2, m3)")
    return R.Case(f"Given $xy = {p}$ and $x + y = {s}$, find the value of ${target}$?", "symmetric_value(m3, m1, m2)")


@register
def symmetric_value() -> Op:
    return Op(
        name="symmetric_value",
        params=(("t", T("Expr")), ("e1", T("Eq")), ("e2", T("Eq"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("expand(t.subs(solve([e1, e2], [x, y], dict=True)[0]))", _sym_dict),
                         Emitter("a, b = solve([e1, e2], [x, y])[0]; simplify(t.subs({x: a, y: b}))", _sym_pair)),
        comparator="int",
        why="the `value of` a symmetric expression of x and y `when` x + y and xy are given: solve the system and "
            "evaluate there (both solutions give the same value)",
        words=("value of", "when"),
        parity=_sym_parity,
        reference=_sym_reference,
        module="algebra",
    )


def _sp_equations(t, s, p) -> tuple:
    x, y = _sym_target(t)
    for v in (s, p):
        if v.atom.value.free_symbols:
            raise NotApplicable(f"{v.atom.text!r} is not a number")
    return x, y, f"sympy.Eq({x} + {y}, {s.py})", f"sympy.Eq({x} * {y}, {p.py})"


def _sp_dict(t, s, p) -> Prog:
    x, y, e1, e2 = _sp_equations(t, s, p)
    return Prog((), R.expr(f"sympy.expand(({t.py}).subs(sympy.solve([{e1}, {e2}], [{x}, {y}], dict=True)[0]))"))


def _sp_pair(t, s, p) -> Prog:
    x, y, e1, e2 = _sp_equations(t, s, p)
    a, b = R.fresh([x, y], "a", "b")
    return Prog((f"{a}, {b} = sympy.solve([{e1}, {e2}], [{x}, {y}])[0]",),
                R.expr(f"sympy.simplify(({t.py}).subs({{{x}: {a}, {y}: {b}}}))"))


def _sp_parity(rng: random.Random) -> R.Case:
    """7.3's word shapes: `The pair $x,y$ has sum $s$ and product $p$`, `the sum of $x$ and $y$ is $s$ while ...`."""
    a, b = _b7_pair(rng)
    s, p, target = R.signed(a + b), R.signed(a * b), rng.choice(_SYM_TARGETS)
    if rng.randrange(2):
        return R.Case(f"The pair $x,y$ has sum ${s}$ and product ${p}$. Find the value of ${target}$?",
                      "symmetric_value_sp(m4, m2, m3)")
    return R.Case(f"If the sum of $x$ and $y$ is ${s}$ while their product is ${p}$, find the value of ${target}$?",
                  "symmetric_value_sp(m5, m3, m4)")


@register
def symmetric_value_sp() -> Op:
    return Op(
        name="symmetric_value_sp",
        params=(("t", T("Expr")), ("s", T("Expr")), ("p", T("Expr"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("expand(t.subs(solve([Eq(x + y, s), Eq(x * y, p)], [x, y], dict=True)[0]))", _sp_dict),
                         Emitter("a, b = solve([Eq(x + y, s), Eq(x * y, p)], [x, y])[0]; simplify(t.subs(...))", _sp_pair)),
        comparator="int",
        why="the value of a symmetric expression of x and y given their `sum` and their `product` in words: the "
            "program states x + y = s and xy = p, solves, and evaluates",
        words=("sum", "product"),
        parity=_sp_parity,
        reference=lambda t, s, p: _sym_value(t, s.atom.value, p.atom.value),
        module="algebra",
    )


# ---------------------------------------------------------------- root_image_equation (7.4)


def _rename(node, old: str, new: str):
    """The parse node with the letter `old` written `new` (a root letter becomes the program's root name)."""
    args = tuple(_rename(a, old, new) if isinstance(a, R.TR.Node) else a for a in node.args)
    text = new if node.kind == "sym" and node.text == old else node.text
    return R.TR.Node(node.kind, args, text, node.paren)


def _image_parts(e, t1, t2) -> tuple:
    """(x, the polynomial source, root letters (α, β), image nodes) of `α, β roots of p(x) = q(x)`, images T(α), T(β)
    with one T: a quadratic in one letter, each image naming its own root letter once."""
    eq = e.atom.value
    if not isinstance(eq, sympy.Equality):
        raise NotApplicable(f"{e.atom.text!r} is not an equation")
    names = R.letters(e.node)
    if len(names) != 1:
        raise NotApplicable(f"{e.atom.text!r} names {names}, not one unknown")
    x = names[0]
    poly = sympy.Poly(eq.lhs - eq.rhs, sympy.Symbol(x))
    if poly.degree() != 2:
        raise NotApplicable(f"{e.atom.text!r} is not a quadratic in {x}")
    (a,), (b,) = R.letters(t1.node), R.letters(t2.node)
    if a == b or x in (a, b):
        raise NotApplicable(f"the images {t1.atom.text!r}, {t2.atom.text!r} do not name two root letters")
    A, B = sympy.Symbol(a), sympy.Symbol(b)
    if sympy.simplify(t1.atom.value.subs(A, B) - t2.atom.value) != 0:
        raise NotApplicable(f"{t1.atom.text!r} and {t2.atom.text!r} are not one transform of the two roots")
    lhs, rhs = e.sides
    p_src = lhs if e.rhs_is_zero else R.minus(lhs, rhs)
    return x, p_src, (a, b), (t1.node, t2.node), poly


def _image_roots(e, t1, t2, z) -> Prog:
    """Both roots (with multiplicity, `sympy.roots(..., multiple=True)`), each mapped, the product (z - T(r1))(z - T(r2)) expanded."""
    x, p_src, (a, b), (n1, n2), _ = _image_parts(e, t1, t2)
    r1, r2 = R.fresh([x, a, b, z.py], "r1", "r2")
    i1, i2 = R.src(_rename(n1, a, r1)), R.src(_rename(n2, b, r2))
    consumed = ("0",) if e.rhs_is_zero else ()
    return Prog((f"{r1}, {r2} = sympy.roots({p_src}, {x}, multiple=True)",),
                f"sympy.Eq(sympy.expand(({R.sub(z.py, i1)}) * ({R.sub(z.py, i2)})), 0)", consumed=consumed)


def _image_resultant(e, t1, t2, z) -> Prog:
    """Eliminate the root: the resultant in x of p(x) and the relation z = T(x) (cleared of its denominator for a
    reciprocal image, then made monic)."""
    x, p_src, (a, _), (n1, _), _ = _image_parts(e, t1, t2)
    img = _rename(n1, a, x)
    consumed = ("0",) if e.rhs_is_zero else ()
    if img.kind == "div" and img.args[0] == R.TR.Node("int", (), "1"):
        rel = R.sub(f"{z.py} * ({R.src(img.args[1])})", "1")
        return Prog((), f"sympy.Eq(sympy.monic(sympy.resultant({p_src}, {rel}, {x}), {z.py}), 0)", consumed=consumed)
    return Prog((), f"sympy.Eq(sympy.resultant({p_src}, {R.sub(z.py, R.src(img))}, {x}), 0)", consumed=consumed)


def _image_reference(e, t1, t2) -> str:
    """By another route: the roots by `solve` (a double root once), the images' sum and product by `simplify`."""
    x, _, (a, b), _, poly = _image_parts(e, t1, t2)
    X, Z = sympy.Symbol(x), sympy.Symbol("z")
    sols = sympy.solve(poly.as_expr(), X)
    r1, r2 = (sols * 2)[:2]
    v1, v2 = t1.atom.value.subs(sympy.Symbol(a), r1), t2.atom.value.subs(sympy.Symbol(b), r2)
    return str(sympy.Eq(Z ** 2 - sympy.simplify(v1 + v2) * Z + sympy.simplify(v1 * v2), 0))


def _image_parity(rng: random.Random) -> R.Case:
    """7.4's four transforms on border-drawn integer roots: kα + c, α², 1/α (nonzero roots), 1/(α + k)."""
    kind = rng.randrange(4)
    r1, r2 = _b7_pair(rng, zero=kind != 2)
    if kind == 0:
        k, c = rng.choice([-5, -3, -2, 2, 3, 5, 10]), _b7_int(rng, small=16)
        tail = "" if c == 0 else R.plus_term(c)
        img = [f"{R.signed(k)}{r}{tail}" for r in "αβ"]
    elif kind == 1:
        img = ["α²", "β²"]
    elif kind == 2:
        img = ["1/α", "1/β"]
    else:
        k = _b7_int(rng, small=12, zero=False)
        while k in (-r1, -r2):  # a root -k has no image 1/(α + k)
            k = _b7_int(rng, small=12, zero=False)
        img = [f"1/({r}{R.plus_term(k)})" for r in "αβ"]
    eq = f"{R.poly_text('x', [1, -(r1 + r2), r1 * r2], power='²')} = 0"
    if rng.randrange(2):
        return R.Case(f"Let $α,β$ be roots of ${eq}$. Find the monic equation with roots ${img[0]}$ and ${img[1]}$?",
                      "root_image_equation(m2, m3, m4)", declare="letters=z")
    return R.Case(f"The roots of ${eq}$ are $α$ and $β$. Find the monic quadratic with roots ${img[0]}$ and ${img[1]}$?",
                  "root_image_equation(m1, m4, m5)", declare="letters=z")


@register
def root_image_equation() -> Op:
    return Op(
        name="root_image_equation",
        params=(("e", T("Eq")), ("t1", T("Expr")), ("t2", T("Expr"))),
        result_type=T("Eq"),
        python_emitters=(Emitter("r1, r2 = roots(p, x, multiple=True); Eq(expand((z - T(r1))(z - T(r2))), 0)", _image_roots),
                         Emitter("Eq(resultant(p, z - T(x), x), 0), made monic for a reciprocal image", _image_resultant)),
        comparator="lexpr",
        why="the `monic equation` (or `monic quadratic`) in a new letter z whose `roots` are one transform T of the roots "
            "α, β of a given quadratic: map the roots, or eliminate x between p(x) = 0 and z = T(x) by a resultant",
        words=("monic equation", "monic quadratic", "roots"),
        parity=_image_parity,
        reference=_image_reference,
        module="algebra",
        fresh=("z",),
    )


# ---------------------------------------------------------------- quadratic_min (7.5)

_EXTREMUM = T("Tuple[Rational, Rational]")


def _convex_quadratic(f) -> tuple:
    """(x, source) of a quadratic in one letter with a positive leading coefficient (it has a least value)."""
    names = R.letters(f.node)
    if len(names) != 1:
        raise NotApplicable(f"quadratic_min: {f.atom.text!r} names {names}, not one variable")
    x = names[0]
    try:
        poly = sympy.Poly(f.atom.value, sympy.Symbol(x))
    except sympy.PolynomialError:
        raise NotApplicable(f"quadratic_min: {f.atom.text!r} is not a polynomial in {x}") from None
    if poly.degree() != 2 or not poly.LC() > 0:
        raise NotApplicable(f"quadratic_min: {f.atom.text!r} is not a quadratic with a positive leading coefficient")
    return x, f.py


def _extremum_level(call: str, x: str, body: str) -> Prog:
    """The extremum by `sympy.minimum`/`sympy.maximum`; its one point, the solution of f = m (a double root)."""
    fn, m = R.fresh([x], "f", "m")
    return Prog((f"{fn} = {body}", f"{m} = sympy.{call}({fn}, {x})"),
                f"({m}, sympy.solve(sympy.Eq({fn}, {m}), {x})[0])")


def _extremum_stationary(x: str, body: str) -> Prog:
    """The stationary point, the one solution of f' = 0, and the value of f there."""
    fn, p = R.fresh([x], "f", "p")
    return Prog((f"{fn} = {body}", f"{p} = sympy.solve(sympy.diff({fn}, {x}), {x})[0]"),
                f"({fn}.subs({x}, {p}), {p})")


def _min_reference(f) -> str:
    """By another route: the completed square, h = -B/(2A), k = C - B^2/(4A), with exact rationals."""
    (x,) = R.letters(f.node)
    A, B, C = (sympy.Rational(c) for c in sympy.Poly(f.atom.value, sympy.Symbol(x)).all_coeffs())
    return str((C - B ** 2 / (4 * A), -B / (2 * A)))


def _quad_text(rng: random.Random) -> str:
    """7.5's written forms: `x² + bx + c`, or `(x − a)² + (x − b)² + c`, from border-drawn integers."""
    if rng.randrange(2):
        h, k = _b7_int(rng, small=40), _b7_int(rng)
        return R.poly_text("x", [1, -2 * h, h * h + k], power="²")
    a, b, c = _b7_int(rng, small=30), _b7_int(rng, small=30), _b7_int(rng, small=30)
    sq = [f"(x{R.plus_term(-v)})²" if v else "(x)²" for v in (a, b)]
    return f"{sq[0]} + {sq[1]}{R.plus_term(c)}"


def _min_parity(rng: random.Random) -> R.Case:
    body = _quad_text(rng)
    if rng.randrange(2):
        return R.Case(f"Find the minimum of ${body}$?", "quadratic_min(m1)")
    return R.Case(f"For real $x$, find the smallest value of ${body}$?", "quadratic_min(m2)")


@register
def quadratic_min() -> Op:
    return Op(
        name="quadratic_min",
        params=(("f", T("Expr")),),
        result_type=_EXTREMUM,
        python_emitters=(Emitter("m = minimum(f, x); (m, solve(Eq(f, m), x)[0])",
                                 lambda f: _extremum_level("minimum", *_convex_quadratic(f))),
                         Emitter("p = solve(diff(f, x), x)[0]; (f(p), p)",
                                 lambda f: _extremum_stationary(*_convex_quadratic(f)))),
        comparator="record",
        why="the `minimum` (the `smallest value`) of a quadratic with a positive leading coefficient over the reals "
            "and the point that attains it: `sympy.minimum`, or the stationary point of f' = 0",
        words=("minimum", "smallest value"),
        parity=_min_parity,
        reference=_min_reference,
        module="algebra",
    )


# ---------------------------------------------------------------- max_product_fixed_sum (7.5)


def _product_parts(t, c) -> tuple:
    """(x, y, the constraint's source) of the target `xy` and the fixed sum: an equation `x + y = s`, or the
    number s when the question states the sum in words (`have sum $s$`)."""
    names = R.letters(t.node)
    X = [sympy.Symbol(n) for n in names]
    if len(names) != 2 or sympy.expand(t.atom.value - X[0] * X[1]) != 0:
        raise NotApplicable(f"{t.atom.text!r} is not the product of two letters")
    x, y = names
    v = c.atom.value
    if isinstance(v, sympy.Equality):
        if sympy.expand(v.lhs - X[0] - X[1]) != 0 or v.rhs.free_symbols:
            raise NotApplicable(f"{c.atom.text!r} is not `{x} + {y} = s`")
        return x, y, c.py
    if getattr(v, "free_symbols", {x}):
        raise NotApplicable(f"{c.atom.text!r} is neither `{x} + {y} = s` nor a number")
    return x, y, f"sympy.Eq({x} + {y}, {c.py})"


def _product_body(t, c) -> tuple:
    x, y, cons = _product_parts(t, c)
    return x, f"({t.py}).subs({y}, sympy.solve({cons}, {y})[0])"


def _product_level(t, c) -> Prog:
    return _extremum_level("maximum", *_product_body(t, c))


def _product_stationary(t, c) -> Prog:
    return _extremum_stationary(*_product_body(t, c))


def _product_reference(t, c) -> str:
    """By another route: AM-GM, xy <= (s/2)^2 with equality at x = y = s/2."""
    v = c.atom.value
    s = sympy.Rational(v.rhs if isinstance(v, sympy.Equality) else v)
    return str(((s / 2) ** 2, s / 2))


def _product_parity(rng: random.Random) -> R.Case:
    s = R.signed(_b7_int(rng, small=40))
    form = rng.randrange(3)
    if form == 0:
        return R.Case(f"Find the maximum of $xy$ when $x,y$ are real and $x + y = {s}$?", "max_product_fixed_sum(m1, m3)")
    if form == 1:
        return R.Case(f"Real numbers $x,y$ have sum ${s}$. Find the maximum of $xy$?", "max_product_fixed_sum(m3, m2)")
    return R.Case(f"Given $x + y = {s}$ for real $x,y$, find the largest possible value of $xy$?",
                  "max_product_fixed_sum(m3, m1)")


@register
def max_product_fixed_sum() -> Op:
    return Op(
        name="max_product_fixed_sum",
        params=(("t", T("Expr")), ("c", T("Any"))),
        result_type=_EXTREMUM,
        python_emitters=(Emitter("y from the sum; m = maximum(f, x); (m, solve(Eq(f, m), x)[0])", _product_level),
                         Emitter("y from the sum; p = solve(diff(f, x), x)[0]; (f(p), p)", _product_stationary)),
        comparator="record",
        why="the `maximum` of the product xy of two reals with a fixed `sum`: substitute y from the sum, then the "
            "maximum of the quadratic in x and its point (x = y there)",
        words=("maximum", "sum"),
        parity=_product_parity,
        reference=_product_reference,
        module="algebra",
    )
