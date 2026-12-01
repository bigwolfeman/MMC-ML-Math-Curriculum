"""Lean ops of band 12, algebraic strategy (Spec 03, W-B7, 2026-10-08): root sets, Vieta and symmetric values,
conjugates, identities, remainders, root types, recurrences, parameters and move invariants.

Each op reads the question's own spans and numbers, computes the value (or the verdict) itself with sympy, exact,
and refuses a guess that disagrees (`value_disagrees`, `verdict_disagrees`): the kernel then checks a statement the
op could already prove, never a statement chosen by the guess. The proofs are what a Mathlib user writes for the
question's method:

- a root set (`{x : ℝ | p = 0} = {…}`) factors `p` once with `linear_combination` and splits the product with
  `mul_eq_zero`; a positive-definite quadratic factor is refuted by `nlinarith` on a square; a question that names
  a shift (`u = x + 4`) or a difference of squares writes the factors around that shift, `(x + 4 - 3) * (x + 4 + 3)`;
- a symmetric value rewrites the target as a polynomial in `x + y` and `x * y` (`sympy.symmetrize`) and substitutes
  the two hypotheses; Vieta's shifted product evaluates the factorisation `∀ x, p x = (x - α) * (x - β)` at one point;
- a binder statement (data with hypotheses) gets `u` from a witness the op computes from the question's numbers
  (STYLE §5.4: the statement pins the value only if some data satisfy the hypotheses).

The data come from the transcribed question (`transcribe.MathSpan` nodes, `transcribe.Number`s); `lean.span_term`
prints a span with its operands in the question's order.
"""
from __future__ import annotations

import dataclasses
import math

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as L
from olympiad_data.tool_records.ops import transcribe as T
from olympiad_data.tool_records.ops.lean import (
    LANE_TYPED,
    NO_BINDERS,
    LeanBuilt,
    LeanOpError,
    _h,
    _lean_op,
    _statement,
)


def _sp():
    import sympy

    return sympy


# ---------------------------------------------------------------- question data


def _node(span) -> T.Node:
    if not isinstance(span, T.MathSpan):
        raise LeanOpError("op_arg_type", f"{getattr(span, 'ref', span)!r} is not a math span (`mN`)")
    if span.residue is not None:
        raise LeanOpError("unreadable", f"{span.ref} {span.text!r}: {span.residue.detail}")
    return span.node


def _rel(span) -> tuple:
    """(lhs node, rhs node) of an equation span `a = b`."""
    node = _node(span)
    if node.kind != "rel" or node.text != "=":
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not an equation")
    return node.args[0], node.args[1]


def _subst(node: T.Node, name: str, repl: T.Node) -> T.Node:
    """The node with every letter `name` replaced by `repl` (a value or another letter)."""
    if node.kind == "sym" and node.text == name:
        return repl
    if not node.args:
        return node
    return dataclasses.replace(node, args=tuple(_subst(a, name, repl) if isinstance(a, T.Node) else a for a in node.args))


def _term(node: T.Node) -> L.Term:
    return L.span_term(T.Term(node), flip=False)


def _value(node: T.Node):
    return T.value_of(node)


def _letters(node: T.Node) -> list:
    """The letters of a node, in first-use order."""
    out = []

    def walk(n):
        if n.kind == "sym" and n.text not in out:
            out.append(n.text)
        for a in n.args:
            if isinstance(a, T.Node):
                walk(a)

    walk(node)
    return out


def _one_letter(node: T.Node, where: str) -> str:
    letters = _letters(node)
    if len(letters) != 1:
        raise LeanOpError("op_arg_type", f"{where} must be in one letter, it uses {letters}")
    return letters[0]


def _int_poly(expr, var: str):
    """`expr` as a polynomial of `var` with integer coefficients (sympy `Poly`)."""
    sp = _sp()
    x = sp.Symbol(var)
    poly = sp.Poly(sp.expand(expr), x)
    if not all(c.is_Integer for c in poly.all_coeffs()):
        raise LeanOpError("op_arg_type", f"{expr} is not a polynomial in {var} with integer coefficients")
    return poly


def _int_number(num) -> int:
    v = num.value
    if not v.is_Integer:
        raise LeanOpError("op_arg_type", f"{num.ref} {num.text!r} is not an integer")
    return int(v)


# ---------------------------------------------------------------- Lean text of computed values


def _lit(v) -> str:
    """An exact rational or radical value as Lean text (`-3 / 2`, `2 + √5`)."""
    return LS.lean_scalar(_sp().nsimplify(v))


def _arg(v) -> str:
    """The value in argument position (`h1 (-4)`, `h1 (3 / 2)`)."""
    text = _lit(v)
    return text if LS.paren(text) == text and not text.startswith("-") else f"({text})"


def _scaled(k, h: str) -> str:
    """`k * h` for a `linear_combination` (`h`, `-h`, `3 * h`, `-1 / 2 * h`)."""
    sp = _sp()
    k = sp.nsimplify(k)
    if k == 1:
        return h
    if k == -1:
        return f"-{h}"
    return f"{_lit(k)} * {h}"


def _poly_text(coeffs: list, var: str) -> str:
    """`a * x ^ 2 + b * x + c` from the coefficients, highest degree first; zero terms dropped, unit coefficients
    written bare."""
    sp = _sp()
    deg = len(coeffs) - 1
    parts = []
    for i, c in enumerate(coeffs):
        c = sp.nsimplify(c)
        d = deg - i
        if c == 0:
            continue
        mono = "" if d == 0 else (var if d == 1 else f"{var} ^ {d}")
        mag = abs(c)
        if mono and mag == 1:
            body = mono
        elif mono:
            body = f"{_lit(mag)} * {mono}"
        else:
            body = _lit(mag)
        if not parts:
            parts.append(f"-{body}" if c < 0 else body)
        else:
            parts.append(f"- {body}" if c < 0 else f"+ {body}")
    if not parts:
        return "0"
    return " ".join(parts)


def _shifted(var: str, shift) -> str:
    """`x + 4`, `x - 5 / 2`, `x` (the letter moved by a value)."""
    sp = _sp()
    shift = sp.nsimplify(shift)
    if shift == 0:
        return var
    return f"{var} + {_lit(shift)}" if shift > 0 else f"{var} - {_lit(-shift)}"


# ---------------------------------------------------------------- root sets (12.1, 12.2, 12.7)


def _agree_set(op: str, roots: set, value: list, carrier: str) -> None:
    want = LS.lean_literal(roots, f"Set {carrier}")
    got = value[0].text
    if got != want:
        raise LeanOpError("value_disagrees", f"{op}: the question's equation has the roots {want}; the guess says {got}")


