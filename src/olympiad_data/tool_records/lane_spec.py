"""Lane blocks (STYLE.md §8.4): the per-lane contract a family file declares.

The one source of the lane-block contract (STYLE.md v2.2).
`scripts/trace_design/lanes.py` is a re-export of this module, so the linter
and the record emitter (`tool_records.emit`) match and fill templates with the
same code; `tests/tool_records/test_shared_parity.py` checks the identity.
`src/` never imports `scripts/`.

A ```lane block holds what is true of every record of one lane: the template
its body or statement follows, the kinds of literal it may contain, the
uniqueness proof of its value (Lean), its verdict table, its nlinarith hints
and its admission predicates. `lint_records.py` reads the blocks through this
module; nothing here runs Lean or the sampler. v2.2 adds `bind:`, `proof:`,
`type:` and `read:`, and `fill_record_body` turns a block, a question and a
guess into the record body (see the section at the end).

Template language (STYLE.md §8.4.2). A template is the literal text of a
Python body or of a Lean signature line, with slots:

    #k    a numeric literal the question states (grounded); the same k twice
          means the same text
    ##k   a literal run the question states: numbers joined by `, ` `; ` `/`
          and spaces (a matrix or set body); grounded
    #qN   the N-th number of the question, in question order (grounded)
    $k    a numeric literal the question need not state (a witness, a bound,
          a hint constant); allowed in Lean `hints:` only
    ?k    the k-th hole of the record (`hole:` header, ` ; `-separated)
    @k    an operator or relation the question writes: + - * / // % ** < ≤ > ≥ = ≠ ∣
          (the question's own operator, transcribed; the same k twice means the same one)
    %k    a letter the question writes (v2.3): one Latin or Greek letter of a
          `$...$` span, bound by a `bind:` line to `vN`; the same k twice means
          the same letter (see `question_letters`)
    &k    a structure the question states (v2.6): a bracket group after `=`,
          `:` or `∈` holding names, numbers, pairs, maps or nested groups,
          bound by a `bind:` line to `dN` (or `dN:list`) and filled as a
          Python literal (`question_structures`, `structure_literal`)
    ~k    a propositional formula the question states (v2.7): the text after
          a Greek-letter name and `=` (`φ=((!Q&Q)->P)`), bound by a `bind:`
          line to `fN` and filled as a Python boolean expression over the
          formula's variables (`question_formulas`, `formula_python`)
    ±     in `hints:` only: `- ` or `+ ` (the sign-normalized centre)

A Python lane may list alternative templates, separated by a line `====`,
where the question's own expression changes shape (a term that is absent
when its coefficient is 0), and, since v2.4, as program variants: a `bind:`
line that lists several alternatives (`alt=1|2|3`) lets the draw key pick one
per draw (`DrawKey`, STYLE §8.4.3). A Lean lane lists them as several
`signature:` lines, or as one `verdict:` line per label.

Every other character is fixed text. A number in fixed text is a lane
constant: writing it in the template is its declaration (REVIEW-1 B-3a).
"""
from __future__ import annotations

import ast
import hashlib
import math
import re
import warnings
from dataclasses import dataclass, field
from fractions import Fraction

# ---------------------------------------------------------------- numbers

# A question number: digits with optional thousands groups and decimals. Digits
# that continue a name (`y0`, `t1`, `H3`, `add4`, `A2B2C2`) are part of the name,
# not a number (v2.1, bug 5, G6: v2 read `y0` as the number 0). Two cases that
# look like a name are numbers, measured over 73,200 draws of every family
# stage: digits after a LaTeX command (`\le5`, `\ge0`, `\cdot9` in 8.4, 66.1,
# 66.2, 66.6) and a subscript (`v_2`, the prime of a valuation in 8.4). A
# regex lookbehind cannot see the whole run of letters, so `_qnum_matches`
# filters the matches of `_QNUM_ANY`.
_QNUM_ANY = re.compile(r"(?<![\d.])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d])|(?<![\d.])\d+(?:\.\d+)?(?![\d])")


def _continues_name(text: str, start: int) -> bool:
    """True when the digits at `start` continue a name: a letter precedes them
    and the run of letters is not a LaTeX command (`\\le`)."""
    i = start
    while i > 0 and text[i - 1].isalpha():
        i -= 1
    if i == start:
        return False  # `_`, space, operator or start: a number
    return not (i > 0 and text[i - 1] == "\\")


def _qnum_matches(text: str) -> list:
    return [m for m in _QNUM_ANY.finditer(text) if not _continues_name(text, m.start())]


def _norm(num: str) -> str:
    """Canonical digit string: no separators, no leading zeros (`007` -> `7`)."""
    num = num.replace(",", "")
    if "." in num:
        whole, frac = num.split(".", 1)
        return f"{int(whole)}.{frac}"
    return str(int(num))


@dataclass
class QNum:
    """One number of the question. `alts` are its readings: a comma group such
    as `63,144` is either one number (63144) or two list elements (63, 144);
    the question alone cannot say which (REVIEW-1 M-5), so both are kept."""

    text: str
    merged: str
    parts: list

    def found_in(self, have: set) -> bool:
        return self.merged in have or (len(self.parts) > 1 and all(p in have for p in self.parts))

    def readings(self) -> set:
        return {self.merged, *self.parts}


def question_numbers(question: str) -> list:
    out = []
    for m in _qnum_matches(question):
        text = m.group(0)
        merged = _norm(text)
        parts = [_norm(p) for p in re.split(r",", text)] if "," in text else [merged]
        out.append(QNum(text, merged, parts))
    return out


def question_number_set(question: str) -> set:
    s = set()
    for q in question_numbers(question):
        s |= q.readings()
    return s


# ---------------------------------------------------------------- letters (v2.3)

# A question letter (STYLE §8.4.3, `vN`): one Latin letter (A-Z, a-z) or Greek
# letter (Α-Ω, α-ω; U+03A2 is unassigned) inside a `$...$` span, in question
# order, a repeated letter counted at each occurrence (as `qN` counts
# numbers). Juxtaposed letters are separate letters: `$ri = G$` writes r, i,
# G (the DSL writes a product by juxtaposition). Not letters: π (the
# constant; the comparator reads π as pi and the generator pools exclude it),
# the letters of a LaTeX command (`\times`, `\Delta`) and of a text group
# (`\text{...}`), and anything outside a `$...$` span (prose). A function
# name is a letter (`$G(x) = 5/(x + 99)$` writes G, x, x): `h(l + k)` in
# 5.8.5 is a product, so the letter reader cannot tell a call from a
# product, and the lane block says which letters it uses. A subscript is
# not part of its letter: `x_1` writes the letter x and the number 1 (§4.3).
_MATH_SPAN = re.compile(r"\$([^$]*)\$")
_LATEX_WORD = re.compile(r"\\(?:text|mathrm|operatorname|mbox)\{[^{}]*\}|\\[A-Za-z]+")
_LETTER = re.compile(r"[A-Za-zΑ-ΡΣ-Ωα-ω]")
NOT_LETTERS = frozenset("π")
# Greek letters that are Lean syntax, not identifiers: `λ` is `fun`, `Π` and
# `Σ` are binder notation. A Lean fill refuses them (the fill fails loudly).
LEAN_RESERVED_LETTERS = frozenset("λΠΣ")


# A keyword a span writes with a space on each side is a word, not letters:
# `$3y − 5 < −8 or 3y − 5 > 22$` writes y, y; `$55 mod 6$` writes none. At a
# span edge it stays letters: `$or = N$` (5.8.2) is the product o·r, and a
# connective always has an operand on each side. The transcriber reads these
# words too (`ops.transcribe`, its `word` token); in every span it parses the
# two readers agree, and it reads an edge `or` as residue (`word-or-letters`).
_SPAN_KEYWORD = re.compile(r"(?<= )(?:or|and|mod)(?= )")


def question_letters(question: str) -> list:
    """The question's letters in order, repeats kept (the `vN` references).
    A space-bounded `or`, `and` or `mod` inside a span is a keyword, not three
    letters (Spec 03, S3-2D LET)."""
    out = []
    for m in _MATH_SPAN.finditer(question):
        span = _LATEX_WORD.sub(lambda x: " " * len(x.group(0)), m.group(1))
        span = _SPAN_KEYWORD.sub(lambda x: " " * len(x.group(0)), span)
        out += [c for c in _LETTER.findall(span) if c not in NOT_LETTERS]
    return out


# ---------------------------------------------------------------- structures (v2.6)

# A question structure (STYLE §8.4.2 `&k`, §8.4.3 `dN`): a bracket group the
# question writes, inside or outside a `$...$` span, whose content is data:
#
#   structure := `[` items `]` | `{` items `}` | `\{` items `\}` | `(` items `)`
#   items     := empty | item (sep item)*      one separator kind per level, `,` or `;`
#   item      := structure | atom | key `↦` item | key `:` item      (a map entry)
#   atom      := name | number                 name: a letter, then letters, digits, `_`
#                                              number: optional minus, digits, `/digits` or `.digits`
#
# A group is a map when every item is an entry, and it is no structure when
# entries and plain items mix. A parenthesis group is a structure only with a
# separator or an entry: `(x+1)`, `(lite)` and prose asides are not data. A
# structure is a stated datum: its opener follows `=`, `:` or `∈` (spaces
# between allowed), as in `L=[a,e]`, `objects: {p0↦q0}`, `steps∈\{1,2\}`. So
# an argument list or LaTeX argument (`f(a,b)`, `E[X]`, `\frac{x}`,
# `δ(S,0)`) and notation the question only names (`Find $(x,y)$`, `$[ABD]$`)
# are no structure. A group that does not parse is skipped and the scan goes
# on inside it, so `(with L=[a,e])` yields `[a,e]`. A number with a leading
# zero (`01`) is no atom: it is a digit string, and `int` would lose it. `π` is
# the constant, never a name. Structures are numbered in question order, 1-based.
_STRUCT_CLOSE = {"[": "]", "(": ")", "{": "}"}
_STRUCT_NAME = re.compile(r"[A-Za-zΑ-ΡΣ-Ωα-ω][A-Za-z0-9_Α-ΡΣ-Ωα-ω]*")
_STRUCT_NUMBER = re.compile(r"[−-]?(?:0|[1-9]\d*)(?:/[1-9]\d*|\.\d+)?")
_STRUCT_INTRO = frozenset("=:∈")


class _NotStructure(Exception):
    pass


@dataclass(frozen=True)
class Structure:
    """One question structure: its text as written and its parse tree. A node
    is ("atom", "name"|"number", text) or ("group", opener, is_map, items),
    where a map's items are (key node, value node) pairs."""

    text: str
    node: tuple


def _struct_parse(q: str, i: int) -> tuple:
    """Parse the structure whose opener starts at `i` (`[`, `(`, `{` or `\\{`).
    Returns (node, end index). Raises _NotStructure."""
    n = len(q)

    def ws(j):
        while j < n and q[j] == " ":
            j += 1
        return j

    def opener(j):
        if q.startswith("\\{", j):
            return "{", j + 2, "\\}"
        if j < n and q[j] in _STRUCT_CLOSE:
            return q[j], j + 1, _STRUCT_CLOSE[q[j]]
        return None

    def atom(j):
        j = ws(j)
        for kind, rx in (("number", _STRUCT_NUMBER), ("name", _STRUCT_NAME)):
            m = rx.match(q, j)
            if m and not (kind == "number" and m.end() < n and (q[m.end()].isalpha() or q[m.end()] == "_")):
                if kind == "name" and "π" in m.group(0):
                    raise _NotStructure("π is the constant, not a name")
                return ("atom", kind, m.group(0)), m.end()
        raise _NotStructure(f"no atom at {q[j:j + 8]!r}")

    def item(j):
        j = ws(j)
        if opener(j):
            return group(j)
        return atom(j)

    def group(j):
        op, j, close = opener(j)
        items, entries, seps = [], [], set()
        j = ws(j)
        if q.startswith(close, j):
            return ("group", op, False, ()), j + len(close)
        while True:
            node, j = item(j)
            j = ws(j)
            if j < n and q[j] in "↦:":
                if node[0] != "atom":
                    raise _NotStructure("a map key is an atom")
                value, j = item(j + 1)
                entries.append(True)
                items.append((node, value))
                j = ws(j)
            else:
                entries.append(False)
                items.append(node)
            if q.startswith(close, j):
                j += len(close)
                break
            if j < n and q[j] in ",;":
                seps.add(q[j])
                j += 1
                continue
            raise _NotStructure(f"unexpected {q[j:j + 4]!r}")
        if len(seps) > 1:
            raise _NotStructure("two separator kinds at one level")
        if any(entries) and not all(entries):
            raise _NotStructure("entries and plain items mix")
        if op == "(" and not seps and not any(entries):
            raise _NotStructure("a parenthesis group without a separator is not data")
        return ("group", op, all(entries), tuple(items)), j

    return group(i)


def question_structures(question: str) -> list:
    """The question's structures in order (the `dN` references, STYLE §8.4.3)."""
    out, i, n = [], 0, len(question)
    while i < n:
        start = i
        if question.startswith("\\{", i) or question[i] in _STRUCT_CLOSE:
            before = question[:i].rstrip(" ")[-1:]
        else:
            i += 1
            continue
        if before not in _STRUCT_INTRO:
            i += 2 if question.startswith("\\{", i) else 1
            continue
        try:
            node, end = _struct_parse(question, start)
        except _NotStructure:
            i += 2 if question.startswith("\\{", i) else 1
            continue
        out.append(Structure(question[start:end], node))
        i = end
    return out


def _struct_is_collection(node: tuple) -> bool:
    """A set-like group: `[...]` or `{...}` that is not a map (unhashable once filled)."""
    return node[0] == "group" and node[1] in "[{" and not node[2]


def structure_literal(node: tuple, ordered: bool = False) -> str:
    """The Python literal a structure fills (STYLE §8.4.2 fill table).

    name -> `'a'`; integer -> `3`, `-3`; `p/q` -> `Fraction(p, q)`; decimal
    -> `Fraction('2.5')`. `[...]` -> a set literal, or a list when an element
    is itself a set or list (a set cannot hold one) or when `ordered` (the
    `dN:list` reference: every `[...]` keeps its order). `{...}` -> a set.
    `(...)` -> a tuple. A map, in any bracket, -> a dict. Empty: `set()`,
    `[]`, `()`, `{}`. Elements keep the question's order."""
    if node[0] == "atom":
        text = node[2].replace("−", "-")
        if node[1] == "name":
            return repr(text)
        if "/" in text:
            p, q_ = text.split("/")
            return f"Fraction({int(p)}, {int(q_)})"
        if "." in text:
            return f"Fraction({text!r})"
        return str(int(text))
    _, op, is_map, items = node
    if is_map:
        return "{" + ", ".join(f"{structure_literal(k, ordered)}: {structure_literal(v, ordered)}" for k, v in items) + "}"
    parts = [structure_literal(x, ordered) for x in items]
    if op == "(":
        return "(" + ", ".join(parts) + ("," if len(parts) == 1 else "") + ")"
    as_list = op == "[" and (ordered or any(_struct_is_collection(x) for x in items))
    if as_list:
        return "[" + ", ".join(parts) + "]"
    return "{" + ", ".join(parts) + "}" if parts else "set()"


def structure_fills(question: str) -> set:
    """Every text a `&k` slot may hold for this question: each structure's
    fill in both forms (`dN`, `dN:list`)."""
    return {structure_literal(s.node, o) for s in question_structures(question) for o in (False, True)}


_STRUCT_SLOT = re.compile(r"&(\d+)")


