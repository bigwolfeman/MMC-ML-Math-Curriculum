"""Python ops of the verified-goal breadth bands 77-79, the "Asked" sibling stages (Spec 03 stage building, W-VB76).

| op | question (stage) | emitters (one program shape each) |
|---|---|---|
| `b77_relative_error_<s>` | the first-order relative error bound ρ = \\|f'(x)\\|·\\|Δx\\| / \\|f(x)\\| (77.9) | `abs` over `Fraction`s; `sympy.Abs` over `sympy.Rational`s |
| `b77_midpoint_rule`, `b77_trapezoid_rule` | the composite midpoint or trapezoid rule for ∫f over [a,b] with n subintervals (77.12) | the nodes in a generator over `range(n)` with `.subs`, step `sympy.Rational`; the same with the step a `Fraction` |
| `b78_kl_finite_<p>_<q>` | whether D(p‖q) is finite: no i with pᵢ > 0 and qᵢ = 0 (78.11) | `any` over `zip`; `all` over the support of p |
| `b78_mle_index` | the index of the candidate θ that maximises θ^k(1−θ)^(n−k) (78.13) | the likelihoods keyed by index, `max(L, key=L.get)`; `max` over (likelihood, index) pairs |
| `b78_mse_<s>` | the mean squared error E[(T−θ)²] of a two-point estimator (78.14) | Σ P(x)(x − θ)² over the pairs; variance plus squared bias |
| `b78_penalized_argmin_<s>` | the index of the model minimising loss + λ‖w‖² (78.15) | the objectives keyed by index, `min(J, key=J.get)`; `min` over (objective, index) pairs |
| `b78_preactivation` | z = w·x + b (78.16) | `sum` over `zip`; `sympy.Matrix(w).dot(sympy.Matrix(x))` |
| `b78_brier_score` | B = Σ(pⱼ − yⱼ)²/N (78.17) | `Fraction(Σ, len)`; `sympy.Rational(Σ, len)` |
| `b79_power_ratio_<s>` | Q(kx)/Q(x) = kᵉ for Q ∝ xᵉ (79.10) | `Fraction(k) ** e`; `sympy.Rational(k) ** e` |
| `b79_sum_dimensionless`, `b79_product_dimensionless` | whether q₁ + q₂ (both dimensionless) or q₁·q₂ (exponents cancel) is dimensionless (79.11) | the dimension tuples compared; the exponents summed with `zip` |
| `b79_tank_rate_<s>` | dS/dt = r_in − c·S (79.12) | `Fraction`s; `sympy.Rational`s |
| `b79_spring_extension_<s>` | x = mg/k from k·x = mg (79.13) | `Fraction(mg, k)`; `sympy.solve(sympy.Eq(k * x, mg), x)` is not open (no question letter), so `sympy.Rational(mg, k)` |
| `b79_sensitivity` | σ = Σ eᵢdᵢ (79.14) | `sum` over `zip`; `sympy.Matrix(e).dot(sympy.Matrix(d))` |
| `b79_inverse_square_predict` | I at r for the model I·r² = C fitted to the data (79.15) | C as the mean of I·r² over the data; C as the one value of the set {I·r²} (the data agree) |

`<s>` names the written shape of the op's quantities, one letter each: `i` an integer (one question number), `f` a
fraction p/q (two numbers: a fraction of the prose reads as two numbers, the `gd_step_<s>` precedent of
`lean_optimization_b`). `<p>_<q>` names 78.11's entries the same way. Each lane's op lines select the shape by a
`search(...)` predicate on the question.

Why Python. These answers are the arithmetic of a definition (a relative error bound, a quadrature rule, an MSE, a Brier score, a dimension check, a balance law), an index into a list, or a label:
no Mathlib notion states them, so a Lean statement would be the arithmetic itself, a shadow of the question (STYLE
§6.1 probe; the band-37 `confusion_metrics` and the band-70 `policy_value` precedent). 78.16 and 79.14 write
vectors whose length changes from draw to draw (the band-37 `normalize_weights` precedent).

Every op checks that its numbers are an instance of the object it computes (a distribution sums to 1, the stated
candidate list starts at index 0, the data of 79.15 agree on C) and refuses the rest (`op_arg_type`).
"""
from __future__ import annotations

import random
from fractions import Fraction

import sympy

from olympiad_data.core.text_norm import RENDER_MINUS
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

INT = T("Int")
NUM = T("Rational")
LABEL = T("Label")
STRUCT = T("Structure")
PROSE = T("Expr")
MODULE = "breadth_b"


# ---------------------------------------------------------------- reading the question

def _val(a) -> Fraction:
    """The signed value of a number reference."""
    return Fraction(str(a.atom.value))


def _int(op: str, a) -> int:
    v = _val(a)
    if v.denominator != 1:
        raise ArgumentTypeError(f"{op}: {a.atom.text!r} is not an integer")
    return int(v)


def _split(op: str, shape: str, args) -> list:
    """The quantities of a shape, each as (its references, its value): `i` takes one reference, `f` two (p/q)."""
    out, i = [], 0
    for s in shape:
        if s == "i":
            out.append(((args[i],), Fraction(_int(op, args[i]))))
            i += 1
        else:
            p, q = _int(op, args[i]), _int(op, args[i + 1])
            if q <= 0 or args[i + 1].atom.negative:
                raise ArgumentTypeError(f"{op}: {p}/{q} is not a fraction with a positive denominator")
            out.append(((args[i], args[i + 1]), Fraction(p, q)))
            i += 2
    if i != len(args):
        raise ArgumentTypeError(f"{op}: {len(args)} references for the shape {shape!r}")
    return out


def _src(refs: tuple, ctor: str) -> str:
    """A quantity's Python source: the integer as written, a fraction through `ctor` (`Fraction`, `sympy.Rational`)."""
    return refs[0].py if len(refs) == 1 else f"{ctor}({refs[0].py}, {refs[1].py})"


def _shape_params(names: tuple, shape: str) -> tuple:
    out = []
    for name, s in zip(names, shape):
        out += [(name, INT)] if s == "i" else [(f"{name}_p", INT), (f"{name}_q", INT)]
    return tuple(out)


def _refs(shape: str, start: int = 1) -> str:
    return ", ".join(f"n{k}" for k in range(start, start + sum(1 if s == "i" else 2 for s in shape)))


def _structure_values(op: str, a) -> list:
    """The values of a flat structure of numbers (`[1,−3]`, `(4/9,2/9)`), in question order."""
    node = getattr(a.atom, "node", None)
    if not isinstance(node, tuple) or node[0] != "group" or node[2] or not node[3]:
        raise ArgumentTypeError(f"{op}: {getattr(a.atom, 'text', a)!r} is not a flat list of numbers")
    if any(x[:2] != ("atom", "number") for x in node[3]):
        raise ArgumentTypeError(f"{op}: {a.atom.text!r} is not a flat list of numbers")
    return [Fraction(x[2].replace(RENDER_MINUS, "-")) for x in node[3]]


def _pair_values(op: str, a) -> list:
    """The (u, v) number pairs of a structure `[(a,b),(c,d)]` (`,` or `;` between pairs), in question order."""
    node = getattr(a.atom, "node", None)
    if not isinstance(node, tuple) or node[0] != "group" or node[2] or not node[3]:
        raise ArgumentTypeError(f"{op}: {getattr(a.atom, 'text', a)!r} is not a list of pairs")
    out = []
    for item in node[3]:
        if item[0] != "group" or len(item[3]) != 2 or any(x[:2] != ("atom", "number") for x in item[3]):
            raise ArgumentTypeError(f"{op}: {a.atom.text!r}: {item!r} is not a pair of numbers")
        out.append(tuple(Fraction(x[2].replace(RENDER_MINUS, "-")) for x in item[3]))
    return out


