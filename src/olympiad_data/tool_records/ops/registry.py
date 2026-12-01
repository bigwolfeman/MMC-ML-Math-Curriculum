"""The op registry (Spec 03 §3.3, task T-241).

An op names one operation a question asks for (`expand`, `solve_for`,
`set_ops`) and owns every honest Python program shape for it. A lane states
the op and its arguments (`op: expand(m1)`, STYLE §8.5); the compiler
(`compile.py`) resolves the arguments, checks them against the op's typed
parameters, picks one emitter by the draw key, and wraps the result in the
op's canonical print (`printer.py`).

The fields are the spec's (§3.3):

- `name`; `params`, a tuple of (name, Type); `result_type`, the Type of the
  value the emitters compute, or a function of the argument types that
  returns it (an op over a structure of names returns names);
- `python_emitters`: one `Emitter` per honest program shape. An emitter is a
  function of its `Arg`s only, returns a `Prog` (the statements before the
  print and the result expression), never prints, and raises
  `NotApplicable` only for a property of the question's text;
- `printer`: the canonical print of `result_type` (`printer.print_statement`),
  applied by the compiler;
- `comparator`: the typed comparator's type for the op's print (`expr`,
  `int`, `record`, ...; STYLE §7), used when the lane block states no `type:`;
- `lean`: the Lean statement builder and proof recipes (Phase 4; None here);
- `parity`: a seeded question generator `(random.Random) -> Case` (or a
  bare `(question, op line)` pair); the parity test compiles every emitter
  on its questions and requires one printed output (and the op's
  `reference`, when given);
- `reference`: the expected stdout computed in-process from the argument
  values, independent of the emitted text (the oracle of an op with one
  emitter, whose parity is otherwise empty);
- `why`: one line: what the op teaches and which question words ask for it;
  `words` lists those words, and each appears in `why`.

Errors are named, each with the admission reject code it becomes:
`UnknownOp` (`unknown_op`), `ArityError` (`op_arity`), `ArgumentTypeError`
(`op_arg_type`), `DuplicateOp` (a second registration of a name).
"""
from __future__ import annotations

import ast
import random
from dataclasses import dataclass, field
from typing import Callable

from olympiad_data.core.text_norm import RENDER_MINUS
from olympiad_data.tool_records.canon_printer import canonical_python
from olympiad_data.tool_records.ops import printer as PR
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.ops.printer import Type, parse_type


class OpError(Exception):
    """An op line that cannot compile. `code` is the admission reject code."""

    code = "op_error"

    def __init__(self, detail: str) -> None:
        super().__init__(f"{self.code}: {detail}")
        self.detail = detail


class UnknownOp(OpError):
    code = "unknown_op"


class ArityError(OpError):
    code = "op_arity"


class ArgumentTypeError(OpError):
    code = "op_arg_type"


class DuplicateOp(OpError):
    code = "duplicate_op"


class NotApplicable(Exception):
    """An emitter does not fit the question's written shape (a property of the
    question text, never of the answer); the compiler picks among the others."""


@dataclass(frozen=True)
class Arg:
    """One resolved argument of an op: its type, its Python source in the
    program (`py`), and the transcriber atom it came from (None for the
    result of a nested op). `name` is the question's name for the object
    when the question gives one (`L` in `L=[a,c]`), else None. A span with
    parts and no single value (a congruence) has no source: `py` raises
    NotApplicable, and an op reads `atom.parts`."""

    type: Type
    source: str | None
    atom: object = None
    name: str | None = None

    @property
    def py(self) -> str:
        if self.source is None:
            raise NotApplicable(f"a {self.type} has parts and no single Python value")
        return self.source

    @property
    def sides(self) -> tuple:
        """(lhs, rhs) Python source of an `Eq` argument, as the question writes them."""
        parts = self.atom.parts if self.atom is not None else ()
        if self.type.name != "Eq" or len(parts) != 2:
            raise NotApplicable(f"not an equation of two sides: {self.type}")
        return parts[0].python(), parts[1].python()

    @property
    def rhs_is_zero(self) -> bool:
        parts = self.atom.parts
        return parts[1].node.kind == "int" and parts[1].node.text == "0"

    def ordered(self) -> str:
        """A structure argument with every `[...]` as a list (the `dN:list` fill)."""
        if self.type.name != "Structure":
            raise NotApplicable(f"not a structure: {self.type}")
        return self.atom.python(ordered=True)

    @property
    def node(self):
        """The parse tree (`transcribe.Node`) of a math-span argument."""
        n = getattr(self.atom, "node", None)
        if n is None or not isinstance(n, TR.Node):
            raise NotApplicable(f"a {self.type} argument has no parse tree")
        return n

    def function(self) -> tuple:
        """(name, variable, body node) of a span `f(x) = <body>` (a declared function letter)."""
        n = self.node
        if n.kind != "rel" or n.text != "=":
            raise NotApplicable("not a function definition `f(x) = ...`")
        lhs, rhs = n.args
        if lhs.kind != "call" or len(lhs.args) != 1 or lhs.args[0].kind != "sym":
            raise NotApplicable("the left side is not `f(x)` with one letter")
        return lhs.text, lhs.args[0].text, rhs