def _poly_of_equation(span) -> tuple:
    """(letter, lhs term, sympy lhs − rhs) of an equation `p = q` or a definition `P(x) = p` (the roots of P)."""
    lhs, rhs = _rel(span)
    if lhs.kind == "call":
        if len(lhs.args) != 1 or lhs.args[0].kind != "sym":
            raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} does not define P(x)")
        var = lhs.args[0].text
        expr_node, zero = rhs, True
    else:
        expr_node, zero = None, False
    if zero:
        prop = L.binop(_term(expr_node), "=", L.Term("0", L.ATOM))
        expr = _value(expr_node)
    else:
        var = _one_letter(_node(span), f"{span.ref} {span.text!r}")
        prop = L.binop(_term(lhs), "=", _term(rhs))
        expr = _value(lhs) - _value(rhs)
    if _letters(expr_node if zero else _node(span)) != [var]:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} must be in the one letter {var}")
    return var, prop, expr


def _close(kind, n: int, var: str) -> str:
    if kind[0] == "root":
        j = kind[1]
        path = "right; " * j + ("left; " if j < n - 1 else "")
        return f"{path}linarith"
    _, a2, b = kind
    hint = _poly_text([a2, b], var)
    return f"exfalso; nlinarith [sq_nonneg ({hint})]"


def _root_set_body(op: str, var: str, prop: L.Term, expr, value, carrier: str, shift=None) -> LeanBuilt:
    """The record of `{x : T | p} = {roots}`: factor the polynomial over ℚ, one factor per linear root (in ascending
    order, a repeated root once per multiplicity) and the definite quadratic factors last."""
    sp = _sp()
    x = sp.Symbol(var)
    poly = _int_poly(expr, var)
    if poly.degree() < 1:
        raise LeanOpError("op_arg_type", f"{expr} = 0 is not an equation of degree ≥ 1 in {var}")
    _, factors = sp.factor_list(poly.as_expr(), x)
    linear, quads = [], []
    for f, mult in factors:
        fp = sp.Poly(f, x)
        if fp.degree() == 1:
            a, b = fp.all_coeffs()
            r = sp.Rational(-b, a)
            if carrier == "ℤ" and not r.is_Integer:
                raise LeanOpError("op_arg_type", f"the root {r} of {f} is not an integer")
            linear += [(r, sp.Rational(a))] * mult
        elif fp.degree() == 2:
            a, b, c = fp.all_coeffs()
            if b * b - 4 * a * c >= 0:
                raise LeanOpError("op_arg_type", f"the quadratic factor {f} has real roots that are not rational")
            if carrier != "ℝ":
                raise LeanOpError("op_arg_type", f"the quadratic factor {f} needs a proof over {carrier}")
            quads += [(a, b, c)] * mult
        else:
            raise LeanOpError("op_arg_type", f"the factor {f} of {poly.as_expr()} has degree {fp.degree()}")
    if not linear:
        raise LeanOpError("op_arg_type", f"{poly.as_expr()} = 0 has no real root: the set is empty")
    roots = sorted({r for r, _ in linear})
    _agree_set(op, set(roots), value, carrier)
    linear.sort(key=lambda t: t[0])
    texts, kinds, prod = [], [], sp.Integer(1)
    if shift is not None:
        # the question names u = x + h; the two linear factors are u - r and u + r (a difference of squares in u)
        if len(linear) != 2 or quads:
            raise LeanOpError("op_arg_type", f"{poly.as_expr()} is not a quadratic with two rational roots around a shift")
        (r1, _), (r2, _) = linear
        if r1 + r2 != -2 * shift:
            raise LeanOpError("op_arg_type", f"the shift {var} + {shift} does not centre the roots {r1}, {r2}")
        half = (r2 - r1) / 2
        base = _shifted(var, shift)
        texts = [f"{base} - {_lit(half)}", f"{base} + {_lit(half)}"] if half != 0 else [base, base]
        kinds = [("root", roots.index(r2)), ("root", roots.index(r1))]
        prod = (x - r2) * (x - r1)
    else:
        for r, _ in linear:
            texts.append(_shifted(var, -r))
            kinds.append(("root", roots.index(r)))
            prod *= x - r
        for a, b, c in quads:
            texts.append(_poly_text([a, b, c], var))
            kinds.append(("quad", 2 * a, b))
            prod *= a * x ** 2 + b * x + c
    scale = sp.cancel(sp.expand(expr) / sp.expand(prod))
    if not scale.is_Rational or scale == 0:
        raise LeanOpError("op_arg_type", f"{expr} is not a constant times {prod}")
    coef = 1 / scale
    st = L.value_eq(L.set_of(var, carrier, prop), value[0], f"Set {carrier}")
    pattern = " | ".join(["rfl"] * len(roots))
    member = f"rintro ({pattern}) <;> norm_num" if len(roots) > 1 else "rintro rfl; norm_num"
    proof = (f"ext {var}", "simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]", "constructor",
             *_case_lines(texts, kinds, len(roots), var, coef), f"· {member}")
    return LeanBuilt(st, proof)


def _case_lines(texts: list, kinds: list, n: int, var: str, coef) -> list:
    if len(texts) == 1:
        prod = texts[0]
    else:
        prod = f"({texts[-2]}) * ({texts[-1]})"
        for f in reversed(texts[:-2]):
            prod = f"({f}) * ({prod})"
    lines = ["· intro h1", f"  have h2 : {prod} = 0 := by linear_combination {_scaled(coef, 'h1')}"]
    if len(texts) == 1:
        lines.append("  " + _close(kinds[0], n, var))
        return lines
    lines.append("  simp only [mul_eq_zero] at h2")
    lines.append("  rcases h2 with " + " | ".join(["h3"] * len(texts)))
    for kind in kinds:
        lines.append("  · " + _close(kind, n, var))
    return lines


@_lean_op("real_root_set", ("m",), LANE_TYPED, "Set ℝ",
          "the set of real solutions of a polynomial equation, `{x : ℝ | p = 0} = {…}`: the polynomial factors once "
          "(`linear_combination`), `mul_eq_zero` gives one case per factor, a definite quadratic factor has no real "
          "root (`nlinarith` on a square) (question words: solve, find all real roots, factor and solve); refs: the "
          "equation")
def _real_root_set(args, value):
    var, prop, expr = _poly_of_equation(args[0])
    return _root_set_body("real_root_set", var, prop, expr, value, "ℝ")


