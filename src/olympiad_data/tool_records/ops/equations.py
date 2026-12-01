"""Equation ops (Spec 03 §3.3, task T-303; design: op-table.md §2.2).

`solve_for` (the seed op, T-242) is the one solution of an equation for a
named unknown, through the canonical equation form of root CLAUDE.md,
`sympy.solve(sympy.Eq(lhs, rhs), x)` (282 templates of band 5 and 198 of band
6 print its first element; op-inventory.md §1). The others:

    slope_intercept                                      a linear equation as y = mx + b (5.10.2)
    zeros, roots, solution_set, piecewise_solve          the solutions of one equation
    solve_inequality, solve_compound                     the real solution set of inequalities
    k_two_real_roots, k_no_real_roots, k_repeated_root   a parameter by the discriminant (6.19.1)
    linsolve                                             a linear system (6.6)
    arith_find_d, arith_find_n, geom_find_ratio          sequences (6.15)
    transformed_point                                    a point under g(x) = a f(x + h) + k (6.17.2)
    inverse_function                                     the inverse of a one-to-one function (6.14.2, 6.14.3)
    other_root, integral_roots                           Vieta (16.5)

A set of reals prints as the sympy set (`Interval.open(-7, oo)`, `Union(...)`,
`{-12, -2}`), never as its `.args` (DESIGN-GUIDE N-27); the `realset`
comparator reads it against the DSL's `x > −7`, `−1 < y < 7`, `x = −6, 11`.

The op table designs eighteen ops here; this module registers all eighteen
and one it does not design (S3-3A notes in op-table §2.2):
`slope_intercept`, because 5.10.2 answers an equation (`p = −3G − 16/3`) and
`solve_for` prints a value. `inverse_function` (6.14.2, 6.14.3) needs a swap
letter (`w`) the question does not write: the lane declares it
(`declare: letters=w`), the compiler passes it to the op (`Op.fresh`), and L93
reads it as a lane-fixed name (`compile.declared_template`, S3-CG).
"""
from __future__ import annotations

import ast
import random

import sympy

from olympiad_data.core.text_norm import RENDER_MINUS as _MINUS
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.ops.arith import substitute
from olympiad_data.tool_records.ops.registry import Emitter, NotApplicable, Op, Prog, T, register


def _target(v) -> str:
    """The unknown's name: a letter `vN`, or a math span that is one letter (`... for $r$`, `mN`). A literal
    equation names its unknown in a span of its own, and that span's letter index moves with the letter count of
    the equation (5.8.x, 6.13.x), so the op line names the span (W-56, T-602)."""
    atom = v.atom
    if isinstance(atom, TR.Letter):
        return atom.name
    node = getattr(atom, "node", None)
    if node is None or node.kind != "sym":
        raise NotApplicable(f"the unknown {getattr(atom, 'text', atom)!r} is not one letter")
    return node.text


def _unknown(e, v) -> tuple:
    """(the unknown's name, whether the program declares it real). The equation
    must hold the unknown, or `solve` returns [] and `[0]` fails.

    A polynomial equation of degree 2 or more in it has more than one solution, so
    `[0]` would pick one by sympy's order, not by the question (`i² + G = p` printed
    the negative root): that is the `roots` op's question.

    An equation that is not polynomial in the unknown (an exponential `2ℯ^(2y) = 10`,
    a power with the unknown in the exponent `2^x = 8`) is solved for a REAL unknown
    (DESIGN-GUIDE N-60): a sympy symbol is complex unless declared real, and over the
    complex numbers `ℯ^(2y) = 5` has the solutions log(5)/2 + iπk, so `solve(...)[0]`
    printed `log(5)/2 + I*pi`. The op proves the real solution is one value before it
    indexes `[0]`; otherwise it steps aside."""
    x = _target(v)
    eq = e.atom.value
    if x not in {str(s) for s in eq.free_symbols}:
        raise NotApplicable(f"the equation {e.atom.text!r} has no {x!r}")
    diff = eq.lhs - eq.rhs
    if diff.is_polynomial(sympy.Symbol(x)):
        if sympy.degree(diff, sympy.Symbol(x)) > 1:
            raise NotApplicable(f"{e.atom.text!r} has degree {sympy.degree(diff, sympy.Symbol(x))} in {x}: more than one solution")
        return x, False
    count = len(_real_solutions(eq, x))
    if count != 1:
        raise NotApplicable(f"{e.atom.text!r} is not polynomial in {x} and has {count} real solutions, not one (N-60)")
    return x, True


def _real_solutions(eq, x: str) -> list:
    """`sympy.solve` of the equation for a real `x` (the program's own call, in-process)."""
    real = sympy.Symbol(x, real=True)
    return sympy.solve(eq.subs(sympy.Symbol(x), real), real)


def _real_line(x: str, real: bool) -> tuple:
    """The statement that declares the unknown real, when the op solves over the reals."""
    return (f"{x} = sympy.symbols({x!r}, real=True)",) if real else ()


def _solve_eq(e, v) -> Prog:
    """The canonical form: `sympy.solve(sympy.Eq(lhs, rhs), x)[0]`."""
    x, real = _unknown(e, v)
    return Prog(_real_line(x, real), f"sympy.solve({e.py}, {x})[0]")


def _solve_difference(e, v) -> Prog:
    """`sympy.solve(lhs - rhs, x)[0]`: sympy solves an expression for its
    zeros. For `lhs = 0` the program writes `lhs` alone, and the `0` it
    assumes is consumed (not an ungrounded drop; the L30 wording rule).
    Not applicable when the right side prints with a leading minus: the
    difference would read `lhs - -132`, which no careful engineer writes
    (S3-2D ship hand-read, 5.7.2 seed 1); the Eq form serves that draw."""
    x, real = _unknown(e, v)
    lhs, rhs = e.sides
    if e.rhs_is_zero:
        return Prog(_real_line(x, real), f"sympy.solve({lhs}, {x})[0]", consumed=("0",))
    if rhs.lstrip().startswith("-"):
        raise NotApplicable(f"the right side {rhs!r} is negative: the difference would print a double minus")
    return Prog(_real_line(x, real), f"sympy.solve({lhs} - ({rhs}), {x})[0]")


def _solve_reference(e, v) -> str:
    """The polynomial case: the one solution of `solve`. The transcendental case (N-60): the one real
    solution, checked by a route the emitters do not take: `solveset` over the reals must hold exactly one
    value, and it must equal the printed one (a complex root or a second real root fails the oracle)."""
    eq, x = e.atom.value, _target(v)
    if (eq.lhs - eq.rhs).is_polynomial(sympy.Symbol(x)):
        return str(sympy.solve(eq, sympy.Symbol(x))[0])
    (sol,) = _real_solutions(eq, x)
    real = sympy.Symbol(x, real=True)
    over_reals = sympy.solveset(eq.subs(sympy.Symbol(x), real), real, sympy.S.Reals)
    if not (isinstance(over_reals, sympy.FiniteSet) and len(over_reals) == 1
            and sympy.simplify(next(iter(over_reals)) - sol) == 0):
        raise AssertionError(f"{e.atom.text!r}: solve gives {sol}, solveset over the reals {over_reals}")
    return str(sol)


_LETTERS = "xyzntkmpw"
_COEF = ["", "2", "3", "−4", "5", "7", "−1", "12", "1/2", "0.5", "3/4"]


def _side(rng: random.Random, v: str) -> str:
    a, b = rng.choice(_COEF), rng.choice(["1", "4", "9", "15", "18", "22", "100", "1/3", "2.5"])
    return f"{a}{v} {rng.choice(['+', '−'])} {b}"


def _solve_parity(rng: random.Random) -> tuple:
    v = rng.choice(_LETTERS)
    kind = rng.randrange(5)
    if kind == 3:  # 6.10.6 `aℯ^(kx) = c` (a 1-5, k 1-3, c a multiple of a): the real solution (N-60)
        a, k = rng.randint(1, 5), rng.randint(1, 3)
        exp = v if k == 1 else f"({k}{v})"
        return f"Solve ${'' if a == 1 else a}ℯ^{exp} = {a * rng.randint(2, 40):,}$.", "solve_for(m1, v1)"
    if kind == 4:  # 6.10.4 `b^x = c` (b 2-9, c a power of b or its reciprocal, exponent -4..5)
        b, n = rng.randint(2, 9), rng.randint(-4, 5)
        rhs = f"{b ** n:,}" if n >= 0 else f"1/{b ** -n:,}"
        return f"Solve ${b}^{v} = {rhs}$.", "solve_for(m1, v1)"
    if kind == 0:
        span = f"{_side(rng, v)} = {rng.choice(['0', '7', '−13', '1,098', '5/6'])}"
    elif kind == 1:
        span = f"{_side(rng, v)} = {rng.choice(['9', '−2', '6'])}{v} {rng.choice(['+', '−'])} {rng.choice(['14', '3', '1/2'])}"
    else:
        span = f"{rng.choice(['2', '3', '−5'])}({v} {rng.choice(['+', '−'])} {rng.choice(['4', '11'])}) = {rng.choice(['8', '−30', '0'])}"
    if rng.randrange(2):  # the unknown named by its own span (5.8.x, 6.13.x literal equations)
        return f"Solve ${span}$ for ${v}$.", "solve_for(m1, m2)"
    return f"Solve ${span}$ for ${v}$.", "solve_for(m1, v1)"