def structure_problems(body: str, question: str, template: str, slots: dict | None = None) -> list:
    """L97 (v2.6): the structures of a Python program.

    A structure slot `&k` holds a structure the question writes, filled by the
    fill table (`structure_literal`), and every structure the question writes
    reaches the program through a slot: a structure is data, and a program
    that drops one is not a transcription of this question (the L30 rule for
    numbers, one level up). `slots` are the matched `&k` texts of a record
    (L32); without them the body's slot texts are found by matching the
    template. A template without a structure slot has nothing to check."""
    if not _STRUCT_SLOT.search(template):
        return []
    structs = question_structures(question)
    if slots is None:
        m = match_template(template, body, [], question_numbers(question))
        if m is None:
            return ["the program does not match its template"]
        slots = m.slots
    held = {v for k, v in slots.items() if k.startswith("&")}
    out = []
    fills = {structure_literal(s.node, o): s for s in structs for o in (False, True)}
    for v in sorted(held):
        if v not in fills:
            out.append(f"structure slot holds {v[:60]!r}, which is no structure of the question")
    reached = {fills[v].text for v in held if v in fills}
    for s in structs:
        if s.text not in reached:
            out.append(f"question structure {s.text[:60]!r} does not reach the program")
    return out


# ---------------------------------------------------------------- formulas (v2.7)
#
# A propositional formula the question states: `φ=((!Q&Q)->(P|(!Q&P)))`. The
# grammar is the one band 34 writes (`core/boolean_expr.py`, read, not
# imported: the fill must not share a parser with the generator whose answers
# L85 checks it against): variables are single capital letters other than
# `T` and `F` (constants there, so a formula holding one is not read), `!` is not,
# and the binary connectives from loosest to tightest are `<->`, `->` (right
# associative), `|`, `^`, `&`. A formula is introduced by a Greek-letter name
# and `=`, and ends at the end of the question, a space, `,`, `.`, `;` or `)`.

_FORMULA_INTRO = re.compile(r"(?<![A-Za-zΑ-Ωα-ω])[Α-ΡΣ-Ωα-ορ-ω]=")  # a Greek letter other than π, then `=`
_FORMULA_END = frozenset(" ,.;)")


class _NotFormula(Exception):
    pass


@dataclass(frozen=True)
class Formula:
    """One question formula: its text as written and its parse tree. A node
    is ("var", "P"), ("not", node) or (op, left, right) with op one of
    "iff", "impl", "or", "xor", "and"."""

    text: str
    node: tuple


def _formula_parse(q: str, i: int) -> tuple:
    """Parse the formula that starts at `i`. Returns (node, end). Raises _NotFormula."""
    n = len(q)

    def binary(j, sub, token, op, right_assoc=False):
        node, j = sub(j)
        while q.startswith(token, j):
            rhs, j = (binary(j + len(token), sub, token, op, True) if right_assoc else sub(j + len(token)))
            node = (op, node, rhs)
            if right_assoc:
                break
        return node, j

    def iff(j):
        return binary(j, impl, "<->", "iff")

    def impl(j):
        return binary(j, disj, "->", "impl", right_assoc=True)

    def disj(j):
        return binary(j, xor, "|", "or")

    def xor(j):
        return binary(j, conj, "^", "xor")

    def conj(j):
        return binary(j, unary, "&", "and")

    def unary(j):
        if j < n and q[j] == "!":
            node, j = unary(j + 1)
            return ("not", node), j
        if j < n and q[j] == "(":
            node, j = iff(j + 1)
            if not (j < n and q[j] == ")"):
                raise _NotFormula("missing `)`")
            return node, j + 1
        if j < n and "A" <= q[j] <= "Z" and q[j] not in "TF":  # `PQ`, `P_1`, `Cov(`: the next character is no connective, so the parse stops there
            return ("var", q[j]), j + 1  # `T` and `F` are constants of `core.boolean_expr`, the generators' evaluator: no variable
        raise _NotFormula(f"no variable at {q[j:j + 6]!r}")

    node, end = iff(i)
    if end < n and q[end] not in _FORMULA_END:
        raise _NotFormula(f"formula runs into {q[end:end + 6]!r}")
    return node, end


def question_formulas(question: str) -> list:
    """The question's formulas in order (the `fN` references, STYLE §8.4.3)."""
    out = []
    for m in _FORMULA_INTRO.finditer(question):
        try:
            node, end = _formula_parse(question, m.end())
        except (_NotFormula, RecursionError):
            continue
        out.append(Formula(question[m.end():end], node))
    return out


def formula_ast(node: tuple) -> ast.expr:
    """The Python expression of a formula: `!a` is `not a`, `a&b` is `a and
    b`, `a|b` is `a or b`, `a^b` is `a != b`, `a->b` is `a <= b` (the
    conditional on truth values 0 and 1), `a<->b` is `a == b`. A variable is
    the Python name of the same letter. The conditional is not printed as
    `not a or b`: that is the question's own material rewrite, and printing
    both formulas of a material question as one text would make the program
    compare a formula with itself (34.3, 93 of 400 draws)."""
    kind = node[0]
    if kind == "var":
        return ast.Name(id=node[1], ctx=ast.Load())
    if kind == "not":
        return ast.UnaryOp(op=ast.Not(), operand=formula_ast(node[1]))
    a, b = formula_ast(node[1]), formula_ast(node[2])
    if kind == "and":
        return ast.BoolOp(op=ast.And(), values=[a, b])
    if kind == "or":
        return ast.BoolOp(op=ast.Or(), values=[a, b])
    ops = {"impl": ast.LtE, "xor": ast.NotEq, "iff": ast.Eq}
    if kind in ops:
        return ast.Compare(left=a, ops=[ops[kind]()], comparators=[b])
    raise ValueError(f"no formula node {kind!r}")


def _canon_expr(expr: ast.expr) -> str:
    from olympiad_data.tool_records.canon_printer import CanonPrinter

    return CanonPrinter().visit(ast.fix_missing_locations(ast.Expression(body=expr)))


def formula_python(node: tuple) -> str:
    """The canonical print of a formula's Python expression (STYLE §4.1)."""
    return _canon_expr(formula_ast(node))


def formula_problems(body: str, question: str, template: str, slots: dict | None = None) -> list:
    """L97 (v2.7): the formulas of a Python program, as `structure_problems`
    checks structures. A formula slot `~k` holds a formula the question
    states (compared as parsed expressions, so the parentheses a context adds
    do not matter), and every formula the question states reaches the
    program through a slot. A template without a formula slot has nothing to
    check."""
    if not _FORMULA_SLOT.search(template):
        return []
    forms = question_formulas(question)
    if slots is None:
        m = match_template(template, body, [], question_numbers(question))
        if m is None:
            return ["the program does not match its template"]
        slots = m.slots
    by_print = {}
    for f in forms:
        by_print.setdefault(formula_python(f.node), set()).add(f.text)
    out, reached = [], set()
    for k, v in sorted(slots.items()):
        if not k.startswith("~"):
            continue
        try:
            printed = _canon_expr(ast.parse(v.strip(), mode="eval").body)
        except SyntaxError:
            out.append(f"formula slot {k} holds {v[:60]!r}, which is not an expression")
            continue
        if printed not in by_print:
            out.append(f"formula slot {k} holds {v[:60]!r}, which is no formula of the question")
        else:
            reached |= by_print[printed]
    for f in forms:
        if f.text not in reached:
            out.append(f"question formula {f.text[:60]!r} does not reach the program")
    return out


_FORMULA_SLOT = re.compile(r"~(\d+)")


# A digit after one `.` is a projection (`x.1`); after `..` it is an interval bound (`∫ x in (0 : ℝ)..4`, W-READ).
_LEAN_NUM = re.compile(r"(?<![\w₀-₉'])(?<!(?<!\.)\.)\d+(?:\.\d+)?(?![\w₀-₉])")

# Type-level numerals (v2.1, bug 8, G2): the dimension of the geometry carrier
# `EuclideanSpace ℝ (Fin n)` is part of the type, not a statement of a question
# given, so it never grounds a question number (L31). Measured on the v2 files:
# in 9.x the `2` of `Fin 2` was all that grounded the label `∠2` (16 records).
# A matrix type is not listed: `Matrix (Fin 2) (Fin 3) ℚ` is the statement of a
# question's "3 columns" (32.9, 8 records), and `Fin n` elsewhere
# (`Finset (Fin 7)`, `f : Fin 7 → ℕ`) may be the only place a question's 7 appears.
_TYPE_NUMERALS = re.compile(r"EuclideanSpace ℝ \(Fin \d+\)")


def lean_numbers(text: str) -> list:
    """Numeric literals of Lean text, identifiers and projections excluded
    (`h1`, `x.1`, `Fin 2` counts 2)."""
    return [_norm(m.group(0)) for m in _LEAN_NUM.finditer(text)]


def statement_numbers(text: str) -> list:
    """The numbers of a Lean signature that can ground a question number (L31):
    `lean_numbers` without the type-level numerals of `_TYPE_NUMERALS`."""
    return lean_numbers(_TYPE_NUMERALS.sub(" ", text))


def python_numbers(body: str) -> list:
    """Numeric literals of a program: int constants, and decimal strings
    passed to a constructor (`Fraction('2.50')`)."""
    out = []
    for node in ast.walk(ast.parse(body)):
        if isinstance(node, ast.Constant):
            v = node.value
            if isinstance(v, bool):
                continue
            if isinstance(v, int):
                out.append(str(abs(v)))
            elif isinstance(v, str) and re.fullmatch(r"-?\d+(?:\.\d+)?(?:/\d+)?", v):
                out += [_norm(p) for p in re.findall(r"\d+(?:\.\d+)?", v)]
    return out


# ---------------------------------------------------------------- question templates

_TKEY_NUM = re.compile(r"[−-]?\d[\d,]*(?:\.\d+)?")
_TKEY_LETTER = re.compile(r"(?<![A-Za-z])[A-Za-z](?![A-Za-z])")


def template_key(question_template: str) -> str:
    """The question template of a draw with its instance data masked: numbers
    become `#`, single letters (point and variable names) become `@`. Two
    lanes that produce one key share a question template, so the question
    cannot tell them apart (STYLE §6.1 template group; v2.1 L53). Read from the
    generator's unspun `question_template`, so spinning never splits a group."""
    return _TKEY_LETTER.sub("@", _TKEY_NUM.sub("#", question_template or ""))


def template_groups(draws: list) -> list:
    """Lanes joined by a shared template key (union-find over `draws`, each a
    dict with `lane` and `template`). Returns a list of lane sets."""
    parent: dict = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    first: dict = {}
    for d in draws:
        find(d["lane"])
        k = d.get("template")
        if k is None:
            continue
        if k in first:
            parent[find(d["lane"])] = find(first[k])
        else:
            first[k] = d["lane"]
    groups: dict = {}
    for lane in parent:
        groups.setdefault(find(lane), set()).add(lane)
    return sorted(groups.values(), key=lambda g: sorted(g))


# ---------------------------------------------------------------- templates

_SLOT = re.compile(r"##(?P<run>\d+)|#q(?P<qn>\d+)|#\((?P<arg>\d+)\)|#(?P<num>\d+)|\$(?P<free>\d+)|\?\((?P<harg>\d+)\)|\?(?P<hole>\d+)|@(?P<op>\d+)|%(?P<let>\d+)|&(?P<struct>\d+)|~(?P<formula>\d+)|(?P<pm>±)")
_OP_RX = r"//|\*\*|[-+*/%<>=≤≥≠∣]"
_LETTER_RX = r"[A-Za-zΑ-ΡΣ-Ωα-ω]"  # one question letter (`question_letters`; π is excluded there, and a `%k` slot is filled only from it)
_NUM_RX = r"-?\d+(?:\.\d+)?"
_ARG_RX = r"\(-\d+(?:\.\d+)?\)|\d+(?:\.\d+)?"
_RUN_RX = r"-?\d[-\d ,;./]*?"
_STRUCT_RX = r"set\(\)|[\[{(][^\n]*?[\]})]"  # a filled structure literal (`structure_literal`), one line
_FORMULA_RX = r"[A-Za-z() !=<]+?"  # a filled formula (`formula_python`): names, `not`/`and`/`or`, `<=`, `!=`, `==`, parentheses


class TemplateError(Exception):
    pass


class _NoMatch(TemplateError):
    """The template cannot match this record's instance (a `#qN` beyond the
    question's number count). Not a template error: the next alternative is
    tried (v2.1, bug 3, G1)."""


def needs_parens(text: str) -> bool:
    """STYLE §5.2: a term in argument position is parenthesized unless it is
    atomic. Atomic: a nonnegative numeral, a name, `∅`/`⊤`/`⊥`, or one bracketed
    group (`{3, 7}`, `![1, 2]`, `!![1, 2; 3, 4]`, `(a, b)`, `⟨a, b⟩`)."""
    t = text.strip()
    if re.fullmatch(r"\d+(?:\.\d+)?|[A-Za-z_][\w.']*|∅|⊤|⊥", t):
        return False
    opener = {"{": "}", "[": "]", "(": ")", "⟨": "⟩"}
    head = t[2:] if t.startswith("!!") else (t[1:] if t.startswith("!") else t)
    if head and head[0] in opener and head[-1] == opener[head[0]]:
        depth = 0
        for i, ch in enumerate(head):
            depth += 1 if ch in "{[(⟨" else (-1 if ch in "}])⟩" else 0)
            if depth == 0 and i != len(head) - 1:
                return True  # `(a) + (b)`: two groups, not one
        return False
    return True


def paren(text: str) -> str:
    return f"({text})" if needs_parens(text) else text


class HoleSpan(tuple):
    """(k, start, end, arg): the span of `?k` in the matched text; for `?(k)`
    (`arg`) the span includes the parentheses the value needed, and a value put
    in its place is parenthesized by the same rule."""

    def __new__(cls, k, start, end, arg=False):
        return super().__new__(cls, (k, start, end, arg))

    def put(self, value: str) -> str:
        return paren(value) if self[3] else value


@dataclass
class Match:
    slots: dict  # "#k"/"##k"/"@k" -> text (a `#(k)` slot stores the literal without its parentheses)
    holes: list  # [HoleSpan] of the matched text
    qpos: dict  # N -> text matched by #qN


def compile_template(template: str, holes: list, qnums: list | None):
    """Regex for a template. `holes` are the record's hole texts (index 1..n).

    Every slot occurrence gets its own group (`N1_0`, `A1_0`, ...); the same
    slot twice must hold the same text, which `match_template` checks after the
    match (a `#(k)` and a `#k` of the same k compare without the parentheses)."""
    parts, pos, count = [], 0, {}

    def group(prefix: str, k: str, rx: str) -> str:
        i = count.get((prefix, k), 0)
        count[(prefix, k)] = i + 1
        return f"(?P<{prefix}{k}_{i}>{rx})"

    for m in _SLOT.finditer(template):
        parts.append(re.escape(template[pos:m.start()]))
        pos = m.end()
        g = m.groupdict()
        if g["op"]:
            parts.append(group("O", g["op"], _OP_RX))
        elif g["let"]:
            parts.append(group("L", g["let"], _LETTER_RX))
        elif g["struct"]:
            parts.append(group("D", g["struct"], _STRUCT_RX))
        elif g["formula"]:
            parts.append(group("F", g["formula"], _FORMULA_RX))
        elif g["pm"] or g["free"]:
            raise TemplateError(f"`{m.group(0)}` belonged to `hints:` templates, retired in v2.2 (STYLE §5.5)")
        elif g["hole"] or g["harg"]:
            k = int(g["hole"] or g["harg"])
            if k < 1 or k > len(holes):
                raise TemplateError(f"?{k} but the record has {len(holes)} hole(s)")
            h = holes[k - 1]
            if g["harg"]:  # `?(k)`: the span includes the parentheses the value needs
                parts.append(group("J", str(k), re.escape(paren(h))))
            else:
                parts.append(group("H", str(k), re.escape(h)))
        elif g["qn"]:
            n = int(g["qn"])
            if qnums is None or n < 1:
                raise TemplateError(f"#q{n} needs the question's numbers")
            if n > len(qnums):
                raise _NoMatch(f"#q{n} but the question has {len(qnums)} numbers")
            alts = sorted({qnums[n - 1].merged, qnums[n - 1].text.replace(",", "")}, key=len, reverse=True)
            parts.append(group("Q", str(n), "-?(?:" + "|".join(re.escape(a) for a in alts) + ")"))
        elif g["run"]:
            parts.append(group("R", g["run"], _RUN_RX))
        elif g["arg"]:
            parts.append(group("A", g["arg"], _ARG_RX))
        else:
            parts.append(group("N", g["num"], _NUM_RX))
    parts.append(re.escape(template[pos:]))
    return re.compile("".join(parts), re.S)