@_lean_op("integer_root_set", ("m",), LANE_TYPED, "Set ℤ",
          "the set of integer roots of a polynomial `P(x) = p`, `{x : ℤ | p = 0} = {…}`: the polynomial factors into "
          "its linear factors (the certified divisors), `mul_eq_zero` gives one case per factor (question words: find "
          "all integer roots, determine its integer roots); refs: the definition P(x) = p")
def _integer_root_set(args, value):
    var, prop, expr = _poly_of_equation(args[0])
    return _root_set_body("integer_root_set", var, prop, expr, value, "ℤ")


@_lean_op("root_set_by_square", ("m",), LANE_TYPED, "Set ℝ",
          "the real roots of a monic quadratic `x² + bx + c = 0` written as a difference of squares around the shift "
          "`x + b/2`: the product `(x + b/2 − r)(x + b/2 + r) = 0` (question words: complete the square, write it as "
          "a difference of squares); refs: the equation")
def _root_set_by_square(args, value):
    var, prop, expr = _poly_of_equation(args[0])
    poly = _int_poly(expr, var)
    if poly.degree() != 2:
        raise LeanOpError("op_arg_type", f"{expr} = 0 is not a quadratic")
    a, b, _ = poly.all_coeffs()
    return _root_set_body("root_set_by_square", var, prop, expr, value, "ℝ", shift=_sp().Rational(b, 2 * a))


@_lean_op("root_set_by_shift", ("m", "m"), LANE_TYPED, "Set ℝ",
          "the real roots of a quadratic by the substitution the question names, `u = x + h`: the product "
          "`(x + h − r)(x + h + r) = 0`; the op checks that the shift centres the roots (question words: use u = x + h, "
          "the shift substitution); refs: the substitution u = x + h, the equation")
def _root_set_by_shift(args, value):
    sub_l, sub_r = _rel(args[0])
    var, prop, expr = _poly_of_equation(args[1])
    if sub_l.kind != "sym" or _letters(sub_r) != [var]:
        raise LeanOpError("op_arg_type", f"{args[0].ref} {args[0].text!r} is not a substitution u = {var} + h")
    sp = _sp()
    shift_expr = sp.expand(_value(sub_r) - sp.Symbol(var))
    if shift_expr.free_symbols:
        raise LeanOpError("op_arg_type", f"{args[0].ref} {args[0].text!r} is not a shift of {var}")
    return _root_set_body("root_set_by_shift", var, prop, expr, value, "ℝ", shift=shift_expr)


@_lean_op("root_multiplicities", ("m",), "record", "ℤ ; ℤ",
          "the roots of a monic integer cubic with one double root, as the multiset `P.roots = {r, r, s}` "
          "(`Polynomial.roots_multiset_prod_X_sub_C` after writing P as the product of its linear factors) (question "
          "words: state the roots and multiplicities); refs: the definition P(x) = p")
def _root_multiplicities(args, value):
    sp = _sp()
    var, _, expr = _poly_of_equation(args[0])
    lhs, rhs = _rel(args[0])
    if lhs.kind != "call":
        raise LeanOpError("op_arg_type", f"{args[0].ref} {args[0].text!r} is not a definition P({var}) = p")
    poly = _int_poly(expr, var)
    if poly.degree() != 3 or poly.LC() != 1:
        raise LeanOpError("op_arg_type", f"{poly.as_expr()} is not a monic cubic")
    found = sp.roots(poly)
    if sorted(found.values()) != [1, 2] or not all(r.is_Integer for r in found):
        raise LeanOpError("op_arg_type", f"{poly.as_expr()} has the roots {found}, not one double and one simple integer root")
    double = next(r for r, m in found.items() if m == 2)
    simple = next(r for r, m in found.items() if m == 1)
    got = tuple(value)
    if len(got) != 2 or sp.Integer(got[0]) != double or sp.Integer(got[1]) != simple:
        raise LeanOpError("value_disagrees", f"root_multiplicities: {poly.as_expr()} has the double root {double} and the "
                          f"simple root {simple}; the guess says {got}")
    ptext = f"({_term(_subst(rhs, var, T.Node('sym', (), 'Polynomial.X'))).text} : Polynomial ℤ)"
    st = _statement("value", "eq", NO_BINDERS, (f"{ptext}.roots = {{", _h(1), ", ", _h(1), ", ", _h(2), "}"),
                    [double, simple], "ℤ ; ℤ")
    ms = st.conclusion().split(".roots = ", 1)[1]
    proof = (f"have h1 : {ptext} = (({ms} : Multiset ℤ).map fun (a : ℤ) => Polynomial.X - Polynomial.C a).prod := by",
             "  simp", "  ring", "rw [h1, Polynomial.roots_multiset_prod_X_sub_C]")
    u = ("  intro v1 v2 h\n"
         f"  have h1 : ({{v1, v1, v2}} : Multiset ℤ) = {ms} := h.symm.trans t\n"
         f"  have h2 : v1 ∈ ({ms} : Multiset ℤ) := h1 ▸ by simp\n"
         f"  have h3 : v2 ∈ ({ms} : Multiset ℤ) := h1 ▸ by simp\n"
         "  simp only [Multiset.insert_eq_cons, Multiset.mem_cons, Multiset.mem_singleton] at h2 h3\n"
         "  rcases h2 with rfl | rfl | rfl <;> rcases h3 with rfl | rfl | rfl <;> first | exact ⟨rfl, rfl⟩ | (revert h1; decide)")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- Vieta and symmetric values (12.3, 12.4, 12.16)


def _int_value(op: str, value, want) -> None:
    sp = _sp()
    if sp.nsimplify(value) != sp.nsimplify(want):
        raise LeanOpError("value_disagrees", f"{op}: the question's numbers give {want}; the guess says {value}")


@_lean_op("vieta_shifted_product", ("m", "m"), "int", "ℝ",
          "`(α + p)(β + p)` for the roots α, β of a monic quadratic: the factorisation `∀ x, q x = (x - α)(x - β)` "
          "evaluated at x = −p (question words: let α, β be the roots of q, find (α + p)(β + p)); refs: the "
          "equation q = 0, the product")