def _q(v: Fraction) -> str:
    """A rational as a question writes it: `−3`, `7/2`."""
    v = Fraction(v)
    sign = RENDER_MINUS if v < 0 else ""
    v = abs(v)
    return f"{sign}{v.numerator}" if v.denominator == 1 else f"{sign}{v.numerator}/{v.denominator}"


def _register_shapes(base: str, shapes: tuple, build) -> None:
    """Register `<base>_<shape>` for each shape; `build(shape)` returns the Op (its name is set here)."""
    for shape in shapes:
        op = build(shape)
        register(lambda op=op: op)


# ---------------------------------------------------------------- 77.9: the first-order relative error bound

_RE_SHAPES = ("ifi", "ffi", "iff", "fff")  # f'(x), |Δx|, f(x)


def _re_build(shape: str) -> Op:
    name = f"b77_relative_error_{shape}"

    def parts(*args):
        (fp_r, fp), (dx_r, dx), (fx_r, fx) = _split(name, shape, args)
        if dx <= 0 or fx == 0:
            raise ArgumentTypeError(f"{name}: |Δx| ≤ {dx} and f(x) = {fx}: the bound needs Δx > 0 and f(x) ≠ 0")
        return (fp_r, fp), (dx_r, dx), (fx_r, fx)

    def _fraction(*args) -> Prog:
        """|f'(x)|·|Δx| / |f(x)| over `Fraction`s (an integer f(x) divides a Fraction, never an int)."""
        (fp_r, _), (dx_r, _), (fx_r, _) = parts(*args)
        return Prog((), R.expr(f"abs({_src(fp_r, 'Fraction')}) * {_src(dx_r, 'Fraction')} / abs({_src(fx_r, 'Fraction')})"))

    def _sympy(*args) -> Prog:
        """The same bound in sympy numbers: `sympy.Abs` of `sympy.Rational`s."""
        (fp_r, _), (dx_r, _), (fx_r, _) = parts(*args)
        return Prog((), R.expr(f"sympy.Abs({_src(fp_r, 'sympy.Rational')}) * {_src(dx_r, 'sympy.Rational')} / "
                               f"sympy.Abs({_src(fx_r, 'sympy.Rational')})"))

    def reference(*args) -> str:
        """By another route: |Δy| ≤ |f'||Δx| first, then the ratio as one Fraction of numerators and denominators."""
        (_, fp), (_, dx), (_, fx) = parts(*args)
        dy = abs(fp) * dx
        return str(Fraction(dy.numerator * abs(fx).denominator, dy.denominator * abs(fx).numerator))

    def parity(rng: random.Random) -> Case:
        vals = []
        for s, pool in zip(shape, (range(-9, 10), None, range(-9, 10))):
            if pool is None:
                vals.append(Fraction(1, rng.choice((20, 50, 100))))
            elif s == "i":
                vals.append(Fraction(rng.choice([v for v in pool if v != 0])))
            else:
                vals.append(Fraction(rng.choice((-1, 1)) * rng.randint(1, 9), rng.randint(2, 9)))
                while vals[-1].denominator == 1:
                    vals[-1] = Fraction(rng.choice((-1, 1)) * rng.randint(1, 9), rng.randint(2, 9))
        fp, dx, fx = vals
        q = (f"Let f satisfy f'(x)={_q(fp)} and |Δx|≤{_q(dx)} near x, with |Δy|≤|f'(x)|·|Δx| by the first-order "
             f"bound. Given f(x)={_q(fx)}, decide whether the relative error ρ=|Δy|/|f(x)| is defined. If defined, "
             "give ρ; if not, give rel_undefined.")
        return Case(q, f"{name}({_refs(shape)})")

    return Op(name=name, params=_shape_params(("fp", "dx", "fx"), shape), result_type=NUM,
              python_emitters=(Emitter("abs(f') * |Δx| / abs(f(x)) over Fraction", _fraction),
                               Emitter("sympy.Abs(f') * |Δx| / sympy.Abs(f(x)) over sympy.Rational", _sympy)),
              comparator="rational",
              why="the first-order relative error bound ρ = |Δy|/|f(x)| with |Δy| ≤ |f'(x)|·|Δx|, defined when f(x) ≠ 0 "
                  "(the lane excludes f(x) = 0); asked by `the relative error ρ=|Δy|/|f(x)|` and `the first-order bound`",
              words=("the relative error ρ=|Δy|/|f(x)|", "the first-order bound"),
              parity=parity, reference=reference, module=MODULE)


_register_shapes("b77_relative_error", _RE_SHAPES, _re_build)


# ---------------------------------------------------------------- 77.12: the composite midpoint and trapezoid rules

def _quadrature_args(op: str, f, a, b, n) -> tuple:
    """(variable, body node, a, b, n) of `f(x)=e on [a,b] … n=k subintervals`: the ends are the function head's
    domain, and the op line's a and b must be those numbers."""
    atom = f.atom
    if not isinstance(atom, TR.ProseSpan) or atom.head != "function" or len(atom.domain) != 2:
        raise ArgumentTypeError(f"{op}: the argument is a prose function head `f(x)=e on [a,b]` (an eN reference)")
    node = f.node
    if any(s != atom.variable for s in R.letters(node)):
        raise ArgumentTypeError(f"{op}: {atom.text!r} names other letters than {atom.variable}")
    lo, hi = (Fraction(str(TR.value_of(t.node))) for t in atom.domain)
    va, vb, vn = _val(a), _val(b), _val(n)
    if (va, vb) != (lo, hi) or lo >= hi or vn.denominator != 1 or vn < 1:
        raise ArgumentTypeError(f"{op}: [{va}, {vb}] with n = {vn} is not the domain [{lo}, {hi}] cut in n ≥ 1 parts")
    try:
        sympy.Poly(R.value(node), sympy.Symbol(atom.variable))
    except sympy.PolynomialError:
        raise NotApplicable(f"{op}: {atom.text!r} is not a polynomial in {atom.variable}") from None
    return atom.variable, node, lo, hi, int(vn)


def _step(a, b, n, ctor: str) -> str:
    return f"{ctor}({R.sub(b.py, a.py)}, {n.py})"


def _midpoint(ctor: str):
    def emit(f, a, b, n) -> Prog:
        x, node, *_ = _quadrature_args("b77_midpoint_rule", f, a, b, n)
        body = R.src(node)
        return Prog((f"h = {_step(a, b, n, ctor)}",),
                    R.expr(f"h * sum(({body}).subs({x}, {a.py} + (i + {ctor}(1, 2)) * h) for i in range({n.py}))"))
    return emit


def _trapezoid(ctor: str):
    def emit(f, a, b, n) -> Prog:
        x, node, *_ = _quadrature_args("b77_trapezoid_rule", f, a, b, n)
        body = R.src(node)
        return Prog((f"h = {_step(a, b, n, ctor)}",),
                    R.expr(f"h * sum(({body}).subs({x}, {a.py} + i * h) * (1 if 0 < i < {n.py} else {ctor}(1, 2)) "
                           f"for i in range({n.py} + 1))"))
    return emit