_SLOT_PREFIX = {"R": "##", "N": "#", "A": "#", "O": "@", "Q": "#q", "L": "%", "D": "&", "F": "~"}


def match_template(template: str, text: str, holes: list, qnums: list | None) -> Match | None:
    try:
        rx = compile_template(template, holes, qnums)
    except _NoMatch:
        return None
    m = rx.fullmatch(text)
    if not m:
        return None
    slots, hs = {}, []
    for name, val in m.groupdict().items():
        if val is None:
            continue
        kind, k = name[0], name[1:].split("_")[0]
        if kind in "HJ":
            hs.append(HoleSpan(int(k), m.start(name), m.end(name), kind == "J"))
            continue
        if kind == "A":
            val = val[1:-1] if val.startswith("(") else val
        key = _SLOT_PREFIX[kind] + k
        if key in slots and slots[key] != val:
            return None  # the same slot holds two different texts
        slots[key] = val
    hs.sort(key=lambda x: x[1])
    return Match(slots, hs, {})


def _fill(m, slots: dict, holes: list, *, strict: bool) -> str:
    g = m.groupdict()
    if g["pm"] or g["free"]:
        if strict:
            raise TemplateError(f"`{m.group(0)}` belonged to `hints:`, retired in v2.2")
        return m.group(0)
    if g["hole"] or g["harg"]:
        k = int(g["hole"] or g["harg"])
        if k > len(holes):
            if strict:
                raise TemplateError(f"?{k} but the record has {len(holes)} hole(s)")
            return m.group(0)
        return paren(holes[k - 1]) if g["harg"] else holes[k - 1]
    if g["qn"]:
        key = f"#q{g['qn']}"
        if key in slots:  # the text the record's signature holds at that position
            return slots[key]
        if strict:
            raise TemplateError(f"{key} is not in the record's matched slots")
        return m.group(0)
    if g["run"]:
        key = f"##{g['run']}"
    elif g["arg"] or g["num"]:
        key = f"#{g['arg'] or g['num']}"
    elif g["let"]:
        key = f"%{g['let']}"
    elif g["struct"]:
        key = f"&{g['struct']}"
    elif g["formula"]:
        key = f"~{g['formula']}"
    else:
        key = f"@{g['op']}"
    if key not in slots:
        if strict:
            raise TemplateError(f"slot {key} is not bound by the record's template")
        return m.group(0)
    return paren(slots[key]) if g["arg"] else slots[key]


def fill_template(template: str, slots: dict, holes: list) -> str:
    """Render a template from slot texts (the other outcomes of a lane's table,
    witnesses). Every slot must be bound."""
    return _SLOT.sub(lambda m: _fill(m, slots, holes, strict=True), template)


def python_templates(body: str) -> list:
    return [t.strip("\n") for t in re.split(r"^====$", body, flags=re.M) if t.strip()]


def template_constants(template: str) -> list:
    return lean_numbers(_SLOT.sub(" ", template))


# ---------------------------------------------------------------- predicates

def _predicate_gcd(*values) -> Fraction:
    """`gcd(a, b, ...)` of a predicate: the greatest common divisor of whole
    numbers (W-CAP, 2026-10-06). `n` holds Fractions, and the integers are
    closed under `+ - * %`, so without it no predicate can tell a reduced
    fraction's size (3.11.4 `558/706 * 379/233` prints `105741/82249`). A
    value that is not a whole number raises (L66 fails a predicate that
    raises)."""
    whole = []
    for value in values:
        value = Fraction(value)
        if value.denominator != 1:
            raise PredicateError(f"gcd of {value}, which is not a whole number")
        whole.append(value.numerator)
    return Fraction(math.gcd(*whole))


_ALLOWED_CALLS = {"search": lambda p, s: re.search(p, s) is not None, "len": len, "any": any, "all": all,
                  "abs": abs, "min": min, "max": max, "gcd": _predicate_gcd}
_ALLOWED_NODES = (ast.Expression, ast.BoolOp, ast.And, ast.Or, ast.UnaryOp, ast.Not, ast.USub, ast.Compare,
                  ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.In, ast.NotIn, ast.Call, ast.Name,
                  ast.Load, ast.Constant, ast.Subscript, ast.GeneratorExp, ast.comprehension, ast.Store,
                  ast.BinOp, ast.Add, ast.Sub, ast.Mult, ast.Mod, ast.Tuple, ast.List, ast.Slice)


class PredicateError(Exception):
    pass


def compile_predicate(src: str):
    """A lane predicate (`degenerate:`, `exclude:`, `bind:`): a Python
    expression over `q` (the DSL question, no phrase) and `n` (the question's
    numbers as Fractions, merged reading). Calls: search(pattern, text), len,
    any, all, abs, min, max, gcd (of whole numbers). Nothing else is evaluated.

    No predicate reads the answer (v2.2, REVIEW-2 B-1). A bind predicate that
    reads `a` makes the body a function of the answer; a degenerate or exclude
    predicate that reads `a` drops exactly the draws whose answer disagrees
    with the record, so admission becomes answer-conditioned selection (32.11
    `degenerate: search('^yes', a) and …` kept only the instances the claim
    fit). A name `a` is rejected at compile time.

    An invalid string escape (`'\\d'` for `'\\\\d'`) is rejected too (S22,
    2026-09-27): Python 3.11 warns and keeps the backslash, 3.12 raises a
    SyntaxWarning, and a later Python refuses to compile it, so the same lane
    would change from admitted to broken with the interpreter."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            warnings.simplefilter("error", SyntaxWarning)
            tree = ast.parse(src, mode="eval")
    except (SyntaxError, DeprecationWarning, SyntaxWarning) as exc:
        raise PredicateError(f"does not parse: {exc} (write a regex backslash as \\\\ in a predicate string)") from None
    names = {"q", "n"}
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED_NODES):
            raise PredicateError(f"construct {type(node).__name__} is not allowed")
        if isinstance(node, ast.Call) and not (isinstance(node.func, ast.Name) and node.func.id in _ALLOWED_CALLS):
            raise PredicateError(f"call {ast.unparse(node.func)} is not allowed")
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id not in {*names, *_ALLOWED_CALLS}:
            bound = {g.target.id for g in ast.walk(tree) if isinstance(g, ast.comprehension) and isinstance(g.target, ast.Name)}
            if node.id not in bound:
                raise PredicateError(f"name {node.id!r} is not {', '.join(sorted(names))} or a comprehension variable")
    code = compile(tree, "<predicate>", "eval")

    def run(question: str, answer: str | None = None) -> bool:  # noqa: ARG001  the answer is never read (B-1)
        nums = [Fraction(x.merged) for x in question_numbers(question)]
        # q, a, n are globals of the evaluation, not locals: a generator
        # expression has its own scope and sees globals only (v2.1, bug 4, G6:
        # `any(x == n[0] * n[1] for x in n)` raised NameError under v2).
        env = {"__builtins__": {}, **_ALLOWED_CALLS, "q": question, "n": nums}
        return bool(eval(code, env))

    return run


# ---------------------------------------------------------------- lane blocks

LANE_KEYS_ONE = {"stage", "lane", "tool", "kind", "hole-type", "wording", "neq", "expect-fail", "form-reject",
                 "why-raw", "declare", "kernel-budget"}
LANE_KEYS_MANY = {"signature", "verdict", "degenerate", "exclude", "refute", "witness", "type", "bind", "proof", "read", "op"}
# Keys whose value is tactic text: leading spaces after `key: ` (and after
# `label => `) are kept, so a repeated key builds an indented tactic block.
LANE_KEYS_TACTIC = {"refute", "witness", "proof"}
# Keys a v2.2 block may no longer carry, with the reason the parser reports.
LANE_KEYS_RETIRED = {"hints": "retired in v2.2: the `proof:` lines fix every hint list byte for byte (L83)"}
# `kernel-budget: <B> ms (measured worst <W> ms, <how it was measured>)`: a Lean lane's own kernel-time budget
# (STYLE §5.5, lint L52), above the global one. W < B: the margin is part of the declaration. Lint allows it only on
# the lanes the maintainer ruled (lint_records.KERNEL_BUDGET_LANES).
KERNEL_BUDGET = re.compile(r"(\d+) ms \(measured worst (\d+) ms, [^()]+\)")
VALUE_OUTCOME = "(value)"  # the refute key of a lane's value outcome (v2.1, §5.3)
CLAIM_OUTCOME = "(claim)"  # the proof key of a claim lane's one outcome (v2.2)
KINDS = {"value", "claim", "verdict"}


@dataclass
class Lane:
    """One lane block. v2.1: a block may cover several lanes of one substage
    (`lane: a b`), which it must when the lanes share a question template
    (L53), and a Lean block may hold value and verdict outcomes together
    (`kind: value verdict`)."""

    path: object
    line: int
    header: dict
    many: dict = field(default_factory=dict)
    body: str = ""
    errors: list = field(default_factory=list)
    bind_lines: list = field(default_factory=list)  # [BindLine], in order (v2.2)
    bind_errors: list = field(default_factory=list)  # parse errors of `bind:` lines (lint L82)
    op_lines: list = field(default_factory=list)  # [OpLine], in order (Spec 03, STYLE §8.5)
    op_errors: list = field(default_factory=list)  # parse errors of `op:`/`declare:`/`why-raw:` (lint L99)

    @property
    def is_op_lane(self) -> bool:
        """A lane whose program the op compiler writes (`op:` lines, STYLE §8.5)."""
        return bool(self.list("op"))

    def kernel_budget(self) -> tuple | None:
        """(budget ms, measured worst ms) of a `kernel-budget:` line, None without one. A malformed line is a parse
        error (`_kernel_budget_errors`), so a block that carries one never reaches a consumer."""
        text = self.header.get("kernel-budget")
        m = KERNEL_BUDGET.fullmatch(text) if text is not None else None
        return (int(m.group(1)), int(m.group(2))) if m else None

    def declarations(self) -> dict:
        """The `declare:` line as transcriber keyword arguments (STYLE §8.5)."""
        return parse_declare(self.header.get("declare", "")) if self.header.get("declare") else {}

    @property
    def key(self):
        return (self.header.get("stage"), self.header.get("lane"))

    @property
    def keys(self) -> list:
        return [(self.header.get("stage"), name) for name in (self.header.get("lane") or "").split()]

    @property
    def lanes(self) -> list:
        return (self.header.get("lane") or "").split()

    def kinds(self) -> set:
        """The record kinds the block holds. A Python block is `value`."""
        if self.header.get("tool") == "python":
            return {"value"}
        return set((self.header.get("kind") or "").split())

    def get(self, k, default=None):
        return self.header.get(k, default)

    def list(self, k):
        return self.many.get(k, [])

    def verdicts(self) -> dict:
        """label -> [signature templates]. Several `verdict:` lines of one label
        are its surfaces, in order (v2.1, item e): the i-th template of every
        outcome belongs to question surface i."""
        out: dict = {}
        for line in self.list("verdict"):
            if " => " not in line:
                self.errors.append(f"verdict line needs `<label> => <signature template>`: {line!r}")
                continue
            label, tmpl = line.split(" => ", 1)
            out.setdefault(label.strip(), []).append(tmpl.strip())
        return out

    def refutes(self) -> dict:
        """outcome label (or `(value)`) -> tactic lines, in order."""
        out: dict = {}
        for line in self.list("refute"):
            if " => " not in line:
                self.errors.append(f"refute line needs `<label> => <tactic>`: {line!r}")
                continue
            label, tac = line.split(" => ", 1)
            out.setdefault(label.strip(), []).append(tac.rstrip())
        return out

    def witness(self) -> list:
        return [w.rstrip() for w in self.list("witness")]

    def wording(self) -> set:
        return {_norm(x) for x in self.header.get("wording", "").split()}

    def form_rejects(self) -> tuple:
        """v2.5 (L96): `form-reject: D-38 factor_gcf=8,39 same_den_add=266` names
        the draws (coverage seeds) whose DSL answer the program prints in
        another form, with the repair-queue entry that files the generator
        defect. Returns (entry id or None, {lane: {seed}}); a malformed line
        adds to `errors`."""
        text = self.header.get("form-reject", "").strip()
        if not text:
            return None, {}
        head, *rest = text.split()
        out: dict = {}
        if not re.fullmatch(r"D-\d+", head) or not rest:
            self.errors.append(f"form-reject needs `D-<n> <lane>=<seed>,<seed> ...`: {text!r}")
            return None, {}
        for tok in rest:
            m = re.fullmatch(r"([A-Za-z0-9_]+)=(\d+(?:,\d+)*)", tok)
            if not m or m.group(1) not in self.lanes:
                self.errors.append(f"form-reject item {tok!r} is not `<lane of this block>=<seed>,<seed>`")
                continue
            out.setdefault(m.group(1), set()).update(int(x) for x in m.group(2).split(","))
        return head, out

    # ---- v2.2: answer typing (P-C), record proofs (P-B)

    def value_type(self) -> str | None:
        """The comparator type of the value outcome (`type: <T>`, STYLE §7)."""
        plain = [t for t in self.list("type") if " => " not in t]
        return plain[0].strip() if plain else None

    def label_outcomes(self) -> dict:
        """label -> type of every declared label outcome. A Lean template
        lane: the verdict table's labels (type `label`, never declared). A
        Python lane and a Lean op lane (S3-LQ, T-606: an op lane has no
        `verdict:` table): the labels declared `type: <label> => label` (v2.2)."""
        if self.header.get("tool") == "lean" and not self.is_op_lane:
            return {k: "label" for k in self.verdicts() if not re.search(r"\$\d+", k)}
        out = {}
        for t in self.list("type"):
            if " => " in t:
                label, typ = t.split(" => ", 1)
                if self.is_op_lane and self.header.get("tool") == "lean" and is_pattern(label):
                    continue  # a Lean op lane's pattern outcome (`pattern_outcomes`), not a label
                out[label.strip()] = typ.strip()
        return out

    def reads(self) -> list:
        """The value outcome's `read:` lines, in order (v2.2: may repeat)."""
        return [r.strip() for r in self.list("read") if r.strip()]

    def read_pattern(self) -> str | None:
        """The first `read:` line (a block with one read)."""
        rs = self.reads()
        return rs[0] if rs else None

    def hole_types(self) -> list:
        return [t.strip() for t in (self.header.get("hole-type") or "").split(" ; ") if t.strip()]

    def proofs(self) -> dict:
        """outcome -> {surface index or None: [tactic lines]} from the
        `proof:` lines (v2.2, P-B). `<outcome>#i` names question surface i
        (1-based in the file, 0-based here); an unsuffixed outcome serves every
        surface. Each line is the record's tactic line without its base
        indent of 2 spaces."""
        out: dict = {}
        for line in self.list("proof"):
            if " => " not in line:
                self.errors.append(f"proof line needs `<outcome>[#i] => <tactic>`: {line!r}")
                continue
            head, tac = line.split(" => ", 1)
            head = head.strip()
            m = re.fullmatch(r"(.*?)#(\d+)", head)
            surface = None
            if m and m.group(1).strip():
                head, surface = m.group(1).strip(), int(m.group(2)) - 1
            out.setdefault(head, {}).setdefault(surface, []).append(tac.rstrip())
        return out