def _vieta_shifted_product(args, value):
    sp = _sp()
    lhs, rhs = _rel(args[0])
    if not (rhs.kind == "int" and rhs.text == "0"):
        raise LeanOpError("op_arg_type", f"{args[0].ref} {args[0].text!r} is not written q = 0")
    var = _one_letter(lhs, f"{args[0].ref} {args[0].text!r}")
    poly = _int_poly(_value(lhs), var)
    if poly.degree() != 2 or poly.LC() != 1:
        raise LeanOpError("op_arg_type", f"{poly.as_expr()} is not a monic quadratic")
    target = _node(args[1])
    letters = _letters(target)
    if len(letters) != 2 or var in letters:
        raise LeanOpError("op_arg_type", f"{args[1].ref} {args[1].text!r} is not a product in the two roots")
    a, b = (sp.Symbol(n) for n in letters)
    t = sp.expand(_value(target))
    p = t.coeff(a).subs(b, 0)
    if sp.expand(t - (a + p) * (b + p)) != 0:
        raise LeanOpError("op_arg_type", f"{args[1].ref} {args[1].text!r} is not (α + p)(β + p) with one shift p")
    roots = sp.roots(poly)
    real = sorted((r for r, m in roots.items() for _ in range(m)), key=lambda r: r)
    if len(real) != 2 or not all(r.is_Integer for r in real):
        raise LeanOpError("op_arg_type", f"{poly.as_expr()} has no two integer roots for the witness of u")
    want = poly.as_expr().subs(sp.Symbol(var), -p)
    _int_value("vieta_shifted_product", value, want)
    al, be = letters
    factor = f"({var} - {al}) * ({var} - {be})"
    binders = NO_BINDERS.data(f"{al} {be}", "ℝ").hyp(L.Term(f"∀ {var} : ℝ, {_term(lhs).text} = {factor}", L.BINDER))
    st = L.value_eq(_term(target), value, "ℝ", binders)
    proof = (f"linear_combination -h1 {_arg(-p)}",)
    w1, w2 = (_arg(r) for r in real)
    inst = f"{w1} {w2} fun ({var} : ℝ) => by ring"
    u = f"  intro v1 h\n  exact (h {inst}).symm.trans (t {inst})"
    return LeanBuilt(st, proof, uniqueness_proof=u)


def _sym_text(expr, s1: str, s2: str) -> str:
    """A polynomial in e1, e2 (sympy symbols `e1`, `e2`) as Lean text with e1 → `s1`, e2 → `s2`; terms by descending
    total degree, then descending power of e1."""
    sp = _sp()
    e1, e2 = sp.symbols("e1 e2")
    poly = sp.Poly(sp.expand(expr), e1, e2)
    terms = sorted(poly.terms(), key=lambda t: (-(t[0][0] + t[0][1]), -t[0][0]))
    out = []
    for (i, j), c in terms:
        factors = []
        if i:
            factors.append(s1 if i == 1 else f"{s1} ^ {i}")
        if j:
            factors.append(s2 if j == 1 else f"{s2} ^ {j}")
        mag = abs(c)
        body = " * ".join(([_lit(mag)] if mag != 1 or not factors else []) + factors)
        out.append((c < 0, body))
    text = ("-" if out[0][0] else "") + out[0][1]
    for neg, body in out[1:]:
        text += f" - {body}" if neg else f" + {body}"
    return text


@_lean_op("symmetric_from_sum_product", ("m", "m", "m"), "int", "ℝ",
          "a symmetric polynomial of x, y from x + y and xy: the target rewritten as a polynomial in `x + y` and "
          "`x * y` (`sympy.symmetrize`, checked by `ring`), then both hypotheses substituted (question words: given "
          "x + y and xy, find x³ + y³, (x − y)², r⁴ + s⁴); refs: the sum, the product, the target")
def _symmetric_from_sum_product(args, value):
    sp = _sp()
    sl, sr = _rel(args[0])
    pl, pr = _rel(args[1])
    target = _node(args[2])
    if sl.kind != "add" or pl.kind != "mul" or sr.kind not in ("int", "neg") or pr.kind not in ("int", "neg"):
        raise LeanOpError("op_arg_type", "the data must be x + y = s and xy = p")
    names = _letters(sl)
    if len(names) != 2 or _letters(pl) != names or set(_letters(target)) != set(names):
        raise LeanOpError("op_arg_type", f"the sum, product and target must use the same two letters {names}")
    xa, ya = (sp.Symbol(n) for n in names)
    if sp.expand(_value(sl) - xa - ya) != 0 or sp.expand(_value(pl) - xa * ya) != 0:
        raise LeanOpError("op_arg_type", "the data must be x + y = s and xy = p")
    s, p = _value(sr), _value(pr)
    t = _value(target)
    sym, rem, defs = sp.symmetrize(sp.expand(t), xa, ya, formal=True)
    if rem != 0:
        raise LeanOpError("op_arg_type", f"{args[2].ref} {args[2].text!r} is not symmetric in {names}")
    e1, e2 = sp.symbols("e1 e2")
    sym = sym.subs({defs[0][0]: e1, defs[1][0]: e2})
    if not sym.has(e1) or not sym.has(e2):
        raise LeanOpError("op_arg_type", f"{args[2].ref} {args[2].text!r} does not use both x + y and xy")
    want = sym.subs({e1: s, e2: p})
    _int_value("symmetric_from_sum_product", value, want)
    disc = s * s - 4 * p
    x0, y0 = (s + sp.sqrt(disc)) / 2, (s - sp.sqrt(disc)) / 2
    if disc < 0 or not (x0.is_Integer and y0.is_Integer):
        raise LeanOpError("op_arg_type", f"x + y = {s}, xy = {p} have no integer x, y for the witness of u")
    xn, yn = names
    binders = (NO_BINDERS.data(f"{xn} {yn}", "ℝ").hyp(L.binop(_term(sl), "=", _term(sr)))
               .hyp(L.binop(_term(pl), "=", _term(pr))))
    st = L.value_eq(_term(target), value, "ℝ", binders)
    ident = _sym_text(sym, f"({xn} + {yn})", f"({xn} * {yn})")
    proof = (f"rw [show {_term(target).text} = {ident} by ring, h1, h2]", "norm_num")
    inst = f"{_arg(x0)} {_arg(y0)} (by norm_num) (by norm_num)"
    u = f"  intro v1 h\n  exact (h {inst}).symm.trans (t {inst})"
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- radicals and reciprocal identities (12.6, 12.8)


@_lean_op("rationalize_conjugate", ("m",), "expr", "ℝ",
          "`c / (√a + √b)` with no radical in the denominator: `div_eq_iff`, then `linear_combination` of `√a ^ 2 = a` "
          "and `√b ^ 2 = b` (question words: rationalize the denominator, multiply by the conjugate); refs: the "
          "fraction")
