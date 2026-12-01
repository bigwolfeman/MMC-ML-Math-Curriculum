"""Arithmetic and counting ops (Spec 03 §3.3, task T-304; design: op-table.md §2.3).

Each emitter is the program a careful engineer writes for the question, from
the typed atoms only (registry.py); the compiler applies the canonical print.

    evaluate, truth, compare, fill_relation, eval_at            a value the question writes
    arith_term, geom_term, geom_sum, arith_series, arith_sum    sequences (6.15)
    slope, percent_change, digit_at                             a stated rule (5.10, 6.21, 4.1)
    decimal_value, to_decimal, decimal_percent_change           decimals printed as decimals (R-9: 3.14, 4, 6.21)
    decimal_eval_at, to_fraction                                a formula's decimal value (5.9.1); decimal -> fraction (4.3)
    decimal_abs_roots                                           two decimal roots on one line (6.12.2, `Line`)
    solve_at                                                    a formula's one unknown at the given values (5.9.3 φ)
    pairs, lattice_paths, subsets_containing, orders_not_first,
    orders_not_adjacent, derangements, at_least_one_fixed,
    catalan, perfect_matchings, tilings_1_2,
    count_divisible_by_any, count_not_divisible                 counting (band 15)

Most ops read the question's numbers (`nN`), not its spans: a number is read
the same whether the question writes it in prose or in a `$...$` span, and the
sequence spans (`$a_{9}$`, `$8, 7, 6, 5, ...$`) are transcriber residue
(subscript, ellipsis). An op whose question writes an expression reads the span
(`evaluate`, `truth`, `compare`, `eval_at`).

A sympy symbol in a compiled program must be a letter the question writes
(L93) or one the lane declares (`declare: letters=k`, S3-CG). The 6.15.2 lanes
declare the summation index `k`, so `arith_series` and `arith_sum` write
`sympy.summation(a1 + (k - 1) * d, (k, 1, n))` (W-LIBFIRST, 2026-11-07); the
other sums run over a Python `range`. `sympy.interpolate` is gone from the
arithmetic ops (W-LIBFIRST): it fitted a polynomial through listed terms to
read one term of a line, where the definition a1 + (n - 1) d is the program.

Where this module departs from op-table.md §2.3 (each with the reason; the
op-table sections carry an `S3-3N:` line):
- `compare` takes two spans (`$42.508$ ? $42.9$`, "Compare $18/32$ and
  $17/77$"); a question that writes the blank inside one span (`$\\frac{3}{19}
  ? 33/74$`) is `fill_relation`, one `Blank` span. The registry has one
  arity per op.
- 6.15.2 has two question shapes: "S_n from a1 + a2 + ... + an" is
  `arith_series(n, a1, a2, an)`; "the sum with a_1, a_m and n" is
  `arith_sum(a1, m, am, n)`. The table mapped both to `arith_sum`, whose
  prototype read only the second.
- `slope` reads the four coordinates as numbers: a pair `(x, y)` is
  transcriber residue (`pair-or-interval`) until the lane declares
  `pairs=tuple`, which `declare:` does not parse yet.
- Not registered from the table: `sympy.Line(...).slope` (the member `.slope`
  is not kept by the API manifest), `sympy.interpolate` (above), `p.index(0)` in
  `orders_not_adjacent` (`.index` is not kept).
- Retired: `power_rule` (6.9.x exponent rules, S3-CG). No library call applies an
  exponent rule to a numeric base and keeps the power, so its programs did the
  rule by hand in the exponent (`sympy.Pow(3, 2 + 6, evaluate=False)`) or read
  it back from the value (`sympy.multiplicity`); the 6.9.x power lanes have no
  Python lane since W-LIBFIRST (2026-11-07, DESIGN-GUIDE N-171).
"""
from __future__ import annotations

import ast
import decimal
import math
import random
from decimal import Decimal

import sympy

from olympiad_data.core.text_norm import RENDER_MINUS as _MINUS  # the one U+2212 definition
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.ops.registry import (
    Emitter,
    NotApplicable,
    Op,
    Prog,
    T,
    register,
)


# ---------------------------------------------------------------- shared helpers


def _fraction_print(a: R.Arg) -> str:
    """The int/Fraction print of an argument (STYLE §4.3: a program without
    sympy uses int and Fraction); not applicable when the span needs sympy (a
    letter, a root, a log, pi)."""
    try:
        return a.atom.python("fraction")
    except TR.StyleError as exc:
        raise NotApplicable(str(exc)) from None


def _int(a: R.Arg) -> int:
    """The integer value of a number argument."""
    v = a.atom.value
    if not v.is_Integer:
        raise NotApplicable(f"{a.atom.text!r} is not an integer")
    return int(v)


def _s(n: int) -> str:
    """An integer as a question writes it (U+2212 minus)."""
    return f"{_MINUS}{abs(n)}" if n < 0 else str(n)


def _thousands(n: int) -> str:
    """An integer with thousands commas and U+2212 minus, as the generators print it."""
    return f"{_MINUS}{abs(n):,}" if n < 0 else f"{n:,}"


# ---------------------------------------------------------------- evaluate


def _eval_fraction(e) -> Prog:
    return Prog((), fold_signs(_fraction_print(e)))


def _negate_leading(node: ast.expr) -> ast.expr | None:
    """`node` without the minus of its leading factor (`-3 * 2` -> `3 * 2`,
    `-616` -> `616`), or None when the leading factor carries no minus."""
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return node.operand
    if isinstance(node, ast.Constant) and isinstance(node.value, int) and not isinstance(node.value, bool) and node.value < 0:
        return ast.Constant(-node.value)
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Mult, ast.Div, ast.FloorDiv, ast.Mod)):
        left = _negate_leading(node.left)
        return None if left is None else ast.BinOp(left=left, op=node.op, right=node.right)
    return None


class _FoldSigns(ast.NodeTransformer):
    """`a + -b` -> `a - b`, `a - -b * c` -> `a + b * c`, `-(-b)` -> `b`, bottom up."""

    def visit_BinOp(self, node: ast.BinOp) -> ast.expr:
        self.generic_visit(node)
        if isinstance(node.op, (ast.Add, ast.Sub)):
            right = _negate_leading(node.right)
            if right is not None:
                return ast.BinOp(left=node.left, op=ast.Sub() if isinstance(node.op, ast.Add) else ast.Add(), right=right)
        return node

    def visit_UnaryOp(self, node: ast.UnaryOp) -> ast.expr:
        self.generic_visit(node)
        if isinstance(node.op, ast.USub) and isinstance(node.operand, ast.UnaryOp) and isinstance(node.operand.op, ast.USub):
            return node.operand.operand
        return node


def fold_signs(src: str) -> str:
    """An expression with every double sign folded (`Fraction(25, 6) + -616` ->
    `Fraction(25, 6) - 616`). A question that writes `a + (−b)` states the
    value a − b; the canonical print drops the parentheses, and no careful
    engineer writes `+ -b` (DESIGN-GUIDE N-38). Exact: a + (−b) = a − b."""
    tree = ast.parse(src, mode="eval")
    return R.expr(ast.unparse(ast.fix_missing_locations(_FoldSigns().visit(tree))))


def _has_fraction_print(a: R.Arg) -> bool:
    """Whether the span has an int/Fraction print (no letter, root, log or constant in it)."""
    try:
        a.atom.python("fraction")
    except TR.StyleError:
        return False
    return True


def _eval_sympy(e) -> Prog:
    if _has_fraction_print(e) and e.atom.python("fraction") == e.py:
        raise NotApplicable("the span holds no exact non-integer number: the sympy print is the int program itself")
    return Prog((), fold_signs(e.py))


_OPS = ("+", "−", "×", "÷")


def _operand(rng: random.Random, kind: int) -> str:
    if kind == 0:
        return _s(rng.randint(-999, 999))
    if kind == 1:
        return f"{rng.randint(0, 99)}.{rng.randint(1, 999)}"
    if kind == 2:
        return f"\\frac{{{rng.randint(1, 30)}}}{{{rng.randint(2, 40)}}}"
    return f"{rng.randint(1, 40)}/{rng.randint(2, 50)}"


def _evaluate_parity(rng: random.Random) -> tuple:
    k = rng.randrange(5)
    if k == 4:  # a combination of like terms (sympy only)
        v = rng.choice("xyztab")
        a, b = rng.randint(2, 30), rng.randint(2, 30)
        span = f"{a}{v} {rng.choice(['+', _MINUS])} {b}{v} + {rng.randint(1, 50)}"
    else:
        kinds = [k, rng.randrange(4)]
        a, b = _operand(rng, kinds[0]), _operand(rng, kinds[1])
        op = rng.choice(_OPS)
        if op == "÷" and b.lstrip(_MINUS) in {"0", "0.0"}:
            b = "7"
        if b.startswith(_MINUS):
            b = f"({b})"
        span = f"{a} {op} {b}"
        if rng.random() < 0.3:
            span = f"({span}) × {_operand(rng, 0).replace(_MINUS, '')}"
    return f"{rng.choice(['Work out', 'Evaluate', 'Compute'])} ${span}$?", "evaluate(m1)"


@register
def evaluate() -> Op:
    return Op(
        name="evaluate",
        params=(("e", T("Expr")),),
        result_type=T("Expr"),
        python_emitters=(Emitter("int/Fraction", _eval_fraction), Emitter("sympy numbers", _eval_sympy)),
        comparator="expr",
        why="the exact value of the expression the question writes (`compute`, `evaluate`, `work out`); "
            "sympy's automatic evaluation does the combining a question calls `simplify` (like terms, "
            "radicals, logs of powers)",
        words=("compute", "evaluate", "work out", "simplify"),
        parity=_evaluate_parity,
        reference=lambda e: str(e.atom.value),
        module="arith",
    )


# ---------------------------------------------------------------- truth


def _truth_relation(r) -> Prog:
    node = r.node
    if node.kind != "rel" or R.letters(node):
        raise NotApplicable("not a relation between numbers")
    return Prog((), _fraction_print(r))


def _truth_parity(rng: random.Random) -> tuple:
    a = rng.randint(-10 ** rng.randint(1, 8), 10 ** rng.randint(1, 8))
    b = a if rng.random() < 0.2 else rng.randint(-10 ** 6, 10 ** 6)
    rel = rng.choice(["<", ">", "\\gt", "\\lt", "=", "=="])
    return f"{rng.choice(['True or false:', 'Is', ''])} ${_thousands(a)} {rel} {_thousands(b)}$?", "truth(m1)"


@register
def truth() -> Op:
    return Op(
        name="truth",
        params=(("r", T("Any")),),
        result_type=T("Expr"),
        python_emitters=(Emitter("the relation itself", _truth_relation),),
        comparator="expr",
        why="a numeric relation or equality evaluates to True or False (`true or false`, `is it true`); the response is "
            "Python's own answer and the lane's `read:` maps the DSL's 1/0 to it (N-29). One shape: any "
            "second program adds a call that does nothing (N-5)",
        words=("true or false", "is it true"),
        parity=_truth_parity,
        reference=lambda r: str(bool(r.atom.value)),
        module="arith",
    )


# ---------------------------------------------------------------- compare, relation, fill_relation
#
# 4.9.x answers the sign alone (`<`); 3.12 and 3.15.4 answer the relation with
# both operands (`18/32 > 17/77`). The comparator refuses a `read:` line that
# drops a capture (that part of the guess would not be compared), so those
# lanes print the record (x, sign, y). The record's numbers are sympy numbers:
# `Fraction` prints its repr inside a tuple (`(Fraction(3, 19), '<', ...)`,
# N-30), a sympy Rational prints `3/19`.

_SIGN = "'<' if {x} < {y} else '>' if {x} > {y} else '='"


def _bind_pair(x_src: str, y_src: str) -> tuple:
    """The statements that bind the two operands (each is read three times, L28) and their names."""
    x, y = R.fresh((), "x", "y")
    return (f"{x} = {x_src}", f"{y} = {y_src}"), x, y


def _compare(a, b) -> Prog:
    lines, x, y = _bind_pair(_fraction_print(a), _fraction_print(b))
    return Prog(lines, _SIGN.format(x=x, y=y))


def _relation(a, b) -> Prog:
    lines, x, y = _bind_pair(fold_signs(a.py), fold_signs(b.py))
    return Prog(lines, f"({x}, {_SIGN.format(x=x, y=y)}, {y})")


def _fill_relation(blank) -> Prog:
    left, right = blank.atom.parts
    lines, x, y = _bind_pair(fold_signs(left.python()), fold_signs(right.python()))
    return Prog(lines, f"({x}, {_SIGN.format(x=x, y=y)}, {y})")


def _sign_of(u, v) -> str:
    return "<" if u < v else ">" if u > v else "="


