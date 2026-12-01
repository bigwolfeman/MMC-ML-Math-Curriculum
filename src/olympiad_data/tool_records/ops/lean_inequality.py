"""Lean ops of the band-13 and band-14 expansion stages (W-I13, 2026-10-08): 13.9-13.13, 13.15 and 14.9-14.15
of `generators/algebra/olympiad_expansion.py` (family files `band-13-inequalities/inequality-expansion.md` and
`band-14-functional-equations/functional-equation-expansion.md`).

Band 13 (inequalities):

- 13.9 weighted AM-GM: `amgm_scaled_reciprocal_min` (`a x + k/x` over `x > 0`), `amgm_product_min` and
  `amgm_product_value_min` (`a x + b y` over `x, y > 0` with `x y = P`, the product stated as an equation or as a
  number). The statement is the extremum (`IsLeast` over the value set, STYLE §5.6), the witness is the
  equality point, and one square bounds every value (recipe `extremum_sos`).
- 13.10, 13.12, 13.13 evaluation at stated values: `eval_at_rational` (a quotient: ℚ, `norm_num`) and `eval_at_int`
  (a polynomial: ℤ, `decide +kernel`, STYLE §5.5). The question's letters are replaced by the values it states
  (STYLE §5.2: a numeral is never bound).
- 13.11 midpoint-convexity gap: `midpoint_gap` (the question names the gap) and `midpoint_gap_stated` (it writes
  the gap, which the op checks is the definition): `f` is a binder with its defining equation (§5.2: used three
  times).
- 13.15 slack of `xy ≤ (x+y)²/4`: `product_bound_slack` reads the stated point (`declare: pairs=tuple`); the bound
  is residue `numeral-fraction-power`, so the lane's op line selects the questions that write it.

Band 14 (functional equations): the function is a binder, the question's equations are its hypotheses in
question order, and the statement holds the value the question asks for. `u` instantiates the function with a
witness that meets the hypotheses: `(h g …).symm.trans (t g …)`.

- 14.9 `additive_shift_value`: `f(x+y) = f(x) + c·y`, `f(0) = b`, so `f(q) = b + c·q` (substitute x = 0).
- 14.10 `table_preimage_or_none` (verdict): the input of a stated table that reaches a value, or `no preimage`
  when no input does: `{t ∈ D | f t = c} = {p}` or `= ∅`. A value two inputs reach is refused
  (`verdict_undecided`).
- 14.11 `additive_survivor`, `additive_survivor_stated`: f is one of two stated candidates and additive; the
  constant candidate fails at (0, 0), so `f(q)` is the linear one's value.
- 14.12, 14.14 `unit_shift_value`, `unit_shift_iterate3`: `f(x+1) = f(x) + 1` and `f(0) = b` on ℤ give
  `f n = n + b` (induction both ways), then the value or the iterates.
- 14.13 `log_rule_value_or_undefined` (verdict): `f(xy) = f(x) + f(y)` for positive x, y and `f(b) = a` give
  `f(b^k) = k·a`; at a query outside (0, ∞) no value is determined (`undefined`): no `v` is `f(q)` for every
  such `f`.
- 14.15 `parity_map_iterate`: `f n = n / 2` for even n and `3 n + 1` for odd n, iterated on the stated start.

Every value op computes its value from the question and refuses a guess that differs (`value_disagrees`), so a
false statement never reaches the kernel; every verdict op decides its outcome from the question
(`lean_proof.check_decided`). Every op checks the shape of the spans it reads (`op_arg_type`) before it writes
a statement. Tests: `tests/tool_records/ops/test_lean_inequality_ops.py`. Every statement and proof form here
was kernel-checked on the 3070 before it was written as an op (`ignored/spec03/w-i13/lean_probe/`).
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from math import isqrt

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops.lean import (
    ATOM,
    BINDER,
    MUL,
    NEG,
    NO_BINDERS,
    LeanBuilt,
    LeanOpError,
    Lit,
    Term,
    _h,
    _lean_op,
    _one,
    _statement,
    _table_preimage_op,
    app,
    ascribe,
    binder_term,
    binop,
    extremum_set,
    ident,
    is_least,
    not_,
    recipe,
    set_sep,
    span_term,
    value_eq,
)
from olympiad_data.tool_records.ops.lean_proof import check_decided, prop_statement, refuse_holes, verdict_op
from olympiad_data.tool_records.ops.transcribe import Node

_U_EQ = "  intro v1 h\n  exact h.symm.trans t"
_U_EXTREMUM = "  intro v1 h\n  exact h.unique t"


# ---------------------------------------------------------------- reading spans

def _node(span) -> Node:
    """The parse tree of a math span (`transcribe.Unreadable` for residue)."""
    return span._node()


def _is_int(node: Node) -> bool:
    return node.kind == "int" or (node.kind == "neg" and node.args[0].kind == "int")


def _int(node: Node, what: str) -> int:
    """The integer an `int` node or a negated `int` node writes."""
    if node.kind == "int":
        return int(node.text)
    if node.kind == "neg" and node.args[0].kind == "int":
        return -int(node.args[0].text)
    raise LeanOpError("op_arg_type", f"{what} is not an integer")


def _eq_sides(span, what: str) -> tuple:
    node = _node(span)
    if node.kind != "rel" or node.text != "=":
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not {what}")
    return node.args


def _call_arg(node: Node, fn: str | None, what: str) -> Node:
    """The argument of a one-argument call `f(…)`; `fn` fixes the function letter when given."""
    if node.kind != "call" or len(node.args) != 1 or (fn is not None and node.text != fn):
        raise LeanOpError("op_arg_type", f"{what} is not a value of {fn or 'a function'}")
    return node.args[0]


def _sym(node: Node, what: str) -> str:
    if node.kind != "sym":
        raise LeanOpError("op_arg_type", f"{what} is not a letter")
    return node.text


def _same(a: Node, b: Node) -> bool:
    """Two parse trees are the same tree."""
    return a.kind == b.kind and a.text == b.text and len(a.args) == len(b.args) and all(
        _same(x, y) for x, y in zip(a.args, b.args))


def _syms(node: Node) -> list:
    """The letters of a tree in first-use order."""
    out = [node.text] if node.kind == "sym" else []
    for x in node.args:
        out += [s for s in _syms(x) if s not in out]
    return out


def _has(node: Node, kind: str) -> bool:
    return node.kind == kind or any(_has(x, kind) for x in node.args)


def _order(span) -> int:
    """The position of a math span in the question (`m3` is 3)."""
    return int(span.ref[1:])


# ---------------------------------------------------------------- terms and values

def _lit(n: int) -> Term:
    return Term(str(n), NEG) if n < 0 else Term(str(n), ATOM)


def _frac_term(v: Fraction) -> Term:
    """The Lean literal of an exact rational (`7`, `-7`, `7 / 2`)."""
    text = LS.lean_rational(v)
    return Term(text, MUL if "/" in text else (NEG if text.startswith("-") else ATOM))


def _lean(node: Node, env: dict, state: dict) -> Term:
    """A parse tree as a Lean term, each letter of `env` replaced by its number node. `state["ascribe"]` (a
    carrier) puts the type ascription on the leftmost literal and is then spent (STYLE §5.2). A sum or difference
    whose right operand is a negative literal takes the other sign (`a - 3`, never `a + -3`; DESIGN-GUIDE N-118)."""
    k = node.kind
    if k == "sym" and node.text in env:
        return _lean(env[node.text], {}, state)
    if _is_int(node):
        n = _int(node, "a literal")
        carrier = state.pop("ascribe", None)
        return ascribe(Term(str(n)), carrier) if carrier else _lit(n)
    if k == "sym":
        return ident(node.text)
    if k == "neg":
        inner = _lean(node.args[0], env, state)
        return Term(f"-{inner.text if inner.prec > NEG else '(' + inner.text + ')'}", NEG)
    if k in ("add", "sub"):
        left = _lean(node.args[0], env, state)
        right = node.args[1]
        right = env.get(right.text, right) if right.kind == "sym" else right
        if _is_int(right) and _int(right, "a literal") < 0:
            return binop(left, "-" if k == "add" else "+", _lit(-_int(right, "a literal")))
        return binop(left, "+" if k == "add" else "-", _lean(node.args[1], env, state))
    if k in ("mul", "div", "pow"):
        left = _lean(node.args[0], env, state)
        return binop(left, {"mul": "*", "div": "/", "pow": "^"}[k], _lean(node.args[1], env, state))
    if k == "call":
        return app(node.text, *(_lean(x, env, state) for x in node.args))
    raise LeanOpError("op_arg_type", f"no Lean rule for a `{k}` node in this op")


def _value(node: Node, env: dict, funcs: dict | None = None) -> Fraction:
    """The exact value of a parse tree; `env` maps letters to number nodes, `funcs` maps a function letter to
    (variable, body node)."""
    funcs = funcs or {}
    k = node.kind
    if k == "int":
        return Fraction(int(node.text))
    if k == "sym":
        if node.text not in env:
            raise LeanOpError("op_arg_type", f"the letter {node.text} has no stated value")
        return _value(env[node.text], {}, funcs)
    if k == "neg":
        return -_value(node.args[0], env, funcs)
    if k == "call":
        if node.text not in funcs or len(node.args) != 1:
            raise LeanOpError("op_arg_type", f"the function {node.text} has no stated definition")
        var, body = funcs[node.text]
        return _value(body, {var: _frac_node(_value(node.args[0], env, funcs))}, funcs)
    if k not in ("add", "sub", "mul", "div", "pow"):
        raise LeanOpError("op_arg_type", f"no value rule for a `{k}` node")
    a, b = (_value(x, env, funcs) for x in node.args)
    if k == "add":
        return a + b
    if k == "sub":
        return a - b
    if k == "mul":
        return a * b
    if k == "div":
        if b == 0:
            raise LeanOpError("op_arg_type", "a division by zero")
        return a / b
    if b.denominator != 1 or b < 0:
        raise LeanOpError("op_arg_type", f"the exponent {b} is not a natural number")
    return a ** int(b)


def _frac_node(v: Fraction) -> Node:
    """A parse tree that writes the exact value `v`."""
    def num(n: int) -> Node:
        leaf = Node("int", (), str(abs(n)))
        return Node("neg", (leaf,)) if n < 0 else leaf
    return num(v.numerator) if v.denominator == 1 else Node("div", (num(v.numerator), num(v.denominator)))


def _guess(value) -> Fraction:
    """The value an op got: a comparator value (sympy) or the `Lit` of a lane-typed hole."""
    v = _one(value)[0]
    text = v.text if isinstance(v, Lit) else str(v)
    try:
        return Fraction(text.replace(" ", ""))
    except ValueError:
        raise LeanOpError("op_arg_type", f"the guess {text!r} is not an exact rational") from None


def _check_value(op: str, want: Fraction, value) -> None:
    got = _guess(value)
    if got != want:
        raise LeanOpError("value_disagrees", f"{op}: the question's numbers give {want}; the guess is {got}")


def _fun(var: str, typ: str, body: Term) -> Term:
    return Term(f"fun {var} : {typ} => {body.text}", BINDER)


def _affine(c: int, b: int, var: str) -> Term:
    """`c * x + b` as a Lean user writes it (`x`, `x - 7`, `3 * x + 2`)."""
    head = ident(var) if c == 1 else binop(_lit(c), "*", ident(var))
    return head if b == 0 else binop(head, "+" if b > 0 else "-", _lit(abs(b)))


def _u_instance(witness: Term, *proofs: str) -> str:
    """`u` for a statement over a function binder: the witness meets every hypothesis, so `h` and `t` give
    the same left side two values."""
    args = " ".join([witness.arg(), *proofs])
    return f"  intro v1 h\n  exact (h {args}).symm.trans (t {args})"


# ---------------------------------------------------------------- 13.9: weighted AM-GM

def _rational_sqrt(v: Fraction, what: str) -> Fraction:
    if v < 0:
        raise LeanOpError("op_arg_type", f"{what} {v} is negative")
    n, d = isqrt(v.numerator), isqrt(v.denominator)
    if n * n != v.numerator or d * d != v.denominator:
        raise LeanOpError("op_arg_type", f"{what} {v} is not the square of a rational: the equality point is "
                                         f"irrational")
    return Fraction(n, d)


def _coeff(c) -> Fraction:
    return Fraction(int(c.p), int(c.q))


@_lean_op("amgm_scaled_reciprocal_min", ("m",), "int", "ℝ",
          "weighted AM-GM: `a x + k/x ≥ 2√(ak)` for x > 0, equality at `x = √(k/a)`; the witness attains it and "
          "`(x − √(k/a))² ≥ 0` bounds every value after `field_simp` (question words: weighted AM-GM, minimize, "
          "minimum, sharp lower bound, a x + k/x, x > 0 or positive x); ref: the objective")
def _amgm_scaled_reciprocal_min(args, value):
    import sympy as sp

    (obj,) = args
    if obj.kind != "Expr" or len(obj.symbols) != 1:
        raise LeanOpError("op_arg_type", f"{obj.ref} {obj.text!r} is not a x + k/x in one letter")
    x = sp.Symbol(obj.symbols[0])
    e = obj.value
    poly = sp.Poly(sp.expand(e * x), x)
    a, mid, k = poly.coeff_monomial(x ** 2), poly.coeff_monomial(x), poly.coeff_monomial(1)
    if poly.degree() != 2 or mid != 0 or not (a > 0 and k > 0) or sp.simplify(e - (a * x + k / x)) != 0:
        raise LeanOpError("op_arg_type", f"{obj.ref} {obj.text!r} is not a x + k/x with a, k > 0")
    a, k = _coeff(a), _coeff(k)
    w = _rational_sqrt(k / a, "the equality point k/a")
    _check_value("amgm_scaled_reciprocal_min", 2 * a * w, value)
    xs = obj.symbols[0]
    st = is_least(extremum_set(span_term(obj), [xs], "ℝ", (binop(Term("0"), "<", ident(xs)),)), value, "ℝ")
    proof = recipe("extremum_sos", witness=[_frac_term(w)], variables=[xs], constraints=1,
                   hints=[binop(ident(xs), "-", _frac_term(w))], clear_denominators=True)
    return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_EXTREMUM)


def _linear_objective(obj) -> tuple:
    """(x, y, a, b) of the objective `a x + b y`, a, b > 0, in the question's letter order."""
    import sympy as sp

    if obj.kind != "Expr" or len(obj.symbols) != 2:
        raise LeanOpError("op_arg_type", f"{obj.ref} {obj.text!r} is not a x + b y")
    x, y = (sp.Symbol(s) for s in obj.symbols)
    e = sp.expand(obj.value)
    a, b = e.coeff(x), e.coeff(y)
    if not (a.is_Rational and b.is_Rational and a > 0 and b > 0) or sp.expand(e - a * x - b * y) != 0:
        raise LeanOpError("op_arg_type", f"{obj.ref} {obj.text!r} is not a x + b y with a, b > 0")
    return obj.symbols[0], obj.symbols[1], _coeff(a), _coeff(b)


