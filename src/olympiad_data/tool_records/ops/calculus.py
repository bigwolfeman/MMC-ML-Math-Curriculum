"""Python ops of the band-36 calculus stages that answer with an expression (W-READ, Spec 03 T-703).

Band 36 writes its data in prose (`Data: p(x)=-8x^2 - 6x - 1.`), with no `$...$` span. The transcriber's prose
reference `eN` (`transcribe.read_prose`, module docstring "Prose expressions") reads it: a function head `p(x)=`
gives the body as one expression in the head's variable, every sign as the text writes it. Every op here takes
those references only and refuses any other atom (`op_arg_type`): a `$...$` span is another reader's datum, and an
op that took it would need its own tests.

| op | question (stage) | emitters (one program shape each) |
|---|---|---|
| `derivative(p)` | p′(x) of a polynomial (36.3 "by the power rule") | `sympy.diff(p, x)`; `sympy.Derivative(p, x).doit()` |
| `product_derivative(f, g)` | (f·g)′ (36.4 "by the product rule") | f′g + fg′ by `sympy.diff`; the same by `Derivative.doit`; `sympy.diff` of the product |
| `antiderivative(p)` | ∫p dx (36.8; the DSL answer adds `+C`, the lane's `read:` drops it) | `sympy.integrate(p, x)`; `sympy.Integral(p, x).doit()` |
| `derivative_and_max(p, c)` | p′ and the largest p(c) over the stated candidates (36.13) | `max` of `.subs`; `sympy.Max` of `.subs`; `Derivative.doit` and `max` |

Why Python. A derivative, a product's derivative and an antiderivative are polynomials, and a Lean hole is a value
of a scalar, set, tuple, vector or matrix type: no hole type pins a polynomial's printed form (W-AA39 found the same
for band 39). So these lanes fail the STYLE §6.1 probe at the statement and take Python. The stages of the band
that answer with a number (36.1, 36.5, 36.6, 36.7, 36.9) go to the Lean probe first; a Lean op that reads an `eN`
needs `e` in `lean.LEAN_PARAM_KINDS` (the family file's §8 B-8).

The product rule (36.4) expands its result: the DSL answer is the expanded polynomial, and the expanded print is
one canonical form for every emitter. The derivative and the antiderivative of an expanded polynomial print
expanded already, so no emitter calls `expand` there (a call that changes nothing is noise).
"""
from __future__ import annotations

import random
from fractions import Fraction

import sympy

from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.ops.registry import (
    ArgumentTypeError,
    Case,
    Emitter,
    NotApplicable,
    Op,
    Prog,
    T,
    register,
)
from olympiad_data.utils import exact_polynomial as xp

PROSE = T("Expr")  # an `eN` prose expression; `_function` refuses every other atom


# ---------------------------------------------------------------- reading the question


def _function(op: str, p: R.Arg) -> tuple:
    """(name, variable, body node) of a prose function head `p(x)=<body>` (an `eN` reference whose head is
    `function`). A `$...$` span, a number or a prose value (`x0=3`) is the wrong argument. The body is a
    polynomial in the head's variable: the band's derivative, product rule and antiderivative are the polynomial
    rules, and the reference oracles assume it."""
    atom = p.atom
    if not isinstance(atom, TR.ProseSpan) or atom.head != "function":
        what = f"a prose {atom.head}" if isinstance(atom, TR.ProseSpan) else f"a {type(atom).__name__}"
        raise ArgumentTypeError(f"{op}: the argument is a prose function head `p(x)=...` (an eN reference), not {what}")
    node = p.node
    names = R.letters(node)
    if any(n != atom.variable for n in names):
        raise ArgumentTypeError(f"{op}: {atom.text!r} names {names}, not only its variable {atom.variable}")
    try:
        sympy.Poly(R.value(node), sympy.Symbol(atom.variable))
    except sympy.PolynomialError:
        raise NotApplicable(f"{op}: {atom.text!r} is not a polynomial in {atom.variable}") from None
    return atom.name, atom.variable, node


def _two_functions(op: str, f: R.Arg, g: R.Arg) -> tuple:
    """((name, body source) of f, of g, variable): two function heads of one variable and two names."""
    fn, x, fb = _function(op, f)
    gn, y, gb = _function(op, g)
    if x != y:
        raise ArgumentTypeError(f"{op}: {fn}({x}) and {gn}({y}) are functions of two variables")
    if fn == gn:
        raise ArgumentTypeError(f"{op}: both arguments define {fn}")
    return (fn, R.src(fb)), (gn, R.src(gb)), x