def _quad_reference(rule: str):
    def reference(f, a, b, n) -> str:
        """By another route: the panel sums one panel at a time, f evaluated exactly at each panel's points."""
        x, node, lo, hi, k = _quadrature_args(f"b77_{rule}_rule", f, a, b, n)
        fx = R.value(node)
        h = (hi - lo) / k
        total = sympy.Integer(0)
        for i in range(k):
            left, right = lo + i * h, lo + (i + 1) * h
            at = (lambda t: fx.subs(sympy.Symbol(x), sympy.Rational(t.numerator, t.denominator)))  # noqa: E731
            total += sympy.Rational(h.numerator, h.denominator) * (at((left + right) / 2) if rule == "midpoint"
                                                                    else (at(left) + at(right)) / 2)
        return str(total)
    return reference


def _linear_text(c0: int, c1: int) -> str:
    """The generator's linear function text: `1-2x`, `-3-2x`, `1-x`, `2+x`."""
    lead = f"{c0}"
    mag = "" if abs(c1) == 1 else str(abs(c1))
    return f"{lead}{'-' if c1 < 0 else '+'}{mag}x"


def _quad_parity(rule: str):
    def parity(rng: random.Random) -> Case:
        c0, c1 = rng.randint(-4, 4), rng.choice((-3, -2, -1, 1, 2, 3))
        lo = rng.randint(-2, 1)
        hi = lo + rng.randint(1, 3)
        n = rng.randint(1, 4)
        fn = _linear_text(c0, c1)
        q = (f"Let f(x)={fn} on [{_q(lo)},{_q(hi)}]. Use the {rule} rule with n={n} subintervals to find ∫f dx.")
        k = len(TR.transcribe(q).numbers)
        return Case(q, f"b77_{rule}_rule(e1, n{k - 2}, n{k - 1}, n{k})")
    return parity


for _rule, _emit in (("midpoint", _midpoint), ("trapezoid", _trapezoid)):
    def _quad_op(rule=_rule, emit=_emit) -> Op:
        word = "the midpoint rule" if rule == "midpoint" else "the trapezoid rule"
        shape = ("nodes a + (i + 1/2)h, i < n" if rule == "midpoint"
                 else "nodes a + ih, i ≤ n, end weights 1/2")
        return Op(name=f"b77_{rule}_rule", params=(("f", PROSE), ("a", INT), ("b", INT), ("n", INT)), result_type=NUM,
                  python_emitters=(Emitter(f"h = sympy.Rational((b - a), n); h * sum over {shape}", emit("sympy.Rational")),
                                   Emitter(f"h = Fraction((b - a), n); h * sum over {shape}", emit("Fraction"))),
                  comparator="rational",
                  why=f"{word} with n subintervals for ∫f over [a,b]: step h = (b − a)/n and the weighted sum of f at "
                      f"the rule's nodes; asked by `use {word}` with `n=k subintervals`",
                  words=(word, "subintervals"), parity=_quad_parity(rule), reference=_quad_reference(rule),
                  module=MODULE)
    register(_quad_op)


# ---------------------------------------------------------------- 78.11: is D(p‖q) finite?

_FINITE, _INFINITE = "finite", "infinite"
_KL_SHAPES = (("ff", "ff"), ("ff", "ii"), ("fff", "fff"), ("fff", "ffi"), ("fff", "fif"), ("fff", "iff"),
              ("ffff", "ffff"), ("ffff", "fffi"), ("ffff", "ffif"), ("ffff", "fiff"), ("ffff", "ifff"))


def _kl_build(p_shape: str, q_shape: str) -> Op:
    name = f"b78_kl_finite_{p_shape}_{q_shape}"
    k = len(p_shape)

    def parts(*args):
        cut = sum(1 if s == "i" else 2 for s in p_shape)
        p, q = _split(name, p_shape, args[:cut]), _split(name, q_shape, args[cut:])
        for dist in (p, q):
            vals = [v for _, v in dist]
            if any(v < 0 for v in vals) or sum(vals) != 1:
                raise ArgumentTypeError(f"{name}: {[str(v) for v in vals]} is not a probability distribution")
        return p, q

    def tup(dist) -> str:
        return "(" + ", ".join(_src(r, "Fraction") for r, _ in dist) + ")"

    def _any(*args) -> Prog:
        """Infinite exactly when some i has pᵢ > 0 and qᵢ = 0: `any` over the zipped entries."""
        p, q = parts(*args)
        return Prog((), R.expr(f"'{_INFINITE}' if any(p_i > 0 and q_i == 0 for p_i, q_i in zip({tup(p)}, {tup(q)})) "
                               f"else '{_FINITE}'"))

    def _support(*args) -> Prog:
        """Finite exactly when q is positive on the support of p: `all` over the entries with pᵢ > 0."""
        p, q = parts(*args)
        return Prog((), R.expr(f"'{_FINITE}' if all(q_i > 0 for p_i, q_i in zip({tup(p)}, {tup(q)}) if p_i > 0) "
                               f"else '{_INFINITE}'"))

    def reference(*args) -> str:
        """By another route: the index sets of the two supports, compared."""
        p, q = parts(*args)
        sp = {i for i, (_, v) in enumerate(p) if v > 0}
        sq = {i for i, (_, v) in enumerate(q) if v > 0}
        return _FINITE if sp <= sq else _INFINITE

    def parity(rng: random.Random) -> Case:
        def dist(shape: str) -> list:
            while True:
                if all(s == "i" for s in shape):
                    vals = [Fraction(0)] * len(shape)
                    vals[rng.randrange(len(shape))] = Fraction(1)
                    return vals
                den = rng.choice((2, 3, 4, 5, 7, 8, 9, 10))
                fr = [i for i, s in enumerate(shape) if s == "f"]
                cuts = sorted(rng.randint(1, den - 1) for _ in range(len(fr) - 1)) if len(fr) > 1 else []
                parts_ = [b - a for a, b in zip([0, *cuts], [*cuts, den])]
                if any(x <= 0 for x in parts_):
                    continue
                vals = [Fraction(0)] * len(shape)
                for i, x in zip(fr, parts_):
                    vals[i] = Fraction(x, den)
                if all(v.denominator != 1 for v in (vals[i] for i in fr)):
                    return vals
        p, q = dist(p_shape), dist(q_shape)

        def named(letter, vals):
            return ", ".join(f"{letter}{'₀₁₂₃'[i]}={_q(v)}" for i, v in enumerate(vals))
        text = (f"Let p have {named('p', p)} and q have {named('q', q)} (probability distributions). Decide whether "
                "the KL divergence D(p‖q)=Σp_i·log₂(p_i/q_i) is finite. Answer finite or infinite.")
        return Case(text, f"{name}({_refs(p_shape + q_shape)})")

    params = tuple((f"p{i}_{j}", INT) for i, s in enumerate(p_shape) for j in range(1 if s == "i" else 2)) + \
        tuple((f"q{i}_{j}", INT) for i, s in enumerate(q_shape) for j in range(1 if s == "i" else 2))
    return Op(name=name, params=params, result_type=LABEL,
              python_emitters=(Emitter("'infinite' if any(p > 0 and q == 0) over zip", _any),
                               Emitter("'finite' if all(q > 0 for the entries with p > 0)", _support)),
              comparator="label",
              why=f"whether the KL divergence D(p‖q) = Σ pᵢ log₂(pᵢ/qᵢ) of two distributions on {k} points is finite: "
                  "it is infinite exactly when some pᵢ > 0 has qᵢ = 0 (the support of p is not inside the support of "
                  "q); asked by `decide whether the KL divergence` `is finite`, labels finite, infinite",
              words=("decide whether the KL divergence", "is finite"),
              parity=parity, reference=reference, module=MODULE)


