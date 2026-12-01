"""Canonical RESULT printing for compiled programs (Spec 03 §3.5, task T-231).

Not to be confused with `tool_records/canon_printer.py`. That module prints
PROGRAM TEXT canonically (STYLE §4.1: quoting, spacing, parentheses). This
module decides what the program's one `print(...)` wraps around the op's
result, so that the program's STDOUT is canonical: the `<tool_response>` is
the model's answer target, and it must be a function of the program that a
reader can compute (DESIGN-GUIDE §1.2).

The rules, per result type (the type language below):

| result type                        | the print argument                               | stdout            |
|------------------------------------|--------------------------------------------------|-------------------|
| Int, Rational, Expr, Symbol        | the value                                        | `7`, `7/3`, `x**2 + 1` |
| Decimal (a `decimal.Decimal`, R-9) | the value (the numeral at its scale)             | `6.776`, `9700.20` |
| Label, Str                         | the value (a `str` prints as a bare word)        | `total_map`       |
| Bool (maintainer 2026-10-05, band 35)   | the value (a comparison or `and` of comparisons) | `True`            |
| Line[T1, .., Tn], each Ti a numeral type (Int, Rational, Decimal) | `print(e1, .., en)`: n arguments, one line split by single spaces (maintainer 2026-10-05, 6.12.2) | `585.3 640.1` |
| FiniteSet (a sympy set)            | the value (sympy prints it in sort-key order)    | `{3, 7}`          |
| List[T]                            | the value; each element canonical when T is not  | `[3, 7]`          |
| Set[Int], Set[Rational], Set[Tuple[..]] | `sympy.FiniteSet(...)` of the elements (a tuple may hold sympy expressions) | `{0, 3, 6, 9}`    |
| Set[Str]                           | `sorted(...)`                                    | `['a', 'c']`      |
| Tuple[T1, .., Tn]                  | the tuple, each element canonical                | `(['a'], [])`     |
| Dict[K, V]                         | the dict built in sorted key order               | `{'a': 0, 'd': 1}`|
| RealSet (a sympy set of reals)     | the value (sympy prints Interval, Union, FiniteSet, EmptySet in one form) | `Interval.open(-7, oo)` |
| Matrix (a sympy Matrix)            | the value                                        | `Matrix([[1, 0], [0, 1]])` |
| Eq (a sympy Equality)              | the value                                        | `Eq(P, x + 1)`    |

A result never prints `.args` (DESIGN-GUIDE N-27): the argument tuple of a
sympy object is its constructor, not mathematics (`Interval(-oo, -7).args` is
`(-oo, -7, True, False)`); print the object. `print_statement` refuses it.

A `str` set prints in hash-seed order and a small `int` set in CPython table
order (`{0, 9, 3, 6}`, DESIGN-GUIDE N-1 to N-3); no reader can predict either.
Names are sorted into a list, never put in a `sympy.FiniteSet`: sympy turns a
`str` into a symbol, and `'N'`, `'E'`, `'I'`, `'S'` are sympy objects (STYLE
v2.6). A value whose order is data (a `List`, a sympy set, a solver's list) is
printed as it is: sorting it again is the no-op of DESIGN-GUIDE N-20.

The compiler applies `print_statement`; an emitter never prints (it returns the
result expression, `registry.Prog`). A result the rules cannot make canonical
(a `Tuple` of sets that is not a tuple display, a set of mixed element types)
raises `PrinterError`: the emitter must return a shape the printer can order.
"""
from __future__ import annotations

import ast
import re
from dataclasses import dataclass

from olympiad_data.tool_records.canon_printer import canonical_python


class PrinterError(ValueError):
    """The result cannot be printed canonically as written (see the module docstring)."""


class TypeSyntaxError(ValueError):
    """A type string that does not parse (`Set[`, `Foo`)."""


# ---------------------------------------------------------------- the type language