@dataclass(frozen=True)
class Prog:
    """What an emitter writes: statements before the print (canonical Python
    lines, each binding a name read at least twice) and the result expression."""

    lines: tuple
    result: str
    # Question numbers the shape assumes and does not write: notation the call states for it (the `= 0` of
    # `sympy.solve(lhs, x)`, the exponent 2 of `sympy.sqrt_mod`). Never an argument's number: an argument is a
    # given, and the compiler ignores a consumed entry that is one (`compile.given_numbers`, L30), unless the op
    # declares that parameter `determined`.
    consumed: tuple = ()


@dataclass(frozen=True)
class Case:
    """One parity input: the question, the op line, and what the lane block
    states beside it: `declare` (the `declare:` line, `functions=all
    pairs=tuple`) and `wording` (the `wording:` numbers, the `1` of `a_1`)."""

    question: str
    op_line: str
    declare: str = ""
    wording: str = ""


def case(out) -> Case:
    """A parity generator's output as a Case (a bare `(question, op line)` pair is one with nothing declared)."""
    if isinstance(out, Case):
        return out
    question, op_line = out
    return Case(question, op_line)


@dataclass(frozen=True)
class Emitter:
    """One honest program shape of an op. `key` names the shape (`sympy.expand(e)`).

    `loop` (maintainer 2026-10-05, band 35 BFS; STYLE §4.3): the shape holds one search loop, the one statement
    that is not an assignment (`compile.loop_problems` states the form). An emitter that does not declare it
    writes straight-line code (L23)."""

    key: str
    build: Callable[..., Prog]
    loop: bool = False


# ---------------------------------------------------------------- emitter helpers
#
# What every op module needs to write a program from typed atoms: the Python of
# a parse node, the letters it names, a difference that never reads `- -`
# (DESIGN-GUIDE N-38), program names that do not collide with a letter of the
# expression, and a no-op test (N-5, N-28). `program_problems` is the check the
# parity test runs over every emitted program (N-27, N-38).


def src(node) -> str:
    """The canonical Python of a transcriber parse node (sympy style)."""
    return TR.python_of(node)


def letters(node) -> list:
    """The one-letter symbols a parse node names, in first-use order."""
    out = []

    def walk(m):
        if m.kind == "sym" and m.text not in out:
            out.append(m.text)
        for a in m.args:
            if isinstance(a, TR.Node):
                walk(a)
    walk(node)
    return out


def expr(text: str) -> str:
    """One Python expression in the canonical program print (STYLE §4.1)."""
    return canonical_python(text).strip()


def minus(a: str, b: str) -> str:
    """`a - b` as a careful engineer writes it (`b` parenthesized when it is a
    sum). NotApplicable when `b` prints with a leading minus: `lhs - -132` is the
    double minus of N-38, and no emitter writes it."""
    if b.lstrip().startswith("-"):
        raise NotApplicable(f"the subtrahend {b!r} is negative: the difference would print a double minus (N-38)")
    return expr(f"({a}) - ({b})")


def plus(a: str, b: str) -> str:
    """`a + b` as a careful engineer writes it: a `b` whose leading factor has a
    minus sign is subtracted (`a - 9 * 2`, never `a + -9 * 2`, N-38)."""
    return _signed(a, b, subtract=False)