for _ps, _qs in _KL_SHAPES:
    register(lambda _ps=_ps, _qs=_qs: _kl_build(_ps, _qs))


# ---------------------------------------------------------------- 78.13: the maximum-likelihood candidate

def _mle_parts(op: str, k, n, lo, thetas, one) -> tuple:
    kk, nn, first, o = _int(op, k), _int(op, n), _int(op, lo), _int(op, one)
    ts = _structure_values(op, thetas)
    if first != 0 or o != 1 or not 0 <= kk <= nn or any(not 0 < t < 1 for t in ts) or len(ts) < 2:
        raise ArgumentTypeError(f"{op}: k={kk}, n={nn}, first index {first}, the 1 of (1−θ) {o}, θ in {ts}")
    L = [t ** kk * (1 - t) ** (nn - kk) for t in ts]
    if L.count(max(L)) > 1:
        raise ArgumentTypeError(f"{op}: two candidates tie for the maximum: the question states no tie rule")
    return kk, nn, ts, L


def _mle_dict(k, n, lo, thetas, one) -> Prog:
    """The likelihood of each candidate keyed by its index; the key of the largest (`max(L, key=L.get)`)."""
    _mle_parts("b78_mle_index", k, n, lo, thetas, one)
    return Prog((f"L = {{i: t ** {k.py} * ({one.py} - t) ** ({n.py} - {k.py}) for i, t in enumerate({thetas.ordered()}, start={lo.py})}}",),
                "max(L, key=L.get)")


def _mle_pairs(k, n, lo, thetas, one) -> Prog:
    """`max` over (likelihood, index) pairs, the index read from the best pair."""
    _mle_parts("b78_mle_index", k, n, lo, thetas, one)
    return Prog((), R.expr(f"max((t ** {k.py} * ({one.py} - t) ** ({n.py} - {k.py}), i) "
                           f"for i, t in enumerate({thetas.ordered()}, start={lo.py}))[1]"))


def _mle_reference(k, n, lo, thetas, one) -> str:
    """By another route: the log-likelihood ratio of neighbours; the first candidate whose successor is not
    better (the likelihood is unimodal in θ)."""
    kk, nn, ts, L = _mle_parts("b78_mle_index", k, n, lo, thetas, one)
    order = sorted(range(len(ts)), key=lambda i: (-L[i], i))
    return str(order[0])


# The four candidate lists 78.13 draws (seeds 1-400), with n = 2..8 tosses: 144 questions, the whole real space (N-55)
_MLE_LISTS = ((Fraction(1, 3), Fraction(1, 2), Fraction(2, 3)), (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)),
              tuple(Fraction(i, 5) for i in range(1, 5)), tuple(Fraction(i, 8) for i in (1, 3, 5, 7)))


def _mle_parity(rng: random.Random) -> Case:
    while True:  # 78.13 draws no tie (0 of seeds 1-400); the op refuses one
        n = rng.randint(2, 8)
        k = rng.randint(0, n)
        ts = rng.choice(_MLE_LISTS)
        L = [t ** k * (1 - t) ** (n - k) for t in ts]
        if L.count(max(L)) == 1:
            break
    q = (f"A coin shows k={k} heads in n={n} tosses. Candidates 0..{len(ts) - 1} are θ∈[{','.join(_q(t) for t in ts)}] "
         "in order. Find the index of the θ that maximises the likelihood L(θ)=θ^k(1−θ)^(n−k).")
    last = len(TR.transcribe(q).numbers)
    return Case(q, f"b78_mle_index(n1, n2, n3, d1, n{last})")


@register
def b78_mle_index() -> Op:
    return Op(name="b78_mle_index",
              params=(("k", INT), ("n", INT), ("first", INT), ("thetas", STRUCT), ("one", INT)), result_type=INT,
              python_emitters=(Emitter("L = {index: likelihood}; max(L, key=L.get)", _mle_dict),
                               Emitter("max over (likelihood, index) pairs", _mle_pairs)),
              comparator="int",
              why="the maximum-likelihood candidate of a binomial sample: the index (from 0, as the question numbers "
                  "the candidates) of the θ with the largest L(θ) = θ^k(1−θ)^(n−k); a tie is refused (no tie rule "
                  "stated); asked by `the index of the θ that maximises the likelihood`",
              words=("the index of the θ that maximises the likelihood",),
              parity=_mle_parity, reference=_mle_reference, module=MODULE)


# ---------------------------------------------------------------- 78.14: the MSE of a two-point estimator

def _mse_build(shape: str) -> Op:
    name = f"b78_mse_{shape}"

    def parts(*args):
        cut = 1 if shape == "i" else 2
        ((th_r, theta),) = _split(name, shape, args[:cut])
        pair1 = _structure_values(name, args[cut])
        if len(pair1) != 2:
            raise ArgumentTypeError(f"{name}: {args[cut].atom.text!r} is not one pair (x,P)")
        x2, (pn, pd) = _int(name, args[cut + 1]), (_int(name, args[cut + 2]), _int(name, args[cut + 3]))
        pairs = [(pair1[0], pair1[1]), (Fraction(x2), Fraction(pn, pd))]
        if any(p <= 0 for _, p in pairs) or sum(p for _, p in pairs) != 1:
            raise ArgumentTypeError(f"{name}: the probabilities {[str(p) for _, p in pairs]} are not a distribution")
        return th_r, theta, args[cut], args[cut + 1:], pairs

    def pairs_src(d, rest, ctor) -> str:
        x2, pn, pd = rest
        return f"({d.py}, ({x2.py}, {ctor}({pn.py}, {pd.py})))"

    def _direct(*args) -> Prog:
        """E[(T − θ)²] as Σ P(x)·(x − θ)² over the pairs."""
        th_r, _, d, rest, *_ = parts(*args)
        return Prog((), R.expr(f"sum(p * ({R.sub('x', _src(th_r, 'Fraction'))}) ** 2 for x, p in {pairs_src(d, rest, 'Fraction')})"))

    def _bias_variance(*args) -> Prog:
        """The decomposition MSE = Var(T) + (E[T] − θ)²: the mean first, then both terms."""
        th_r, _, d, rest, *_ = parts(*args)
        return Prog((f"pairs = {pairs_src(d, rest, 'Fraction')}", "mean = sum(p * x for x, p in pairs)"),
                    R.expr(f"sum(p * (x - mean) ** 2 for x, p in pairs) + ({R.sub('mean', _src(th_r, 'Fraction'))}) ** 2"))

    def reference(*args) -> str:
        """By another route: E[T²] − 2θE[T] + θ²."""
        _, theta, _, _, pairs = parts(*args)
        et = sum(p * x for x, p in pairs)
        et2 = sum(p * x * x for x, p in pairs)
        return str(et2 - 2 * theta * et + theta * theta)

    def parity(rng: random.Random) -> Case:
        # the targets 78.14 draws (seeds 1-400): θ = 1..6 or 1/2, 3/2, 5/2
        theta = Fraction(rng.randint(1, 6)) if shape == "i" else Fraction(rng.choice((1, 3, 5)), 2)
        den = rng.choice((3, 4, 5))
        a = rng.randint(1, den - 1)
        x1, x2 = rng.randint(-3, 6), rng.randint(-3, 6)
        q = (f"An estimator T targets θ={_q(theta)} and takes value x with probability P(x) over the pairs (x,P): "
             f"({_q(x1)},{_q(Fraction(a, den))}), ({_q(x2)},{_q(Fraction(den - a, den))}). Find its mean squared "
             "error MSE=E[(T−θ)²].")
        cut = 1 if shape == "i" else 2
        return Case(q, f"{name}({_refs(shape)}, d1, n{cut + 4}, n{cut + 5}, n{cut + 6})")

    return Op(name=name, params=_shape_params(("theta",), shape) + (("first", STRUCT), ("x2", INT), ("p2_p", INT),
                                                                      ("p2_q", INT)),
              result_type=NUM,
              python_emitters=(Emitter("Σ P(x)(x − θ)² over the pairs", _direct),
                               Emitter("Var(T) + (E[T] − θ)²", _bias_variance)),
              comparator="rational",
              why="the mean squared error E[(T − θ)²] of an estimator T that takes two values with stated "
                  "probabilities; asked by `mean squared error MSE=E[(T−θ)²]` with `the pairs (x,P)`",
              words=("mean squared error MSE=E[(T−θ)²]", "the pairs (x,P)"),
              parity=parity, reference=reference, module=MODULE)