# `Decimal` (R-9, S3-DEC): a `decimal.Decimal`, not a sympy number; no sympy op takes one (`accepts`), and
# its print is the decimal numeral at the scale the arithmetic gave it (`7.00`), which the op makes the DSL's.
SCALARS = frozenset({"Int", "Rational", "Expr", "Symbol", "Label", "Str", "Decimal", "Bool"})
# `Line` (maintainer 2026-10-05, 6.12.2): several numerals printed by one `print(a, b)`, which writes them on one line
# split by single spaces (`585.3 640.1`). Two Decimals have no other numeral print: a list, tuple or set of them
# prints their repr (`[Decimal('585.3')]`, N-30) and `sympy.FiniteSet` makes them fractions (DESIGN-GUIDE N-114).
# Its elements are numeral types only, whose print holds no space, so the line splits back into the values.
LINE_ELEMENTS = frozenset({"Int", "Rational", "Decimal"})
# Input types: an op may take them. `Eq` is also a result (OPAQUE below).
# `Compound` accepts a chain (`a < x < b`, an `and`) or a disjunction (`... or ...`).
INPUTS = frozenset({"Eq", "Rel", "Structure", "Formula", "Any", "Compound",
                    # the other transcriber span kinds (`transcribe._KIND`; List and Tuple spans are `Seq`)
                    "Chain", "Logic", "Congruence", "Reduce", "Divides", "Blank", "Convert", "Seq", "Interval", "Function",
                    "SetBuilder", "Member", "Extremum"})  # `FiniteSet` is in OPAQUE
CONTAINERS = {"List": 1, "Set": 1, "Tuple": None, "Dict": 2, "Line": None}  # name -> arity (None: any, at least 1)
# Sympy values that print canonically as they are: a finite set (sort-key order), a set of reals
# (`Interval.open(-7, oo)`, `Union(...)`, `EmptySet`), a matrix, an equation.
OPAQUE = frozenset({"FiniteSet", "RealSet", "Matrix", "Eq"})
NAMES = SCALARS | INPUTS | OPAQUE | frozenset(CONTAINERS)


@dataclass(frozen=True)
class Type:
    """One type: `Int`, `Set[Str]`, `Tuple[Set[Str], Int]`, `Structure[Set[Str]]`.

    `Structure[X]` is a question structure whose Python fill has type X
    (`Structure` alone accepts any). `Any` accepts every type."""

    name: str
    args: tuple = ()

    def __post_init__(self) -> None:
        if self.name not in NAMES:
            raise TypeSyntaxError(f"unknown type name {self.name!r}")
        arity = CONTAINERS.get(self.name, 0)
        if self.name == "Structure":
            arity = len(self.args) and 1
        if self.name == "Tuple":
            if not self.args:
                raise TypeSyntaxError("Tuple needs at least one element type")
        elif self.name == "Line":
            if len(self.args) < 2 or any(a.name not in LINE_ELEMENTS for a in self.args):
                raise TypeSyntaxError(f"Line takes two or more numeral types ({', '.join(sorted(LINE_ELEMENTS))}), "
                                      f"got {', '.join(map(str, self.args)) or 'none'}")
        elif len(self.args) != arity:
            raise TypeSyntaxError(f"{self.name} takes {arity} type argument(s), got {len(self.args)}")

    def __str__(self) -> str:
        return self.name + (f"[{', '.join(map(str, self.args))}]" if self.args else "")


_TOKEN = re.compile(r"\s*([A-Za-z]+|\[|\]|,)")


def parse_type(text: str) -> Type:
    """`'Tuple[Set[Str], Int]'` -> Type. Raises TypeSyntaxError."""
    toks = []
    pos = 0
    while pos < len(text.rstrip()):
        m = _TOKEN.match(text, pos)
        if not m:
            raise TypeSyntaxError(f"bad type text at {text[pos:pos + 8]!r} in {text!r}")
        toks.append(m.group(1))
        pos = m.end()
    i = 0

    def one() -> Type:
        nonlocal i
        if i >= len(toks) or not toks[i].isalpha():
            raise TypeSyntaxError(f"expected a type name in {text!r}")
        name = toks[i]
        i += 1
        args = []
        if i < len(toks) and toks[i] == "[":
            i += 1
            args.append(one())
            while i < len(toks) and toks[i] == ",":
                i += 1
                args.append(one())
            if i >= len(toks) or toks[i] != "]":
                raise TypeSyntaxError(f"unclosed `[` in {text!r}")
            i += 1
        return Type(name, tuple(args))

    out = one()
    if i != len(toks):
        raise TypeSyntaxError(f"trailing text in {text!r}")
    return out