def _product_min(op: str, obj, product: Term, p: Fraction, value) -> LeanBuilt:
    xs, ys, a, b = _linear_objective(obj)
    if p <= 0:
        raise LeanOpError("op_arg_type", f"{op}: the product {p} is not positive")
    x0 = _rational_sqrt(b * p / a, "the equality point b·P/a")
    y0 = a * x0 / b
    _check_value(op, a * x0 + b * y0, value)
    zero = Term("0")
    cons = (binop(zero, "<", ident(xs)), binop(zero, "<", ident(ys)),
            binop(binop(ident(xs), "*", ident(ys)), "=", product))
    st = is_least(extremum_set(span_term(obj), [xs, ys], "ℝ", cons), value, "ℝ")
    ax = ident(xs) if a == 1 else binop(_frac_term(a), "*", ident(xs))
    by_ = ident(ys) if b == 1 else binop(_frac_term(b), "*", ident(ys))
    proof = recipe("extremum_sos", witness=[_frac_term(x0), _frac_term(y0)], variables=[xs, ys], constraints=3,
                   hints=[binop(ax, "-", by_)], clear_denominators=False)
    return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_EXTREMUM)


_PRODUCT_WHY = ("AM-GM under a fixed product: `a x + b y ≥ 2√(ab·P)` for x, y > 0 with `x y = P`, equality at "
                "`a x = b y`; the witness attains it and `(a x − b y)² ≥ 0` bounds every value (question words: "
                "minimize, minimum, sharp lower bound, a x + y, x, y > 0 or positive x, y, xy = P or product P)")