_register_shapes("b78_mse", ("i", "f"), _mse_build)


# ---------------------------------------------------------------- 78.15: the model that minimises loss + λ‖w‖²

def _pen_build(shape: str) -> Op:
    name = f"b78_penalized_argmin_{shape}"

    def parts(first, models, *lam):
        if _int(name, first) != 0:
            raise ArgumentTypeError(f"{name}: the models are numbered from {_int(name, first)}, not 0")
        pairs = _pair_values(name, models)
        ((lam_r, lam_v),) = _split(name, shape, lam)
        J = [loss + lam_v * w2 for loss, w2 in pairs]
        if lam_v < 0 or any(w2 < 0 for _, w2 in pairs) or J.count(min(J)) > 1:
            raise ArgumentTypeError(f"{name}: λ = {lam_v}, ‖w‖² {[str(w) for _, w in pairs]}; ties {J.count(min(J))}")
        return lam_r, J

    def _dict(first, models, *lam) -> Prog:
        """The objective of each model keyed by its index; the key of the least (`min(J, key=J.get)`)."""
        lam_r, _ = parts(first, models, *lam)
        return Prog((f"J = {{i: loss + {_src(lam_r, 'Fraction')} * w2 for i, (loss, w2) in enumerate({models.ordered()}, start={first.py})}}",),
                    "min(J, key=J.get)")

    def _pairs(first, models, *lam) -> Prog:
        """`min` over (objective, index) pairs, the index read from the best pair."""
        lam_r, _ = parts(first, models, *lam)
        return Prog((), R.expr(f"min((loss + {_src(lam_r, 'Fraction')} * w2, i) for i, (loss, w2) in "
                               f"enumerate({models.ordered()}, start={first.py}))[1]"))

    def reference(first, models, *lam) -> str:
        """By another route: sort the indices by objective."""
        _, J = parts(first, models, *lam)
        return str(sorted(range(len(J)), key=J.__getitem__)[0])

    def parity(rng: random.Random) -> Case:
        while True:
            m = rng.randint(2, 4)
            # one type per column: the losses all integers or all halves (`_unify` types a column with both as a
            # mixed structure today; W-API2 compile-unify.patch)
            den = rng.choice((1, 1, 2))
            pairs = [(Fraction(rng.randrange(1, 17) if den == 1 else 2 * rng.randrange(0, 8) + 1, den),
                      Fraction(rng.randint(0, 9))) for _ in range(m)]
            lam = Fraction(rng.randint(1, 3)) if shape == "i" else Fraction(1, rng.choice((2, 4, 10)))
            J = [a + lam * b for a, b in pairs]
            if J.count(min(J)) == 1:
                break
        data = ", ".join(f"({_q(a)},{_q(b)})" for a, b in pairs)
        q = (f"Models 0..{m - 1} have (loss,‖w‖²)=[{data}]. With λ={_q(lam)}, find the index of the model minimising "
             "J=loss+λ·‖w‖².")
        k = len(TR.transcribe(q).numbers)
        lam_refs = f"n{k}" if shape == "i" else f"n{k - 1}, n{k}"
        return Case(q, f"{name}(n1, d1, {lam_refs})")

    return Op(name=name, params=(("first", INT), ("models", STRUCT)) + _shape_params(("lam",), shape),
              result_type=INT,
              python_emitters=(Emitter("J = {index: loss + λ‖w‖²}; min(J, key=J.get)", _dict),
                               Emitter("min over (objective, index) pairs", _pairs)),
              comparator="int",
              why="L2-penalized model selection: the index (from 0, as the question numbers the models) of the model "
                  "with the least J = loss + λ‖w‖²; a tie is refused (no tie rule stated); asked by `find the index "
                  "of the model minimising J=loss+λ·‖w‖²`",
              words=("find the index of the model minimising J=loss+λ·‖w‖²",),
              parity=parity, reference=reference, module=MODULE)


_register_shapes("b78_penalized_argmin", ("i", "f"), _pen_build)


# ---------------------------------------------------------------- 78.16, 79.14: a dot product (plus a bias)

def _vectors(op: str, u, v) -> tuple:
    a, b = _structure_values(op, u), _structure_values(op, v)
    if len(a) != len(b):
        raise ArgumentTypeError(f"{op}: {u.atom.text!r} and {v.atom.text!r} have different lengths")
    return a, b


def _pre_zip(w, x, b) -> Prog:
    """Σ wᵢxᵢ by `sum` over `zip`, plus b."""
    _vectors("b78_preactivation", w, x)
    return Prog((), R.plus(f"sum(wi * xi for wi, xi in zip({w.ordered()}, {x.ordered()}))", b.py))


def _pre_matrix(w, x, b) -> Prog:
    """w·x as `sympy.Matrix(w).dot(sympy.Matrix(x))`, plus b."""
    _vectors("b78_preactivation", w, x)
    return Prog((), R.plus(f"sympy.Matrix({w.ordered()}).dot(sympy.Matrix({x.ordered()}))", b.py))


def _pre_reference(w, x, b) -> str:
    """By another route: the running sum of products, one index at a time."""
    a, c = _vectors("b78_preactivation", w, x)
    total = _val(b)
    for i in range(len(a)):
        total += a[i] * c[i]
    return str(total)


def _vec_text(vals) -> str:
    return "[" + ",".join(_q(v) for v in vals) + "]"


def _pre_parity(rng: random.Random) -> Case:
    k = rng.randint(1, 3)
    w = [rng.randint(-4, 4) for _ in range(k)]
    x = [rng.randint(-4, 4) for _ in range(k)]
    b = rng.randint(-4, 4)
    q = f"Let w={_vec_text(w)}, x={_vec_text(x)}, b={_q(b)}. Find the pre-activation z=w·x+b."
    return Case(q, f"b78_preactivation(d1, d2, n{2 * k + 1})")