def accepts(param: Type, arg: Type) -> bool:
    """Whether an argument of type `arg` may fill a parameter of type `param`.
    `Any` accepts all; `Expr` accepts every sympy scalar (`Symbol`, `Int`,
    `Rational`); `Rational` accepts `Int`; `Structure` without an argument
    accepts every structure; otherwise the names are equal and the arguments
    accepted pairwise."""
    if param.name == "Any":
        return True
    if param.name == "Expr" and arg.name in {"Expr", "Symbol", "Int", "Rational"}:
        return True
    if param.name == "Rational" and arg.name in {"Rational", "Int"}:
        return True
    if param.name == "Compound" and arg.name in {"Chain", "Logic"}:
        return True
    if param.name != arg.name:
        return False
    if param.name == "Structure" and not param.args:
        return True
    return len(param.args) == len(arg.args) and all(accepts(p, a) for p, a in zip(param.args, arg.args))


def is_stable(t: Type) -> bool:
    """Whether a value of type `t` already prints canonically as it is."""
    if t.name in SCALARS or t.name in OPAQUE:
        return True
    if t.name in {"Set", "Dict"}:
        return False
    if t.name in {"List", "Tuple", "Line"}:
        return all(is_stable(a) for a in t.args)
    raise PrinterError(f"no op prints a value of type {t}")


def _inner_types(t: Type):
    """Every type nested inside `t` (not `t` itself)."""
    for a in t.args:
        yield a
        yield from _inner_types(a)


# ---------------------------------------------------------------- the printers

_NUMERIC_ELEMENTS = frozenset({"Int", "Rational"})


def _call(func: str, *args: ast.expr) -> ast.Call:
    parts = func.split(".")
    node: ast.expr = ast.Name(id=parts[0], ctx=ast.Load())
    for p in parts[1:]:
        node = ast.Attribute(value=node, attr=p, ctx=ast.Load())
    return ast.Call(func=node, args=list(args), keywords=[])


def _finite_set_elements(elem: Type) -> bool:
    """Elements `sympy.FiniteSet` orders by sort key: numbers, and (S3-3N) tuples
    of sympy expressions (`sympy.diophantine`'s parametric families in t_0)."""
    if elem.name in _NUMERIC_ELEMENTS:
        return True
    return elem.name == "Tuple" and all(_finite_set_elements(a) or a.name in {"Expr", "Symbol"} for a in elem.args)


def _print_set(t: Type, node: ast.expr) -> ast.expr:
    elem = t.args[0]
    if not is_stable(elem):
        raise PrinterError(f"a set of {elem} cannot exist in Python (its elements are unhashable)")
    if _finite_set_elements(elem):
        # sympy.FiniteSet prints its elements in sort-key order: {0, 3, 6, 9}.
        if isinstance(node, ast.Set):
            return _call("sympy.FiniteSet", *node.elts)
        if isinstance(node, ast.SetComp):
            gen = ast.GeneratorExp(elt=node.elt, generators=node.generators)
            return _call("sympy.FiniteSet", ast.Starred(value=gen, ctx=ast.Load()))
        return _call("sympy.FiniteSet", ast.Starred(value=node, ctx=ast.Load()))
    if elem.name == "Str":
        if isinstance(node, ast.SetComp):
            return _call("sorted", ast.GeneratorExp(elt=node.elt, generators=node.generators))
        return _call("sorted", node)
    raise PrinterError(f"no canonical print for a set of {elem}: its elements have no one order "
                       "(numbers print through sympy.FiniteSet, names through sorted)")


