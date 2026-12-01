"""Lean statement builders and proof recipes (Spec 03 §3.6; tasks T-401, T-402).

A Lean op lane states WHAT is claimed and names a proof recipe. This module
holds the two halves:

- **Statement builders** write the `theorem t ... := by` line of a record from
  typed arguments. The arguments are Lean terms built from the transcribed
  question (`transcribe.transcribe`): a math span prints through `span_term`,
  a question number through `number_term`, and fixed Lean text (a function
  name, a carrier type) is op text. So every number in a statement comes from
  the question, or from the answer through a hole.

      value_eq(lhs, value, hole_type)          theorem t <binders> : <lhs> = <v>
      value_singleton(set, value, hole_type)   theorem t <binders> : <set> = {<v>}
      value_eqs([(lhs, value, type), ...])     theorem t <binders> : <l1> = <v1> ∧ ...
      crt(var, [(r, m), ...], (R, M) | None)   (∀ x : ℕ, system ↔ x % M = R) ∧ R < M  /  ∀ x : ℕ, system ↔ False
      is_least(set, value, hole_type)          theorem t <binders> : IsLeast <set> <v>
      is_greatest(set, value, hole_type)       theorem t <binders> : IsGreatest <set> <v>
      verdict(prop, holds)                     theorem t <binders> : <prop>   or   ¬ <prop>
      claim(prop)                              theorem t <binders> : <prop>

  A builder returns a `Statement`: the signature line, the hole spans in it as
  a `lane_spec.Match`, and the hole types. `lane_spec.statement_at`,
  `uniqueness_theorem`, `hole_type_theorem` and `uniqueness_part` take a
  builder's statement unchanged. A statement over closed terms also knows its
  own uniqueness proof (STYLE §5.4 pinning forms 1 and 2). Two checks read
  the lane's slot map, which a builder's match does not carry: the witness `w`
  (`Statement.witness`, the op gives the proof) and the refutations of the
  other outcomes (`exclusivity`, the op gives the other outcomes' statements).

- **Proof recipes** are named tactic scripts with typed holes (a witness, a
  bound, a hypothesis number, a hint list). `recipe(name, **holes)` checks
  every hole against its declared kind and returns the tactic lines without
  the 2-space base indent, the same shape as a lane block's `proof:` lines.
  The table with kernel times is `docs/specs/03-tool-program-compiler/lean-recipes.md`.

The printer follows the Lean 4 / Mathlib precedences (`^` 75 right, unary `-`
75, `* / %` 70, `+ -` 65, relations 50, `¬` 40, `∧` 35 right, `∨` 30 right,
`→` 25 right, `↔` 20), parenthesizes an argument unless it is atomic
(`lane_spec.needs_parens`, STYLE §5.2), and treats a binder form (`∀`, `∃`,
`fun`) as extending to the end of the term: it is bare only in the last
position and closes the term to its right.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, replace

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import transcribe as T

# ---------------------------------------------------------------- precedences (Lean 4 / Mathlib)

ATOM = 1024  # a name, a literal, a bracketed group, `|x|`
APP = 1000  # `f x`: an argument of another application needs parentheses
SQRT = 100  # `√x` (Mathlib `prefix:100`)
POW = 75  # `^`, right-associative
NEG = 75  # unary `-`
MUL = 70  # `*`, `/`, `%`
ADD = 65  # `+`, `-`
BIGOP = 67  # `∑ x ∈ s, f` / `∏ x ∈ s, f` (Mathlib: the body and the result at 67)
REL = 50  # `=`, `≠`, `<`, `≤`, `∣`, `∈`, `∉`, `≡ [MOD m]`
NOT = 40  # `¬ p` takes its operand at 40
AND = 35  # `∧`, right-associative
OR = 30  # `∨`, right-associative
IMP = 25  # `→`, right-associative
IFF = 20  # `↔`
BINDER = 0  # `∀ x, p`, `∃ x, p`, `fun x => e`: extend to the end

_RIGHT_ASSOC = {POW, AND, OR, IMP}


class LeanBuildError(ValueError):
    """A builder or recipe was given an argument it has no rule for. `code`
    names the rule, as the transcriber's residue constructs do."""

    def __init__(self, code: str, detail: str) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


@dataclass(frozen=True)
class Term:
    """A Lean term: its text, the precedence of its head, and whether it ends
    in a binder body that would swallow anything written after it."""

    text: str
    prec: int = ATOM
    open_right: bool = False
    top: tuple | None = None  # (left text, operator, right text) of a top-level binary operator
    conjuncts: tuple = ()  # the flat conjuncts of a `conj` term

    @property
    def atomic(self) -> bool:
        return self.prec >= ATOM and not self.open_right

    def arg(self) -> str:
        """The text in argument position (`f x`, `IsLeast S v`)."""
        return self.text if self.atomic else f"({self.text})"

    def at(self, need: int, *, last: bool = False) -> str:
        """The text as an operand that needs precedence `need`. `last`: the
        operand is the rightmost part of its parent, where a binder form may
        stand bare."""
        if self.prec == BINDER:
            return self.text if last else f"({self.text})"
        if self.prec < need or (self.open_right and not last):
            return f"({self.text})"
        return self.text

    def __str__(self) -> str:
        return self.text


def term(text: str) -> Term:
    """Fixed op text (a name, a numeral, a bracketed group) as a term: atomic
    exactly when `lane_spec.needs_parens` says so, else an application."""
    return Term(text, ATOM if not LS.needs_parens(text) else APP)


def ident(name: str) -> Term:
    if not re.fullmatch(r"[A-Za-zΑ-Ωα-ω_][\w.'₀-₉]*", name):
        raise LeanBuildError("bad_identifier", repr(name))
    return Term(name, ATOM)


def binop(a: Term, op: str, b: Term) -> Term:
    """`a op b` with Lean's precedence and associativity for `op`."""
    prec = _BINOPS.get(op)
    if prec is None:
        raise LeanBuildError("unknown_operator", op)
    if prec in _RIGHT_ASSOC:
        left, right = a.at(prec + 1), b.at(prec, last=True)
    elif prec in (REL, IFF):
        left, right = a.at(prec + 1), b.at(prec + 1, last=True)
    else:
        left, right = a.at(prec), b.at(prec + 1, last=True)
    right_open = b.prec == BINDER or (b.open_right and not right.startswith("("))
    return Term(f"{left} {op} {right}", prec, right_open, (left, op, right))


_BINOPS = {"^": POW, "*": MUL, "/": MUL, "%": MUL, "+": ADD, "-": ADD,
           "=": REL, "≠": REL, "<": REL, "≤": REL, ">": REL, "≥": REL, "∣": REL, "∈": REL, "∉": REL,
           "∧": AND, "∨": OR, "→": IMP, "↔": IFF}


def neg(a: Term) -> Term:
    """`-a`, the operand parenthesized below the unary minus (`-(3 * x)`,
    `-x ^ 2`). The question's `-7x` is already `(-7) * x` in the transcript
    (`mul(neg 7, x)`), so it prints `-7 * x`. An operand that starts with `-`
    is parenthesized: `--` opens a Lean comment."""
    inner = a.at(NEG)
    if inner.startswith("-"):
        inner = f"({a.text})"
    return Term(f"-{inner}", NEG)


def dot(t: Term, field: str) -> Term:
    """`t.field` (`(Nat.divisors n).card`, `p.1`): a projection binds tighter than application."""
    if not field.isdigit():
        ident(field)
    return Term(f"{t.arg()}.{field}", ATOM)


def method(t: Term, name: str, *args: Term) -> Term:
    """`t.name a b` (`(Finset.range 12).filter p`)."""
    ident(name)
    return Term(" ".join([f"{t.arg()}.{name}", *(a.arg() for a in args)]), APP)


def fun_(var: str, typ: str, body: Term) -> Term:
    """`fun x : T => body` (extends to the end: parenthesized as an argument)."""
    ident(var)
    return Term(f"fun {var} : {typ} => {body.text}", BINDER)


def big_op(op: str, var: str, finset: Term, body: Term) -> Term:
    """`∑ x ∈ s, f` / `∏ x ∈ s, f`."""
    if op not in ("∑", "∏"):
        raise LeanBuildError("big_operator", op)
    ident(var)
    return Term(f"{op} {var} ∈ {finset.text}, {body.at(BIGOP)}", BIGOP)


def minus(a: Term, b: Term) -> Term:
    """`a - b`, written `a + c` when b is the literal negation `-c`: the form a
    Lean user writes for a factor `(v + 3)`, where `v - -3` is what the
    pretty printer would echo."""
    if b.prec == NEG and b.text.startswith("-"):
        return binop(a, "+", Term(b.text[1:], NEG if b.text[1:2] != "(" else ATOM))
    return binop(a, "-", b)


def app(fn: str, *args: Term) -> Term:
    """`fn a b`: every argument atomic or parenthesized."""
    return Term(" ".join([fn, *(a.arg() for a in args)]), APP)


def ascribe(a: Term, typ: str) -> Term:
    """`(a : T)`."""
    return Term(f"({a.text} : {typ})", ATOM)


def conj(*props: Term) -> Term:
    """`p₁ ∧ p₂ ∧ …` (right-associative). A conjunct that is itself a
    conjunction is spliced in (`a ≤ x ∧ x ≤ b` from a chain, then `∧ v = f`),
    so the result is the flat `p₁ ∧ (p₂ ∧ …)` a Lean user writes, never
    `(p₁ ∧ p₂) ∧ …`."""
    flat = [c for p in props for c in (p.conjuncts or (p,))]
    if not flat:
        raise LeanBuildError("empty_conjunction", "no conjuncts")
    out = flat[-1]
    for p in reversed(flat[:-1]):
        out = binop(p, "∧", out)
    if len(flat) == 1:
        return out
    return Term(out.text, out.prec, out.open_right, out.top, tuple(flat))


def not_(p: Term) -> Term:
    """`¬ p`, parenthesized when `p`'s connective binds looser than `¬`'s
    operand (`¬ (a ∧ b)`); `¬ a = b` and `¬ ∃ x, p` need none."""
    body = p.text if (p.prec >= NOT or p.prec == BINDER) else f"({p.text})"
    return Term(f"¬ {body}", NOT, p.prec == BINDER or (p.open_right and not body.startswith("(")))


def negate(p: Term, style: str = "not") -> Term:
    """The negation of `p`. `style="not"`: `¬ p` (a `P` / `¬ P` verdict pair
    is exclusive by construction, `lane_spec.negation_pair`). `style="rel"`:
    the Mathlib spelling of a negated relation, `a ≠ b` and `a ∉ s`, else
    `¬ p`."""
    if style == "rel":
        flip = {"=": "≠", "∈": "∉"}
        if p.top is not None and p.top[1] in flip:
            left, op, right = p.top
            return Term(f"{left} {flip[op]} {right}", REL, p.open_right, (left, flip[op], right))
        return not_(p)
    if style != "not":
        raise LeanBuildError("negation_style", style)
    return not_(p)


def binder_term(quant: str, names: list, typ: str, body: Term) -> Term:
    """`∀ x y : T, body` / `∃ x y : T, body`."""
    if quant not in ("∀", "∃"):
        raise LeanBuildError("quantifier", quant)
    return Term(f"{quant} {' '.join(names)} : {typ}, {body.text}", BINDER)


def binder_mem(quant: str, var: str, domain: Term, body: Term) -> Term:
    """`∀ x ∈ s, body` / `∃ x ∈ s, body` (a bounded quantifier)."""
    if quant not in ("∀", "∃"):
        raise LeanBuildError("quantifier", quant)
    ident(var)
    return Term(f"{quant} {var} ∈ {domain.text}, {body.text}", BINDER)


def set_sep(var: str, domain: Term, prop: Term) -> Term:
    """`{x ∈ s | prop}` (STYLE §5.6 set-builder over a named domain)."""
    ident(var)
    return Term(f"{{{var} ∈ {domain.text} | {prop.text}}}", ATOM)


def set_of(var: str, typ: str, prop: Term) -> Term:
    """`{var : T | prop}` (STYLE §5.6 set-builder)."""
    return Term(f"{{{var} : {typ} | {prop.text}}}", ATOM)


def extremum_set(objective: Term, variables: list, typ: str, constraints: tuple = (), candidate: str = "v") -> Term:
    """The set of values of an objective (STYLE §5.6, "any other least or
    greatest value"): `{v : T | ∃ x y : T, c₁ ∧ … ∧ v = f}`. The candidate
    variable is `v` unless the caller passes the question's own name (§5.2)."""
    if candidate in variables:
        raise LeanBuildError("candidate_name", f"{candidate!r} is also a bound variable")
    body = conj(*constraints, binop(ident(candidate), "=", objective))
    inner = binder_term("∃", variables, typ, body) if variables else body
    return set_of(candidate, typ, inner)


# ---------------------------------------------------------------- question atoms as Lean terms

def number_term(num: T.Number, signed: bool = True) -> Term:
    """A question number (`nN`): the `sN` reading (with its unary minus) when
    `signed`, else the `qN` magnitude (STYLE §8.4.3)."""
    num.value  # raises transcribe.Unreadable for a number the text does not decide (a comma run)
    if signed and num.negative:
        return Term(f"-{num.merged}", NEG)
    return Term(num.merged, ATOM)


_INT_TYPES = {"ℕ": 0, "ℤ": None}  # Lean integer carrier -> least element it holds (None: no bound)


def structure_terms(atom, carrier: str) -> list:
    """The elements of a question structure (`dN`, `transcribe.StructureAtom`)
    as Lean integer literals of `carrier` (`ℕ` or `ℤ`), in the question's order
    (`S={5,−30,66,55}` gives `5`, `-30`, `66`, `55`). One flat bracket group of
    integers only: a map, a nested group, a name or a fraction is refused
    (`op_arg_type`), and so is a negative element of `ℕ`, so the statement never
    holds a number the question does not write as written."""
    if not isinstance(atom, T.StructureAtom):
        raise LeanOpError("op_arg_type", f"{getattr(atom, 'ref', atom)!r} is not a structure (`dN`)")
    if carrier not in _INT_TYPES:
        raise LeanOpError("op_arg_type", f"a structure's elements are integers of ℕ or ℤ, not {carrier!r}")
    node = atom.node
    if node[0] != "group" or node[2]:
        raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r} is not a flat list or set of numbers")
    out = []
    for item in node[3]:
        if item[0] != "atom" or item[1] != "number":
            raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r}: element {item!r} is not a number")
        text = item[2].replace("−", "-")
        if not re.fullmatch(r"-?\d+", text):
            raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r}: element {text!r} is not an integer")
        low = _INT_TYPES[carrier]
        if low is not None and int(text) < low:
            raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r}: element {text} is not in {carrier}")
        out.append(Term(text, NEG) if text.startswith("-") else Term(text, ATOM))
    if not out:
        raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r} is empty")
    return out


def set_literal(terms: list, carrier: str) -> Term:
    """`({a, b, c} : Set T)`: a set the question lists, ascribed so the
    elements elaborate in its carrier (an argument of `IsLeast`)."""
    return ascribe(Term("{" + ", ".join(t.text for t in terms) + "}", ATOM), f"Set {carrier}")


_REL_LEAN = {"=": "=", "!=": "≠", "<": "<", "<=": "≤", ">": ">", ">=": "≥"}
_FLIP = {">": "<", ">=": "<="}


def span_term(span, *, flip: bool = True, modulus: str = "MOD") -> Term:
    """A transcribed math span (`transcribe.MathSpan` or a `Term` part of one)
    as a Lean term, operands in the question's order. `flip`: write `a > b`
    as `b < a` and `a ≥ b` as `b ≤ a`, the Mathlib convention for statements.
    `modulus`: `MOD` (ℕ) or `ZMOD` (ℤ) for a congruence."""
    node = span.node if isinstance(span, T.Term) else span._node()
    return _node(node, flip, modulus)