def sub(a: str, b: str) -> str:
    """`a - b` as a careful engineer writes it: a `b` whose leading factor has a
    minus sign is added (`a + 9`, never `a - -9`, N-38). Unlike `minus`, it
    never refuses: a - (-u)·v = a + u·v exactly."""
    return _signed(a, b, subtract=True)


def _signed(a: str, b: str, subtract: bool) -> str:
    node = ast.parse(b, mode="eval").body
    lead, path = node, []
    while isinstance(lead, ast.BinOp) and isinstance(lead.op, (ast.Mult, ast.Div)):
        path.append(lead)
        lead = lead.left
    negative = isinstance(lead, ast.UnaryOp) and isinstance(lead.op, ast.USub)
    if negative:
        if path:
            path[-1].left = lead.operand
            b = ast.unparse(node)
        else:
            b = ast.unparse(lead.operand)
    op = "+" if negative == subtract else "-"
    return expr(f"({a}) {op} ({b})")


def fresh(taken, *names: str) -> tuple:
    """The program names `names`, each suffixed `0` when the expression already
    uses it as a letter (a program name never shadows a question letter it reads)."""
    used = set(taken)
    return tuple(n + "0" if n in used else n for n in names)


def value(node):
    """The sympy value of a parse node."""
    return TR.value_of(node)


def is_zero(node) -> bool:
    return node.kind == "int" and node.text == "0"


def program_problems(body: str) -> list:
    """What no emitted program may hold, as text snippets: a `.args` read (a
    sympy constructor tuple, N-27), and a double sign: `a - -b`, `a + -b`,
    `-(-b)` (N-38)."""
    tree = ast.parse(body)
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Attribute) and n.attr == "args":
            out.append(f"`.args` in {ast.unparse(n)!r} (N-27)")
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub)) and _negative(n.right):
            out.append(f"double sign in {ast.unparse(n)!r} (N-38)")
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub) and _negative(n.operand):
            out.append(f"double sign in {ast.unparse(n)!r} (N-38)")
    return out


def _negative(node) -> bool:
    return (isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub)) or (
        isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and node.value < 0)


# ---------------------------------------------------------------- parity question text
#
# A parity generator writes its questions in the notation the real questions
# use: U+2212 for a minus sign, thousands commas, `3x` for a coefficient.


def signed(n: int) -> str:
    """An integer as a question writes it: `−1,000`, `42`."""
    return f"{RENDER_MINUS}{abs(n):,}" if n < 0 else f"{n:,}"


def plus_term(n: int) -> str:
    """` + n` or ` − |n|`: a question never writes `+ −n`."""
    return f" + {n:,}" if n >= 0 else f" {RENDER_MINUS} {abs(n):,}"


def poly_text(v: str, coeffs: list, power: str = "^") -> str:
    """A polynomial in `v` from its coefficients, highest degree first: zero
    terms dropped, `x` for 1x, `−x` for −1x, `x^2` (or `x²` with power="²")."""
    deg = len(coeffs) - 1
    out = []
    for i, c in enumerate(coeffs):
        k = deg - i
        if c == 0:
            continue
        mono = "" if k == 0 else (v if k == 1 else (f"{v}²" if power == "²" and k == 2 else f"{v}^{k}"))
        mag = f"{abs(c):,}" if (abs(c) != 1 or k == 0) else ""
        sign = (RENDER_MINUS if c < 0 else "") if not out else f" {RENDER_MINUS if c < 0 else '+'} "
        out.append(f"{sign}{mag}{mono}")
    return "".join(out) or "0"