def _rationalize_conjugate(args, value):
    sp = _sp()
    node = _node(args[0])
    if node.kind != "div" or node.args[1].kind != "add" or any(a.kind != "sqrt" for a in node.args[1].args):
        raise LeanOpError("op_arg_type", f"{args[0].ref} {args[0].text!r} is not c / (√a + √b)")
    c = _value(node.args[0])
    a, b = (_value(r.args[0]) for r in node.args[1].args)
    if not (c.is_Integer and a.is_Integer and b.is_Integer) or a == b or a <= 0 or b <= 0:
        raise LeanOpError("op_arg_type", f"{args[0].ref} {args[0].text!r} needs integers c and distinct a, b > 0")
    if any(math.isqrt(int(v)) ** 2 == int(v) for v in (a, b)):
        raise LeanOpError("op_arg_type", f"{args[0].ref} {args[0].text!r} has a perfect square under a root")
    k = sp.Rational(c, a - b)
    want = k * (sp.sqrt(a) - sp.sqrt(b))
    if sp.simplify(value - want) != 0:
        raise LeanOpError("value_disagrees", f"rationalize_conjugate: the fraction is {want}; the guess says {value}")
    st = L.value_eq(_term(node), value, "ℝ")
    proof = (f"have h1 : √{a} ^ 2 = {a} := Real.sq_sqrt (by norm_num)",
             f"have h2 : √{b} ^ 2 = {b} := Real.sq_sqrt (by norm_num)",
             "rw [div_eq_iff (by positivity)]",
             f"linear_combination {_scaled(-k, 'h1')} + {_scaled(k, 'h2')}".replace("+ -", "- "))
    return LeanBuilt(st, proof)


def _reciprocal_parts(eq_span, target_span) -> tuple:
    """(letter, s, n) of `x + 1/x = s` and the target `xⁿ + 1/xⁿ`."""
    sp = _sp()
    lhs, rhs = _rel(eq_span)
    var = _one_letter(lhs, f"{eq_span.ref} {eq_span.text!r}")
    x = sp.Symbol(var)
    if sp.simplify(_value(lhs) - (x + 1 / x)) != 0 or _letters(rhs):
        raise LeanOpError("op_arg_type", f"{eq_span.ref} {eq_span.text!r} is not {var} + 1/{var} = s")
    target = _node(target_span)
    t = _value(target)
    for n in (2, 3):
        if sp.simplify(t - (x ** n + 1 / x ** n)) == 0:
            return var, _value(rhs), n, lhs, rhs, target
    raise LeanOpError("op_arg_type", f"{target_span.ref} {target_span.text!r} is not {var}² + 1/{var}² or {var}³ + 1/{var}³")


def _reciprocal_power(args, value, ne_span=None):
    sp = _sp()
    var, s, n, lhs, rhs, target = _reciprocal_parts(args[0], args[-1])
    want = s ** 2 - 2 if n == 2 else s ** 3 - 3 * s
    _int_value("reciprocal_power", value, want)
    if abs(s) < 2:
        raise LeanOpError("op_arg_type", f"{var} + 1/{var} = {s} has no real {var}: the statement would be vacuous")
    binders = NO_BINDERS.data(var, "ℝ").hyp(L.binop(_term(lhs), "=", _term(rhs)))
    if ne_span is not None:
        nl = _node(ne_span)
        if nl.kind != "rel" or nl.text != "!=" or _letters(nl) != [var] or nl.args[1].kind != "int" or nl.args[1].text != "0":
            raise LeanOpError("op_arg_type", f"{ne_span.ref} {ne_span.text!r} is not {var} ≠ 0")
        binders = binders.hyp(L.Term(f"{var} ≠ 0", L.REL))
    st = L.value_eq(_term(target), value, "ℝ", binders)
    e = f"({var} + 1 / {var})"
    ident = f"{e} ^ 2 - 2" if n == 2 else f"{e} ^ 3 - 3 * {e}"
    lines = [] if ne_span is not None else [f"have h2 : {var} ≠ 0 := by", "  rintro rfl", "  norm_num at h1"]
    proof = (*lines, f"rw [show {_term(target).text} = {ident} by field_simp; ring, h1]", "norm_num")
    disc = s * s - 4
    hyps = "h6 h5" if ne_span is not None else "h6"
    if sp.sqrt(disc).is_Rational:
        r = (s - sp.sqrt(disc)) / 2
        inst = f"{_arg(r)} (by norm_num)" + (" (by norm_num)" if ne_span is not None else "")
        u = f"  intro v1 h\n  exact (h {inst}).symm.trans (t {inst})"
    else:
        u = ("  intro v1 h\n"
             f"  obtain ⟨r, h3⟩ : ∃ r : ℝ, r = ({_lit(s)} - √{disc}) / 2 := ⟨_, rfl⟩\n"
             f"  have h4 : r ^ 2 - {_lit(s)} * r + 1 = 0 := by\n"
             "    rw [h3]\n"
             f"    linear_combination (1 / 4) * Real.sq_sqrt (show (0 : ℝ) ≤ {disc} by norm_num)\n"
             "  have h5 : r ≠ 0 := by\n"
             "    rintro rfl\n"
             "    norm_num at h4\n"
             f"  have h6 : r + 1 / r = {_lit(s)} := by\n"
             "    field_simp\n"
             "    linear_combination h4\n"
             f"  exact (h r {hyps}).symm.trans (t r {hyps})")
    return LeanBuilt(st, tuple(proof), uniqueness_proof=u)


@_lean_op("reciprocal_power", ("m", "m"), "int", "ℝ",
          "xⁿ + 1/xⁿ (n = 2, 3) from x + 1/x = s: the identity `(x + 1/x)² − 2` or `(x + 1/x)³ − 3(x + 1/x)` "
          "(`field_simp; ring`), then the hypothesis; x ≠ 0 follows from the hypothesis (question words: do not "
          "solve for x, derive x³ + 1/x³ from x + 1/x); refs: the equation, the target")
def _reciprocal_power_op(args, value):
    return _reciprocal_power(args, value)


@_lean_op("reciprocal_power_ne", ("m", "m", "m"), "int", "ℝ",
          "xⁿ + 1/xⁿ (n = 2, 3) from x + 1/x = s and the stated x ≠ 0: the identity, then the hypothesis (question "
          "words: given x + 1/x = s and x ≠ 0, evaluate x² + 1/x²); refs: the equation, x ≠ 0, the target")
def _reciprocal_power_ne_op(args, value):
    return _reciprocal_power([args[0], args[2]], value, ne_span=args[1])