def parse_lane(path, line: int, text: str) -> Lane:
    lines = text.split("\n")
    header, many, body, errors = {}, {}, "", []
    for idx, raw in enumerate(lines):
        if raw == "---":
            body = "\n".join(lines[idx + 1:])
            break
        if ":" not in raw:
            errors.append(f"header line without ':' -> {raw!r}")
            continue
        k, v = raw.split(":", 1)
        k = k.strip()
        v = v[1:].rstrip() if k in LANE_KEYS_TACTIC and v.startswith(" ") else v.strip()
        if k in LANE_KEYS_MANY:
            many.setdefault(k, []).append(v)
        elif k in LANE_KEYS_ONE:
            if k in header:
                errors.append(f"duplicate key {k!r}")
            header[k] = v
        elif k in LANE_KEYS_RETIRED:
            errors.append(f"`{k}:` is {LANE_KEYS_RETIRED[k]}")
        else:
            errors.append(f"unknown lane key {k!r}")
    lane = Lane(path, line, header, many, body, errors)
    for raw in lane.list("bind"):
        try:
            lane.bind_lines.append(parse_bind(raw))
        except TemplateError as exc:
            msg = f"bind line {raw!r}: {exc}"
            lane.bind_errors.append(msg)  # the linter reports these as L82
            errors.append(msg)  # and every consumer that refuses a block with errors refuses this one
    for msg in _op_lane_errors(lane):
        lane.op_errors.append(msg)  # the linter reports these as L99
        errors.append(msg)
    errors += _kernel_budget_errors(lane)
    return lane


def _kernel_budget_errors(lane: Lane) -> list:
    """The form of a `kernel-budget:` line: a Lean lane, `<B> ms (measured worst <W> ms, <how>)`, W < B."""
    text = lane.header.get("kernel-budget")
    if text is None:
        return []
    if lane.header.get("tool") != "lean":
        return ["`kernel-budget:` raises the kernel time of a Lean lane; this lane is not one"]
    got = lane.kernel_budget()
    if got is None:
        return [f"kernel-budget needs `<B> ms (measured worst <W> ms, <how it was measured>)`: {text!r}"]
    budget, worst = got
    if worst >= budget:
        return [f"kernel-budget {budget} ms leaves no margin over the measured worst {worst} ms"]
    return []


def _op_lane_errors(lane: Lane) -> list:
    """Parse the Spec 03 keys (STYLE §8.5): every `op:` line into
    `lane.op_lines`, the `declare:` line; and the rules of the block's form:
    an op lane is a Python lane with no program template and no `bind:`
    line, and `why-raw:` belongs to a raw-template lane."""
    out = []
    for raw in lane.list("op"):
        try:
            lane.op_lines.append(parse_op_line(raw))
        except OpLineError as exc:
            out.append(f"op line {raw!r}: {exc}")
    if lane.header.get("declare") is not None:
        try:
            parse_declare(lane.header["declare"])
        except OpLineError as exc:
            out.append(f"declare line {lane.header['declare']!r}: {exc}")
    if lane.is_op_lane:
        if lane.header.get("tool") not in ("python", "lean"):
            out.append("`op:` lines compile Python programs (`ops.compile`) or Lean statements (`ops.lean.LEAN_OPS`)")
        if lane.body.strip():
            out.append("an op lane has no program template after `---`: the op table writes the program")
        if lane.list("bind"):
            out.append("an op lane has no `bind:` line: the `op:` line references the question itself (m1, n1, v1, d1, f1)")
        if lane.header.get("why-raw") is not None:
            out.append("`why-raw:` names the missing op of a raw-template lane; this lane is an op lane")
        if lane.header.get("tool") == "lean":
            for t in lane.list("type"):
                label, sep, typ = t.partition(" => ")
                want = "pattern" if is_pattern(label) else "label"
                if sep and typ.strip() != want:
                    out.append(f"a Lean op lane declares an outcome as `type: <label> => label` or "
                               f"`type: <pattern with $k> => pattern`, not {t!r}")
        defaults = [i for i, o in enumerate(lane.op_lines) if o.predicate is None]
        if len(defaults) > 1 or (defaults and defaults[0] != len(lane.op_lines) - 1):
            out.append("at most one `op:` line has no predicate, and it is the last (first match wins, as `bind:` lines)")
    else:
        if lane.header.get("declare") is not None:
            out.append("`declare:` states transcriber readings for `op:` lines; this lane has none")
        why = lane.header.get("why-raw")
        if why is not None and not why.strip():
            out.append("`why-raw:` names the missing op (or the reason no op fits); it is empty")
        if why is not None and lane.header.get("tool") not in ("python", "lean"):
            out.append("`why-raw:` marks a raw template lane of a tool that has op lanes (python, lean)")
    return out


def surfaces(lane: Lane) -> int:
    """The number of question surfaces of a block: the most templates any
    outcome lists. v2.2: several `signature:` lines of a value or claim block
    are its surfaces too (v2.1 tried them as alternatives); a `bind:` line
    names the surface its questions take, so the question fixes the template."""
    counts = [len(v) for v in lane.verdicts().values()]
    if lane.list("signature"):
        counts.append(len(lane.list("signature")))
    return max(counts) if counts else 1


def surface_template(templates: list, index: int) -> str:
    """The template of an outcome for question surface `index`: its own i-th
    template, or its only one."""
    return templates[0] if len(templates) == 1 else templates[index]


# ---------------------------------------------------------------- Lean signature pieces

def split_signature(sig: str) -> tuple[str, str]:
    """(binders, statement) of `theorem t <binders> : <statement> := by`."""
    s = sig[len("theorem t"):]
    if s.endswith(" := by"):
        s = s[: -len(" := by")]
    depth = 0
    for i, ch in enumerate(s):
        if ch in "([{⟨":
            depth += 1
        elif ch in ")]}⟩":
            depth -= 1
        elif depth == 0 and s.startswith(" : ", i):
            return s[:i].strip(), s[i + 3:]
    return "", s


def uniqueness_theorem(sig: str, match: Match, holes: list, types: list, proof: str, slots: dict) -> str:
    """The theorem `u` of STYLE.md §5.4: for every value of the holes, the
    record's statement pins them to the record's values.

        theorem u : ∀ (v1 : T1) ..., (∀ <binders>, <statement[v]>) → v1 = h1 ∧ ... := by
          <the lane's proof, with ?k and #k filled>
    """
    names = [f"v{k}" for k in range(1, len(holes) + 1)]
    if any(re.search(rf"(?<![\w.]){n}(?![\w])", sig) for n in names):
        raise TemplateError(f"the signature already uses a name in {names}")
    out = with_holes(sig, match, names)
    binders, stmt = split_signature(out)
    prop = f"(∀ {binders}, {stmt})" if binders else f"({stmt})"
    quant = " ".join(f"({n} : {t})" for n, t in zip(names, types))
    concl = " ∧ ".join(f"{n} = {h}" for n, h in zip(names, holes))
    lines = [f"theorem u : ∀ {quant}, {prop} → {concl} := by"]
    for pl in proof.split("\n"):
        lines.append(fill_proof(pl, slots, holes))
    return "\n".join(lines)


def hole_type_theorem(name: str, stmt: str, names: list, types: list) -> str:
    """`theorem <name> : type_of% (fun v1 … => <stmt>) = (T1 → … → Prop) := rfl`.

    `u` and `rv` quantify the holes at the lane's `hole-type`. A hole that the
    statement elaborates at another type (`(?1 : ℝ)` under `hole-type: ℕ`)
    is then pinned only among the declared type's values, and the record's
    statement can hold at other values (REVIEW-2 B-2, mutation M14: 43/2
    kernel-checks). `type_of%` elaborates the statement with the holes
    unannotated, so each hole takes the type the statement gives it; `rfl`
    closes only when that is the declared type."""
    lam = " ".join(names)
    arrow = " → ".join([*(f"({t})" if " " in t else t for t in types), "Prop"])
    return f"theorem {name} : type_of% (fun {lam} => {stmt}) = ({arrow}) := rfl"


def with_holes(sig: str, match: Match, values: list) -> str:
    """The signature with every hole position set to `values` (a `?(k)`
    position parenthesizes its value when it needs it)."""
    out = sig
    for span in sorted(match.holes, key=lambda x: -x[1]):
        k, a, b = span[0], span[1], span[2]
        out = out[:a] + span.put(values[k - 1]) + out[b:]
    return out


def statement_at(sig: str, match: Match, values: list) -> str:
    """`∀ <binders>, <statement>` with every hole position set to `values`."""
    binders, stmt = split_signature(with_holes(sig, match, values))
    return f"∀ {binders}, {stmt}" if binders else stmt


def body_with_holes(body: str, sig_line_index: int, sig: str, match: Match, values: list) -> str:
    """The record body with every hole position of the signature set to
    `values` and nothing else changed (the derived control of REVIEW-1 B-3b)."""
    lines = body.split("\n")
    lines[sig_line_index] = with_holes(sig, match, values)
    return "\n".join(lines)


# ================================================================ v2.2: the lane block emits its records
#
# STYLE.md v2.2 (§8.4.3-§8.4.5) makes the lane block the whole contract of a
# record: `bind:` says which question position fills each template slot
# (P-A), `proof:` holds the record's own tactic lines (P-B), `type:`/`read:`
# type the answer and the holes are derived from the guess (P-C), and the
# `open` line is derived from the notation table (P-D). The functions below
# turn (lane block, DSL question, guess) into the record body. The linter
# checks that every exemplar equals this fill byte for byte (L83), and the
# emitter (`tool_records.emit`) calls the same functions, so the two cannot
# disagree about a body.

class FillError(TemplateError):
    """A draw the lane block cannot turn into a body. `code` is the admission
    reject code; the linter reports it as a failure of its rule. It is a
    TemplateError, so every caller that builds a lint theorem (`u`, `rK`,
    `rv`, `w`) and catches TemplateError reports it on that theorem."""

    def __init__(self, code: str, detail: str) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


# ---------------------------------------------------------------- question references (bind refs)

_MINUS_GLYPHS = ("-", "−")
# STYLE.md §4.3 glyph table, extended to the relations `@k` may stand for.
# Same table and order as `tool_records.binding` (the drafting tool).
_OP_TOKENS = [
    (r"\\times", "*"), (r"\\cdot", "*"), (r"\\div", "/"), (r"\\\+", "+"), (r"\\-", "-"),
    (r"\\leq?(?![a-zA-Z])", "≤"), (r"\\geq?(?![a-zA-Z])", "≥"), (r"\\neq?(?![a-zA-Z])", "≠"), (r"\\mid(?![a-zA-Z])", "∣"),
    (r"×", "*"), (r"·", "*"), (r"÷", "/"), (r"−", "-"), (r"\+", "+"), (r"-", "-"), (r"\*", "*"), (r"/", "/"),
    (r"\^", "**"), (r"=", "="), (r"<", "<"), (r">", ">"), (r"≤", "≤"), (r"≥", "≥"), (r"≠", "≠"), (r"∣", "∣"), (r"%", "%"),
]
_OP_TOKEN_RX = re.compile("|".join(f"(?:{p})" for p, _ in _OP_TOKENS))
_OP_TOKEN_MAP = [(re.compile(p), v) for p, v in _OP_TOKENS]


def _is_prose_hyphen(text: str, i: int) -> bool:
    """True when the `-` at `i` is a hyphen that joins a prose word to the
    number after it (`a length-9 board` in 15.4, `3-mod-4 prime` in 23.10,
    `log-boundary-1000` in 6.10.1): ASCII `-`, outside every `$...$` span, a
    run of two or more letters directly before it (not a LaTeX command) and
    a digit directly after it. The number is positive and the hyphen is no
    operator (Spec 03 T-225; `op-table.md` §5 Q-l). U+2212 is a minus sign
    wherever it stands."""
    if text[i] != "-" or not text[i + 1: i + 2].isdigit() or text.count("$", 0, i) % 2 == 1:
        return False
    k = i
    while k > 0 and text[k - 1].isalpha():
        k -= 1
    return i - k >= 2 and not (k > 0 and text[k - 1] == "\\")


def _is_unary_minus(text: str, i: int) -> bool:
    """True when the minus at `i` is a sign: the previous non-space character
    is not an operand (a digit, a closing bracket, or a variable). A LaTeX
    command (`\\equiv -3`) and a prose word (`class -7`) are not operands.
    A prose hyphen (`length-9`, `_is_prose_hyphen`) is no sign.

    A run of letters is a word in prose and a product of letters inside a
    `$...$` span (v2.3, LET): `$ri − G = p$` writes r·i − G, so its minus is
    binary. v2.2 read every run of two or more letters as a word, and `oN`
    lost the operator of 5.8.3's `$ri − G = p$` (399 of 1,200 draws)."""
    if _is_prose_hyphen(text, i):
        return False
    j = i - 1
    while j >= 0 and text[j] == " ":
        j -= 1
    if j < 0:
        return True
    ch = text[j]
    if ch.isdigit() or ch in ")}]":
        return False
    if ch.isalpha():
        k = j
        while k > 0 and text[k - 1].isalpha():
            k -= 1
        if k > 0 and text[k - 1] == "\\":
            return True
        if (j - k + 1) == 1 or text.count("$", 0, i) % 2 == 1:
            return False  # a one-letter variable, or a product of letters inside math
        return True
    return True