def _candidates(op: str, c: R.Arg) -> str:
    """The candidate points as the question lists them (`[-3, -2, 0, 3]`): a list of numbers, at least one."""
    if c.type.name != "Structure":
        raise ArgumentTypeError(f"{op}: the candidates are a question structure (dN), not a {c.type}")
    items = c.atom.node[3] if c.atom.node[0] == "group" else ()
    if not items or any(i[:2] != ("atom", "number") for i in items):
        raise ArgumentTypeError(f"{op}: the candidates {c.atom.python(ordered=True)} are not a list of numbers")
    return c.ordered()


def _values(c: R.Arg) -> list:
    return [sympy.Rational(i[2]) for i in c.atom.node[3]]


# ---------------------------------------------------------------- derivative (36.3)


def _diff(p) -> Prog:
    _, x, body = _function("derivative", p)
    return Prog((), f"sympy.diff({R.src(body)}, {x})")


def _derivative_doit(p) -> Prog:
    _, x, body = _function("derivative", p)
    return Prog((), f"sympy.Derivative({R.src(body)}, {x}).doit()")


def _derivative_reference(p) -> str:
    _, x, body = _function("derivative", p)
    return str(sympy.diff(R.value(body), sympy.Symbol(x)))


# ---------------------------------------------------------------- the generator's polynomial text (parity)


def _poly(rng: random.Random, degree: int) -> tuple:
    """Low-to-high coefficients as `generators.calculus_foundations._rand_poly` draws them (N-55: parity inputs
    stay inside the real lanes' range): lower coefficients in [-9, 9], a leading one in ±[1, 9]."""
    lead = rng.randint(1, 9) * (1 if rng.random() < 0.7 else -1)
    return xp.poly([str(rng.randint(-9, 9)) for _ in range(degree)] + [str(lead)])


_FRAMES = ("{core} Data: {data}.", "{core} Here {data}.", "Compute symbolically. {core} Inputs: {data}.",
           "{core} Use the stated data: {data}.", "Work the exact case. {core} Data: {data}.")


def _question(rng: random.Random, core: str, data: str) -> str:
    return rng.choice(_FRAMES).format(core=core, data=data)


def _derivative_parity(rng: random.Random) -> Case:
    p = xp.fmt_polynomial(_poly(rng, rng.choice([2, 3])))
    return Case(_question(rng, "Compute p′(x) by the power rule.", f"p(x)={p}"), "derivative(e1)")


@register
def derivative() -> Op:
    return Op(
        name="derivative",
        params=(("p", PROSE),),
        result_type=T("Expr"),
        python_emitters=(Emitter("sympy.diff(p, x)", _diff),
                         Emitter("sympy.Derivative(p, x).doit()", _derivative_doit)),
        comparator="expr",
        why="p′(x), the `derivative` of a polynomial p the question defines in prose (`p(x)=...`), term by term "
            "by the `power rule`",
        words=("derivative", "power rule"),
        parity=_derivative_parity,
        reference=_derivative_reference,
        module="calculus",
    )


# ---------------------------------------------------------------- product rule (36.4)


def _product_rule(how: str):
    def emit(f, g) -> Prog:
        (fn, fs), (gn, gs), x = _two_functions("product_derivative", f, g)
        d = (lambda e: f"sympy.diff({e}, {x})") if how == "diff" else (lambda e: f"sympy.Derivative({e}, {x}).doit()")
        return Prog((f"{fn} = {fs}", f"{gn} = {gs}"), f"sympy.expand({d(fn)} * {gn} + {fn} * {d(gn)})")
    return emit


def _product_diff(f, g) -> Prog:
    (_, fs), (_, gs), x = _two_functions("product_derivative", f, g)
    return Prog((), R.expr(f"sympy.expand(sympy.diff(({fs}) * ({gs}), {x}))"))


def _product_reference(f, g) -> str:
    (_, fs), (_, gs), x = _two_functions("product_derivative", f, g)
    X = sympy.Symbol(x)
    fv, gv = R.value(f.node), R.value(g.node)
    return str(sympy.expand(sympy.diff(fv, X) * gv + fv * sympy.diff(gv, X)))


def _product_parity(rng: random.Random) -> Case:
    f = xp.fmt_polynomial(_poly(rng, 1))
    g = xp.fmt_polynomial(_poly(rng, rng.choice([1, 2])))
    return Case(_question(rng, "Compute (f·g)′ by the product rule.", f"f(x)={f}, g(x)={g}"),
                "product_derivative(e1, e2)")