@register
def b78_preactivation() -> Op:
    return Op(name="b78_preactivation", params=(("w", STRUCT), ("x", STRUCT), ("b", INT)), result_type=NUM,
              python_emitters=(Emitter("sum(w_i x_i) over zip, + b", _pre_zip),
                               Emitter("sympy.Matrix(w).dot(sympy.Matrix(x)) + b", _pre_matrix)),
              comparator="rational",
              why="the pre-activation z = w·x + b of one neuron: the dot product of the weight and input vectors plus "
                  "the bias; asked by `the pre-activation z=w·x+b`",
              words=("the pre-activation z=w·x+b",), parity=_pre_parity, reference=_pre_reference, module=MODULE)


def _sens_zip(e, d) -> Prog:
    """Σ eᵢdᵢ by `sum` over `zip`."""
    _vectors("b79_sensitivity", e, d)
    return Prog((), f"sum(ei * di for ei, di in zip({e.ordered()}, {d.ordered()}))")


def _sens_matrix(e, d) -> Prog:
    """Σ eᵢdᵢ as `sympy.Matrix(e).dot(sympy.Matrix(d))`."""
    _vectors("b79_sensitivity", e, d)
    return Prog((), f"sympy.Matrix({e.ordered()}).dot(sympy.Matrix({d.ordered()}))")


def _sens_reference(e, d) -> str:
    a, b = _vectors("b79_sensitivity", e, d)
    total = Fraction(0)
    for i in range(len(a)):
        total += a[i] * b[i]
    return str(total)


def _sens_parity(rng: random.Random) -> Case:
    k = rng.randint(1, 3)
    e = [rng.choice((-3, -2, -1, 1, 2, 3)) for _ in range(k)]
    d = [Fraction(rng.randint(-5, 5), 100) for _ in range(k)]
    q = (f"Q depends on parameters with exponents e={_vec_text(e)}. Under fractional shifts d={_vec_text(d)}, find the "
         "first-order relative change σ=Σe_i·d_i.")
    return Case(q, "b79_sensitivity(d1, d2)")


@register
def b79_sensitivity() -> Op:
    return Op(name="b79_sensitivity", params=(("e", STRUCT), ("d", STRUCT)), result_type=NUM,
              python_emitters=(Emitter("sum(e_i d_i) over zip", _sens_zip),
                               Emitter("sympy.Matrix(e).dot(sympy.Matrix(d))", _sens_matrix)),
              comparator="rational",
              why="the first-order relative change of Q = Π xᵢ^eᵢ under fractional shifts dᵢ: σ = Σ eᵢdᵢ (the "
                  "logarithmic derivative); asked by `the first-order relative change σ=Σe_i·d_i`",
              words=("the first-order relative change σ=Σe_i·d_i",), parity=_sens_parity, reference=_sens_reference,
              module=MODULE)


# ---------------------------------------------------------------- 78.17: the Brier score

def _brier_parts(op: str, outcomes, pairs) -> list:
    ys = _structure_values(op, outcomes)
    if sorted(ys) != [0, 1]:
        raise ArgumentTypeError(f"{op}: the outcome set {outcomes.atom.text!r} is not {{0,1}}")
    pv = _pair_values(op, pairs)
    if any(not 0 <= p <= 1 or y not in (0, 1) for p, y in pv):
        raise ArgumentTypeError(f"{op}: {pairs.atom.text!r} holds a probability outside [0,1] or an outcome not in {{0,1}}")
    return pv


def _outcome_digits(outcomes) -> tuple:
    """The 0 and the 1 of the outcome set y∈{0,1}: the Brier score assumes that space (`_brier_parts` checks it), and
    no program writes it (`Prog.consumed`)."""
    return ("0", "1")


def _brier_fraction(outcomes, pairs) -> Prog:
    """Σ(pⱼ − yⱼ)² over the forecasts, divided by N = `len`, as one `Fraction`."""
    _brier_parts("b78_brier_score", outcomes, pairs)
    return Prog((f"forecasts = {pairs.ordered()}",),
                "Fraction(sum((p - y) ** 2 for p, y in forecasts), len(forecasts))", consumed=_outcome_digits(outcomes))


def _brier_sympy(outcomes, pairs) -> Prog:
    """The same mean in sympy numbers: `sympy.Rational(Σ, N)`."""
    _brier_parts("b78_brier_score", outcomes, pairs)
    return Prog((f"forecasts = {pairs.ordered()}",),
                "sympy.Rational(sum((p - y) ** 2 for p, y in forecasts), len(forecasts))", consumed=_outcome_digits(outcomes))


def _brier_reference(outcomes, pairs) -> str:
    """By another route: the squared error of each forecast as (1 − p)² for y = 1 and p² for y = 0."""
    pv = _brier_parts("b78_brier_score", outcomes, pairs)
    return str(sum(((1 - p) ** 2 if y == 1 else p * p) for p, y in pv) / len(pv))


def _brier_parity(rng: random.Random) -> Case:
    k = rng.randint(1, 3)
    # 78.17 writes every forecast as a fraction strictly inside (0,1) (seeds 1-400), never 0 or 1 (N-55)
    data = ";".join(f"({_q(Fraction(rng.randint(1, 9), 10))},{rng.randint(0, 1)})" for _ in range(k))
    q = (f"A forecaster gives probability p and observes outcome y∈{{0,1}} on (p,y)=[{data}]. Find the Brier score "
         "B=Σ(p_j−y_j)²/N.")
    return Case(q, "b78_brier_score(d1, d2)")


@register
def b78_brier_score() -> Op:
    return Op(name="b78_brier_score", params=(("outcomes", STRUCT), ("pairs", STRUCT)), result_type=NUM,
              python_emitters=(Emitter("Fraction(Σ(p − y)², len)", _brier_fraction),
                               Emitter("sympy.Rational(Σ(p − y)², len)", _brier_sympy)),
              comparator="rational",
              why="the Brier score B = Σ(pⱼ − yⱼ)²/N of N probability forecasts of outcomes y ∈ {0,1}; asked by "
                  "`the Brier score B=Σ(p_j−y_j)²/N`",
              words=("the Brier score B=Σ(p_j−y_j)²/N",), parity=_brier_parity, reference=_brier_reference,
              module=MODULE)


# ---------------------------------------------------------------- 79.10: the ratio Q(kx)/Q(x) = kᵉ

def _ratio_build(shape: str) -> Op:
    name = f"b79_power_ratio_{shape}"

    def parts(e, *k):
        ev = _int(name, e)
        ((k_r, kv),) = _split(name, shape, k)
        if kv <= 0 or ev == 0:
            raise ArgumentTypeError(f"{name}: k = {kv} and e = {ev}: the scaling needs k > 0 and e ≠ 0")
        return ev, k_r, kv

    def _fraction(e, *k) -> Prog:
        """`Fraction(k) ** e`: a Fraction power stays exact for a negative e."""
        _, k_r, _ = parts(e, *k)
        base = f"Fraction({k_r[0].py})" if len(k_r) == 1 else _src(k_r, "Fraction")
        return Prog((), f"{base} ** {e.py}")

    def _sympy(e, *k) -> Prog:
        """`sympy.Rational(k) ** e`."""
        _, k_r, _ = parts(e, *k)
        base = f"sympy.Rational({k_r[0].py})" if len(k_r) == 1 else _src(k_r, "sympy.Rational")
        return Prog((), f"{base} ** {e.py}")

    def reference(e, *k) -> str:
        """By another route: Q(x) = xᵉ at x = 1 and at x = k, as numerator and denominator powers."""
        ev, _, kv = parts(e, *k)
        num, den = (kv.numerator ** ev, kv.denominator ** ev) if ev > 0 else (kv.denominator ** -ev, kv.numerator ** -ev)
        return str(Fraction(num, den))

    def parity(rng: random.Random) -> Case:
        ev = rng.choice((-6, -5, -4, -3, -2, -1, 2, 3, 4, 5, 6))  # the exponents 79.10 draws (seeds 1-400)
        kv = Fraction(rng.randint(2, 12)) if shape == "i" else Fraction(rng.randint(1, 11), rng.randint(2, 11))
        while shape == "f" and kv.denominator == 1:
            kv = Fraction(rng.randint(1, 11), rng.randint(2, 11))
        q = f"Q scales as Q∝x^{_q(Fraction(ev))}. Under x→{_q(kv)}·x, find the ratio Q(kx)/Q(x)."
        return Case(q, f"{name}(n1, {_refs(shape, 2)})")

    return Op(name=name, params=(("e", INT),) + _shape_params(("k",), shape), result_type=NUM,
              python_emitters=(Emitter("Fraction(k) ** e", _fraction), Emitter("sympy.Rational(k) ** e", _sympy)),
              comparator="rational",
              why="the scaling of a power law: Q ∝ xᵉ gives Q(kx)/Q(x) = kᵉ; asked by `Q scales as Q∝x^e` and `find the "
                  "ratio Q(kx)/Q(x)`",
              words=("Q scales as Q∝x^", "find the ratio Q(kx)/Q(x)"), parity=parity, reference=reference,
              module=MODULE)


