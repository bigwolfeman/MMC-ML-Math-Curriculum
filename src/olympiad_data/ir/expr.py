"""Safe expression trees for typed-IR relations.

Expressions are parsed with a small recursive-descent parser (no ``eval``,
no ``ast`` execution surface) into immutable node dataclasses, evaluated
exactly over ``Fraction`` environments, and re-rendered into ONE canonical
text form so equality and hashing are well defined.

Grammar (binary ops are left-associative except right-associative ``^``)::

    expr    : term  (('+' | '−') term)*
    term    : factor (('×' | '÷' | '%') factor)*
    factor  : unary ('^' factor)?
    unary   : '−' unary | primary
    primary : NUMBER | NAME | NAME '(' expr (',' expr)* ')' | '(' expr ')'

Canonical glyphs follow the production trace DSL: ``+ − × ÷ % ^``.
ASCII aliases (``- * / **``) are accepted on input and normalized.

Supported functions (exact over Fractions): ``gcd, lcm, min, max, abs,
floor, ceil`` — the ops the stage 2-10 word-problem surface actually uses.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, Iterator, Mapping

from olympiad_data.ir.values import (
    IRValueError,
    format_number,
    has_terminating_decimal,
    parse_number,
)

__all__ = [
    "IRSyntaxError",
    "IREvaluationError",
    "Expr",
    "LiteralUse",
    "Num",
    "Var",
    "Neg",
    "BinOp",
    "Call",
    "parse_expression",
    "render_expression",
    "canonicalize_expression",
    "evaluate",
    "free_variables",
    "literal_values",
    "literal_uses",
    "substitute_numeric",
    "expression_skeleton",
    "IDENT_RE",
]


class IRSyntaxError(ValueError):
    """Raised when an expression (or trace line) fails to parse."""


class IREvaluationError(ValueError):
    """Raised when an expression cannot be evaluated exactly."""


IDENT_RE = re.compile(r"[a-z][a-z0-9_]*\Z")

# --------------------------------------------------------------------------
# Nodes
# --------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Num:
    value: Fraction


@dataclass(frozen=True, slots=True)
class Var:
    name: str


@dataclass(frozen=True, slots=True)
class Neg:
    operand: "Expr"


@dataclass(frozen=True, slots=True)
class BinOp:
    op: str  # one of + - * / % ^  (internal ASCII)
    left: "Expr"
    right: "Expr"


@dataclass(frozen=True, slots=True)
class Call:
    func: str
    args: tuple["Expr", ...]


Expr = Num | Var | Neg | BinOp | Call


@dataclass(frozen=True, slots=True)
class LiteralUse:
    """A numeric leaf plus its immediate semantic operator role."""

    value: Fraction
    operator: str | None = None
    side: str | None = None

# --------------------------------------------------------------------------
# Tokenizer
# --------------------------------------------------------------------------

_TOKEN_RE = re.compile(
    r"\s*(?:"
    r"(?P<number>\d+(?:\.\d+)?|\.\d+)"
    r"|(?P<name>[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<op>\*\*|[×÷%^()+,*/]|−|-)"
    r")"
)

_OP_ALIASES = {"−": "-", "×": "*", "÷": "/", "**": "^"}


def _tokenize(text: str) -> list[tuple[str, str]]:
    tokens: list[tuple[str, str]] = []
    pos = 0
    while pos < len(text):
        match = _TOKEN_RE.match(text, pos)
        if match is None or match.end() == pos:
            remainder = text[pos:].strip()
            if not remainder:
                break
            raise IRSyntaxError(f"unexpected character {remainder[0]!r} in {text!r}")
        pos = match.end()
        if match.group("number") is not None:
            tokens.append(("number", match.group("number")))
        elif match.group("name") is not None:
            tokens.append(("name", match.group("name")))
        else:
            op = match.group("op")
            tokens.append(("op", _OP_ALIASES.get(op, op)))
    return tokens


# --------------------------------------------------------------------------
# Parser
# --------------------------------------------------------------------------


class _Parser:
    def __init__(self, text: str) -> None:
        self.text = text
        self.tokens = _tokenize(text)
        self.index = 0

    def peek(self) -> tuple[str, str] | None:
        return self.tokens[self.index] if self.index < len(self.tokens) else None

    def advance(self) -> tuple[str, str]:
        token = self.peek()
        if token is None:
            raise IRSyntaxError(f"unexpected end of expression in {self.text!r}")
        self.index += 1
        return token

    def accept_op(self, *ops: str) -> str | None:
        token = self.peek()
        if token is not None and token[0] == "op" and token[1] in ops:
            self.index += 1
            return token[1]
        return None

    def expect_op(self, op: str) -> None:
        if self.accept_op(op) is None:
            found = self.peek()
            raise IRSyntaxError(
                f"expected {op!r} but found {found!r} in {self.text!r}"
            )

    def parse(self) -> Expr:
        node = self.expr()
        if self.peek() is not None:
            raise IRSyntaxError(
                f"trailing tokens {self.tokens[self.index:]!r} in {self.text!r}"
            )
        return node

    def expr(self) -> Expr:
        node = self.term()
        while (op := self.accept_op("+", "-")) is not None:
            node = BinOp(op, node, self.term())
        return node

    def term(self) -> Expr:
        node = self.factor()
        while (op := self.accept_op("*", "/", "%")) is not None:
            node = BinOp(op, node, self.factor())
        return node

    def factor(self) -> Expr:
        node = self.unary()
        if self.accept_op("^") is not None:
            node = BinOp("^", node, self.factor())  # right-associative
        return node

    def unary(self) -> Expr:
        if self.accept_op("-") is not None:
            return Neg(self.unary())
        return self.primary()

    def primary(self) -> Expr:
        kind, value = self.advance()
        if kind == "number":
            return Num(parse_number(value))
        if kind == "name":
            if self.accept_op("(") is not None:
                args = [self.expr()]
                while self.accept_op(",") is not None:
                    args.append(self.expr())
                self.expect_op(")")
                func = value.lower()
                if func not in _FUNCTIONS:
                    raise IRSyntaxError(
                        f"unknown function {value!r} in {self.text!r}"
                    )
                return Call(func, tuple(args))
            name = value.lower()
            if IDENT_RE.match(name) is None or name != value:
                raise IRSyntaxError(
                    f"invalid identifier {value!r} in {self.text!r} "
                    "(identifiers are lowercase [a-z][a-z0-9_]*)"
                )
            return Var(name)
        if kind == "op" and value == "(":
            node = self.expr()
            self.expect_op(")")
            return node
        raise IRSyntaxError(f"unexpected token {value!r} in {self.text!r}")


def parse_expression(text: str) -> Expr:
    """Parse an expression string into a safe expression tree."""

    try:
        return _Parser(text).parse()
    except IRValueError as exc:
        raise IRSyntaxError(str(exc)) from exc


# --------------------------------------------------------------------------
# Canonical rendering (minimal parentheses, UTF-8 glyphs)
# --------------------------------------------------------------------------

_GLYPHS = {"+": "+", "-": "−", "*": "×", "/": "÷", "%": "%", "^": "^"}
_PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "^": 3}
_UNARY_PRECEDENCE = 4
_ATOM_PRECEDENCE = 5


def _precedence(node: Expr) -> int:
    if isinstance(node, BinOp):
        return _PRECEDENCE[node.op]
    if isinstance(node, Neg):
        return _UNARY_PRECEDENCE
    if isinstance(node, Num):
        if not has_terminating_decimal(node.value):
            # Renders as "p ÷ q" (or the parenthesized "−(p ÷ q)").
            return (
                _ATOM_PRECEDENCE
                if node.value < 0
                else _PRECEDENCE["/"]
            )
        if node.value < 0:
            return _UNARY_PRECEDENCE
    return _ATOM_PRECEDENCE


def render_expression(node: Expr) -> str:
    """Render a tree in the single canonical text form.

    Non-terminating fractions render as explicit division (``2 ÷ 3``): a
    literal ``2/3`` inside an expression would be re-parsed as division and
    re-canonicalized differently, breaking round-trip stability. In value
    positions (given/answer lines) ``format_number`` still emits ``2/3``,
    where the grammar is unambiguous.
    """

    if isinstance(node, Num):
        if not has_terminating_decimal(node.value):
            magnitude = abs(node.value)
            body = f"{magnitude.numerator} ÷ {magnitude.denominator}"
            return f"−({body})" if node.value < 0 else body
        return format_number(node.value)
    if isinstance(node, Var):
        return node.name
    if isinstance(node, Neg):
        inner = render_expression(node.operand)
        if _precedence(node.operand) < _UNARY_PRECEDENCE:
            inner = f"({inner})"
        return f"−{inner}"
    if isinstance(node, Call):
        args = ", ".join(render_expression(arg) for arg in node.args)
        return f"{node.func}({args})"
    if isinstance(node, BinOp):
        prec = _PRECEDENCE[node.op]
        left = render_expression(node.left)
        right = render_expression(node.right)
        # '^' is right-associative; the others are left-associative.
        left_needs = _precedence(node.left) < prec or (
            node.op == "^" and _precedence(node.left) == prec
        )
        right_needs = _precedence(node.right) < prec or (
            node.op != "^"
            and _precedence(node.right) == prec
        )
        if left_needs:
            left = f"({left})"
        if right_needs:
            right = f"({right})"
        return f"{left} {_GLYPHS[node.op]} {right}"
    raise TypeError(f"unknown expression node {node!r}")


def canonicalize_expression(text: str) -> str:
    """Parse then re-render: the canonical form of an expression string."""

    return render_expression(parse_expression(text))


# --------------------------------------------------------------------------
# Evaluation (exact, Fraction-only)
# --------------------------------------------------------------------------


def _require_integral(name: str, value: Fraction) -> int:
    if value.denominator != 1:
        raise IREvaluationError(
            f"{name} requires integers, got {format_number(value)}"
        )
    return value.numerator


def _fn_gcd(args: tuple[Fraction, ...]) -> Fraction:
    return Fraction(math.gcd(*(abs(_require_integral("gcd", a)) for a in args)))


def _fn_lcm(args: tuple[Fraction, ...]) -> Fraction:
    return Fraction(math.lcm(*(abs(_require_integral("lcm", a)) for a in args)))


_FUNCTIONS: dict[str, tuple[int, int, Callable[[tuple[Fraction, ...]], Fraction]]] = {
    # name -> (min_arity, max_arity, implementation)
    "gcd": (2, 8, _fn_gcd),
    "lcm": (2, 8, _fn_lcm),
    "min": (2, 8, lambda args: min(args)),
    "max": (2, 8, lambda args: max(args)),
    "abs": (1, 1, lambda args: abs(args[0])),
    "floor": (1, 1, lambda args: Fraction(math.floor(args[0]))),
    "ceil": (1, 1, lambda args: Fraction(math.ceil(args[0]))),
}


def evaluate(node: Expr, env: Mapping[str, Fraction]) -> Fraction:
    """Evaluate a tree exactly over a name -> Fraction environment."""

    if isinstance(node, Num):
        return node.value
    if isinstance(node, Var):
        try:
            return env[node.name]
        except KeyError:
            raise IREvaluationError(f"undefined name {node.name!r}") from None
    if isinstance(node, Neg):
        return -evaluate(node.operand, env)
    if isinstance(node, Call):
        min_arity, max_arity, impl = _FUNCTIONS[node.func]
        if not (min_arity <= len(node.args) <= max_arity):
            raise IREvaluationError(
                f"{node.func} expects {min_arity}..{max_arity} args, "
                f"got {len(node.args)}"
            )
        return impl(tuple(evaluate(arg, env) for arg in node.args))
    if isinstance(node, BinOp):
        left = evaluate(node.left, env)
        right = evaluate(node.right, env)
        if node.op == "+":
            return left + right
        if node.op == "-":
            return left - right
        if node.op == "*":
            return left * right
        if node.op == "/":
            if right == 0:
                raise IREvaluationError("division by zero")
            return left / right
        if node.op == "%":
            if right == 0:
                raise IREvaluationError("modulo by zero")
            return left % right
        if node.op == "^":
            exponent = _require_integral("^", right)
            if left == 0 and exponent < 0:
                raise IREvaluationError("zero to a negative power")
            return left**exponent
    raise TypeError(f"unknown expression node {node!r}")


# --------------------------------------------------------------------------
# Analysis helpers
# --------------------------------------------------------------------------


def _walk(node: Expr) -> Iterator[Expr]:
    yield node
    if isinstance(node, Neg):
        yield from _walk(node.operand)
    elif isinstance(node, BinOp):
        yield from _walk(node.left)
        yield from _walk(node.right)
    elif isinstance(node, Call):
        for arg in node.args:
            yield from _walk(arg)


def free_variables(node: Expr) -> tuple[str, ...]:
    """Variable names in first-occurrence order, deduplicated."""

    seen: dict[str, None] = {}
    for sub in _walk(node):
        if isinstance(sub, Var):
            seen.setdefault(sub.name)
    return tuple(seen)


def literal_uses(node: Expr) -> tuple[LiteralUse, ...]:
    """Numeric leaves in deterministic source order.

    A directly negated numeric leaf is one signed literal (``−5``), rather
    than an operator plus the unsigned literal ``5``.  This gives relation
    literal-provenance bindings a stable equality domain after expression
    canonicalization.  Composite negation (for example ``−(2 + 3)``) keeps
    the inner leaves as ``2, 3`` because the sign applies to the expression,
    not to either source literal independently.
    """

    uses: list[LiteralUse] = []

    def visit(
        sub: Expr, operator: str | None = None, side: str | None = None
    ) -> None:
        if isinstance(sub, Num):
            uses.append(LiteralUse(sub.value, operator, side))
            return
        if isinstance(sub, Neg):
            if isinstance(sub.operand, Num):
                uses.append(LiteralUse(-sub.operand.value, operator, side))
            else:
                visit(sub.operand, "neg", "operand")
            return
        if isinstance(sub, BinOp):
            visit(sub.left, sub.op, "left")
            visit(sub.right, sub.op, "right")
            return
        if isinstance(sub, Call):
            for index, arg in enumerate(sub.args):
                visit(arg, sub.func, f"arg{index}")

    visit(node)
    return tuple(uses)


def literal_values(node: Expr) -> tuple[Fraction, ...]:
    """Numeric leaf values in the same order as :func:`literal_uses`."""

    return tuple(use.value for use in literal_uses(node))


def substitute_numeric(node: Expr, env: Mapping[str, Fraction]) -> Expr:
    """Replace every variable with its numeric value (for compute lines)."""

    if isinstance(node, Num):
        return node
    if isinstance(node, Var):
        try:
            return Num(env[node.name])
        except KeyError:
            raise IREvaluationError(f"undefined name {node.name!r}") from None
    if isinstance(node, Neg):
        return Neg(substitute_numeric(node.operand, env))
    if isinstance(node, BinOp):
        return BinOp(
            node.op,
            substitute_numeric(node.left, env),
            substitute_numeric(node.right, env),
        )
    if isinstance(node, Call):
        return Call(node.func, tuple(substitute_numeric(a, env) for a in node.args))
    raise TypeError(f"unknown expression node {node!r}")


def expression_skeleton(node: Expr, name_map: Mapping[str, str]) -> str:
    """Render with variables renamed and numeric literals abstracted to '#'.

    Used by the operation-DAG split key: two relations share a skeleton iff
    they apply the same operations to the same abstract slots.
    """

    if isinstance(node, Num):
        return "#"
    if isinstance(node, Var):
        return name_map.get(node.name, node.name)
    if isinstance(node, Neg):
        return f"−({expression_skeleton(node.operand, name_map)})"
    if isinstance(node, Call):
        args = ", ".join(expression_skeleton(a, name_map) for a in node.args)
        return f"{node.func}({args})"
    if isinstance(node, BinOp):
        left = expression_skeleton(node.left, name_map)
        right = expression_skeleton(node.right, name_map)
        return f"({left} {_GLYPHS[node.op]} {right})"
    raise TypeError(f"unknown expression node {node!r}")