@_lean_op("amgm_product_min", ("m", "m"), "int", "ℝ", _PRODUCT_WHY + "; refs: the objective, the equation x y = P")
def _amgm_product_min(args, value):
    obj, cons = args
    lhs, rhs = _eq_sides(cons, "x y = P")
    if lhs.kind != "mul" or [x.kind for x in lhs.args] != ["sym", "sym"] or not _is_int(rhs):
        raise LeanOpError("op_arg_type", f"{cons.ref} {cons.text!r} is not x y = P")
    if [x.text for x in lhs.args] != list(obj.symbols):
        raise LeanOpError("op_arg_type", f"{cons.ref} {cons.text!r} does not constrain the objective's letters in "
                                         f"their order")
    p = _int(rhs, "P")
    return _product_min("amgm_product_min", obj, _lit(p), Fraction(p), value)


@_lean_op("amgm_product_value_min", ("m", "n"), "int", "ℝ",
          _PRODUCT_WHY + "; refs: the objective, the product P the question states in words")
def _amgm_product_value_min(args, value):
    obj, p = args
    if p.negative or "." in p.merged:
        raise LeanOpError("op_arg_type", f"{p.ref} {p.text!r} is not a positive integer product")
    return _product_min("amgm_product_value_min", obj, Term(p.merged, ATOM), Fraction(int(p.merged)), value)


# ---------------------------------------------------------------- 13.10, 13.12, 13.13: evaluation at stated values

def _assignments(spans, letters: list) -> dict:
    """letter -> number node from `a=4` equations, `(x,y,z)=(1,2,0)` equations, or one bare `(7,3,4)` (which
    names no letters: it is read in the expression's letter order, only when that order is alphabetical, so
    the reading is the one the question's `(x,y,z)` convention gives)."""
    env: dict = {}

    def put(letter: str, num: Node) -> None:
        if letter in env:
            raise LeanOpError("op_arg_type", f"the letter {letter} has two stated values")
        env[letter] = num

    for span in spans:
        node = _node(span)
        if node.kind == "rel" and node.text == "=":
            lhs, rhs = node.args
            if lhs.kind == "sym" and _is_int(rhs):
                put(lhs.text, rhs)
                continue
            if lhs.kind == "tuple" and rhs.kind == "tuple" and len(lhs.args) == len(rhs.args) and all(
                    a.kind == "sym" for a in lhs.args) and all(_is_int(b) for b in rhs.args):
                for a, b in zip(lhs.args, rhs.args):
                    put(a.text, b)
                continue
        if node.kind == "tuple" and all(_is_int(b) for b in node.args):
            if letters != sorted(letters) or len(letters) != len(node.args):
                raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} names no letters, and the expression's "
                                                 f"letters {letters} are not in alphabetical order")
            for a, b in zip(letters, node.args):
                put(a, b)
            continue
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not a stated value (a=4, (a,b)=(1,2) or (1,2))")
    return env