def _decimal(rng: random.Random) -> str:
    return f"{rng.randint(0, 99)}.{rng.randint(0, 999):0{rng.randint(1, 3)}d}"


def _fraction_text(rng: random.Random, negative: bool) -> str:
    p, q = rng.randint(1, 60), rng.randint(2, 80)
    body = rng.choice([f"{p}/{q}", f"\\frac{{{p}}}{{{q}}}"])
    return f"(-{body})" if negative else body


def _compare_parity(rng: random.Random) -> R.Case:
    a = _decimal(rng)
    b = a if rng.random() < 0.25 else _decimal(rng)
    lead = rng.choice(["", "True or false: ", "Is ", "Evaluate "])
    return R.Case(f"{lead}${a}$ ? ${b}$", "compare(m1, m2)")


def _relation_parity(rng: random.Random) -> R.Case:
    a, b = _fraction_text(rng, rng.random() < 0.3), _fraction_text(rng, rng.random() < 0.3)
    lead = rng.choice(["Compare ${}$ and ${}$.", "Order ${}$ and ${}$.", "Which relation holds between ${}$ and ${}$?"])
    return R.Case(lead.format(a, b), "relation(m1, m2)")


def _fill_relation_parity(rng: random.Random) -> R.Case:
    a, b = _fraction_text(rng, rng.random() < 0.3), _fraction_text(rng, rng.random() < 0.3)
    return R.Case(f"Fill in the relation: ${a} ? {b}$.", "fill_relation(m1)")


_COMPARE_WHY = ("the relation sign between two exact numbers (`compare`, `order`, `which relation holds`, the `?` to "
                "fill). The conditional is not N-11: the answer is one of three signs, Python has no three-way compare, "
                "and both comparisons run at run time")


@register
def compare() -> Op:
    return Op(
        name="compare",
        params=(("a", T("Expr")), ("b", T("Expr"))),
        result_type=T("Label"),
        python_emitters=(Emitter("conditional over <, >", _compare),),
        comparator="label",
        why=_COMPARE_WHY + "; the sign alone (4.9.x). One shape: `sympy.sign` prints -1/0/1, another answer",
        words=("compare", "order", "which relation holds", "?"),
        parity=_compare_parity,
        reference=lambda a, b: _sign_of(a.atom.value, b.atom.value),
        module="arith",
    )


def _record_reference(x, y) -> str:
    return f"({sympy.Rational(x)}, '{_sign_of(x, y)}', {sympy.Rational(y)})"


@register
def relation() -> Op:
    return Op(
        name="relation",
        params=(("a", T("Expr")), ("b", T("Expr"))),
        result_type=T("Tuple[Expr, Label, Expr]"),
        python_emitters=(Emitter("record (x, sign, y) of sympy numbers", _relation),),
        comparator="record",
        why=_COMPARE_WHY + "; the relation with both operands, as the 3.12 and 3.15.4 answers state it",
        words=("compare", "order", "which relation holds"),
        parity=_relation_parity,
        reference=lambda a, b: _record_reference(a.atom.value, b.atom.value),
        module="arith",
    )


@register
def fill_relation() -> Op:
    return Op(
        name="fill_relation",
        params=(("blank", T("Blank")),),
        result_type=T("Tuple[Expr, Label, Expr]"),
        python_emitters=(Emitter("record (x, sign, y) of sympy numbers", _fill_relation),),
        comparator="record",
        why="`fill in the relation` of a blank the question writes inside one span (`$a ? b$`): " + _COMPARE_WHY,
        words=("fill in the relation", "?"),
        parity=_fill_relation_parity,
        reference=lambda b: _record_reference(*[p.value for p in b.atom.parts]),
        module="arith",
    )


# ---------------------------------------------------------------- eval_at


def number_node(n: TR.Number) -> TR.Node:
    """The parse node of a question number, its sign included (a `Number` atom has no node)."""
    node = TR.Node("dec" if "." in n.merged else "int", (), n.merged)
    return TR.Node("neg", (node,)) if n.negative else node


def substitute(node: TR.Node, env: dict) -> TR.Node:
    """`node` with every letter in `env` replaced by its value (a node, or a
    `Number` atom); the printer parenthesizes as Python needs (`(-3) ** 2`)."""
    if node.kind == "sym" and node.text in env:
        v = env[node.text]
        return number_node(v) if isinstance(v, TR.Number) else v
    if not node.args:
        return node
    return TR.Node(node.kind, tuple(substitute(a, env) if isinstance(a, TR.Node) else a for a in node.args),
                   node.text, node.paren)


_KEYS = frozenset({"sym", "sqrt"})


def _items(n: TR.Node) -> tuple:
    return n.args if n.kind in {"list", "tuple"} else (n,)




def _assignments(at: R.Arg) -> list:
    """[(key node, value node)] of `x = 7`, `ρ = 999, η = 100` or `r = 99, √3 = 1.73` (a root the question
    gives a value for). The transcriber leaves `π = 3.14` as residue (`constant-assigned`)."""
    out = []
    for m in _items(at.node):
        if m.kind != "rel" or m.text != "=" or m.args[0].kind not in _KEYS or R.letters(m.args[1]):
            raise NotApplicable("the values are not `name = number` assignments")
        out.append((m.args[0], m.args[1]))
    if len({R.src(k) for k, _ in out}) != len(out):
        raise NotApplicable("a name is assigned twice")
    return out


def _definition(f: R.Arg) -> tuple:
    """(function name, parameter letters, body node) of `h(n) = 2n − 6` or `g(y, z) = ...`."""
    n = f.node
    if n.kind != "rel" or n.text != "=" or n.args[0].kind != "call":
        raise NotApplicable("not a function definition `f(x) = ...`")
    lhs, body = n.args
    if not lhs.args or any(a.kind != "sym" for a in lhs.args) or len({a.text for a in lhs.args}) != len(lhs.args):
        raise NotApplicable("the parameters are not distinct letters")
    return lhs.text, [a.text for a in lhs.args], body


def _formula(f: R.Arg) -> TR.Node:
    """The expression to evaluate: the span itself, or the right side of `p = ρη` (a letter defined by a formula)."""
    n = f.node
    if n.kind == "rel":
        if n.text != "=" or n.args[0].kind != "sym":
            raise NotApplicable("the formula is not `letter = expression`")
        return n.args[1]
    if n.kind in {"list", "tuple", "call", "piecewise", "chain", "cong", "reduce", "divides", "blank"}:
        raise NotApplicable(f"the first span is a {n.kind}, not an expression")
    return n


def _binding(f: R.Arg, at: R.Arg) -> tuple:
    """(expression node, [(key node, value node)]) for every shape eval_at reads:
    an expression or formula with assignments; a function definition with a
    call (`h(5)`) or an assignment of its parameters (`at $k=9$`)."""
    if f.node.kind == "rel" and f.node.args[0].kind == "call":
        name, params, body = _definition(f)
        if at.node.kind == "call":
            call = at.node
            if call.text != name or len(call.args) != len(params) or any(R.letters(a) for a in call.args):
                raise NotApplicable("the call is not the defined function at numbers")
            return body, [(TR.Node("sym", (), p), a) for p, a in zip(params, call.args)]
        pairs = _assignments(at)
        if sorted(R.src(k) for k, _ in pairs) != sorted(params):
            raise NotApplicable("the assignments are not the function's parameters")
        return body, pairs
    expr = _formula(f)
    pairs = _assignments(at)
    for k, _ in pairs:
        if k.kind == "sym" and k.text not in R.letters(expr):
            raise NotApplicable(f"the assigned letter {k.text} is not in the expression")
    return expr, pairs


def _at_subs(f, at) -> Prog:
    expr, pairs = _binding(f, at)
    if len(pairs) == 1:
        (k, v), = pairs
        return Prog((), R.expr(f"({R.src(expr)}).subs({R.src(k)}, {R.src(v)})"))
    table = ", ".join(f"{R.src(k)}: {R.src(v)}" for k, v in pairs)
    return Prog((), R.expr(f"({R.src(expr)}).subs({{{table}}})"))


def _at_inline(f, at) -> Prog:
    expr, pairs = _binding(f, at)
    if expr.kind == "piecewise":
        raise NotApplicable("a piecewise body has no inline Python expression")
    if any(k.kind != "sym" for k, _ in pairs):
        raise NotApplicable("a root's stated value is substituted with subs, not written in")
    if set(R.letters(expr)) - {k.text for k, _ in pairs}:
        raise NotApplicable("a letter keeps no value: nothing to write in for it")
    if any(R.value(v) == 0 for _, v in pairs):
        raise NotApplicable("a letter's value is 0: written in, `3 * 0` no longer depends on its coefficient (N-45); "
                            "subs writes the substitution")
    node = substitute(expr, {k.text: v for k, v in pairs})
    try:
        text = TR.python_of(node, "fraction")
    except TR.StyleError:  # a root, log or constant: the sympy print of the same substituted expression
        text = TR.python_of(node, "sympy")
    return Prog((), fold_signs(text))


def _at_lambda(f, at) -> Prog:
    if not (f.node.kind == "rel" and f.node.args[0].kind == "call"):
        raise NotApplicable("no function notation in the question")
    _, params, body = _definition(f)
    _, pairs = _binding(f, at)
    values = {k.text: v for k, v in pairs}
    ps = params[0] if len(params) == 1 else "(" + ", ".join(params) + ")"
    args = ", ".join(R.src(values[p]) for p in params)
    return Prog((), R.expr(f"sympy.Lambda({ps}, {R.src(body)})({args})"))


def _eval_at_reference(f, at) -> str:
    expr, pairs = _binding(f, at)
    return str(R.value(expr).subs({R.value(k): R.value(v) for k, v in pairs}))


def _joined(*ats) -> R.Arg:
    """One assignment argument from several spans (`for $l=18,271$, $w=100$, $h=241$`)."""
    node = TR.Node("list", tuple(m for a in ats for m in _items(a.node)))
    return R.Arg(T("Any"), None, _Joined(node), None)


class _Joined:
    """The atom of `_joined`: a parse node and nothing else."""

    def __init__(self, node: TR.Node) -> None:
        self.node = node


def _three(build):
    def emit(f, a, b, c):
        return build(f, _joined(a, b, c))
    return emit


def _eval_at3_parity(rng: random.Random) -> R.Case:
    a, b, c = rng.sample("lwhxyz", 3)
    form = rng.choice([f"{a}{b} + {c}", f"{a} + {b}{c}", f"{a}{b}{c}", f"({a} + {b}){c}"])
    return R.Case(f"Evaluate $V = {form}$ for ${a}={rng.randint(1, 99999):,}$, ${b}={rng.randint(1, 999)}$, "
                  f"${c}={rng.randint(1, 999)}$.", "eval_at3(m1, m2, m3, m4)")


_LET = "xyzwnmtkabpqr"


def _poly_span(rng: random.Random, v: str) -> str:
    a, b, c = rng.randint(-20, 20) or 1, rng.randint(-99, 99), rng.randint(-500, 500)
    s = ("" if a == 1 else _MINUS if a == -1 else _s(a)) + f"{v}^2"
    if b:
        s += f" {'+' if b > 0 else _MINUS} {abs(b) if abs(b) != 1 else ''}{v}"
    if c:
        s += f" {'+' if c > 0 else _MINUS} {abs(c)}"
    return s


def _eval_at_parity(rng: random.Random) -> R.Case:
    k = rng.randrange(4)
    if k == 0:
        v = rng.choice(_LET)
        return R.Case(f"Evaluate ${_poly_span(rng, v)}$, ${v} = {_s(rng.randint(-99, 99))}$?", "eval_at(m1, m2)")
    if k == 1:
        a, b, c = rng.sample("ρηλUvbghsCDGL", 3)
        form = rng.choice([f"{a} = {b}{c}", f"{a} = (1/2){b}{c}", f"{a} = 2{b} + 2{c}", f"{a} = {b}/{c}"])
        return R.Case(f"Work out ${form}$, ${b} = {rng.randint(1, 999)}, {c} = {rng.randint(1, 999)}$?", "eval_at(m1, m2)")
    fn, v = rng.choice("fgh"), rng.choice("xtnk")
    if k == 2:
        return R.Case(f"Evaluate ${fn}({v}) = {_poly_span(rng, v)}$, ${fn}({_s(rng.randint(-30, 30))})$?", "eval_at(m1, m2)",
                      declare="functions=all")
    return R.Case(f"Evaluate ${fn}({v}) = {_poly_span(rng, v)}$ at ${v}={rng.randint(0, 999)}$.", "eval_at(m1, m2)",
                  declare="functions=all")