# ---------------------------------------------------------------- identities and remainders (12.9, 12.10)


@_lean_op("coefficient_sum", ("m", "m"), "int", "ℝ",
          "A + B + C of an identity `p(x) = A x² + B x + C`: the identity at x = 1 (question words: expand and find "
          "A + B + C, in the identity compute A + B + C); refs: the identity, the sum")
def _coefficient_sum(args, value):
    sp = _sp()
    lhs, rhs = _rel(args[0])
    target = _node(args[1])
    unknowns = _letters(target)
    rl = _letters(rhs)
    var = [v for v in rl if v not in unknowns]
    if len(var) != 1 or not set(_letters(lhs)) <= set(var) or set(rl) - set(var) != set(unknowns):
        raise LeanOpError("op_arg_type", f"{args[0].ref} {args[0].text!r} is not p(x) = A x² + B x + C in {unknowns}")
    x = sp.Symbol(var[0])
    r = sp.expand(_value(rhs))
    if sp.expand(r.subs(x, 1) - _value(target)) != 0:
        raise LeanOpError("op_arg_type", f"{args[1].ref} {args[1].text!r} is not the right side at {var[0]} = 1")
    coeffs = sp.Poly(sp.expand(_value(lhs)), x).all_coeffs()
    rcoef = [r.coeff(x, 2).subs(x, 0), r.coeff(x, 1), r.subs(x, 0)]
    if [sp.Symbol(u) for u in unknowns] != rcoef or len(coeffs) != 3:
        raise LeanOpError("op_arg_type", f"{args[0].ref} {args[0].text!r}: the right side is not A x² + B x + C")
    want = _value(lhs).subs(x, 1)
    _int_value("coefficient_sum", value, want)
    binders = (NO_BINDERS.data(" ".join(unknowns), "ℝ")
               .hyp(L.Term(f"∀ {var[0]} : ℝ, {_term(lhs).text} = {_term(rhs).text}", L.BINDER)))
    st = L.value_eq(_term(target), value, "ℝ", binders)
    inst = " ".join(_arg(c) for c in coeffs) + f" fun ({var[0]} : ℝ) => by ring"
    u = f"  intro v1 h\n  exact (h {inst}).symm.trans (t {inst})"
    return LeanBuilt(st, ("linear_combination -h1 1",), uniqueness_proof=u)


@_lean_op("remainder_by_linear", ("m", "m"), "int", "ℤ",
          "the remainder of an integer polynomial on division by x − r, `P %ₘ (X − C r) = C (P r)` "
          "(`Polynomial.modByMonic_X_sub_C_eq_C_eval`, the remainder theorem) (question words: find the remainder "
          "when P(x) is divided by x + a); refs: the polynomial (or P(x) = p), the divisor")
def _remainder_by_linear(args, value):
    sp = _sp()
    node = _node(args[0])
    if node.kind == "rel":
        lhs, rhs = node.args
        if lhs.kind != "call" or node.text != "=":
            raise LeanOpError("op_arg_type", f"{args[0].ref} {args[0].text!r} is not P(x) = p")
        node = rhs
    var = _one_letter(node, f"{args[0].ref} {args[0].text!r}")
    x = sp.Symbol(var)
    poly = _int_poly(_value(node), var)
    div = _node(args[1])
    if _letters(div) != [var]:
        raise LeanOpError("op_arg_type", f"{args[1].ref} {args[1].text!r} is not a divisor in {var}")
    dp = _int_poly(_value(div), var)
    if dp.degree() != 1 or dp.LC() != 1:
        raise LeanOpError("op_arg_type", f"{args[1].ref} {args[1].text!r} is not x − r")
    r = -dp.all_coeffs()[1]
    want = poly.as_expr().subs(x, r)
    _int_value("remainder_by_linear", value, want)
    ptext = _term(_subst(node, var, T.Node("sym", (), "Polynomial.X"))).text
    dtext = f"Polynomial.X - Polynomial.C {r}" if r >= 0 else f"Polynomial.X + Polynomial.C {-r}"
    parts = (f"Polynomial.modByMonic ({ptext} : Polynomial ℤ) ({dtext}) = Polynomial.C ", L._Hole(1, True))
    st = _statement("value", "eq", NO_BINDERS, parts, [value], "ℤ")
    if r >= 0:
        proof = ("rw [Polynomial.modByMonic_X_sub_C_eq_C_eval]", "norm_num")
    else:
        proof = ((f"rw [show (Polynomial.X + Polynomial.C {-r} : Polynomial ℤ) = Polynomial.X - Polynomial.C ({r}) by "
                  "rw [Polynomial.C_neg]; ring, Polynomial.modByMonic_X_sub_C_eq_C_eval]"), "norm_num")
    u = "  intro v1 h\n  exact Polynomial.C_injective (h.symm.trans t)"
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- root type of a quadratic (12.11, verdict)


def _quadratic(span) -> tuple:
    """(letter, a, b, c, lhs node) of `a x² + b x + c = 0`, a ≠ 0."""
    lhs, rhs = _rel(span)
    if not (rhs.kind == "int" and rhs.text == "0"):
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not written q = 0")
    var = _one_letter(lhs, f"{span.ref} {span.text!r}")
    poly = _int_poly(_value(lhs), var)
    if poly.degree() != 2:
        raise LeanOpError("verdict_undecided", f"{span.ref} {span.text!r} is not a quadratic (a = 0)")
    a, b, c = (int(v) for v in poly.all_coeffs())
    return var, a, b, c, lhs


def _other_letter(var: str) -> str:
    return "y" if var != "y" else "z"


@_lean_op("quadratic_root_type", ("m",), LANE_TYPED, "",
          "how many real roots a quadratic a x² + b x + c = 0 has, decided by the discriminant: `two_real` names the "
          "two roots (`√D` when D is not a square), `repeated` is `∃!` with (x − x₀)² = 0 (`pow_eq_zero_iff`), `no_real` completes the "
          "square to (2a x + b)² = D < 0 (question words: classify the roots, how many real roots, root type); refs: "
          "the equation", kind="verdict")