def _expression(span) -> Node:
    """The expression of an `Expr` span, or the right side of a named one (`S = …`, `q = …`)."""
    node = _node(span)
    if node.kind == "rel" and node.text == "=" and node.args[0].kind == "sym":
        return node.args[1]
    if span.kind != "Expr":
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not an expression")
    return node


def _eval_at(op: str, args, value, carrier: str, proof: tuple) -> LeanBuilt:
    expr = _expression(args[0])
    letters = _syms(expr)
    env = _assignments(args[1:], letters)
    if set(env) != set(letters):
        raise LeanOpError("op_arg_type", f"{op}: the stated values name {sorted(env)}, the expression uses {letters}")
    if (carrier == "ℤ") == _has(expr, "div"):
        raise LeanOpError("op_arg_type", f"{op}: a {'quotient' if carrier == 'ℤ' else 'polynomial'} is evaluated by "
                                         f"{'eval_at_rational' if carrier == 'ℤ' else 'eval_at_int'}")
    _check_value(op, _value(expr, env), value)
    return LeanBuilt(value_eq(_lean(expr, env, {"ascribe": carrier}), value, carrier), proof, uniqueness_proof=_U_EQ)


@_lean_op("eval_at_int", ("m", "m+"), "int", "ℤ",
          "an integer polynomial at the values the question states is a closed decidable fact over ℤ "
          "(`decide +kernel`, STYLE §5.5): the letters are replaced by their numbers (question words: compute, "
          "evaluate, find S or q at (x, y, z) = (…)); refs: the expression, then each stated value")
def _eval_at_int(args, value):
    return _eval_at("eval_at_int", args, value, "ℤ", ("decide +kernel",))


@_lean_op("eval_at_rational", ("m", "m+"), "rational", "ℚ",
          "a rational expression at the values the question states: the letters are replaced by their numbers and "
          "`norm_num` evaluates it over ℚ (question words: compute, evaluate, the Cauchy gap or slack at a = …, "
          "b = …); refs: the expression, then each stated value")
def _eval_at_rational(args, value):
    return _eval_at("eval_at_rational", args, value, "ℚ", ("norm_num",))


# ---------------------------------------------------------------- 13.11: midpoint-convexity gap

def _definition(span) -> tuple:
    """(function letter, variable, body node) of `f(x) = body`."""
    lhs, rhs = _eq_sides(span, "f(x) = …")
    var = _sym(_call_arg(lhs, None, f"the left side of {span.ref}"), f"the argument of {span.ref}")
    if set(_syms(rhs)) - {var}:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r}: the body uses letters other than {var}")
    return lhs.text, var, rhs


def _point(span) -> tuple:
    """(letter, number node) of `p=-7`."""
    lhs, rhs = _eq_sides(span, "p = a number")
    if lhs.kind != "sym" or not _is_int(rhs):
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not p = a number")
    return lhs.text, rhs


def _midpoint_gap(op: str, args, value) -> LeanBuilt:
    fl, var, body = _definition(args[0])
    (p, pv), (q, qv) = _point(args[1]), _point(args[2])
    if p == q:
        raise LeanOpError("op_arg_type", f"{op}: both points are named {p}")
    two = Node("int", (), "2")
    call = lambda a: Node("call", (a,), fl)  # noqa: E731
    sp_, sq_ = Node("sym", (), p), Node("sym", (), q)
    gap = Node("sub", (Node("div", (Node("add", (call(sp_), call(sq_))), two)),
                       call(Node("div", (Node("add", (sp_, sq_)), two)))))
    if len(args) == 4 and not _same(_expression(args[3]), gap):
        raise LeanOpError("op_arg_type", f"{args[3].ref} {args[3].text!r} is not ({fl}({p})+{fl}({q}))/2 − "
                                         f"{fl}(({p}+{q})/2)")
    env = {p: pv, q: qv}
    _check_value(op, _value(gap, env, {fl: (var, body)}), value)
    lam = _fun(var, "ℚ", _lean(body, {}, {}))
    binders = NO_BINDERS.data(fl, "ℚ → ℚ").hyp(binop(ident(fl), "=", lam))
    st = value_eq(_lean(gap, env, {}), value, "ℚ", binders)
    return LeanBuilt(st, ("subst h1", "norm_num"), uniqueness_proof="  intro v1 h\n  exact (h _ rfl).symm.trans (t _ rfl)")


_GAP_WHY = ("the midpoint-convexity (Jensen) gap of f at p, q is `(f p + f q)/2 − f((p + q)/2)`; f is bound by its "
            "defining equation, `subst` unfolds it and `norm_num` evaluates the gap over ℚ (question words: Jensen "
            "gap, midpoint-convexity gap, f(x) = …, p = …, q = …)")


@_lean_op("midpoint_gap", ("m", "m", "m"), "rational", "ℚ", _GAP_WHY + "; refs: the definition of f, p, q (the question "
          "names the gap in words)")
def _midpoint_gap_named(args, value):
    return _midpoint_gap("midpoint_gap", args, value)


@_lean_op("midpoint_gap_stated", ("m", "m", "m", "m"), "rational", "ℚ", _GAP_WHY + "; refs: the definition of f, p, q, "
          "the gap the question writes (checked to be the definition)")
def _midpoint_gap_stated(args, value):
    return _midpoint_gap("midpoint_gap_stated", args, value)


# ---------------------------------------------------------------- 13.15: slack of xy ≤ (x+y)²/4

