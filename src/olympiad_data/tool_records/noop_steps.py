"""Arithmetic steps that do nothing (DESIGN-GUIDE N-45), one home for the compiler and the design checker.

An emitter writes a general form (`a1 + (n - 1) * d`, `(v - r1) * (v - r2)`, `e % p ** k`); a question that
states a 0 or a 1 for one of its parts turns a step into a no-op (`0 + (n - 1) * d`, `(v - 0)`, `p ** 1`).
No careful engineer writes those, and a model trained on them learns to. Two consumers:

- `ops/compile.py` folds each no-op step out of every compiled program (`fold`), the way the canonical printer
  fixes a print quirk once for every emitter (N-41). It does not fold a product with the question's 0 (the other
  factor would stop reaching the program): the emitter that would write one steps aside (`_pfr_vieta` at a root
  0, `arith._at_inline` at a value 0), so another emitter serves that question;
- `scripts/trace_design/check_programs.py` reports what is left (`noop_literal`).

A step the question itself writes (`10^{1}`, `1x`, `+ 0`, `3 \\cdot 0`) is the question's operation and stays.
"""
from __future__ import annotations

import ast
import re

_NUMBER_WRAPPERS = ("sympy.Integer", "sympy.Rational", "Fraction", "fractions.Fraction", "sympy.S")


def unit_literal(node: ast.AST) -> int | None:
    """0 or 1 when the node is that literal (`1`, `(1)`, `sympy.Integer(1)`, `sympy.Rational(0)`, `Fraction(1)`,
    `sympy.Rational(1, 1)`), else None. `True`/`False` are not numbers here."""
    if isinstance(node, ast.Constant) and type(node.value) is int and node.value in (0, 1):
        return node.value
    if isinstance(node, ast.Call) and ast.unparse(node.func) in _NUMBER_WRAPPERS and not node.keywords \
            and 1 <= len(node.args) <= 2 and all(isinstance(a, ast.Constant) and type(a.value) is int for a in node.args):
        num = node.args[0].value
        den = node.args[1].value if len(node.args) == 2 else 1
        if den == 1 and num in (0, 1):
            return num
    return None


# The steps that do nothing (op, literal, literal side): the identities `x * 1`, `1 * x`, `x + 0`, `0 + x`, `x - 0`,
# `x ** 1`, `x // 1`, `x / 1`, and `1 ** k`, which is 1 whatever k is.
NOOP_STEPS = {("Mult", 1, "left"), ("Mult", 1, "right"), ("Add", 0, "left"), ("Add", 0, "right"), ("Sub", 0, "right"),
              ("Pow", 1, "right"), ("FloorDiv", 1, "right"), ("Div", 1, "right"), ("Pow", 1, "left")}


def dead_steps(tree: ast.AST) -> list:
    """(node, the 0 or 1 literal as text, op name, literal side, noop) of each arithmetic step that does nothing:
    a no-op step (NOOP_STEPS) or a product with 0 (`x * 0`, the value no longer depends on x)."""
    out = []
    for n in ast.walk(tree):
        if not isinstance(n, ast.BinOp):
            continue
        op = type(n.op).__name__
        for side, lit in (("right", unit_literal(n.right)), ("left", unit_literal(n.left))):
            if lit is None:
                continue
            if (op, lit, side) in NOOP_STEPS:
                out.append((n, str(lit), op, side, True))
                break
            if op == "Mult" and lit == 0:
                out.append((n, "0", op, side, False))
                break
    return out


# How a question writes each step, as a regex over its text: the same operator next to the same 0 or 1.
# A number boundary keeps `10`, `0.1`, `1,000` out; `1x`, `1(`, `1\sqrt` are a written coefficient 1.
_NB = r"(?<![\d.,])"
_NA = r"(?![\d.,]*\d)"
_MUL = r"(?:\\cdot|\\times|×|·|\*)"
_STEP_WRITTEN = {
    ("Mult", 1): re.compile(rf"{_NB}1\s*{_MUL}|{_MUL}\s*1{_NA}|{_NB}1(?=[^\W\d_]|[(\\])(?!\\(?:pmod|bmod|mod|equiv))"),
    ("Mult", 0): re.compile(rf"{_NB}0\s*{_MUL}|{_MUL}\s*0{_NA}|{_NB}0(?=[^\W\d_]|[(\\])(?!\\(?:pmod|bmod|mod|equiv))"),
    ("Add", 0): re.compile(rf"{_NB}0\s*\+|\+\s*0{_NA}"),
    ("Sub", 0): re.compile(rf"[-−–]\s*0{_NA}"),
    ("Pow", 1): re.compile(rf"\^\s*\{{?\s*1\s*\}}?{_NA}|\*\*\s*1{_NA}"),
    ("Pow", 1, "left"): re.compile(rf"{_NB}1\s*(?:\^|\*\*)"),
    ("FloorDiv", 1): re.compile(rf"(?:/|÷|\\div)\s*1{_NA}|\\frac\{{[^{{}}]*\}}\{{1\}}"),
    ("Div", 1): re.compile(rf"(?:/|÷|\\div)\s*1{_NA}|\\frac\{{[^{{}}]*\}}\{{1\}}"),
}