def _quadratic_root_type(args, outcome, value):
    sp = _sp()
    var, a, b, c, lhs = _quadratic(args[0])
    other = _other_letter(var)
    p_x = _term(lhs).text
    p_o = _term(_subst(lhs, var, T.Node("sym", (), other))).text
    two = L.verdict(L.Term(f"∃ {var} {other} : ℝ, {var} ≠ {other} ∧ {p_x} = 0 ∧ {p_o} = 0", L.BINDER), True)
    rep = L.verdict(L.Term(f"∃! {var} : ℝ, {p_x} = 0", L.BINDER), True)
    none_ = L.verdict(L.Term(f"∀ {var} : ℝ, {p_x} ≠ 0", L.BINDER), True)
    disc = b * b - 4 * a * c
    decided = "two_real" if disc > 0 else ("repeated" if disc == 0 else "no_real")
    if outcome not in ("two_real", "repeated", "no_real"):
        raise LeanOpError("verdict_outcome", f"quadratic_root_type decides two_real, repeated or no_real, not {outcome!r}")
    if outcome != decided:
        raise LeanOpError("verdict_disagrees", f"quadratic_root_type: the discriminant {disc} decides {decided!r}; the "
                          f"guess says {outcome!r}")
    if outcome == "two_real":
        root = sp.sqrt(disc)
        if root.is_Integer:
            r1, r2 = sp.Rational(-b + root, 2 * a), sp.Rational(-b - root, 2 * a)
            proof = (f"refine ⟨{_lit(r1)}, {_lit(r2)}, by norm_num, by norm_num, by norm_num⟩",)
        else:
            mid, q = sp.Rational(-b, 2 * a), abs(sp.Rational(1, 2 * a))
            sq = f"√{disc}" if q == 1 else f"√{disc} / {_lit(1 / q)}"
            r1 = f"{_lit(mid)} + {sq}" if mid != 0 else sq
            r2 = f"{_lit(mid)} - {sq}" if mid != 0 else f"-{sq}"
            k = sp.Rational(1, 4 * a)
            proof = (f"have h1 : √{disc} ^ 2 = {disc} := Real.sq_sqrt (by norm_num)",
                     f"have h2 : 0 < √{disc} := Real.sqrt_pos.2 (by norm_num)",
                     f"refine ⟨{r1}, {r2}, ?_, ?_, ?_⟩", "· intro h3", "  linarith",
                     f"· linear_combination {_scaled(k, 'h1')}", f"· linear_combination {_scaled(k, 'h1')}")
        refutes = (("no_real", ("intro h1", f"obtain ⟨{var}, {other}, h2, h3, h4⟩ := t", f"exact h1 {var} h3")),
                   ("repeated", ("rintro ⟨z, h1, h2⟩", f"obtain ⟨{var}, {other}, h3, h4, h5⟩ := t",
                                 f"exact h3 ((h2 {var} h4).trans (h2 {other} h5).symm)")))
        return LeanBuilt(two, proof, others=(("no_real", none_), ("repeated", rep)), refutes=refutes)
    if outcome == "repeated":
        x0 = sp.Rational(-b, 2 * a)
        proof = (f"refine ⟨{_lit(x0)}, by norm_num, fun ({other} : ℝ) h1 => ?_⟩",
                 f"have h2 : ({_shifted(other, -x0)}) ^ 2 = 0 := by linear_combination {_scaled(sp.Rational(1, a), 'h1')}",
                 f"have h3 : {_shifted(other, -x0)} = 0 := pow_eq_zero_iff two_ne_zero |>.1 h2", "linarith")
        refutes = (("no_real", ("intro h1", "obtain ⟨z, h2, h3⟩ := t", "exact h1 z h2")),
                   ("two_real", (f"rintro ⟨{var}, {other}, h1, h2, h3⟩", "obtain ⟨z, h4, h5⟩ := t",
                                 f"exact h1 ((h5 {var} h2).trans (h5 {other} h3).symm)")))
        return LeanBuilt(rep, proof, others=(("no_real", none_), ("two_real", two)), refutes=refutes)
    lin = _poly_text([2 * a, b], var)
    proof = (f"intro {var} h1", f"have h2 : ({lin}) ^ 2 = {_lit(disc)} := by linear_combination {_scaled(4 * a, 'h1')}",
             f"linarith [sq_nonneg ({lin})]")
    refutes = (("repeated", ("rintro ⟨z, h1, h2⟩", "exact t z h1")),
               ("two_real", (f"rintro ⟨{var}, {other}, h1, h2, h3⟩", f"exact t {var} h2")))
    return LeanBuilt(none_, proof, others=(("repeated", rep), ("two_real", two)), refutes=refutes)


# ---------------------------------------------------------------- conjugate roots (12.12)


def _conjugate_root(span) -> tuple:
    """(p, q) of the root `z = p + q i` and its Lean text as the question writes it (`7 + 2 * Complex.I`)."""
    sp = _sp()
    lhs, rhs = _rel(span)
    if lhs.kind != "sym" or _letters(rhs) != ["i"]:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not z = p + q i")
    i = sp.Symbol("i")
    e = sp.expand(_value(rhs))
    p, q = e.subs(i, 0), e.coeff(i)
    if sp.expand(e - p - q * i) != 0 or not (p.is_Integer and q.is_Integer) or q == 0:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not z = p + q i with integers p, q ≠ 0")
    text = _term(_subst(rhs, "i", T.Node("sym", (), "Complex.I"))).text
    return int(p), int(q), text


def _conjugate_op(args, value, what: str, at=None) -> LeanBuilt:
    sp = _sp()
    p, q, z = _conjugate_root(args[0])
    b0, c0 = -2 * p, p * p + q * q
    if what == "b":
        want, lhs = b0, "b"
    elif what == "c":
        want, lhs = c0, "c"
    else:
        k = sp.Integer(at)
        want = k * k + b0 * k + c0
        lhs = f"{_arg(k)} ^ 2 + b * {_arg(k)} + c"
    _int_value(f"conjugate_{what}", value, want)
    binders = NO_BINDERS.data("b c", "ℝ").hyp(L.Term(f"({z}) ^ 2 + b * ({z}) + c = 0", L.REL))
    st = L.value_eq(L.Term(lhs, L.ADD if " " in lhs else L.ATOM), value, "ℝ", binders)
    if what == "b":
        proof = ("have h2 := congrArg Complex.im h1", "simp [sq] at h2", "linarith")
    else:
        proof = ("have h2 := congrArg Complex.re h1", "have h3 := congrArg Complex.im h1", "simp [sq] at h2 h3",
                 *(("norm_num",) if what == "at" else ()), "linarith")
    u = ("  intro v1 h\n"
         f"  have h2 : ({z}) ^ 2 + (({_lit(b0)} : ℝ) : ℂ) * ({z}) + (({_lit(c0)} : ℝ) : ℂ) = 0 := by\n"
         "    apply Complex.ext <;> norm_num [sq]\n"
         "  exact (h _ _ h2).symm.trans (t _ _ h2)")
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("conjugate_linear_coefficient", ("m",), "int", "ℝ",
          "the linear coefficient b of the monic real quadratic with root p + q i: the imaginary part of "
          "z² + b z + c = 0 (question words: monic quadratic with real coefficients has root z, find its linear "
          "coefficient); refs: the root")
