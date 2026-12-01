"""Exact expression evaluation and polynomial normalization for oracles.

All arithmetic is over ``fractions.Fraction`` and ``int`` — no floats appear
anywhere in this module, because it sits on the certification path where a
tolerance is indistinguishable from a lie.

The accepted grammar is the curriculum trace grammar:

- ``^`` means exponentiation (rewritten to ``**`` before parsing),
- parenthesized juxtaposition means multiplication (``n(n+1)``, ``(k+1)(k+2)``),
- variables are plain identifiers,
- division is exact (Fraction), and polynomial division is only defined by a
  nonzero constant,
- exponents in polynomial mode must be nonnegative integer constants.

Anything outside the grammar raises :class:`ExactExprError`; callers convert
that into a REFUTED certification check (fail closed), never a silent pass.
"""

from __future__ import annotations

import ast
from fractions import Fraction

Monomial = tuple[tuple[str, int], ...]
Polynomial = dict[Monomial, Fraction]

_CONST: Monomial = ()


class ExactExprError(ValueError):
    """Raised when an expression is outside the exact grammar."""


def evaluate(text: str, env: dict[str, Fraction | int]) -> Fraction:
    """Exactly evaluate ``text`` with variables bound to Fractions."""

    node = _parse(text)
    frac_env = {name: Fraction(value) for name, value in env.items()}
    return _eval_node(node, frac_env)


def evaluate_int(text: str, env: dict[str, Fraction | int]) -> int:
    """Evaluate ``text`` and require an integer result."""

    value = evaluate(text, env)
    if value.denominator != 1:
        raise ExactExprError(f"expression {text!r} is not an integer: {value}")
    return value.numerator


def expression_variables(text: str) -> tuple[str, ...]:
    """Return the sorted distinct variable names appearing in ``text``."""

    node = _parse(text)
    names: set[str] = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Name):
            names.add(child.id)
    return tuple(sorted(names))


def polynomial(text: str) -> Polynomial:
    """Return the normalized (expanded) polynomial for ``text``."""

    return _prune(_poly_node(_parse(text)))


def polynomials_equal(left_text: str, right_text: str) -> bool:
    """Exact polynomial identity check."""

    return polynomial(left_text) == polynomial(right_text)


def _parse(text: str) -> ast.expr:
    prepared = text.replace("^", "**").replace("−", "-").strip()
    if not prepared:
        raise ExactExprError("empty expression")
    try:
        parsed = ast.parse(prepared, mode="eval")
    except SyntaxError as exc:
        raise ExactExprError(f"could not parse expression {text!r}: {exc}") from exc
    return parsed.body


def _eval_node(node: ast.expr, env: dict[str, Fraction]) -> Fraction:
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, int):
            raise ExactExprError(f"only integer literals are allowed, got {node.value!r}")
        return Fraction(node.value)
    if isinstance(node, ast.Name):
        if node.id not in env:
            raise ExactExprError(f"unbound variable {node.id!r}")
        return env[node.id]
    if isinstance(node, ast.UnaryOp):
        operand = _eval_node(node.operand, env)
        if isinstance(node.op, ast.USub):
            return -operand
        if isinstance(node.op, ast.UAdd):
            return operand
        raise ExactExprError("unsupported unary operator")
    if isinstance(node, ast.BinOp):
        left = _eval_node(node.left, env)
        right = _eval_node(node.right, env)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            if right == 0:
                raise ExactExprError("division by zero")
            return left / right
        if isinstance(node.op, ast.Pow):
            if right.denominator != 1:
                raise ExactExprError("exponent must be an integer")
            exponent = right.numerator
            if exponent < 0 and left == 0:
                raise ExactExprError("zero raised to a negative exponent")
            return left**exponent
        raise ExactExprError("unsupported binary operator")
    if isinstance(node, ast.Call):
        # Curriculum juxtaposition: n(n+1) / (k+1)(k+2) means multiplication.
        if node.keywords or len(node.args) != 1:
            raise ExactExprError("juxtaposition must have exactly one factor")
        return _eval_node(node.func, env) * _eval_node(node.args[0], env)
    raise ExactExprError(f"unsupported expression node {type(node).__name__}")


def _poly_node(node: ast.expr) -> Polynomial:
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, int):
            raise ExactExprError(f"only integer literals are allowed, got {node.value!r}")
        return {_CONST: Fraction(node.value)}
    if isinstance(node, ast.Name):
        return {((node.id, 1),): Fraction(1)}
    if isinstance(node, ast.UnaryOp):
        operand = _poly_node(node.operand)
        if isinstance(node.op, ast.USub):
            return {key: -value for key, value in operand.items()}
        if isinstance(node.op, ast.UAdd):
            return operand
        raise ExactExprError("unsupported unary operator")
    if isinstance(node, ast.BinOp):
        if isinstance(node.op, ast.Add):
            return _padd(_poly_node(node.left), _poly_node(node.right))
        if isinstance(node.op, ast.Sub):
            right = _poly_node(node.right)
            return _padd(_poly_node(node.left), {key: -value for key, value in right.items()})
        if isinstance(node.op, ast.Mult):
            return _pmul(_poly_node(node.left), _poly_node(node.right))
        if isinstance(node.op, ast.Div):
            divisor = _prune(_poly_node(node.right))
            if set(divisor) - {_CONST}:
                raise ExactExprError("polynomial division only by a constant")
            constant = divisor.get(_CONST, Fraction(0))
            if constant == 0:
                raise ExactExprError("division by zero")
            return {key: value / constant for key, value in _poly_node(node.left).items()}
        if isinstance(node.op, ast.Pow):
            exponent = evaluate(ast.unparse(node.right), {})
            if exponent.denominator != 1 or exponent.numerator < 0:
                raise ExactExprError("polynomial exponent must be a nonnegative integer")
            result: Polynomial = {_CONST: Fraction(1)}
            base = _poly_node(node.left)
            for _ in range(exponent.numerator):
                result = _pmul(result, base)
            return result
        raise ExactExprError("unsupported binary operator")
    if isinstance(node, ast.Call):
        if node.keywords or len(node.args) != 1:
            raise ExactExprError("juxtaposition must have exactly one factor")
        return _pmul(_poly_node(node.func), _poly_node(node.args[0]))
    raise ExactExprError(f"unsupported expression node {type(node).__name__}")


def _padd(left: Polynomial, right: Polynomial) -> Polynomial:
    result = dict(left)
    for key, value in right.items():
        result[key] = result.get(key, Fraction(0)) + value
    return _prune(result)


def _pmul(left: Polynomial, right: Polynomial) -> Polynomial:
    result: Polynomial = {}
    for left_key, left_value in left.items():
        for right_key, right_value in right.items():
            powers: dict[str, int] = dict(left_key)
            for name, exponent in right_key:
                powers[name] = powers.get(name, 0) + exponent
            key: Monomial = tuple(sorted(powers.items()))
            result[key] = result.get(key, Fraction(0)) + left_value * right_value
    return _prune(result)


def _prune(poly: Polynomial) -> Polynomial:
    return {key: value for key, value in poly.items() if value != 0}