def question_writes_step(question: str, op: str, lit: str, side: str = "right") -> bool:
    """Whether the question itself writes the step `op` with `lit` on `side` (`10^{1}`, `1x`, `+ 0`, `1^k`,
    `3 \\cdot 0`): then the step is the question's operation; otherwise the program substituted the literal into a
    general form (N-45)."""
    rx = _STEP_WRITTEN.get((op, int(lit), side)) or _STEP_WRITTEN.get((op, int(lit)))
    return bool(rx and rx.search(question))


class _Fold(ast.NodeTransformer):
    """Bottom-up: each no-op step the question does not write becomes its other operand (`1 ** k` becomes 1).
    A fold must not leave a double sign (N-38): the canonical printer writes the product (−1)(−4) as
    `- 1 * -4`, and folding `1 *` leaves `- -4`; a sign the fold exposes is merged (`a - -b` is `a + b`,
    `a + -b` is `a - b`), as the printer merges `(t - -1)` into `(t + 1)`."""

    def __init__(self, question: str) -> None:
        self.question, self.folded, self.exposed = question, [], set()

    def visit_BinOp(self, node):
        self.generic_visit(node)
        op = type(node.op).__name__
        if op in ("Add", "Sub") and id(node.right) in self.exposed and isinstance(node.right, ast.UnaryOp) \
                and isinstance(node.right.op, ast.USub):
            node = ast.BinOp(node.left, ast.Sub() if op == "Add" else ast.Add(), node.right.operand)
            op = type(node.op).__name__
        for side, keep in (("right", node.left), ("left", node.right)):
            lit = unit_literal(node.right if side == "right" else node.left)
            if lit is None or (op, lit, side) not in NOOP_STEPS or question_writes_step(self.question, op, str(lit), side):
                continue
            self.folded.append(str(lit))
            out = ast.Constant(1) if (op, side) == ("Pow", "left") else keep
            self.exposed.add(id(out))
            return out
        return node


def fold(source: str, question: str) -> tuple:
    """(source with every no-op step the question does not write folded out, the 0/1 literals folded). The
    folded literals are question numbers the program no longer writes: the compiler counts them as consumed
    (`Prog.consumed`), as it counts the `= 0` of `sympy.solve(lhs, x)`."""
    tree = ast.parse(source)
    f = _Fold(question)
    tree = ast.fix_missing_locations(f.visit(tree))
    return (ast.unparse(tree) if f.folded else source), tuple(f.folded)


def dropped_numbers(question: str, before: str, after: str, folded: tuple) -> list:
    """The question numbers `before` writes and `after` no longer writes anywhere, read the way the L30
    grounding check reads them (`binding.static_problems`): `14 * 1 ** 2` folds to `14` and drops the question's
    exponent 2. A constant of the emitter's own formula (Euclid's `n ** 2`) is no question number, and the
    folded 0s and 1s are consumed, not dropped."""
    from olympiad_data.tool_records import binding as B  # binding imports lane_spec, which the compiler imports first
    from olympiad_data.tool_records import lane_spec as LS

    had, has = set(LS.python_numbers(before)), set(LS.python_numbers(after))
    return [qn.text for qn in B.Atoms.of(question).nums
            if qn.merged not in folded and qn.found_in(had) and not qn.found_in(has)]


def _bare_value(node: ast.AST) -> bool:
    """A number the program only writes down: a constant, a signed constant, or a number wrapper of constants."""
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        return _bare_value(node.operand)
    return (isinstance(node, ast.Call) and ast.unparse(node.func) in _NUMBER_WRAPPERS and not node.keywords
            and all(isinstance(a, ast.Constant) for a in node.args))


def computes_nothing(source: str) -> bool:
    """Whether the program's one print prints a bare value. A fold can leave one (`print(4 * 1)` for `4x` at
    x = 1 becomes `print(4)`); that program states its answer, so another emitter must serve the question."""
    prints = [n for n in ast.walk(ast.parse(source))
              if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "print"]
    return len(prints) == 1 and len(prints[0].args) == 1 and _bare_value(prints[0].args[0])