@dataclass
class QuestionAtoms:
    """The question as bind references (STYLE §8.4.3):

        qN     the N-th question number, merged reading, no sign (`1,476` -> 1476)
        sN     the N-th question number with its unary minus, when it has one
        cN     the N-th question number as a signed coefficient: negative when a
               minus, unary or binary, stands directly before it (`x^2 − 6x`
               gives c2 = -6; a prose hyphen, `length-9`, is no minus); for computed slots (`{= -#9 / 2}`), whose
               templates write the operator and the magnitude apart
        qN.i   the i-th part of the N-th number read as a list (`(119,120,169)`)
        oN     the N-th operator glyph inside the question's `$...$` spans,
               transcribed by the §4.3 table; a unary minus belongs to its number
        qN..qM, sN..sM, qN.., sN..   a run: the numbers N to M (or to the
               last), joined by `, ` (fills a `##k` slot)
        pN..pM, pN.., pN..-K   a parts run: the numbers N to M (to the last;
               to the K-th before the last) with each comma group
               read as its parts and the unary minus kept (`{22,44,93,189}`:
               q1.. gives `22, 44, 93189`, p1.. gives `22, 44, 93, 189`).
               W-PM F-18: a set or list the question writes without spaces
               has no merged reading, and v2.1 filled 26.1 silently wrong
        vN     the N-th letter of the question's `$...$` spans, in question
               order, repeats counted (`question_letters`; v2.3): fills a
               `%k` slot. `$r + i = G$ for $r$` gives v1..v4 = r, i, G, r
        dN     the N-th structure of the question (`question_structures`;
               v2.6), filled as a Python literal by `structure_literal`: fills
               a `&k` slot. `dN:list` fills every `[...]` as an ordered list
    """

    nums: list
    signed: list
    ops: list
    coef: list = field(default_factory=list)  # True when a minus (unary or binary) stands directly before the number
    letters: list = field(default_factory=list)  # question_letters(q), repeats kept
    structures: list = field(default_factory=list)  # question_structures(q) (v2.6)
    formulas: list = field(default_factory=list)  # question_formulas(q) (v2.7)

    @classmethod
    def of(cls, q: str) -> "QuestionAtoms":
        matches = _qnum_matches(q)
        nums = question_numbers(q)
        signed, minus_at, coef = [], set(), []
        for m in matches:
            i = m.start() - 1
            s = i >= 0 and q[i] in _MINUS_GLYPHS and _is_unary_minus(q, i)
            signed.append(s)
            if s:
                minus_at.add(i)
            j = i
            while j >= 0 and q[j] == " ":
                j -= 1
            coef.append(j >= 0 and q[j] in _MINUS_GLYPHS and not _is_prose_hyphen(q, j))
        ops = []
        for m0 in re.finditer(r"\$([^$]*)\$", q):
            for m in _OP_TOKEN_RX.finditer(q, m0.start(1), m0.end(1)):
                if m.start() in minus_at or (m.group(0) in _MINUS_GLYPHS and _is_unary_minus(q, m.start())):
                    continue
                for rx, val in _OP_TOKEN_MAP:
                    if rx.fullmatch(m.group(0)):
                        ops.append(val)
                        break
        return cls(nums, signed, ops, coef, question_letters(q), question_structures(q), question_formulas(q))

    def value(self, ref: str) -> str | None:
        """The text a reference stands for, or None when the question has no
        such position."""
        if ref[0] == "v":
            n = int(ref[1:])
            return self.letters[n - 1] if 1 <= n <= len(self.letters) else None
        if ref[0] == "f":  # v2.7: the N-th formula, filled as a Python boolean expression
            n = int(ref[1:])
            return formula_python(self.formulas[n - 1].node) if 1 <= n <= len(self.formulas) else None
        if ref[0] == "d":  # v2.6: the N-th structure, filled by the fill table; `:list` keeps every `[...]` ordered
            n_text, _, form = ref[1:].partition(":")
            n = int(n_text)
            if not 1 <= n <= len(self.structures):
                return None
            return structure_literal(self.structures[n - 1].node, ordered=form == "list")
        prun = re.fullmatch(r"p(\d+)\.\.(?:p?(-?\d+))?", ref)
        if prun:
            a = int(prun.group(1))
            b = int(prun.group(2)) if prun.group(2) else len(self.nums)
            if b < 0:
                b += len(self.nums)
            if not 1 <= a <= b <= len(self.nums):
                return None
            out = []
            for n in range(a, b + 1):
                parts = list(self.nums[n - 1].parts) if len(self.nums[n - 1].parts) > 1 else [self.nums[n - 1].merged]
                if self.signed[n - 1]:
                    parts[0] = f"-{parts[0]}"
                out += parts
            return ", ".join(out)
        run = re.fullmatch(r"([qsc])(\d+)\.\.(?:[qsc]?(\d+))?", ref)
        if run:
            a = int(run.group(2))
            b = int(run.group(3)) if run.group(3) else len(self.nums)
            if not 1 <= a <= b <= len(self.nums):
                return None
            parts = [self.value(f"{run.group(1)}{i}") for i in range(a, b + 1)]
            return None if any(p is None for p in parts) else ", ".join(parts)
        kind, rest = ref[0], ref[1:]
        if kind == "o":
            n = int(rest)
            return self.ops[n - 1] if 1 <= n <= len(self.ops) else None
        if "." in rest:
            n, i = (int(x) for x in rest.split("."))
            if not 1 <= n <= len(self.nums):
                return None
            parts = self.nums[n - 1].parts
            return parts[i - 1] if len(parts) > 1 and 1 <= i <= len(parts) else None
        n = int(rest)
        if not 1 <= n <= len(self.nums):
            return None
        text = self.nums[n - 1].merged
        neg = (kind == "s" and self.signed[n - 1]) or (kind == "c" and self.coef[n - 1])
        return f"-{text}" if neg else text


_REF = re.compile(r"[qsc]\d+\.\.(?:[qsc]?\d+)?|p\d+\.\.(?:p?-?\d+)?|[qsc]\d+(?:\.\d+)?|o\d+|v\d+|d\d+(?::list)?|f\d+")
_BIND_SLOT = re.compile(r"##\d+|#q\d+|#\d+|@\d+|%\d+|&\d+|~\d+")


@dataclass
class BindLine:
    """One `bind:` line (v2.2, P-A): `[<predicate> =>] <slot>=<ref> ...
    [alt=<i>|alt=<i>|<j>|...] [surface=<i>]`. `alt` and `surface` are 1-based
    in the file and 0-based here. v2.4 (K1): `alt=1|2|3` lists program
    variants; `alts` holds them in listed order and `alt` is the first. A line
    with one `alt=` (or none) has `alts == ()` and fills exactly as in v2.3."""

    text: str
    predicate: str | None
    slots: dict
    alt: int = 0
    surface: int = 0
    _run: object = None
    alts: tuple = ()  # v2.4: the program variants of the line, 0-based, in listed order; () when it lists one

    def selects(self, q: str) -> bool:
        return self._run is None or bool(self._run(q, ""))

    @property
    def variants(self) -> tuple:
        """The program templates the line can emit, 0-based: its variant list,
        or its one `alt`."""
        return self.alts or (self.alt,)


# The order a dual lane's draw key picks its tool from (v2.4, K2): index 0 is Lean.
DUAL_TOOL_ORDER = ("lean", "python")
# Bands whose substages may give one lane a Python block beside its Lean block (v2.4, K2; the maintainer R-C 2026-09-29).
DUAL_BANDS = frozenset({15, 16, 20, 23, 31, 35})
# Substages outside those bands whose lanes may be dual too (maintainer 2026-10-06, W-API): the Lean-only hosts of
# `sympy.Max` and `sympy.Min` (api-stage-map.md header) get Python op lanes beside their Lean lanes.
# Maintainer ruling 6 (2026-11-06, W-API2): the linear-algebra stages that train Lean only get Python lanes for the
# `sympy.Matrix` calls no record taught (band 33, and the rank and nullity of 32.9 and 32.12), and the number-theory
# and counting stages of Lean-only bands whose question a library call answers (17.3, 25.16, 26.15, 50.2.3, 51.4).
DUAL_STAGES = frozenset({"65.5", "66.3", "66.4", "32.9", "32.12", "17.3", "25.16", "26.15", "50.2.3", "51.4"}
                        | {f"33.{i}" for i in range(1, 16)})


def dual_allowed(stage: str) -> bool:
    """STYLE §6.1: a lane of this substage may have a Lean and a Python block (a dual band or a dual stage)."""
    return int(stage.split(".")[0]) in DUAL_BANDS or stage in DUAL_STAGES


def dual_scope() -> str:
    """Where a lane may be dual, for messages."""
    return f"bands {sorted(DUAL_BANDS)} and stages {sorted(DUAL_STAGES)}"


def draw_hash(stage: str, lane: str, seed: int) -> int:
    """sha256 of `stage|lane|seed` as an integer: the one source of every
    per-draw pick (STYLE v2.4 §8.4.3, §6.1). A pure function of the draw key."""
    return int(hashlib.sha256(f"{stage}|{lane}|{seed}".encode()).hexdigest(), 16)


@dataclass(frozen=True)
class DrawKey:
    """The draw key (stage, lane, seed) of one record (§6.5) and whether its
    lane is dual (a Lean and a Python block, v2.4 K2). The key picks the tool
    of a dual lane (hash % 2 over `DUAL_TOOL_ORDER`) and the program variant of
    a bind line with a variant list (hash % k over the listed alternatives).
    In a dual lane the variant index is (hash // 2) % k: with hash % k an even
    k would tie the variant to the tool (every Python draw has an odd hash, so
    k = 2 would always emit the second variant)."""

    stage: str
    lane: str
    seed: int
    dual: bool = False

    @property
    def hash(self) -> int:
        return draw_hash(self.stage, self.lane, self.seed)

    def tool(self) -> str:
        return DUAL_TOOL_ORDER[self.hash % 2]

    def variant(self, k: int) -> int:
        h = self.hash // 2 if self.dual else self.hash
        return h % k


def parse_bind(text: str) -> BindLine:
    pred, rest = (None, text)
    if " => " in text:
        pred, rest = text.rsplit(" => ", 1)
        pred = pred.strip()
    slots, alt, surface, alts = {}, 0, 0, ()
    for tok in rest.split():
        k, sep, v = tok.partition("=")
        if not sep:
            raise TemplateError(f"`{tok}` is not `<slot>=<ref>`, `alt=<i>`, `alt=<i>|<j>|...` or `surface=<i>`")
        if k == "alt" and "|" in v:
            parts = v.split("|")
            if not all(x.isdigit() and int(x) >= 1 for x in parts):
                raise TemplateError(f"`{tok}`: a variant list is 1-based indexes joined by `|`")
            if len(set(parts)) != len(parts):
                raise TemplateError(f"`{tok}`: a variant list names each alternative once")
            alts = tuple(int(x) - 1 for x in parts)
            alt = alts[0]
            continue
        if k in {"alt", "surface"}:
            if not v.isdigit() or int(v) < 1:
                raise TemplateError(f"`{tok}`: {k} is a 1-based index")
            alt, surface = (int(v) - 1, surface) if k == "alt" else (alt, int(v) - 1)
            continue
        if not _BIND_SLOT.fullmatch(k):
            raise TemplateError(f"`{k}` is not a slot (`#k`, `#qN`, `##k`, `@k`, `%k`, `&k`, `~k`)")
        if not _REF.fullmatch(v):
            raise TemplateError(f"`{v}` is not a reference (qN, sN, cN, qN.i, oN, vN, dN, dN:list, fN, qN..qM, pN..pM)")
        if v.startswith("v") and not int(v[1:]):
            raise TemplateError(f"`{tok}`: letters are counted from v1")
        if v.startswith("d") and not int(v[1:].split(":")[0]):
            raise TemplateError(f"`{tok}`: structures are counted from d1")
        if v.startswith("f") and not int(v[1:]):
            raise TemplateError(f"`{tok}`: formulas are counted from f1")
        if k in slots:
            raise TemplateError(f"slot {k} bound twice")
        if (k.startswith("@") != v.startswith("o") or k.startswith("%") != v.startswith("v")
                or k.startswith("&") != v.startswith("d") or k.startswith("~") != v.startswith("f")
                or (k.startswith("##") != (".." in v))):
            raise TemplateError(f"`{tok}`: an operator slot takes oN, a letter slot %k takes vN, a structure slot &k takes dN or dN:list, a formula slot ~k takes fN, a run slot ##k takes a run qN..qM or pN..pM, a number slot takes qN, sN, cN or qN.i")
        slots[k] = v
    run = None
    if pred is not None:
        try:
            run = compile_predicate(pred)
        except PredicateError as exc:
            raise TemplateError(f"predicate {pred!r}: {exc}") from None
    return BindLine(text, pred, slots, alt, surface, run, alts)


_DEFAULT_BIND = BindLine("", None, {})


def first_selecting(lines: list, q: str):
    """The first line (a `bind:` or `op:` line) whose predicate holds on the
    question; a line without a predicate always holds. None: no line selects."""
    for b in lines:
        if b.selects(q):
            return b
    return None


def select_bind(lane: Lane, q: str) -> BindLine | None:
    """The first `bind:` line whose predicate holds on the question (a line
    without a predicate always holds). A block with no `bind:` line binds
    every `#qN` to `sN` and has no other slot. None: no line selects `q`."""
    if not lane.bind_lines:
        return _DEFAULT_BIND
    return first_selecting(lane.bind_lines, q)


# ---------------------------------------------------------------- op lines (Spec 03, STYLE §8.5)
#
#   op: [<predicate> =>] <call>
#   call := <op name> `(` [arg (`,` arg)*] `)`        arg := <reference> | call
#   reference := m<N> | n<N> | v<N> | d<N> | f<N>     N counted from 1
#
# An op line holds references and nested calls only: a literal (a number, a
# string, an expression) is refused at parse, so every value a compiled
# program holds comes from the question (grounding by construction). The
# predicate is the bind-line language over `q` and `n`, never `a`: the
# question template chooses the op line as it chooses a bind line.

_OP_REF = re.compile(r"[mnvdfe][1-9]\d*")  # W-READ: `eN`, a prose expression (`ops.transcribe.read_prose`)
_OP_NAME = re.compile(r"[a-z][a-z0-9_]*")


class OpLineError(TemplateError):
    """An `op:` or `declare:` line that does not parse (lint L99)."""


@dataclass
class OpLine:
    """One `op:` line: its text, predicate and call tree. A call is
    ("call", name, (arg, ...)); an argument is ("ref", "m1") or a call."""

    text: str
    predicate: str | None
    call: tuple
    _run: object = None

    def selects(self, q: str) -> bool:
        return self._run is None or bool(self._run(q, ""))

    def refs(self) -> list:
        """Every reference of the call tree, in order."""
        out = []

        def walk(node):
            if node[0] == "ref":
                out.append(node[1])
            else:
                for a in node[2]:
                    walk(a)
        walk(self.call)
        return out

    def op_names(self) -> list:
        out = []

        def walk(node):
            if node[0] == "call":
                out.append(node[1])
                for a in node[2]:
                    walk(a)
        walk(self.call)
        return out


def _op_call(node: ast.expr, text: str) -> tuple:
    if isinstance(node, ast.Name):
        if not _OP_REF.fullmatch(node.id):
            raise OpLineError(f"`{node.id}` is not a reference (m1.., n1.., v1.., d1.., f1.., e1..: math span, number, letter, structure, formula, prose expression)")
        return ("ref", node.id)
    if isinstance(node, ast.Constant):
        raise OpLineError(f"the literal {node.value!r} is refused: an op line holds references and nested ops only, so every value comes from the question")
    if not isinstance(node, ast.Call):
        raise OpLineError(f"`{ast.unparse(node)}` is neither a reference nor an op call (no literal, operator or expression)")
    if not isinstance(node.func, ast.Name) or not _OP_NAME.fullmatch(node.func.id):
        raise OpLineError(f"`{ast.unparse(node.func)}` is not an op name (lower case, digits, `_`)")
    if node.keywords:
        raise OpLineError(f"op `{node.func.id}` takes positional references only, no `name=value`")
    return ("call", node.func.id, tuple(_op_call(a, text) for a in node.args))


def parse_op_line(text: str) -> OpLine:
    """`[<predicate> =>] name(ref, name(ref), ...)` -> OpLine. Raises OpLineError."""
    pred, rest = None, text.strip()
    if "=>" in rest:
        pred, rest = rest.rsplit("=>", 1)
        pred, rest = pred.strip(), rest.strip()
    if not rest:
        raise OpLineError("no op call")
    try:
        tree = ast.parse(rest, mode="eval").body
    except SyntaxError as exc:
        raise OpLineError(f"`{rest}` does not parse as a call: {exc.msg}") from None
    if not isinstance(tree, ast.Call):
        raise OpLineError(f"`{rest}` is not an op call `name(ref, ...)`")
    call = _op_call(tree, rest)
    run = None
    if pred is not None:
        try:
            run = compile_predicate(pred)
        except PredicateError as exc:
            raise OpLineError(f"predicate {pred!r}: {exc}") from None
    return OpLine(text, pred, call, run)


def select_op(lane: Lane, q: str) -> OpLine | None:
    """The first `op:` line whose predicate holds on the question (the
    `select_bind` rule). None: no line selects `q`."""
    return first_selecting(lane.op_lines, q)