@register
def eval_at3() -> Op:
    return Op(
        name="eval_at3",
        params=(("f", T("Any")), ("a", T("Any")), ("b", T("Any")), ("c", T("Any"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("subs", _three(_at_subs)), Emitter("inline substitution", _three(_at_inline))),
        comparator="expr",
        why="`evaluate` a formula at values the question gives in three spans (`for $l=…$, $w=…$, $h=…$`): eval_at "
            "with its assignments joined. A separate op because the registry fixes an op's arity",
        words=("evaluate",),
        parity=_eval_at3_parity,
        reference=lambda f, a, b, c: _eval_at_reference(f, _joined(a, b, c)),
        module="arith",
    )


@register
def eval_at() -> Op:
    return Op(
        name="eval_at",
        params=(("f", T("Any")), ("at", T("Any"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("subs", _at_subs), Emitter("inline substitution", _at_inline),
                         Emitter("sympy.Lambda", _at_lambda)),
        comparator="expr",
        why="the value of an expression, formula or function at the values the question gives (`evaluate` at "
            "`x = 7`, `work out` `h(5)`, a formula with its letters' values); Lambda only where the "
            "question writes function notation",
        words=("evaluate", "work out"),
        parity=_eval_at_parity,
        reference=_eval_at_reference,
        module="arith",
    )


# ---------------------------------------------------------------- sequences (6.15)


def _terms_consumed(*args) -> tuple:
    return tuple(a.atom.merged for a in args)


# The later listed terms of a sequence the question writes `t1, t2, t3, t4, ...`: t1 and t2 fix an arithmetic or
# geometric sequence, and the emitter's guard (`_check_arith`, `_check_geom`) refuses a draw whose t3 or t4 breaks
# it, so an emitter that builds from t1 and t2 may leave them out (`Op.determined`, L30).
_LATER_TERMS = (("t3", "the third listed term: t1 and t2 fix the sequence, and the guard refuses a t3 off it"),
                ("t4", "the fourth listed term: t1 and t2 fix the sequence, and the guard refuses a t4 off it"))


def _arith_term_definition(n, t1, t2, t3, t4) -> Prog:
    d = R.sub(t2.py, t1.py)
    return Prog((), R.plus(t1.py, f"({n.py} - 1) * ({d})"), consumed=_terms_consumed(t3, t4))


def _check_arith(t1, t2, t3, t4) -> None:
    v = [a.atom.value for a in (t1, t2, t3, t4)]
    if len({v[i + 1] - v[i] for i in range(3)}) != 1:
        raise NotApplicable("the listed terms are not arithmetic")


def _arith_term_reference(n, t1, t2, t3, t4) -> str:
    return str(t1.atom.value + (n.atom.value - 1) * (t2.atom.value - t1.atom.value))


def _seq_text(terms: list, sep: str) -> str:
    return sep.join(_thousands(t) for t in terms)


def _arith_term_parity(rng: random.Random) -> tuple:
    a, d, n = rng.randint(-50, 50), rng.randint(-20, 20), rng.randint(5, 99)
    terms = [a + i * d for i in range(4)]
    verb = rng.choice([f"Compute $a_{{{n}}}$ from", f"Find $a_{{{n}}}$ for", f"Determine $a_{{{n}}}$ using"])
    return f"{verb} ${_seq_text(terms, ', ')}, ...$.", "arith_term(n1, n2, n3, n4, n5)"


def _guard(check, build):
    def emit(*args):
        check(*args[1:])
        return build(*args)
    return emit


@register
def arith_term() -> Op:
    return Op(
        name="arith_term",
        params=(("n", T("Int")), ("t1", T("Int")), ("t2", T("Int")), ("t3", T("Int")), ("t4", T("Int"))),
        result_type=T("Int"),
        python_emitters=(Emitter("a1 + (n - 1) d", _guard(_check_arith, _arith_term_definition)),),
        comparator="int",
        why="the n-th term `a_n` of an arithmetic sequence given `from` its first terms: the definition "
            "a1 + (n - 1) d (the later terms are then declared, not parked, N-32)",
        words=("a_n", "from"),
        parity=_arith_term_parity,
        reference=_arith_term_reference,
        module="arith",
        determined=_LATER_TERMS,
    )


def _check_geom(t1, t2, t3, t4) -> None:
    v = [a.atom.value for a in (t1, t2, t3, t4)]
    if 0 in v or len({v[i + 1] / v[i] for i in range(3)}) != 1:
        raise NotApplicable("the listed terms are not geometric")


def _geom_term(ctor: str):
    def build(n, t1, t2, t3, t4) -> Prog:
        return Prog((), R.expr(f"{t1.py} * {ctor}({t2.py}, {t1.py}) ** ({n.py} - 1)"), consumed=_terms_consumed(t3, t4))
    return build


def _geom_term_reference(n, t1, t2, t3, t4) -> str:
    return str(t1.atom.value * (t2.atom.value / t1.atom.value) ** (n.atom.value - 1))


def _geom_terms(rng: random.Random) -> list:
    r = rng.choice([-3, -2, 2, 3, 5, 10, 1] + ([4] if rng.random() < 0.3 else []))
    # `1, 1, 1, 1, ...` (a = 1, r = 1) is no real draw (6.15.3 seeds 1-400 have none): every step of a1 * r ** (n - 1)
    # is a no-op there, so the N-45 fold drops n and no emitter applies (S3-CG, OPS_PARITY_N=1000 at HEAD 0563071)
    a = rng.choice([k for k in range(-12, 13) if k and not (k == 1 and r == 1)])
    return [a * r ** i for i in range(4)]


def _geom_term_parity(rng: random.Random) -> tuple:
    n = rng.randint(2, 12)
    verb = rng.choice([f"Compute $a_{{{n}}}$ from", f"Find $a_{{{n}}}$ for", f"Return $a_{{{n}}}$ for"])
    return f"{verb} ${_seq_text(_geom_terms(rng), ', ')}, ...$.", "geom_term(n1, n2, n3, n4, n5)"


@register
def geom_term() -> Op:
    return Op(
        name="geom_term",
        params=(("n", T("Int")), ("t1", T("Int")), ("t2", T("Int")), ("t3", T("Int")), ("t4", T("Int"))),
        result_type=T("Rational"),
        python_emitters=(Emitter("a1 * r ** (n - 1), Fraction", _guard(_check_geom, _geom_term("Fraction"))),
                         Emitter("a1 * r ** (n - 1), sympy", _guard(_check_geom, _geom_term("sympy.Rational")))),
        comparator="rational",
        why="the n-th term `a_n` of a geometric sequence given `from` its first terms: the first term times "
            "the ratio t2/t1 to the power n - 1",
        words=("a_n", "from"),
        parity=_geom_term_parity,
        reference=_geom_term_reference,
        module="arith",
        determined=_LATER_TERMS,
    )


def _geom_sum(ctor: str):
    def build(n, t1, t2, t3, t4) -> Prog:
        return Prog((), R.expr(f"sum({t1.py} * {ctor}({t2.py}, {t1.py}) ** k for k in range({n.py}))"),
                    consumed=_terms_consumed(t3, t4))
    return build


def _geom_sum_reference(n, t1, t2, t3, t4) -> str:
    a, r = t1.atom.value, t2.atom.value / t1.atom.value
    return str(sum(a * r ** k for k in range(int(n.atom.value))))


def _geom_sum_parity(rng: random.Random) -> tuple:
    n = rng.randint(1, 12)
    verb = rng.choice([f"Compute $S_{{{n}}}$ from", f"Return $S_{{{n}}}$ for", f"Determine the first {n}-term sum of"])
    return f"{verb} ${_seq_text(_geom_terms(rng), ' + ')} + ...$.", "geom_sum(n1, n2, n3, n4, n5)"


@register
def geom_sum() -> Op:
    return Op(
        name="geom_sum",
        params=(("n", T("Int")), ("t1", T("Int")), ("t2", T("Int")), ("t3", T("Int")), ("t4", T("Int"))),
        result_type=T("Rational"),
        python_emitters=(Emitter("sum over range(n), Fraction", _guard(_check_geom, _geom_sum("Fraction"))),
                         Emitter("sum over range(n), sympy", _guard(_check_geom, _geom_sum("sympy.Rational")))),
        comparator="rational",
        why="`S_n`, the `sum` of the first n terms of a geometric sequence given by its first terms, term by "
            "term (a hand closed form fails at ratio 1, and `sympy.summation` needs an index symbol the "
            "question does not write, L93)",
        words=("S_n", "sum"),
        parity=_geom_sum_parity,
        reference=_geom_sum_reference,
        module="arith",
        determined=_LATER_TERMS,
    )


def _series_range(n, a1, a2, an, k) -> Prog:
    if a1.atom.value == a2.atom.value:
        raise NotApplicable("a constant series has step 0, which `range` refuses")
    d = R.fresh((), "d")[0]
    return Prog((f"{d} = {R.sub(a2.py, a1.py)}",), R.expr(f"sum(range({a1.py}, {R.plus(an.py, d)}, {d}))"),
                consumed=(n.atom.merged,))


def _series_summation(n, a1, a2, an, k) -> Prog:
    """`sympy.summation` of the term a1 + (k - 1) d over k = 1..n, k the lane's declared index letter."""
    d = R.sub(a2.py, a1.py)
    term = R.plus(a1.py, f"({k.py} - 1) * ({d})")
    return Prog((), R.expr(f"sympy.summation({term}, ({k.py}, 1, {n.py}))"), consumed=(an.atom.merged,))


def _series_terms(n, a1, a2, an, k) -> Prog:
    d = R.sub(a2.py, a1.py)
    return Prog((), R.expr(f"sum({R.plus(a1.py, f'k * ({d})')} for k in range({n.py}))"), consumed=(an.atom.merged,))


def _check_series(n, a1, a2, an) -> None:
    v = [a.atom.value for a in (n, a1, a2, an)]
    if v[0] < 2 or v[1] + (v[0] - 1) * (v[2] - v[1]) != v[3]:
        raise NotApplicable("the last term is not the n-th term of the arithmetic series")


def _series_reference(n, a1, a2, an) -> str:
    return str(n.atom.value * (a1.atom.value + an.atom.value) / 2)


def _series_parity(rng: random.Random) -> R.Case:
    a, d, n = rng.randint(-30, 30), rng.randint(-15, 15), rng.randint(2, 99)
    terms = f"{_thousands(a)} + {_thousands(a + d)} + ... + {_thousands(a + (n - 1) * d)}"
    verb = rng.choice([f"Compute $S_{{{n}}}$ from", f"Return $S_{{{n}}}$ for", f"Determine the first {n}-term sum of"])
    return R.Case(f"{verb} ${terms}$.", "arith_series(n1, n2, n3, n4)", declare="letters=k")


def _checked(build):
    def emit(n, a1, a2, an, k):
        _check_series(n, a1, a2, an)
        return build(n, a1, a2, an, k)
    return emit


@register
def arith_series() -> Op:
    return Op(
        name="arith_series",
        params=(("n", T("Int")), ("a1", T("Int")), ("a2", T("Int")), ("an", T("Int"))),
        result_type=T("Int"),
        python_emitters=(Emitter("sum(range(a1, an + d, d))", _checked(_series_range)),
                         Emitter("sympy.summation(a1 + (k - 1) d, (k, 1, n))", _checked(_series_summation)),
                         Emitter("sum of a1 + k d over range(n)", _checked(_series_terms))),
        comparator="int",
        why="`S_n`, the `sum` of an arithmetic series the question writes as a1 + a2 + ... + an: the terms "
            "themselves (a range from a1 to an), their sum by `sympy.summation` over the lane's declared index k, "
            "or n terms a1 + k d",
        words=("S_n", "sum"),
        parity=_series_parity,
        reference=_series_reference,
        module="arith",
        determined=(("n", "the term count: a1, a2 and an fix it, n = (an − a1)/(a2 − a1) + 1 (`_check_series` refuses "
                          "another n)"),
                    ("an", "the last term: a1, a2 and n fix it, an = a1 + (n − 1)(a2 − a1) (`_check_series` refuses "
                           "another an)")),
        fresh=("k",),
    )


def _sum_step_text(a1, m, am) -> str:
    return f"sympy.Rational({R.sub(am.py, a1.py)}, {m.py} - 1)"


def _sum_summation(a1, m, am, n, k) -> Prog:
    """`sympy.summation` of a1 + (k - 1) d over k = 1..n, d = (a_m - a_1)/(m - 1), k the lane's declared index."""
    term = R.plus(a1.py, f"({k.py} - 1) * {_sum_step_text(a1, m, am)}")
    return Prog((), R.expr(f"sympy.summation({term}, ({k.py}, 1, {n.py}))"))


def _sum_step(a1, m, am, n, k) -> Prog:
    return Prog((), R.expr(f"sum({R.plus(a1.py, f'k * {_sum_step_text(a1, m, am)}')} for k in range({n.py}))"))


def _check_sum(a1, m, am, n) -> None:
    if m.atom.value < 2 or n.atom.value < 1:
        raise NotApplicable("the later term is not a_m with m >= 2")


def _sum_reference(a1, m, am, n) -> str:
    a, d, k = a1.atom.value, (am.atom.value - a1.atom.value) / (m.atom.value - 1), n.atom.value
    return str(sum(a + i * d for i in range(int(k))))


def _sum_parity(rng: random.Random) -> R.Case:
    a, d, m = rng.randint(-30, 30), rng.randint(-15, 15), rng.randint(2, 40)
    n = m if rng.random() < 0.7 else rng.randint(1, 40)
    if rng.random() < 0.5:
        return R.Case(f"Compute the arithmetic sum with $a_1={_s(a)}$, $a_{{{m}}}={_s(a + (m - 1) * d)}$, $n={n}$.",
                      "arith_sum(n2, n3, n4, n5)", wording="1", declare="letters=k")
    return R.Case(f"Find $S_{{{m}}}$ if $a_1={_s(a)}$ and $a_{{{m}}}={_s(a + (m - 1) * d)}$.",
                  "arith_sum(n3, n4, n5, n1)", wording="1", declare="letters=k")


def _sum_checked(build):
    def emit(a1, m, am, n, k):
        _check_sum(a1, m, am, n)
        return build(a1, m, am, n, k)
    return emit


@register
def arith_sum() -> Op:
    return Op(
        name="arith_sum",
        params=(("a1", T("Int")), ("m", T("Int")), ("am", T("Int")), ("n", T("Int"))),
        result_type=T("Rational"),
        python_emitters=(Emitter("sympy.summation(a1 + (k - 1) d, (k, 1, n))", _sum_checked(_sum_summation)),
                         Emitter("d from a_1 and a_m, then n terms", _sum_checked(_sum_step))),
        comparator="int",
        why="the `arithmetic sum` of n terms given its first term `a_1` and a later term a_m: the step "
            "d = (a_m - a_1)/(m - 1), then `sympy.summation` of a1 + (k - 1) d over the lane's declared index k, "
            "or n terms added",
        words=("arithmetic sum", "a_1"),
        parity=_sum_parity,
        reference=_sum_reference,
        module="arith",
        fresh=("k",),
    )


# ---------------------------------------------------------------- slope, percent_change, digit_at


def _slope(ctor: str):
    def build(x1, y1, x2, y2) -> Prog:
        if x1.atom.value == x2.atom.value:
            raise NotApplicable("a vertical line has no slope")
        return Prog((), f"{ctor}({R.sub(y2.py, y1.py)}, {R.sub(x2.py, x1.py)})")
    return build


def _slope_parity(rng: random.Random) -> tuple:
    x1, y1, x2, y2 = (rng.randint(-30, 30) for _ in range(4))
    if x1 == x2:
        x2 += 1
    p, q = f"$({_s(x1)}, {_s(y1)})$", f"$({_s(x2)}, {_s(y2)})$"
    verb = rng.choice([f"Determine the rate of change from {p} with {q}?", f"Find the slope determined by {p} and {q}?"])
    return verb, "slope(n1, n2, n3, n4)"


@register
def slope() -> Op:
    return Op(
        name="slope",
        params=(("x1", T("Int")), ("y1", T("Int")), ("x2", T("Int")), ("y2", T("Int"))),
        result_type=T("Rational"),
        python_emitters=(Emitter("rise over run, Fraction", _slope("Fraction")),
                         Emitter("rise over run, sympy", _slope("sympy.Rational"))),
        comparator="rational",
        why="the `slope` (`rate of change`) of the line through two points: rise over run, exact. "
            "`sympy.Line(...).slope` is not registered: the manifest does not keep `.slope`",
        words=("slope", "rate of change"),
        parity=_slope_parity,
        reference=lambda x1, y1, x2, y2: str((y2.atom.value - y1.atom.value) / (x2.atom.value - x1.atom.value)),
        module="arith",
    )


def _percent(ctor: str):
    def build(v, p) -> Prog:
        return Prog((), R.expr(f"{v.py} * (1 + {ctor}({p.py}, 100))"))
    return build


def _percent_add(v, p) -> Prog:
    """Not applicable to p = 0: `v * 0` is a product with 0 (N-45); the `v * (1 + p/100)` emitters serve."""
    if _int(p) == 0:
        raise NotApplicable("an increase by 0%: `v * 0` is a product with 0")
    return Prog((), R.expr(f"{v.py} + Fraction({v.py} * {p.py}, 100)"))


def _percent_parity(rng: random.Random) -> tuple:
    v, p = rng.randint(1, 30000), rng.randint(1, 100)
    tail = rng.choice(["Find final value $F$.", "Find $F$."])
    return f"A value {v:,} increases by {p}%. {tail}", "percent_change(n1, n2)"


@register
def percent_change() -> Op:
    return Op(
        name="percent_change",
        params=(("v", T("Int")), ("p", T("Int"))),
        result_type=T("Rational"),
        python_emitters=(Emitter("v * (1 + p/100), Fraction", _percent("Fraction")),
                         Emitter("v * (1 + p/100), sympy", _percent("sympy.Rational")),
                         Emitter("v + v p / 100", _percent_add)),
        comparator="rational",
        why="a value after it `increases by` p percent (`final value`): the value times 1 + p/100, or the "
            "value plus its p percent",
        words=("increases by", "final value"),
        parity=_percent_parity,
        reference=lambda v, p: str(v.atom.value * (1 + sympy.Rational(p.atom.value, 100))),
        module="arith",
    )


def _digit_fraction(x, b, k) -> Prog:
    return Prog((), R.expr(f"math.floor({_fraction_print(x)} / Fraction({b.py}) ** {k.py}) % 10"))


def _digit_sympy(x, b, k) -> Prog:
    return Prog((), R.expr(f"sympy.floor({x.py} / sympy.Integer({b.py}) ** {k.py}) % 10"))


def _digit_check(build):
    def emit(x, b, k):
        if b.atom.value != 10:
            raise NotApplicable("the place is not a power of 10")
        return build(x, b, k)
    return emit


def _digit_reference(x, b, k) -> str:
    return str(sympy.floor(x.atom.value / sympy.Integer(10) ** k.atom.value) % 10)


def _digit_parity(rng: random.Random) -> tuple:
    x = f"{rng.randint(0, 999)}.{rng.randint(0, 999):03d}"
    k = rng.randint(-3, 2)
    return f"Work out ${x}$ $10^{{{_s(k)}}}$?", "digit_at(n1, n2, n3)"


@register
def digit_at() -> Op:
    return Op(
        name="digit_at",
        params=(("x", T("Rational")), ("b", T("Int")), ("k", T("Int"))),
        result_type=T("Int"),
        python_emitters=(Emitter("math.floor(x / 10**k) % 10", _digit_check(_digit_fraction)),
                         Emitter("sympy.floor(x / 10**k) % 10", _digit_check(_digit_sympy))),
        comparator="int",
        why="the `digit` of a decimal in the `10^k` place: floor of x / 10^k, mod 10 (4.1's question does not "
            "name the digit, op-table Q-repair 4.1)",
        words=("digit", "10^k"),
        parity=_digit_parity,
        reference=_digit_reference,
        module="arith",
    )


# ---------------------------------------------------------------- counting (band 15)


def _count_op(name: str, params: tuple, emitters: tuple, why: str, words: tuple, parity, reference) -> Op:
    return Op(name=name, params=params, result_type=T("Int"), python_emitters=emitters, comparator="int", why=why,
              words=words, parity=parity, reference=reference, module="arith")


def _nonneg(a) -> int:
    v = _int(a)
    if v < 0:
        raise NotApplicable(f"a count of {v} things")
    return v


def _small(a, cap: int) -> int:
    """A count the enumeration emitter runs over: not applicable above `cap`
    things, where listing every arrangement would not finish in the 10 s the
    sandbox allows (a property of the question's number)."""
    v = _nonneg(a)
    if v > cap:
        raise NotApplicable(f"{v} things are too many to enumerate")
    return v


def _pairs_parity(rng: random.Random) -> tuple:
    n = rng.randint(0, 60) if rng.random() < 0.3 else rng.randint(61, 20000)
    return rng.choice([f"How many unordered pairs can be formed from {n} people?",
                       f"In a round-robin tournament with {n} players, how many games are played?"]), "pairs(n1)"


@register
def pairs() -> Op:
    def comb(n):
        _nonneg(n)
        return Prog((), f"math.comb({n.py}, 2)")

    def formula(n):
        if _nonneg(n) == 0:  # `0 * (0 - 1) // 2` is a product with 0 (N-45); comb and the enumeration serve
            raise NotApplicable("0 things: `0 * (0 - 1)` is a product with 0")
        return Prog((), f"{n.py} * ({n.py} - 1) // 2")

    def count(n):
        _small(n, 3000)
        return Prog((), f"len(list(itertools.combinations(range({n.py}), 2)))")

    return _count_op("pairs", (("n", T("Int")),),
                     (Emitter("math.comb(n, 2)", comb), Emitter("n (n - 1) // 2", formula),
                      Emitter("count itertools.combinations(range(n), 2)", count)),
                     "`unordered pairs` from n things, or the `games` of a round robin: choose 2", ("unordered pairs", "games"),
                     _pairs_parity, lambda n: str(math.comb(int(n.atom.value), 2)))


def _paths_parity(rng: random.Random) -> R.Case:
    small = rng.random() < 0.3  # small enough to enumerate; the rest only the binomial shapes reach
    r, u = (rng.randint(0, 8), rng.randint(0, 8)) if small else (rng.randint(0, 300), rng.randint(0, 300))
    if rng.random() < 0.5:
        return R.Case(f"Using a bijection with step positions, count the R/U paths with {r} right and {u} up steps.",
                      "lattice_paths(n1, n2)")
    u %= 100  # `(8,113)` reads as a thousands group or a pair (comma-run residue); the lanes write u < 100
    return R.Case(f"How many monotone lattice paths go from (0,0) to ({r},{u}) using unit right and up steps?",
                  "lattice_paths(n3, n4)", wording="0")


@register
def lattice_paths() -> Op:
    def comb(r, u):
        _nonneg(r), _nonneg(u)
        return Prog((), f"math.comb({r.py} + {u.py}, {r.py})")

    def binomial(r, u):
        _nonneg(r), _nonneg(u)
        return Prog((), f"sympy.binomial({r.py} + {u.py}, {r.py})")

    def count(r, u):
        if math.comb(_nonneg(r) + _nonneg(u), _nonneg(r)) > 2 * 10 ** 6:
            raise NotApplicable("too many paths to enumerate")
        return Prog((), f"len(list(itertools.combinations(range({r.py} + {u.py}), {r.py})))")

    return _count_op("lattice_paths", (("r", T("Int")), ("u", T("Int"))),
                     (Emitter("math.comb(r + u, r)", comb), Emitter("sympy.binomial(r + u, r)", binomial),
                      Emitter("count the positions of the r right steps", count)),
                     "`R/U paths` (monotone `lattice paths`) with r right and u up steps: choose the positions of "
                     "the right steps", ("R/U paths", "lattice paths"),
                     _paths_parity, lambda r, u: str(math.comb(int(r.atom.value) + int(u.atom.value), int(r.atom.value))))


def _subsets_parity(rng: random.Random) -> R.Case:
    n = rng.randint(1, 16) if rng.random() < 0.3 else rng.randint(17, 3000)
    k = rng.randrange(3)
    if k == 0:
        return R.Case(f"A set has {n} elements. How many of its subsets contain element 1?", "subsets_containing(n1)")
    if k == 1:
        return R.Case(f"Using a bijection, how many subsets of {n} elements are forced to contain element 1?",
                      "subsets_containing(n1)")
    return R.Case(f"Count the subsets of an {n}-element set that include a fixed marked element.", "subsets_containing(n1)")


@register
def subsets_containing() -> Op:
    def power(n):
        if _nonneg(n) < 1:
            raise NotApplicable("an empty set has no marked element")
        return Prog((), f"2 ** ({n.py} - 1)")

    def binomials(n):
        if _nonneg(n) < 1:
            raise NotApplicable("an empty set has no marked element")
        return Prog((), f"sum(math.comb({n.py} - 1, k) for k in range({n.py}))")

    def count(n):
        if _small(n, 16) < 1:
            raise NotApplicable("an empty set has no marked element")
        return Prog((), R.expr(f"sum(1 for k in range({n.py} + 1) for s in itertools.combinations(range(1, {n.py} + 1), k) "
                               "if 1 in s)"))

    return _count_op("subsets_containing", (("n", T("Int")),),
                     (Emitter("2 ** (n - 1)", power), Emitter("sum of comb(n - 1, k)", binomials),
                      Emitter("count subsets that hold element 1", count)),
                     "`subsets` of an n-set that `contain element` 1 (a fixed `marked element`): the other n − 1 elements "
                     "are free. Every draw of 15.3 marks element 1 (seeds 1-400), so the element is the program's 1",
                     ("subsets", "contain element", "marked element"),
                     _subsets_parity, lambda n: str(2 ** (int(n.atom.value) - 1)))


def _count_draw(rng: random.Random, lo: int) -> int:
    """n for a counting op's parity: 3 in 10 small enough for the enumeration emitter (at most 9), the rest
    up to 1500, where only the formula emitters apply. The formula emitters then run on many distinct n
    (test_parity asks for distinct programs), and the enumeration still meets them on the small ones."""
    return rng.randint(lo, 9) if rng.random() < 0.3 else rng.randint(10, 1500)


def _orders_parity(rng: random.Random) -> tuple:
    n = _count_draw(rng, 1)
    return rng.choice([f"{n} people line up. How many orderings do NOT put A in the first position?",
                       f"{n} runners finish a race. How many finishing orders keep runner A out of first place?",
                       f"Count the finishing orders of {n} runners with A not in first place."]), "orders_not_first(n1)"


@register
def orders_not_first() -> Op:
    def fact(n):
        if _nonneg(n) < 1:
            raise NotApplicable("no one to line up")
        return Prog((), f"math.factorial({n.py}) - math.factorial({n.py} - 1)")

    def count(n):
        _small(n, 9)
        return Prog((), f"sum(1 for p in itertools.permutations(range({n.py})) if p[0] != 0)")

    def sym(n):
        if _nonneg(n) < 1:
            raise NotApplicable("no one to line up")
        return Prog((), f"({n.py} - 1) * sympy.factorial({n.py} - 1)")

    return _count_op("orders_not_first", (("n", T("Int")),),
                     (Emitter("n! - (n - 1)!", fact), Emitter("count permutations with A not first", count),
                      Emitter("(n - 1) (n - 1)! (sympy.factorial)", sym)),
                     "`orderings` of n people with one named person `not` in the `first` position (or out of `first "
                     "place`): all orders minus those that start with that person",
                     ("orderings", "not", "first"),
                     _orders_parity, lambda n: str(math.factorial(int(n.atom.value)) - math.factorial(int(n.atom.value) - 1)))


def _adjacent_parity(rng: random.Random) -> tuple:
    n = _count_draw(rng, 2)
    return rng.choice([f"Using a complement, how many arrangements of {n} people keep two named people non-adjacent?",
                       f"Count the lineups of {n} people in which Alice and Bob are separated."]), "orders_not_adjacent(n1)"


@register
def orders_not_adjacent() -> Op:
    def complement(n):
        if _nonneg(n) < 2:
            raise NotApplicable("two named people need a lineup of two")
        return Prog((), f"math.factorial({n.py}) - 2 * math.factorial({n.py} - 1)")

    def count(n):
        if _small(n, 9) < 2:
            raise NotApplicable("two named people need a lineup of two")
        return Prog((), R.expr(f"sum(1 for p in itertools.permutations(range({n.py})) "
                               f"if all({{p[i], p[i + 1]}} != {{0, 1}} for i in range({n.py} - 1)))"))

    def gaps(n):
        if _nonneg(n) < 2:
            raise NotApplicable("two named people need a lineup of two")
        return Prog((), f"math.factorial({n.py} - 2) * math.perm({n.py} - 1, 2)")

    return _count_op("orders_not_adjacent", (("n", T("Int")),),
                     (Emitter("n! - 2 (n - 1)! (complement)", complement),
                      Emitter("count permutations with 0 and 1 not side by side", count),
                      Emitter("the others, then the pair into two of their n - 1 gaps", gaps)),
                     "lineups of n people that keep two named people `non-adjacent` (`separated`): all orders minus "
                     "the glued pair, or place the others and put the two in distinct gaps",
                     ("non-adjacent", "separated"),
                     _adjacent_parity,
                     lambda n: str(math.factorial(int(n.atom.value)) - 2 * math.factorial(int(n.atom.value) - 1)))


def _derange_parity(rng: random.Random) -> tuple:
    n = _count_draw(rng, 0)
    return rng.choice([f"How many permutations of {n} elements have no fixed point?",
                       f"Count the derangements of {n} items (no item in its own place).",
                       f"By inclusion-exclusion, count the permutations of {n} objects with no fixed point."]), \
        "derangements(n1)"


def _inclusion_exclusion(n: R.Arg, first: int, exponent: str) -> str:
    """The inclusion-exclusion sum over k fixed points, k from `first`, signed (-1) ** exponent."""
    return R.expr(f"sum((-1) ** {exponent} * math.comb({n.py}, k) * math.factorial({n.py} - k) "
                  f"for k in range({first}, {n.py} + 1))")


@register
def derangements() -> Op:
    def sub(n):
        _nonneg(n)
        return Prog((), f"sympy.subfactorial({n.py})")

    def count(n):
        _small(n, 9)
        return Prog((), f"sum(1 for p in itertools.permutations(range({n.py})) if all(p[i] != i for i in range({n.py})))")

    def ie(n):
        _nonneg(n)
        return Prog((), _inclusion_exclusion(n, 0, "k"))

    return _count_op("derangements", (("n", T("Int")),),
                     (Emitter("sympy.subfactorial", sub), Emitter("count permutations with no fixed point", count),
                      Emitter("inclusion-exclusion over the fixed points", ie)),
                     "`derangements`: permutations of n with `no fixed point` (no letter in its own envelope)",
                     ("derangements", "no fixed point"),
                     _derange_parity, lambda n: str(sympy.subfactorial(int(n.atom.value))))


def _fixed_parity(rng: random.Random) -> tuple:
    n = _count_draw(rng, 1)
    return f"How many arrangements of {n} labelled hats return at least one hat to its owner?", "at_least_one_fixed(n1)"


@register
def at_least_one_fixed() -> Op:
    def complement(n):
        _nonneg(n)
        return Prog((), f"math.factorial({n.py}) - sympy.subfactorial({n.py})")

    def count(n):
        _small(n, 9)
        return Prog((), f"sum(1 for p in itertools.permutations(range({n.py})) if any(p[i] == i for i in range({n.py})))")

    def ie(n):
        _nonneg(n)
        return Prog((), _inclusion_exclusion(n, 1, "(k + 1)"))

    return _count_op("at_least_one_fixed", (("n", T("Int")),),
                     (Emitter("n! - subfactorial(n)", complement), Emitter("count permutations with a fixed point", count),
                      Emitter("inclusion-exclusion over the fixed points", ie)),
                     "arrangements that return `at least one` hat `to its owner`: permutations of n with a fixed point, "
                     "the complement of the derangements",
                     ("at least one", "to its owner"),
                     _fixed_parity,
                     lambda n: str(math.factorial(int(n.atom.value)) - sympy.subfactorial(int(n.atom.value))))


def _catalan_parity(rng: random.Random) -> R.Case:
    n = _count_draw(rng, 2)  # n = 0, 1 give `2 * 0`, `0 + 1`, `2 * 1`; real 15.x asks n = 2..8
    k = rng.randrange(4)
    if k == 0:
        return R.Case(f"How many ways can {n} pairs of parentheses be matched correctly?", "catalan(n1)")
    if k == 1:
        return R.Case(f"How many Dyck paths have {n} up-steps and {n} down-steps (never dipping below the start)?", "catalan(n1)")
    if k == 2:
        return R.Case(f"Count the {n}-step mountain ranges (Catalan paths of semilength {n}).", "catalan(n1)")
    return R.Case(f"Count the balanced sequences of {n} up and {n} down steps that never go below 0.", "catalan(n1)")


@register
def catalan() -> Op:
    def lib(n):
        _nonneg(n)
        return Prog((), f"sympy.catalan({n.py})", consumed=("0",))

    def comb(n):
        _nonneg(n)
        return Prog((), f"math.comb(2 * {n.py}, {n.py}) // ({n.py} + 1)", consumed=("0",))

    def count(n):
        _small(n, 9)
        return Prog((), R.expr(f"sum(1 for s in itertools.product((1, -1), repeat=2 * {n.py}) "
                               f"if sum(s) == 0 and all(sum(s[:i]) >= 0 for i in range(2 * {n.py})))"))

    return _count_op("catalan", (("n", T("Int")),),
                     (Emitter("sympy.catalan", lib), Emitter("comb(2n, n) // (n + 1)", comb),
                      Emitter("count balanced ±1 sequences", count)),
                     "the n-th Catalan number: `Dyck paths`, matched `pairs of parentheses`, `mountain ranges`, "
                     "balanced steps that `never go below` the start",
                     ("Dyck paths", "pairs of parentheses", "mountain ranges", "never go below"),
                     _catalan_parity, lambda n: str(sympy.catalan(int(n.atom.value))))


def _matchings_parity(rng: random.Random) -> tuple:
    n = 2 * rng.randint(0, 4) if rng.random() < 0.3 else 2 * rng.randint(5, 750)
    return rng.choice([f"Count the ways to split {n} labelled points into unordered pairs.",
                       f"Interpreting pairings as perfect matchings, how many are there on {n} labelled vertices?"]), \
        "perfect_matchings(n1)"


@register
def perfect_matchings() -> Op:
    def even(n):
        v = _nonneg(n)
        if v % 2:
            raise NotApplicable("an odd number of points has no perfect matching")
        return v

    def f2(n):
        even(n)
        return Prog((), f"sympy.factorial2({n.py} - 1)")

    def formula(n):
        even(n)
        return Prog((), f"math.factorial({n.py}) // (2 ** ({n.py} // 2) * math.factorial({n.py} // 2))", consumed=("2",))

    def odd_product(n):
        even(n)
        return Prog((), f"math.prod(range(1, {n.py}, 2))")

    return _count_op("perfect_matchings", (("n", T("Int")),),
                     (Emitter("sympy.factorial2(n - 1)", f2), Emitter("n! / (2^(n/2) (n/2)!)", formula),
                      Emitter("product of the odd numbers below n", odd_product)),
                     "ways to `split` n labelled points `into unordered pairs` (`perfect matchings`): (n - 1)!!",
                     ("split", "into unordered pairs", "perfect matchings"),
                     _matchings_parity, lambda n: str(sympy.factorial2(int(n.atom.value) - 1)))


def _tilings_parity(rng: random.Random) -> R.Case:
    n = rng.randint(1, 18) if rng.random() < 0.3 else rng.randint(19, 3000)
    return R.Case(f"How many ways can a 1×{n} board be tiled by 1×1 squares and 1×2 dominoes?", "tilings_1_2(n2)")


@register
def tilings_1_2() -> Op:
    def fib(n):
        _nonneg(n)
        return Prog((), f"sympy.fibonacci({n.py} + 1)", consumed=("2",))

    def binomials(n):
        _nonneg(n)
        return Prog((), f"sum(math.comb({n.py} - k, k) for k in range({n.py} // 2 + 1))")

    def count(n):
        _small(n, 18)
        return Prog((), R.expr(f"sum(1 for k in range({n.py} + 1) for s in itertools.product((1, 2), repeat=k) "
                               f"if sum(s) == {n.py})"))

    return _count_op("tilings_1_2", (("n", T("Int")),),
                     (Emitter("sympy.fibonacci(n + 1)", fib), Emitter("sum over the domino count k of comb(n - k, k)", binomials),
                      Emitter("count sequences of 1s and 2s summing to n", count)),
                     "ways a 1×n `board` can be `tiled` by 1×1 `squares` and 1×2 `dominoes`: a Fibonacci number, or "
                     "choose where the k dominoes go",
                     ("board", "tiled", "squares", "dominoes"),
                     _tilings_parity, lambda n: str(sympy.fibonacci(int(n.atom.value) + 1)))


def _divisible_parity(rng: random.Random) -> R.Case:
    a, b, c = sorted(rng.sample(range(2, 12), 3))
    n = rng.randint(1, 5000)
    k = rng.randrange(3)
    if k == 0:
        return R.Case(f"How many integers from 1 to {n} are divisible by {a}, {b}, or {c}?", "count_divisible_by_any(n2, n3, n4, n5)")
    if k == 1:
        return R.Case(f"By inclusion-exclusion, count the integers from 1 to {n} divisible by at least one of {a}, {b}, {c}.",
                      "count_divisible_by_any(n2, n3, n4, n5)")
    return R.Case(f"Count the union of the multiples of {a}, {b}, and {c} among the integers 1 to {n}.",
                  "count_divisible_by_any(n5, n1, n2, n3)")


def _divisors(*ds) -> None:
    for d in ds:
        if _int(d) < 1:
            raise NotApplicable("a divisor below 1")


@register
def count_divisible_by_any() -> Op:
    def search(n, a, b, c):
        _divisors(a, b, c)
        return Prog((), R.expr(f"sum(1 for k in range(1, {n.py} + 1) if k % {a.py} == 0 or k % {b.py} == 0 "
                               f"or k % {c.py} == 0)"))

    def union(n, a, b, c):
        _divisors(a, b, c)
        return Prog((), R.expr(f"len(set(range({a.py}, {n.py} + 1, {a.py})) | set(range({b.py}, {n.py} + 1, {b.py})) "
                               f"| set(range({c.py}, {n.py} + 1, {c.py})))"))

    def inclusion_exclusion(n, a, b, c):
        _divisors(a, b, c)
        d = R.fresh((), "d")[0]
        return Prog((f"{d} = ({a.py}, {b.py}, {c.py})",),
                    R.expr(f"sum((-1) ** (r + 1) * ({n.py} // math.lcm(*s)) for r in range(1, len({d}) + 1) "
                           f"for s in itertools.combinations({d}, r))"))

    def reference(n, a, b, c):
        ds = [int(x.atom.value) for x in (a, b, c)]
        return str(sum(1 for k in range(1, int(n.atom.value) + 1) if any(k % d == 0 for d in ds)))

    return _count_op("count_divisible_by_any", (("n", T("Int")), ("a", T("Int")), ("b", T("Int")), ("c", T("Int"))),
                     (Emitter("count k in 1..n with a divisor hit", search),
                      Emitter("size of the union of the multiple sets", union),
                      Emitter("inclusion-exclusion over itertools.combinations", inclusion_exclusion)),
                     "`how many integers` from 1 to n are `divisible by` at least one of a, b, c (`the union of the "
                     "multiples`): count them, take the union of the multiple sets, or inclusion-exclusion over lcms. "
                     "Every draw of 15.9 counts from 1 (seeds 1-400)",
                     ("how many integers", "divisible by", "the union of the multiples"),
                     _divisible_parity, reference)


def _not_divisible_parity(rng: random.Random) -> R.Case:
    n, d = rng.randint(1, 5000), rng.randint(2, 30)
    k = rng.randrange(3)
    if k == 0:
        return R.Case(f"Count the integers from 1 to {n} that avoid divisibility by {d}.", "count_not_divisible(n2, n3)")
    if k == 1:
        return R.Case(f"How many integers from 1 to {n} are not divisible by {d}?", "count_not_divisible(n2, n3)")
    return R.Case(f"Using the complement, how many integers at most {n} are not multiples of {d}?", "count_not_divisible(n1, n2)")


@register
def count_not_divisible() -> Op:
    def search(n, d):
        _divisors(d)
        return Prog((), R.expr(f"sum(1 for k in range(1, {n.py} + 1) if k % {d.py} != 0)"))

    def complement(n, d):
        _divisors(d)
        if _int(n) < 0:
            raise NotApplicable("a negative bound")
        return Prog((), f"{n.py} - {n.py} // {d.py}", consumed=("1",))

    def reference(n, d):
        dd = int(d.atom.value)
        return str(sum(1 for k in range(1, int(n.atom.value) + 1) if k % dd))

    return _count_op("count_not_divisible", (("n", T("Int")), ("d", T("Int"))),
                     (Emitter("count k in 1..n with k % d != 0", search), Emitter("n - n // d (complement)", complement)),
                     "`integers` from 1 to n (`at most` n) `not divisible by` d (that `avoid divisibility`, `not "
                     "multiples`): count them, or remove the n // d multiples. Every draw of 15.1 counts from 1",
                     ("integers", "at most", "not divisible by", "avoid divisibility", "not multiples"),
                     _not_divisible_parity, reference)


# ---------------------------------------------------------------- decimals (maintainer ruling R-9, S3-DEC)
#
# A decimal question's answer is a decimal numeral (`Work out $2.8 × 2.42$?` is 6.776, `Change $\frac{49}{50}$
# to decimal?` is 0.98), and the `<tool_response>` is the answer target: a Fraction print (847/125, 49/50)
# teaches another object (DESIGN-GUIDE N-61). These ops print a `decimal.Decimal`, and their comparator type
# `decimal` compares the numeral, value and scale.
#
# The scale is the DSL's, measured over the 71 decimal lanes of the bands 2-6 pool (S3-DEC survey): the shortest
# numeral in band 4, 3.14, 4.2 and 5.9 (`7.8 + 5.2` is 13, `2.8 × 2.5` is 7, `5.25 × 682.18` is 3,581.445);
# cents in 6.21.1 (`9,700.20`, and `1,000.00` at 0%). Decimal arithmetic keeps a summed scale (`2.8 × 2.5`
# prints 7.00, `7.8 + 5.2` prints 13.0), and an exact quotient prints at its ideal exponent (`50.5 / 5.05`
# prints 1E+1). So `decimal_value` has three shapes, each applicable where its print is the shortest numeral:
#   - the question's arithmetic in Decimal, where its print already is;
#   - the same with `.normalize()`, where the print has a trailing zero (never as a no-op, N-5) and the
#     normalized print has no exponent (`Decimal('10540.00').normalize()` prints 1.054E+4);
#   - the arithmetic in Fraction, then `Decimal(x.numerator) / x.denominator`: a quotient of two integers is
#     exact at the ideal exponent 0, so it prints the shortest numeral for every terminating value.
# Which shape applies is a property of the value the question states; the draw key picks among those that do.
# A value with no finite decimal (1/7) is NotApplicable, never a rounded print: such a draw stays a Fraction
# lane (R-9). Each op's `reference` formats the exact rational by integer arithmetic, a route no emitter takes
# (N-54).

# The sandbox runs every program in Python's default decimal context (28 digits, half-even); this context is
# the same with every rounding trapped, so an emitter that would print a rounded value steps aside.
_DEC_EXACT = decimal.Context(prec=28, rounding=decimal.ROUND_HALF_EVEN,
                             traps=[decimal.Inexact, decimal.InvalidOperation, decimal.DivisionByZero, decimal.Overflow])


def _decimal_call(arg: ast.expr) -> ast.Call:
    return ast.Call(func=ast.Name(id="Decimal", ctx=ast.Load()), args=[arg], keywords=[])


def _decimal_tree(node: TR.Node) -> tuple:
    """(Python AST, whether it holds a Decimal) of a span of +, −, ×, ÷ over numbers, in Decimal: a question
    decimal is `Decimal('<its digits>')`, an integer stays an int (`Decimal('82.2') * 5`), and an int ÷ int
    divides `Decimal(a)` (Python's `/` of two ints is a float)."""
    k, a = node.kind, node.args
    if k == "int":
        return ast.Constant(int(node.text)), False
    if k == "dec":
        return _decimal_call(ast.Constant(node.text)), True
    if k in {"neg", "pos"}:
        x, has = _decimal_tree(a[0])
        return ast.UnaryOp(op=ast.USub() if k == "neg" else ast.UAdd(), operand=x), has
    if k in {"add", "sub", "mul", "div"}:
        (x, hx), (y, hy) = _decimal_tree(a[0]), _decimal_tree(a[1])
        if k == "div" and not (hx or hy):
            x, hx = _decimal_call(x), True
        op = {"add": ast.Add, "sub": ast.Sub, "mul": ast.Mult, "div": ast.Div}[k]()
        return ast.BinOp(left=x, op=op, right=y), hx or hy
    raise NotApplicable(f"a {k} is not decimal arithmetic (+, −, ×, ÷ of numbers)")


def _decimal_value(node: TR.Node):
    """The value `_decimal_tree`'s program computes, step by step in the same operations (Decimal and int),
    under `_DEC_EXACT`: a step the default context would round raises decimal.Inexact."""
    k, a = node.kind, node.args
    if k == "int":
        return int(node.text)
    if k == "dec":
        return Decimal(node.text)
    if k == "neg":
        return -_decimal_value(a[0])
    if k == "pos":
        return +_decimal_value(a[0])
    x, y = _decimal_value(a[0]), _decimal_value(a[1])
    if k == "add":
        return x + y
    if k == "sub":
        return x - y
    if k == "mul":
        return x * y
    if isinstance(x, int) and isinstance(y, int):
        x = Decimal(x)
    return x / y


def _shortest(text: str) -> bool:
    """Whether a Decimal print is the shortest numeral of its value: no exponent, no trailing fraction zero, no
    negative zero."""
    return "E" not in text and not ("." in text and text.endswith("0")) and text not in {"-0"}


def _decimal_program_node(node: TR.Node, label: str) -> tuple:
    """(program expression, its Decimal value) of the parse node in Decimal arithmetic; NotApplicable when it
    writes no decimal (its value is `evaluate`'s int) or a step is not exact at 28 digits. `label` names the
    span in a reason."""
    tree, has = _decimal_tree(node)
    if not has:
        raise NotApplicable(f"{label!r} writes no decimal: `evaluate` prints its value")
    try:
        with decimal.localcontext(_DEC_EXACT):
            v = _decimal_value(node)
            v = v if isinstance(v, Decimal) else Decimal(v)
    except decimal.Inexact:
        raise NotApplicable(f"{label!r}: a step has no finite decimal of 28 digits, so Decimal would round") from None
    return fold_signs(R.expr(ast.unparse(tree))), v


def _decimal_arith(e) -> Prog:
    return _decimal_arith_node(e.node, e.atom.text)


def _decimal_arith_node(node: TR.Node, label: str) -> Prog:
    """Decimal arithmetic printed at the DSL's scale: as it is when its print is already the shortest numeral,
    else `.normalize()`d when the print keeps a summed scale's trailing zeros (`13.0`, `7.00`). `.normalize()` is
    never a no-op here (N-5), and never used where it prints an exponent (`1.054E+4`): that draw is the exact
    emitter's alone."""
    src, v = _decimal_program_node(node, label)
    text = str(v)
    if _shortest(text):
        return Prog((), src)
    if not ("." in text and text.endswith("0")):
        raise NotApplicable(f"{src} prints {text}, not the shortest numeral, and `.normalize()` would not fix it")
    with decimal.localcontext(_DEC_EXACT):
        short = str(v.normalize())
    if not _shortest(short):
        raise NotApplicable(f"{text} normalizes to {short}: an integer that ends in 0 prints with an exponent")
    return Prog((), R.expr(f"({src}).normalize()"))


def _terminating(p: int, q: int) -> None:
    """NotApplicable unless p/q has a finite decimal (q, in lowest terms, has no prime but 2 and 5)."""
    q //= math.gcd(p, q)
    for f in (2, 5):
        while q % f == 0:
            q //= f
    if q != 1:
        raise NotApplicable("the value has no finite decimal (a repeating decimal): it stays a Fraction lane (R-9)")


def _exact_quotient(p: int, q: int) -> None:
    """NotApplicable unless `Decimal(p) / q` prints p/q's shortest numeral (exact at 28 digits, no exponent)."""
    _terminating(p, q)
    try:
        with decimal.localcontext(_DEC_EXACT):
            text = str(Decimal(p) / q)
    except decimal.Inexact:
        raise NotApplicable(f"{p}/{q} has more than 28 significant digits") from None
    if not _shortest(text):
        raise NotApplicable(f"Decimal({p}) / {q} prints {text}")


def _decimal_exact(e) -> Prog:
    return _decimal_exact_node(e.node, e.atom.text)


def _decimal_exact_node(node: TR.Node, label: str) -> Prog:
    """The arithmetic in Fraction, then `Decimal(x.numerator) / x.denominator` (the exact-conversion idiom)."""
    _, has = _decimal_tree(node)
    if not has:
        raise NotApplicable(f"{label!r} writes no decimal: `evaluate` prints its value")
    value = sympy.Rational(TR.value_of(node))
    _exact_quotient(int(value.p), int(value.q))
    try:
        text = TR.python_of(node, "fraction")
    except TR.StyleError as exc:
        raise NotApplicable(str(exc)) from None
    (x,) = R.fresh((), "x")
    return Prog((f"{x} = {fold_signs(text)}",), f"Decimal({x}.numerator) / {x}.denominator")


def _decimal_text(p: int, q: int, places: int | None = None) -> str:
    """p/q as a decimal numeral by integer arithmetic (no Decimal: the reference route, N-54): the shortest
    numeral, or exactly `places` digits after the point. Raises ValueError for a value with no finite decimal."""
    sign, p = ("-" if p < 0 else ""), abs(p)  # a zero has no sign: p = 0 gives ""
    k = 0
    while (p * 10 ** k) % q:
        k += 1
        if k > 64:
            raise ValueError(f"{p}/{q} has no finite decimal")
    digits = str(p * 10 ** k // q).rjust(k + 1, "0")
    whole, frac = digits[:len(digits) - k], digits[len(digits) - k:]
    frac = frac.rstrip("0") if places is None else frac.ljust(places, "0")
    if places is not None and len(frac) > places:
        raise ValueError(f"{p}/{q} needs more than {places} places")
    return sign + whole + ("." + frac if frac else "")


def _decimal_reference(e) -> str:
    v = sympy.Rational(e.atom.value)
    return _decimal_text(int(v.p), int(v.q))


_DEC_GLYPHS = {"+": ("+", "\\+"), "−": ("-", "−", "\\-"), "×": ("×", "\\times", "*"), "÷": ("÷", "\\div", "/")}


def _dec_number(rng: random.Random, ints: tuple = (1, 4), places: tuple = (1, 3)) -> Decimal:
    """A positive decimal as band 4 draws one: 1-4 integer digits, 1-3 places, last place nonzero."""
    n = rng.randint(*ints)
    i = rng.randint(10 ** (n - 1), 10 ** n - 1)
    k = rng.randint(*places)
    f = rng.randint(0, 10 ** k - 1) // 10 * 10 + rng.randint(1, 9)
    return Decimal(f"{i}.{f:0{k}d}")


def _dec_operand_text(v) -> str:
    """A number as the band-4 questions write it: thousands commas, U+2212 in parentheses when negative."""
    body = f"{abs(v):,}"
    return f"({_MINUS}{body})" if v < 0 else body


def _glyph(rng: random.Random, op: str) -> str:
    return rng.choice(_DEC_GLYPHS[op])


def _divisible_pair(rng: random.Random) -> tuple:
    """(dividend, divisor) of an exact division as 4.4.6, 4.5.5, 4.8.3 draw them: dividend = quotient × divisor."""
    d = _dec_number(rng, (1, 2), (1, 2)) if rng.random() < 0.8 else Decimal(rng.randint(2, 12))
    q = Decimal(rng.randint(2, 999)) if rng.random() < 0.6 else _dec_number(rng, (1, 3), (1, 2))
    return (q * d).normalize() if "E" not in str((q * d).normalize()) else q * d, d


def _decimal_value_parity(rng: random.Random) -> tuple:
    verb = rng.choice(["Work out", "Evaluate", "Find", "Compute", "What is", "Calculate", "Determine"])
    shape = rng.randrange(6)
    neg = rng.random() < 0.2  # 4.11 draws negatives
    if shape == 0:  # a op b (4.4-4.8)
        op = rng.choice("+−×")
        a, b = _dec_number(rng), (_dec_number(rng) if rng.random() < 0.85 else Decimal(rng.randint(2, 99)))
        if op == "−" and b > a and not neg:
            a, b = b, a
        if neg:
            a = -a
        span = f"{_dec_operand_text(a)} {_glyph(rng, op)} {_dec_operand_text(b)}"
    elif shape == 1:  # a ÷ b, exact (4.4.5, 4.4.6, 4.5.5, 4.8.3)
        a, b = _divisible_pair(rng)
        span = f"{_dec_operand_text(-a if neg else a)} {_glyph(rng, '÷')} {_dec_operand_text(b)}"
    elif shape == 2:  # a op b op c (4.10.1, 4.10.2)
        ops = [rng.choice("+−×") for _ in range(2)]
        xs = [_dec_number(rng, (1, 2), (1, 2)) for _ in range(3)]
        span = f"{xs[0]} {_glyph(rng, ops[0])} {xs[1]} {_glyph(rng, ops[1])} {xs[2]}"
    elif shape == 3:  # a op b ÷ c, c terminating (4.10.2, 4.10.3)
        a, b = _dec_number(rng, (1, 3), (1, 2)), _dec_number(rng, (1, 2), (1, 2))
        c = rng.choice([2, 4, 5, 8, 10, 16, 20, 25])
        span = f"{_dec_operand_text(a)} {_glyph(rng, rng.choice('+−×'))} {b} {_glyph(rng, '÷')} {c}"
    elif shape == 4:  # (a op b) op c (4.10.4, 4.11.3)
        a, b, c = (_dec_number(rng, (1, 3), (1, 1)) for _ in range(3))
        inner = f"({_dec_operand_text(-a if neg else a)} {_glyph(rng, rng.choice('+−'))} {b})"
        span = (f"{inner} {_glyph(rng, '×')} {c}" if rng.random() < 0.7
                else f"{inner} {_glyph(rng, '÷')} {rng.choice([1, 2, 4, 5, 8])}")
    else:  # a × (b op c) − d, a × b + c × d (4.10.5, 4.11.3)
        a, b, c, d = (_dec_number(rng, (1, 3), (1, 1)) for _ in range(4))
        if rng.random() < 0.5:
            span = f"{a} {_glyph(rng, '×')} ({b} {_glyph(rng, '+')} {c}) {_glyph(rng, '−')} {_dec_operand_text(-d if neg else d)}"
        else:
            span = f"{_dec_operand_text(-a if neg else a)} {_glyph(rng, '×')} {b} + {c} {_glyph(rng, '×')} {d}"
    return f"{verb} ${span}$?", "decimal_value(m1)"


@register
def decimal_value() -> Op:
    return Op(
        name="decimal_value",
        params=(("e", T("Expr")),),
        result_type=T("Decimal"),
        python_emitters=(Emitter("Decimal arithmetic, .normalize() where its print keeps trailing zeros", _decimal_arith),
                         Emitter("Fraction arithmetic, Decimal(x.numerator) / x.denominator", _decimal_exact)),
        comparator="decimal",
        why="the value of +, −, ×, ÷ over decimals the question writes (`work out`, `evaluate`, `compute`), printed "
            "as the decimal numeral at the scale the DSL writes (R-9): Decimal arithmetic, `.normalize()` where its "
            "print keeps a summed scale's trailing zeros, or exact Fraction arithmetic converted by "
            "Decimal(numerator) / denominator; one op for the four operations, because the span carries the operator",
        words=("work out", "evaluate", "compute"),
        parity=_decimal_value_parity,
        reference=_decimal_reference,
        module="arith",
    )


def _ratio(e) -> tuple:
    """(p, q) of a span that is one fraction of integers, `\\frac{49}{50}`, `5/32`, `\\frac{1}{2} →`."""
    n = e.node
    if n.kind == "convert":
        n = n.args[0]
    if not (n.kind == "div" and all(x.kind == "int" for x in n.args)):
        raise NotApplicable(f"{e.atom.text!r} is not one fraction of integers")
    p, q = (int(x.text) for x in n.args)
    _exact_quotient(p, q)
    return p, q


def _to_decimal_int(e) -> Prog:
    p, q = _ratio(e)
    return Prog((), f"Decimal({p}) / {q}")


def _to_decimal_both(e) -> Prog:
    p, q = _ratio(e)
    return Prog((), f"Decimal({p}) / Decimal({q})")


def _to_decimal_reference(e) -> str:
    n = e.node.args[0] if e.node.kind == "convert" else e.node
    return _decimal_text(*(int(x.text) for x in n.args))


_TERMINATING_DENOMINATORS = (2, 4, 5, 8, 10, 16, 20, 25, 32, 40, 50, 64, 80, 100, 125, 200, 250)


def _to_decimal_parity(rng: random.Random) -> tuple:
    q = rng.choice(_TERMINATING_DENOMINATORS)
    p = rng.randint(1, q - 1) if rng.random() < 0.85 else rng.randint(q + 1, 3 * q)
    frac = rng.choice([f"\\frac{{{p}}}{{{q}}}", f"{p}/{q}"])
    if rng.random() < 0.5:  # 3.14
        verb = rng.choice(["Change", "Convert", "Write", "Express", "Rewrite", "Transform"])
        return f"{verb} ${frac}$ to decimal?", "to_decimal(m1)"
    verb = rng.choice(["Evaluate", "Work out", "Find", "Determine", "Compute", "What is"])  # 4.2
    return f"{verb} ${frac} →$ decimal?", "to_decimal(m1)"


@register
def to_decimal() -> Op:
    return Op(
        name="to_decimal",
        params=(("e", T("Any")),),
        result_type=T("Decimal"),
        python_emitters=(Emitter("Decimal(p) / q", _to_decimal_int), Emitter("Decimal(p) / Decimal(q)", _to_decimal_both)),
        comparator="decimal",
        why="a fraction of integers written `to decimal` (`→ decimal`): the quotient in Decimal, which is exact and "
            "prints the shortest numeral when the fraction has a finite decimal (0.98, not 49/50: N-37, N-61); a "
            "repeating decimal has no Decimal print and stays a Fraction lane (R-9)",
        words=("to decimal", "→ decimal"),
        parity=_to_decimal_parity,
        reference=_to_decimal_reference,
        module="arith",
    )


def _decimal_pct_factor(v, p) -> Prog:
    """v × (1 + p hundredths): a whole value times a two-place factor prints cents, as 6.21.1 answers."""
    if _int(p) == 0:
        raise NotApplicable("an increase by 0%: `0 * Decimal('0.01')` is a product with 0 (N-45)")
    return Prog((), R.expr(f"{v.py} * (1 + {p.py} * Decimal('0.01'))"))


def _decimal_pct_add(v, p) -> Prog:
    """v plus its p hundredths."""
    if _int(p) == 0:
        raise NotApplicable("an increase by 0%: `v * 0` is a product with 0 (N-45)")
    return Prog((), R.expr(f"{v.py} + {v.py} * {p.py} * Decimal('0.01')"))


def _decimal_pct_reference(v, p) -> str:
    value = sympy.Integer(v.atom.value) * (100 + sympy.Integer(p.atom.value))
    return _decimal_text(int(value), 100, places=2)


def _decimal_pct_parity(rng: random.Random) -> tuple:
    v, p = rng.randint(1, 30000), rng.randint(1, 100)
    if rng.random() < 0.5:
        return f"A value {v:,} increases by {p}%. {rng.choice(['Find final value $F$.', 'Find $F$.'])}", "decimal_percent_change(n1, n2)"
    return f"A value {v:,} increases by boundary rate {p}%. Find $F$.", "decimal_percent_change(n1, n2)"


@register
def decimal_percent_change() -> Op:
    return Op(
        name="decimal_percent_change",
        params=(("v", T("Int")), ("p", T("Int"))),
        result_type=T("Decimal"),
        python_emitters=(Emitter("v * (1 + p * Decimal('0.01'))", _decimal_pct_factor),
                         Emitter("v + v * p * Decimal('0.01')", _decimal_pct_add)),
        comparator="decimal",
        why="a whole value after it `increases by` p percent (`final value`), in cents as 6.21.1 answers it "
            "(9,700.20; 10,423.60): p percent is p hundredths, `p * Decimal('0.01')`, so the product keeps two "
            "places where `Decimal(p) / 100` would drop a zero (10423.6). Not at p = 0 (a product with 0, N-45)",
        words=("increases by", "final value"),
        parity=_decimal_pct_parity,
        reference=_decimal_pct_reference,
        module="arith",
    )


# ---------------------------------------------------------------- decimal formulas and decimal -> fraction (W-RES)


def _at_value_zero(pairs) -> None:
    if any(R.value(v) == 0 for _, v in pairs):
        raise NotApplicable("a letter's value is 0: written in, `3 * 0` no longer depends on its coefficient (N-45)")


def _decimal_formula(f, at) -> TR.Node:
    """The formula with the question's values written in, for a Decimal print: every letter has a value, and
    no value is 0 (a product with 0, N-45)."""
    expr, pairs = _binding(f, at)
    if any(k.kind != "sym" for k, _ in pairs):
        raise NotApplicable("a root's stated value is not a letter's value")
    if set(R.letters(expr)) - {k.text for k, _ in pairs}:
        raise NotApplicable("a letter keeps no value: the formula has no one number to print")
    _at_value_zero(pairs)
    return substitute(expr, {k.text: v for k, v in pairs})


def _deval_arith(f, at) -> Prog:
    return _decimal_arith_node(_decimal_formula(f, at), f.atom.text)


def _deval_exact(f, at) -> Prog:
    return _decimal_exact_node(_decimal_formula(f, at), f.atom.text)


def _deval_reference(f, at) -> str:
    expr, pairs = _binding(f, at)
    v = sympy.Rational(R.value(expr).subs({R.value(k): R.value(v) for k, v in pairs}))
    return _decimal_text(int(v.p), int(v.q))


def _deval_parity(rng: random.Random) -> R.Case:
    """5.9.1 `(1/2)Lw` and `(1/2)(a + b)h` at the values its draws state (1, 3, 5, 9, 10, 99, 100)."""
    names = rng.sample("LwhbBuvmzSPdeaYχωυμ", 4)
    vals = [rng.choice([1, 3, 5, 9, 10, 99, 100]) if rng.random() < 0.8 else rng.randint(1, 100) for _ in range(3)]
    verb = rng.choice(["Compute the value of", "Determine", "What is", "Find", "Work out", "Figure out"])
    if rng.random() < 0.6:
        a, x, y = names[0], names[1], names[2]
        return R.Case(f"{verb} ${a} = (1/2){x}{y}$, ${x} = {vals[0]:,}, {y} = {vals[1]:,}$?", "decimal_eval_at(m1, m2)")
    a, x, y, h = names
    return R.Case(f"{verb} ${a} = (1/2)({x} + {y}){h}$, ${x} = {vals[0]:,}, {y} = {vals[1]:,}, {h} = {vals[2]:,}$?",
                  "decimal_eval_at(m1, m2)")


@register
def decimal_eval_at() -> Op:
    return Op(
        name="decimal_eval_at",
        params=(("f", T("Any")), ("at", T("Any"))),
        result_type=T("Decimal"),
        python_emitters=(Emitter("the formula at the values in Decimal, .normalize() where its print keeps trailing "
                                 "zeros", _deval_arith),
                         Emitter("the formula at the values in Fraction, Decimal(x.numerator) / x.denominator",
                                 _deval_exact)),
        comparator="decimal",
        why="the `value of` a formula at the values the question gives (`compute the value of $U = (1/2)Lw$, "
            "$L = 99, w = 5$`) where the DSL answers the decimal numeral (247.5, R-9): eval_at's inline "
            "substitution, computed in Decimal or in Fraction and converted, so the print is the numeral and not "
            "the fraction 495/2 (N-61). A value with no finite decimal is not applicable (R-9: a Fraction lane)",
        words=("value of",),
        parity=_deval_parity,
        reference=_deval_reference,
        module="arith",
    )


def _dec_operand(e) -> TR.Node:
    """The decimal a `9.2 →` (or bare `9.2`) span writes."""
    n = e.node
    if n.kind == "convert":
        n = n.args[0]
    if n.kind != "dec":
        raise NotApplicable(f"{e.atom.text!r} is not one decimal numeral")
    return n


def _to_fraction_ctor(e) -> Prog:
    """`Fraction('9.2')`: the constructor reads the decimal's digits exactly (STYLE §4.3, a question decimal is
    `Fraction('<its digits>')`) and stores it in lowest terms, so its print is the fraction p/q."""
    return Prog((), TR.python_of(_dec_operand(e), "fraction"))


def _to_fraction_reference(e) -> str:
    """p/q by integer arithmetic on the digits (no Fraction: the reference route, N-54)."""
    whole, _, frac = _dec_operand(e).text.partition(".")
    p, q = int(whole + frac), 10 ** len(frac)
    g = math.gcd(p, q)
    p, q = p // g, q // g
    return str(p) if q == 1 else f"{p}/{q}"


def _to_fraction_parity(rng: random.Random) -> tuple:
    """4.3's decimals: one integer digit, 1-3 places, the last place nonzero. The real lane draws 1-3 places about
    evenly (149/131/120 of 400); parity weighs 3 places more, because one place has only 90 decimals and the
    1,000-input gate needs 800 distinct programs."""
    k = rng.choices((1, 2, 3), weights=(15, 35, 50))[0]
    text = f"{rng.randint(0, 9)}.{rng.randint(0, 10 ** (k - 1) - 1) * 10 + rng.randint(1, 9):0{k}d}"
    verb = rng.choice(["Work out", "Evaluate", "What is", "Find", "Compute", "Determine the value of", "Figure out"])
    return f"{verb} ${text} →$ fraction?", "to_fraction(m1)"


@register
def to_fraction() -> Op:
    return Op(
        name="to_fraction",
        params=(("e", T("Any")),),
        result_type=T("Rational"),
        python_emitters=(Emitter("Fraction('<the decimal>')", _to_fraction_ctor),),
        comparator="rational",
        why="a decimal written `→ fraction` (4.3): `Fraction('9.2')` reads the decimal's digits exactly and prints "
            "the fraction in lowest terms (46/5). One shape: STYLE §4.3 writes a question decimal as "
            "`Fraction('<digits>')` in a program without sympy; `sympy.Rational('9.2')` prints the same and would "
            "import sympy for one constructor, and `Fraction(92, 10)` would do the stage's hand step (the decimal "
            "shift) in the program",
        words=("→ fraction",),
        parity=_to_fraction_parity,
        reference=_to_fraction_reference,
        module="arith",
    )


# ---------------------------------------------------------------- two decimal roots (6.12.2, maintainer 2026-10-05)


def _abs_center_radius(e) -> tuple:
    """(center text, radius text) of `|x − c| = r` with c and r decimal numerals and r > 0: the equation's two
    roots are c − r and c + r. Any other shape (a sum inside, a coefficient, an integer, r = 0) steps aside."""
    n = e.node
    if not (n.kind == "rel" and n.text == "=" and n.args[0].kind == "abs"):
        raise NotApplicable(f"{e.atom.text!r} is not `|x − c| = r`")
    inner, radius = n.args[0].args[0], n.args[1]
    if not (inner.kind == "sub" and inner.args[0].kind == "sym" and inner.args[1].kind == "dec" and radius.kind == "dec"):
        raise NotApplicable(f"{e.atom.text!r} is not `|x − c| = r` with c and r decimal numerals")
    if Decimal(radius.text) <= 0:
        raise NotApplicable(f"{e.atom.text!r}: a radius of 0 has one root")
    return inner.args[1].text, radius.text


def _abs_roots_decimal(e) -> Prog:
    """`|x − c| = r` holds when x is r from c: x = c − r or x = c + r. Decimal arithmetic keeps the operands' one
    place (`918.2 + 87.8` prints `1006.0`, the DSL's numeral), and c − r < c + r, so the line is ascending."""
    c, r = _abs_center_radius(e)
    return Prog((), R.expr(f"(Decimal({c!r}) - Decimal({r!r}), Decimal({c!r}) + Decimal({r!r}))"))


def _abs_roots_reference(e) -> str:
    """The roots by sympy's solver over the exact rationals, each printed at the operands' places by integer
    arithmetic (`_decimal_text`; no Decimal: the reference route, N-54), ascending."""
    c, r = _abs_center_radius(e)
    x = sympy.Symbol("x", real=True)
    roots = sorted(sympy.solveset(sympy.Eq(sympy.Abs(x - sympy.Rational(c)), sympy.Rational(r)), x, sympy.S.Reals))
    places = max(len(c.partition(".")[2]), len(r.partition(".")[2]))
    return " ".join(_decimal_text(int(v.p), int(v.q), places=places) for v in roots)


def _abs_roots_parity(rng: random.Random) -> tuple:
    """6.12.2 `decimal_center`'s range (`_build_decimal_center`): center 1.1-999.9 and radius 0.1-99.9 in tenths,
    neither a whole number; about 6 in 400 real draws have r > c, a negative root."""
    centre, radius = rng.randrange(11, 10000), rng.randrange(1, 1000)
    if centre % 10 == 0:
        centre += 1
    if radius % 10 == 0:
        radius += 1
    return f"Solve absolute-equation-decimal-center $|x - {Decimal(centre) / 10}| = {Decimal(radius) / 10}$", "decimal_abs_roots(m1)"


@register
def decimal_abs_roots() -> Op:
    return Op(
        name="decimal_abs_roots",
        params=(("e", T("Eq")),),
        result_type=T("Line[Decimal, Decimal]"),
        python_emitters=(Emitter("print(c - r, c + r) in Decimal", _abs_roots_decimal),),
        comparator="decimals",
        why="both roots of an `absolute` value equation `|x − c| = r` whose center and radius are decimals "
            "(`absolute-equation-decimal-center`): x is r from c, so x = c − r or c + r, printed as two decimal "
            "numerals on one line (maintainer 2026-10-05: `print(a, b)`, the one print of two Decimals as numerals, "
            "DESIGN-GUIDE N-114). One shape: sympy's solvers return Rationals, and a Rational converted to a "
            "Decimal loses the place a whole root keeps (1006.0 prints 1006)",
        words=("absolute", "absolute-equation-decimal-center"),
        parity=_abs_roots_parity,
        reference=_abs_roots_reference,
        module="arith",
    )


# ---------------------------------------------------------------- a formula solved at values (5.9.3)


def _solve_at_parts(e, at) -> tuple:
    """(the equation node, [(letter node, value node)], the unknown's name) of a formula that is not
    `letter = expression` (`U/L = φ`) and values for all of its letters but one; the unknown is that one letter.
    The equation must be linear in it (one solution, so `[0]` picks no root by sympy's order, N-46), and no value
    may be 0 (written in, a product with 0 or a quotient by 0, N-45)."""
    n = e.node
    if n.kind != "rel" or n.text != "=":
        raise NotApplicable(f"{e.atom.text!r} is not an equation")
    pairs = _assignments(at)
    if any(k.kind != "sym" for k, _ in pairs):
        raise NotApplicable("a value is given for something that is not a letter")
    letters = R.letters(n)
    given = [k.text for k, _ in pairs]
    if any(g not in letters for g in given):
        raise NotApplicable("a value is given for a letter the formula does not hold")
    unknown = [v for v in letters if v not in given]
    if len(unknown) != 1:
        raise NotApplicable(f"the formula keeps {len(unknown)} letters without a value, not one unknown")
    if any(R.value(v) == 0 for _, v in pairs):
        raise NotApplicable("a letter's value is 0 (N-45)")
    eq = R.value(n)
    x = sympy.Symbol(unknown[0])
    diff = eq.lhs - eq.rhs
    if not (diff.is_polynomial(x) and sympy.degree(diff, x) == 1):
        raise NotApplicable(f"{e.atom.text!r} is not linear in {unknown[0]}: more or fewer than one solution")
    return n, pairs, unknown[0]


def _solve_at_inline(e, at) -> Prog:
    """The values written in, then `sympy.solve(sympy.Eq(lhs, rhs), x)[0]`, the canonical equation form."""
    n, pairs, x = _solve_at_parts(e, at)
    eq = substitute(n, {k.text: v for k, v in pairs})
    return Prog((), f"sympy.solve({TR.python_of(eq, 'sympy')}, {x})[0]")


def _solve_at_subs(e, at) -> Prog:
    """The formula as the question writes it, `.subs` of the values, then the solve."""
    n, pairs, x = _solve_at_parts(e, at)
    if len(pairs) == 1:
        (k, v), = pairs
        values = f"{R.src(k)}, {R.src(v)}"
    else:
        values = "{" + ", ".join(f"{R.src(k)}: {R.src(v)}" for k, v in pairs) + "}"
    return Prog((), f"sympy.solve({e.py}.subs({values}), {x})[0]")


def _solve_at_reference(e, at) -> str:
    """`solveset` of the substituted equation (a route no emitter takes), which must hold exactly one value."""
    n, pairs, x = _solve_at_parts(e, at)
    eq = R.value(n).subs({R.value(k): R.value(v) for k, v in pairs})
    (sol,) = sympy.solveset(eq, sympy.Symbol(x))
    return str(sol)


def _solve_at_parity(rng: random.Random) -> R.Case:
    """5.9.3 `formula_constant_phi_boundary`: `a/b = φ` at b = 99 or 100 (the golden ratio, `golden=yes`), in the
    generator's frames and letters; a third of the inputs take b from 2-999 (the same shape, N-109)."""
    a, b = rng.sample("UVLWBvpωυμχψλkKmMnNrRsStT", 2)
    value = rng.choice((99, 100)) if rng.random() < 0.67 else rng.randint(2, 999)
    verb = rng.choice(["Compute the value of", "Determine", "Determine the value of", "Find", "Evaluate", "Work out",
                       "What is", "Figure out", "Compute", "Find the value of"])
    return R.Case(f"{verb} ${a}/{b} = φ$, ${b} = {value:,}$?", "solve_at(m1, m2)", declare="golden=yes")


@register
def solve_at() -> Op:
    return Op(
        name="solve_at",
        params=(("e", T("Eq")), ("at", T("Any"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("the values written in, sympy.solve(sympy.Eq(lhs, rhs), x)[0]", _solve_at_inline),
                         Emitter("sympy.solve(formula.subs(values), x)[0]", _solve_at_subs)),
        comparator="expr",
        why="the `value of` the one letter a formula leaves without a value (`compute the value of $U/L = φ$, "
            "$L = 100$`): the formula is an equation, not `letter = expression`, so eval_at cannot read it; write "
            "the values in (or `.subs` them) and solve the linear equation for that letter",
        words=("value of",),
        parity=_solve_at_parity,
        reference=_solve_at_reference,
        module="arith",
    )