def _node(n: T.Node, flip: bool, modulus: str) -> Term:
    k = n.kind
    rec = lambda x: _node(x, flip, modulus)  # noqa: E731
    if k == "int":
        return Term(n.text, ATOM)
    if k == "dec":
        return Term(n.text, ATOM)
    if k == "sym":
        return ident(n.text)
    if k == "const":
        if n.text == "pi":
            return Term("π", ATOM)
        raise LeanBuildError("unsupported_constant", n.text)
    if k == "neg":
        return neg(rec(n.args[0]))
    if k in ("add", "sub", "mul", "div", "mod", "pow"):
        op = {"add": "+", "sub": "-", "mul": "*", "div": "/", "mod": "%", "pow": "^"}[k]
        return binop(rec(n.args[0]), op, rec(n.args[1]))
    if k == "abs":
        return Term(f"|{rec(n.args[0]).text}|", ATOM)
    if k == "sqrt":
        inner = rec(n.args[0])
        return Term(f"√{inner.arg()}", SQRT)
    if k == "call":
        return app(n.text, *(rec(a) for a in n.args))
    if k == "rel":
        a, b = rec(n.args[0]), rec(n.args[1])
        op = n.text
        if flip and op in _FLIP:
            a, b, op = b, a, _FLIP[op]
        return binop(a, _REL_LEAN[op], b)
    if k == "chain":
        ops = n.text.split()
        items = [rec(a) for a in n.args]
        links = []
        for i, op in enumerate(ops):
            a, b = items[i], items[i + 1]
            if flip and op in _FLIP:
                a, b, op = b, a, _FLIP[op]
            links.append(binop(a, _REL_LEAN[op], b))
        return conj(*links)
    if k in ("and", "or"):
        out = rec(n.args[-1])
        for a in reversed(n.args[:-1]):
            out = binop(rec(a), "∧" if k == "and" else "∨", out)
        return out
    if k == "divides":
        return binop(rec(n.args[0]), "∣", rec(n.args[1]))
    if k == "cong" and len(n.args) == 3:
        a, b, m = (rec(x) for x in n.args)
        return Term(f"{a.at(REL + 1)} ≡ {b.at(REL + 1)} [{modulus} {m.arg()}]", REL)
    if k == "tuple":
        return Term("(" + ", ".join(rec(a).text for a in n.args) + ")", ATOM)
    raise LeanBuildError("unsupported_span", f"no Lean rule for a `{k}` node")


@dataclass(frozen=True)
class Lit:
    """A value already written as its Lean literal: what a lane-typed op gets
    (`LANE_TYPED`; `lane_spec.derive_holes` read it from the guess with the
    lane's `type:`, `read:` and `hole-type:`, the template lane's rule)."""

    text: str


def value_literal(value, hole_type: str) -> str:
    """The Lean literal of a predicted value (`lane_spec.lean_literal`: lowest
    terms, `√` and `π` forms, sets ascending, `∅`). A `Lit` is already one."""
    if isinstance(value, Lit):
        return value.text
    return LS.lean_literal(value, hole_type)


# ---------------------------------------------------------------- signatures

@dataclass(frozen=True)
class Binders:
    """The binder groups of a signature, in question order. Hypotheses are
    named `h1`, `h2`, … in order of introduction (STYLE §5.2); `next_h` is the
    number a proof's first new hypothesis takes."""

    groups: tuple = ()
    hyps: int = 0

    def data(self, names: str, typ: str) -> "Binders":
        for nm in names.split():
            ident(nm)
        return Binders(self.groups + (f"({names} : {typ})",), self.hyps)

    def hyp(self, prop: Term) -> "Binders":
        n = self.hyps + 1
        return Binders(self.groups + (f"(h{n} : {prop.text})",), n)

    def inst(self, cls: str) -> "Binders":
        return Binders(self.groups + (f"[{cls}]",), self.hyps)

    @property
    def text(self) -> str:
        return " ".join(self.groups)

    @property
    def next_h(self) -> int:
        return self.hyps + 1


NO_BINDERS = Binders()


@dataclass(frozen=True)
class _Hole:
    k: int
    arg: bool  # in argument position: parenthesized when not atomic (`?(k)`)


@dataclass(frozen=True)
class Statement:
    """What a builder returns. `kind` is the record kind (STYLE §5.3), `form`
    the pinning form of a valued statement (`eq`, `IsLeast`, `IsGreatest`) or
    `prop`. `parts` is the conclusion with its holes left open."""

    kind: str
    form: str
    binders: Binders
    parts: tuple
    holes: tuple = ()
    hole_types: tuple = ()
    # (k, start, end) in the record body of each value a claim's proof writes
    # (STYLE §5.3: a claim's computed values sit in its `have` lines); set by
    # `compile_lean_lane` from the op's `?k` proof slots, read by `answer_marks`.
    proof_holes: tuple = ()

    def conclusion(self, values: list | None = None) -> str:
        vals = list(self.holes) if values is None else list(values)
        out = []
        for p in self.parts:
            if isinstance(p, _Hole):
                v = vals[p.k - 1]
                out.append(LS.paren(v) if p.arg else v)
            else:
                out.append(p)
        return "".join(out)

    @property
    def signature(self) -> str:
        head = f"theorem t {self.binders.text} : " if self.binders.groups else "theorem t : "
        return f"{head}{self.conclusion()} := by"

    @property
    def match(self) -> LS.Match:
        """The hole spans of `signature` as the `lane_spec.Match` that
        `statement_at`, `with_holes` and `uniqueness_theorem` read."""
        head = f"theorem t {self.binders.text} : " if self.binders.groups else "theorem t : "
        pos, spans = len(head), []
        for p in self.parts:
            if isinstance(p, _Hole):
                v = self.holes[p.k - 1]
                text = LS.paren(v) if p.arg else v
                spans.append(LS.HoleSpan(p.k, pos, pos + len(text), p.arg))
                pos += len(text)
            else:
                pos += len(p)
        return LS.Match({}, spans, {})

    def statement_at(self, values: list) -> str:
        return LS.statement_at(self.signature, self.match, values)

    @property
    def uniqueness_proof(self) -> str | None:
        """The proof of `u` (STYLE §5.4) when the pinning form decides it: a
        closed `e = v` (form 1) or an extremum (form 2). None when the
        statement has binders: then `u` needs a witness the op supplies."""
        if self.kind != "value" or self.binders.groups or len(self.holes) != 1:
            return None
        if self.form == "eq":
            return "  intro v1 h\n  exact h.symm.trans t"
        if self.form in ("IsLeast", "IsGreatest"):
            return "  intro v1 h\n  exact h.unique t"
        return None

    def uniqueness(self, proof: str | None = None) -> str:
        """`u` and its hole-type check `ht`, the text `lane_spec` builds for a
        lane (`uniqueness_part`), from this statement."""
        proof = proof if proof is not None else self.uniqueness_proof
        if proof is None:
            raise LeanBuildError("no_uniqueness_proof", f"a `{self.form}` statement with binders needs the op's proof of u")
        names = [f"v{k}" for k in range(1, len(self.holes) + 1)]
        u = LS.uniqueness_theorem(self.signature, self.match, list(self.holes), list(self.hole_types), proof, {})
        return u + "\n" + LS.hole_type_theorem("ht", self.statement_at(names), names, list(self.hole_types))

    @property
    def needs_witness(self) -> bool:
        """A signature whose binders carry a hypothesis can be vacuous
        (STYLE §5.3); the claim and the `P`/`¬ P` verdict need `w`."""
        return LS.needs_witness(self.signature)

    def witness(self, proof_lines: list) -> str:
        """`theorem w : ∃ <data>, <hypotheses> := by …` (STYLE §5.3), the text
        `lane_spec.witness_theorem` builds. A lane block's `witness:` line names
        the lane's slots (`#q1`), which a builder's match does not carry, so the
        op that built the statement supplies the witness proof here."""
        if not self.needs_witness:
            raise LeanBuildError("no_witness_needed", "the signature has no hypothesis that could be vacuous")
        return LS.witness_theorem(self.signature, list(proof_lines), {}, [])

    def body(self, proof_lines: list) -> str:
        """The record body: `import Mathlib`, the derived `open` line, the
        signature, the proof lines indented 2 spaces (STYLE §5.1, §8.4.5)."""
        tactics = ["  " + ln for ln in proof_lines]
        head = ["import Mathlib"]
        ol = LS.open_line(self.signature + "\n" + "\n".join(tactics))
        if ol:
            head.append(ol)
        return "\n".join(head + [self.signature] + tactics)


def exclusivity(own: Statement, others: dict, refutes: dict, witness: list | None = None) -> tuple:
    """([theorem texts], [names]) beside a record built from `own`: the text
    `lane_spec.exclusivity_part` builds for a lane, from builder statements.

    `exclusivity_part` fills the other outcomes' lane templates with the
    record's slot map; a builder's match has no slots, so for an op lane the
    op passes the other outcomes as statements here. `others` maps each other
    outcome label (or `(value)`) to its Statement at this instance; `refutes`
    maps it to the tactic lines of `¬ <that statement>` given `t` (the lines
    may name the record's own holes `?k`; lane slots `#k` are not bound). A verdict
    whose negation pair is `own` (`lane_spec.negation_pair`) needs no theorem;
    a valued outcome gives `rv : ¬ ∃ v…, <statement[v]>` and its hole-type
    check; `witness` (proof lines) gives `w` when `own` can be vacuous.
    Order and names follow `exclusivity_part`: labels sorted, `(value)` last."""
    parts, names, nr, nv = [], [], 0, 0
    wit = own.kind == "claim" and own.needs_witness
    order = sorted(k for k in others if k != LS.VALUE_OUTCOME) + [k for k in others if k == LS.VALUE_OUTCOME]
    for label in order:
        other = others[label]
        if own.kind == "verdict" and other.kind == "verdict" and LS.negation_pair(own.signature, other.signature):
            wit = wit or own.needs_witness
            continue
        if label not in refutes:
            raise LeanBuildError("no_refutation", f"outcome {label!r} is not refuted: the op needs its refutation lines")
        if other.kind == "value":
            vs = [f"v{k}" for k in range(1, len(other.holes) + 1)]
            vsig = replace(other, holes=tuple(vs)).signature
            quant = " ".join(f"({v} : {t})" for v, t in zip(vs, other.hole_types))
            nv += 1
            name = "rv" if nv == 1 else f"rv{nv}"
            parts.append(LS.refutation(name, f"∃ {quant}, {LS.closed(vsig)}", refutes[label], {}, list(own.holes)))
            names.append(name)
            name = f"ht{name}"
            parts.append(LS.hole_type_theorem(name, LS.closed(vsig), vs, list(other.hole_types)))
        else:
            nr += 1
            name = f"r{nr}"
            parts.append(LS.refutation(name, LS.closed(other.signature), refutes[label], {}, list(own.holes)))
        names.append(name)
    if wit:
        if witness is None:
            raise LeanBuildError("no_witness", "the statement can be vacuous: the op needs the witness lines (§5.3)")
        parts.append(own.witness(witness))
        names.append("w")
    return parts, names


def _check_hole_type(hole_type: str) -> None:
    LS._parse_type(hole_type)  # raises FillError(hole_type_unsupported) for a type with no literal rule


def value_eq(lhs: Term, value, hole_type: str, binders: Binders = NO_BINDERS) -> Statement:
    """`theorem t <binders> : <lhs> = <v>` (pinning form 1 when there are no
    binders)."""
    _check_hole_type(hole_type)
    parts = (lhs.at(REL + 1), " = ", _Hole(1, False))
    return Statement("value", "eq", binders, parts, (value_literal(value, hole_type),), (hole_type,))


def value_singleton(lhs: Term, value, hole_type: str, binders: Binders = NO_BINDERS) -> Statement:
    """`theorem t <binders> : <set> = {v}`: a set shown to be exactly one
    element (a Vieta flip, a projection), the hole inside the braces."""
    _check_hole_type(hole_type)
    parts = (lhs.at(REL + 1), " = {", _Hole(1, False), "}")
    return Statement("value", "singleton", binders, parts, (value_literal(value, hole_type),), (hole_type,))


def crt(var: str, congruences: list, value: tuple | None = None) -> Statement:
    """A congruence system over ℕ (STYLE §5.4 pinning form 3, T-CRT).
    `congruences` is `[(residue, modulus), …]` as Terms, in question order.
    With `value = (R, M)`: `(∀ x : ℕ, system ↔ x % M = R) ∧ R < M`, holes
    R then M. Without: the no-solution verdict `∀ x : ℕ, system ↔ False`."""
    x = ident(var)
    system = conj(*(binop(binop(x, "%", m), "=", r) for r, m in congruences))
    if value is None:
        prop = binder_term("∀", [var], "ℕ", binop(system, "↔", term("False")))
        return Statement("verdict", "prop", NO_BINDERS, (prop.text,))
    r, m = value
    h1, h2 = _Hole(1, False), _Hole(2, False)
    parts = (f"(∀ {var} : ℕ, {system.text} ↔ {var} % ", h2, " = ", h1, ") ∧ ", h1, " < ", h2)
    return Statement("value", "crt", NO_BINDERS, parts, (value_literal(r, "ℕ"), value_literal(m, "ℕ")), ("ℕ", "ℕ"))


def value_eqs(pairs: list, binders: Binders = NO_BINDERS) -> Statement:
    """`e₁ = v₁ ∧ … ∧ eₙ = vₙ` (pinning form 7: each conjunct pins its hole).
    `pairs` is `[(lhs, value, hole_type), …]`."""
    parts, holes, types = [], [], []
    for i, (lhs, value, hole_type) in enumerate(pairs, start=1):
        _check_hole_type(hole_type)
        if i > 1:
            parts.append(" ∧ ")
        parts += [lhs.at(REL + 1), " = ", _Hole(i, False)]
        holes.append(value_literal(value, hole_type))
        types.append(hole_type)
    return Statement("value", "eqs", binders, tuple(parts), tuple(holes), tuple(types))


def _extremum(head: str, s: Term, value, hole_type: str, binders: Binders) -> Statement:
    _check_hole_type(hole_type)
    if not s.atomic:
        raise LeanBuildError("extremum_set", f"the set of `{head}` must be a set term, got {s.text!r}")
    parts = (f"{head} {s.text} ", _Hole(1, True))
    return Statement("value", head, binders, parts, (value_literal(value, hole_type),), (hole_type,))


def is_least(s: Term, value, hole_type: str, binders: Binders = NO_BINDERS) -> Statement:
    """`theorem t : IsLeast <set> <v>` (pinning form 2)."""
    return _extremum("IsLeast", s, value, hole_type, binders)


def is_greatest(s: Term, value, hole_type: str, binders: Binders = NO_BINDERS) -> Statement:
    """`theorem t : IsGreatest <set> <v>` (pinning form 2)."""
    return _extremum("IsGreatest", s, value, hole_type, binders)


def verdict(prop: Term, holds: bool, binders: Binders = NO_BINDERS, negation: str = "not") -> Statement:
    """The decided proposition (`holds`) or its negation. `negation` is the
    spelling of the negation (`negate`)."""
    body = prop if holds else negate(prop, negation)
    return Statement("verdict", "prop", binders, (body.text,))


def claim(prop: Term, binders: Binders = NO_BINDERS) -> Statement:
    """The question's own claim; its computed values sit in the proof's
    `have` lines (STYLE §5.3)."""
    return Statement("claim", "prop", binders, (prop.text,))


# ---------------------------------------------------------------- answer spans (Spec 03 R-1)

_HOLE_SLOT = re.compile(r"\?\(?\d+\)?")


def _hole_triples(match: LS.Match) -> list:
    return [(int(h[0]), int(h[1]), int(h[2])) for h in match.holes]