_register_shapes("b79_power_ratio", ("i", "f"), _ratio_build)


# ---------------------------------------------------------------- 79.11: is the sum or the product dimensionless?

_DIMLESS, _NOT_DIMLESS = "dimensionless", "not_dimensionless"


def _dims(op: str, args) -> tuple:
    vals = [_int(op, a) for a in args]
    return tuple(vals[:4]), tuple(vals[4:])


def _dim_tuples(args) -> tuple:
    return "(" + ", ".join(a.py for a in args[:4]) + ")", "(" + ", ".join(a.py for a in args[4:]) + ")"


def _sum_equal(*args) -> Prog:
    """A sum is dimensionless when both terms are: each dimension tuple equal to the zero tuple."""
    _dims("b79_sum_dimensionless", args)
    q1, q2 = _dim_tuples(args)
    return Prog((), R.expr(f"'{_DIMLESS}' if {q1} == {q2} == (0, 0, 0, 0) else '{_NOT_DIMLESS}'"))


def _sum_all(*args) -> Prog:
    """The same test entry by entry: every exponent of both terms is 0."""
    _dims("b79_sum_dimensionless", args)
    q1, q2 = _dim_tuples(args)
    return Prog((), R.expr(f"'{_DIMLESS}' if all(a == 0 and b == 0 for a, b in zip({q1}, {q2})) else '{_NOT_DIMLESS}'"))


def _sum_reference(*args) -> str:
    q1, q2 = _dims("b79_sum_dimensionless", args)
    return _DIMLESS if not any(q1) and not any(q2) else _NOT_DIMLESS


def _product_zip(*args) -> Prog:
    """A product adds the exponents: dimensionless when every summed exponent is 0."""
    _dims("b79_product_dimensionless", args)
    q1, q2 = _dim_tuples(args)
    return Prog((), R.expr(f"'{_DIMLESS}' if all(a + b == 0 for a, b in zip({q1}, {q2})) else '{_NOT_DIMLESS}'"))


def _product_tuple(*args) -> Prog:
    """The product's dimension tuple built by `zip`, compared with the zero tuple."""
    _dims("b79_product_dimensionless", args)
    q1, q2 = _dim_tuples(args)
    return Prog((), R.expr(f"'{_DIMLESS}' if tuple(a + b for a, b in zip({q1}, {q2})) == (0, 0, 0, 0) "
                           f"else '{_NOT_DIMLESS}'"))


def _product_reference(*args) -> str:
    q1, q2 = _dims("b79_product_dimensionless", args)
    return _DIMLESS if [-x for x in q1] == list(q2) else _NOT_DIMLESS


def _dim_text(vals) -> str:
    return ", ".join(f"{n}={_q(Fraction(v))}" for n, v in zip(("M", "L", "T", "Θ"), vals))


def _dim_parity(kind: str):
    def parity(rng: random.Random) -> Case:
        q1 = [rng.choice((0, 0, 0, 1, -1, 2, -2)) for _ in range(4)]
        r = rng.random()
        if kind == "sum":
            q2 = [0] * 4 if r < 0.3 else (list(q1) if r < 0.6 else [rng.choice((0, 0, 1, -1)) for _ in range(4)])
            if r < 0.3:
                q1 = [0] * 4
        else:
            q2 = [-x for x in q1] if r < 0.5 else [rng.choice((0, 0, 1, -1, 2)) for _ in range(4)]
        op_word = "sum Q=q₁+q₂" if kind == "sum" else "product Q=q₁·q₂"
        q = (f"q₁ has {_dim_text(q1)}; q₂ has {_dim_text(q2)}. Decide whether the {op_word} is dimensionless. Answer "
             "dimensionless or not_dimensionless.")
        return Case(q, f"b79_{kind}_dimensionless({', '.join(f'n{k}' for k in range(1, 9))})")
    return parity


_DIM_PARAMS = tuple((f"{q}_{d}", INT) for q in ("q1", "q2") for d in ("M", "L", "T", "Theta"))


@register
def b79_sum_dimensionless() -> Op:
    return Op(name="b79_sum_dimensionless", params=_DIM_PARAMS, result_type=LABEL,
              python_emitters=(Emitter("q1 == q2 == zero tuple", _sum_equal),
                               Emitter("all exponents of both terms are 0", _sum_all)),
              comparator="label",
              why="whether a sum Q = q₁ + q₂ is dimensionless: a sum is dimensionless only when both terms are (every "
                  "exponent of M, L, T, Θ is 0 in each); asked by `decide whether the sum` `is dimensionless`",
              words=("decide whether the sum", "is dimensionless"), parity=_dim_parity("sum"),
              reference=_sum_reference, module=MODULE)


@register
def b79_product_dimensionless() -> Op:
    return Op(name="b79_product_dimensionless", params=_DIM_PARAMS, result_type=LABEL,
              python_emitters=(Emitter("all summed exponents are 0", _product_zip),
                               Emitter("tuple of summed exponents == zero tuple", _product_tuple)),
              comparator="label",
              why="whether a product Q = q₁·q₂ is dimensionless: a product adds the exponents of M, L, T, Θ, so it is "
                  "dimensionless when they cancel; asked by `decide whether the product` `is dimensionless`",
              words=("decide whether the product", "is dimensionless"), parity=_dim_parity("product"),
              reference=_product_reference, module=MODULE)


# ---------------------------------------------------------------- 79.12, 79.13: two balance laws

_TANK_SHAPES = ("iii", "ifi", "fii", "ffi")  # r_in, c, S


