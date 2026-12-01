"""Safe proposition trees for the proof IR.

The arithmetic IR (:mod:`olympiad_data.ir.expr`) represents *what a record
computes*. This module represents *what a record claims*. It follows the same
discipline for the same reasons: a small recursive-descent parser (no ``eval``,
no ``ast`` execution surface), immutable node dataclasses, exact evaluation over
``Fraction``, and ONE canonical text form so equality and hashing are well
defined.

The scope rule is deliberate and load-bearing (design decision D2):

    **The proposition language is exactly what the discharge backends can
    decide.**

So quantifiers are BOUNDED only. There is no node for "for every integer n",
because nothing can check one. An unbounded universal claim is reachable in the
proof IR only through a ``CaseSplit`` (residues, discharged by
``modular_branch_exhaustive``) or an ``Induction`` (discharged as base + step).
That keeps the invariant that **no node exists that nothing can check**, which
is what stops this language from drifting into wishful notation.

Grammar (connectives are listed loosest-binding first)::

    prop     : quant | implies
    quant    : ('∀' | '∃') NAME '∈' domain ':' prop
    implies  : disj ('→' implies)?                  # right-associative
    disj     : conj ('∨' conj)*
    conj     : unary ('∧' unary)*
    unary    : '¬' unary | atom
    atom     : '(' prop ')' | compare | divides | congruent | member
    compare  : expr ('=' | '≠' | '<' | '≤' | '>' | '≥') expr
    divides  : expr '∣' expr
    congruent: expr '≡' expr '(' 'mod' expr ')'
    member   : expr '∈' domain
    domain   : '{' expr (',' expr)* '}' | '[' expr '..' expr ']' | 'ℤ/' expr

``expr`` is an arithmetic expression parsed by :mod:`olympiad_data.ir.expr` —
the proof IR embeds the arithmetic IR rather than replacing it (design decision
D1), so computation inside a proof is the node type that is already certified.

ASCII aliases accepted on input and normalized on output: ``!=`` ``<=`` ``>=``
``->`` ``/\\`` ``\\/`` ``~`` ``|`` ``forall`` ``exists`` ``in``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction
from typing import Iterator, Mapping

from olympiad_data.ir.expr import (
    Expr,
    IREvaluationError,
    IRSyntaxError,
    evaluate,
    free_variables as expr_free_variables,
    parse_expression,
    render_expression,
)
from olympiad_data.ir.values import format_number

__all__ = [
    "PropSyntaxError",
    "PropEvaluationError",
    "Prop",
    "Domain",
    "FiniteSet",
    "IntRange",
    "Residues",
    "Compare",
    "Divides",
    "Congruent",
    "Member",
    "Not",
    "And",
    "Or",
    "Implies",
    "Forall",
    "Exists",
    "parse_prop",
    "render_prop",
    "canonicalize_prop",
    "evaluate_prop",
    "free_variables",
    "bound_variables",
    "domain_values",
    "MAX_DOMAIN_SIZE",
    "COMPARE_OPS",
]


class PropSyntaxError(ValueError):
    """Raised when a proposition fails to parse."""


class PropEvaluationError(ValueError):
    """Raised when a proposition cannot be decided exactly."""


#: Enumeration cap for a bounded quantifier or a finite domain. Matches
#: ``z3_backend._MAX_BOUNDED_DOMAIN_SIZE`` so the two verification paths agree
#: on what counts as "bounded". Exceeding it RAISES — this module never
#: silently samples a domain it cannot enumerate.
MAX_DOMAIN_SIZE = 10_000

#: Canonical comparison glyphs, in the order the tokenizer must try them.
COMPARE_OPS = ("=", "≠", "≤", "≥", "<", ">")

_IDENT_RE = re.compile(r"[a-z][a-z0-9_]*\Z")


# --------------------------------------------------------------------------
# Domains
# --------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class FiniteSet:
    """An explicit finite set of exact values: ``{0, 1, 4}``."""

    values: tuple[Fraction, ...]

    def __post_init__(self) -> None:
        if not self.values:
            raise PropSyntaxError("finite set domain must be non-empty")
        if len(self.values) > MAX_DOMAIN_SIZE:
            raise PropSyntaxError(
                f"finite set of {len(self.values)} exceeds MAX_DOMAIN_SIZE "
                f"{MAX_DOMAIN_SIZE}"
            )


@dataclass(frozen=True, slots=True)
class IntRange:
    """An inclusive integer interval: ``[0..8]``."""

    lo: int
    hi: int

    def __post_init__(self) -> None:
        if self.lo > self.hi:
            raise PropSyntaxError(f"empty integer range [{self.lo}..{self.hi}]")
        if self.hi - self.lo + 1 > MAX_DOMAIN_SIZE:
            raise PropSyntaxError(
                f"integer range [{self.lo}..{self.hi}] exceeds MAX_DOMAIN_SIZE "
                f"{MAX_DOMAIN_SIZE}"
            )


@dataclass(frozen=True, slots=True)
class Residues:
    """The complete residue system mod ``modulus``: ``ℤ/9`` is ``{0..8}``."""

    modulus: int

    def __post_init__(self) -> None:
        if self.modulus < 1:
            raise PropSyntaxError(f"residue modulus must be >= 1, got {self.modulus}")
        if self.modulus > MAX_DOMAIN_SIZE:
            raise PropSyntaxError(
                f"modulus {self.modulus} exceeds MAX_DOMAIN_SIZE {MAX_DOMAIN_SIZE}"
            )


Domain = FiniteSet | IntRange | Residues


def domain_values(domain: Domain) -> tuple[Fraction, ...]:
    """Every element of a bounded domain, in canonical order."""

    if isinstance(domain, FiniteSet):
        return domain.values
    if isinstance(domain, IntRange):
        return tuple(Fraction(v) for v in range(domain.lo, domain.hi + 1))
    if isinstance(domain, Residues):
        return tuple(Fraction(v) for v in range(domain.modulus))
    raise PropEvaluationError(f"unknown domain {domain!r}")


def render_domain(domain: Domain) -> str:
    if isinstance(domain, FiniteSet):
        return "{" + ", ".join(format_number(v) for v in domain.values) + "}"
    if isinstance(domain, IntRange):
        return f"[{domain.lo}..{domain.hi}]"
    if isinstance(domain, Residues):
        return f"ℤ/{domain.modulus}"
    raise PropSyntaxError(f"unknown domain {domain!r}")


# --------------------------------------------------------------------------
# Nodes
# --------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Compare:
    """``left OP right`` for OP in :data:`COMPARE_OPS`."""

    op: str
    left: Expr
    right: Expr

    def __post_init__(self) -> None:
        if self.op not in COMPARE_OPS:
            raise PropSyntaxError(f"unknown comparison {self.op!r}")


@dataclass(frozen=True, slots=True)
class Divides:
    """``divisor ∣ dividend`` over integers."""

    divisor: Expr
    dividend: Expr


@dataclass(frozen=True, slots=True)
class Congruent:
    """``left ≡ right (mod modulus)`` over integers."""

    left: Expr
    right: Expr
    modulus: Expr


@dataclass(frozen=True, slots=True)
class Member:
    """``element ∈ domain`` over a bounded domain."""

    element: Expr
    domain: Domain


@dataclass(frozen=True, slots=True)
class Not:
    operand: "Prop"


@dataclass(frozen=True, slots=True)
class And:
    """N-ary conjunction. Nested ``And`` is flattened at construction so the
    canonical rendering is a fixed point. Operand ORDER is preserved — it is
    semantic for trace determinism, exactly as ``a + b`` is not reordered."""

    operands: tuple["Prop", ...]

    def __post_init__(self) -> None:
        flat: list[Prop] = []
        for operand in self.operands:
            if isinstance(operand, And):
                flat.extend(operand.operands)
            else:
                flat.append(operand)
        if len(flat) < 2:
            raise PropSyntaxError("And needs at least 2 operands")
        object.__setattr__(self, "operands", tuple(flat))


@dataclass(frozen=True, slots=True)
class Or:
    """N-ary disjunction; flattened like :class:`And`."""

    operands: tuple["Prop", ...]

    def __post_init__(self) -> None:
        flat: list[Prop] = []
        for operand in self.operands:
            if isinstance(operand, Or):
                flat.extend(operand.operands)
            else:
                flat.append(operand)
        if len(flat) < 2:
            raise PropSyntaxError("Or needs at least 2 operands")
        object.__setattr__(self, "operands", tuple(flat))


@dataclass(frozen=True, slots=True)
class Implies:
    antecedent: "Prop"
    consequent: "Prop"


@dataclass(frozen=True, slots=True)
class Forall:
    """``∀ var ∈ domain: body`` — BOUNDED. See the module docstring."""

    var: str
    domain: Domain
    body: "Prop"

    def __post_init__(self) -> None:
        if _IDENT_RE.match(self.var) is None:
            raise PropSyntaxError(
                f"invalid bound variable {self.var!r} (must match [a-z][a-z0-9_]*)"
            )


@dataclass(frozen=True, slots=True)
class Exists:
    """``∃ var ∈ domain: body`` — BOUNDED."""

    var: str
    domain: Domain
    body: "Prop"

    def __post_init__(self) -> None:
        if _IDENT_RE.match(self.var) is None:
            raise PropSyntaxError(
                f"invalid bound variable {self.var!r} (must match [a-z][a-z0-9_]*)"
            )


Prop = (
    Compare
    | Divides
    | Congruent
    | Member
    | Not
    | And
    | Or
    | Implies
    | Forall
    | Exists
)


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------

# Loosest binding first. A child is parenthesized when its precedence is
# strictly below the level its parent position requires.
_PREC = {
    Forall: 0,
    Exists: 0,
    Implies: 1,
    Or: 2,
    And: 3,
    Not: 4,
}


def _prec(node: Prop) -> int:
    return _PREC.get(type(node), 5)


def _wrap(node: Prop, min_prec: int) -> str:
    text = render_prop(node)
    return f"({text})" if _prec(node) < min_prec else text


def render_prop(node: Prop) -> str:
    """The ONE canonical text form. ``parse_prop(render_prop(p))`` recovers
    ``p``, and rendering is a fixed point."""

    if isinstance(node, Compare):
        return (
            f"{render_expression(node.left)} {node.op} "
            f"{render_expression(node.right)}"
        )
    if isinstance(node, Divides):
        return (
            f"{render_expression(node.divisor)} ∣ "
            f"{render_expression(node.dividend)}"
        )
    if isinstance(node, Congruent):
        return (
            f"{render_expression(node.left)} ≡ {render_expression(node.right)} "
            f"(mod {render_expression(node.modulus)})"
        )
    if isinstance(node, Member):
        return f"{render_expression(node.element)} ∈ {render_domain(node.domain)}"
    if isinstance(node, Not):
        # Always parenthesized. ``¬x < 0`` parses correctly but reads to a human
        # auditor as ``(¬x) < 0``, and these traces get read by hand.
        return f"¬({render_prop(node.operand)})"
    if isinstance(node, And):
        return " ∧ ".join(_wrap(op, 4) for op in node.operands)
    if isinstance(node, Or):
        return " ∨ ".join(_wrap(op, 3) for op in node.operands)
    if isinstance(node, Implies):
        return f"{_wrap(node.antecedent, 2)} → {_wrap(node.consequent, 1)}"
    if isinstance(node, Forall):
        return f"∀{node.var}∈{render_domain(node.domain)}: {render_prop(node.body)}"
    if isinstance(node, Exists):
        return f"∃{node.var}∈{render_domain(node.domain)}: {render_prop(node.body)}"
    raise PropSyntaxError(f"cannot render {node!r}")


def canonicalize_prop(text: str) -> str:
    """Parse and re-render — the fixed-point normal form of a proposition."""

    return render_prop(parse_prop(text))


# --------------------------------------------------------------------------
# Parsing
# --------------------------------------------------------------------------

# Multi-character aliases are replaced before tokenizing. Order matters:
# longer sequences first so "<=" never tokenizes as "<" then "=".
_ALIASES: tuple[tuple[str, str], ...] = (
    ("<=", "≤"),
    (">=", "≥"),
    ("!=", "≠"),
    ("/=", "≠"),
    ("->", "→"),
    ("=>", "→"),
    ("/\\", "∧"),
    ("\\/", "∨"),
    ("&&", "∧"),
    ("||", "∨"),
)

# Word aliases must not swallow an identifier that merely contains them (``min``
# contains ``in``), so they are matched on word boundaries. ``mod`` is NOT an
# alias — it is a literal keyword inside the congruence modulus group.
_WORD_ALIASES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bforall\b"), "∀"),
    (re.compile(r"\bexists\b"), "∃"),
    (re.compile(r"\bin\b"), "∈"),
)

#: ``(mod m)`` closes a congruence; it is never part of the arithmetic operand
#: to its left, even though it opens a parenthesis.
_MOD_GROUP_RE = re.compile(r"\(\s*mod\b")

#: Characters that terminate an embedded arithmetic expression at depth 0.
#: ``-`` is arithmetic, but ``→`` (its ASCII alias ``->`` is normalized away
#: before tokenizing) is not, which is why the alias pass runs first.
_PROP_BOUNDARY = set("=≠≤≥<>∣≡∈∧∨→¬∀∃:,)}]")


def _normalize(text: str) -> str:
    out = text
    for src, dst in _ALIASES:
        out = out.replace(src, dst)
    for pattern, dst in _WORD_ALIASES:
        out = pattern.sub(dst, out)
    # A bare "|" is divides. "||" was already consumed as ∨ above.
    out = out.replace("|", "∣")
    out = out.replace("~", "¬")
    return out


class _PropParser:
    """Recursive descent over the normalized text.

    Arithmetic operands are not tokenized here: the parser scans the maximal
    arithmetic span and hands the raw slice to
    :func:`olympiad_data.ir.expr.parse_expression`, so there is exactly one
    arithmetic grammar in the codebase.
    """

    def __init__(self, text: str) -> None:
        self.text = text
        self.pos = 0

    # -- low level ------------------------------------------------------

    def _skip_ws(self) -> None:
        while self.pos < len(self.text) and self.text[self.pos].isspace():
            self.pos += 1

    def _peek(self) -> str:
        self._skip_ws()
        return self.text[self.pos] if self.pos < len(self.text) else ""

    def _eat(self, literal: str) -> bool:
        self._skip_ws()
        if self.text.startswith(literal, self.pos):
            self.pos += len(literal)
            return True
        return False

    def _expect(self, literal: str, what: str) -> None:
        if not self._eat(literal):
            raise PropSyntaxError(
                f"expected {literal!r} for {what} at offset {self.pos} "
                f"in {self.text!r}"
            )

    def _at_end(self) -> bool:
        self._skip_ws()
        return self.pos >= len(self.text)

    # -- arithmetic hand-off --------------------------------------------

    def _scan_expr_text(self) -> str:
        """Consume the maximal arithmetic span starting at the cursor.

        Stops at a depth-0 proposition token. Parentheses and brackets opened
        inside the span are consumed with it, so ``(a + b) × c`` scans whole.
        """

        self._skip_ws()
        start = self.pos
        depth = 0
        while self.pos < len(self.text):
            ch = self.text[self.pos]
            if depth == 0 and _MOD_GROUP_RE.match(self.text, self.pos):
                break
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                if depth == 0:
                    break
                depth -= 1
            elif depth == 0 and ch in _PROP_BOUNDARY:
                break
            self.pos += 1
        raw = self.text[start : self.pos].strip()
        if not raw:
            raise PropSyntaxError(
                f"expected an arithmetic expression at offset {start} "
                f"in {self.text!r}"
            )
        return raw

    def _parse_expr(self) -> Expr:
        raw = self._scan_expr_text()
        try:
            return parse_expression(raw)
        except IRSyntaxError as exc:
            raise PropSyntaxError(f"bad arithmetic expression {raw!r}: {exc}") from exc

    # -- domains ---------------------------------------------------------

    def _parse_domain(self) -> Domain:
        self._skip_ws()
        if self._eat("{"):
            values: list[Fraction] = []
            while True:
                raw = self._scan_expr_text()
                try:
                    node = parse_expression(raw)
                    values.append(evaluate(node, {}))
                except (IRSyntaxError, IREvaluationError) as exc:
                    raise PropSyntaxError(
                        f"finite-set element {raw!r} must be a closed exact "
                        f"value: {exc}"
                    ) from exc
                if self._eat(","):
                    continue
                break
            self._expect("}", "finite set")
            return FiniteSet(tuple(values))
        if self._eat("["):
            lo = self._parse_closed_int("integer range lower bound")
            self._expect("..", "integer range")
            hi = self._parse_closed_int("integer range upper bound")
            self._expect("]", "integer range")
            return IntRange(lo, hi)
        if self._eat("ℤ/"):
            return Residues(self._parse_closed_int("residue modulus"))
        raise PropSyntaxError(
            f"expected a bounded domain at offset {self.pos} in {self.text!r}; "
            f"the proof IR has no unbounded domains by design"
        )

    def _parse_closed_int(self, what: str) -> int:
        self._skip_ws()
        start = self.pos
        depth = 0
        while self.pos < len(self.text):
            ch = self.text[self.pos]
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                if depth == 0:
                    break
                depth -= 1
            elif depth == 0 and (ch in _PROP_BOUNDARY or self.text.startswith("..", self.pos)):
                break
            self.pos += 1
        raw = self.text[start : self.pos].strip()
        try:
            value = evaluate(parse_expression(raw), {})
        except (IRSyntaxError, IREvaluationError) as exc:
            raise PropSyntaxError(f"{what} {raw!r} must be a closed value: {exc}") from exc
        if value.denominator != 1:
            raise PropSyntaxError(f"{what} must be an integer, got {format_number(value)}")
        return value.numerator

    # -- proposition grammar ---------------------------------------------

    def parse(self) -> Prop:
        node = self.prop()
        if not self._at_end():
            raise PropSyntaxError(
                f"trailing text {self.text[self.pos:]!r} in {self.text!r}"
            )
        return node

    def prop(self) -> Prop:
        self._skip_ws()
        if self._eat("∀"):
            return self._quantifier(Forall)
        if self._eat("∃"):
            return self._quantifier(Exists)
        return self.implies()

    def _quantifier(self, ctor: type) -> Prop:
        self._skip_ws()
        start = self.pos
        while self.pos < len(self.text) and (
            self.text[self.pos].isalnum() or self.text[self.pos] == "_"
        ):
            self.pos += 1
        var = self.text[start : self.pos]
        if not var:
            raise PropSyntaxError(f"quantifier needs a variable in {self.text!r}")
        self._expect("∈", "quantifier domain")
        domain = self._parse_domain()
        self._expect(":", "quantifier body")
        return ctor(var, domain, self.prop())

    def implies(self) -> Prop:
        left = self.disjunction()
        if self._eat("→"):
            return Implies(left, self.prop())  # right-associative
        return left

    def disjunction(self) -> Prop:
        operands = [self.conjunction()]
        while self._eat("∨"):
            operands.append(self.conjunction())
        return operands[0] if len(operands) == 1 else Or(tuple(operands))

    def conjunction(self) -> Prop:
        operands = [self.unary()]
        while self._eat("∧"):
            operands.append(self.unary())
        return operands[0] if len(operands) == 1 else And(tuple(operands))

    def unary(self) -> Prop:
        if self._eat("¬"):
            return Not(self.unary())
        return self.atom()

    def atom(self) -> Prop:
        self._skip_ws()
        if self._peek() == "(" and self._group_is_prop():
            self._expect("(", "parenthesized proposition")
            node = self.prop()
            self._expect(")", "parenthesized proposition")
            return node
        left = self._parse_expr()
        self._skip_ws()
        for op in COMPARE_OPS:
            if self._eat(op):
                return Compare(op, left, self._parse_expr())
        if self._eat("∣"):
            return Divides(left, self._parse_expr())
        if self._eat("≡"):
            right = self._parse_expr()
            self._expect("(", "congruence modulus")
            self._expect("mod", "congruence modulus")
            modulus = self._parse_expr()
            self._expect(")", "congruence modulus")
            return Congruent(left, right, modulus)
        if self._eat("∈"):
            return Member(left, self._parse_domain())
        raise PropSyntaxError(
            f"expected a relation after {render_expression(left)!r} at offset "
            f"{self.pos} in {self.text!r}"
        )

    def _group_is_prop(self) -> bool:
        """Disambiguate ``(x + 1 = 2) ∧ …`` from ``(x + 1) × 2 = 6``.

        Scans the balanced group at the cursor and reports whether it contains
        a proposition token at ITS top level. Deterministic — no backtracking,
        no exception-driven retry.
        """

        depth = 0
        index = self.pos
        while index < len(self.text):
            ch = self.text[index]
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                depth -= 1
                if depth == 0:
                    return False
            elif depth == 1 and ch in _PROP_BOUNDARY and ch not in ",)}]":
                return True
            index += 1
        raise PropSyntaxError(f"unbalanced parentheses in {self.text!r}")


def parse_prop(text: str) -> Prop:
    """Parse a proposition. Raises :class:`PropSyntaxError` on any bad input."""

    if not isinstance(text, str) or not text.strip():
        raise PropSyntaxError("empty proposition")
    return _PropParser(_normalize(text)).parse()


# --------------------------------------------------------------------------
# Evaluation
# --------------------------------------------------------------------------


def _integral(value: Fraction, what: str) -> int:
    if value.denominator != 1:
        raise PropEvaluationError(
            f"{what} requires an integer, got {format_number(value)}"
        )
    return value.numerator


def evaluate_prop(node: Prop, env: Mapping[str, Fraction]) -> bool:
    """Decide a proposition exactly over a name -> Fraction environment.

    Bounded quantifiers are enumerated. Raises :class:`PropEvaluationError`
    rather than guessing — an undecidable or ill-typed proposition is never
    silently ``False``.
    """

    if isinstance(node, Compare):
        left = evaluate(node.left, env)
        right = evaluate(node.right, env)
        if node.op == "=":
            return left == right
        if node.op == "≠":
            return left != right
        if node.op == "<":
            return left < right
        if node.op == "≤":
            return left <= right
        if node.op == ">":
            return left > right
        return left >= right

    if isinstance(node, Divides):
        divisor = _integral(evaluate(node.divisor, env), "divisibility divisor")
        dividend = _integral(evaluate(node.dividend, env), "divisibility dividend")
        if divisor == 0:
            raise PropEvaluationError("divisibility by zero is not a proposition")
        return dividend % divisor == 0

    if isinstance(node, Congruent):
        modulus = _integral(evaluate(node.modulus, env), "congruence modulus")
        if modulus == 0:
            raise PropEvaluationError("congruence modulo zero is not a proposition")
        left = _integral(evaluate(node.left, env), "congruence left side")
        right = _integral(evaluate(node.right, env), "congruence right side")
        return (left - right) % modulus == 0

    if isinstance(node, Member):
        return evaluate(node.element, env) in set(domain_values(node.domain))

    if isinstance(node, Not):
        return not evaluate_prop(node.operand, env)

    if isinstance(node, And):
        return all(evaluate_prop(op, env) for op in node.operands)

    if isinstance(node, Or):
        return any(evaluate_prop(op, env) for op in node.operands)

    if isinstance(node, Implies):
        return (not evaluate_prop(node.antecedent, env)) or evaluate_prop(
            node.consequent, env
        )

    if isinstance(node, (Forall, Exists)):
        values = domain_values(node.domain)
        if len(values) > MAX_DOMAIN_SIZE:  # pragma: no cover - domains cap at build
            raise PropEvaluationError(
                f"domain of {len(values)} exceeds MAX_DOMAIN_SIZE {MAX_DOMAIN_SIZE}"
            )
        local = dict(env)
        if isinstance(node, Forall):
            for value in values:
                local[node.var] = value
                if not evaluate_prop(node.body, local):
                    return False
            return True
        for value in values:
            local[node.var] = value
            if evaluate_prop(node.body, local):
                return True
        return False

    raise PropEvaluationError(f"cannot evaluate {node!r}")


# --------------------------------------------------------------------------
# Structure
# --------------------------------------------------------------------------


def _expressions(node: Prop) -> Iterator[Expr]:
    if isinstance(node, Compare):
        yield node.left
        yield node.right
    elif isinstance(node, Divides):
        yield node.divisor
        yield node.dividend
    elif isinstance(node, Congruent):
        yield node.left
        yield node.right
        yield node.modulus
    elif isinstance(node, Member):
        yield node.element


def _subprops(node: Prop) -> Iterator[Prop]:
    if isinstance(node, Not):
        yield node.operand
    elif isinstance(node, (And, Or)):
        yield from node.operands
    elif isinstance(node, Implies):
        yield node.antecedent
        yield node.consequent
    elif isinstance(node, (Forall, Exists)):
        yield node.body


def free_variables(node: Prop) -> tuple[str, ...]:
    """Names the proposition reads from its environment, in first-seen order.

    Quantifier-bound variables are excluded — they are supplied by enumeration,
    not by the record.
    """

    seen: list[str] = []

    def walk(current: Prop, bound: frozenset[str]) -> None:
        for expression in _expressions(current):
            for name in expr_free_variables(expression):
                if name not in bound and name not in seen:
                    seen.append(name)
        if isinstance(current, (Forall, Exists)):
            walk(current.body, bound | {current.var})
            return
        for child in _subprops(current):
            walk(child, bound)

    walk(node, frozenset())
    return tuple(seen)


def bound_variables(node: Prop) -> tuple[str, ...]:
    """Quantifier-bound names, in first-seen order."""

    seen: list[str] = []

    def walk(current: Prop) -> None:
        if isinstance(current, (Forall, Exists)) and current.var not in seen:
            seen.append(current.var)
        for child in _subprops(current):
            walk(child)

    walk(node)
    return tuple(seen)