def _verdict_alternatives(lane, filled) -> list:
    """The theorem lines of the lane's other outcomes at this record's
    instance, the set `lane_spec.exclusivity_part` refutes: each other verdict
    label's template for the record's surface, and each valued outcome's
    (a pattern label, the `(value)` signature) with its holes left open as
    `v1`, `v2`, …, all filled with the record's slots. A verdict parts from a
    valued outcome where the value form starts (25.6: `∀ x : ℕ, … ↔ False`
    against `(∀ x : ℕ, … ↔ x % v2 = v1) ∧ v1 < v2`)."""
    own = LS._fold(filled.outcome)
    slots = filled.match.slots
    out = []
    for label, templates in sorted(lane.verdicts().items()):
        if LS._fold(label) == own:
            continue
        tmpl = LS.surface_template(templates, filled.surface)
        out.append(LS.fill_template(tmpl, slots, _open_holes(lane, label)))
    if lane.list("signature") and "value" in lane.kinds():
        tmpl = LS.surface_template(lane.list("signature"), filled.surface)
        out.append(LS.fill_template(tmpl, slots, _open_holes(lane, LS.VALUE_OUTCOME)))
    return out


def _open_holes(lane, outcome: str) -> list:
    """`v1`, `v2`, … for each hole of a valued outcome (none for a plain label)."""
    return [f"v{k}" for k in range(1, len(LS.outcome_hole_types(lane, outcome)) + 1)]


def _proof_holes(lane, filled, question: str) -> list:
    """`(k, start, end)` in the body of every hole the lane's proof template
    placed (a claim's computed values, STYLE §5.3): each template line with a
    `?k` slot is matched against its filled line, the way `lane_spec.fill_lean`
    filled it."""
    if not filled.holes:
        return []
    by_surface = lane.proofs().get(filled.outcome) or {}
    lines = by_surface.get(filled.surface) if filled.surface in by_surface else by_surface.get(None)
    if lines is None:
        raise LeanBuildError("no_proof", f"no proof lines for {filled.outcome!r} on surface {filled.surface + 1}")
    body_lines = filled.body.split("\n")
    first = body_lines.index(filled.signature) + 1
    if body_lines[first:] != ["  " + LS.Filler(filled.bind, LS.QuestionAtoms.of(question), filled.holes, tool="lean").fill(ln) for ln in lines]:
        raise LeanBuildError("proof_mismatch", "the body's proof lines are not the lane's proof template filled for this record")
    starts, pos = [], 0
    for ln in body_lines:
        starts.append(pos)
        pos += len(ln) + 1
    qnums = LS.question_numbers(question)
    out = []
    for j, tmpl in enumerate(lines):
        if not _HOLE_SLOT.search(tmpl):
            continue
        text = body_lines[first + j][2:]
        m = LS.match_template(tmpl, text, filled.holes, qnums)
        if m is None:
            raise LeanBuildError("proof_hole_unmatched", f"proof line {text!r} does not match its template {tmpl!r}")
        base = starts[first + j] + 2
        out += [(k, base + s, base + e) for k, s, e in _hole_triples(m)]
    return out


def answer_marks(lane, em, question: str, paired: bool = True):
    """Where a Lean record's answer weight goes (Spec 03 R-1): the facts of
    the record's statement, handed to `core.record_format.lean_answer_marks`,
    the one function that places the spans per statement kind. A template
    lane gives the fill's hole spans (`lane_spec.fill_lean`), its other verdict
    outcomes and its proof template's holes; an op lane (`emit.LeanOp`) gives
    its builder `Statement` and the statements of its other outcomes. A
    pattern outcome (`margin=$0, not in D`) is a value record that also
    decides a verdict: its marks are its holes and where it parts from the
    other outcomes (T-013, rule `pattern_diff`).

    `paired=False` places the marks as if the lane had no other outcome (no
    parting point: a value or pattern weighs its holes only, a verdict
    nothing). The pool rule `one_outcome` (`pool_rules.reweigh`) uses it for
    a stage whose admitted rows never draw another outcome."""
    from olympiad_data.core.record_format import lean_answer_marks

    filled = em.filled
    pattern = LS.is_pattern(filled.outcome)
    op = getattr(em, "lean_op", None)
    if op is not None:
        st = op.statement
        alternatives = [replace(o, holes=tuple(f"v{k}" for k in range(1, len(o.holes) + 1))).signature
                        for o in op.others.values()] if paired else []
        return lean_answer_marks(em.body, "pattern" if pattern else st.kind, st.signature,
                                 holes=_hole_triples(st.match), alternatives=alternatives,
                                 proof_holes=st.proof_holes)
    others = _verdict_alternatives(lane, filled) if paired and (pattern or em.kind in ("value", "verdict")) else []
    if pattern:
        return lean_answer_marks(em.body, "pattern", filled.signature, holes=_hole_triples(filled.match),
                                 alternatives=others)
    if em.kind == "value":  # a value beside verdict outcomes weighs where it parts from them (W-PD, `value_diff`)
        return lean_answer_marks(em.body, "value", filled.signature, holes=_hole_triples(filled.match),
                                 alternatives=others)
    if em.kind == "verdict":
        return lean_answer_marks(em.body, "verdict", filled.signature, alternatives=others)
    return lean_answer_marks(em.body, "claim", filled.signature, proof_holes=_proof_holes(lane, filled, question))


# ---------------------------------------------------------------- proof recipes

@dataclass(frozen=True)
class Hole:
    """A typed recipe hole. Kinds: `h` (a hypothesis number ≥ 1), `nat` (an
    integer ≥ 0), `int`, `term` (a `Term`), `terms` (a non-empty list of
    `Term`s), `terms0` (a list of `Term`s, possibly empty), `names` (a
    non-empty list of identifiers), `names0` (possibly empty), `name` (one
    identifier), `bool`."""

    name: str
    kind: str
    doc: str = ""


@dataclass(frozen=True)
class Recipe:
    name: str
    holes: tuple
    render: object  # (**holes) -> list[str]
    why: str

    def __call__(self, **holes) -> list:
        declared = {h.name: h for h in self.holes}
        missing = sorted(set(declared) - set(holes))
        extra = sorted(set(holes) - set(declared))
        if missing or extra:
            raise LeanBuildError("recipe_holes", f"{self.name}: missing {missing}, unknown {extra}")
        for h in self.holes:
            _check_hole(self.name, h, holes[h.name])
        return list(self.render(**holes))


def _check_hole(recipe_name: str, h: Hole, v) -> None:
    bad = False
    if h.kind == "h":
        bad = not (isinstance(v, int) and not isinstance(v, bool) and v >= 1)
    elif h.kind == "nat":
        bad = not (isinstance(v, int) and not isinstance(v, bool) and v >= 0)
    elif h.kind == "int":
        bad = not (isinstance(v, int) and not isinstance(v, bool))
    elif h.kind == "bool":
        bad = not isinstance(v, bool)
    elif h.kind == "term":
        bad = not isinstance(v, Term)
    elif h.kind == "terms":
        bad = not (isinstance(v, (list, tuple)) and v and all(isinstance(x, Term) for x in v))
    elif h.kind == "terms0":
        bad = not (isinstance(v, (list, tuple)) and all(isinstance(x, Term) for x in v))
    elif h.kind == "names":
        bad = not (isinstance(v, (list, tuple)) and v and all(isinstance(x, str) for x in v))
        if not bad:
            for x in v:
                ident(x)
    elif h.kind == "names0":
        bad = not (isinstance(v, (list, tuple)) and all(isinstance(x, str) for x in v))
        if not bad:
            for x in v:
                ident(x)
    elif h.kind == "name":
        bad = not isinstance(v, str)
        if not bad:
            ident(v)
    else:
        raise LeanBuildError("hole_kind", f"{recipe_name}.{h.name}: unknown kind {h.kind!r}")
    if bad:
        raise LeanBuildError("hole_type", f"{recipe_name}.{h.name} must be {h.kind}, got {v!r}")


RECIPES: dict = {}


def _recipe(name: str, holes: tuple, why: str):
    def deco(fn):
        if name in RECIPES:
            raise LeanBuildError("duplicate_recipe", name)
        RECIPES[name] = Recipe(name, holes, fn, why)
        return fn
    return deco


def recipe(name: str, **holes) -> list:
    """The tactic lines of recipe `name` with its holes filled."""
    r = RECIPES.get(name)
    if r is None:
        raise LeanBuildError("unknown_recipe", name)
    return r(**holes)


def _hs(first: int, count: int) -> list:
    return [f"h{i}" for i in range(first, first + count)]


@_recipe("decide", (), "a closed decidable goal over ℕ, ℤ, Fin, Finset, ZMod or Bool (STYLE §5.5)")
def _decide():
    return ["decide +kernel"]


@_recipe("subst_decide", (Hole("defs", "nat", "how many defining hypotheses h1..hk the signature binds"),),
         "a named object bound by a defining equation (STYLE §5.2), then a decidable goal")
def _subst_decide(defs):
    if defs < 1:
        raise LeanBuildError("hole_value", "subst_decide.defs must be at least 1")
    return [f"subst {' '.join(_hs(1, defs))}", "decide +kernel"]


@_recipe("gate_reject", (), "`¬ ∃ r, gate ∧ residue` when the gate is decidably false (STYLE §5.6 gated modular value)")
def _gate_reject():
    return ["rintro ⟨r, h1, h2⟩", "exact absurd h1 (by decide +kernel)"]


@_recipe("crt_iff", (), "the T-CRT characterization `(∀ x, system ↔ x % M = R) ∧ R < M` (STYLE §5.6)")
def _crt_iff():
    return ["constructor <;> omega"]


@_recipe("crt_iff_false", (Hole("var", "name", "the bound variable of the system"),),
         "a congruence system with no solution, `∀ x, system ↔ False` (STYLE §5.6)")
def _crt_iff_false(var):
    return [f"intro {var}", "exact iff_false_intro (by omega)"]


@_recipe("injective_collapse", (Hole("inj", "h", "the injectivity hypothesis"), Hole("eq", "h", "the equation f a = f b")),
         "injectivity turns `f a = f b` into `a = b`; `linarith` solves the linear equation (DESIGN-GUIDE P-5)")
def _injective_collapse(inj, eq):
    return [f"have h{max(inj, eq) + 1} := h{inj} h{eq}", "linarith"]


def _witness_refine(witness: list) -> str:
    return f"refine ⟨⟨{', '.join(w.text for w in witness)}, by norm_num⟩, ?_⟩"


def _rintro_values(variables: list, hyps: int) -> str:
    return f"rintro v ⟨{', '.join(list(variables) + _hs(1, hyps) + ['rfl'])}⟩"


_EXTREMUM_HOLES = (
    Hole("witness", "terms", "a point where the objective takes the value, one term per bound variable"),
    Hole("variables", "names", "the bound variables of the value set, in order"),
    Hole("constraints", "nat", "how many constraints the value set states before `v = f`"),
)


@_recipe("extremum_sos", _EXTREMUM_HOLES + (Hole("hints", "terms", "the squares nlinarith needs"),
                                            Hole("clear_denominators", "bool", "a `field_simp` line first")),
         "an extremum over a value set: the witness attains it, a sum of squares bounds every value")
def _extremum_sos(witness, variables, constraints, hints, clear_denominators):
    if len(witness) != len(variables):
        raise LeanBuildError("hole_value", "extremum_sos: one witness term per bound variable")
    lines = [_witness_refine(witness), _rintro_values(variables, constraints)]
    if clear_denominators:
        lines.append("field_simp")
    lines.append(f"nlinarith [{', '.join(f'sq_nonneg {h.arg()}' for h in hints)}]")
    return lines


@_recipe("extremum_linear", _EXTREMUM_HOLES,
         "an extremum of a linear objective on an interval: the endpoint attains it, `linarith` bounds the rest")
def _extremum_linear(witness, variables, constraints):
    if len(witness) != len(variables):
        raise LeanBuildError("hole_value", "extremum_linear: one witness term per bound variable")
    return [_witness_refine(witness), _rintro_values(variables, constraints), "linarith"]


@_recipe("extremum_abs", _EXTREMUM_HOLES,
         "the maximum of `|x + c|` on an interval: an endpoint attains it, `abs_le` bounds the rest")
def _extremum_abs(witness, variables, constraints):
    if len(witness) != len(variables):
        raise LeanBuildError("hole_value", "extremum_abs: one witness term per bound variable")
    return [_witness_refine(witness), _rintro_values(variables, constraints), "exact abs_le.2 ⟨by linarith, by linarith⟩"]


@_recipe("least_by_cases", (Hole("var", "name", "the variable of the set"),),
         "`IsLeast {n : ℕ | P n} m` for a small m: `P m` by `norm_num`, every smaller n refuted case by case (DESIGN-GUIDE P-6)")
def _least_by_cases(var):
    return ["constructor", "· norm_num", f"· intro {var} h1", "  by_contra h2", "  rw [not_le] at h2",
            f"  interval_cases {var}", "  all_goals exact absurd h1 (by norm_num)"]


@_recipe("quadratic_least_root", (Hole("var", "name", "the variable of the set"),
                                  Hole("roots", "terms", "the two roots, the least first"),
                                  Hole("excluded", "bool", "the set excludes the given root (`∧ v ≠ r`)")),
         "the least root of a monic quadratic: factor it by `linear_combination`, then case on the factors")
def _quadratic_least_root(var, roots, excluded):
    if len(roots) != 2:
        raise LeanBuildError("hole_value", "quadratic_least_root: two roots")
    r1, r2 = roots
    if excluded:
        intro, eq, h = f"rintro {var} ⟨h1, h2⟩", "h1", 3
    else:
        intro, eq, h = f"rintro {var} h1", "h1.out", 2
    v = ident(var)
    return ["refine ⟨by norm_num, ?_⟩", intro,
            f"have h{h} : {minus(v, r1).arg()} * {minus(v, r2).arg()} = 0 := by linear_combination {eq}",
            f"rcases mul_eq_zero.1 h{h} with h{h + 1} | h{h + 1} <;> omega"]


@_recipe("tree_degree_sum", (Hole("tree", "h", "the hypothesis `G.IsTree`"),),
         "a tree on n vertices: the degree sum is twice its n − 1 edges")
def _tree_degree_sum(tree):
    h = f"h{tree + 1}"
    return [f"have {h} := h{tree}.card_edgeFinset", "rw [G.sum_degrees_eq_twice_card_edges]",
            f"simp only [Fintype.card_fin] at {h}", "omega"]


@_recipe("tree_edges", (Hole("tree", "h", "the hypothesis `G.IsTree`"),), "a tree on n vertices has n − 1 edges")
def _tree_edges(tree):
    h = f"h{tree + 1}"
    return [f"have {h} := h{tree}.card_edgeFinset", f"simp only [Fintype.card_fin] at {h}", "omega"]


@_recipe("handshake", (Hole("hyps", "nat", "how many signature hypotheses feed the degree sum (h1..hk)"),),
         "a regular graph: the degree sum equals twice the edge count (handshake), then `omega`")
def _handshake(hyps):
    if hyps < 1:
        raise LeanBuildError("hole_value", "handshake.hyps must be at least 1")
    h = f"h{hyps + 1}"
    return [f"have {h} := G.sum_degrees_eq_twice_card_edges",
            f"simp only [{', '.join(_hs(1, hyps))}, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at {h}",
            "omega"]


@_recipe("ring", (), "a polynomial identity")
def _ring():
    return ["ring"]


@_recipe("pell_fundamental", (Hole("d", "term", "the coefficient D of x^2 = D y^2 + 1"),
                              Hole("y0", "term", "the y of the fundamental solution")),
         "the fundamental Pell solution: no k below y0 makes D k^2 + 1 a square (decided), so y0 ≤ y and then "
         "x0 ≤ x. The search names its variable `k`, apart from the solution's `y`, and is left out when y0 = 1, "
         "where `0 < y` is already `1 ≤ y` (lean-recipes.md, flag F-2)")