@register
def solve_for() -> Op:
    return Op(
        name="solve_for",
        # `v` is a letter (`v1`) or a span that is one letter (`m2` of "for $r$"); an `Expr` parameter takes both,
        # and `_target` refuses a span that is not one letter (NotApplicable, the draw's `no_emitter`)
        params=(("e", T("Eq")), ("v", T("Expr"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("sympy.solve(sympy.Eq(lhs, rhs), x)[0]", _solve_eq),
                         Emitter("sympy.solve(lhs - rhs, x)[0]", _solve_difference)),
        comparator="expr",
        why="the one solution of an equation for its named unknown; asked by `solve`, `solve for`, "
            "`find the root`, `the unknown` over one equation",
        words=("solve", "solve for", "find the root", "the unknown"),
        parity=_solve_parity,
        reference=_solve_reference,
        module="equations",
    )


# ---------------------------------------------------------------- shared helpers







def _one_unknown(e, v) -> str:
    """The unknown's name; the span must name no other letter."""
    names = {str(s) for s in R.value(e.node).free_symbols}
    if names != {v.atom.name}:
        raise NotApplicable(f"the span names {sorted(names)}, not the one unknown {v.atom.name!r}")
    return v.atom.name


def _difference(e) -> tuple:
    """(source, consumed) of `lhs - rhs` for an equation: `lhs` alone for `lhs = 0`
    (the 0 consumed), a negative right side folded (`lhs + 9`, never `lhs - -9`, N-38)."""
    lhs, rhs = e.sides
    if e.rhs_is_zero:
        return lhs, ("0",)
    return R.sub(lhs, rhs), ()


def _relations(c) -> tuple:
    """('And' | 'Or', [relation source, ...]) of a chain or a disjunction span."""
    node = ast.parse(c.py, mode="eval").body
    if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in {"And", "Or"}):
        raise NotApplicable("not a chain or a disjunction of relations")
    return node.func.attr, [ast.unparse(a) for a in node.args]


# ---------------------------------------------------------------- slope_intercept (5.10.2)


def _slope_intercept_eq(e, y) -> Prog:
    return Prog((), f"sympy.Eq({y.atom.name}, sympy.solve({e.py}, {_two_letters(e, y)})[0])")


def _slope_intercept_difference(e, y) -> Prog:
    Y = _two_letters(e, y)
    diff, consumed = _difference(e)
    return Prog((), f"sympy.Eq({Y}, sympy.solve({diff}, {Y})[0])", consumed=consumed)


def _two_letters(e, y) -> str:
    """The dependent letter of a linear equation in two letters."""
    names = {str(s) for s in e.atom.value.free_symbols}
    Y = y.atom.name
    if len(names) != 2 or Y not in names:
        raise NotApplicable(f"{e.atom.text!r} is not an equation in {Y} and one other letter")
    diff = e.atom.value.lhs - e.atom.value.rhs
    if any(sympy.degree(diff, sympy.Symbol(n)) != 1 for n in names):
        raise NotApplicable(f"{e.atom.text!r} is not linear in both letters")
    return Y


def _slope_intercept_reference(e, y) -> str:
    Y = sympy.Symbol(y.atom.name)
    return str(sympy.Eq(Y, sympy.solve(e.atom.value, Y)[0]))


def _slope_intercept_parity(rng: random.Random) -> tuple:
    x, y = rng.sample("xyGpUvgjqVtdωμ", 2)
    a, b = rng.choice([k for k in range(-12, 13) if k]), rng.choice([k for k in range(-12, 13) if k])
    lhs = f"{R.poly_text(x, [a, 0])} {'+' if b > 0 else _MINUS} {abs(b) if abs(b) != 1 else ''}{y}"
    words = rng.choice(["Change ${e}$ to slope-intercept form?", "Rewrite ${e}$ into y = mx + b form?"])
    return words.format(e=f"{lhs} = {R.signed(rng.randint(-40, 40))}"), "slope_intercept(m1, v2)"


@register
def slope_intercept() -> Op:
    return Op(
        name="slope_intercept",
        params=(("e", T("Eq")), ("y", T("Symbol"))),
        result_type=T("Eq"),
        python_emitters=(Emitter("Eq(y, solve(Eq(l, r), y)[0])", _slope_intercept_eq),
                         Emitter("Eq(y, solve(l - r, y)[0])", _slope_intercept_difference)),
        comparator="lexpr",
        why="a linear equation in two letters written in `slope-intercept form` (`y = mx + b`): the dependent "
            "letter equals the solution for it; the answer is the equation, not the value",
        words=("slope-intercept form", "y = mx + b"),
        parity=_slope_intercept_parity,
        reference=_slope_intercept_reference,
        module="equations",
    )


# ---------------------------------------------------------------- zeros (6.17.1)


def _zeros_solveset(f) -> Prog:
    _, x, body = f.function()
    return Prog((), f"sympy.solveset({R.src(body)}, {x}, sympy.S.Reals)")


def _zeros_real_roots(f) -> Prog:
    """The real roots of a polynomial, repeated roots once (a set)."""
    _, x, body = f.function()
    return Prog((), f"sympy.FiniteSet(*sympy.real_roots({R.src(body)}, {x}))")


def _zeros_reference(f) -> str:
    _, x, body = f.function()
    return str(sympy.solveset(R.value(body), sympy.Symbol(x), sympy.S.Reals))


def _quadratic_q(rng: random.Random) -> str:
    """`q(x) = ...` with real, rational or no real zeros, numbers as 6.17.1 writes them."""
    a = rng.choice([1, -1, 2, -4, 10, -12])
    r, s = rng.choice([0, 1, -1, 99, -99, 999, 1000]), rng.choice([0, 1, 10, -10, 999])
    if rng.random() < 0.7:
        return f"q(x) = {R.poly_text('x', [a, -a * (r + s), a * r * s], '²')}"
    return f"q(x) = {R.poly_text('x', [a, 0, a * rng.randint(1, 50)], '²')}"


def _zeros_parity(rng: random.Random) -> tuple:
    return R.Case(f"Find the x-intercepts of ${_quadratic_q(rng)}$?", "zeros(m1)", declare="functions=all")


@register
def zeros() -> Op:
    return Op(
        name="zeros",
        params=(("f", T("Eq")),),
        result_type=T("RealSet"),
        python_emitters=(Emitter("solveset(q, x, Reals)", _zeros_solveset),
                         Emitter("FiniteSet(*real_roots(q, x))", _zeros_real_roots)),
        comparator="realset",
        why="the real zeros of a function, its `x-intercepts`, as a set (a repeated zero once)",
        words=("x-intercepts",),
        parity=_zeros_parity,
        reference=_zeros_reference,
        module="equations",
    )


# ---------------------------------------------------------------- roots (6.3.7, 6.5)


def _roots_eq(e, v) -> Prog:
    _one_unknown(e, v)
    return Prog((), f"sympy.solve({e.py}, {v.atom.name})")


def _roots_difference(e, v) -> Prog:
    _one_unknown(e, v)
    diff, consumed = _difference(e)
    return Prog((), f"sympy.solve({diff}, {v.atom.name})", consumed=consumed)


def _roots_reference(e, v) -> str:
    return str(sympy.solve(e.atom.value, sympy.Symbol(v.atom.name)))


def _roots_parity(rng: random.Random) -> tuple:
    v = rng.choice("xyntz")
    kind = rng.randrange(3)
    if kind == 0:  # integer roots
        r, s = rng.randint(-99, 99), rng.randint(-99, 99)
        coeffs = [1, -(r + s), r * s]
    elif kind == 1:  # completing the square: irrational roots
        coeffs = [1, rng.randint(-99, 99), rng.randint(-99, 99)]
    else:  # a leading coefficient
        a, r, s = rng.randint(2, 6), rng.randint(-12, 12), rng.randint(-12, 12)
        coeffs = [a, -a * (r + s) + rng.choice([0, 1]), a * r * s]
    rhs = rng.choice(["0", "0", R.signed(rng.randint(-50, 50))])
    lead = rng.choice(["Find all roots of", "Determine the solution set for", "Solve"])
    return f"{lead} ${R.poly_text(v, coeffs)} = {rhs}$.", "roots(m1, v1)"


@register
def roots() -> Op:
    return Op(
        name="roots",
        params=(("e", T("Eq")), ("v", T("Symbol"))),
        result_type=T("List[Expr]"),
        python_emitters=(Emitter("solve(Eq(l, r), v)", _roots_eq),
                         Emitter("solve(l - r, v)", _roots_difference)),
        comparator="realset",
        why="every solution of a polynomial equation as the list sympy.solve returns; asked by `find all roots`, "
            "`solve`, `solution set`, `completing the square`",
        words=("find all roots", "solve", "solution set", "completing the square"),
        parity=_roots_parity,
        reference=_roots_reference,
        module="equations",
    )


# ---------------------------------------------------------------- piecewise_solve (6.16.2)


def _piecewise_parts(f, e) -> tuple:
    """(x, the piecewise source, the value source) of `f(x) = {..}`, `f(x) = c`."""
    name, x, body = f.function()
    if body.kind != "piecewise":
        raise NotApplicable("the function is not piecewise")
    en = e.node
    if en.kind != "rel" or en.text != "=" or en.args[0] != f.node.args[0]:
        raise NotApplicable(f"the second span is not `{name}({x}) = c`")
    return x, R.src(body), R.src(en.args[1])


def _piecewise_eq(f, e) -> Prog:
    x, pw, c = _piecewise_parts(f, e)
    return Prog((), f"sympy.solve(sympy.Eq({pw}, {c}), {x})")


def _piecewise_difference(f, e) -> Prog:
    x, pw, c = _piecewise_parts(f, e)
    return Prog((), f"sympy.solve({R.sub(pw, c)}, {x})")


def _piecewise_reference(f, e) -> str:
    _, x, body = f.function()
    return str(sympy.solve(sympy.Eq(R.value(body), R.value(e.node.args[1])), sympy.Symbol(x)))


def _piece(rng: random.Random) -> str:
    a, b = rng.choice([1, 2, 3, 4, -1, -2]), rng.randint(-9, 9)
    return R.poly_text("x", [a, b])


def _piecewise_parity(rng: random.Random) -> tuple:
    c, t = rng.randint(-20, 20), rng.randint(-6, 6)
    op1, op2 = rng.choice([("<", "≥"), ("≤", ">")])
    pw = f"{{{_piece(rng)}, x {op1} {R.signed(t)}; {_piece(rng)}, x {op2} {R.signed(t)}}}"
    q = rng.choice(["Find the root of $f(x) = {pw}$, $f(x) = {c}$?", "At what value does $f(x) = {pw}$, $f(x) = {c}$ hold?"])
    return R.Case(q.format(pw=pw, c=R.signed(c)), "piecewise_solve(m1, m2)", declare="functions=all")


@register
def piecewise_solve() -> Op:
    return Op(
        name="piecewise_solve",
        params=(("f", T("Eq")), ("e", T("Eq"))),
        result_type=T("List[Expr]"),
        python_emitters=(Emitter("solve(Eq(Piecewise, c), x)", _piecewise_eq),
                         Emitter("solve(Piecewise - c, x)", _piecewise_difference)),
        comparator="realset",
        why="solve f(x) = c for a piecewise f (sympy keeps a solution only inside its piece's condition); asked by "
            "`find the root`, `at what value does` f(x) = c `hold`",
        words=("find the root", "at what value does", "hold"),
        parity=_piecewise_parity,
        reference=_piecewise_reference,
        module="equations",
    )


# ---------------------------------------------------------------- solution_set (6.10.4-6.10.6, 6.12.2)


def _set_solveset(e, v) -> Prog:
    x = _one_unknown(e, v)
    return Prog((), f"sympy.solveset({e.py}, {x}, sympy.S.Reals)")


def _set_as_set(e, v) -> Prog:
    _one_unknown(e, v)
    return Prog((), R.expr(f"({e.py}).as_set()"))


def _solution_set_reference(e, v) -> str:
    return str(sympy.solveset(e.atom.value, sympy.Symbol(v.atom.name), sympy.S.Reals))


def _solution_set_parity(rng: random.Random) -> tuple:
    kind = rng.randrange(3)
    if kind == 0:
        b, c = rng.randint(2, 20), rng.randint(2, 999)
        return f"Solve log-symbolic ${b}^x={c}$", "solution_set(m1, v1)"
    if kind == 1:
        k, c = rng.randint(2, 50), rng.randint(2, 99)
        return R.Case(f"Solve natural-log-symbolic $e^{{{k}x}}={c}$", "solution_set(m1, v2)", declare="euler=yes")
    a, b, c = rng.choice([1, 2, 3, 5]), rng.randint(-40, 40), rng.randint(0, 40)
    return f"Find the root of $|{R.poly_text('x', [a, b])}| = {c}$?", "solution_set(m1, v1)"


@register
def solution_set() -> Op:
    return Op(
        name="solution_set",
        params=(("e", T("Eq")), ("v", T("Symbol"))),
        result_type=T("RealSet"),
        python_emitters=(Emitter("solveset(Eq, v, Reals)", _set_solveset),
                         Emitter("Eq(...).as_set()", _set_as_set)),
        comparator="realset",
        why="the real solution set of an equation in one unknown (an absolute value equation, an exponential "
            "equation over the reals); asked by `solve`, `find the root`, `solution set`",
        words=("solve", "find the root", "solution set"),
        parity=_solution_set_parity,
        reference=_solution_set_reference,
        module="equations",
    )


# ---------------------------------------------------------------- inequalities (6.12, 6.18)


def _ineq_solveset(r, v) -> Prog:
    x = _one_unknown(r, v)
    return Prog((), f"sympy.solveset({r.py}, {x}, sympy.S.Reals)")


def _ineq_as_set(r, v) -> Prog:
    _one_unknown(r, v)
    return Prog((), R.expr(f"({r.py}).as_set()"))


def _ineq_univariate(r, v) -> Prog:
    x = _one_unknown(r, v)
    return Prog((), f"sympy.solve_univariate_inequality({r.py}, {x}, relational=False)")


def _ineq_reference(r, v) -> str:
    return str(sympy.solveset(r.atom.value, sympy.Symbol(v.atom.name), sympy.S.Reals))


_RELS = ["<", ">", "\\leq", "\\geq", "≤", "≥"]


def _ineq_parity(rng: random.Random) -> tuple:
    kind = rng.randrange(4)
    rel = rng.choice(_RELS)
    if kind == 0:
        lhs = R.poly_text("x", [rng.choice([1, 2, 3, -3, 34, -5]), rng.randint(-99, 99)])
    elif kind == 1:
        lhs = f"\\frac{{x}}{{{R.signed(rng.choice([-71, -5, 2, 34]))}}}"
    elif kind == 2:  # a positive bound: sympy decides `|..| < -c` when it builds it (no unknown left, N-5)
        return (f"Solve the inequality $|x {rng.choice(['+', '-'])} {rng.randint(1, 999)}| {rel} {rng.randint(1, 999)}$",
                "solve_inequality(m1, v1)")
    else:
        r, s = rng.randint(-20, 20), rng.randint(-20, 20)
        lhs = R.poly_text("x", [1, -(r + s), r * s])
        return f"Solve the inequality ${lhs} {rel} 0$", "solve_inequality(m1, v1)"
    return f"Solve the inequality ${lhs} {rel} {R.signed(rng.randint(-999, 999))}$", "solve_inequality(m1, v1)"


@register
def solve_inequality() -> Op:
    return Op(
        name="solve_inequality",
        params=(("r", T("Rel")), ("v", T("Symbol"))),
        result_type=T("RealSet"),
        python_emitters=(Emitter("solveset(r, v, Reals)", _ineq_solveset),
                         Emitter("(r).as_set()", _ineq_as_set),
                         Emitter("solve_univariate_inequality(r, v, relational=False)", _ineq_univariate)),
        comparator="realset",
        why="the real solution set of one inequality, an Interval or a Union (never its `.args`, N-27); asked by "
            "`solve the inequality`, `find all values satisfying`, `solve`, `find the root`",
        words=("solve the inequality", "find all values satisfying", "solve", "find the root"),
        parity=_ineq_parity,
        reference=_ineq_reference,
        module="equations",
    )


def _compound_as_set(c, v) -> Prog:
    _one_unknown(c, v)
    return Prog((), R.expr(f"({c.py}).as_set()"))


def _compound_solvesets(c, v) -> Prog:
    x = _one_unknown(c, v)
    kind, rels = _relations(c)
    combine = "sympy.Intersection" if kind == "And" else "sympy.Union"
    parts = ", ".join(f"sympy.solveset({r}, {x}, sympy.S.Reals)" for r in rels)
    return Prog((), f"{combine}({parts})")


def _compound_reference(c, v) -> str:
    return str(c.atom.value.as_set())


def _compound_parity(rng: random.Random) -> tuple:
    v = rng.choice("xyzt")
    a, b = rng.choice([1, 2, 3, 5, -2]), rng.randint(-9, 9)
    inner = R.poly_text(v, [a, b])
    lo, hi = sorted(rng.sample(range(-40, 41), 2))
    if rng.random() < 0.5:
        return f"Find the root of ${R.signed(lo)} < {inner} < {R.signed(hi)}$?", "solve_compound(m1, v1)"
    return (f"Find the root of ${inner} < {R.signed(lo)} or {inner} > {R.signed(hi)}$?", "solve_compound(m1, v1)")


@register
def solve_compound() -> Op:
    return Op(
        name="solve_compound",
        params=(("c", T("Compound")), ("v", T("Symbol"))),
        result_type=T("RealSet"),
        python_emitters=(Emitter("And/Or(...).as_set()", _compound_as_set),
                         Emitter("Intersection/Union of solvesets", _compound_solvesets)),
        comparator="realset",
        why="a compound inequality: a chain `a < f(x) < b` (and) is the intersection of the solution sets, "
            "`... or ...` their union; asked by `solve`, `find the root`",
        words=("solve", "find the root", "or"),
        parity=_compound_parity,
        reference=_compound_reference,
        module="equations",
    )


# ---------------------------------------------------------------- a parameter by the discriminant (6.19.1)


def _quadratic_in(e, k) -> tuple:
    """(polynomial source, variable, consumed) of `<quadratic in x with parameter k> = 0`."""
    names = [s for s in R.letters(e.node) if s != k.atom.name]
    if len(names) != 1 or k.atom.name not in R.letters(e.node):
        raise NotApplicable("the equation is not in one variable and the parameter")
    x = names[0]
    diff, consumed = _difference(e)
    if sympy.degree(R.value(e.node.args[0]) - R.value(e.node.args[1]), sympy.Symbol(x)) != 2:
        raise NotApplicable("not a quadratic")
    return diff, x, consumed


def _disc_set(rel: str, form: str):
    def build(e, k) -> Prog:
        p, x, consumed = _quadratic_in(e, k)
        cond = f"sympy.discriminant({p}, {x}) {rel} 0"
        K = k.atom.name
        text = {"solveset": f"sympy.solveset({cond}, {K}, sympy.S.Reals)",
                "as_set": R.expr(f"({cond}).as_set()"),
                "univariate": f"sympy.solve_univariate_inequality({cond}, {K}, relational=False)"}[form]
        return Prog((), text, consumed=consumed)
    return build


def _disc_reference(rel):
    def ref(e, k) -> str:
        p, x, _ = _quadratic_in(e, k)
        d = sympy.discriminant(R.value(e.node.args[0]) - R.value(e.node.args[1]), sympy.Symbol(x))
        cond = d > 0 if rel == ">" else d < 0
        return str(sympy.solveset(cond, sympy.Symbol(k.atom.name), sympy.S.Reals))
    return ref


def _disc_question(rng: random.Random, tail: str) -> str:
    v = rng.choice("xytn")
    lane_values = [0, 1, -1, 10, -10, 23, 100, -100, 999]  # the 6.19.1 lanes' coefficients, then any
    b = rng.choice(lane_values) if rng.random() < 0.3 else rng.randint(-150, 150)
    lin = "" if b == 0 else f" {'+' if b > 0 else _MINUS} {R.signed(abs(b))}{v}"
    return f"For which $k$ does ${v}^2{lin} + k = 0$ have {tail}?"


def _disc_op(name: str, rel: str, tail: str, words: tuple, why: str) -> Op:
    return Op(
        name=name,
        params=(("e", T("Eq")), ("k", T("Symbol"))),
        result_type=T("RealSet"),
        python_emitters=(Emitter(f"solveset(discriminant {rel} 0)", _disc_set(rel, "solveset")),
                         Emitter(f"(discriminant {rel} 0).as_set()", _disc_set(rel, "as_set")),
                         Emitter(f"solve_univariate_inequality(discriminant {rel} 0)", _disc_set(rel, "univariate"))),
        comparator="realset",
        why=why,
        words=words,
        parity=lambda rng: (_disc_question(rng, tail), f"{name}(m2, v1)"),
        reference=_disc_reference(rel),
        module="equations",
    )


@register
def k_two_real_roots() -> Op:
    return _disc_op("k_two_real_roots", ">", "two real roots", ("for which", "two real roots"),
                    "the parameter values `for which` a quadratic has `two real roots`: discriminant > 0")


@register
def k_no_real_roots() -> Op:
    return _disc_op("k_no_real_roots", "<", "no real roots", ("for which", "no real roots"),
                    "the parameter values `for which` a quadratic has `no real roots`: discriminant < 0")


def _repeated(form: str):
    def build(e, k) -> Prog:
        p, x, consumed = _quadratic_in(e, k)
        d = f"sympy.discriminant({p}, {x})"
        text = f"sympy.solve({d}, {k.atom.name})" if form == "zero" else f"sympy.solve(sympy.Eq({d}, 0), {k.atom.name})"
        return Prog((), text, consumed=consumed)
    return build


def _repeated_reference(e, k) -> str:
    _, x, _ = _quadratic_in(e, k)
    d = sympy.discriminant(R.value(e.node.args[0]) - R.value(e.node.args[1]), sympy.Symbol(x))
    return str(sympy.solve(d, sympy.Symbol(k.atom.name)))


@register
def k_repeated_root() -> Op:
    return Op(
        name="k_repeated_root",
        params=(("e", T("Eq")), ("k", T("Symbol"))),
        result_type=T("List[Expr]"),
        python_emitters=(Emitter("solve(discriminant, k)", _repeated("zero")),
                         Emitter("solve(Eq(discriminant, 0), k)", _repeated("eq"))),
        comparator="realset",
        why="the parameter value `for which` a quadratic has `one repeated real root`: discriminant = 0",
        words=("for which", "one repeated real root"),
        parity=lambda rng: (_disc_question(rng, "one repeated real root"), "k_repeated_root(m2, v1)"),
        reference=_repeated_reference,
        module="equations",
    )


# ---------------------------------------------------------------- linsolve (6.6)


def _system(e1, e2, x, y) -> tuple:
    X, Y = x.atom.name, y.atom.name
    for e in (e1, e2):
        if not set(R.letters(e.node)) <= {X, Y}:
            raise NotApplicable(f"an equation names a letter other than {X}, {Y}")
    return X, Y


def _linsolve_eqs(e1, e2, x, y) -> Prog:
    X, Y = _system(e1, e2, x, y)
    return Prog((), f"sympy.linsolve([{e1.py}, {e2.py}], [{X}, {Y}])")


def _linsolve_exprs(e1, e2, x, y) -> Prog:
    """linsolve over expressions equal to zero: each `lhs - rhs` (the 0 of `lhs = 0` consumed)."""
    X, Y = _system(e1, e2, x, y)
    parts, consumed = [], []
    for e in (e1, e2):
        diff, c = _difference(e)
        parts.append(diff)
        consumed += c
    return Prog((), f"sympy.linsolve([{parts[0]}, {parts[1]}], [{X}, {Y}])", consumed=tuple(consumed))


def _linsolve_matrix(e1, e2, x, y) -> Prog:
    """The (A, b) form: linear_eq_to_matrix builds A and b from the equations the question states."""
    X, Y = _system(e1, e2, x, y)
    a, b = R.fresh([X, Y], "A", "b")
    return Prog((f"{a}, {b} = sympy.linear_eq_to_matrix([{e1.py}, {e2.py}], [{X}, {Y}])",),
                f"sympy.linsolve(({a}, {b}), [{X}, {Y}])")


def _linsolve_reference(e1, e2, x, y) -> str:
    X, Y = sympy.Symbol(x.atom.name), sympy.Symbol(y.atom.name)
    return str(sympy.linsolve([e1.atom.value, e2.atom.value], [X, Y]))


def _linear_eq(rng: random.Random, sx: int, sy: int) -> str:
    a, b = rng.choice([1, 2, 3, 4, 5, -1, -3]), rng.choice([1, 2, 3, 4, 5, -2, -4])
    return f"{R.poly_text('x', [a, 0])} {'+' if b > 0 else _MINUS} {abs(b) if abs(b) != 1 else ''}y = {R.signed(a * sx + b * sy)}"


def _linsolve_parity(rng: random.Random) -> tuple:
    sx, sy = rng.randint(-12, 12), rng.randint(-12, 12)
    e1, e2 = _linear_eq(rng, sx, sy), _linear_eq(rng, sx, sy)
    if rng.random() < 0.5:
        return f"Solve the system ${e1}$, ${e2}$ by eliminating $x$.", "linsolve(m1, m2, v1, v2)"
    return f"Find $(x,y)$ satisfying ${e1}$ and ${e2}$.", "linsolve(m2, m3, v1, v2)"


@register
def linsolve() -> Op:
    return Op(
        name="linsolve",
        params=(("e1", T("Eq")), ("e2", T("Eq")), ("x", T("Symbol")), ("y", T("Symbol"))),
        result_type=T("FiniteSet"),
        python_emitters=(Emitter("linsolve([Eq, Eq], [x, y])", _linsolve_eqs),
                         Emitter("linsolve([l1 - r1, l2 - r2], [x, y])", _linsolve_exprs),
                         Emitter("linsolve(linear_eq_to_matrix(...), [x, y])", _linsolve_matrix)),
        comparator="realset",
        why="`solve the system` of two linear equations (`find (x,y) satisfying`, `the solution pair`, `by "
            "eliminating`): linsolve returns a FiniteSet of one tuple, free parameters kept when it is dependent",
        words=("solve the system", "find (x,y) satisfying", "the solution pair", "by eliminating"),
        parity=_linsolve_parity,
        reference=_linsolve_reference,
        module="equations",
    )


# ---------------------------------------------------------------- sequences (6.15)


def _sequence_solve(unknown: str):
    """`solve a1 + (n - 1) d = an` for the unknown letter; the formula's `1` is the question's a_1 subscript."""
    def build(v, p, q, an) -> Prog:
        if unknown == "d":
            a1, n, d = p.py, q.py, v.atom.name
        else:
            a1, d, n = p.py, q.py, v.atom.name
        return Prog((), f"sympy.solve(sympy.Eq({a1} + ({n} - 1) * {d}, {an.py}), {v.atom.name})[0]")
    return build


def _find_d_fraction(v, a1, n, an) -> Prog:
    return Prog((), f"Fraction({R.sub(an.py, a1.py)}, {n.py} - 1)")


def _find_n_fraction(v, a1, d, an) -> Prog:
    return Prog((), f"Fraction({R.sub(an.py, a1.py)}, {d.py}) + 1")


def _find_d_reference(v, a1, n, an) -> str:
    return str(sympy.Rational(an.atom.value - a1.atom.value, n.atom.value - 1))


def _find_n_reference(v, a1, d, an) -> str:
    return str(sympy.Rational(an.atom.value - a1.atom.value, d.atom.value) + 1)


def _find_d_parity(rng: random.Random) -> tuple:
    a1, n, d = rng.randint(-50, 50), rng.randint(2, 40), rng.randint(-20, 20)
    return R.Case(f"Find $d$ if $a_1={R.signed(a1)}$ and $a_{{{n}}}={R.signed(a1 + (n - 1) * d)}$.", "arith_find_d(v1, n2, n3, n4)", wording="1")


def _find_n_parity(rng: random.Random) -> tuple:
    a1, n, d = rng.randint(-50, 50), rng.randint(2, 40), rng.choice([k for k in range(-20, 21) if k])
    return R.Case(f"Find $n$ if $a_1={R.signed(a1)}$, $d={R.signed(d)}$, $a_n={R.signed(a1 + (n - 1) * d)}$.", "arith_find_n(v1, n2, n3, n4)", wording="1")


@register
def arith_find_d() -> Op:
    return Op(
        name="arith_find_d",
        params=(("d", T("Symbol")), ("a1", T("Int")), ("n", T("Int")), ("an", T("Int"))),
        result_type=T("Rational"),
        python_emitters=(Emitter("solve a1 + (n - 1) d = an", _sequence_solve("d")),
                         Emitter("Fraction(an - a1, n - 1)", _find_d_fraction)),
        comparator="rational",
        why="`find d`, the common difference of an arithmetic sequence, from its first term `a_1` and one "
            "other term a_n = a_1 + (n - 1) d",
        words=("find d", "a_1"),
        parity=_find_d_parity,
        reference=_find_d_reference,
        module="equations",
    )


@register
def arith_find_n() -> Op:
    return Op(
        name="arith_find_n",
        params=(("n", T("Symbol")), ("a1", T("Int")), ("d", T("Int")), ("an", T("Int"))),
        result_type=T("Rational"),
        python_emitters=(Emitter("solve a1 + (n - 1) d = an", _sequence_solve("n")),
                         Emitter("Fraction(an - a1, d) + 1", _find_n_fraction)),
        comparator="int",
        why="`find n`, the index of the term `a_n` of an arithmetic sequence with first term `a_1` and "
            "difference d: a_n = a_1 + (n - 1) d",
        words=("find n", "a_n", "a_1"),
        parity=_find_n_parity,
        reference=_find_n_reference,
        module="equations",
    )


def _ratio_root(v, a1, n, an) -> Prog:
    """`sympy.root` is the principal root: for a negative ratio it prints a complex number
    (`3*(-1)**(1/3)`), never the real ratio -3 (DESIGN-GUIDE N-50)."""
    if a1.atom.value == 0 or sympy.Rational(an.atom.value, a1.atom.value) <= 0:
        raise NotApplicable("a_n / a_1 is not positive: sympy.root would print a complex principal root")
    return Prog((), f"sympy.root(sympy.Rational({an.py}, {a1.py}), {n.py} - 1)")


def _ratio_integer_root(v, a1, n, an) -> Prog:
    """integer_nthroot is exact only for a whole ratio that is a perfect power: a property of the question's numbers."""
    A1, N, AN = a1.atom.value, n.atom.value, an.atom.value
    if A1 == 0 or AN % A1 or AN // A1 < 0 or not sympy.integer_nthroot(AN // A1, N - 1)[1]:
        raise NotApplicable("the ratio a_n / a_1 is not a whole (n - 1)-th power")
    return Prog((), f"sympy.integer_nthroot({an.py} // {a1.py}, {n.py} - 1)[0]")


def _ratio_reference(v, a1, n, an) -> str:
    return str(sympy.root(sympy.Rational(an.atom.value, a1.atom.value), n.atom.value - 1))


def _ratio_parity(rng: random.Random) -> tuple:
    a1, n = rng.randint(1, 30), rng.randint(3, 7)  # n = 2 makes `root(x, 1)` the identity; real 6.15.3 asks n = 4..7
    r = rng.choice([sympy.Integer(rng.randint(2, 10)), sympy.Rational(1, rng.randint(2, 5))])
    an = a1 * r ** (n - 1)
    if not an.is_Integer:
        a1 *= int(r.q ** (n - 1))
        an = a1 * r ** (n - 1)
    return R.Case(f"Find $r$ if $a_1={a1:,}$ and $a_{{{n}}}={int(an):,}$.", "geom_find_ratio(v1, n2, n3, n4)", wording="1")


@register
def geom_find_ratio() -> Op:
    return Op(
        name="geom_find_ratio",
        params=(("r", T("Symbol")), ("a1", T("Int")), ("n", T("Int")), ("an", T("Int"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("root(an / a1, n - 1)", _ratio_root),
                         Emitter("integer_nthroot(an // a1, n - 1)[0]", _ratio_integer_root)),
        comparator="rational",
        why="`find r`, the positive common ratio of a geometric sequence, from `a_1` and one other term: "
            "a_n = a_1 r^(n - 1), so r is the (n - 1)-th root of a_n / a_1",
        words=("find r", "a_1"),
        parity=_ratio_parity,
        reference=_ratio_reference,
        module="equations",
    )


# ---------------------------------------------------------------- transformed_point (6.17.2)


def _transform_parts(g, pt) -> tuple:
    """(x, inner node, y-part node, x0 node) of `g(x) = a f(<inner>) + k` and the point (x0, y0):
    the y part is the right side with f(<inner>) replaced by y0."""
    name, x, body = g.function()
    p = pt.node
    if p.kind != "tuple" or len(p.args) != 2:
        raise NotApplicable("the point is not a pair (x0, y0)")
    x0, y0 = p.args
    calls = []

    def walk(m):
        if m.kind == "call":
            calls.append(m)
        for a in m.args:
            if isinstance(a, R.TR.Node):
                walk(a)
    walk(body)
    if len(calls) != 1 or len(calls[0].args) != 1:
        raise NotApplicable("the right side does not apply the base function once")
    call = calls[0]

    def swap(m):
        if m is call:
            return y0
        return R.TR.Node(m.kind, tuple(swap(a) if isinstance(a, R.TR.Node) else a for a in m.args), m.text)
    return x, call.args[0], swap(body), x0


def _transform_solve(g, pt) -> Prog:
    x, inner, y, x0 = _transform_parts(g, pt)
    return Prog((), f"(sympy.solve(sympy.Eq({R.src(inner)}, {R.src(x0)}), {x})[0], {R.src(y)})")


def _transform_shift(g, pt) -> Prog:
    """x0 minus the inner shift h of f(x + h): the new x is x0 - h."""
    x, inner, y, x0 = _transform_parts(g, pt)
    if inner.kind == "sym" and inner.text == x:
        return Prog((), f"({R.src(x0)}, {R.src(y)})")
    if inner.kind not in {"add", "sub"} or inner.args[0] != R.TR.Node("sym", (), x) or R.letters(inner.args[1]):
        raise NotApplicable("the inner argument is not x + h or x - h")
    h = R.src(inner.args[1])
    new_x = R.sub(R.src(x0), h) if inner.kind == "add" else R.plus(R.src(x0), h)
    return Prog((), f"({new_x}, {R.src(y)})")


def _transform_reference(g, pt) -> str:
    x, inner, y, x0 = _transform_parts(g, pt)
    return str((sympy.solve(sympy.Eq(R.value(inner), R.value(x0)), sympy.Symbol(x))[0], R.value(y)))


def _transform_parity(rng: random.Random) -> tuple:
    a, h, k = rng.choice([1, 2, 4, 9, -3]), rng.choice([1, -1, 10, -10, 5]), rng.choice([0, 100, 1000, -7])
    x0, y0 = rng.randint(-20, 20), rng.randint(-20, 20)
    base = rng.choice(["|x|", "x²"])
    inner = f"x {'+' if h > 0 else _MINUS} {abs(h)}"
    lead = "" if a == 1 else R.signed(a)
    tail = "" if k == 0 else f" {'+' if k > 0 else _MINUS} {abs(k):,}"
    return R.Case(f"Figure out the transformed point for $f(x)={base}$, $g(x)={lead}f({inner}){tail}$ from "
                  f"$({R.signed(x0)}, {R.signed(y0)})$?", "transformed_point(m2, m3)", declare="functions=all pairs=tuple")


@register
def transformed_point() -> Op:
    return Op(
        name="transformed_point",
        params=(("g", T("Eq")), ("pt", T("Seq"))),
        result_type=T("Tuple[Expr, Expr]"),
        python_emitters=(Emitter("solve inner = x0; a y0 + k", _transform_solve),
                         Emitter("x0 minus the inner shift; a y0 + k", _transform_shift)),
        comparator="point",
        why="where a point (x0, y0) of f lands on g(x) = a f(x + h) + k: x solves x + h = x0, y = a y0 + k; "
            "asked by `the transformed point` `from` (x0, y0)",
        words=("the transformed point", "from"),
        parity=_transform_parity,
        reference=_transform_reference,
        module="equations",
    )


# ---------------------------------------------------------------- inverse_function (6.14.2, 6.14.3)


def _inverse_parts(f, w) -> tuple:
    """(x, body with x -> w) of a one-to-one `f(x) = (a x + b)/(c x + d)` (a line when c = 0): the
    swap of the variables. Not applicable unless the body is that shape with a d - b c != 0 (else f is
    not one-to-one and `[0]` would pick a solution by sympy's order), so the one solution is the inverse."""
    _, x, body = f.function()
    if set(R.letters(body)) != {x}:
        raise NotApplicable(f"the body names {R.letters(body)}, not the variable {x} alone")
    X = sympy.Symbol(x)
    num, den = sympy.fraction(sympy.together(R.value(body)))
    if not (num.is_polynomial(X) and den.is_polynomial(X)) or max(sympy.degree(num, X), sympy.degree(den, X)) > 1:
        raise NotApplicable(f"{f.atom.text!r} is not (a x + b)/(c x + d)")
    a, b = sympy.Poly(num, X).coeff_monomial(X), sympy.Poly(num, X).coeff_monomial(1)
    c, d = sympy.Poly(den, X).coeff_monomial(X), sympy.Poly(den, X).coeff_monomial(1)
    if a * d - b * c == 0:
        raise NotApplicable(f"{f.atom.text!r} is constant where defined: no inverse")
    return x, R.src(substitute(body, {x: R.TR.Node("sym", (), w.py)}))


def _inverse_eq(f, w) -> Prog:
    """Swap the variables (x = f(w)) and isolate the input w: the canonical equation form."""
    x, fw = _inverse_parts(f, w)
    return Prog((), f"sympy.solve(sympy.Eq({x}, {fw}), {w.py})[0]")


def _inverse_difference(f, w) -> Prog:
    """The zero of f(w) - x in w."""
    x, fw = _inverse_parts(f, w)
    return Prog((), f"sympy.solve({R.sub(fw, x)}, {w.py})[0]")


def _inverse_reference(f) -> str:
    _, x, body = f.function()
    X, W = sympy.Symbol(x), sympy.Dummy("w")
    return str(sympy.solve(sympy.Eq(X, R.value(body).subs(X, W)), W)[0])


def _inverse_parity(rng: random.Random) -> R.Case:
    v = rng.choice("xyz")
    if rng.random() < 0.5:
        a, b = rng.choice([2, 3, 4, 5, 9, -3, -5, -7, 12, 100]), rng.randint(-999, 999)
        body = f"{R.signed(a)}{v}{R.plus_term(b)}" if b else f"{R.signed(a)}{v}"
    else:
        b, d = rng.choice([0, 1, 2, 6, 10, 99, 100, 1000, -1, -3, -10, -100]), rng.choice([0, 1, 2, 4, 10, 999, -1, -2, -7, -99])
        if b == d:
            d = b + 1
        num = f"({v}{R.plus_term(b)})" if b else f"({v})"
        den = f"({v}{R.plus_term(d)})" if d else f"({v})"
        body = f"{num}/{den}"
    q = rng.choice(["Find the inverse function for ${f}$.", "Swap variables, isolate the input, and invert ${f}$.",
                    "Give the inverse function for ${f}$?", "Compute the inverse function of ${f}$?"])
    return R.Case(q.replace("{f}", f"f({v}) = {body}"), "inverse_function(m1)", declare="functions=f letters=w")


@register
def inverse_function() -> Op:
    return Op(
        name="inverse_function",
        params=(("f", T("Eq")),),
        result_type=T("Expr"),
        python_emitters=(Emitter("solve(Eq(x, f(w)), w)[0]", _inverse_eq),
                         Emitter("solve(f(w) - x, w)[0]", _inverse_difference)),
        comparator="expr",
        why="the inverse of a one-to-one function (`find the inverse function`, `invert`, `swap variables`): "
            "swap the variables, x = f(w), and isolate the input w, the swap letter the lane declares "
            "(`declare: letters=w`, S3-CG); the result is written in the question's variable",
        words=("find the inverse function", "invert", "swap variables"),
        parity=_inverse_parity,
        reference=_inverse_reference,
        module="equations",
        fresh=("swap",),
    )


# ---------------------------------------------------------------- Vieta (16.5)


def _monic(eq, r) -> tuple:
    """(t, polynomial source, polynomial value, consumed) of `<monic quadratic in t> = 0`."""
    names = R.letters(eq.node)
    if len(names) != 1 or not eq.rhs_is_zero:
        raise NotApplicable("not a quadratic in one letter written `... = 0`")
    t = names[0]
    p = R.value(eq.node.args[0])
    poly = sympy.Poly(p, sympy.Symbol(t))
    if poly.degree() != 2 or poly.LC() != 1:
        raise NotApplicable("not a monic quadratic")
    return t, eq.sides[0], poly, ("0",)


def _other_quo(eq, r) -> Prog:
    t, p, _, consumed = _monic(eq, r)
    return Prog((), f"sympy.solve(sympy.quo({p}, {R.sub(t, r.py)}), {t})[0]", consumed=consumed)


def _other_sum(eq, r) -> Prog:
    """Vieta, monic: the roots sum to minus the t coefficient."""
    t, p, _, consumed = _monic(eq, r)
    return Prog((), R.sub(f"-({p}).coeff({t}, 1)", r.py), consumed=consumed)


def _other_product(eq, r) -> Prog:
    """Vieta, monic: the roots multiply to the constant term."""
    t, p, _, consumed = _monic(eq, r)
    if r.atom.value == 0:
        raise NotApplicable("the given root is 0: the product gives no partner")
    return Prog((), f"({p}).coeff({t}, 0) / {r.py}", consumed=consumed)


def _other_reference(eq, r) -> str:
    _, _, poly, _ = _monic(eq, r)
    return str(-poly.all_coeffs()[1] - r.atom.value)


def _other_parity(rng: random.Random) -> tuple:
    r, s = rng.randint(1, 120), rng.randint(-120, 120)
    b, c = -(r + s), r * s
    p = "t^2" + ("" if b == 0 else f"{'+' if b > 0 else '-'}{abs(b) if abs(b) != 1 else ''}t") + (
        "" if c == 0 else f"{'+' if c > 0 else '-'}{abs(c):,}")
    if rng.random() < 0.5:
        q = f"Use the second-root jump on ${p}=0$ from root {r}."
        return q, f"other_root(m1, n{len(R.TR.transcribe(q).numbers)})"
    return f"Compute the partner of root {r} for ${p}=0$.", "other_root(m1, n1)"


@register
def other_root() -> Op:
    return Op(
        name="other_root",
        params=(("eq", T("Eq")), ("r", T("Int"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("solve the quotient by (t - r)", _other_quo),
                         Emitter("Vieta: minus the t coefficient, minus r", _other_sum),
                         Emitter("Vieta: the constant term over r", _other_product)),
        comparator="rational",
        why="the other root of a monic quadratic given one root r (the Vieta jump); asked by `the second-root "
            "jump` `from root` r, `the partner of root` r",
        words=("the second-root jump", "from root", "the partner of root"),
        parity=_other_parity,
        reference=_other_reference,
        module="equations",
    )


def _two_roots(eq) -> tuple:
    """`_monic`, and not a repeated root: `r1, r2 = sympy.solve(...)` unpacks two values and sympy
    returns a double root once (1,000-input parity: `t^2-72t+1,296=0` raised ValueError)."""
    t, p, poly, consumed = _monic(eq, None)
    if sympy.discriminant(poly) == 0:
        raise NotApplicable("a repeated root: sympy.solve returns it once, the program unpacks two")
    return t, p, poly, consumed


def _integral_eq(eq) -> Prog:
    t, _, _, _ = _two_roots(eq)
    r1, r2 = R.fresh([t], "r1", "r2")
    return Prog((f"{r1}, {r2} = sympy.solve({eq.py}, {t})",), f"({r1}, {r2})")


def _integral_difference(eq) -> Prog:
    t, p, _, consumed = _two_roots(eq)
    r1, r2 = R.fresh([t], "r1", "r2")
    return Prog((f"{r1}, {r2} = sympy.solve({p}, {t})",), f"({r1}, {r2})", consumed=consumed)


def _integral_reference(eq) -> str:
    t, _, poly, _ = _monic(eq, None)
    return str(tuple(sympy.solve(poly.as_expr(), sympy.Symbol(t))))


def _integral_parity(rng: random.Random) -> tuple:
    r, s = sorted(rng.sample(range(-120, 151), 2))  # two distinct roots (a double root is not applicable)
    b, c = -(r + s), r * s
    p = "t^2" + ("" if b == 0 else f"{'+' if b > 0 else '-'}{abs(b) if abs(b) != 1 else ''}t") + (
        "" if c == 0 else f"{'+' if c > 0 else '-'}{abs(c):,}")
    return f"Use Vieta data to decide whether both roots of ${p}=0$ are integral.", "integral_roots(m1)"


@register
def integral_roots() -> Op:
    return Op(
        name="integral_roots",
        params=(("eq", T("Eq")),),
        result_type=T("Tuple[Expr, Expr]"),
        python_emitters=(Emitter("r1, r2 = solve(Eq, t)", _integral_eq),
                         Emitter("r1, r2 = solve(p, t)", _integral_difference)),
        comparator="point",
        why="`decide whether both roots` of a monic quadratic `are integral`: print both roots (the generator "
            "draws only integral pairs, so the verdict branch the op table lists is dead; op-table S3-3A note)",
        words=("decide whether both roots", "are integral"),
        parity=_integral_parity,
        reference=_integral_reference,
        module="equations",
    )


# ---------------------------------------------------------------- recurrences on the nonnegative integers (7.7; W-B7)
#
#     difference_recurrence       f(0) = a, f(n+1) - f(n) = g(n)                     f(N)
#     affine_recurrence           f(0) = a, f(n+1) = c f(n) + d                      f(N)
#     second_difference_recurrence f(0) = a, f(1) = b, f(n+2) - 2f(n+1) + f(n) = c   f(N)
#     step_two_recurrence         f(0) = a, f(1) = b, f(n+2) = f(n) + d              f(N)
#     additive_recurrence         f(0) = 0, f(x+y) = f(x) + f(y) + cxy, f(1) = a     f(N)
#
# The question names a function letter (`declare: functions=f`). `sympy.Function` left the API manifest (the maintainer
# 2026-10-06), so a program never reads the letter: the value f(k) is a program name (`v`), and each emitter writes
# the recurrence's step on it. Two shapes per op: iterate the step from the start values (one `while` loop, STYLE
# §4.3), or sum the first differences in closed form (`sympy.summation`).


def _rec_call(node, fname: str | None = None):
    """(letter, argument node) of a call `f(arg)`, else None."""
    if node.kind != "call" or len(node.args) != 1 or (fname is not None and node.text != fname):
        return None
    return node.text, node.args[0]


def _rec_int(node) -> int | None:
    if node.kind == "int":
        return int(node.text)
    if node.kind == "neg" and node.args[0].kind == "int":
        return -int(node.args[0].text)
    return None


def _rec_shift(arg, var: str) -> int | None:
    """k of the argument `var + k` (`var` alone is 0), else None."""
    if arg.kind == "sym" and arg.text == var:
        return 0
    if arg.kind == "add" and arg.args[0].kind == "sym" and arg.args[0].text == var:
        return _rec_int(arg.args[1])
    return None


def _rec_value(e, k: int) -> tuple:
    """(letter, value source) of the stated value `f(k) = a`."""
    n = e.node
    call = _rec_call(n.args[0]) if n.kind == "rel" and n.text == "=" else None
    if call is None or _rec_int(call[1]) != k or R.letters(n.args[1]):
        raise NotApplicable(f"{e.atom.text!r} is not the value f({k}) = a")
    return call[0], R.src(n.args[1])


def _rec_target(t, fname: str) -> str:
    """The index N of the asked value `f(N)`, as the question writes it."""
    call = _rec_call(t.node, fname)
    if call is None or _rec_int(call[1]) is None or _rec_int(call[1]) < 0:
        raise NotApplicable(f"{t.atom.text!r} is not f(N) at a nonnegative integer")
    return R.src(call[1])


def _rec_step(node, fname: str, var: str, names: dict):
    """The node with every call f(var + k) written as the program name names[k] (other calls refused)."""
    call = _rec_call(node, fname)
    if call is not None:
        k = _rec_shift(call[1], var)
        if k not in names:
            raise NotApplicable(f"the recurrence calls {fname}({R.src(call[1])}), which no step state holds")
        return R.TR.Node("sym", (), names[k])
    if node.kind == "call":
        raise NotApplicable(f"the recurrence calls {node.text}")
    args = tuple(_rec_step(a, fname, var, names) if isinstance(a, R.TR.Node) else a for a in node.args)
    return R.TR.Node(node.kind, args, node.text, node.paren)


def _rec_letter(node, fname: str) -> str:
    names = [x for x in R.letters(node) if x != fname]
    if len(names) != 1:
        raise NotApplicable(f"the recurrence names {names}, not one index letter")
    return names[0]


def _rec_free_of(node, fname: str) -> bool:
    return node.kind != "call" and all(_rec_free_of(a, fname) for a in node.args if isinstance(a, R.TR.Node))


def _rec_names(*taken) -> tuple:
    return R.fresh(set(taken), "v", "d")


def _rec_ref(i0, t):
    fname, a = _rec_value(i0, 0)
    return fname, a, _rec_target(t, fname)


# difference_recurrence


def _diff_parts(i0, r, t) -> tuple:
    """(n, a, g source, N) of f(0) = a, f(n+1) - f(n) = g(n), f(N)."""
    fname, a, N = _rec_ref(i0, t)
    n = r.node
    if n.kind != "rel" or n.text != "=" or n.args[0].kind != "sub":
        raise NotApplicable(f"{r.atom.text!r} is not f(n+1) - f(n) = g(n)")
    var = _rec_letter(n, fname)
    hi, lo = (_rec_call(x, fname) for x in n.args[0].args)
    if hi is None or lo is None or _rec_shift(hi[1], var) != 1 or _rec_shift(lo[1], var) != 0:
        raise NotApplicable(f"{r.atom.text!r} is not f(n+1) - f(n) = g(n)")
    if not _rec_free_of(n.args[1], fname):
        raise NotApplicable(f"the difference {R.src(n.args[1])!r} calls {fname}")
    return var, a, R.src(n.args[1]), N


def _diff_loop(i0, r, t) -> Prog:
    var, a, g, N = _diff_parts(i0, r, t)
    v, _ = _rec_names(var)
    return Prog((f"{v}, {var} = {a}, 0", f"while {var} < {N}:\n    {v} += {g}\n    {var} += 1"), v)


def _diff_sum(i0, r, t) -> Prog:
    var, a, g, N = _diff_parts(i0, r, t)
    return Prog((), R.plus(a, f"sympy.summation({g}, ({var}, 0, {N} - 1))"))


def _diff_reference(i0, r, t) -> str:
    """By another route: f(N) = a + c N(N-1)/2 + d N for g(n) = c n + d (Poly coefficients, exact)."""
    var, _, _, N = _diff_parts(i0, r, t)
    g = sympy.Poly(R.value(r.node.args[1]), sympy.Symbol(var))
    if g.degree() > 1:
        raise AssertionError(f"g = {g} is not linear")
    c, d = g.coeff_monomial(sympy.Symbol(var)), g.coeff_monomial(1)
    k = int(N)
    return str(R.value(i0.node.args[1]) + c * k * (k - 1) / 2 + d * k)


_REC_NS = (1, 2, 9, 10, 99, 100, 999, 1000)


def _rec_n(rng: random.Random, top: int = 40) -> int:
    return rng.choice(_REC_NS + (rng.randint(3, top),))


def _rec_int_text(rng: random.Random) -> int:
    return rng.choice([-1000, -999, -100, -99, -10, -9, -1, 0, 1, 9, 10, 99, 100, 999, 1000, rng.randint(-24, 24)])


def _diff_parity(rng: random.Random) -> R.Case:
    """7.7's arithmetic-difference shape: f(0) = a, f(n+1)-f(n) = cn+d (written `cn+d`, `cn−d`), f(N)."""
    a, c, d, N = _rec_int_text(rng), rng.choice([v for v in range(-12, 13) if v] + [-100, 100, -1000, 1000]), \
        _rec_int_text(rng), _rec_n(rng)
    g = f"{R.signed(c)}n{'+' if d >= 0 else _MINUS}{abs(d):,}"
    if rng.randrange(2):
        return R.Case(f"Find $f({N:,})$ for the function $f$ with $f(0)={R.signed(a)}$ and $f(n+1)-f(n)={g}$?",
                      "difference_recurrence(m3, m4, m1)", declare="functions=f")
    return R.Case(f"For nonnegative integers $n$, $f(0)={R.signed(a)}$ and $f(n+1)-f(n)={g}$. Find $f({N:,})$?",
                  "difference_recurrence(m2, m3, m4)", declare="functions=f")


@register
def difference_recurrence() -> Op:
    return Op(
        name="difference_recurrence",
        params=(("i0", T("Eq")), ("r", T("Eq")), ("t", T("Expr"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("v = a; while n < N: v += g(n)", _diff_loop, loop=True),
                         Emitter("a + summation(g(n), (n, 0, N - 1))", _diff_sum)),
        comparator="int",
        why="the value f(N) of a function on the `nonnegative integers` from f(0) and its first `difference` "
            "f(n+1) - f(n) = g(n): add the differences, step by step or as one sum",
        words=("nonnegative integers", "difference"),
        parity=_diff_parity,
        reference=_diff_reference,
        module="equations",
    )


# affine_recurrence


def _affine_parts(i0, r, t) -> tuple:
    """(n, a, step node with f(n) as the name v, v, N) of f(0) = a, f(n+1) = c f(n) + d, f(N)."""
    fname, a, N = _rec_ref(i0, t)
    n = r.node
    hi = _rec_call(n.args[0], fname) if n.kind == "rel" and n.text == "=" else None
    var = _rec_letter(n, fname)
    if hi is None or _rec_shift(hi[1], var) != 1:
        raise NotApplicable(f"{r.atom.text!r} is not f(n+1) = c f(n) + d")
    v, _ = _rec_names(var)
    step = _rec_step(n.args[1], fname, var, {0: v})
    if R.letters(step) != [v] or sympy.Poly(R.value(step), sympy.Symbol(v)).degree() != 1:
        raise NotApplicable(f"{R.src(n.args[1])!r} is not c f(n) + d")
    return var, a, step, v, N


def _affine_loop(i0, r, t) -> Prog:
    var, a, step, v, N = _affine_parts(i0, r, t)
    return Prog((f"{v}, {var} = {a}, 0", f"while {var} < {N}:\n    {v} = {R.src(step)}\n    {var} += 1"), v)


def _affine_sum(i0, r, t) -> Prog:
    """f(N) = c^N a + sum_{n<N} c^n d: the start value carried N steps, plus each step's d carried the rest."""
    var, a, step, v, N = _affine_parts(i0, r, t)
    p = sympy.Poly(R.value(step), sympy.Symbol(v))
    c, d = p.coeff_monomial(sympy.Symbol(v)), p.coeff_monomial(1)
    cs = f"({c})" if c < 0 else str(c)
    head = f"{a} * {cs} ** {N}"
    if d == 0:
        raise NotApplicable("the step adds 0: the sum of the carried d's is a sum of zeros (N-45)")
    return Prog((), R.plus(head, f"sympy.summation({d} * {cs} ** {var}, ({var}, 0, {N} - 1))"))


def _affine_reference(i0, r, t) -> str:
    """By another route: iterate f -> c f + d with Fractions."""
    _, _, step, v, N = _affine_parts(i0, r, t)
    p = sympy.Poly(R.value(step), sympy.Symbol(v))
    c, d = int(p.coeff_monomial(sympy.Symbol(v))), int(p.coeff_monomial(1))
    f = int(R.value(i0.node.args[1]))
    for _ in range(int(N)):
        f = c * f + d
    return str(f)


def _affine_parity(rng: random.Random) -> R.Case:
    """7.7's geometric-step shape: ratio -2, -1, 2, 3; N <= 10 (the generator's range, N-55)."""
    a, c, d, N = _rec_int_text(rng), rng.choice([-2, -1, 2, 3]), _rec_int_text(rng), rng.choice([1, 2, 3, 4, 5, 9, 10])
    rhs = f"{R.signed(c) if c not in (1, -1) else ('' if c == 1 else _MINUS)}f(n){'+' if d >= 0 else _MINUS}{abs(d):,}"
    if rng.randrange(2):
        return R.Case(f"On the nonnegative integers, $f(0)={R.signed(a)}$ and $f(n+1)={rhs}$. Find $f({N})$?",
                      "affine_recurrence(m1, m2, m3)", declare="functions=f")
    return R.Case(f"For nonnegative integers $n$, $f(0)={R.signed(a)}$ and $f(n+1)={rhs}$. Find $f({N})$?",
                  "affine_recurrence(m2, m3, m4)", declare="functions=f")


@register
def affine_recurrence() -> Op:
    return Op(
        name="affine_recurrence",
        params=(("i0", T("Eq")), ("r", T("Eq")), ("t", T("Expr"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("v = a; while n < N: v = c v + d", _affine_loop, loop=True),
                         Emitter("a c^N + summation(d c^n, (n, 0, N - 1))", _affine_sum)),
        comparator="int",
        why="the value f(N) on the `nonnegative integers` of a first-order `recurrence` f(n+1) = c f(n) + d from "
            "f(0): iterate the step, or carry f(0) and each added d forward in closed form",
        words=("nonnegative integers", "recurrence"),
        parity=_affine_parity,
        reference=_affine_reference,
        module="equations",
    )


# second_difference_recurrence


def _second_parts(i0, i1, r, t) -> tuple:
    """(n, a, b, c source, N) of f(0) = a, f(1) = b, f(n+2) - 2f(n+1) + f(n) = c, f(N)."""
    fname, a, N = _rec_ref(i0, t)
    fname1, b = _rec_value(i1, 1)
    n = r.node
    if fname1 != fname or n.kind != "rel" or n.text != "=" or not _rec_free_of(n.args[1], fname) or R.letters(n.args[1]):
        raise NotApplicable(f"{r.atom.text!r} is not f(n+2) - 2f(n+1) + f(n) = c")
    var = _rec_letter(n, fname)
    F = [sympy.Symbol(f"F{k}") for k in range(3)]
    lhs = R.value(_rec_step(n.args[0], fname, var, {k: f"F{k}" for k in range(3)}))
    if sympy.expand(lhs - (F[2] - 2 * F[1] + F[0])) != 0:
        raise NotApplicable(f"{r.atom.text!r} is not the second difference f(n+2) - 2f(n+1) + f(n)")
    return var, a, b, R.src(n.args[1]), N


def _second_loop(i0, i1, r, t) -> Prog:
    """The first difference starts at b - a and grows by c each step; f grows by the first difference."""
    var, a, b, c, N = _second_parts(i0, i1, r, t)
    v, d = _rec_names(var)
    return Prog((f"{v}, {d}, {var} = {a}, {R.sub(b, a)}, 0",
                 f"while {var} < {N}:\n    {v} += {d}\n    {d} += {c}\n    {var} += 1"), v)


def _second_sum(i0, i1, r, t) -> Prog:
    var, a, b, c, N = _second_parts(i0, i1, r, t)
    return Prog((), R.plus(a, f"sympy.summation({R.plus(R.sub(b, a), f'{c} * {var}')}, ({var}, 0, {N} - 1))"))


def _second_reference(i0, i1, r, t) -> str:
    """By another route: f(N) = a + N(b - a) + c N(N-1)/2."""
    _, _, _, _, N = _second_parts(i0, i1, r, t)
    a, b, c, k = R.value(i0.node.args[1]), R.value(i1.node.args[1]), R.value(r.node.args[1]), int(N)
    return str(a + k * (b - a) + c * k * (k - 1) / 2)


def _second_parity(rng: random.Random) -> R.Case:
    a, b, c, N = _rec_int_text(rng), _rec_int_text(rng), rng.choice([-10, -6, -3, 0, 3, 6, 10, rng.randint(-12, 12)]), _rec_n(rng)
    return R.Case(f"For nonnegative integers $n$, $f(0)={R.signed(a)}$, $f(1)={R.signed(b)}$, and "
                  f"$f(n+2)-2f(n+1)+f(n)={R.signed(c)}$. Find $f({N:,})$?",
                  "second_difference_recurrence(m2, m3, m4, m5)", declare="functions=f", wording="2")


@register
def second_difference_recurrence() -> Op:
    return Op(
        name="second_difference_recurrence",
        params=(("i0", T("Eq")), ("i1", T("Eq")), ("r", T("Eq")), ("t", T("Expr"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("v, d = a, b - a; while n < N: v += d; d += c", _second_loop, loop=True),
                         Emitter("a + summation(b - a + c n, (n, 0, N - 1))", _second_sum)),
        comparator="int",
        why="the value f(N) on the `nonnegative integers` from f(0), f(1) and a constant `second difference` "
            "f(n+2) - 2f(n+1) + f(n) = c: the first difference grows by c, and f is the sum of its first differences",
        words=("nonnegative integers", "second difference"),
        parity=_second_parity,
        reference=_second_reference,
        module="equations",
    )


# step_two_recurrence


def _step_two_parts(i0, i1, r, t) -> tuple:
    """(n, a, b, step node with f(n) as v, v, N) of f(0) = a, f(1) = b, f(n+2) = f(n) + d, f(N)."""
    fname, a, N = _rec_ref(i0, t)
    fname1, b = _rec_value(i1, 1)
    n = r.node
    hi = _rec_call(n.args[0], fname) if n.kind == "rel" and n.text == "=" else None
    var = _rec_letter(n, fname)
    if fname1 != fname or hi is None or _rec_shift(hi[1], var) != 2:
        raise NotApplicable(f"{r.atom.text!r} is not f(n+2) = f(n) + d")
    v, _ = _rec_names(var)
    step = _rec_step(n.args[1], fname, var, {0: v})
    if sympy.expand(R.value(step) - sympy.Symbol(v)).free_symbols:
        raise NotApplicable(f"{R.src(n.args[1])!r} is not f(n) + d")
    return var, a, b, step, v, N


def _step_two_loop(i0, i1, r, t) -> Prog:
    """f(N) is reached from f(0) or f(1), the one of N's parity, two steps at a time."""
    var, a, b, step, v, N = _step_two_parts(i0, i1, r, t)
    return Prog((f"{v}, {var} = {{0: {a}, 1: {b}}}[{N} % 2], {N} % 2",
                 f"while {var} < {N}:\n    {v} = {R.src(step)}\n    {var} += 2"), v)


def _step_two_closed(i0, i1, r, t) -> Prog:
    _, a, b, step, v, N = _step_two_parts(i0, i1, r, t)
    d = sympy.expand(R.value(step) - sympy.Symbol(v))
    if d == 0:
        raise NotApplicable("the step adds 0: N // 2 steps of 0 (N-45)")
    return Prog((), R.plus(f"{{0: {a}, 1: {b}}}[{N} % 2]", f"{N} // 2 * {d}"))


def _step_two_reference(i0, i1, r, t) -> str:
    """By another route: iterate f(n+2) = f(n) + d from both start values, N steps of one."""
    _, _, _, step, v, N = _step_two_parts(i0, i1, r, t)
    d = int(sympy.expand(R.value(step) - sympy.Symbol(v)))
    vals = [int(R.value(i0.node.args[1])), int(R.value(i1.node.args[1]))]
    while len(vals) <= int(N):
        vals.append(vals[-2] + d)
    return str(vals[int(N)])


def _step_two_parity(rng: random.Random) -> R.Case:
    a, b, d, N = _rec_int_text(rng), _rec_int_text(rng), _rec_int_text(rng), rng.choice(_REC_NS + (0, rng.randint(3, 45)))
    rhs = f"f(n){'+' if d >= 0 else _MINUS}{abs(d):,}"
    return R.Case(f"On the nonnegative integers, $f(0)={R.signed(a)}$, $f(1)={R.signed(b)}$, and $f(n+2)={rhs}$. "
                  f"Find $f({N:,})$?", "step_two_recurrence(m1, m2, m3, m4)", declare="functions=f")


@register
def step_two_recurrence() -> Op:
    return Op(
        name="step_two_recurrence",
        params=(("i0", T("Eq")), ("i1", T("Eq")), ("r", T("Eq")), ("t", T("Expr"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("v = {0: a, 1: b}[N % 2]; while n < N: v += d, n += 2", _step_two_loop, loop=True),
                         Emitter("{0: a, 1: b}[N % 2] + N // 2 * d", _step_two_closed)),
        comparator="int",
        why="the value f(N) on the `nonnegative integers` of a `step-two recurrence` f(n+2) = f(n) + d: the even "
            "values grow from f(0), the odd ones from f(1)",
        words=("nonnegative integers", "step-two recurrence"),
        parity=_step_two_parity,
        reference=_step_two_reference,
        module="equations",
    )


# additive_recurrence


def _additive_parts(i0, r, i1, t) -> tuple:
    """(x, z, a, step source, N, c) of f(0) = z, f(x+y) = f(x) + f(y) + c xy, f(1) = a, f(N): with y = 1 the
    equation is the step f(x+1) = f(x) + a + c x."""
    fname, z, N = _rec_ref(i0, t)
    fname1, a = _rec_value(i1, 1)
    n = r.node
    hi = _rec_call(n.args[0], fname) if n.kind == "rel" and n.text == "=" else None
    if fname1 != fname or hi is None or hi[1].kind != "add" or any(s.kind != "sym" for s in hi[1].args):
        raise NotApplicable(f"{r.atom.text!r} is not f(x+y) = f(x) + f(y) + c xy")
    x, y = (s.text for s in hi[1].args)
    X, Y, FX, FY = (sympy.Symbol(s) for s in (x, y, "Fx", "Fy"))
    rest = sympy.expand(R.value(_rec_calls(n.args[1], fname, {x: "Fx", y: "Fy"})) - FX - FY)
    c = sympy.Poly(rest, X, Y).coeff_monomial(X * Y) if not rest.has(FX, FY) else None
    if c is None or sympy.expand(rest - c * X * Y) != 0:
        raise NotApplicable(f"{R.src(n.args[1])!r} is not f(x) + f(y) + c xy")
    cs = f"({c})" if c < 0 else str(c)
    return x, z, a, R.plus(a, f"{cs} * {x}"), N, c


def _rec_calls(node, fname: str, names: dict):
    """The node with each call f(s), s a letter in `names`, written as the name names[s] (other calls refused)."""
    call = _rec_call(node, fname)
    if call is not None:
        if call[1].kind == "sym" and call[1].text in names:
            return R.TR.Node("sym", (), names[call[1].text])
        raise NotApplicable(f"the equation calls {fname}({R.src(call[1])})")
    args = tuple(_rec_calls(a, fname, names) if isinstance(a, R.TR.Node) else a for a in node.args)
    return R.TR.Node(node.kind, args, node.text, node.paren)


def _additive_loop(i0, r, i1, t) -> Prog:
    x, z, _, step, N, _ = _additive_parts(i0, r, i1, t)
    v, _ = _rec_names(x)
    return Prog((f"{v}, {x} = {z}, 0", f"while {x} < {N}:\n    {v} += {step}\n    {x} += 1"), v)


def _additive_sum(i0, r, i1, t) -> Prog:
    x, z, _, step, N, _ = _additive_parts(i0, r, i1, t)
    return Prog((), R.plus(z, f"sympy.summation({step}, ({x}, 0, {N} - 1))"))


def _additive_reference(i0, r, i1, t) -> str:
    """By another route: f(N) = f(0) + a N + c N(N-1)/2, from f(x+1) = f(x) + a + c x."""
    _, _, _, _, N, c = _additive_parts(i0, r, i1, t)
    k = int(N)
    return str(R.value(i0.node.args[1]) + R.value(i1.node.args[1]) * k + c * k * (k - 1) / 2)


def _additive_parity(rng: random.Random) -> R.Case:
    a, c, N = _rec_int_text(rng), rng.choice([-1000, -99, -10, -1, 0, 1, 10, 99, 999, rng.randint(-24, 24)]), _rec_n(rng, 35)
    term = f"{'+' if c >= 0 else _MINUS}{abs(c):,}xy"
    return R.Case(f"For nonnegative integers $x,y$, $f(0)=0$, $f(x+y)=f(x)+f(y){term}$, and $f(1)={R.signed(a)}$. "
                  f"Find $f({N:,})$?", "additive_recurrence(m2, m3, m4, m5)", declare="functions=f")


@register
def additive_recurrence() -> Op:
    return Op(
        name="additive_recurrence",
        params=(("i0", T("Eq")), ("r", T("Eq")), ("i1", T("Eq")), ("t", T("Expr"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("y = 1: v = f(0); while x < N: v += a + c x", _additive_loop, loop=True),
                         Emitter("y = 1: f(0) + summation(a + c x, (x, 0, N - 1))", _additive_sum)),
        comparator="int",
        why="the value f(N) on the `nonnegative integers` of a `functional equation` f(x+y) = f(x) + f(y) + c xy "
            "with f(1) = a: set y = 1 for the step f(x+1) = f(x) + a + c x, then add the steps",
        words=("nonnegative integers", "functional equation"),
        parity=_additive_parity,
        reference=_additive_reference,
        module="equations",
    )