@_lean_op("product_bound_slack", ("m",), "rational", "ℚ",
          "the slack of the AM-GM bound `xy ≤ (x + y)²/4` at a point is `(x + y)²/4 − x y`, evaluated by "
          "`norm_num` over ℚ (question words: slack, audit the bound xy ≤ (x+y)^2/4, how far from equality, at "
          "(x, y) = (…)); ref: the point (x, y) = (…), read under `declare: pairs=tuple`. The bound is residue "
          "(`numeral-fraction-power`), so the lane's op line selects the questions that write it")
def _product_bound_slack(args, value):
    (pt,) = args
    lhs, rhs = _eq_sides(pt, "(x, y) = (a, b)")
    if lhs.kind != "tuple" or rhs.kind != "tuple" or len(lhs.args) != 2 or len(rhs.args) != 2 or not all(
            _is_int(n) for n in rhs.args) or [s.kind for s in lhs.args] != ["sym", "sym"]:
        raise LeanOpError("op_arg_type", f"{pt.ref} {pt.text!r} is not (x, y) = (a, b)")
    xn, yn = rhs.args
    xv, yv = _int(xn, "x"), _int(yn, "y")
    _check_value("product_bound_slack", Fraction((xv + yv) ** 2, 4) - xv * yv, value)
    two, four = Node("int", (), "2"), Node("int", (), "4")
    slack = Node("sub", (Node("div", (Node("pow", (Node("add", (xn, yn)), two)), four)), Node("mul", (xn, yn))))
    return LeanBuilt(value_eq(_lean(slack, {}, {"ascribe": "ℚ"}), value, "ℚ"), ("norm_num",), uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- band 14: shared readers

def _base(span, fl: str) -> tuple:
    """(point, value) of `f(a) = b`, both integers."""
    lhs, rhs = _eq_sides(span, f"{fl}(a) = b")
    return (_int(_call_arg(lhs, fl, f"the left side of {span.ref}"), f"the point of {span.ref}"),
            _int(rhs, f"the value of {span.ref}"))


def _iterates(node: Node, fl: str) -> tuple:
    """(depth, start) of `f(f(…f(q)…))`."""
    depth = 0
    while node.kind == "call":
        node = _call_arg(node, fl, "the query")
        depth += 1
    if depth == 0:
        raise LeanOpError("op_arg_type", "the query is not a value of f")
    return depth, _int(node, "the innermost argument")


# ---------------------------------------------------------------- 14.9: f(x+y) = f(x) + c·y

@_lean_op("additive_shift_value", ("m", "m", "m"), "int", "ℝ",
          "`f(x + y) = f(x) + c y` with x = 0 gives `f(q) = f(0) + c q`: one instance of the law, the base value, "
          "`linarith` (question words: f(x+y) = f(x) + cy for all reals, substitution law, f(0) = b, find or "
          "evaluate f(q)); refs: the law, the base f(0) = b, the query f(q)")
def _additive_shift_value(args, value):
    law, base, query = args
    lhs, rhs = _eq_sides(law, "f(x+y) = f(x) + c·y")
    inner = _call_arg(lhs, None, f"the left side of {law.ref}")
    fl = lhs.text
    if inner.kind != "add" or [x.kind for x in inner.args] != ["sym", "sym"] or rhs.kind != "add":
        raise LeanOpError("op_arg_type", f"{law.ref} {law.text!r} is not f(x+y) = f(x) + c·y")
    xs, ys = inner.args[0].text, inner.args[1].text
    fx, cy = rhs.args
    if _sym(_call_arg(fx, fl, law.ref), law.ref) != xs or cy.kind != "mul" or not _is_int(cy.args[0]) or (
            cy.args[1].kind != "sym" or cy.args[1].text != ys):
        raise LeanOpError("op_arg_type", f"{law.ref} {law.text!r} is not f(x+y) = f(x) + c·y")
    if not _order(law) < _order(base) < _order(query):
        raise LeanOpError("op_arg_type", "the law, the base and the query are not in that order")
    c = _int(cy.args[0], "c")
    p0, b = _base(base, fl)
    if p0 != 0:
        raise LeanOpError("op_arg_type", f"{base.ref} {base.text!r} is not f(0) = b")
    q = _int(_call_arg(_node(query), fl, query.ref), f"the point of {query.ref}")
    _check_value("additive_shift_value", Fraction(b + c * q), value)
    binders = (NO_BINDERS.data(fl, "ℝ → ℝ").hyp(binder_term("∀", [xs, ys], "ℝ", span_term(law)))
               .hyp(span_term(base)))
    st = value_eq(span_term(query), value, "ℝ", binders)
    proof = (f"have h3 := h1 0 {_lit(q).arg()}", "rw [zero_add, h2] at h3", "linarith")
    u = _u_instance(_fun("x", "ℝ", _affine(c, b, "x")), f"(fun {xs} {ys} => by ring)", "(by norm_num)")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 14.10: the preimage in a stated table, or none

_NO_PREIMAGE = "no preimage"


@verdict_op("table_preimage_or_none", ("m", "n+"), (LS.VALUE_OUTCOME, _NO_PREIMAGE),
            "the inputs of a stated table that reach a value form a set: one input when the table hits the value "
            "(`{t ∈ D | f t = c} = {p}`), none when it misses it (`= ∅`), by one case per input (question words: "
            "find or solve f(t) = c, or state none exists, the finite map f(0) = …, f(1) = …, f(2) = …); refs: the "
            "equation f(t) = c, then the stated domain and codomain when the question writes them (3 + 3 numbers), "
            "then the table as input, value pairs", hole_type="ℕ")
def _table_preimage_or_none(args, outcome, value):
    op = "table_preimage_or_none"
    eq, *nums = args
    lhs, rhs = _eq_sides(eq, "f(t) = c")
    if lhs.kind != "call" or lhs.text != "f":
        raise LeanOpError("op_arg_type", f"{eq.ref} {eq.text!r}: the table function is named f")
    var = _sym(_call_arg(lhs, "f", f"the left side of {eq.ref}"), f"the unknown of {eq.ref}")
    target = _int(rhs, f"the value of {eq.ref}")
    if any(n.negative or "." in n.merged for n in nums) or target < 0:
        raise LeanOpError("op_arg_type", f"{op}: a table number is not a natural number")
    vals = [int(n.merged) for n in nums]
    stated = None
    if len(vals) == 12:
        stated, vals = (vals[0:3], vals[3:6]), vals[6:]
    if len(vals) != 6:
        raise LeanOpError("op_arg_type", f"{op}: a table of three pairs, after an optional domain and codomain")
    table = list(zip(vals[0::2], vals[1::2]))
    inputs = [i for i, _ in table]
    if inputs != [0, 1, 2]:
        raise LeanOpError("op_arg_type", f"the table's inputs {inputs} are not 0, 1, 2")
    if stated is not None and (stated[0] != inputs or not {v for _, v in table} <= set(stated[1])
                               or target not in stated[1]):
        raise LeanOpError("op_arg_type", f"the stated domain {stated[0]} and codomain {stated[1]} do not hold the "
                                         f"table {table} and the value {target}")
    hits = [i for i, v in table if v == target]
    decided = LS.VALUE_OUTCOME if len(hits) == 1 else (_NO_PREIMAGE if not hits else None)
    check_decided(op, outcome, decided, (LS.VALUE_OUTCOME, _NO_PREIMAGE),
                  f"the table {table} reaches {target} at {hits}")
    terms = [(Term(str(i), ATOM), Term(str(v), ATOM)) for i, v in table]
    dom = Term("{" + ", ".join(str(i) for i in inputs) + "}", ATOM)
    binders = NO_BINDERS.data("f", "ℕ → ℕ")
    for a, b in terms:
        binders = binders.hyp(binop(app("f", a), "=", b))
    sep = set_sep(var, ascribe(dom, "Set ℕ"), binop(app("f", ident(var)), "=", Term(str(target), ATOM)))
    empty = prop_statement(binop(sep, "=", Term("∅", ATOM)).text, binders)
    g = "(fun n : ℕ => [" + ", ".join(str(v) for _, v in table) + "].getD n 0)"
    rfls = " ".join(["rfl"] * len(table))
    k = binders.next_h
    if outcome == _NO_PREIMAGE:
        refuse_holes(op, value)
        open_value = _statement("value", "singleton", binders, (sep.text, " = {", _h(1), "}"), [Lit("v1")], "ℕ")
        proof = ("ext n", "constructor", f"· rintro ⟨{' | '.join(['rfl'] * len(table))}, h{k}⟩ <;> simp_all",
                 f"· intro h{k}", f"  exact h{k}.elim")
        refute = ("rintro ⟨v1, h⟩", f"have h{k} := (h {g} {rfls}).symm.trans (t {g} {rfls})", f"simp at h{k}")
        return LeanBuilt(empty, proof, others=((LS.VALUE_OUTCOME, open_value),), refutes=((LS.VALUE_OUTCOME, refute),))
    _check_value(op, Fraction(hits[0]), value)
    built = _table_preimage_op(var, dom, terms, Term(str(target), ATOM), _one(value)[0])
    refute = ("intro h", f"have h{k} := (t {g} {rfls}).symm.trans (h {g} {rfls})", f"simp at h{k}")
    return replace(built, others=((_NO_PREIMAGE, empty),), refutes=((_NO_PREIMAGE, refute),))


# ---------------------------------------------------------------- 14.11: the additive survivor of two candidates

def _candidates(lin, const) -> tuple:
    """(f, x, s, c) of the candidates `f(x) = s x` and `f(x) = c`, s ≠ 0, c ≠ 0."""
    l1, r1 = _eq_sides(lin, "f(x) = s·x")
    l2, r2 = _eq_sides(const, "f(x) = c")
    fl = l1.text
    x = _sym(_call_arg(l1, None, lin.ref), lin.ref)
    if _sym(_call_arg(l2, fl, const.ref), const.ref) != x:
        raise LeanOpError("op_arg_type", f"{lin.ref}, {const.ref} do not define one function of one letter")
    if r1.kind != "mul" or not _is_int(r1.args[0]) or r1.args[1].kind != "sym" or r1.args[1].text != x:
        raise LeanOpError("op_arg_type", f"{lin.ref} {lin.text!r} is not f(x) = s·x")
    s, c = _int(r1.args[0], "s"), _int(r2, f"the constant of {const.ref}")
    if s == 0 or c == 0:
        raise LeanOpError("op_arg_type", "a candidate is the zero function: both are additive")
    return fl, x, s, c


def _survivor(op: str, lin, const, query, value) -> LeanBuilt:
    fl, x, s, c = _candidates(lin, const)
    q = _int(_node(query), f"{query.ref} {query.text!r}")
    _check_value(op, Fraction(s * q), value)
    linear = binop(_lit(s), "*", ident(x))
    cand = binop(binder_term("∀", [x], "ℝ", binop(app(fl, ident(x)), "=", linear)), "∨",
                 binder_term("∀", [x], "ℝ", binop(app(fl, ident(x)), "=", _lit(c))))
    y = "y" if x != "y" else "z"
    add = binder_term("∀", [x, y], "ℝ", binop(app(fl, binop(ident(x), "+", ident(y))), "=",
                                               binop(app(fl, ident(x)), "+", app(fl, ident(y)))))
    binders = NO_BINDERS.data(fl, "ℝ → ℝ").hyp(cand).hyp(add)
    st = value_eq(app(fl, _lit(q)), value, "ℝ", binders)
    proof = ("rcases h1 with h3 | h3", "· rw [h3]", "  norm_num", "· have h4 := h2 0 0", "  rw [add_zero, h3] at h4",
             "  norm_num at h4")
    u = _u_instance(_fun(x, "ℝ", linear), f"(Or.inl fun {x} => rfl)", f"(fun {x} {y} => by ring)")
    return LeanBuilt(st, proof, uniqueness_proof=u)


_SURVIVOR_WHY = ("Cauchy's equation `f(x + y) = f(x) + f(y)` keeps the linear candidate and refutes a nonzero "
                 "constant at x = y = 0 (`c = 2c`); the value is the linear one's (question words: only one of "
                 "f(x) = s x, f(x) = c is additive, which satisfies f(x+y) = f(x) + f(y), the survivor, evaluate "
                 "at q)")


@_lean_op("additive_survivor", ("m", "m", "m"), "int", "ℝ", _SURVIVOR_WHY + "; refs: the linear candidate, the "
          "constant candidate, the query (the question says `additive` in words)")
def _additive_survivor(args, value):
    return _survivor("additive_survivor", *args, value)


@_lean_op("additive_survivor_stated", ("m", "m", "m", "m"), "int", "ℝ", _SURVIVOR_WHY + "; refs: the two "
          "candidates, the law the question writes (checked to be f(x+y) = f(x) + f(y)), the query")
def _additive_survivor_stated(args, value):
    lin, const, law, query = args
    lhs, rhs = _eq_sides(law, "f(x+y) = f(x) + f(y)")
    inner = _call_arg(lhs, None, law.ref)
    if (inner.kind != "add" or [x.kind for x in inner.args] != ["sym", "sym"] or rhs.kind != "add"
            or [_sym(_call_arg(a, lhs.text, law.ref), law.ref) for a in rhs.args] != [x.text for x in inner.args]):
        raise LeanOpError("op_arg_type", f"{law.ref} {law.text!r} is not f(x+y) = f(x) + f(y)")
    return _survivor("additive_survivor_stated", lin, const, query, value)


# ---------------------------------------------------------------- 14.12, 14.14: f(x+1) = f(x) + 1 on ℤ

def _unit_shift(op: str, law, base, depth: int, start: int, query_term: Term, value) -> LeanBuilt:
    lhs, rhs = _eq_sides(law, "f(x+1) = f(x) + 1")
    fl = lhs.text
    inner = _call_arg(lhs, None, law.ref)
    one = lambda n: n.kind == "int" and n.text == "1"  # noqa: E731
    if (inner.kind != "add" or inner.args[0].kind != "sym" or not one(inner.args[1]) or rhs.kind != "add"
            or not one(rhs.args[1]) or _sym(_call_arg(rhs.args[0], fl, law.ref), law.ref) != inner.args[0].text):
        raise LeanOpError("op_arg_type", f"{law.ref} {law.text!r} is not f(x+1) = f(x) + 1")
    x = inner.args[0].text
    p0, b = _base(base, fl)
    if p0 != 0:
        raise LeanOpError("op_arg_type", f"{base.ref} {base.text!r} is not f(0) = b")
    _check_value(op, Fraction(start + depth * b), value)
    law_first = _order(law) < _order(base)
    law_t, base_t = binder_term("∀", [x], "ℤ", span_term(law)), span_term(base)
    binders = NO_BINDERS.data(fl, "ℤ → ℤ")
    binders = binders.hyp(law_t).hyp(base_t) if law_first else binders.hyp(base_t).hyp(law_t)
    hl, hb = ("h1", "h2") if law_first else ("h2", "h1")
    st = value_eq(query_term, value, "ℤ", binders)
    proof = (f"have h3 : ∀ n : ℤ, {fl} n = {_affine(1, b, 'n').text} := by", "  intro n",
             "  induction n using Int.induction_on with", f"  | zero => simpa using {hb}",
             f"  | succ k ih => linarith [{hl} k]", "  | pred k ih =>", f"    have h4 := {hl} (-(k : ℤ) - 1)",
             "    rw [sub_add_cancel, ih] at h4", "    linarith", "simp only [h3]", "norm_num")
    law_p, base_p = f"(fun {x} => by ring)", "(by norm_num)"
    u = _u_instance(_fun("x", "ℤ", _affine(1, b, "x")), *((law_p, base_p) if law_first else (base_p, law_p)))
    return LeanBuilt(st, proof, uniqueness_proof=u)


_UNIT_WHY = ("`f(x + 1) = f(x) + 1` and `f(0) = b` force `f n = n + b` on ℤ, by induction both ways "
             "(`Int.induction_on`); `simp` then evaluates")


@_lean_op("unit_shift_value", ("m", "m", "m"), "int", "ℤ",
          _UNIT_WHY + " the value or the iterates the query writes (question words: f(x+1) = f(x) + 1, f(0) = b, "
          "force each value, find or evaluate f(n), f(f(f(q)))); refs: the law, the base, the query")
def _unit_shift_value(args, value):
    law, base, query = args
    fl = _eq_sides(law, "f(x+1) = f(x) + 1")[0].text
    depth, start = _iterates(_node(query), fl)
    return _unit_shift("unit_shift_value", law, base, depth, start, span_term(query), value)


@_lean_op("unit_shift_iterate3", ("m", "m", "m", "m"), "int", "ℤ",
          _UNIT_WHY + " the third iterate of the stated start (question words: iterate f three times on q); refs: "
          "the function f, the start, the law, the base. The count `three` is a word, so the lane's op line "
          "selects the questions that write it")
def _unit_shift_iterate3(args, value):
    fn, start, law, base = args
    fl = _eq_sides(law, "f(x+1) = f(x) + 1")[0].text
    if fn.text != fl:
        raise LeanOpError("op_arg_type", f"{fn.ref} {fn.text!r} is not the function of {law.ref}")
    s = _int(_node(start), f"{start.ref} {start.text!r}")
    term = app(fl, Term(f"({fl} ({fl} {_lit(s).arg()}))", ATOM))
    return _unit_shift("unit_shift_iterate3", law, base, 3, s, term, value)


# ---------------------------------------------------------------- 14.13: f(xy) = f(x) + f(y) on (0, ∞)

_UNDEFINED = "undefined"


@verdict_op("log_rule_value_or_undefined", ("m", "m", "m"), (LS.VALUE_OUTCOME, _UNDEFINED),
            "`f(x y) = f(x) + f(y)` for positive x, y and `f(b) = a` give `f(b^k) = k a` by k − 1 instances of the "
            "law; at a query outside (0, ∞) the law says nothing, so no value is `f(q)` for every such f "
            "(`undefined`): the function `x ↦ if 0 < x then a·log_b x else v + 1` meets the hypotheses and misses "
            "any v (question words: f:(0,∞)→R, on the positive reals, f(xy) = f(x) + f(y), f(2) = a, find or "
            "evaluate f(q)); refs: the law, the base f(b) = a, the query", hole_type="ℝ")
def _log_rule_value_or_undefined(args, outcome, value):
    op = "log_rule_value_or_undefined"
    law, base, query = args
    lhs, rhs = _eq_sides(law, "f(xy) = f(x) + f(y)")
    fl = lhs.text
    inner = _call_arg(lhs, None, law.ref)
    if (inner.kind != "mul" or [x.kind for x in inner.args] != ["sym", "sym"] or rhs.kind != "add"
            or [_sym(_call_arg(a, fl, law.ref), law.ref) for a in rhs.args] != [x.text for x in inner.args]):
        raise LeanOpError("op_arg_type", f"{law.ref} {law.text!r} is not f(xy) = f(x) + f(y)")
    if not _order(law) < _order(base) < _order(query):
        raise LeanOpError("op_arg_type", "the law, the base and the query are not in that order")
    xs, ys = inner.args[0].text, inner.args[1].text
    b, a = _base(base, fl)
    if b < 2:
        raise LeanOpError("op_arg_type", f"{base.ref} {base.text!r}: the base point is not an integer above 1")
    q = _int(_call_arg(_node(query), fl, query.ref), f"the point of {query.ref}")
    k, rest = 0, q
    while q > 0 and rest % b == 0:
        rest, k = rest // b, k + 1
    power = q > 0 and rest == 1 and k >= 1
    decided = _UNDEFINED if q <= 0 else (LS.VALUE_OUTCOME if power else None)
    check_decided(op, outcome, decided, (LS.VALUE_OUTCOME, _UNDEFINED),
                  f"the query {q} is " + ("not positive" if q <= 0 else f"{b}^{k}" if power else
                                          f"not a positive power of {b}"))
    pos = lambda v: binop(Term("0", ATOM), "<", ident(v))  # noqa: E731
    lawt = binder_term("∀", [xs, ys], "ℝ", binop(pos(xs), "→", binop(pos(ys), "→", span_term(law))))
    binders = NO_BINDERS.data(fl, "ℝ → ℝ").hyp(lawt).hyp(span_term(base))
    qt = span_term(query)
    claim = binder_term("∀", [fl], "ℝ → ℝ", binop(lawt, "→", binop(span_term(base), "→", binop(qt, "=", ident("v")))))
    undefined = prop_statement(not_(binder_term("∃", ["v"], "ℝ", claim)).text)
    log = lambda v: binop(_lit(a), "*", app("Real.logb", _lit(b), ident(v)))  # noqa: E731
    if outcome == _UNDEFINED:
        refuse_holes(op, value)
        wit = f"(fun {xs} : ℝ => if 0 < {xs} then {log(xs).text} else v + 1)"
        law_proof = (f"(fun ({xs} {ys} : ℝ) h3 h4 => by simp [h3, h4, mul_pos h3 h4, Real.logb_mul h3.ne' h4.ne', "
                     f"mul_add])")
        proof = ("rintro ⟨v, h1⟩", f"have h2 := h1 {wit} {law_proof} (by norm_num [Real.logb_self_eq_one])",
                 "norm_num at h2")
        open_value = _statement("value", "eq", binders, (qt.text, " = ", _h(1)), [Lit("v1")], "ℝ")
        return LeanBuilt(undefined, proof, others=((LS.VALUE_OUTCOME, open_value),),
                         refutes=((LS.VALUE_OUTCOME, ("exact t",)),))
    _check_value(op, Fraction(k * a), value)
    st = value_eq(qt, _one(value)[0], "ℝ", binders)
    if k == 1:
        proof = ("exact h2",)
    else:
        lines, p = [], b
        for i in range(1, k):
            lines.append(f"have h{2 + i} := h1 {b} {p} (by norm_num) (by norm_num)")
            p *= b
        proof = tuple(lines) + (f"norm_num [h2] at {' '.join(f'h{2 + i}' for i in range(1, k))}", "linarith")
    law_u = f"(fun {xs} {ys} h3 h4 => by simp only [Real.logb_mul h3.ne' h4.ne']; ring)"
    u = _u_instance(_fun(xs, "ℝ", log(xs)), law_u, "(by simp [Real.logb_self_eq_one])")
    return LeanBuilt(st, proof, uniqueness_proof=u, others=((_UNDEFINED, undefined),),
                     refutes=((_UNDEFINED, ("exact fun h => h ⟨?1, t⟩",)),))


# ---------------------------------------------------------------- 14.15: n/2 for even n, 3n + 1 for odd n

def _collatz(n: int) -> int:
    return n // 2 if n % 2 == 0 else 3 * n + 1


@_lean_op("parity_map_iterate", ("m", "m", "m"), "int", "ℤ",
          "the map `n ↦ n / 2` on even n and `n ↦ 3 n + 1` on odd n is one function, `if Even n then n / 2 else "
          "3 * n + 1`, bound by its defining equation (STYLE §5.2: f is used at every step); `subst` unfolds it and "
          "the kernel decides each parity and computes the iterate (question words: f(n) = n/2 for even n, "
          "f(n) = 3n+1 for odd n, piecewise by parity, evaluate f(f(q))); refs: the even branch `f(n) = n/2`, the "
          "odd branch (`f(n) = 3n+1` or the bare `3n+1`), the query. Two hypotheses, one per branch, were "
          "rejected: when both steps take the even branch the odd one is unused, a kernel warning in the response")
def _parity_map_iterate(args, value):
    even, odd, query = args
    fl, n, even_body = _definition(even)
    onode = _node(odd)
    if onode.kind == "rel":
        g, m, odd_body = _definition(odd)
        if (g, m) != (fl, n):
            raise LeanOpError("op_arg_type", f"{odd.ref} {odd.text!r} defines another function or letter")
    else:
        odd_body = onode
    sn = Node("sym", (), n)
    if not _same(even_body, Node("div", (sn, Node("int", (), "2")))) or not _same(
            odd_body, Node("add", (Node("mul", (Node("int", (), "3"), sn)), Node("int", (), "1")))):
        raise LeanOpError("op_arg_type", "the branches are not n/2 (even) and 3n+1 (odd)")
    if not _order(even) < _order(odd) < _order(query):
        raise LeanOpError("op_arg_type", "the even branch, the odd branch and the query are not in that order")
    depth, q = _iterates(_node(query), fl)
    vals = [q]
    for _ in range(depth):
        vals.append(_collatz(vals[-1]))
    _check_value("parity_map_iterate", Fraction(vals[-1]), value)
    eb, ob = _lean(even_body, {}, {}), _lean(odd_body, {}, {})
    lam = Term(f"fun {n} : ℤ => if Even {n} then {eb.text} else {ob.text}", BINDER)
    binders = NO_BINDERS.data(fl, "ℤ → ℤ").hyp(binop(ident(fl), "=", lam))
    st = value_eq(span_term(query), value, "ℤ", binders)
    return LeanBuilt(st, ("subst h1", "decide +kernel"),
                     uniqueness_proof="  intro v1 h\n  exact (h _ rfl).symm.trans (t _ rfl)")