def _pell_fundamental(d, y0):
    head = ["refine ⟨by norm_num, ?_⟩", "rintro ⟨x, y⟩ ⟨h1, h2⟩"]
    if y0.text == "1":
        return head + ["exact ⟨by nlinarith, h1⟩"]
    return head + [f"have h3 : ∀ k < {y0.text}, 0 < k → ¬ IsSquare ({d.at(MUL)} * k ^ 2 + 1) := by decide +kernel",
                   f"have h4 : {y0.text} ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩",
                   "exact ⟨by nlinarith, h4⟩"]


@_recipe("linarith_facts", (Hole("facts", "terms", "the lemma instances linarith combines"),),
         "a linear consequence of named facts (angle sums, collinear angles)")
def _linarith_facts(facts):
    return [f"linarith [{', '.join(f.text for f in facts)}]"]


@_recipe("derangement_count", (Hole("n", "term", "the number of objects"),),
         "the derangement filter equals `derangements`, whose card is `numDerangements n`, then decide")
def _derangement_count(n):
    fin = f"Fin {n.arg()}"
    return [f"have h1 : (derangements ({fin})).toFinset = Finset.univ.filter (fun σ : Equiv.Perm ({fin}) => ∀ i : {fin}, σ i ≠ i) := by",
            "  ext", "  simp [derangements]",
            "rw [← h1, Set.toFinset_card, card_derangements_eq_numDerangements, Fintype.card_fin]",
            "decide +kernel"]


@_recipe("norm_num_closed", (Hole("defs", "nat", "defining hypotheses h1..hk to substitute first (0: none)"),
                             Hole("lemmas", "names0", "the simp lemmas `norm_num` needs (none: bare `norm_num`)")),
         "a closed numeric goal (incidence on coordinates, box membership, evaluated bounds)")
def _norm_num_closed(defs, lemmas):
    head = [f"subst {' '.join(_hs(1, defs))}"] if defs else []
    return head + [f"norm_num [{', '.join(lemmas)}]" if lemmas else "norm_num"]


@_recipe("residue_cases", (Hole("var", "name", "the integer variable"),
                           Hole("m", "term", "the modulus"),
                           Hole("negated", "bool", "the goal is `a ≠ b`: introduce it and refute each case"),
                           Hole("sums", "bool", "the expression adds a constant: `Int.add_emod` joins the simp set")),
         "a statement about `e % m` for every integer: split on the residue of the variable (DESIGN-GUIDE: one case per "
         "residue, decided by `simp`)")
def _residue_cases(var, m, negated, sums):
    first = 2 if negated else 1
    h_lo, h_hi, h_r = (f"h{first + i}" for i in range(3))
    lemmas = "pow_succ, Int.add_emod, Int.mul_emod" if sums else "pow_succ, Int.mul_emod"
    lines = ["intro h1"] if negated else []
    lines += [f"have {h_lo} : 0 ≤ {var} % {m.at(MUL + 1)} := Int.emod_nonneg {var} (by norm_num)",
              f"have {h_hi} : {var} % {m.at(MUL + 1)} < {m.at(REL + 1)} := Int.emod_lt_of_pos {var} (by norm_num)",
              f"interval_cases {h_r} : {var} % {m.at(MUL + 1)} <;> simp [{lemmas}, {h_r}]" + (" at h1" if negated else "")]
    return lines


@_recipe("root_set_by_factor", (Hole("var", "name", "the set variable"),
                                Hole("roots", "terms", "the kept root, then the excluded root"),
                                Hole("gate", "h", "the hypothesis that excludes the second root (`v ≠ r`)"),
                                Hole("eq", "h", "the quadratic equation")),
         "`{v | v ≠ r ∧ quadratic v} = {s}`: factor the quadratic, the gate removes one factor (Vieta flip)")
def _root_set_by_factor(var, roots, gate, eq):
    if len(roots) != 2:
        raise LeanBuildError("hole_value", "root_set_by_factor: two roots")
    v = ident(var)
    hf = max(gate, eq) + 1
    return [f"ext {var}", "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]", "constructor",
            f"· rintro ⟨h{gate}, h{eq}⟩" if gate < eq else f"· rintro ⟨h{eq}, h{gate}⟩",
            f"  have h{hf} : {minus(v, roots[0]).arg()} * {minus(v, roots[1]).arg()} = 0 := by linear_combination h{eq}",
            f"  rcases mul_eq_zero.1 h{hf} with h{hf + 1} | h{hf + 1}", "  · linarith",
            f"  · exact absurd (by linarith) h{gate}", "· rintro rfl", "  decide +kernel"]


_INTERVALS = {"Icc": "Set.mem_Icc", "Ioo": "Set.mem_Ioo", "Ico": "Set.mem_Ico", "Ioc": "Set.mem_Ioc"}


def _close(tactic: str, hints: list) -> str:
    if tactic not in ("linarith", "nlinarith"):
        raise LeanBuildError("hole_value", f"close must be linarith or nlinarith, got {tactic!r}")
    return f"{tactic} [{', '.join(f'sq_nonneg {h.arg()}' for h in hints)}]" if hints else tactic


@_recipe("extremum_argset", (Hole("defs", "nat", "defining hypotheses h1..hk (the function, the domain)"),
                             Hole("witness", "term", "the point that attains the extremum"),
                             Hole("domain", "name", "`range` (all of ℝ) or an interval head: Icc, Ioo, Ico, Ioc"),
                             Hole("close", "name", "linarith or nlinarith"),
                             Hole("hints", "terms0", "the squares nlinarith needs (may be empty)")),
         "`IsLeast/IsGreatest (image) v ∧ {x | f x = v} = {w}` on ℝ or an interval: the witness attains v, one bound "
         "tactic closes both the bound and the uniqueness of the point")
def _extremum_argset(defs, witness, domain, close, hints):
    if defs < 1:
        raise LeanBuildError("hole_value", "extremum_argset.defs must be at least 1")
    if domain != "range" and domain not in _INTERVALS:
        raise LeanBuildError("hole_value", f"extremum_argset.domain must be range or one of {sorted(_INTERVALS)}")
    k = defs + 1
    tac = _close(close, hints)
    lines = [f"subst {' '.join(_hs(1, defs))}"]
    if domain == "range":
        lines += [f"refine ⟨⟨⟨{witness.text}, by norm_num⟩, ?_⟩, ?_⟩", "· rintro _ ⟨x, rfl⟩", f"  {tac}", "· ext x",
                  "  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]", "  constructor", f"  · intro h{k}"]
    else:
        lines += [f"refine ⟨⟨⟨{witness.text}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩",
                  f"· rintro _ ⟨x, ⟨h{k}, h{k + 1}⟩, rfl⟩", f"  {tac}", "· ext x",
                  f"  simp only [Set.mem_setOf_eq, {_INTERVALS[domain]}, Set.mem_singleton_iff]", "  constructor",
                  f"  · rintro ⟨⟨h{k + 2}, h{k + 3}⟩, h{k + 4}⟩"]
    return lines + [f"    {tac}", "  · rintro rfl", "    norm_num"]


@_recipe("extremum_argset_finite", (Hole("defs", "nat", "defining hypotheses h1..hk (the function, the domain)"),
                                    Hole("witness", "term", "the point that attains the extremum"),
                                    Hole("size", "nat", "how many points the domain lists"),
                                    Hole("punctured", "bool", "the domain removes a pole (`D \\ {p}`)")),
         "the extremum and its unique point over a listed finite domain: one case per point, each decided by norm_num")
def _extremum_argset_finite(defs, witness, size, punctured):
    if defs < 1 or size < 2:
        raise LeanBuildError("hole_value", "extremum_argset_finite: defs ≥ 1 and size ≥ 2")
    k = defs + 1
    alts = " | ".join(["rfl"] * size)
    if punctured:
        img = f"· rintro _ ⟨x, ⟨{alts}, h{k}⟩, rfl⟩ <;> norm_num at *"
        arg = f"  · rintro ⟨⟨{alts}, h{k + 1}⟩, h{k + 2}⟩ <;> norm_num at *"
    else:
        img = f"· rintro _ ⟨x, {alts}, rfl⟩ <;> norm_num"
        arg = f"  · rintro ⟨{alts}, h{k}⟩ <;> norm_num at *"
    return [f"subst {' '.join(_hs(1, defs))}", f"refine ⟨⟨⟨{witness.text}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩", img,
            "· ext x", "  constructor", arg, "  · rintro rfl", "    norm_num"]



@_recipe("surjective_preimage", (Hole("surj", "h", "the hypothesis `Set.SurjOn f D C`"),
                                 Hole("next", "h", "the first hypothesis number the proof introduces"),
                                 Hole("value", "term", "the value no stated input reaches (the answer, `?1`)"),
                                 Hole("codomain", "term", "the codomain set `{c1, c2, …}`"),
                                 Hole("size", "nat", "how many inputs the domain lists")),
         "onto gives an input that reaches the one value no stated input reaches; each candidate input is a case, "
         "and only the queried one is consistent with the stated values")
def _surjective_preimage(surj, next, value, codomain, size):  # noqa: A002  the hole is named `next`
    if size < 1:
        raise LeanBuildError("hole_value", "surjective_preimage.size must be at least 1")
    return [f"obtain ⟨n, h{next}, h{next + 1}⟩ := h{surj} (show ({value.text} : ℕ) ∈ ({codomain.text} : Set ℕ) by simp)",
            f"rcases h{next} with {' | '.join(['rfl'] * size)} <;> simp_all"]


@_recipe("table_preimage", (Hole("next", "h", "the first hypothesis number the proof introduces"),
                            Hole("size", "nat", "how many inputs the table lists")),
         "the preimage of a value under a stated finite table: the separation set is the singleton, by one case per "
         "input in one direction and the table in the other")
def _table_preimage(next, size):  # noqa: A002  the hole is named `next` in the recipe table
    if size < 1:
        raise LeanBuildError("hole_value", "table_preimage.size must be at least 1")
    return ["ext n", "constructor", f"· rintro ⟨{' | '.join(['rfl'] * size)}, h{next}⟩ <;> simp_all", "· rintro rfl",
            "  simp_all"]


# ---------------------------------------------------------------- Lean ops (Spec 03 §3.6, task T-403)
#
# A Lean op lane states WHAT it claims with an `op:` line (STYLE §8.5), as a
# Python op lane does: `op: injective_collapse(m1)`. The op reads its
# arguments from the transcribed question (`transcribe.transcribe`, the lane's
# `declare:`), builds the statement with a builder above, the proof with a
# recipe, and the theorems kernel-checked beside `t` (`u` and its proof, the
# other outcomes and their refutations, the witness `w`): an `emit.LeanOp`.
# The value comes from the DSL answer through the op's comparator type and
# hole type, exactly as a template lane derives its holes (`lane_spec.
# derive_holes`). `compile_lean_lane` is the Lean half of `compile.compile_lane`.


class LeanOpError(LeanBuildError):
    """An op line a Lean op cannot compile; `code` is the admission reject code."""


@dataclass(frozen=True)
class LeanBuilt:
    """What a Lean op builds for one draw."""

    statement: Statement
    proof: tuple
    uniqueness_proof: str | None = None  # `u`'s proof with `?k` holes, when the pinning form does not decide it
    others: tuple = ()  # ((label, Statement), ...): the other outcomes at this instance
    refutes: tuple = ()  # ((label, tactic lines), ...)
    witness: tuple | None = None
    proof_values: tuple = ()  # a claim's computed values: the texts of the `?k` slots of `proof` (§5.3)


@dataclass(frozen=True)
class LeanOpDef:
    """A Lean op: `params` are the reference kinds it takes (`m` a math span,
    `n` a number, `v` a letter, `d` a structure: a list or set the question
    states, read whole by `structure_terms`, so one op line takes a set of any
    size; W-L2, 2026-10-05), `comparator`/`read` type the DSL answer, and
    `hole_type` is the Lean type of the value; `build(args, value)` gets the
    resolved references and the value read from the guess. `why` says what
    the op teaches and which question words ask for it.

    `kind` is the record kind (STYLE §5.3): `value` (the statement pins the
    answer through its holes) or `claim` (the statement is the question's
    claim; its computed values, if any, sit in the proof's `?k` slots) or
    `verdict` (W-LA, T-607: the lane's outcomes are labels, `type: <label> =>
    label`, patterns, `type: <pattern> => pattern`, and maybe `(value)`; the
    guess names one, `lane_spec.outcome_of`). A verdict op is lane-typed; its
    `build(args, outcome, value)` gets that outcome and the `Lit`s of its holes
    (none for a label), and returns the outcome's statement with `others` and
    `refutes` for every other outcome the lane declares, at this instance.
    A lane-typed op (`comparator` is `LANE_TYPED`) reads the guess with the
    lane's own `type:` and `read:`, the template lane's rule
    (`lane_spec.derive_holes`): its `build` gets one `Lit` per hole. It serves
    the lanes whose answer is a record the question words (`588ab`,
    `(t1,t2;t3,t4)=−7/65`), which a fixed comparator cannot type. `hole_type`
    is always the op's: the Lean types of its holes, ` ; `-separated (`""`
    for a claim that writes no value). A param kind ending in `+` (`n+`)
    takes one or more references of that kind, the rest of the line."""

    name: str
    params: tuple
    comparator: str | None
    hole_type: str
    build: object
    why: str
    kind: str = "value"


LEAN_OPS: dict = {}
LANE_TYPED = None  # `comparator`/`hole_type` of an op that reads the guess with the lane's typing
LEAN_OP_KINDS = ("value", "claim", "verdict")
# The reference kinds a Lean op param takes: a math span, a number, a letter, a structure (`structure_terms`), a
# prose expression (`e`, W-READ: `transcribe.read_prose`; a `ProseSpan` is a `MathSpan`, so `span_term` prints it).
# A formula (`f`) has no Lean reading (STYLE v2.7: Python only).
LEAN_PARAM_KINDS = ("m", "n", "v", "d", "e")


def _lean_op(name: str, params: tuple, comparator: str | None, hole_type: str, why: str, kind: str = "value"):
    def deco(fn):
        if name in LEAN_OPS:
            raise LeanBuildError("duplicate_op", name)
        if kind not in LEAN_OP_KINDS:
            raise LeanBuildError("op_kind", f"{name}: kind {kind!r}, not one of {LEAN_OP_KINDS}")
        if any(p.endswith("+") for p in params[:-1]):
            raise LeanBuildError("op_params", f"{name}: only the last param may take one or more references")
        if any(p.rstrip("+") not in LEAN_PARAM_KINDS for p in params):
            raise LeanBuildError("op_params", f"{name}: params {params} name a kind outside {LEAN_PARAM_KINDS}")
        for t in _hole_types(hole_type):
            _check_hole_type(t)
        if kind == "value" and not _hole_types(hole_type):
            raise LeanBuildError("op_typing", f"{name}: a value op names the Lean type of its holes")
        if kind == "verdict" and comparator is not LANE_TYPED:
            raise LeanBuildError("op_typing", f"{name}: a verdict op reads the guess with the lane's outcomes (LANE_TYPED)")
        LEAN_OPS[name] = LeanOpDef(name, params, comparator, hole_type, fn, why, kind)
        return fn
    return deco


def _hole_types(text: str) -> list:
    return [t.strip() for t in text.split(" ; ") if t.strip()]


def lean_op(name: str) -> LeanOpDef:
    op = LEAN_OPS.get(name)
    if op is None:
        raise LeanOpError("unknown_op", f"no Lean op named {name!r}; known: {sorted(LEAN_OPS)}")
    return op


def _sole_call(node, where: str) -> tuple:
    """(function letter, argument node) of a one-argument call `f(…)`."""
    if node.kind != "call" or len(node.args) != 1:
        raise LeanOpError("op_arg_type", f"{where} is not a call of one argument")
    return node.text, node.args[0]


@_lean_op("injective_collapse", ("m",), "rational", "ℝ",
          "injectivity turns `f a = f b` into `a = b`, then `linarith` solves the linear equation "
          "(question words: injective, one-to-one, solve)")
