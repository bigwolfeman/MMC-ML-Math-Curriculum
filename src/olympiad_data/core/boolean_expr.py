"""Small exact Boolean-expression parser and truth-table evaluator."""

from __future__ import annotations

import re
from dataclasses import dataclass
from itertools import product
from typing import Mapping


Ast = tuple[str, object, object] | tuple[str, object] | tuple[str, str] | tuple[str, bool]

_TOKEN_RE = re.compile(r"\s*(<->|->|[()!&|^]|[A-Za-z][A-Za-z0-9_]*|[01])")


@dataclass(slots=True)
class _Parser:
    tokens: tuple[str, ...]
    index: int = 0

    def parse(self) -> Ast:
        expr = self._iff()
        if self.index != len(self.tokens):
            raise ValueError(f"unexpected token {self.tokens[self.index]!r}")
        return expr

    def _peek(self) -> str | None:
        return self.tokens[self.index] if self.index < len(self.tokens) else None

    def _take(self, token: str) -> bool:
        if self._peek() == token:
            self.index += 1
            return True
        return False

    def _iff(self) -> Ast:
        left = self._impl()
        while self._take("<->"):
            left = ("iff", left, self._impl())
        return left

    def _impl(self) -> Ast:
        left = self._or()
        if self._take("->"):
            return ("impl", left, self._impl())
        return left

    def _or(self) -> Ast:
        left = self._xor()
        while self._take("|"):
            left = ("or", left, self._xor())
        return left

    def _xor(self) -> Ast:
        left = self._and()
        while self._take("^"):
            left = ("xor", left, self._and())
        return left

    def _and(self) -> Ast:
        left = self._unary()
        while self._take("&"):
            left = ("and", left, self._unary())
        return left

    def _unary(self) -> Ast:
        if self._take("!"):
            return ("not", self._unary())
        if self._take("("):
            expr = self._iff()
            if not self._take(")"):
                raise ValueError("missing closing parenthesis")
            return expr
        token = self._peek()
        if token is None:
            raise ValueError("unexpected end of expression")
        self.index += 1
        if token in {"1", "T", "True"}:
            return ("const", True)
        if token in {"0", "F", "False"}:
            return ("const", False)
        return ("var", token)


def parse_expr(text: str) -> Ast:
    tokens = tuple(match.group(1) for match in _TOKEN_RE.finditer(text))
    consumed = "".join(match.group(0) for match in _TOKEN_RE.finditer(text))
    if consumed.strip() != text.strip():
        raise ValueError(f"could not tokenize Boolean expression {text!r}")
    if not tokens:
        raise ValueError("Boolean expression cannot be empty")
    return _Parser(tokens).parse()


def eval_expr(expr: Ast | str, assignment: Mapping[str, bool]) -> bool:
    ast = parse_expr(expr) if isinstance(expr, str) else expr
    op = ast[0]
    if op == "const":
        return bool(ast[1])
    if op == "var":
        name = str(ast[1])
        if name not in assignment:
            raise ValueError(f"missing truth assignment for {name}")
        return bool(assignment[name])
    if op == "not":
        return not eval_expr(ast[1], assignment)
    left = eval_expr(ast[1], assignment)
    right = eval_expr(ast[2], assignment)
    if op == "and":
        return left and right
    if op == "or":
        return left or right
    if op == "xor":
        return left != right
    if op == "impl":
        return (not left) or right
    if op == "iff":
        return left == right
    raise ValueError(f"unknown Boolean op {op!r}")


def variables(expr: Ast | str) -> tuple[str, ...]:
    ast = parse_expr(expr) if isinstance(expr, str) else expr
    found: set[str] = set()

    def visit(node: Ast) -> None:
        if node[0] == "var":
            found.add(str(node[1]))
        elif node[0] == "not":
            visit(node[1])
        elif node[0] not in {"const"}:
            visit(node[1])
            visit(node[2])

    visit(ast)
    return tuple(sorted(found))


def assignments(names: tuple[str, ...]) -> tuple[dict[str, bool], ...]:
    return tuple(
        dict(zip(names, values))
        for values in product((False, True), repeat=len(names))
    )


def truth_vector(expr: Ast | str, names: tuple[str, ...] | None = None) -> tuple[bool, ...]:
    ast = parse_expr(expr) if isinstance(expr, str) else expr
    vars_ = variables(ast) if names is None else names
    return tuple(eval_expr(ast, assignment) for assignment in assignments(vars_))


def equivalent(left: str, right: str) -> bool:
    names = tuple(sorted(set(variables(left)) | set(variables(right))))
    return truth_vector(left, names) == truth_vector(right, names)


def classify(expr: str) -> str:
    vector = truth_vector(expr)
    if all(vector):
        return "tautology"
    if not any(vector):
        return "contradiction"
    return "satisfiable"


def complexity(expr: Ast | str) -> int:
    ast = parse_expr(expr) if isinstance(expr, str) else expr
    if ast[0] in {"const", "var"}:
        return 1
    if ast[0] == "not":
        return 1 + complexity(ast[1])
    return 1 + complexity(ast[1]) + complexity(ast[2])


def bool_text(value: bool) -> str:
    return "true" if value else "false"