def _tank_build(shape: str) -> Op:
    name = f"b79_tank_rate_{shape}"

    def parts(*args):
        (r_r, rv), (c_r, cv), (s_r, sv) = _split(name, shape, args)
        if cv < 0 or sv < 0:
            raise ArgumentTypeError(f"{name}: c = {cv} and S = {sv} must be non-negative")
        return (r_r, rv), (c_r, cv), (s_r, sv)

    def make(ctor):
        def emit(*args) -> Prog:
            (r_r, _), (c_r, _), (s_r, _) = parts(*args)
            return Prog((), R.sub(_src(r_r, ctor), f"{_src(c_r, ctor)} * {_src(s_r, ctor)}"))
        return emit

    def reference(*args) -> str:
        """By another route: over the common denominator of r_in and c."""
        (_, rv), (_, cv), (_, sv) = parts(*args)
        den = rv.denominator * cv.denominator
        return str(Fraction(rv.numerator * cv.denominator - cv.numerator * rv.denominator * int(sv), den))

    def parity(rng: random.Random) -> Case:
        def q_of(s, lo, hi):
            if s == "i":
                return Fraction(rng.randint(lo, hi))
            return Fraction(rng.randint(1, 9), rng.choice((2, 3, 4, 5)))
        rv, cv = q_of(shape[0], 0, 9), q_of(shape[1], 1, 5)
        while shape[0] == "f" and rv.denominator == 1:
            rv = q_of("f", 0, 0)
        while shape[1] == "f" and cv.denominator == 1:
            cv = q_of("f", 0, 0)
        sv = rng.randint(1, 9)
        q = f"A tank obeys dS/dt=r_in−c·S with r_in={_q(rv)}, c={_q(cv)}, S={sv}. Find dS/dt."
        return Case(q, f"{name}({_refs(shape)})")

    return Op(name=name, params=_shape_params(("r_in", "c", "S"), shape), result_type=NUM,
              # all three integers: one honest program, `r_in - c * S` (no constructor has anything to build)
              python_emitters=(Emitter("r_in − c·S over Fraction", make("Fraction")),) + (
                  () if shape == "iii" else (Emitter("r_in − c·S over sympy.Rational", make("sympy.Rational")),)),
              comparator="rational",
              why="the rate of a well-mixed tank dS/dt = r_in − c·S (inflow minus first-order outflow) at the stated "
                  "S; asked by `A tank obeys dS/dt=r_in−c·S` and `Find dS/dt`",
              words=("A tank obeys dS/dt=r_in−c·S", "Find dS/dt"), parity=parity, reference=reference,
              module=MODULE)


_register_shapes("b79_tank_rate", _TANK_SHAPES, _tank_build)

_SPRING_SHAPES = ("ii", "if", "fi", "ff")  # k, mg


def _spring_build(shape: str) -> Op:
    name = f"b79_spring_extension_{shape}"

    def parts(*args):
        (k_r, kv), (m_r, mv) = _split(name, shape, args)
        if kv <= 0:
            raise ArgumentTypeError(f"{name}: k = {kv} must be positive")
        return (k_r, kv), (m_r, mv)

    def make(ctor):
        def emit(*args) -> Prog:
            (k_r, _), (m_r, _) = parts(*args)
            if shape == "ii":
                return Prog((), f"{ctor}({m_r[0].py}, {k_r[0].py})")
            return Prog((), R.expr(f"{_src(m_r, ctor)} / {_src(k_r, ctor)}"))
        return emit

    def reference(*args) -> str:
        """By another route: k·x = mg cross-multiplied, x = (mg_p · k_q) / (mg_q · k_p)."""
        (_, kv), (_, mv) = parts(*args)
        return str(Fraction(mv.numerator * kv.denominator, mv.denominator * kv.numerator))

    def parity(rng: random.Random) -> Case:
        def q_of(s, ints):
            if s == "i":
                return Fraction(rng.choice(ints))
            v = Fraction(rng.randint(1, 99), rng.choice((2, 3, 5)))
            return v if v.denominator != 1 else Fraction(2 * v.numerator + 1, 2)
        # the integers 79.13 draws: k = 1..9 (k = 1 is degenerate, `degenerate:`), mg = 5, 10, ..., 90
        kv, mv = q_of(shape[0], range(2, 10)), q_of(shape[1], range(5, 95, 5))
        q = f"At equilibrium, k·x=mg with k={_q(kv)} and mg={_q(mv)}. Find x."
        return Case(q, f"{name}({_refs(shape)})")

    return Op(name=name, params=_shape_params(("k", "mg"), shape), result_type=NUM,
              python_emitters=(Emitter("mg / k over Fraction", make("Fraction")),
                               Emitter("mg / k over sympy.Rational", make("sympy.Rational"))),
              comparator="rational",
              why="the static extension of a spring: the balance k·x = mg gives x = mg/k; asked by `At equilibrium, "
                  "k·x=mg` and `Find x`",
              words=("At equilibrium, k·x=mg", "Find x"), parity=parity, reference=reference, module=MODULE)


_register_shapes("b79_spring_extension", _SPRING_SHAPES, _spring_build)


# ---------------------------------------------------------------- 79.15: predict I from I·r² = C

def _inv_parts(op: str, data, r) -> tuple:
    pts = _pair_values(op, data)
    cs = {i * rr * rr for rr, i in pts}
    rv = _val(r)
    if len(cs) != 1 or rv <= 0 or any(rr <= 0 for rr, _ in pts):
        raise ArgumentTypeError(f"{op}: the data {data.atom.text!r} do not agree on one C = I·r² (got {len(cs)})")
    return cs.pop(), rv


def _inv_mean(data, r) -> Prog:
    """C as the mean of I·r² over the data points; then I = C / r²."""
    _inv_parts("b79_inverse_square_predict", data, r)
    return Prog((f"data = {data.ordered()}",),
                f"Fraction(sum(I * r ** 2 for r, I in data), len(data) * {r.py} ** 2)")


def _inv_set(data, r) -> Prog:
    """C as the one value of {I·r²} (unpacking fails unless the data agree); then I = C / r²."""
    _inv_parts("b79_inverse_square_predict", data, r)
    return Prog((f"(C,) = {{I * r ** 2 for r, I in {data.ordered()}}}",), f"Fraction(C, {r.py} ** 2)")


def _inv_reference(data, r) -> str:
    c, rv = _inv_parts("b79_inverse_square_predict", data, r)
    return str(c / (rv * rv))


def _inv_parity(rng: random.Random) -> Case:
    # the real lane's ranges (79.15, seeds 1-400, N-55): C, the data radii and the asked r; an I column may mix
    # integers and fractions (319/400 real draws do; `compile._unify` types such a column by element, W-API2)
    c = rng.choice((20, 40, 60, 80, 90, 100, 120, 144, 160, 200))
    rs = rng.sample((1, 2, 3, 4, 5, 8, 10), 3)
    pts = ",".join(f"({rr},{_q(Fraction(c, rr * rr))})" for rr in rs)
    at = rng.choice((2, 4, 5, 6, 8, 10, 12))
    q = f"A model has I·r²=C for data (r,I)=[{pts}]. Predict I at r={at}."
    k = len(TR.transcribe(q).numbers)
    return Case(q, f"b79_inverse_square_predict(d1, n{k})")


@register
def b79_inverse_square_predict() -> Op:
    return Op(name="b79_inverse_square_predict", params=(("data", STRUCT), ("r", INT)), result_type=NUM,
              python_emitters=(Emitter("C = mean of I·r²; C / r²", _inv_mean),
                               Emitter("(C,) = {I·r²}; C / r²", _inv_set)),
              comparator="rational",
              why="prediction from an inverse-square model: the data fix C = I·r² (they agree on it), and the model "
                  "predicts I = C/r² at the new r; asked by `A model has I·r²=C for data` and `Predict I at r=`",
              words=("A model has I·r²=C for data", "Predict I at r="), parity=_inv_parity, reference=_inv_reference,
              module=MODULE)