def _injective_collapse(args, value):
    (span,) = args
    if span.node.kind != "rel" or span.node.text != "=":
        raise LeanOpError("op_arg_type", f"{span.ref} is not an equation f(…) = f(…)")
    fl, _ = _sole_call(span.node.args[0], f"the left side of {span.ref}")
    fr, _ = _sole_call(span.node.args[1], f"the right side of {span.ref}")
    if fl != fr or len(span.symbols) != 1:
        raise LeanOpError("op_arg_type", f"{span.ref} must apply one function to expressions in one variable")
    var = span.symbols[0]
    binders = (NO_BINDERS.data(fl, "ℝ → ℝ").hyp(app("Function.Injective", ident(fl)))
               .data(var, "ℝ").hyp(span_term(span)))
    st = value_eq(ident(var), value, "ℝ", binders)
    proof = recipe("injective_collapse", inj=1, eq=2)
    u = f"  intro v1 h\n  have h{binders.next_h} := h id Function.injective_id ?(1) (by norm_num)\n  linarith"
    return LeanBuilt(st, tuple(proof), uniqueness_proof=u)


def _numbers(args) -> list:
    return [number_term(a) for a in args]


def _finset(terms: list) -> Term:
    return Term("{" + ", ".join(t.text for t in terms) + "}", ATOM)


def _table_entry(i: Term, table: list) -> str:
    """The value a completed table gives input `i`: the stated value, or the
    answer hole when no stated input is `i`."""
    for a, b in table:
        if a.text == i.text:
            return b.text
    return "?1"


@_lean_op("onto_missing_value", ("n",) * 11, "int", "ℕ",
          "an onto map of a finite set hits every value, so the input the stated values leave out takes the value "
          "they leave out (question words: surjective, onto, find f(k)). The statement carries `Set.SurjOn` and not "
          "`Set.MapsTo`: onto-ness alone decides the value, and a hypothesis the proof never uses is a kernel "
          "warning in the response (DESIGN-GUIDE N-15b)")
def _onto_missing_value(args, value):
    d, c = _numbers(args[0:3]), _numbers(args[3:6])
    i1, o1, i2, o2, k = _numbers(args[6:11])
    dom, cod = _finset(d), _finset(c)
    binders = (NO_BINDERS.data("f", "ℕ → ℕ").hyp(app("Set.SurjOn", ident("f"), dom, cod))
               .hyp(binop(app("f", i1), "=", o1)).hyp(binop(app("f", i2), "=", o2)))
    st = value_eq(app("f", k), value, "ℕ", binders)
    proof = recipe("surjective_preimage", surj=1, next=binders.next_h, value=term(st.holes[0]), codomain=cod,
                   size=len(d))
    table = [(i1, o1), (i2, o2)]
    entries = ", ".join(_table_entry(i, table) for i in d)
    if [t.text for t in d] != [str(n) for n in range(len(d))]:
        raise LeanOpError("op_arg_type", f"the domain {dom.text} is not 0..{len(d) - 1}: the completed table is a list")
    u = (f"  intro v1 h\n  have h{binders.next_h} := h (fun n : ℕ => [{entries}].getD n 0) "
         f"(by simp [Set.SurjOn, Set.subset_def]) rfl rfl\n  simp at h{binders.next_h}\n  omega")
    return LeanBuilt(st, tuple(proof), uniqueness_proof=u)


def _table_preimage_op(var: str, dom: Term, table: list, target: Term, value) -> LeanBuilt:
    """`{v ∈ D | f v = t} = {p}` from the stated table alone. The question
    calls `f` a bijection, but its table states `f` on every input of `D`, so
    the lookup needs no bijectivity: a `Set.BijOn` hypothesis would be one the
    proof never uses, a kernel warning in the response (DESIGN-GUIDE N-15;
    the question defect is D-39)."""
    binders = NO_BINDERS.data("f", "ℕ → ℕ")
    for a, b in table:
        binders = binders.hyp(binop(app("f", a), "=", b))
    inputs = _finset([a for a, _ in table])
    sep = set_sep(var, ascribe(dom, "Set ℕ"), binop(app("f", ident(var)), "=", target))
    st = value_singleton(sep, value, "ℕ", binders)
    proof = recipe("table_preimage", next=binders.next_h, size=len(table))
    outputs = "[" + ", ".join(b.text for _, b in table) + "]"
    if [a.text for a, _ in table] != [str(n) for n in range(len(table))]:
        raise LeanOpError("op_arg_type", f"the table's inputs {inputs.text} are not 0..{len(table) - 1}")
    if dom.text != inputs.text:
        raise LeanOpError("op_arg_type", f"the domain {dom.text} is not the table's inputs {inputs.text}")
    k = binders.next_h
    u = (f"  intro v1 h\n  have h{k} := h (fun n : ℕ => {outputs}.getD n 0) {' '.join(['rfl'] * len(table))}\n"
         f"  have h{k + 1} : ?1 ∈ {{v ∈ ({inputs.text} : Set ℕ) | {outputs}.getD v 0 = {target.text}}} := by simp\n"
         f"  rw [h{k}] at h{k + 1}\n  exact h{k + 1}.symm")
    return LeanBuilt(st, tuple(proof), uniqueness_proof=u)


@_lean_op("bijection_preimage", ("n",) * 10, "int", "ℕ",
          "the stated table answers which input of the domain reaches a value: the separation set over the domain "
          "is that one input (question words: bijection f:D→C, preimage). Reads the domain, the table and the "
          "target; the codomain the question states is not a premise of the lookup")
def _bijection_preimage(args, value):
    t = _numbers(args)
    return _table_preimage_op("v", _finset(t[0:3]), [(t[3], t[4]), (t[5], t[6]), (t[7], t[8])], t[9], value)


@_lean_op("table_bijection_preimage", ("n",) * 7, "int", "ℕ",
          "the input of a stated table that reaches the target is the one the table lists; the domain is the "
          "table's inputs (question words: bijective table, f^{-1}(t), unique input)")
def _table_bijection_preimage(args, value):
    t = _numbers(args)
    table = [(t[0], t[1]), (t[2], t[3]), (t[4], t[5])]
    return _table_preimage_op("v", _finset([a for a, _ in table]), table, t[6], value)


@_lean_op("table_bijection_solve", ("v",) + ("n",) * 7, "int", "ℕ",
          "the same lookup when the question names the unknown (`solve $f(x)=t$`): the set variable is its letter "
          "(STYLE §5.2) (question words: bijective table, solve f(x) = t)")
def _table_bijection_solve(args, value):
    letter, nums = args[0], _numbers(args[1:])
    table = [(nums[0], nums[1]), (nums[2], nums[3]), (nums[4], nums[5])]
    return _table_preimage_op(letter.name, _finset([a for a, _ in table]), table, nums[6], value)


@_lean_op("least_not_prime", ("m",), "int", "ℕ",
          "`IsLeast` is the definition of the smallest value: the witness is in the set, and every smaller n is "
          "refuted case by case (question words: smallest natural n, not prime)")
def _least_not_prime(args, value):
    (span,) = args
    if len(span.symbols) != 1:
        raise LeanOpError("op_arg_type", f"{span.ref} must be a polynomial in one variable")
    var = span.symbols[0]
    prop = not_(app("Nat.Prime", span_term(span)))
    st = is_least(set_of(var, "ℕ", prop), value, "ℕ")
    return LeanBuilt(st, tuple(recipe("least_by_cases", var=var)))


@_lean_op("least_of_set", ("d",), "int", "ℤ",
          "`IsLeast` of the finite set the question lists: membership and the lower bound unfold to a finite "
          "conjunction `simp` decides (question words: least element of S, anchor at the minimum); ref: the set S")
def _least_of_set(args, value):
    terms = structure_terms(args[0], "ℤ")
    _set_extremum_agrees("least_of_set", min(_int(t) for t in terms), value)
    st = is_least(set_literal(terms, "ℤ"), value, "ℤ")
    return LeanBuilt(st, ("constructor <;> simp [lowerBounds]",))


def _set_extremum_agrees(op: str, want: int, value) -> None:
    """Refuse a guess that is not the listed set's extremum, so a false statement never reaches the kernel."""
    v = _one(value)[0]
    got = int(v.text) if isinstance(v, Lit) else v
    if got != want:
        raise LeanOpError("value_disagrees", f"{op}: the set's extremum is {want}; the guess is {got}")


@_lean_op("greatest_of_set", ("d",), LANE_TYPED, "ℕ",
          "`IsGreatest` of the finite set the question lists (question words: maximal element of S, extremal "
          "principle, max(S)); ref: the set S, read whole, so a number the question states beside it (the claimed "
          "`y0`) is never taken for an element")
def _greatest_of_set(args, value):
    terms = structure_terms(args[0], "ℕ")
    _set_extremum_agrees("greatest_of_set", max(_int(t) for t in terms), value)
    st = is_greatest(set_literal(terms, "ℕ"), _one(value)[0], "ℕ")
    return LeanBuilt(st, ("constructor <;> simp [upperBounds]",))


# ---------------------------------------------------------------- Lean ops of bands 24-27 (Spec 03 T-606)
#
# Each op writes the statement the band's template lane wrote, from question
# references instead of bind slots: `nK` is the K-th question number, written
# with its sign (`number_term`, the template's `#qK` / `sK`) or as its
# magnitude (`signed=False`, the template's `qK`). The proofs are the lane's
# tactic lines; a `{= e}` computed slot of the template is computed here from
# the same question numbers. Byte equality with the template lanes over seeds
# 1-400 is `ignored/spec03/s3-lq/` (`emit_dump.py`, `diff_dumps.py`).

def _h(k: int) -> _Hole:
    return _Hole(k, False)


def _statement(kind: str, form: str, binders: Binders, parts: tuple, values=(), hole_type: str = "") -> Statement:
    """A statement from its parts (text and `_Hole`s) and the values of its
    holes, typed by `hole_type` (` ; `-separated, one type per hole)."""
    types = _hole_types(hole_type)
    if len(values) != len(types):
        raise LeanOpError("op_value", f"{len(values)} value(s) for {len(types)} hole type(s)")
    holes = tuple(value_literal(v, t) for v, t in zip(values, types))
    return Statement(kind, form, binders, tuple(parts), holes, tuple(types))


def _one(value) -> list:
    """The value of a one-hole op: a lane-typed op gets `[Lit]`, an op-typed one the value itself."""
    return list(value) if isinstance(value, list) else [value]


def _int(term_: Term) -> int:
    """The integer a number term writes (`-7`, `1711`)."""
    try:
        return int(term_.text)
    except ValueError:
        raise LeanOpError("op_arg_type", f"{term_.text!r} is not an integer") from None


_U_FIRST = "  intro v1 h\n  exact h.1.symm.trans t.1"
_U_PAIR = "  intro v1 v2 h\n  exact ⟨h.1.symm.trans t.1, h.2.1.symm.trans t.2.1⟩"
_U_SINGLETON = "  intro v1 h\n  exact Set.singleton_eq_singleton_iff.1 (h.symm.trans t)"


@_lean_op("square_difference_coefficient", ("n",), LANE_TYPED, "ℤ",
          "`(a + kb)² − (a − kb)²` is a monomial in `ab`; `ring` checks the coefficient the expansion gives "
          "(question words: expand, rewrite chain, resulting monomial)")
def _square_difference_coefficient(args, value):
    k = number_term(args[0], signed=False).at(MUL)
    binders = NO_BINDERS.data("a b", "ℤ")
    st = _statement("value", "eq", binders, (f"(a + {k} * b) ^ 2 - (a - {k} * b) ^ 2 = ", _h(1), " * a * b"),
                    _one(value), "ℤ")
    return LeanBuilt(st, ("ring",), uniqueness_proof="  intro v1 h\n  have h1 := h 1 1\n  norm_num at h1\n  linarith")


@_lean_op("unfold_add", ("n", "n"), LANE_TYPED, "ℤ",
          "a definition `add_k n := n + k` unfolds by rewriting each call with its defining equation "
          "(question words: replace each call with its body, unfold chain); refs: the body constant, the argument")
def _unfold_add(args, value):
    k, a = number_term(args[0], signed=False), number_term(args[1], signed=False)
    f = ident(f"add{k.text}")
    binders = (NO_BINDERS.data(f.text, "ℤ → ℤ").hyp(Term(f"∀ n : ℤ, {f.text} n = n + {k.text}", BINDER))
               .data("x", "ℤ"))
    st = _statement("value", "eq", binders, (f"{f.text} {a.arg()} + {f.text} x = {a.text} + ", _h(1), " + x + ", _h(1)),
                    _one(value), "ℤ")
    u = "  intro v1 h\n  have h2 := h (fun n : ℤ => n + ?1) (fun n => rfl) 0\n  norm_num at h2\n  linarith"
    return LeanBuilt(st, (f"rw [h1 {a.arg()}, h1 x]", "ring"), uniqueness_proof=u)


@_lean_op("amgm_square_pair", ("n", "n"), LANE_TYPED, "ℝ ; ℝ",
          "AM-GM for two numbers whose product is a square: the arithmetic side, the geometric side `2√(ab)` "
          "evaluated by `Real.sqrt_sq`, and the inequality (question words: AM-GM, a+b >= 2 sqrt(ab))")