def _print_dict(t: Type, node: ast.expr) -> ast.expr:
    _, vt = t.args
    if isinstance(node, ast.DictComp):
        if len(node.generators) != 1:
            raise PrinterError("a dict comprehension with more than one `for` has no one key order to sort")
        gen = node.generators[0]
        it = gen.iter
        if not (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "sorted"):
            it = _call("sorted", it)
        new_gen = ast.comprehension(target=gen.target, iter=it, ifs=gen.ifs, is_async=0)
        return ast.DictComp(key=node.key, value=print_argument(vt, node.value), generators=[new_gen])
    if isinstance(node, ast.Dict):
        if any(k is None for k in node.keys):
            raise PrinterError("a `**` entry in a dict display has no key to sort by")
        try:
            keys = [ast.literal_eval(k) for k in node.keys]
        except ValueError:
            raise PrinterError("a dict display whose keys are not constants cannot be sorted at compile time") from None
        order = sorted(range(len(keys)), key=lambda i: keys[i])
        return ast.Dict(keys=[node.keys[i] for i in order], values=[print_argument(vt, node.values[i]) for i in order])
    raise PrinterError("a dict result prints canonically only as a dict display or a dict comprehension "
                       "(the compiler sorts its keys); return one of those")


def _print_sequence(t: Type, node: ast.expr) -> ast.expr:
    if t.name == "Tuple":
        if not isinstance(node, ast.Tuple) or len(node.elts) != len(t.args):
            raise PrinterError(f"a {t} result holds a value that must be ordered; return a tuple display of {len(t.args)} elements")
        return ast.Tuple(elts=[print_argument(a, e) for a, e in zip(t.args, node.elts)], ctx=ast.Load())
    elem = t.args[0]
    if isinstance(node, ast.List):
        return ast.List(elts=[print_argument(elem, e) for e in node.elts], ctx=ast.Load())
    if isinstance(node, ast.ListComp):
        return ast.ListComp(elt=print_argument(elem, node.elt), generators=node.generators)
    raise PrinterError(f"a {t} result holds a value that must be ordered; return a list display or a list comprehension")


def print_argument(t: Type, node: ast.expr) -> ast.expr:
    """The canonical print argument for a result `node` of type `t`."""
    if is_stable(t):
        return node
    if t.name == "Set":
        return _print_set(t, node)
    if t.name == "Dict":
        return _print_dict(t, node)
    return _print_sequence(t, node)


# ---------------------------------------------------------------- negative number literals (W-RES, N-W23-1)
#
# A question's negative fraction or decimal (`(-\frac{12}{11})`, `−5.2`) is a number, so the program writes it
# as one literal with its sign inside: `sympy.Rational(-12, 11)`, `Fraction(-12, 11)`, `sympy.Rational('-5.2')`,
# `Decimal('-1.2')`. The transcriber prints the minus as an operator on the literal (`-sympy.Rational(12, 11)`),
# which after another operator reads `x / -sympy.Rational(12, 11) * -sympy.Rational(18, 10)` (870 rows of
# 3.15.2-3.15.3.3, W-23). The sign helpers (`registry.plus/sub/minus`, `arith.fold_signs`) decide `a + -b`
# against `a - b` on that operator form, so the fold runs once, on the assembled program, after them.

# The exact-number constructors whose first argument carries the literal's sign.
_LITERAL_CTORS = frozenset({"sympy.Rational", "Fraction", "Decimal"})


def _literal_ctor(node: ast.expr) -> bool:
    """`sympy.Rational(12, 11)`, `Fraction('2.5')`, `Decimal('1.2')`: a constructor of non-negative,
    nonzero numerals (an int numerator and an int denominator, or one decimal string)."""
    if not (isinstance(node, ast.Call) and not node.keywords and ast.unparse(node.func) in _LITERAL_CTORS):
        return False
    args = node.args
    if len(args) == 2 and all(isinstance(a, ast.Constant) and type(a.value) is int for a in args):
        return args[0].value > 0 and args[1].value > 0
    if len(args) == 1 and isinstance(args[0], ast.Constant) and isinstance(args[0].value, str):
        text = args[0].value
        return re.fullmatch(r"\d+(\.\d+)?", text) is not None and any(c in "123456789" for c in text)
    return False