_DECLARE_KEYS = {"functions", "euler", "divisor_product", "pairs", "letters", "golden", "imaginary", "prose"}
_PAIRS = ("tuple", "interval")
PROSE_HEADS = frozenset({"sequence", "bare"})  # the opt-in prose heads of `declare: prose=` (W-READ2; `ops.transcribe` reads it)
_YES_NO = {"yes": True, "no": False}


def parse_declare(text: str) -> dict:
    """`declare: functions=f,g euler=no divisor_product=yes` -> the keyword
    arguments of `ops.transcribe.transcribe`. `functions=` takes letters
    joined by `,`, `all` (every letter before `(` is a call) or `none` (every
    one is a product); `euler=` and `divisor_product=` take `yes` or `no`;
    `pairs=` takes `tuple` (a pair `(a, b)` is a point) or `interval` (an
    open interval); `letters=` takes distinct one-letter names joined by `,`,
    in order: names the program may give an object the question does not name
    (the swap variable of an inverse, `letters=w`; S3-CG), passed to the ops
    that take one (`registry.Op.fresh`); `golden=` takes `yes` or `no`: `φ` is
    the golden ratio (6.11.1, W-56); `imaginary=` takes `yes` or `no`: `i` is
    the imaginary unit (49.1, W-READ2); `prose=` takes opt-in prose heads
    joined by `,` (`sequence`: `a_n=e`, 52.2; `bare`: a bare `x²+…`, 44.6; W-READ2).
    Raises OpLineError."""
    out: dict = {}
    for tok in text.split():
        k, sep, v = tok.partition("=")
        if not sep or k not in _DECLARE_KEYS:
            raise OpLineError(f"`{tok}` is not one of `functions=<letters|all|none>`, `euler=yes|no`, "
                              "`divisor_product=yes|no`, `pairs=tuple|interval`, `letters=<letters>`, `golden=yes|no`, "
                              "`imaginary=yes|no`, `prose=<heads>`")
        if k in out:
            raise OpLineError(f"`{k}` is declared twice")
        if k == "letters":
            names = v.split(",")
            if (not v or len(set(names)) != len(names)
                    or not all(len(x) == 1 and _LETTER.fullmatch(x) and x not in NOT_LETTERS for x in names)):
                raise OpLineError(f"`letters={v}`: distinct one-letter names joined by `,`")
            out[k] = tuple(names)
        elif k == "functions":
            if v == "all":
                out[k] = "all"
            elif v == "none":
                out[k] = frozenset()
            else:
                letters = v.split(",")
                if not v or not all(len(x) == 1 and _LETTER.fullmatch(x) for x in letters):
                    raise OpLineError(f"`functions={v}`: one-letter names joined by `,`, or `all`, or `none`")
                out[k] = frozenset(letters)
        elif k == "pairs":
            if v not in _PAIRS:
                raise OpLineError(f"`pairs={v}`: tuple or interval")
            out[k] = v
        elif k == "prose":
            heads = v.split(",")
            if not v or len(set(heads)) != len(heads) or not all(h in PROSE_HEADS for h in heads):
                raise OpLineError(f"`prose={v}`: distinct heads of {sorted(PROSE_HEADS)} joined by `,`")
            out[k] = frozenset(heads)
        else:
            if v not in _YES_NO:
                raise OpLineError(f"`{k}={v}`: yes or no")
            out[k] = _YES_NO[v]
    if not out:
        raise OpLineError("an empty `declare:` line declares nothing")
    return out


def template_slot_names(template: str) -> set:
    """The bindable slots of a template: `#k` (also written `#(k)`), `##k`, `@k`, `%k`, `&k` (v2.6), `~k` (v2.7)."""
    out = set()
    for m in _SLOT.finditer(template):
        g = m.groupdict()
        if g["num"] or g["arg"]:
            out.add(f"#{g['num'] or g['arg']}")
        elif g["run"]:
            out.add(f"##{g['run']}")
        elif g["op"]:
            out.add(f"@{g['op']}")
        elif g["let"]:
            out.add(f"%{g['let']}")
        elif g["struct"]:
            out.add(f"&{g['struct']}")
        elif g["formula"]:
            out.add(f"~{g['formula']}")
    return out


# ---------------------------------------------------------------- computed slots

_COMPUTED = re.compile(r"\{(\()?= ([^{}]+?)(?(1)\))\}")
_CALC_CALLS = {"abs": abs, "min": min, "max": max, "len": len, "sum": sum, "any": any, "all": all,
               "range": lambda *a: range(*(int(x) for x in a)),
               "isqrt": lambda x: __import__("math").isqrt(int(x)),
               "gcd": lambda *a: __import__("math").gcd(*(int(x) for x in a)),
               "lcm": lambda *a: __import__("math").lcm(*(int(x) for x in a))}
_CALC_NODES = _ALLOWED_NODES + (ast.Div, ast.FloorDiv, ast.Pow, ast.IfExp, ast.UAdd)


def _as_fraction(text: str) -> Fraction:
    t = text.strip().replace("−", "-")
    t = re.sub(r"^\((.*)\)$", r"\1", t)
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)(?: / (\d+))?", t)
    if not m:
        raise FillError("computed_slot", f"{text!r} is not a rational literal")
    v = Fraction(m.group(1))
    return v / int(m.group(2)) if m.group(2) else v


def lean_rational(v) -> str:
    """An exact rational as Lean text: `7`, `-7`, `7 / 2`, `-7 / 2`."""
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator} / {v.denominator}"


def computed_value(expr: str, slots: dict, holes: list, qnum=None) -> Fraction:
    """`{= expr}` (v2.2): a closed arithmetic expression over the record's
    slots `#k`, question numbers `#qN` and holes `?k`, with + - * / // % **,
    comparisons, a conditional, and abs min max len sum any all range isqrt
    gcd lcm. Values are exact rationals; nothing else is evaluated."""
    env: dict = {}

    def sub(m):
        tag, k = m.group(1), m.group(2)
        if tag == "#q":
            if qnum is None:
                raise FillError("computed_slot", f"#q{k} needs the question")
            val = qnum(int(k))
        elif tag == "#":
            if f"#{k}" not in slots:
                raise FillError("computed_slot", f"#{k} is not bound in this record")
            val = slots[f"#{k}"]
        else:
            if int(k) > len(holes):
                raise FillError("computed_slot", f"?{k} but the record has {len(holes)} hole(s)")
            val = holes[int(k) - 1]
        name = f"_{'q' if tag == '#q' else ('s' if tag == '#' else 'h')}{k}"
        env[name] = _as_fraction(val)
        return name

    src = re.sub(r"(#q|#|\?)(\d+)", sub, expr)
    try:
        tree = ast.parse(src, mode="eval")
    except SyntaxError as exc:
        raise FillError("computed_slot", f"{expr!r} does not parse: {exc.msg}") from None
    bound = {g.target.id for g in ast.walk(tree) if isinstance(g, ast.comprehension) and isinstance(g.target, ast.Name)}
    for node in ast.walk(tree):
        if not isinstance(node, _CALC_NODES):
            raise FillError("computed_slot", f"{expr!r}: construct {type(node).__name__} is not allowed")
        if isinstance(node, ast.Call) and not (isinstance(node.func, ast.Name) and node.func.id in _CALC_CALLS):
            raise FillError("computed_slot", f"{expr!r}: call {ast.unparse(node.func)} is not allowed")
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id not in {*env, *_CALC_CALLS, *bound}:
            raise FillError("computed_slot", f"{expr!r}: name {node.id!r} is unknown")
        if isinstance(node, ast.Constant) and not isinstance(node.value, int):
            raise FillError("computed_slot", f"{expr!r}: only integer constants")
    # Integer constants are exact rationals, so `{= -1/2}` is -1/2, never the
    # float -0.5 (W-OPT, 66.x): each constant becomes `_F(<int>)`.
    class _Exact(ast.NodeTransformer):
        def visit_Constant(self, node):
            if isinstance(node.value, int) and not isinstance(node.value, bool):
                return ast.copy_location(ast.Call(ast.Name("_F", ast.Load()), [node], []), node)
            return node

    tree = ast.fix_missing_locations(_Exact().visit(tree))
    try:
        val = eval(compile(tree, "<computed>", "eval"), {"__builtins__": {}, **_CALC_CALLS, **env, "_F": Fraction})  # slots are globals: a generator expression sees globals only (as in compile_predicate)
    except Exception as exc:  # an arithmetic error on this instance is a fill error, reported
        raise FillError("computed_slot", f"{expr!r}: {type(exc).__name__}: {exc}") from None
    if isinstance(val, bool) or not isinstance(val, (int, Fraction)):
        raise FillError("computed_slot", f"{expr!r} is {val!r}, not a number")
    return Fraction(val)


# ---------------------------------------------------------------- filling templates and tactics

class Filler:
    """Fills slots of one record: `#k`/`#(k)`/`##k`/`@k` from the bind line
    and the question, `#qN` from the question (`sN`, the number with its sign,
    unless the bind line maps it), `?k`/`?(k)` from the holes, `{= e}`/`{(= e)}` by `computed_value`."""

    def __init__(self, bind: BindLine, atoms: QuestionAtoms, holes: list, tool: str = "python") -> None:
        self.bind, self.atoms, self.holes, self.tool = bind, atoms, holes, tool

    def slot(self, name: str) -> str:
        if name.startswith("#q"):
            ref = self.bind.slots.get(name, "s" + name[2:])  # the N-th number as the question writes it, sign included
        else:
            ref = self.bind.slots.get(name)
            if ref is None:
                raise FillError("fill_error", f"slot {name} has no reference on the bind line {self.bind.text!r}")
        if name.startswith("&") and self.tool != "python":
            raise FillError("fill_error", f"slot {name}: a structure slot fills a Python literal; a Lean block has none")
        if name.startswith("~") and self.tool != "python":
            raise FillError("fill_error", f"slot {name}: a formula slot fills a Python expression; a Lean block has none")
        val = self.atoms.value(ref)
        if val is None:
            what = (f"{len(self.atoms.letters)} letter(s)" if ref.startswith("v")
                    else f"{len(self.atoms.structures)} structure(s)" if ref.startswith("d")
                    else f"{len(self.atoms.formulas)} formula(s)" if ref.startswith("f") else "no such position")
            raise FillError("fill_error", f"slot {name} = {ref}: the question has {what}")
        if name.startswith("%"):
            letter_name_check(val, self.tool, f"slot {name} = {ref}")
        return val

    def slot_values(self, names: set) -> dict:
        return {n: self.slot(n) for n in names}

    def fill(self, text: str) -> str:
        def calc(m):
            v = computed_value(m.group(2), _CalcSlots(self), self.holes, lambda n: self.slot(f"#q{n}"))
            return paren(lean_rational(v)) if m.group(1) else lean_rational(v)

        def one(m):
            g = m.groupdict()
            if g["free"] or g["pm"]:
                raise FillError("fill_error", f"`{m.group(0)}` belongs to no record template")
            if g["hole"] or g["harg"]:
                k = int(g["hole"] or g["harg"])
                if k > len(self.holes):
                    raise FillError("fill_error", f"?{k} but the record has {len(self.holes)} hole(s)")
                return paren(self.holes[k - 1]) if g["harg"] else self.holes[k - 1]
            if g["qn"]:
                return self.slot(f"#q{g['qn']}")
            if g["run"]:
                return self.slot(f"##{g['run']}")
            if g["op"]:
                return self.slot(f"@{g['op']}")
            if g["let"]:
                return self.slot(f"%{g['let']}")
            if g["struct"]:
                return self.slot(f"&{g['struct']}")
            if g["formula"]:  # v2.7: parenthesized here; `_python_fill` reprints the body, which drops the ones the context does not need
                return "(" + self.slot("~" + g["formula"]) + ")"
            v = self.slot(f"#{g['arg'] or g['num']}")
            return paren(v) if g["arg"] else v

        return _SLOT.sub(one, _COMPUTED.sub(calc, text))


_SYMBOLS_CALL = re.compile(r"sympy\.(?:symbols|Symbol)\('([^']*)'")


def symbol_names(body: str) -> list:
    """The names a Python program declares with `sympy.symbols('...')` or
    `sympy.Symbol('...')`, in order (the string argument split on spaces and
    commas; a template's `%k` slots stay as written)."""
    out = []
    for m in _SYMBOLS_CALL.finditer(body):
        out += [n for n in re.split(r"[\s,]+", m.group(1)) if n]
    return out


def symbol_name_problems(body: str, question: str, template: str) -> list:
    """L93 (v2.3): the names of a program's sympy symbols.

    A symbol is how an unknown exists in a program (STYLE §4.3), and its name
    is the question's name for it. So every declared name is a letter the
    question writes (`question_letters`), with one exception: a lane-fixed
    name for an object the question does not name (8.6's parameter `t`), which
    is fixed text of a template that has no letter slot. A template with a
    letter slot `%k` takes every name from the question: a fixed name there is
    a letter the question may not use. A name declared twice (`r, r =
    sympy.symbols('r r')`, a question that repeats a letter the template reads
    as two) fails too."""
    letters = set(question_letters(question))
    names = symbol_names(body)
    fixed = [n for n in symbol_names(template) if not re.fullmatch(r"%\d+", n)]
    lettered = bool(re.search(r"%\d+", template))
    out = []
    seen = set()
    for n in names:
        if n in seen:
            out.append(f"sympy symbol {n!r} is declared twice")
        seen.add(n)
        if n in letters:
            continue
        if lettered or n not in fixed:
            out.append(f"sympy symbol {n!r} is not a letter the question writes (letters {sorted(letters)})")
    if lettered and fixed:
        out.append(f"the template has letter slots and also fixed symbol names {fixed}: a lane that reads its letters from the question names every symbol by a letter slot")
    return out


def letter_name_check(letter: str, tool: str, where: str) -> None:
    """A `%k` value names a symbol of the program (Python) or a binder (Lean),
    spelled as the question spells it. It fails the fill, never silently
    changes, when the letter would not be that name: a Python identifier is
    NFKC-normalized (`µ` U+00B5 becomes `μ` U+03BC, so two question letters
    could be one name), and `λ`, `Π`, `Σ` are Lean syntax."""
    import unicodedata

    if not (letter.isidentifier() and unicodedata.normalize("NFKC", letter) == letter):
        raise FillError("fill_error", f"{where}: {letter!r} is not an identifier that keeps its spelling")
    if tool == "lean" and letter in LEAN_RESERVED_LETTERS:
        raise FillError("fill_error", f"{where}: {letter!r} is Lean syntax, not a name")


class _CalcSlots(dict):
    """The `#k` values a computed slot reads, resolved through a Filler."""

    def __init__(self, filler: Filler) -> None:
        super().__init__()
        self._f = filler

    def __contains__(self, key) -> bool:
        try:
            self._f.slot(key)
            return True
        except FillError:
            return False

    def __getitem__(self, key):
        return self._f.slot(key)


def fill_proof(line: str, slots: dict, holes: list) -> str:
    """A lint-artifact proof line (u, refute, witness) with `?k`, `?(k)`,
    `#k`, `#(k)`, `##k`, `@k` and computed `{= e}` filled from the record's
    matched slot texts; any other slot text is left as is and fails in Lean."""
    def calc(m):
        v = computed_value(m.group(2), slots, holes)
        return paren(lean_rational(v)) if m.group(1) else lean_rational(v)

    line = _COMPUTED.sub(calc, line)  # a computed slot that cannot be evaluated raises FillError (a TemplateError)
    return _SLOT.sub(lambda m: _fill(m, slots, holes, strict=False), line)


# ---------------------------------------------------------------- holes (P-C): the guess as Lean literals