@register
def product_derivative() -> Op:
    return Op(
        name="product_derivative",
        params=(("f", PROSE), ("g", PROSE)),
        result_type=T("Expr"),
        python_emitters=(Emitter("expand(f′g + fg′), diff", _product_rule("diff")),
                         Emitter("expand(f′g + fg′), Derivative.doit", _product_rule("doit")),
                         Emitter("expand(diff(f g))", _product_diff)),
        comparator="expr",
        why="(f·g)′ = f′g + fg′, the `product rule`, for two polynomials f and g the question defines in prose, "
            "expanded as the DSL answer writes it",
        words=("product rule",),
        parity=_product_parity,
        reference=_product_reference,
        module="calculus",
    )


# ---------------------------------------------------------------- antiderivative (36.8)


def _integrate(p) -> Prog:
    _, x, body = _function("antiderivative", p)
    return Prog((), f"sympy.integrate({R.src(body)}, {x})")


def _integral_doit(p) -> Prog:
    _, x, body = _function("antiderivative", p)
    return Prog((), f"sympy.Integral({R.src(body)}, {x}).doit()")


def _antiderivative_reference(p) -> str:
    _, x, body = _function("antiderivative", p)
    return str(sympy.integrate(R.value(body), sympy.Symbol(x)))


def _antiderivative_parity(rng: random.Random) -> Case:
    p = xp.fmt_polynomial(_poly(rng, rng.choice([1, 2])))
    return Case(_question(rng, "Find the antiderivative ∫p dx (+C).", f"p(x)={p}"), "antiderivative(e1)")


@register
def antiderivative() -> Op:
    return Op(
        name="antiderivative",
        params=(("p", PROSE),),
        result_type=T("Expr"),
        python_emitters=(Emitter("sympy.integrate(p, x)", _integrate),
                         Emitter("sympy.Integral(p, x).doit()", _integral_doit)),
        comparator="expr",
        why="the `antiderivative` ∫p dx of a polynomial p the question defines in prose, with constant 0 (sympy "
            "writes no constant; the lane's `read:` takes the DSL answer's `+C` off)",
        words=("antiderivative",),
        parity=_antiderivative_parity,
        reference=_antiderivative_reference,
        module="calculus",
    )


# ---------------------------------------------------------------- derivative and maximum (36.13)


def _assembly(diff: str, top: str):
    def emit(p, c) -> Prog:
        name, x, body = _function("derivative_and_max", p)
        cands = _candidates("derivative_and_max", c)
        (k,) = R.fresh([x, name], "c")
        d = f"sympy.diff({name}, {x})" if diff == "diff" else f"sympy.Derivative({name}, {x}).doit()"
        values = f"{name}.subs({x}, {k}) for {k} in {cands}"
        m = f"max({values})" if top == "max" else f"sympy.Max(*[{values}])"
        return Prog((f"{name} = {R.src(body)}",), f"({d}, {m})")
    return emit


def _assembly_reference(p, c) -> str:
    _, x, body = _function("derivative_and_max", p)
    _candidates("derivative_and_max", c)
    X, v = sympy.Symbol(x), R.value(body)
    return str((sympy.diff(v, X), max(v.subs(X, k) for k in _values(c))))


def _assembly_parity(rng: random.Random) -> Case:
    p = xp.fmt_polynomial(_poly(rng, 2))
    cands = sorted({rng.randint(-3, 3) for _ in range(4)})
    while len(cands) < 3:
        cands = sorted({rng.randint(-3, 3) for _ in range(4)})
    data = f"p(x)={p}, candidates=[{','.join(str(Fraction(k)) for k in cands)}]"
    return Case(_question(rng, "Assemble p′ and the max of p over the candidates.", data), "derivative_and_max(e1, d1)")


@register
def derivative_and_max() -> Op:
    return Op(
        name="derivative_and_max",
        params=(("p", PROSE), ("c", T("Structure"))),
        result_type=T("Tuple[Expr, Rational]"),
        python_emitters=(Emitter("(diff(p, x), max(p(c) for c))", _assembly("diff", "max")),
                         Emitter("(diff(p, x), Max(*[p(c) for c]))", _assembly("diff", "Max")),
                         Emitter("(Derivative(p, x).doit(), max(p(c) for c))", _assembly("doit", "max"))),
        comparator="record",
        why="the `derivative` p′ of a polynomial p the question defines in prose, and the `max` of p over the "
            "`candidates` the question lists, as one tuple",
        words=("derivative", "max", "candidates"),
        parity=_assembly_parity,
        reference=_assembly_reference,
        module="calculus",
    )