def _amgm_square_pair(args, value):
    a, b = (number_term(x) for x in args)
    prod = _int(a) * _int(b)
    root = _isqrt(prod)
    if root * root != prod:
        raise LeanOpError("op_arg_type", f"{a.text} * {b.text} = {prod} is not a square: `Real.sqrt_sq` does not apply")
    sq = f"2 * √({a.text} * {b.text})"
    st = _statement("value", "eqs", NO_BINDERS, (f"({a.text} : ℝ) + {b.text} = ", _h(1), f" ∧ {sq} = ", _h(2),
                                                 f" ∧ {sq} ≤ {a.text} + {b.text}"), list(value), "ℝ ; ℝ")
    proof = (f"rw [show ({a.text} : ℝ) * {b.text} = {root} ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]", "norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_PAIR)


def _isqrt(n: int) -> int:
    import math

    if n < 0:
        raise LeanOpError("op_arg_type", f"{n} is negative: no integer square root")
    return math.isqrt(n)


@_lean_op("square_nonneg_bound", ("n", "n"), LANE_TYPED, "ℝ ; ℝ",
          "`(a − b)² ≥ 0` gives `a² + b² ≥ 2ab`; both sides evaluated (question words: derive a^2+b^2 >= 2ab, "
          "state it with both sides evaluated)")
def _square_nonneg_bound(args, value):
    a, b = (number_term(x) for x in args)
    two = f"(2 : ℝ) * {a.at(MUL)} * {b.at(MUL + 1)}"
    sq = f"{a.at(POW + 1)} ^ 2 + {b.at(POW + 1)} ^ 2"
    st = _statement("value", "eqs", NO_BINDERS, (f"({a.text} : ℝ) ^ 2 + {b.at(POW + 1)} ^ 2 = ", _h(1), f" ∧ {two} = ",
                                                 _h(2), f" ∧ {two} ≤ {sq}"), list(value), "ℝ ; ℝ")
    return LeanBuilt(st, ("norm_num",), uniqueness_proof=_U_PAIR)


@_lean_op("exists_composite_witness", ("n", "n"), "int", "ℕ",
          "an existential is proved by its witness: `n² + n + c` at `n = w` is a product, so not prime; the "
          "value at the witness is the answer (question words: composite for some n, witness, value at n = w); "
          "refs: the constant c, the witness w")
def _exists_composite_witness(args, value):
    c, w = (number_term(x, signed=False) for x in args)
    cv, wv = _int(c), _int(w)
    at = f"{w.text} ^ 2 + {w.text} + {c.text}"
    poly = f"n ^ 2 + n + {c.text}"
    if cv == 0 or (wv * wv + wv + cv) % cv:
        raise LeanOpError("op_arg_type", f"{c.text} does not divide {at}: the witness is not a multiple form")
    st = _statement("value", "eq", NO_BINDERS, (f"{at} = ", _h(1), f" ∧ ∃ n : ℕ, 1 < {poly} ∧ ¬ Nat.Prime ({poly})"),
                    [value], "ℕ")
    proof = (f"refine ⟨by decide +kernel, {w.text}, by decide +kernel, ?_⟩",
             f"have h1 : {at} = {c.text} * {(wv * wv + wv + cv) // cv} := by decide +kernel", "rw [h1]",
             "exact Nat.not_prime_mul (by decide +kernel) (by decide +kernel)")
    return LeanBuilt(st, proof, uniqueness_proof=_U_FIRST)


@_lean_op("linear_normal_form", ("m",), LANE_TYPED, "ℤ ; ℤ",
          "a linear equation is equivalent to `kx = m` with `k > 0` and `gcd(k, m) = 1`; the normal form is "
          "unique (question words: normal form kx = m, collect, divide by the gcd, positive coefficient)")
def _linear_normal_form(args, value):
    (span,) = args
    if span.node.kind != "rel" or span.node.text != "=" or len(span.symbols) != 1:
        raise LeanOpError("op_arg_type", f"{span.ref} is not a linear equation in one letter")
    x = span.symbols[0]
    if x != "x":
        raise LeanOpError("op_arg_type", f"{span.ref} is in {x!r}; the normal form `kx = m` names x")
    eq = span_term(span, flip=False)
    parts = (f"(∀ x : ℚ, {eq.text} ↔ (", _h(1), " : ℤ) * x = (", _h(2), " : ℤ)) ∧ (", _h(2), " : ℤ).gcd ", _h(1),
             " = 1 ∧ (0 : ℤ) < ", _h(1))
    st = _statement("value", "eqs", NO_BINDERS, parts, list(value), "ℤ ; ℤ")
    proof = ("refine ⟨fun x : ℚ => ⟨fun h1 => by push_cast; linarith, fun h1 => by push_cast at h1; linarith⟩, "
             "by decide +kernel, by decide +kernel⟩",)
    u = ("  intro v1 v2 h\n  have h1 := (h.1 (?2 / ?1)).1 ((t.1 _).2 (by norm_num))\n  have h2 : v1 * ?2 = v2 * ?1 := by\n"
         "    field_simp at h1\n    exact_mod_cast (by linarith : (v1 : ℚ) * ?2 = v2 * ?1)\n"
         "  have h3 : v1 ∣ ?1 := Int.dvd_of_dvd_mul_right_of_gcd_one (h2 ▸ dvd_mul_right v1 (?2)) "
         "((Int.gcd_comm _ _).trans h.2.1)\n"
         "  have h4 : (?1 : ℤ) ∣ v1 := Int.dvd_of_dvd_mul_left_of_gcd_one (h2.symm ▸ dvd_mul_left ?1 v2) "
         "(by decide +kernel)\n"
         "  have h5 : v1 = ?1 := Int.dvd_antisymm (by omega) (by norm_num) h3 h4\n  subst h5\n  omega")
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("triangle_area2", ("n",) * 6, "int", "ℝ",
          "twice a triangle's area is the absolute determinant of `B − A` and `C − A`, nonzero for a "
          "nondegenerate triangle (question words: area2, |det(B−A, C−A)|, nondegeneracy); refuses collinear "
          "points and a guess that is not |det| (W-DUP)")
def _triangle_area2(args, value):
    x = [number_term(a) for a in args]
    ax, ay, bx, by, cx, cy = (_int(t) for t in x)
    det = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    if det == 0:
        raise LeanOpError("op_arg_type", "triangle_area2: A, B, C are collinear; det = 0 states no nondegeneracy")
    got = _one(value)[0]
    got = int(got.text) if isinstance(got, Lit) else got
    if got != abs(det):
        raise LeanOpError("value_disagrees", f"triangle_area2: the question's points give |det| = {abs(det)}; "
                          f"the guess is {got}")
    binders = NO_BINDERS.data("A B C", "EuclideanSpace ℝ (Fin 2)")
    for name, (p, q) in zip("ABC", ((x[0], x[1]), (x[2], x[3]), (x[4], x[5]))):
        binders = binders.hyp(Term(f"{name} = !₂[{p.text}, {q.text}]", REL))
    det = "(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)"
    st = _statement("value", "eqs", binders, (f"|{det}| = ", _h(1), f" ∧ {det} ≠ 0"), [value], "ℝ")
    u = "  intro v1 h\n  exact (h _ _ _ rfl rfl rfl).1.symm.trans (t _ _ _ rfl rfl rfl).1"
    return LeanBuilt(st, ("subst h1 h2 h3", "norm_num"), uniqueness_proof=u)


@_lean_op("pigeonhole_least_load", ("n", "n"), "int", "ℕ",
          "the least possible maximum box load is a least element: a round-robin map attains it, and "
          "`Fintype.exists_lt_card_fiber_of_mul_lt_card` bounds every map below (question words: pigeonhole, "
          "minimum over distributions of the maximum box load, guaranteed maximum load); refs: objects, boxes")
def _pigeonhole_least_load(args, value):
    m, k = (number_term(a) for a in args)
    fm, fk = f"Fin {m.at(APP + 1)}", f"Fin {k.at(APP + 1)}"
    s = Term(f"{{v : ℕ | ∃ f : {fm} → {fk}, ∀ j : {fk}, (Finset.univ.filter (fun i : {fm} => f i = j)).card ≤ v}}", ATOM)
    st = is_least(s, value, "ℕ")
    proof = ("constructor", f"· refine ⟨fun i : {fm} => ⟨i.val % {k.text}, Nat.mod_lt _ (by decide +kernel)⟩, ?_⟩",
             "  decide +kernel", "· rintro v ⟨f, h1⟩", "  by_contra h2", "  rw [not_le] at h2",
             "  obtain ⟨j, h3⟩ := Fintype.exists_lt_card_fiber_of_mul_lt_card f (n := v) (by simp; omega)",
             "  exact absurd (h1 j) (by omega)")
    return LeanBuilt(st, proof)


@_lean_op("vieta_flip_a", ("n", "n", "n"), "int", "ℤ",
          "Vieta jumping: the other root of the quadratic in a is the one value of the solution set without the "
          "known root; factor by `linear_combination` (question words: Vieta jumping, replace a by the other root "
          "in a); refs: a, b, k of (a²+b²)/(ab+1) = k")
def _vieta_flip_a(args, value):
    return _vieta_flip("a", args, value)


@_lean_op("vieta_flip_b", ("n", "n", "n"), "int", "ℤ",
          "the same jump in b (question words: replace b by the other root in b); refs: a, b, k")
def _vieta_flip_b(args, value):
    return _vieta_flip("b", args, value)


def _vieta_flip(var: str, args, value) -> LeanBuilt:
    a, b, k = (number_term(x, signed=False) for x in args)
    av, bv, kv = _int(a), _int(b), _int(k)
    if av * av + bv * bv != kv * (av * bv + 1):
        raise LeanOpError("op_arg_type", f"(a, b) = ({a.text}, {b.text}) does not solve (a²+b²)/(ab+1) = {k.text}: "
                                         "the references do not name the question's solution")
    if var == "a":
        known = a
        prop = f"a ≠ {a.text} ∧ a ^ 2 + {b.text} ^ 2 = {k.text} * (a * {b.text} + 1)"
    else:
        known = b
        prop = f"b ≠ {b.text} ∧ {a.text} ^ 2 + b ^ 2 = {k.text} * ({a.text} * b + 1)"
    st = value_singleton(Term(f"{{{var} : ℤ | {prop}}}", ATOM), value, "ℤ")
    v = st.holes[0]
    proof = (f"ext {var}", "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]", "constructor", "· rintro ⟨h1, h2⟩",
             f"  have h3 : ({var} - {v}) * ({var} - {known.text}) = 0 := by linear_combination h2",
             "  rcases mul_eq_zero.1 h3 with h4 | h4", "  · linarith", "  · exact absurd (by linarith) h1", "· rintro rfl",
             "  decide +kernel")
    return LeanBuilt(st, proof, uniqueness_proof=_U_SINGLETON)


@_lean_op("vieta_flip_pair", ("n", "n", "n", "n"), "tuple", "ℤ × ℤ",
          "Vieta jumping on `a² + b² − k·ab = c`: the flipped pair (b, a') is the one point of the solution set "
          "with first coordinate b and second coordinate other than a (question words: second root a', the pair "
          "(b, a')); refs: a, b, k, c")
def _vieta_flip_pair(args, value):
    a, b, k = (number_term(x, signed=False) for x in args[:3])
    c = number_term(args[3])
    av, bv, kv = _int(a), _int(b), _int(k)
    if av * av + bv * bv - kv * av * bv != _int(c):
        raise LeanOpError("op_arg_type", f"(a, b) = ({a.text}, {b.text}) does not solve a²+b²−{k.text}ab = {c.text}: "
                                         "the references do not name the question's solution")
    other = kv * bv - av
    st = value_singleton(Term(f"{{p : ℤ × ℤ | p.1 = {b.text} ∧ p.2 ≠ {a.text} ∧ p.2 ^ 2 + {b.text} ^ 2 - "
                              f"{k.text} * p.2 * {b.text} = {c.text}}}", ATOM), value, "ℤ × ℤ")
    proof = ("ext ⟨x, y⟩", "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]", "constructor",
             "· rintro ⟨h1, h2, h3⟩", f"  have h4 : (y - {other}) * (y - {a.text}) = 0 := by linear_combination h3",
             "  rcases mul_eq_zero.1 h4 with h5 | h5", "  · exact ⟨h1, by linarith⟩", "  · exact absurd (by linarith) h2",
             "· rintro ⟨rfl, rfl⟩", "  decide +kernel")
    return LeanBuilt(st, proof, uniqueness_proof=_U_SINGLETON)


@_lean_op("vieta_integer_roots", ("m", "n", "n"), "set", "Set ℤ",
          "the integer roots of a monic quadratic are a set; Vieta's sum and product give the factors, "
          "`linear_combination` checks the factorization (question words: integer roots, Vieta's formulas); refs: "
          "the equation, the sum p and the product q of `x² − px + q = 0`")
def _vieta_integer_roots(args, value):
    span, p, q = args[0], number_term(args[1]), number_term(args[2])
    if span.node.kind != "rel" or span.symbols != ("x",):
        raise LeanOpError("op_arg_type", f"{span.ref} is not an equation in x")
    pv, qv = _int(p), _int(q)
    r = _isqrt(pv * pv - 4 * qv)
    if r * r != pv * pv - 4 * qv:
        raise LeanOpError("op_arg_type", f"x² − {pv}x + {qv} has no integer roots")
    lo, hi = (pv - r) // 2, (pv + r) // 2
    st = value_eq(set_of("x", "ℤ", span_term(span, flip=False)), value, "Set ℤ")
    proof = ("ext x", "simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]", "constructor",
             "· intro h1", f"  have h2 : (x - {lo}) * (x - {hi}) = 0 := by linear_combination h1",
             "  rcases mul_eq_zero.1 h2 with h3 | h3", "  · left; linarith", "  · right; linarith",
             "· rintro (rfl | rfl) <;> decide +kernel")
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact h.symm.trans t")


@_lean_op("arith_sum_closed_form", ("n", "n"), LANE_TYPED, "ℤ ; ℤ",
          "the sum of an arithmetic progression is a quadratic in n, proved by weak induction from n = 1 "
          "(`Nat.le_induction`) (question words: S(n) as a polynomial in n, weak induction); refs: the first "
          "term, the common difference")
def _arith_sum_closed_form(args, value):
    a, d = (number_term(x) for x in args)
    parts = (f"∀ n : ℕ, 1 ≤ n → ∑ i ∈ Finset.range n, ({a.text} + {d.at(MUL)} * (i : ℤ)) = ", _h(1), " * n ^ 2 + ",
             _h(2), " * n")
    st = _statement("value", "eqs", NO_BINDERS, parts, list(value), "ℤ ; ℤ")
    proof = ("intro n h1", "induction n, h1 using Nat.le_induction with", "| base => norm_num",
             "| succ k h2 ih => rw [Finset.sum_range_succ, ih]; push_cast; ring")
    u = ("  intro v1 v2 h\n  have h1 := h 1 le_rfl\n  have h2 := h 2 (by norm_num)\n  have h3 := t 1 le_rfl\n"
         "  have h4 := t 2 (by norm_num)\n  simp [Finset.sum_range_succ] at h1 h2 h3 h4\n  constructor <;> linarith")
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("lpd_move_count", ("n",), "int", "ℕ",
          "the number of moves `n ↦ n − n / minFac n` to reach 1 is the least iterate count that does, an "
          "`IsLeast` over iterates (question words: largest proper divisor, how many moves bring n to 1)")
def _lpd_move_count(args, value):
    (n,) = args
    s = Term(f"{{v : ℕ | (fun n : ℕ => n - n / Nat.minFac n)^[v] {number_term(n, signed=False).arg()} = 1}}", ATOM)
    st = is_least(s, value, "ℕ")
    proof = ("constructor", "· decide +kernel", "· intro v h1", "  by_contra h2", "  rw [not_le] at h2",
             "  interval_cases v <;> exact absurd h1 (by decide +kernel)")
    return LeanBuilt(st, proof)


@_lean_op("smallest_prime_factor", ("n",), "int", "ℕ",
          "`Nat.minFac` is the smallest prime factor; `< N` says N is composite (question words: smallest prime "
          "factor, least prime dividing)")
def _smallest_prime_factor(args, value):
    n = number_term(args[0], signed=False)
    st = _statement("value", "eqs", NO_BINDERS, (f"Nat.minFac {n.arg()} = ", _h(1), " ∧ ", _h(1), f" < {n.text}"),
                    [value], "ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_FIRST)


@_lean_op("euclid_witness", ("n+",), "int", "ℕ",
          "Euclid's witness: the product of the listed primes plus 1 leaves remainder 1 on each of them "
          "(question words: Euclid witness, product + 1, remainder 1 modulo each listed prime); refs: the primes")
def _euclid_witness(args, value):
    ps = [number_term(a, signed=False) for a in args]
    if len(ps) < 2:
        raise LeanOpError("op_arity", "euclid_witness takes two or more primes")
    prod = " * ".join(p.at(MUL + 1) for p in ps)
    st = _statement("value", "eqs", NO_BINDERS, (f"{prod} + 1 = ", _h(1), " ∧ ∀ p ∈ ({", ", ".join(p.text for p in ps),
                                                 "} : Finset ℕ), ", _h(1), " % p = 1"), [value], "ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_FIRST)


@_lean_op("directed_angle_sum", ("n", "n"), "int", "ℤ",
          "directed angles add modulo 180° (question words: directed angle, mod 180°, sum)")
def _directed_angle_sum(args, value):
    return _directed_angle("+", args, value)


@_lean_op("directed_angle_difference", ("n", "n"), "int", "ℤ",
          "directed angles subtract modulo 180° (question words: directed angle, mod 180°, difference)")
def _directed_angle_difference(args, value):
    return _directed_angle("-", args, value)


def _directed_angle(op: str, args, value) -> LeanBuilt:
    a, b = (number_term(x, signed=False) for x in args)
    st = value_eq(Term(f"({a.text} {op} {b.at(ADD + 1)} : ℤ) % 180", MUL), value, "ℤ")
    return LeanBuilt(st, ("decide +kernel",))


@_lean_op("power_of_point", ("n",) * 4, "int", "ℕ",
          "equal secant products PA·PB = PC·PD give the shared power of the point (question words: power of a "
          "point, PA*PB, PC*PD, common power)")
def _power_of_point(args, value):
    a, b, c, d = (number_term(x) for x in args)
    st = _statement("value", "eqs", NO_BINDERS, (f"{a.at(MUL)} * {b.at(MUL + 1)} = ", _h(1), f" ∧ {c.at(MUL)} * "
                                                 f"{d.at(MUL + 1)} = ", _h(1)), [value], "ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_FIRST)


@_lean_op("cross_ratio", ("n",) * 4, LANE_TYPED, "ℚ",
          "the cross-ratio `(t1,t2;t3,t4) = ((t1−t3)(t2−t4)) / ((t1−t4)(t2−t3))` of four line parameters, "
          "evaluated by `norm_num` (question words: cross-ratio, parameters t)")
def _cross_ratio(args, value):
    t1, t2, t3, t4 = (number_term(x).text for x in args)
    lhs = Term(f"(({t1} - {t3} : ℚ) * ({t2} - {t4})) / (({t1} - {t4}) * ({t2} - {t3}))", MUL)
    return LeanBuilt(value_eq(lhs, _one(value)[0], "ℚ"), ("norm_num",))


# ---------------------------------------------------------------- claim ops of bands 24-27 (Spec 03 T-606)
#
# A claim op states the question's own claim (STYLE §5.3). Its computed
# values, if any, are the guess's components. The claim states them as holes
# of its statement (`_claim_holes`, maintainer ruling 2026-10-05, lean-recipes.md
# F-1: `21609 ∣ n ^ 2`, weighed as `claim_statement_hole`), or the proof
# writes them in `?k` slots (`LeanBuilt.proof_values`, `claim_proof_hole`); a
# claim with none weighs nothing (`claim_restated`). `_q` is a question number
# as its magnitude (the template's `qN`), `_s` with its sign (`sN`).

def _q(ref) -> str:
    return number_term(ref, signed=False).text


def _s(ref) -> str:
    return number_term(ref).text


def _claim_of(prop: str, binders: Binders = NO_BINDERS) -> Statement:
    return claim(Term(prop, BINDER), binders)


def _int_var(name: str) -> Binders:
    return NO_BINDERS.data(name, "ℤ")


def _bounds(var: str, m: str, first: int) -> list:
    """`0 ≤ var % m` and `var % m < m` as h<first>, h<first+1> (a residue split's range)."""
    return [f"have h{first} : 0 ≤ {var} % {m} := Int.emod_nonneg {var} (by norm_num)",
            f"have h{first + 1} : {var} % {m} < {m} := Int.emod_lt_of_pos {var} (by norm_num)"]


def _even_half(k: str) -> int:
    e = int(k)
    if e % 2:
        raise LeanOpError("op_arg_type", f"the exponent {k} is odd: `Even.pow_nonneg` does not apply")
    return e // 2


def _claim_holes(op: str, binders: Binders, parts: tuple, value, hole_type: str, want: tuple) -> Statement:
    """A claim whose statement holds its computed values (lean-recipes.md F-1):
    `parts` is text and `_h(k)` holes. `want` is what the op computes from the
    question for each hole; a guess that reads otherwise is refused, because no
    uniqueness theorem pins a claim's hole (`n ≥ 147 → n ^ 2 ≥ 21608` holds too)."""
    values = _one(value)
    try:
        got = tuple(int(v.text if isinstance(v, Lit) else v) for v in values)
    except ValueError:
        raise LeanOpError("op_arg_type", f"{op}: the guess holds {values!r}, not integers") from None
    if got != tuple(want):
        raise LeanOpError("value_disagrees", f"{op}: the question's numbers give {list(want)}; the guess holds {list(got)}")
    return _statement("claim", "prop", binders, parts, values, hole_type)


@_lean_op("square_divides", ("n",), LANE_TYPED, "ℤ",
          "`d ∣ n` gives `d² ∣ n²` by `pow_dvd_pow_of_dvd`; the statement holds the evaluated square, the proof "
          "rewrites it back to `d ^ 2` (question words: squaring the hypothesis, evaluate d^2, the target)",
          kind="claim")
def _square_divides(args, value):
    d = _s(args[0])
    st = _claim_holes("square_divides", _int_var("n").hyp(Term(f"{d} ∣ n", REL)), (_h(1), " ∣ n ^ 2"), value, "ℤ",
                      (int(d) ** 2,))
    proof = (f"rw [show ({st.holes[0]} : ℤ) = {d} ^ 2 by norm_num]", "exact pow_dvd_pow_of_dvd h1 2")
    return LeanBuilt(st, proof, witness=(f"exact ⟨0, dvd_zero {d}⟩",))


@_lean_op("square_divides_lemma", ("n",), LANE_TYPED, "ℤ",
          "`d ∣ n` gives an m with `n = d·m`, and the lemma `n² = d²·m²` that proves `d² ∣ n²`, the square "
          "evaluated (question words: write n = dm, the lemma that writes n^2 as a number times m^2)", kind="claim")
def _square_divides_lemma(args, value):
    d = _s(args[0])
    st = _claim_holes("square_divides_lemma", _int_var("n").hyp(Term(f"{d} ∣ n", REL)),
                      (f"∃ m : ℤ, n = {d} * m ∧ n ^ 2 = ", _h(1), " * m ^ 2"), value, "ℤ", (int(d) ** 2,))
    proof = ("obtain ⟨m, h2⟩ := h1", "exact ⟨m, h2, by rw [h2]; ring⟩")
    return LeanBuilt(st, proof, witness=(f"exact ⟨0, dvd_zero {d}⟩",))


@_lean_op("power_bounds_evaluated", ("n",), LANE_TYPED, "ℤ ; ℤ",
          "`n ≥ d` gives `n² ≥ d²` and `n³ ≥ d³` with both powers evaluated, one goal each; the cube's goal "
          "takes the hint `(n − d)² ≥ 0` (question words: split the goal, close each, the powers evaluated)",
          kind="claim")
def _power_bounds_evaluated(args, value):
    d = _s(args[0])
    st = _claim_holes("power_bounds_evaluated", _int_var("n").hyp(Term(f"n ≥ {d}", REL)),
                      ("n ^ 2 ≥ ", _h(1), " ∧ n ^ 3 ≥ ", _h(2)), value, "ℤ ; ℤ", (int(d) ** 2, int(d) ** 3))
    proof = ("constructor", "· nlinarith", f"· nlinarith [sq_nonneg (n - {d})]")
    return LeanBuilt(st, proof, witness=(f"exact ⟨{d}, le_refl {d}⟩",))


@_lean_op("power_bounds", ("n", "n", "n"), LANE_TYPED, "",
          "`n ≥ d` gives the two stated bounds on `n²` and `n³`, one goal each (question words: goal stack, "
          "conjunction split); refs: d, the square bound, the cube bound", kind="claim")
def _power_bounds(args, value):
    d, b2, b3 = (_s(a) for a in args)
    st = _claim_of(f"n ^ 2 ≥ {b2} ∧ n ^ 3 ≥ {b3}", _int_var("n").hyp(Term(f"n ≥ {d}", REL)))
    proof = (f"have h2 : n ^ 2 ≥ {b2} := by nlinarith", f"have h3 : n ^ 3 ≥ {b3} := by nlinarith", "exact ⟨h2, h3⟩")
    return LeanBuilt(st, proof, witness=(f"exact ⟨{d}, le_refl {d}⟩",))


def _even_power_nonneg(x: str, args) -> LeanBuilt:
    k, b = _q(args[0]), _q(args[1])
    half = _even_half(k)
    st = _claim_of(f"∀ {x} : ℤ, {x} ^ {k} ≥ {b}")
    proof = (f"intro {x}", f"have h1 : ({k} : ℕ) = {half} + {half} := by decide +kernel",
             f"exact Even.pow_nonneg ⟨{half}, h1⟩ {x}")
    return LeanBuilt(st, proof)


def _register_even_power(x: str) -> None:
    # One op per bound letter: the questions of 24.7 and 24.21 write their
    # claim outside `$…$`, so the letter has no `vN` reference (a question
    # defect, reported); the op line's condition reads it, as the template's
    # bind lines did.
    @_lean_op(f"even_power_nonneg_{x}", ("n", "n"), LANE_TYPED, "",
              f"an even power is nonnegative (`Even.pow_nonneg`) for every integer {x}: introduce {x}, then the "
              "exponent's evenness (question words: for all integers, introduce, forall-intro); refs: the "
              "exponent, the bound 0", kind="claim")
    def build(args, value):
        return _even_power_nonneg(x, args)


for _x in "nmxtky":
    _register_even_power(_x)


def _even_power_square(x: str, args) -> LeanBuilt:
    k, b = _q(args[0]), _q(args[1])
    half = _even_half(k)
    base = x if half == 1 else f"{x} ^ {half}"
    st = _claim_of(f"∀ {x} : ℤ, {x} ^ {k} ≥ {b}")
    proof = (f"intro {x}", f"have h1 : {x} ^ {k} = ({base}) ^ 2 := by ring", "rw [h1]",
             f"exact sq_nonneg ({base})")
    return LeanBuilt(st, proof)


def _register_even_power_square(x: str) -> None:
    # 24.7 since 2026-11-06 (W-DSLB): the question asks to close the goal as a square and to state
    # the square form, and the DSL answer is `v^e=(v^(e/2))^2>=0`. The body writes that square
    # (`h1`), so every number of the answer is in the body (L58); `Even.pow_nonneg` holds no `2`.
    @_lean_op(f"even_power_square_{x}", ("n", "n"), LANE_TYPED, "",
              f"an even power of an integer {x} is a square, so it is nonnegative: introduce {x}, rewrite "
              f"{x}^e as ({x}^(e/2))^2 by ring, then `sq_nonneg` (question words: forall, fresh eigenvariable, "
              "close as a square, square form); refs: the exponent, the bound 0", kind="claim")
    def build(args, value):
        return _even_power_square(x, args)


for _x in "nmxt":
    _register_even_power_square(_x)


def _residue_split(var: str, m: str, h: int, lemmas: str, at: str = "") -> list:
    """The residue split of STYLE's `residue_cases` shape: the two range facts
    from h<h>, then `interval_cases` named h<h+2>, each case closed by `simp`."""
    tail = f" at {at}" if at else ""
    return _bounds(var, m, h) + [f"interval_cases h{h + 2} : {var} % {m} <;> simp [{lemmas}, h{h + 2}]{tail}"]


@_lean_op("power_residue_fixed", ("n", "n"), LANE_TYPED, "",
          "`n^k ≡ n (mod m)` for every integer, one case per residue (question words: exhaustive residue cases, "
          "n^k==n mod m); refs: k, m", kind="claim")
def _power_residue_fixed(args, value):
    k, m = (_q(a) for a in args)
    st = _claim_of(f"n ^ {k} % {m} = n % {m}", _int_var("n"))
    return LeanBuilt(st, tuple(_residue_split("n", m, 1, "pow_succ, Int.mul_emod")))


@_lean_op("power_residue_set", ("n", "n", "n+"), LANE_TYPED, "",
          "the residues `n^k mod m` take lie in the stated set, one case per residue (question words: exhaustive "
          "residue cases, n^k mod m in {…}); refs: k, m, the set's elements", kind="claim")
def _power_residue_set(args, value):
    k, m = _q(args[0]), _q(args[1])
    elems = ", ".join(_q(a) for a in args[2:])
    st = _claim_of(f"n ^ {k} % {m} ∈ ({{{elems}}} : Finset ℤ)", _int_var("n"))
    return LeanBuilt(st, tuple(_residue_split("n", m, 1, "pow_succ, Int.mul_emod")))


@_lean_op("divides_shifted_product", ("n", "n+"), LANE_TYPED, "",
          "`m ∣ n(n+a)…` for every integer, one case per residue mod m (question words: exhaustive residue cases, "
          "m divides); refs: m, the shifts a", kind="claim")
def _divides_shifted_product(args, value):
    m = _q(args[0])
    prod = " * ".join(["n"] + [f"(n + {_q(a)})" for a in args[1:]])
    st = _claim_of(f"{m} ∣ {prod}", _int_var("n"))
    return LeanBuilt(st, tuple(_residue_split("n", m, 1, "Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod")))


@_lean_op("parity_product", ("n",), LANE_TYPED, "",
          "`n(n+a)` is even: split on `n mod 2` (question words: even, splitting on n mod 2, parity)", kind="claim")
def _parity_product(args, value):
    a = _q(args[0])
    st = _claim_of(f"2 ∣ n * (n + {a})", _int_var("n"))
    proof = ("have h1 : n % 2 = 0 ∨ n % 2 = 1 := by omega",
             "rcases h1 with h2 | h2 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h2]")
    return LeanBuilt(st, proof)


_SIX_SHAPES = {
    # name: (factor texts from the refs, simp lemmas of the two leaves)
    "six_divides_shifted": (lambda a: [f"(n + {a[0]})", f"(n + {a[1]})", f"(n + {a[2]})"], "Int.add_emod"),
    "six_divides_lower": (lambda a: [f"(n - {a[0]})", f"(n - {a[1]})", "n"], "Int.sub_emod"),
    "six_divides_upper": (lambda a: ["n", f"(n + {a[0]})", f"(n + {a[1]})"], "Int.add_emod"),
    "six_divides_linear": (lambda a: ["n", f"(n + {a[0]})", f"({a[1]} * n + {a[2]})"], "Int.add_emod"),
    "six_divides_centered": (lambda a: [f"(n - {a[0]})", "n", f"(n + {a[1]})"], "Int.add_emod, Int.sub_emod"),
}


def _six_divides(name: str, args) -> LeanBuilt:
    factors, lemmas = _SIX_SHAPES[name]
    d, rest = _q(args[0]), [_q(a) for a in args[1:]]
    prod = " * ".join(factors(rest))
    st = _claim_of(f"{d} ∣ {prod}", _int_var("n"))
    proof = (f"have h1 : 2 ∣ {prod} := by", "  have h2 : n % 2 = 0 ∨ n % 2 = 1 := by omega",
             f"  rcases h2 with h3 | h3 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, {lemmas}, h3]",
             f"have h4 : 3 ∣ {prod} := by", "  have h5 : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega",
             f"  rcases h5 with h6 | h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, {lemmas}, h6]", "omega")
    return LeanBuilt(st, proof)


def _register_six(name: str, params: tuple, shape: str) -> None:
    @_lean_op(name, params, LANE_TYPED, "",
              f"`6 ∣ {shape}` for every integer: a parity leaf and a mod-3 leaf, joined by `omega` (question words: "
              "parity leaf, mod-3 leaf, assemble); refs: 6, then the shape's constants", kind="claim")
    def build(args, value):
        return _six_divides(name, args)


_register_six("six_divides_shifted", ("n",) * 4, "(n+a)(n+b)(n+c)")
_register_six("six_divides_lower", ("n",) * 3, "(n−a)(n−b)n")
_register_six("six_divides_upper", ("n",) * 3, "n(n+a)(n+b)")
_register_six("six_divides_linear", ("n",) * 4, "n(n+a)(bn+c)")
_register_six("six_divides_centered", ("n",) * 3, "(n−a)n(n+b)")


@_lean_op("square_plus_one_reduction", ("n",), LANE_TYPED, "",
          "`n² + 1 ≡ 0 (mod m)` is impossible: it reduces to `n² ≡ m − 1`, a non-residue (question words: derive a "
          "contradiction, −1 is a quadratic non-residue mod m)", kind="claim")
def _square_plus_one_reduction(args, value):
    m = _q(args[0])
    st = _claim_of(f"(n ^ 2 + 1) % {m} ≠ 0", _int_var("n"))
    proof = ["intro h1", f"have h2 : n ^ 2 % {m} = {int(m) - 1} := by omega"]
    proof += _bounds("n", m, 3) + [f"interval_cases h5 : n % {m} <;> simp [pow_succ, Int.mul_emod, h5] at h2"]
    return LeanBuilt(st, tuple(proof))


@_lean_op("square_plus_one_with_residue", ("n", "n"), LANE_TYPED, "",
          "the reduction of `n² + 1 ≡ 0 (mod m)` stated with the non-residue it reaches (question words: reduce "
          "to, not a square residue); refs: m, the residue", kind="claim")
def _square_plus_one_with_residue(args, value):
    m, r = (_q(a) for a in args)
    st = _claim_of(f"(n ^ 2 + 1) % {m} ≠ 0 ∧ n ^ 2 % {m} ≠ {r}", _int_var("n"))
    proof = [f"have h1 : n ^ 2 % {m} ≠ {r} := by", "  intro h2"]
    proof += ["  " + ln for ln in _bounds("n", m, 3)]
    proof += [f"  interval_cases h5 : n % {m} <;> simp [pow_succ, Int.mul_emod, h5] at h2", "exact ⟨by omega, h1⟩"]
    return LeanBuilt(st, tuple(proof))


@_lean_op("square_plus_one_nonzero", ("n",), LANE_TYPED, "",
          "`(n² + 1) mod m ≠ 0` for every integer, one case per residue (lean-recipes F-5: `residue_cases` with "
          "`Int.add_emod`) (question words: no integer n satisfies n^2+1 ≡ 0 (mod m), square residues)",
          kind="claim")
def _square_plus_one_nonzero(args, value):
    m = _q(args[0])
    st = _claim_of(f"(n ^ 2 + 1) % {m} ≠ 0", _int_var("n"))
    return LeanBuilt(st, tuple(recipe("residue_cases", var="n", m=Term(m, ATOM), negated=False, sums=True)))


@_lean_op("square_nonresidue", ("n", "n"), LANE_TYPED, "",
          "`x² mod m ≠ r` for every integer: assume it, then refute each residue of x (lean-recipes F-4/F-5: "
          "`residue_cases`, negated) (question words: non-residue, unreachable, no integer x with x^2 ≡ r); "
          "refs: m, r", kind="claim")
def _square_nonresidue(args, value):
    m, r = (_q(a) for a in args)
    st = _claim_of(f"x ^ 2 % {m} ≠ {r}", _int_var("x"))
    return LeanBuilt(st, tuple(recipe("residue_cases", var="x", m=Term(m, ATOM), negated=True, sums=False)))


@_lean_op("nonresidue_and_parity", ("n", "n", "n"), LANE_TYPED, "",
          "two leaves joined: `x² mod m ≠ r` by residues and `2 ∣ x(x+a)` by parity (question words: two "
          "certified leaves, merge, assembled together); refs: m, r, a", kind="claim")
def _nonresidue_and_parity(args, value):
    m, r, a = (_q(x) for x in args)
    st = _claim_of(f"x ^ 2 % {m} ≠ {r} ∧ 2 ∣ x * (x + {a})", _int_var("x"))
    proof = ["constructor", "· intro h1"] + ["  " + ln for ln in _bounds("x", m, 2)]
    proof += [f"  interval_cases h4 : x % {m} <;> simp [pow_succ, Int.mul_emod, h4] at h1",
              "· have h5 : x % 2 = 0 ∨ x % 2 = 1 := by omega",
              "  rcases h5 with h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h6]"]
    return LeanBuilt(st, tuple(proof))


@_lean_op("odd_sum_strong_induction", ("n",), LANE_TYPED, "",
          "`Σ c(2i+1) = c·n²` over `i < n`, by strong induction (question words: closed form, strong induction)",
          kind="claim")
def _odd_sum_strong_induction(args, value):
    c = _q(args[0])
    st = _claim_of(f"∀ n : ℕ, ∑ i ∈ Finset.range n, {c} * (2 * i + 1) = {c} * n ^ 2")
    proof = ("intro n", "induction n using Nat.strong_induction_on with", "| _ n ih =>", "  rcases n with _ | k",
             "  · simp", "  · rw [Finset.sum_range_succ, ih k (Nat.lt_succ_self k)]; ring")
    return LeanBuilt(st, proof)


def _param_kinds(op: LeanOpDef, n: int) -> list | None:
    """The reference kind of each of `n` arguments, or None when the op does
    not take `n`: a last param `k+` takes the rest of the line (one or more)."""
    if op.params and op.params[-1].endswith("+"):
        fixed = list(op.params[:-1])
        return fixed + [op.params[-1][:-1]] * (n - len(fixed)) if n > len(fixed) else None
    return list(op.params) if n == len(op.params) else None


def _arity(op: LeanOpDef) -> str:
    if op.params and op.params[-1].endswith("+"):
        return f"{len(op.params)} or more"
    return str(len(op.params))


def _resolve(op: LeanOpDef, call: tuple, atoms) -> list:
    if call[0] != "call" or any(a[0] != "ref" for a in call[2]):
        raise LeanOpError("op_arg_type", f"a Lean op takes question references only, got {call}")
    refs = [a[1] for a in call[2]]
    kinds = _param_kinds(op, len(refs))
    if kinds is None:
        raise LeanOpError("op_arity", f"{op.name} takes {_arity(op)} references, the line gives {len(refs)}")
    out = []
    for ref, kind in zip(refs, kinds):
        if ref[0] != kind:
            raise LeanOpError("op_arg_type", f"{op.name}: {ref} where a `{kind}` reference is needed")
        try:
            out.append(atoms.ref(ref))
        except (T.Unreadable, T.UnknownReference) as exc:
            raise LeanOpError("unreadable", f"{ref}: {exc}") from None
    return out


def compile_lean_lane(lane, question: str, guess: str):
    """(Filled, typing, LeanOp) of a Lean op lane for one draw: the `op:` line
    the question selects (first match, as `bind:` lines), its references read
    from the transcribed question, the value read from the guess with the op's
    comparator type and written as the Lean literal of its hole type (a
    lane-typed op: the lane's typing, `lane_spec.derive_holes`). The body is
    `Statement.body(proof)`, the `?k` slots of a claim's proof filled with its
    computed values; the LeanOp carries what `emit.lean_op_theorems` checks
    beside `t`. Raises `LeanOpError` with a reject code."""
    from olympiad_data.tool_records import comparator as C

    line = LS.select_op(lane, question)
    if line is None:
        raise LeanOpError("unbound_template", "no `op:` line selects this question")
    op = lean_op(line.call[1])
    _lane_agrees(lane, op)
    atoms = T.transcribe(question, **lane.declarations())
    args = _resolve(op, line.call, atoms)
    if op.kind == "verdict":
        return _compile_verdict(lane, line, op, args, guess)
    outcome = LS.CLAIM_OUTCOME if op.kind == "claim" else LS.VALUE_OUTCOME
    if op.comparator is LANE_TYPED:
        typing = LS.outcome_typing(lane, outcome, guess)
        try:
            value = [Lit(h) for h in LS.derive_holes(lane, guess)]
        except LS.FillError as exc:
            raise LeanOpError(exc.code, exc.detail) from None
    else:
        read = LS.read_for(lane, guess)
        typing = (op.comparator, read)
        try:
            value = C.read_guess(guess, op.comparator, read)
        except C.ValueError_ as exc:
            raise LeanOpError("guess_unreadable", str(exc)) from None
    built = op.build(args, value)
    st = built.statement
    if st.kind != op.kind:
        raise LeanOpError("op_kind", f"{op.name} is a {op.kind} op but built a {st.kind} statement")
    proof, slots = _fill_proof_slots(list(built.proof), list(built.proof_values))
    body = st.body(proof)
    if slots:
        st = replace(st, proof_holes=_body_offsets(body, st.signature, slots))
    holes = list(st.holes) or [_slot_text(v) for v in built.proof_values]
    filled = LS.Filled(body, outcome, line, lane.op_lines.index(line), 0, "", st.signature, holes, st.match)
    from olympiad_data.tool_records.emit import LeanOp

    lean = LeanOp(st, dict(built.others), {k: tuple(v) for k, v in built.refutes}, built.witness,
                  built.uniqueness_proof)
    return filled, typing, lean


def _lane_outcomes(lane) -> set:
    """The outcomes a verdict op lane declares: its labels and patterns, and
    `(value)` when the lane is `kind: value …` with a plain `type:` and no
    pattern (a pattern lane's `type:` types the captures)."""
    out = set(lane.label_outcomes()) | set(LS.pattern_outcomes(lane))
    if "value" in lane.kinds() and lane.value_type() is not None and not LS.pattern_outcomes(lane):
        out.add(LS.VALUE_OUTCOME)
    return out


def _compile_verdict(lane, line, op: LeanOpDef, args, guess: str):
    """A verdict op lane: the outcome the guess names, its holes read with the
    lane's typing, and the op's statement of that outcome; the op's `others`
    must be every other outcome the lane declares (each one refuted beside
    `t`, `lean.exclusivity`), so a lane outcome no op statement covers is
    refused, never skipped."""
    from olympiad_data.tool_records.emit import LeanOp

    outcome = LS.outcome_of(lane, guess)
    declared = _lane_outcomes(lane)
    if outcome not in declared:
        raise LeanOpError("verdict_outcome", f"the guess {guess!r} names no outcome of the lane {sorted(declared)}")
    typing = LS.outcome_typing(lane, outcome, guess)
    try:
        value = [Lit(h) for h in LS.derive_holes(lane, guess)]
    except LS.FillError as exc:
        raise LeanOpError(exc.code, exc.detail) from None
    built = op.build(args, outcome, value)
    st = built.statement
    if st.kind != LS.outcome_kind(outcome):
        raise LeanOpError("op_kind", f"{op.name} built a {st.kind} statement for the {LS.outcome_kind(outcome)} "
                                     f"outcome {outcome!r}")
    others = dict(built.others)
    if set(others) != declared - {outcome}:
        raise LeanOpError("verdict_outcomes", f"{op.name} states the other outcomes {sorted(others)}; the lane declares "
                                              f"{sorted(declared - {outcome})}")
    proof, slots = _fill_proof_slots(list(built.proof), list(built.proof_values))
    body = st.body(proof)
    if slots:
        st = replace(st, proof_holes=_body_offsets(body, st.signature, slots))
    filled = LS.Filled(body, outcome, line, lane.op_lines.index(line), 0, "", st.signature, list(st.holes), st.match)
    lean = LeanOp(st, others, {k: tuple(v) for k, v in built.refutes}, built.witness, built.uniqueness_proof)
    return filled, typing, lean


# `?k` and `?(k)` in an op's proof lines: the k-th computed value of a claim
# (the template lane's slot, STYLE §5.3). `?_` is Lean's own placeholder.
_PROOF_SLOT = re.compile(r"\?(?:(\d+)|\((\d+)\))")


def _fill_proof_slots(lines: list, values: list) -> tuple:
    """The proof lines with each `?k` slot replaced by the k-th computed value
    (`?(k)`: parenthesized where the value needs it, `lane_spec.paren`), and
    (k, line index, start, end) of every filled slot. A slot with no value,
    or a value no slot takes, is refused: the op's proof and its values must
    agree."""
    out, slots, used = [], [], set()
    for i, line in enumerate(lines):
        pieces, last, pos = [], 0, 0
        for m in _PROOF_SLOT.finditer(line):
            k = int(m.group(1) or m.group(2))
            if not 1 <= k <= len(values):
                raise LeanOpError("proof_slot", f"proof line {line!r} has slot {m.group(0)} but the op gives "
                                                f"{len(values)} value(s)")
            text = _slot_text(values[k - 1])
            text = LS.paren(text) if m.group(2) else text
            pieces.append(line[last:m.start()])
            pos += m.start() - last
            slots.append((k, i, pos, pos + len(text)))
            pieces.append(text)
            pos += len(text)
            last = m.end()
            used.add(k)
        pieces.append(line[last:])
        out.append("".join(pieces))
    if used != set(range(1, len(values) + 1)):
        raise LeanOpError("proof_slot", f"the op gives {len(values)} value(s) but the proof fills {sorted(used)}")
    return out, slots


def _slot_text(value) -> str:
    """A claim's computed value as written in its proof slot: a `Lit`'s text
    (lane-typed), or the Lean text the op wrote."""
    if isinstance(value, Lit):
        return value.text
    if isinstance(value, str):
        return value
    raise LeanOpError("proof_slot", f"a proof slot value is Lean text or a Lit, got {value!r}")


def _body_offsets(body: str, signature: str, slots: list) -> tuple:
    """(k, start, end) in `body` of slots given as (k, proof line index, start,
    end): the proof lines follow the signature line, indented 2 spaces."""
    lines = body.split("\n")
    first = lines.index(signature) + 1
    starts, pos = [], 0
    for ln in lines:
        starts.append(pos)
        pos += len(ln) + 1
    return tuple((k, starts[first + i] + 2 + a, starts[first + i] + 2 + b) for k, i, a, b in slots)


def _lane_agrees(lane, op: LeanOpDef) -> None:
    """A Lean op fixes the comparator type and the Lean type of its value, so
    a lane's `type:` or `hole-type:` that says otherwise is refused, never
    obeyed: the value's Lean literal depends on both. A lane-typed op needs
    the lane's typing where it writes holes, and the op's record kind is the
    lane's."""
    kinds = lane.kinds()
    if kinds and kinds != {op.kind} and op.kind != "verdict":
        raise LeanOpError("op_kind", f"the lane's `kind: {lane.get('kind')}` but {op.name} writes a {op.kind} record")
    have = " ; ".join(lane.hole_types()) or None
    if op.kind == "verdict":
        if not kinds or not kinds <= {"value", "verdict"} or "verdict" not in kinds:
            raise LeanOpError("op_kind", f"{op.name} is a verdict op; the lane's `kind: {lane.get('kind')}` is not "
                                         "`verdict` or `value verdict`")
        if have != (op.hole_type or None):
            raise LeanOpError("op_typing_mismatch", f"{op.name} writes holes of type {op.hole_type or 'none'}; the "
                                                    f"lane declares `hole-type: {have}`")
        return
    if op.comparator is LANE_TYPED:
        if have != (op.hole_type or None) or (have and lane.value_type() is None):
            raise LeanOpError("op_typing_mismatch", f"{op.name} reads the guess with the lane's typing: the lane "
                                                    f"declares `type:` and `hole-type: {op.hole_type}` (it has "
                                                    f"`type: {lane.value_type()}`, `hole-type: {have}`)")
        return
    for key, got, want in (("type", lane.value_type(), op.comparator), ("hole-type", have, op.hole_type)):
        if got is not None and got != want:
            raise LeanOpError("op_typing_mismatch", f"the lane's `{key}: {got}` but {op.name} gives {want}")


def lean_static_problems(lane) -> list:
    """What a Lean op lane gets wrong before any draw (lint L99): an op name
    `LEAN_OPS` does not hold, the wrong number of references, a reference of
    the wrong kind, a nested call, a `type:`/`hole-type:` the op does not give."""
    out = []
    for line in lane.op_lines:
        call = line.call
        if call[0] != "call":
            out.append(f"op line {line.text!r}: a Lean op line is one call")
            continue
        try:
            op = lean_op(call[1])
            _lane_agrees(lane, op)
        except LeanOpError as exc:
            out.append(f"op line {line.text!r}: {exc.detail}")
            continue
        args = call[2]
        kinds = _param_kinds(op, len(args))
        if kinds is None:
            out.append(f"op line {line.text!r}: {op.name} takes {_arity(op)} references, the line gives {len(args)}")
            continue
        for a, kind in zip(args, kinds):
            if a[0] != "ref" or a[1][0] != kind:
                out.append(f"op line {line.text!r}: {op.name} needs a `{kind}` reference where the line gives {a}")
    return out


def _load_area_modules(directory=None, package: str | None = None) -> tuple:
    """Import every `lean_<area>.py` module of `directory` (default: this package): each registers
    its ops with `_lean_op` on import. The area modules (geometry, analysis, ...) import this
    module's builders and recipes, so they load after it; an import error in one of them is
    raised, never skipped."""
    import importlib
    import pkgutil
    from pathlib import Path
    directory = Path(__file__).parent if directory is None else Path(directory)
    package = __package__ if package is None else package
    names = sorted(m.name for m in pkgutil.iter_modules([str(directory)]) if m.name.startswith("lean_"))
    for name in names:
        importlib.import_module(f"{package}.{name}")
    return tuple(names)


AREA_MODULES = _load_area_modules()