def _split_top(text: str, sep: str) -> list:
    out, depth, cur = [], 0, ""
    i = 0
    while i < len(text):
        ch = text[i]
        if ch in "([{⟨":
            depth += 1
        elif ch in ")]}⟩":
            depth -= 1
        if depth == 0 and text.startswith(sep, i):
            out.append(cur.strip())
            cur = ""
            i += len(sep)
            continue
        cur += ch
        i += 1
    out.append(cur.strip())
    return out


def _parse_type(t: str):
    t = t.strip()
    while t.startswith("(") and t.endswith(")") and _split_top(t[1:-1], " × ") and not _needs_outer(t):
        t = t[1:-1].strip()
    parts = _split_top(t, " × ")
    if len(parts) > 1:
        return ("tuple", [_parse_type(p) for p in parts])
    m = re.fullmatch(r"(Set|Finset) (.+)", t)
    if m:
        return ("set", _parse_type(m.group(2)))
    m = re.fullmatch(r"Matrix \(Fin \d+\) \(Fin \d+\) (.+)", t)
    if m:
        return ("matrix", _parse_type(m.group(1)))
    m = re.fullmatch(r"Fin \d+ → (.+)", t)
    if m:
        return ("vector", _parse_type(m.group(1)))
    if t in {"ℕ", "ℤ", "ℚ", "ℝ", "ℕ∞", "EReal", "ℝ≥0∞"}:
        return ("scalar", t)
    raise FillError("hole_type_unsupported", f"hole type {t!r}")


def _needs_outer(t: str) -> bool:
    """True when the outer parentheses of `t` do not enclose all of it."""
    depth = 0
    for i, ch in enumerate(t):
        depth += 1 if ch in "([{⟨" else (-1 if ch in ")]}⟩" else 0)
        if depth == 0 and i != len(t) - 1:
            return True
    return False


def _sp():
    import sympy

    return sympy


def lean_scalar(v) -> str:
    """An exact real value as the Lean text the family files write:
    `7`, `-7 / 2`, `3 * √2`, `2 + 3 * √5`, `5 * π / 6`, `π / 6`, `⊤` for ∞."""
    sp = _sp()
    v = sp.sympify(v)
    if v == sp.oo:
        return "⊤"
    if v.is_Rational:
        return lean_rational(Fraction(int(v.p), int(v.q)))
    if isinstance(v, sp.Add):
        terms = sorted(v.as_ordered_terms(), key=lambda x: (not x.is_Rational,))
        out = lean_scalar(terms[0])
        for term in terms[1:]:
            c, _ = term.as_coeff_Mul()
            out += f" - {lean_scalar(-term)}" if c < 0 else f" + {lean_scalar(term)}"
        return out
    c, core = v.as_coeff_Mul()
    if core == 1:
        return lean_rational(Fraction(int(c.p), int(c.q)))
    core_txt = _lean_core(core)
    p, q = int(sp.Rational(c).p), int(sp.Rational(c).q)
    sign, p = ("-" if p < 0 else ""), abs(p)
    head = core_txt if p == 1 else f"{p} * {core_txt}"
    return f"{sign}{head}" if q == 1 else f"{sign}{head} / {q}"


def _lean_core(core) -> str:
    sp = _sp()
    if core == sp.pi:
        return "π"
    if isinstance(core, sp.Pow) and core.exp == sp.Rational(1, 2) and core.base.is_Integer:
        return f"√{core.base}"
    if isinstance(core, sp.Mul):
        return " * ".join(_lean_core(f) for f in core.args)
    raise FillError("hole_unrenderable", f"no Lean spelling rule for {core!r}")


def _sort_key(v):
    sp = _sp()
    if isinstance(v, (tuple, list)):
        return (1, tuple(_sort_key(x) for x in v))
    if isinstance(v, (set, frozenset)):
        return (2, len(v), tuple(sorted(_sort_key(x) for x in v)))  # a set of sets: by size, then by elements
    try:
        return (0, float(sp.N(v)))  # an ordering key only: the rendered text stays exact
    except TypeError:
        raise FillError("hole_unrenderable", f"no order for the set element {v!r}") from None


def lean_literal(v, typ) -> str:
    """The Lean spelling of a value of hole type `typ` (a `_parse_type` tree
    or a type string). Sets are ascending by value, `∅` when empty."""
    sp = _sp()
    if isinstance(typ, str):
        typ = _parse_type(typ)
    kind = typ[0]
    if kind == "scalar":
        if isinstance(v, (list, tuple, set, frozenset)) or isinstance(v, sp.MatrixBase):
            raise FillError("hole_unrenderable", f"a collection {v!r} for a scalar hole")
        return lean_scalar(v)
    if kind == "set":
        items = list(v) if isinstance(v, (set, frozenset, list, tuple)) else [v]
        if not items:
            return "∅"
        items = sorted(items, key=_sort_key)
        return "{" + ", ".join(lean_literal(x, typ[1]) for x in items) + "}"
    if kind == "tuple":
        if not isinstance(v, (tuple, list)) or len(v) != len(typ[1]):
            raise FillError("hole_unrenderable", f"{v!r} is not a {len(typ[1])}-tuple")
        return "(" + ", ".join(lean_literal(x, t) for x, t in zip(v, typ[1])) + ")"
    if kind == "vector":
        items = [x for row in v.tolist() for x in row] if isinstance(v, sp.MatrixBase) else list(v)
        return "![" + ", ".join(lean_literal(x, typ[1]) for x in items) + "]"
    if kind == "matrix":
        rows = v.tolist() if isinstance(v, sp.MatrixBase) else [list(r) for r in v]
        return "!![" + "; ".join(", ".join(lean_literal(x, typ[1]) for x in row) for row in rows) + "]"
    raise FillError("hole_type_unsupported", f"hole type {typ!r}")


def read_answer(lane: Lane, guess: str, typ: str, read: str | None):
    from olympiad_data.tool_records import comparator as C

    try:
        return C.read_guess(guess, typ, read)
    except C.ValueError_ as exc:
        raise FillError("guess_unreadable", str(exc)) from None


def derive_holes(lane: Lane, guess: str) -> list:
    """P-C: the holes of a value (or claim) record are the components of the
    guess read with the lane's `type:`/`read:`, in order, each rendered as the
    Lean literal of its `hole-type:`. A lane without `hole-type:` has none.
    A pattern outcome's holes are its captures (`outcome_typing`, §8.4.5)."""
    outcome = outcome_of(lane, guess)
    types = outcome_hole_types(lane, outcome)
    if not types:
        return []
    typ, read = outcome_typing(lane, outcome, guess)
    if typ is None:
        raise FillError("lane_typing", "the lane declares `hole-type:` but no `type:`")
    value = read_answer(lane, guess, typ, read)
    parts = list(value) if isinstance(value, tuple) and len(types) > 1 else [value]
    if len(parts) != len(types):
        raise FillError("hole_count", f"the guess reads as {len(parts)} value(s); the lane declares {len(types)} hole type(s)")
    return [lean_literal(p, t) for p, t in zip(parts, types)]


# ---------------------------------------------------------------- outcomes and the fill

LEAN_NOTATION_OPEN = {"π": "Real", "∠": "EuclideanGeometry", "∼": "Similar"}


def open_line(text: str) -> str | None:
    """P-D: the `open` line is a function of the notation the body uses."""
    names = sorted({ns for ch, ns in LEAN_NOTATION_OPEN.items() if ch in text})
    return f"open {' '.join(names)}" if names else None


def _fold(text: str) -> str:
    from olympiad_data.core.text_norm import fold_dashes

    return fold_dashes(text).strip()


_CAPTURE = re.compile(r"\$(\d+)")


def is_pattern(label: str) -> bool:
    """A verdict label with `$k` captures is a pattern outcome (v2.2): the
    guess's fixed text picks it, and its captures are the record's holes."""
    return bool(_CAPTURE.search(label))


def pattern_outcomes(lane: Lane) -> list:
    """The pattern outcomes (`$k` captures) of a Lean lane: a template lane's
    verdict labels with captures; a Lean op lane (no `verdict:` table) declares
    each as `type: <pattern> => pattern` (W-LA, T-607: 32.9 `rank=2,nullity=$0`,
    66.1 `margin=$0, in D`, 71.17 `converges, S=$0`)."""
    if lane.header.get("tool") != "lean":
        return []
    if lane.is_op_lane:
        out = []
        for t in lane.list("type"):
            label, sep, typ = t.partition(" => ")
            if sep and is_pattern(label):
                out.append(label.strip())
        return out
    return [k for k in lane.verdicts() if is_pattern(k)]


def _pattern_rx(label: str):
    """The comparator's regex for a pattern (spaces count), so a read line or
    pattern outcome is selected only for a guess the comparator can read
    (L6B, 2026-09-27: per-piece stripping selected `x = $0, $1` for
    `x = 1,000`, which the comparator then refused)."""
    from olympiad_data.tool_records import comparator as C

    rx, _ = C.read_pattern_regex(label.strip())
    return re.compile(rx, re.S)


def outcome_of(lane: Lane, guess: str) -> str:
    """The outcome a guess is: a label of the lane's table (Lean verdict
    labels, or a Python block's `type: <label> => label` lines), else the
    first pattern label (`$k` captures) the guess fullmatches, else `(claim)`
    in a claim lane, else `(value)`."""
    g = _fold(guess)
    for label in lane.label_outcomes():
        if _fold(label) == g:
            return label
    for label in pattern_outcomes(lane):
        if _pattern_rx(label).fullmatch(g):
            return label
    return CLAIM_OUTCOME if "claim" in lane.kinds() else VALUE_OUTCOME


def outcome_kind(outcome: str) -> str:
    """The record kind of an outcome: `value` for `(value)` and a pattern
    label (both pin holes), `claim` for `(claim)`, `verdict` for a label."""
    if outcome == VALUE_OUTCOME or is_pattern(outcome):
        return "value"
    return "claim" if outcome == CLAIM_OUTCOME else "verdict"


def has_holes(lane: Lane, outcome: str) -> bool:
    """True for the outcomes whose statement carries holes: `(value)`, a
    pattern label, and `(claim)` when the lane declares hole types."""
    return outcome == VALUE_OUTCOME or is_pattern(outcome) or (outcome == CLAIM_OUTCOME and bool(lane.hole_types()))


def outcome_hole_types(lane: Lane, outcome: str) -> list:
    """The Lean types of an outcome's holes: the lane's `hole-type:` list; for
    a pattern outcome, one type per capture (a one-type list serves every
    capture). No holes for a plain label."""
    if not has_holes(lane, outcome):
        return []
    types = lane.hole_types()
    if is_pattern(outcome):
        n = len(set(_CAPTURE.findall(outcome)))
        if len(types) == 1:
            return types * n
        if len(types) != n:
            raise FillError("hole_count", f"pattern outcome {outcome!r} has {n} capture(s); `hole-type:` lists {len(types)}")
    return types


def read_for(lane: Lane, guess: str | None) -> str | None:
    """The value outcome's `read:` line for a guess (v2.2). `read:` may
    repeat; the first line whose pattern matches the whole guess applies. A
    pattern without `$k` captures is a label read: it matches only the guess
    it spells (`read: no solution => set()`, `read: undefined => oo`). When no
    line matches, the plain `type:` reads the guess. Without a guess: the
    only line, or None when there are several."""
    rs = lane.reads()
    if guess is None:
        return rs[0] if len(rs) == 1 else None
    from olympiad_data.tool_records import comparator as C

    g = _fold(guess)
    for r in rs:
        if "=>" not in r:
            continue  # a line without `=>` is L67's finding (lint_lane_typing); it selects no guess
        rx, _ = C.read_line_regex(r)  # v2.6: a list-slot capture may be empty, as the comparator reads it
        if re.compile(rx, re.S).fullmatch(g):
            return r
    return None


def outcome_typing(lane: Lane, outcome: str, guess: str | None = None) -> tuple:
    """(type, read) the comparator uses for an outcome. A pattern outcome
    reads as a record whose pattern is its own label: one capture is the
    value, several are a tuple in `$k` order."""
    if outcome in lane.label_outcomes():
        return lane.label_outcomes()[outcome], None
    if is_pattern(outcome):
        caps = sorted(set(_CAPTURE.findall(outcome)), key=int)
        tmpl = f"${caps[0]}" if len(caps) == 1 else "(" + ", ".join(f"${c}" for c in caps) + ")"
        return "record", f"{outcome} => {tmpl}"
    return lane.value_type(), read_for(lane, guess)


def outcome_templates(lane: Lane, outcome: str) -> list:
    if outcome in (VALUE_OUTCOME, CLAIM_OUTCOME):
        return lane.list("signature")
    return lane.verdicts()[outcome]


@dataclass
class Filled:
    """One record body produced by the lane block."""

    body: str
    outcome: str
    bind: BindLine
    bind_index: int
    surface: int
    template: str = ""  # python: the program template; lean: the signature template
    signature: str = ""
    holes: list = field(default_factory=list)
    match: object = None
    alt: int = 0  # python: the index of the program template filled (0-based)
    variant: int = -1  # python, v2.4: the position of `alt` in the bind line's variant list; -1 without a list


def _python_fill(lane: Lane, q: str, guess: str | None, bind: BindLine, position: int) -> Filled:
    templates = python_templates(lane.body)
    alt = bind.variants[position]
    if alt >= len(templates):
        raise FillError("stale_binding", f"alt={alt + 1} but the lane has {len(templates)} program template(s)")
    tmpl = templates[alt]
    body = Filler(bind, QuestionAtoms.of(q), []).fill(tmpl)
    if _FORMULA_SLOT.search(tmpl):
        body = _reprint_formula_fill(body)
    idx = lane.bind_lines.index(bind) if bind in lane.bind_lines else -1
    outcome = outcome_of(lane, guess) if guess is not None else VALUE_OUTCOME
    return Filled(body, outcome, bind, idx, 0, tmpl, alt=alt, variant=position if bind.alts else -1)


def _reprint_formula_fill(body: str) -> str:
    """v2.7: a formula slot fills its expression in parentheses, so that it
    keeps its meaning in any context (`not P or Q != R` would read otherwise);
    the canonical printer then drops the parentheses the context does not
    need. The template is canonical already (L21), so nothing else moves."""
    from olympiad_data.tool_records.canon_printer import canonical_python

    try:
        return canonical_python(body)
    except SyntaxError as exc:
        raise FillError("fill_error", f"the filled program does not parse: {exc}") from None


def _selected_bind(lane: Lane, q: str) -> BindLine:
    bind = select_bind(lane, q)
    if bind is None:
        raise FillError("unbound_template", "no `bind:` line selects this question")
    return bind


def fill_python(lane: Lane, q: str, guess: str | None = None, key: DrawKey | None = None) -> Filled:
    """The program the lane emits for `q`. Its outcome is the one the guess
    selects (a declared `type: <label> => label` outcome, else `(value)`), so
    a caller that types the output by `Filled.outcome` reads a label as a
    label (W-SMALL: 8.6 `no integer solutions` was read as the value type
    `record`, 37 `output_unreadable` rejects). The program itself does not
    depend on the outcome (§4.4: verdict-blind).

    v2.4 (K1): when the selected bind line lists program variants
    (`alt=1|2|3`), the draw key picks one (`DrawKey.variant`); without a key
    such a line is a fill error, never a default variant. A line with one
    alternative ignores the key."""
    bind = _selected_bind(lane, q)
    position = 0
    if bind.alts:
        if key is None:
            raise FillError("no_draw_key", f"the bind line {bind.text!r} lists program variants; the draw key (stage, lane, seed) picks one")
        position = key.variant(len(bind.alts))
    return _python_fill(lane, q, guess, bind, position)