def _conjugate_linear(args, value):
    return _conjugate_op(args, value, "b")


@_lean_op("conjugate_constant_coefficient", ("m",), "int", "ℝ",
          "the constant c of the monic real quadratic with root p + q i: the real and imaginary parts of "
          "z² + b z + c = 0 (question words: find its constant coefficient); refs: the root")
def _conjugate_constant(args, value):
    return _conjugate_op(args, value, "c")


@_lean_op("conjugate_value_at", ("m", "n"), "int", "ℝ",
          "P(k) = k² + b k + c for the monic real quadratic with root p + q i: both parts of z² + b z + c = 0 give "
          "b and c (question words: compute its value P(k)); refs: the root, k")
def _conjugate_value_at(args, value):
    return _conjugate_op(args[:1], value, "at", at=args[1].value)


# ---------------------------------------------------------------- recurrence, parameter, moves (12.13-12.15)


def _recurrence(args, value, sign: int) -> LeanBuilt:
    a, d, n = _int_number(args[0]), _int_number(args[1]), _int_number(args[2])
    if d < 0 or n < 0:
        raise LeanOpError("op_arg_type", "the step and the index are written as magnitudes")
    step = sign * d
    want = a + step * n
    _int_value("arithmetic_recurrence", value, want)
    op = "+" if sign > 0 else "-"
    dk = "k" if d == 1 else f"{d} * k"  # a step of 1 is `a + k`, not `a + 1 * k`
    closed = f"{_lit(a)} {op} {dk}"
    binders = (NO_BINDERS.data("u", "ℕ → ℤ").hyp(L.Term(f"u 0 = {_lit(a)}", L.REL))
               .hyp(L.Term(f"∀ k : ℕ, u (k + 1) = u k {op} {d}", L.BINDER)))
    st = L.value_eq(L.Term(f"u {n}", L.APP), value, "ℤ", binders)
    proof = (f"have h3 : ∀ k : ℕ, u k = {closed} := by", "  intro k", "  induction k with", "  | zero => simp [h1]",
             "  | succ k ih => rw [h2, ih]; push_cast; ring", "rw [h3]", "norm_num")
    fn = f"(fun (k : ℕ) => {_lit(a)} {op} {'(k : ℤ)' if d == 1 else f'{d} * (k : ℤ)'})"
    inst = f"{fn} (by norm_num) fun (k : ℕ) => by push_cast; ring"
    u = f"  intro v1 h\n  exact (h {inst}).symm.trans (t {inst})"
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("arithmetic_recurrence_add", ("n", "n", "n"), "int", "ℤ",
          "u_N for u_0 = a, u_{k+1} = u_k + d: the closed form a + d k by induction, then evaluated (question words: "
          "u_0 = a and u_{k+1} = u_k + d, compute u_N); refs: a, d, N")
def _arithmetic_recurrence_add(args, value):
    return _recurrence(args, value, 1)


@_lean_op("arithmetic_recurrence_sub", ("n", "n", "n"), "int", "ℤ",
          "u_N for u_0 = a, u_{k+1} = u_k − d: the closed form a − d k by induction, then evaluated (question words: "
          "u_0 = a and u_{k+1} = u_k − d, compute u_N); refs: a, d, N")
def _arithmetic_recurrence_sub(args, value):
    return _recurrence(args, value, -1)


@_lean_op("parameter_from_root", ("m", "m", "m"), "int", "ℝ",
          "the parameter m that makes t = r a root: substitute r, the set of m is the one solution of a linear "
          "equation (question words: find m so that the equation is satisfied by t = r, for which m does it have "
          "root t = r); refs: the parameter, the equation, the root t = r")
def _parameter_from_root(args, value):
    sp = _sp()
    param = _node(args[0])
    if param.kind != "sym":
        raise LeanOpError("op_arg_type", f"{args[0].ref} {args[0].text!r} is not a parameter letter")
    m = param.text
    eq = _node(args[1])
    rl, rr = _rel(args[2])
    if rl.kind != "sym" or _letters(rr):
        raise LeanOpError("op_arg_type", f"{args[2].ref} {args[2].text!r} is not t = r")
    t = rl.text
    if set(_letters(eq)) != {m, t}:
        raise LeanOpError("op_arg_type", f"{args[1].ref} {args[1].text!r} is not an equation in {m} and {t}")
    sub = _subst(eq, t, rr)
    el, er = sub.args
    ms = sp.Symbol(m)
    expr = sp.expand(_value(el) - _value(er))
    if sp.Poly(expr, ms).degree() != 1:
        raise LeanOpError("op_arg_type", f"{args[1].ref} {args[1].text!r} is not linear in {m}")
    want = sp.solve(expr, ms)[0]
    _int_value("parameter_from_root", value, want)
    st = L.value_singleton(L.set_of(m, "ℝ", _term(sub)), value, "ℝ")
    proof = (f"ext {m}", "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]", "constructor <;> intro h1 <;> linarith")
    return LeanBuilt(st, proof, uniqueness_proof=L._U_SINGLETON)


@_lean_op("least_moves", ("n", "n", "n"), "int", "ℕ",
          "the fewest moves of ±k from a to b: `IsLeast` over the move counts p + q with a + k p − k q = b; the "
          "witness moves one way only, `omega` bounds every other count (question words: moves change x by +k or "
          "−k, minimum number of moves); refs: k, a, b")
def _least_moves(args, value):
    k, a, b = _int_number(args[0]), _int_number(args[1]), _int_number(args[2])
    if k <= 0 or (b - a) % k:
        raise LeanOpError("op_arg_type", f"{b} is not reachable from {a} by steps of ±{k}")
    n = abs(b - a) // k
    _int_value("least_moves", value, n)
    s = L.Term(f"{{v : ℕ | ∃ p q : ℕ, p + q = v ∧ ({_lit(a)} : ℤ) + {k} * p - {k} * q = {_lit(b)}}}", L.ATOM)
    st = L.is_least(s, value, "ℕ")
    up, down = (n, 0) if b >= a else (0, n)
    proof = (f"refine ⟨⟨{up}, {down}, rfl, by norm_num⟩, ?_⟩", "rintro v ⟨p, q, rfl, h1⟩", "omega")
    return LeanBuilt(st, proof)