@dataclass(frozen=True)
class Op:
    name: str
    params: tuple  # ((name, Type), ...)
    result_type: object  # Type, or a function (arg types) -> Type
    python_emitters: tuple  # (Emitter, ...)
    comparator: str
    why: str
    words: tuple
    parity: Callable[[random.Random], tuple] | None = None
    reference: Callable[..., str] | None = None
    lean: object = None
    module: str = field(default="", compare=False)
    # The roles of the lane-declared letters the op takes (`declare: letters=w`), in order, after the op line's
    # arguments: names for objects the question does not name (the swap variable of an inverse). The compiler
    # passes the lane's first len(fresh) declared letters as `Symbol` args, or refuses the draw
    # (`undeclared_letter`); `reference` gets the op line's arguments only.
    fresh: tuple = ()
    # (word, param) pairs: the DSL answer may end in `<word> <the value of that argument>`, restating it
    # (16.1 `{1, 3} mod 4`). The compiler reads such a guess through a `read:` line that holds the argument's
    # value as literal text (`compile._restated_read`), so a suffix with any other value does not match.
    restates: tuple = ()
    # (param, reason) pairs (W-OPFIX 2026-11-07, L30): a parameter whose value the op's other arguments fix, so an
    # emitter may leave its number out of the program by naming it in `Prog.consumed` (the last term of an
    # arithmetic series the question lists with its count; the column count of a written matrix). An emitter
    # that leaves one out refuses (`NotApplicable`) a draw where the other arguments do not fix it; the op tests
    # change the value and require the refusal (`test_determined.py`). Every other argument is a given the
    # program writes: a class modulus, a bound, a target. Rejected: letting an emitter consume any argument (v1
    # of the op table), which let 8.3 drop its modulus and check one member of the class (251 rows).
    determined: tuple = ()

    def result_of(self, arg_types: tuple) -> Type:
        rt = self.result_type
        return rt(*arg_types) if callable(rt) and not isinstance(rt, Type) else rt

    def printer(self, arg_types: tuple) -> Callable[[str], str]:
        """The canonical print of this op's result for these argument types: result expression -> `print(...)`."""
        t = self.result_of(arg_types)
        return lambda result: PR.print_statement(t, result)

    def check_args(self, arg_types: tuple) -> None:
        """Raise ArityError or ArgumentTypeError unless the argument types fill the params."""
        if len(arg_types) != len(self.params):
            raise ArityError(f"{self.name} takes {len(self.params)} argument(s) "
                             f"({', '.join(f'{n}: {t}' for n, t in self.params)}), got {len(arg_types)}")
        for i, ((pname, ptype), atype) in enumerate(zip(self.params, arg_types), start=1):
            if not PR.accepts(ptype, atype):
                raise ArgumentTypeError(f"{self.name} argument {i} ({pname}) takes {ptype}, got {atype}")


_REGISTRY: dict = {}


def T(text: str) -> Type:
    """A Type from its text (`T('Set[Str]')`)."""
    return parse_type(text)


def register(factory: Callable[[], Op]) -> Op:
    """Decorator: register the Op the decorated function returns, under its
    `name`, and bind the decorated name to that Op.

        @register
        def expand() -> Op:
            return Op("expand", ...)
    """
    op = factory()
    if not isinstance(op, Op):
        raise TypeError(f"@register expects a function returning an Op, got {type(op).__name__}")
    if not op.python_emitters:
        raise ValueError(f"op {op.name!r} has no emitter")
    missing = [w for w in op.words if w not in op.why]
    if not op.words or missing:
        raise ValueError(f"op {op.name!r}: its `why` line names the question words that ask for it; missing {missing or 'all'}")
    unknown = [p for _, p in op.restates if p not in {n for n, _ in op.params}]
    if unknown:
        raise ValueError(f"op {op.name!r}: `restates` names {unknown}, which are not its parameters")
    bad = [d for d in op.determined if not (isinstance(d, tuple) and len(d) == 2 and d[0] in {n for n, _ in op.params}
                                            and isinstance(d[1], str) and d[1].strip())]
    if bad:
        raise ValueError(f"op {op.name!r}: `determined` holds (parameter, reason) pairs; bad entries {bad}")
    if op.name in _REGISTRY:
        raise DuplicateOp(f"op {op.name!r} is registered twice ({_REGISTRY[op.name].module} and {op.module})")
    _REGISTRY[op.name] = op
    return op


def unregister(name: str) -> None:
    """Remove an op (tests register throwaway ops and must leave the table as they found it)."""
    _REGISTRY.pop(name, None)


def lookup(name: str) -> Op:
    try:
        return _REGISTRY[name]
    except KeyError:
        raise UnknownOp(f"no op named {name!r} (registered: {', '.join(sorted(_REGISTRY)) or 'none'})") from None


def all_ops() -> list:
    return [_REGISTRY[k] for k in sorted(_REGISTRY)]