def fill_variants(lane: Lane, q: str, guess: str | None = None) -> list:
    """Every body the lane can emit for `q` (v2.4, K1): one fill per program
    variant of the selected bind line, in listed order (one fill when the line
    lists one alternative, and for a Lean block). The linter checks every one
    of them on every admitted draw (L84, L85, L94) and accepts a record equal
    to any of them (L83)."""
    if lane.get("tool") != "python":
        return [fill_lean(lane, q, guess)]
    bind = _selected_bind(lane, q)
    return [_python_fill(lane, q, guess, bind, i) for i in range(len(bind.variants))]


def fill_lean(lane: Lane, q: str, guess: str) -> Filled:
    outcome = outcome_of(lane, guess)
    bind = select_bind(lane, q)
    if bind is None:
        raise FillError("unbound_template", "no `bind:` line selects this question")
    n_surf = surfaces(lane)
    if bind.surface >= n_surf:
        raise FillError("stale_binding", f"surface={bind.surface + 1} but the lane has {n_surf} surface(s)")
    templates = outcome_templates(lane, outcome)
    if not templates:
        raise FillError("no_template", f"outcome {outcome!r} has no signature template")
    tmpl = surface_template(templates, bind.surface) if len(templates) > 1 else templates[0]
    holes = derive_holes(lane, guess) if has_holes(lane, outcome) else []
    atoms = QuestionAtoms.of(q)
    fl = Filler(bind, atoms, holes, tool="lean")
    sig = fl.fill(tmpl)
    sig_holes = holes if outcome != CLAIM_OUTCOME else []
    match = match_template(tmpl, sig, sig_holes, question_numbers(q))
    if match is None:
        raise FillError("fill_error", "the filled signature does not match its own template")
    by_surface = lane.proofs().get(outcome)
    if not by_surface:
        raise FillError("no_proof", f"the lane has no `proof: {outcome} =>` lines")
    lines = by_surface.get(bind.surface) if bind.surface in by_surface else by_surface.get(None)
    if lines is None:
        raise FillError("no_proof", f"no `proof: {outcome}#{bind.surface + 1} =>` lines")
    tactics = ["  " + fl.fill(ln) for ln in lines]
    head = ["import Mathlib"]
    ol = open_line(sig + "\n" + "\n".join(tactics))
    if ol:
        head.append(ol)
    idx = lane.bind_lines.index(bind) if bind in lane.bind_lines else -1
    return Filled("\n".join(head + [sig] + tactics), outcome, bind, idx, bind.surface, tmpl, sig, holes, match)


def fill_record_body(lane: Lane, q: str, guess: str, key: DrawKey | None = None) -> Filled:
    """The body the lane block emits for a question and its guess. `key`
    picks the program variant of a bind line that lists several (v2.4)."""
    return fill_python(lane, q, guess, key) if lane.get("tool") == "python" else fill_lean(lane, q, guess)


# ================================================================ the theorems checked beside `t` (§5.3, §5.4)
#
# One source for the linter (exemplars, L56/L57/L86) and admission (emitted
# records): `u` pins a valued outcome's holes; `rK`/`rv…` refute every other
# outcome at the record's instance; `w` shows that hypotheses are satisfiable.
# A needed line the lane does not declare raises FillError with a reject code.

def split_binders(text: str) -> list:
    out, depth, cur = [], 0, ""
    for ch in text:
        if ch in "(⟨[{":
            depth += 1
        elif ch in ")⟩]}":
            depth -= 1
        if ch == " " and depth == 0:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


# Words a data binder's type may use (a sort, never a proposition). The list is
# every type head the family files bind data at (REVIEW-2 B-3 survey); a new
# sort is added here, never guessed from a binder's name.
SORT_WORDS = frozenset({
    "ℕ", "ℤ", "ℚ", "ℝ", "ℂ", "Fin", "Matrix", "Set", "Finset", "List", "Multiset", "ZMod", "Polynomial",
    "EuclideanSpace", "Orientation", "EuclideanGeometry.Sphere", "SimpleGraph", "Equiv.Perm",
})
_SORT_TOKEN = re.compile(r"\s+|[()→×]|#\d+|\d+|[^\s()→×]+")


def is_sort(typ: str, data_names: set) -> bool:
    """`typ` is built only from SORT_WORDS, numerals, `#k` slots, earlier data
    names, parentheses, `→` and `×`: the binder binds data, whatever its name.
    Anything else (a relation, a connective, a predicate head) is a
    proposition, so the binder is a hypothesis (REVIEW-2 B-3 a)."""
    for tok in _SORT_TOKEN.findall(typ):
        if tok.isspace() or tok in "()→×" or re.fullmatch(r"#\d+|\d+", tok):
            continue
        if tok not in SORT_WORDS and tok not in data_names:
            return False
    return True


def binder_groups(binders: str) -> tuple:
    """(data groups, hypothesis groups) of a signature's binder text. A group
    binds data when its type is a sort (`is_sort`) and it names no `_`;
    every other group is a hypothesis, whatever its names are (REVIEW-2 B-3:
    `(_ : x < 0)` was data under the v2.1 name rule `h<digits>`). `[Fact P]`
    is the hypothesis P; `{x : T}` is the data group `(x : T)`."""
    data, hyps = [], []
    data_names: set = set()
    for g in split_binders(binders):
        if g.startswith("[") and g.endswith("]"):
            inner = g[1:-1].strip()
            m = re.fullmatch(r"(?:\w+ : )?Fact (.+)", inner)
            if not m:
                raise TemplateError(f"instance binder {g!r}: a witness can state only `[Fact P]` instance binders")
            hyps.append(("_", m.group(1).strip("()") if m.group(1).startswith("(") and m.group(1).endswith(")") else m.group(1)))
            continue
        if not (g[0] in "({" and g[-1] in ")}") or " : " not in g:
            raise TemplateError(f"binder {g!r} is not `(names : T)`")
        inner = g[1:-1]
        names, typ = inner.split(" : ", 1)
        if "_" in names.split() or not is_sort(typ, data_names):
            hyps.extend((n, typ) for n in names.split())
        else:
            data.append(f"({inner})")
            data_names.update(names.split())
    return data, hyps


def needs_witness(sline: str) -> bool:
    """A statement whose binders carry a hypothesis can be vacuous: with
    unsatisfiable hypotheses it proves anything, the other label's statement
    included (STYLE §5.3, v2.1 bug 7). The one safe hypothesis is a single
    defining equation `x = e` of a data binder x, with x not in e. A second
    defining equation of the same x is a hypothesis (REVIEW-2 B-3 b:
    `(h1 : x = 99) (h2 : x = 0)` is contradictory)."""
    binders, _ = split_signature(sline)
    if not binders:
        return False
    data, hyps = binder_groups(binders)
    data_names = {n for g in data for n in g[1:-1].split(" : ", 1)[0].split()}
    defined: set = set()
    for _, typ in hyps:
        m = re.fullmatch(r"(\w+) = (.+)", typ)
        if (m and m.group(1) in data_names and m.group(1) not in defined
                and not re.search(rf"(?<![\w.]){re.escape(m.group(1))}(?![\w])", m.group(2))):
            defined.add(m.group(1))
            continue
        return True
    return False


def witness_theorem(sline: str, lines: list, slots: dict, holes: list) -> str:
    """`theorem w : ∃ <data binders>, <hypotheses> := by <witness>`."""
    binders, _ = split_signature(sline)
    data, hyps = binder_groups(binders)
    conj = " ∧ ".join(f"({t})" if " " in t else t for _, t in hyps)
    prop = f"∃ {' '.join(data)}, {conj}" if data else conj
    return "\n".join([f"theorem w : {prop} := by"] + ["  " + fill_proof(ln, slots, holes) for ln in lines])


def refutation(name: str, prop: str, lines: list, slots: dict, holes: list) -> str:
    return "\n".join([f"theorem {name} : ¬ ({prop}) := by"] + ["  " + fill_proof(ln, slots, holes) for ln in lines])


def closed(sig: str) -> str:
    binders, stmt = split_signature(sig)
    return f"∀ {binders}, {stmt}" if binders else stmt


# T-405 L-2: `a ≠ b` and `a ∉ s` are Mathlib's spellings of `¬ (a = b)` and
# `¬ (a ∈ s)` (`Ne`, `Not (Membership.mem …)`), DESIGN-GUIDE N-24 family.
_NEGATED_RELATION = {"=": "≠", "∈": "∉"}
# Depth-0 text beside a relation that keeps it from being the statement's
# principal connective: a binder, big operator, `fun` or low-precedence
# application scopes over it, or a connective or another relation stands
# beside it. Conservative: a statement this refuses keeps its refutation.
_NOT_PRINCIPAL = re.compile(r"[∀∃∑∏⋃⋂λ∧∨→↔¬,$<>≤≥≠∉∣∤⊆⊂⊊⊇⊃≡∈=]|\b(?:fun|if|then|else|let|match|have|show|by)\b")


def _depth0(stmt: str) -> str:
    """`stmt` with every bracketed group, brackets included, blanked; the
    positions are kept."""
    out, depth = [], 0
    for ch in stmt:
        if ch in "([{⟨":
            depth += 1
            out.append(" ")
        elif ch in ")]}⟩":
            depth -= 1
            out.append(" ")
        else:
            out.append(ch if depth == 0 else " ")
    return "".join(out)


def _flip_relation(stmt: str) -> str | None:
    """`stmt` with its principal `=` (or `∈`) turned into `≠` (or `∉`), or
    None when the statement's principal connective is not one of the two:
    exactly one of them at bracket depth 0 and nothing of `_NOT_PRINCIPAL`
    beside it (`∀ x, f x = 0` flips to `∀ x, f x ≠ 0`, which is not its
    negation, so it is refused)."""
    flat = _depth0(stmt)
    hits = [i for i, ch in enumerate(flat) if ch in _NEGATED_RELATION]
    if len(hits) != 1:
        return None
    i = hits[0]
    if stmt[i - 1:i] in {":", "=", "!", "<", ">"} or stmt[i + 1:i + 2] in {"=", ">"}:
        return None  # `:=`, `==`, `!=`, `<=`, `>=`, `=>`: not the relation
    if _NOT_PRINCIPAL.search(flat[:i] + " " + flat[i + 1:]):
        return None
    return stmt[:i] + _NEGATED_RELATION[stmt[i]] + stmt[i + 1:]


def negation_pair(a: str, b: str) -> bool:
    """True when the two statements, under the same binders, are `P` and
    `¬ P` (`¬ P`, `¬ (P)`, `¬P`), or `P` and `P` with its principal `=` / `∈`
    spelled `≠` / `∉` (T-405 L-2). Such a pair needs no refutation theorem:
    `t` refutes the other outcome."""
    ba, sa = split_signature(a)
    bb, sb = split_signature(b)
    if ba != bb:
        return False
    if sb in {f"¬ {sa}", f"¬ ({sa})", f"¬{sa}"} or sa in {f"¬ {sb}", f"¬ ({sb})", f"¬{sb}"}:
        return True
    return _flip_relation(sa) == sb or _flip_relation(sb) == sa


def uniqueness_part(lane: Lane, outcome: str, sline: str, match: Match, holes: list) -> str | None:
    """`u` (§5.4) and its hole-type check `ht` (REVIEW-2 B-2) for a record of
    a valued outcome (`(value)` or a pattern), or None for any other
    outcome."""
    if not has_holes(lane, outcome) or outcome == CLAIM_OUTCOME:
        return None
    types = outcome_hole_types(lane, outcome)
    if not lane.body.strip() or not types:
        raise FillError("no_uniqueness_proof", "a valued outcome needs `hole-type:` and the uniqueness proof after `---` (§5.4)")
    if len(types) != len(holes):
        raise FillError("hole_type_unsupported", f"hole-type lists {len(types)} type(s) for {len(holes)} hole(s)")
    names = [f"v{k}" for k in range(1, len(holes) + 1)]
    u = uniqueness_theorem(sline, match, holes, types, lane.body, match.slots)
    return u + "\n" + hole_type_theorem("ht", statement_at(sline, match, names), names, types)


def exclusivity_part(lane: Lane, outcome: str, surface: int, sline: str, match: Match, holes: list) -> tuple:
    """([theorem texts], [names]) that refute every other outcome of the
    lane's table at the record's instance (§5.3), plus `w` when the
    statement can be vacuous. Another plain label K gives `rK : ¬ K` (none for
    a `P` / `¬ P` pair); another valued outcome (`(value)` or a pattern) gives
    `rv… : ¬ ∃ v…, <its statement[v]>` and its hole-type check `htrv…`
    (REVIEW-2 B-2), the `(value)` outcome last."""
    fold = _fold
    table = {fold(k): v for k, v in lane.verdicts().items()}
    refutes = {(k if k == VALUE_OUTCOME else fold(k)): v for k, v in lane.refutes().items()}
    slots = match.slots
    own = outcome if outcome in (VALUE_OUTCOME, CLAIM_OUTCOME) else fold(outcome)
    own_t = surface_template(table[own], surface) if own in table else None
    witness = outcome == CLAIM_OUTCOME and needs_witness(sline)
    others = []  # (outcome, template, valued)
    for lab, ts in sorted(table.items()):
        if lab == own:
            continue
        tmpl = surface_template(ts, surface)
        if not is_pattern(lab) and own_t is not None and not is_pattern(own) and negation_pair(own_t, tmpl):
            witness = witness or needs_witness(sline)
            continue
        others.append((lab, tmpl, is_pattern(lab)))
    if lane.list("signature") and outcome not in (VALUE_OUTCOME, CLAIM_OUTCOME) and "value" in lane.kinds():
        others.append((VALUE_OUTCOME, surface_template(lane.list("signature"), surface), True))
    parts, names, nr, nv = [], [], 0, 0
    for lab, tmpl, valued in others:
        if lab not in refutes:
            raise FillError("no_refutation", f"outcome {lab!r} is not refuted at this record: the lane needs `refute: {lab} => <tactic>`")
        if valued:
            types = outcome_hole_types(lane, lab)
            vs = [f"v{k}" for k in range(1, len(types) + 1)]
            vsig = fill_template(tmpl, slots, vs)
            quant = " ".join(f"({v} : {t})" for v, t in zip(vs, types))
            nv += 1
            name = "rv" if nv == 1 else f"rv{nv}"
            parts.append(refutation(name, f"∃ {quant}, {closed(vsig)}", refutes[lab], slots, holes))
            names.append(name)
            name = f"ht{name}"  # the refuted outcome's holes are at their declared type (B-2)
            parts.append(hole_type_theorem(name, closed(vsig), vs, types))
        else:
            nr += 1
            name = f"r{nr}"
            parts.append(refutation(name, closed(fill_template(tmpl, slots, [])), refutes[lab], slots, holes))
        names.append(name)
    if witness:
        if not lane.witness():
            raise FillError("no_witness", "the signature carries hypotheses, so the statement can be vacuous: the lane needs `witness:` lines (§5.3)")
        parts.append(witness_theorem(sline, lane.witness(), slots, holes))
        names.append("w")
    return parts, names


def check_theorems(lane: Lane, outcome: str, surface: int, sline: str, match: Match, holes: list) -> tuple:
    """(extra Lean text, theorem names beginning with `t`) kernel-checked
    beside a Lean record: `u`, then the exclusivity theorems and `w`."""
    parts, names = [], ["t"]
    u = uniqueness_part(lane, outcome, sline, match, holes)
    if u:
        parts.append(u)
        names += ["u", "ht"]
    ex, ex_names = exclusivity_part(lane, outcome, surface, sline, match, holes)
    return "\n".join(parts + ex), tuple(names + ex_names)