def _negated(call: ast.Call) -> ast.Call:
    first = call.args[0]
    lit = ast.Constant(-first.value) if isinstance(first.value, int) else ast.Constant("-" + first.value)
    return ast.Call(func=call.func, args=[lit, *call.args[1:]], keywords=[])


def _sign_positions(tree: ast.AST) -> set:
    """The ids of the unary minus nodes that are the sign of a `+`/`-` term (`a - -b`, `a + -b * c`, the leading
    factor of the right operand) or of another minus (`-(-b)`): a double sign (DESIGN-GUIDE N-38). Folding one
    would hide it (`a - sympy.Rational(-12, 11)`) from `registry.program_problems`; it is never folded."""
    out = set()

    def lead(node):
        while isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Mult, ast.Div, ast.FloorDiv, ast.Mod)):
            node = node.left
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            out.add(id(node))

    for n in ast.walk(tree):
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub)):
            lead(n.right)
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            lead(n.operand)
    return out


class _FoldLiteralSigns(ast.NodeTransformer):
    def __init__(self, keep: set) -> None:
        self.keep = keep

    def visit_UnaryOp(self, node: ast.UnaryOp) -> ast.expr:
        if (isinstance(node.op, ast.USub) and id(node) not in self.keep and _literal_ctor(node.operand)):
            return _negated(node.operand)
        self.generic_visit(node)
        return node


def fold_literal_signs(source: str) -> str:
    """The program `source` with every unary minus on an exact-number literal moved inside it
    (`x / -sympy.Rational(12, 11)` -> `x / sympy.Rational(-12, 11)`, `-Decimal('1.2')` -> `Decimal('-1.2')`),
    in the canonical program print. Equal in value at every place: the minus binds tighter than every binary
    operator but `**`, and `-c ** 2` is a minus on the power, not on `c`, so it is not folded. A zero literal
    keeps its operator (`Decimal('-0')` prints `-0`, `-Decimal('0')` prints `0`), and so does a minus that is
    the sign of a `+`/`-` term (`_sign_positions`)."""
    tree = ast.parse(source)
    folded = _FoldLiteralSigns(_sign_positions(tree)).visit(tree)
    return canonical_python(ast.unparse(ast.fix_missing_locations(folded))).rstrip("\n")


def print_statement(t: Type, result: str) -> str:
    """`print(<canonical argument>)` for the result expression `result`
    (Python source) of type `t`, in the canonical program print (STYLE §4.1)."""
    try:
        node = ast.parse(result, mode="eval").body
    except SyntaxError as exc:
        raise PrinterError(f"the result {result!r} is not one Python expression: {exc.msg}") from None
    if any(isinstance(n, ast.Attribute) and n.attr == "args" for n in ast.walk(node)):
        raise PrinterError(f"the result {result!r} prints `.args`, a sympy constructor tuple (DESIGN-GUIDE N-27); print the object")
    if t.name == "Line":  # several numerals, one `print` argument each: one line split by single spaces
        if not isinstance(node, ast.Tuple) or len(node.elts) != len(t.args):
            raise PrinterError(f"a {t} result is printed as {len(t.args)} arguments; return a tuple display of "
                               f"{len(t.args)} elements")
        stmt = ast.Expr(value=_call("print", *node.elts))
        return canonical_python(ast.unparse(ast.fix_missing_locations(ast.Module(body=[stmt], type_ignores=[])))).rstrip("\n")
    if any(a.name == "Line" for a in _inner_types(t)):
        raise PrinterError(f"a Line is a whole result (the `print` arguments), never inside a {t.name}")
    arg = print_argument(t, node)
    stmt = ast.Expr(value=_call("print", arg))
    return canonical_python(ast.unparse(ast.fix_missing_locations(ast.Module(body=[stmt], type_ignores=[])))).rstrip("\n")
