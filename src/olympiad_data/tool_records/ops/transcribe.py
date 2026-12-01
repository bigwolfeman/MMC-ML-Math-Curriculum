"""The question transcriber (Spec 03 §3.2; tasks T-221 to T-224).

`transcribe(question)` reads a question into typed, 1-based references. The op
compiler resolves the references of an `op:` line through it, so the question
is the only source of every value a compiled program holds:

    m1..  the `$...$` math spans, each parsed to a sympy value: an expression,
          an `Eq`, a relation, a chain, a congruence, a divisibility, a list
    n1..  the question numbers (`lane_spec.question_numbers`), exact, with the
          sign `lane_spec.QuestionAtoms.signed` reads; one exception, below
    v1..  the question letters (`lane_spec.question_letters`)
    d1..  the question structures (`lane_spec.question_structures`, STYLE v2.6)
    f1..  the question formulas (`lane_spec.question_formulas`, STYLE v2.7)
    e1..  the expressions the question writes in prose, outside every `$...$`
          span (W-READ; rules below). An addition: the m/n/v/d/f lists of a
          question are the same with or without this reader

Precision comes before coverage. A span that the text does not decide is not
guessed: it becomes a `Residue` with a named construct, and a reference to it
raises `Unreadable`. Every other span is verified when it is read
(`verify_span`): its Python print, run as Python, gives the same value; the
print is canonical; its numbers are the numbers the span writes; its letters
are the `vN` letters of the span. A span that fails a check is residue too.

Reading rules. The letter rules are the `lexpr` rules of the comparator
(STYLE v2.3, `comparator.dsl_to_lexpr`): juxtaposed operands multiply (`ri` is
r*i, `2πp` is 2*pi*p), every one-letter name is a symbol (`E` and `I`
included), a number right after a letter is refused (`x2`), `√x`/`√(...)` take
one operand, `^` takes the whole next number (`z^12` is z**12). The number
rules are STYLE §4.3: exact values only, a decimal keeps the question's digits
(`sympy.Rational('2.50')`, `Fraction('2.50')`), thousands commas fold. Added
for LaTeX and question notation, each rule decided by the text alone:

- `a/b` of two integer numerals written without spaces is one fraction
  (`2/4 ÷ 1/3` is (2/4)/(1/3); 3.5's DSL answer is 3/2), and a product
  written after it multiplies the fraction (`1/5x` is x/5: 6.2.1's DSL answer).
  Beside a power (`2/3^2`, `x^2/3`) the text does not say which binds first:
  residue. Any other division followed by a juxtaposed factor is residue:
  `(100t^3 + 990t)/10t` means a/(bc) in 6.4.1, where the lexpr rule reads
  (a/b)c.
- An integer written directly before `\\frac{p}{q}` of integer numerals is a
  mixed number (`10\\frac{2}{3}` is 10 + 2/3), and so is `a b/c` with one space.
- A comma between digit groups of three is a thousands separator
  (`9,425`, `\\log_{4}(1,024)`). Where the text also allows a list reading, the
  span is residue: a run next to a bare comma (`93,189` in `22,44,93,189`), or
  a lone number in parentheses standing as the whole span, a list item, a
  tuple item or a call argument (`(119,120)`).
- A comma number that is the whole argument list of `gcd(...)` or `lcm(...)`
  (also `\\gcd`, `\\operatorname{lcm}`), in prose or in a span, is two
  numbers: those functions take two or more arguments, so the one comma is
  the argument separator (16.12 `gcd(49,100)` is 49 and 100, as its
  `gcd(25,36)` draws are). `nN` then counts both, so from there on `nN` is one
  ahead of `lane_spec`'s `qN`; every `Number` carries its question offsets.
  Three or more comma groups (`gcd(12,345,678)`) or a group with a leading
  zero stay ambiguous: one of the commas may be a thousands mark.
- A letter before `(` is a call or a product, and the text cannot say which
  (`q(x) = ...` against 5.8.5's `h(l + k)`). Unless the caller declares the
  function letters (`functions=`), such a span is residue; a comma inside the
  parentheses makes it a call.
- A parenthesized pair `(a, b)` is a point or an open interval (65.4
  "Maximize ... on $(0,3)$" against 66.1 "the margin of $z=(0,−1)$"). It is
  an open interval when the span is the pair and the prose right before the
  span ends in the word `interval` ("the open interval $(4,10)$"); otherwise
  the lane declares it (`pairs="tuple"` or `"interval"`) or the span is
  residue `pair-or-interval`. A group of three or more items is a tuple. An
  open interval prints as `sympy.Interval.open(a, b)`.
- `\\max(a, b, ...)` and `\\min(...)` with two or more arguments are
  `sympy.Max`/`sympy.Min`. With one argument or none in parentheses
  (`\\max(−5x+8)` after "For $[−4,2]$", `\\min 1/(x−3)`, `\\arg\\max x^2`) the
  question asks for the extremum of the expression over a domain it states
  elsewhere, which `sympy.Max` of one value is not: the atom `Extremum`
  (`MathSpan.extremum` is `max`, `min`, `argmax` or `argmin`, `parts[0]` the
  objective; no single Python value). It is read only as the whole span, its
  operand running to the span's end; inside an expression (`\\max(x+1)^2`)
  it is residue `extremum-over-domain`.
- Sets (W-TR, T-608). A brace group holding a comma (`{−7,−6,2}`,
  `\\{0,1,2\\}`), or standing right after `=` (`D={4}`, as a structure does,
  STYLE v2.6), is a finite set, `sympy.FiniteSet` in question order; a
  thousands number inside one is residue `comma-run`. `[a, b]` is a closed
  interval (`sympy.Interval`) when the prose before a whole-pair span ends in
  `interval`, when it is the set of `x \\in [a, b]`, or when the lane
  declares `pairs="interval"` (every two-item group is an interval: `(a, b)`
  open, `[a, b]` closed); otherwise it is residue `pair-or-interval` (a list,
  a vector or a commutator is written the same way). `x \\in S` with S a set
  literal is a `Member` (`sympy.Contains`); `\\{z : c₁, c₂\\}` is a
  `SetBuilder` (the bound letter and the conditions, a comma between them is
  `and`; no single Python value). `D = S` names the set: the span's kind is
  the kind of S and `MathSpan.set_name` is `D`. A set, a membership or an
  extremum inside an expression (`[2,7]\\times[2,8]`) is residue
  `set-in-expression`; a congruence, divisibility or blank relation inside a
  list is residue `nested-relation`.
- `e` as the base of a power is Euler's number in 6.10.6 and a letter in the
  5.x formula stages. Unless the caller says (`euler=`), it is residue. `ℯ`
  (U+212F) is always Euler's number, `π` always pi. A lane that declares
  `euler=yes` reads every `e` as Euler's number (6.11.1 `$9e + 4e$`).
- `φ` is the golden ratio in 6.11.1 (`$14 × 13φ$`, the generator's
  `("φ", "phi")` constant) and a formula name or an angle elsewhere (band 34
  `φ = p ∧ q`). It is a letter unless the lane declares `golden=yes`; then it
  is `sympy.GoldenRatio`. `ω` stays a letter: the 6.11.1 generator names it
  `omega` and gives it no value, so the question's `24ω` is linear in a
  symbol (W-56, 2026-10-01).
- `i` is a letter (`ri` is r*i): 26.19 writes `55 + 40i over i = 0, 1, …`, the
  form of a complex number with `i` an index. A lane that declares
  `imaginary=yes` reads every `i` as the imaginary unit, `sympy.I` (49.1
  `z=−4+3i`, W-READ2); `imaginary=no` and no declaration keep the letter.
- A `\\log` without a base, a subscript, an ellipsis, `⁻¹`, `\\text{}`, `\\to`,
  `±`, an escaped brace that holds neither a set-builder nor a finite set
  (`\\{3x+3y=5\\}`, residue `set-brace`), a colon outside a set-builder, the
  projection `\\Pi_D(z)` (66.5), and every unknown command or character are
  residue.

Prose expressions (`eN`, W-READ). Band 36 writes its data in prose
(`Inputs: p(x)=-8x^2 - 6x - 1.`), so no `mN` span holds it, and `nN` keeps a
unary minus only (`- 6x` reads 6). The prose reader reads an expression only
where a head the text writes starts it and the text ends it:

- Heads, outside every `$...$` span. A function definition `p(x)=` (one
  letter, its one-letter variable in parentheses, `=`, no letter, digit, `\\`
  or prime directly before the name): `head` is `function`, `name` `p`,
  `variable` `x`. A value `x0=3`, `h=-1`, `ε=1/5` (one letter and optional
  digits, then `=`): `head` is `value`, `name` `x0`. A definite integral
  `∫_{a}^{b} (e) dx` written whole (both braced bounds, the parenthesized
  integrand, `d` and one letter): `head` is `integral`, `variable` `x`,
  `bounds` the two bounds read as expressions. A value whose text starts with
  a bracket (`L=[a,c]`, `S={1,2}`: a `dN` structure) or a formula
  (`φ=P&Q`: an `fN` formula) is no prose expression, and neither is a
  near miss of a head (`∫p dx`, `p′(x)`, `a_n=`), so no `eN` number moves
  with the question's wording.
- A sequence `a_n=` (one letter, `_`, its one-letter index, `=`; nothing
  of `\\w`, `\\`, or a prime directly before the name), read only when the
  lane declares `prose=sequence` (W-READ2, 52.2 `a_n=(3n+4)/(2n+2)`): `head`
  is `sequence`, `name` `a`, `variable` `n`. The text decides the head, but
  undeclared it would insert an atom before a lane's existing `eN` (36.10
  writes `a_n=n/(n+1), c=3/6`, whose `c` is `e1` today), so it is opt-in. A
  braced index (`a_{n}=`) or a sequence whose name is its index is no head
  or residue `prose-head`.
- A bare expression, read only when the lane declares `prose=bare` (W-READ2,
  44.6 `Given x²+(−4)x+(3).`): no head names it, so the text alone does not
  say where it starts (`a x²` may be an article and a power); the lane
  declares that its question writes one. Its head is a letter directly
  followed by a power (a superscript digit or `^`) with nothing of `\\w`,
  `\\`, a prime, `^`, `_` or `(` directly before it: `head` is `bare`, `name`
  "", `variable` that letter. Undeclared, `x²` written in prose is no head
  (141 stages of bands 2-84 write one).
- A function's domain. A function run that ends in `on [a,b]` (`f(t)=−3t+(4)
  on [0,1].`, 45.4; W-READ2) is the function on the closed interval
  [a, b]: the expression ends before ` on`, and `domain` holds a and b.
  Only a run whose two ends are closed expressions is split; any other run
  is left as it was (`on [a,4]`, or `... on [lo,hi] for c=-1` after the
  `]`, stay residue `prose-word`), so the rule reads only runs that were
  residue before.
- The end. The expression runs from the head to the first `,` or `;` outside
  brackets, a `.` not followed by a digit, a `?`, a line end, a bracket that
  closes one opened before the head, or the end of the question. A comma or
  semicolon followed by a character other than a space or the end (`1,000x`,
  `2,3`) and a `$` inside the run leave the end undecided: residue
  `prose-end`.
- The text between is read by the `mN` parser and passes `verify_span`, so
  a binary minus is a subtraction (`- 6x` is −6x), an unwritten coefficient
  1 is read (`- x`), and a double sign reads as written (`x^2−-11x` is
  x² − (−11x)). Then, as residue: a run of two or more letters
  (`prose-word`: prose writes words, and a product the text does not mark
  is no reading of `7 dollars`); a letter other than the head's variable, or
  any letter of a value (`prose-letter`: a lone `a` or `I` in prose may be a
  word; an `i` the lane declares the imaginary unit is no letter); a relation, list or set (`prose-not-expression`); an empty run
  (`prose-empty`); an integral bound that is not a closed expression
  (`prose-bound`); a function whose name is its variable (`prose-head`).
- The atom is a `ProseSpan`, a `MathSpan` of the expression (kind `Expr`)
  with `head`, `name`, `variable` and `bounds`. Its letters are not
  `question_letters` (those read `$...$` spans only and do not change); the
  op compiler declares a referenced `eN` atom's letters itself
  (`compile.prose_template`).

`python(style)` prints a value as Python source in the canonical print
(STYLE §4.1, `canon_printer.CanonPrinter`), with every operand in the
question's order. Style `sympy` uses sympy numbers (`sympy.Rational(2, 4)`,
`sympy.Rational('2.8')`); style `fraction` uses `int` and `Fraction`, for a
program without sympy, and refuses a span with a letter, a root or a log.

Command line (T-222, the round-trip gate):

    ./.venv/bin/python -m olympiad_data.tool_records.ops.transcribe gate \\
        --bands 2-6 --stages 14.3,34.3,35.1,35.3,35.11,38.3 --seeds 1-400 \\
        --out ignored/spec03/transcribe_gate
"""
from __future__ import annotations

import ast
import dataclasses
import re
from dataclasses import dataclass
from fractions import Fraction

from olympiad_data.core.text_norm import fold_dashes
from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.canon_printer import CanonPrinter


def _sympy():
    import sympy

    return sympy


# ---------------------------------------------------------------- errors


class Unreadable(Exception):
    """The text does not decide the value: `construct` names the notation
    (the residue key of transcriber-residue.md), `detail` says where."""

    def __init__(self, construct: str, detail: str = "") -> None:
        super().__init__(f"{construct}: {detail}" if detail else construct)
        self.construct = construct
        self.detail = detail


class UnknownReference(LookupError):
    """A reference names no atom of the question (`m3` of a two-span question)."""


class StyleError(ValueError):
    """The span has no print in the asked style (`fraction` over a letter or a root)."""


class NoPythonValue(TypeError):
    """The span kind has parts but no single Python value (a congruence, a
    divisibility, a blank relation): read its `parts`."""


# ---------------------------------------------------------------- tokens

# The letter class and π rule of the `vN` reader (STYLE v2.3), imported so the
# two cannot drift; `verify_span` also compares the letters read with
# `question_letters` on every span.
_LETTER = LS._LETTER
_NOT_LETTERS = LS.NOT_LETTERS
_THOUSANDS = re.compile(r"[0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]+)?(?![0-9])")
_PLAIN_NUMBER = re.compile(r"[0-9]+(?:\.[0-9]+)?")
_ASCII_DIGITS = frozenset("0123456789")
_SUPERSCRIPT = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}
_SUBSCRIPT_DIGITS = frozenset("₀₁₂₃₄₅₆₇₈₉")
_WORDS = frozenset({"or", "and", "mod"})
# `\{z :` (66.1 `D=\{z:4x+4y\le9\}`, 66.6 `\{x:x\ge1,x\le5\}`): the head of a set-builder, its bound letter and colon.
# A colon anywhere else stays residue `colon`.
_SET_BUILDER_HEAD = re.compile(r"\\\{\s*([A-Za-z])\s*:")

# command -> (token kind, value); a command in _RESIDUE_COMMANDS is a named residue
_COMMANDS = {
    "frac": ("frac", ""), "sqrt": ("sqrt", ""), "log": ("log", ""), "ln": ("ln", ""),
    "times": ("op", "*"), "cdot": ("op", "*"), "div": ("op", "/"),
    "mod": ("mod", ""), "bmod": ("mod", ""), "pmod": ("pmod", ""), "equiv": ("equiv", ""), "mid": ("mid", ""),
    "le": ("rel", "<="), "leq": ("rel", "<="), "ge": ("rel", ">="), "geq": ("rel", ">="),
    "lt": ("rel", "<"), "gt": ("rel", ">"), "ne": ("rel", "!="), "neq": ("rel", "!="),
    "pi": ("const", "pi"), "max": ("minmax", "Max"), "min": ("minmax", "Min"), "arg": ("arg", ""),
    "in": ("in", ""),
}
_RESIDUE_COMMANDS = {
    "to": "function-signature", "text": "text-group", "mathrm": "text-group", "operatorname": "text-group",
    "mbox": "text-group", "pm": "plus-minus", "mp": "plus-minus", "infty": "infinity",
}
# one character -> (token kind, value)
_CHARS = {
    "+": ("op", "+"), "-": ("op", "-"), "*": ("op", "*"), "×": ("op", "*"), "·": ("op", "*"),
    "/": ("op", "/"), "÷": ("op", "/"), "^": ("op", "^"),
    "=": ("rel", "="), "≤": ("rel", "<="), "≥": ("rel", ">="), "≠": ("rel", "!="),
    "(": ("lpar", ""), ")": ("rpar", ""), "{": ("lbrace", ""), "}": ("rbrace", ""),
    "[": ("lbrack", ""), "]": ("rbrack", ""), "|": ("bar", ""), ",": ("comma", ""), ";": ("semi", ""),
    "?": ("qmark", ""), "%": ("pct", ""), "→": ("arrow", ""), "≡": ("equiv", ""), "∣": ("mid", ""),
    "_": ("sub", ""), "√": ("sqrtg", ""), "∛": ("cbrtg", ""), "π": ("const", "pi"), "ℯ": ("const", "E"),
}
_RESIDUE_CHARS = {
    "…": "ellipsis", "⁻": "superscript-minus", "±": "plus-minus", ":": "colon", "!": "factorial",
    "'": "prime", "∞": "infinity",
}


@dataclass(frozen=True)
class Tok:
    kind: str
    val: str  # the normalized value: digits of a number, a letter, an operator, a relation
    pos: int  # offset in the folded span text
    space: bool  # whitespace directly before the token
    comma: bool = False  # a number written with thousands commas


def tokenize(text: str) -> list:
    """The tokens of one span (the text between `$` signs). Raises Unreadable."""
    s = fold_dashes(text)
    out, i, n, space = [], 0, len(s), False
    while i < n:
        ch = s[i]
        if ch.isspace():
            space, i = True, i + 1
            continue
        if ch == "\\":
            m = re.match(r"\\([A-Za-z]+)", s[i:])
            if m:
                name = m.group(1)
                if name == "Pi" and s[i + m.end(): i + m.end() + 1] == "_":
                    raise Unreadable("projection-operator", f"\\Pi_ at {i}: the projection onto a set (66.5)")
                if name in _COMMANDS:
                    kind, val = _COMMANDS[name]
                    out.append(Tok(kind, val, i, space))
                elif name in _RESIDUE_COMMANDS:
                    raise Unreadable(_RESIDUE_COMMANDS[name], f"\\{name} at {i}")
                else:
                    raise Unreadable("unknown-command", f"\\{name}")
                i += m.end()
            else:
                nxt = s[i + 1: i + 2]
                if nxt in "+-":
                    out.append(Tok("op", nxt, i, space))
                elif nxt == "{":
                    out.append(Tok("lsetb", "", i, space))
                    head = _SET_BUILDER_HEAD.match(s, i)
                    if head:  # `\{z : ...`: the bound letter and the colon of a set-builder
                        out.append(Tok("let", head.group(1), head.start(1), False))
                        out.append(Tok("colon", ":", head.end() - 1, False))
                        i, space = head.end(), False
                        continue
                elif nxt == "}":
                    out.append(Tok("rsetb", "", i, space))
                else:
                    raise Unreadable("unknown-command", f"\\{nxt}")
                i += 2
            space = False
            continue
        if ch in "0123456789":  # ASCII only: `²`.isdigit() is True
            m = _THOUSANDS.match(s, i)
            if m:
                if s[m.end(): m.end() + 1] == "," and s[m.end() + 1: m.end() + 2] in _ASCII_DIGITS \
                        or (i >= 2 and s[i - 1] == "," and s[i - 2] in _ASCII_DIGITS):
                    raise Unreadable("comma-run", f"{m.group(0)!r} beside a bare comma")
                digits = m.group(0).replace(",", "")
                out.append(Tok("num", digits, i, space, comma=True))
                i, space = m.end(), False
                continue
            else:
                m = _PLAIN_NUMBER.match(s, i)
                digits = m.group(0)
                if len(digits.split(".")[0]) > 1 and digits[0] == "0":
                    raise Unreadable("leading-zero", digits)
            out.append(Tok("num", digits, i, space))
            i, space = m.end(), False
            continue
        if ch == "." and s.startswith("...", i):
            raise Unreadable("ellipsis", f"at {i}")
        if ch in _SUPERSCRIPT:
            j = i
            while j < n and s[j] in _SUPERSCRIPT:
                j += 1
            out.append(Tok("sup", "".join(_SUPERSCRIPT[c] for c in s[i:j]), i, space))
            i, space = j, False
            continue
        if ch in _SUBSCRIPT_DIGITS:
            raise Unreadable("subscript", f"{ch!r} at {i}")
        if _LETTER.fullmatch(ch) and ch not in _NOT_LETTERS:
            m = re.match(r"[A-Za-z]+", s[i:])
            word = m.group(0) if m else ""
            before = s[i - 1: i]
            after = s[i + len(word): i + len(word) + 1]
            if word in _WORDS and (not before or before.isspace()) and (not after or after.isspace()):
                out.append(Tok("word", word, i, space))
                i += len(word)
            else:
                out.append(Tok("let", ch, i, space))
                i += 1
            space = False
            continue
        if ch in "<>" and s[i + 1: i + 2] == "=":
            out.append(Tok("rel", ch + "=", i, space))
            i, space = i + 2, False
            continue
        if ch == "=" and s[i + 1: i + 2] == "=":  # `10 == 14` (2.20): the equality test
            out.append(Tok("rel", "=", i, space))
            i, space = i + 2, False
            continue
        if ch == "!" and s[i + 1: i + 2] == "=":
            out.append(Tok("rel", "!=", i, space))
            i, space = i + 2, False
            continue
        if ch in "<>":
            out.append(Tok("rel", ch, i, space))
            i, space = i + 1, False
            continue
        if ch in _CHARS:
            kind, val = _CHARS[ch]
            out.append(Tok(kind, val or ch, i, space))
            i, space = i + 1, False
            continue
        raise Unreadable(_RESIDUE_CHARS.get(ch, "unknown-char"), f"{ch!r} at {i}")
    return out


# ---------------------------------------------------------------- the parse tree


@dataclass(frozen=True)
class Node:
    """One node of a span's parse tree.

    kind      args                         text
    int, dec  ()                           the digits (`1476`, `2931.8`)
    sym       ()                           the letter
    fn        ()                           a declared function letter used alone
    const     ()                           `pi` or `E`
    neg, pos, pct, sqrt, cbrt, ln, abs, convert   (a,)
    add, sub, mul, div, mod, pow, root, log, divides, blank, reduce   (a, b)
    mixed     (whole, num, den)            integer nodes
    call      args                         the function letter
    minmax    args (two or more)           `Max` or `Min`
    extremum  (objective,)                 `max`, `min`, `argmax`, `argmin`
    interval  (a, b)                       `closed`, or empty: an open interval
    finiteset items
    member    (element, set)
    setbuilder (bound letter, condition)
    setdef    (name, set)                  `D = S`
    tuple, list, or, and   items
    piecewise ((expr, cond) pairs as `piece` nodes)
    rel       (a, b)                       `=`, `!=`, `<`, `<=`, `>`, `>=`
    chain     operands                     the relations, space-joined
    cong      (a, b) or (a, b, modulus)
    `paren` marks a lone thousands number written in parentheses (`(1,331)`).
    """

    kind: str
    args: tuple = ()
    text: str = ""
    paren: bool = False


_OPERAND_START = frozenset({"num", "let", "const", "lpar", "lbrace", "frac", "sqrt", "sqrtg", "cbrtg", "log", "ln", "minmax",
                            "arg"})
_REL_FUNCS = {"=": "Eq", "!=": "Ne", "<": "Lt", "<=": "Le", ">": "Gt", ">=": "Ge"}


class _Parser:
    """Recursive descent over the tokens of one span. Precedence, loosest
    first: list `,` / logic `or` `and` / relation, chain, `≡`, `∣`, `?` /
    `+ -` / `* / ÷ mod` and juxtaposition / unary sign / `^` (right) /
    superscript, `%` / primary."""

    def __init__(self, toks: list, decl: "Declarations", interval_cue: bool = False) -> None:
        self.toks, self.i = toks, 0
        self.functions = decl.functions  # None: undeclared; a frozenset: the function letters; ALL_CALLS
        self.euler = decl.euler  # None: `e` as a power base is residue; True: Euler's number; False: a letter
        self.golden = decl.golden  # True: `φ` is the golden ratio; None or False: a letter
        self.imaginary = decl.imaginary  # True: `i` is the imaginary unit; None or False: a letter
        self.divisor_product = decl.divisor_product  # None: `a/bc` is residue; True: a/(bc); False: (a/b)c
        self.pairs = decl.pairs  # None: a pair `(a, b)` is residue; "tuple" or "interval"
        self.interval_cue = interval_cue  # the prose right before the span ends in the word `interval`
        self.abs_depth = 0
        self.whole_group = False  # the span is one parenthesized group (set by `span`)
        self.superscripts: list = []  # numbers written as superscript digits (question-stated)
        self.constants: list = []  # numbers a construct adds (`%` -> 100)
        self.letters: list = []  # the letters read, in token order (symbols, function letters, euler `e`)
        self.symbols: list = []  # symbol names in first-use order
        self.called: list = []  # function letters in first-use order
        self.applied: set = set()  # the declarations that decided a reading (`functions`, `euler`, `golden`, `imaginary`, `divisor_product`, `pairs`)

    # -- token access
    def peek(self, k: int = 0):
        j = self.i + k
        return self.toks[j] if j < len(self.toks) else None

    def at(self, kind: str, val: str | None = None, k: int = 0) -> bool:
        t = self.peek(k)
        return t is not None and t.kind == kind and (val is None or t.val == val)

    def take(self, kind: str, val: str | None = None) -> Tok:
        t = self.peek()
        if t is None or t.kind != kind or (val is not None and t.val != val):
            want = f"{kind} {val}" if val else kind
            got = f"{t.kind} {t.val!r} at {t.pos}" if t else "the end"
            raise Unreadable("syntax", f"expected {want}, found {got}")
        self.i += 1
        return t

    # -- span
    def span(self) -> Node:
        if not self.toks:
            raise Unreadable("empty-span")
        convert = self.toks[-1].kind == "arrow"
        if convert:
            self.toks = self.toks[:-1]
        if any(t.kind == "arrow" for t in self.toks):
            raise Unreadable("arrow", "an arrow inside the span")
        if sum(t.kind == "bar" for t in self.toks) > 2:
            raise Unreadable("nested-abs", "more than one pair of bars")
        self.whole_group = bool(self.toks) and self.toks[0].kind == "lpar" \
            and self._matching(0, "lpar", "rpar") == len(self.toks) - 1
        items = [self.logic()]
        while self.at("comma"):
            self.i += 1
            items.append(self.logic())
        if self.peek() is not None:
            t = self.peek()
            raise Unreadable("syntax", f"unexpected {t.kind} {t.val!r} at {t.pos}")
        for it in items:
            _no_paren_thousands(it)
            _no_bare_function(it, top=True)
        root = items[0] if len(items) == 1 else Node("list", tuple(items))
        _placement(root)
        if convert:
            if root.kind in {"rel", "chain", "cong", "divides", "blank", "list", "or", "and", "member", "setdef",
                             "extremum"} | _SET_KINDS:
                raise Unreadable("arrow", "an arrow after a relation, a set or an extremum")
            root = Node("convert", (root,))
        return root

    # -- logic and relations
    def logic(self) -> Node:
        first = self.relation()
        items, word = [first], None
        while self.at("word", "or") or self.at("word", "and"):
            w = self.take("word").val
            if word is not None and w != word:
                raise Unreadable("logic-mix", "`or` and `and` in one span")
            word = w
            items.append(self.relation())
        if word is None:
            return first
        for it in items:
            if it.kind not in {"rel", "chain"}:
                raise Unreadable("syntax", f"`{word}` joins a {it.kind}, not a relation")
        return Node(word, tuple(items))

    def relation(self) -> Node:
        a = self.expr()
        if self.at("in"):  # `x \in S`: S is a set literal (65.2 `x\in{−6,3,4}`)
            self.i += 1
            return Node("member", (a, self.set_operand()))
        if self.at("qmark"):
            self.i += 1
            return Node("blank", (a, self.expr()))
        if self.at("equiv"):
            self.i += 1
            b = self.expr(stop_mod=True)
            m = self.modulus()
            return Node("cong", (a, b) if m is None else (a, b, m))
        if self.at("mid"):
            self.i += 1
            return Node("divides", (a, self.expr()))
        if self.at("pmod"):
            return Node("reduce", (a, self.modulus()))
        operands, ops = [a], []
        while self.at("rel"):
            ops.append(self.take("rel").val)
            operands.append(self.expr())
        if not ops:
            return a
        if ops[0] == "=" and operands[0].kind == "const":
            raise Unreadable("constant-assigned", f"{operands[0].text} = ... assigns a value to a constant")
        if ops == ["="] and operands[0].kind == "sym" and operands[1].kind in _SET_KINDS:
            return Node("setdef", (operands[0], operands[1]))  # `D={1,2,3}`, `D=\{z:...\}`: the set D names
        if len(ops) == 1:
            return Node("rel", (operands[0], operands[1]), ops[0])
        return Node("chain", tuple(operands), " ".join(ops))

    def modulus(self) -> Node | None:
        """The modulus after a congruence: `\\pmod{m}`, `\\pmod m`, `\\mod m`,
        `mod m`, `(mod m)`, `(\\mod m)`; None when the span states none."""
        if self.at("pmod"):
            self.i += 1
            if self.at("lbrace"):
                self.i += 1
                m = self.expr()
                self.take("rbrace")
                return m
            return self.unary()
        if self.at("mod") or self.at("word", "mod"):
            self.i += 1
            return self.unary()
        if self.at("lpar") and (self.at("mod", k=1) or self.at("word", "mod", k=1)):
            self.i += 2
            m = self.expr()
            self.take("rpar")
            return m
        return None

    # -- arithmetic
    def expr(self, stop_mod: bool = False) -> Node:
        node = self.term(stop_mod)
        while self.at("op", "+") or self.at("op", "-"):
            op = self.take("op").val
            rhs = self.term(stop_mod)
            node = Node("add" if op == "+" else "sub", (node, rhs))
        return node

    def term(self, stop_mod: bool) -> Node:
        node = self.unary()
        while True:
            t = self.peek()
            if t is None:
                return node
            if t.kind == "op" and t.val in "*/":
                self.i += 1
                rhs = self.unary()
                if t.val == "/" and self._juxtaposition_next():
                    if self.divisor_product is None:
                        raise Unreadable("division-juxtaposition",
                                         "a/bc: a/(bc) (6.4.1) or (a/b)c (the lexpr rule); the text does not say")
                    self.applied.add("divisor_product")
                    while self.divisor_product and self._juxtaposition_next():  # a/(bc): the product is the divisor
                        self._check_juxtaposition()
                        rhs = Node("mul", (rhs, self.power()))
                node = Node("mul" if t.val == "*" else "div", (node, rhs))
            elif (t.kind == "mod" or (t.kind == "word" and t.val == "mod")) and not stop_mod:
                self.i += 1
                node = Node("mod", (node, self.unary()))
            elif t.kind in _OPERAND_START or (t.kind == "bar" and self.abs_depth == 0):
                self._check_juxtaposition()
                node = Node("mul", (node, self.power()))
            else:
                return node

    def _check_juxtaposition(self) -> None:
        """The lexpr refusals at a juxtaposition: a number right after a
        letter (`x2`) and two numbers in a row (`2 3`)."""
        prev, t = self.toks[self.i - 1], self.peek()
        if prev.kind == "let" and t.kind == "num":
            raise Unreadable("number-after-letter", f"{prev.val}{t.val}: a subscript or a product")
        if prev.kind == "num" and t.kind == "num":
            raise Unreadable("number-after-number", f"{prev.val} {t.val}")

    def _juxtaposition_next(self) -> bool:
        t = self.peek()
        return t is not None and (t.kind in _OPERAND_START or (t.kind == "bar" and self.abs_depth == 0))

    def unary(self) -> Node:
        if self.at("op", "-"):
            self.i += 1
            return Node("neg", (self.unary(),))
        if self.at("op", "+"):
            self.i += 1
            return Node("pos", (self.unary(),))
        return self.power()

    def power(self) -> Node:
        base = self.postfix()
        if self.at("op", "^"):
            self.i += 1
            if base.kind == "div" and base.text == "numeral":
                raise Unreadable("numeral-fraction-power", "a numeral fraction as a power base")
            return self._letter_power_paren(Node("pow", (base, self.exponent())))
        return self._letter_power_paren(base)

    def _letter_power_paren(self, node: Node) -> Node:
        """`f^{-1}(2)`, `x²(x + 1)`: a power of a letter written before `(`
        is a product, an inverse function or a power of a function, and the
        text does not say which unless the lane declares its function letters."""
        if node.kind == "pow" and node.args[0].kind in {"sym", "fn"} and self.at("lpar"):
            name = node.args[0].text
            if self.functions is None:
                raise Unreadable("letter-call", f"{name}^k(...): a product or a function power")
            if node.args[0].kind == "fn" or self.functions == ALL_CALLS:
                raise Unreadable("function-power", f"{name}^k(...): an inverse or a power of a function")
        return node

    def exponent(self) -> Node:
        t = self.peek()
        if t is None:
            raise Unreadable("syntax", "`^` at the end")
        if t.kind == "op" and t.val in "+-":
            self.i += 1
            inner = self.exponent_atom()
            node = Node("neg", (inner,)) if t.val == "-" else Node("pos", (inner,))
        else:
            node = self.exponent_atom()
        if self.at("op", "^"):
            self.i += 1
            return Node("pow", (node, self.exponent()))
        return node

    def exponent_atom(self) -> Node:
        t = self.peek()
        if t is None:
            raise Unreadable("syntax", "`^` at the end")
        if t.kind == "lbrace":
            self.i += 1
            node = self.expr()
            self.take("rbrace")
            return node
        if t.kind == "lpar":
            return self.group()
        if t.kind == "num":
            self.i += 1
            if self.at("op", "/") and not self.peek().space and self.at("num", k=1):
                raise Unreadable("numeral-fraction-power", f"^{t.val}/{self.peek(1).val}")
            return _number(t.val)
        if t.kind == "let":
            return self.letter(self.take("let"))
        if t.kind == "const":
            self.i += 1
            return Node("const", (), t.val)
        raise Unreadable("syntax", f"exponent starts with {t.kind} {t.val!r}")

    def postfix(self) -> Node:
        node = self.primary()
        while True:
            if self.at("sub"):
                raise Unreadable("subscript", f"`_` at {self.peek().pos}")
            if self.at("sup"):
                digits = self.take("sup").val
                self.superscripts.append(digits)
                node = Node("pow", (node, _number(digits)))
            elif self.at("pct"):
                self.i += 1
                if node.kind not in {"int", "dec"}:
                    raise Unreadable("percent", "`%` after a non-numeral")
                self.constants.append("100")
                node = Node("pct", (node,))
            else:
                return node

    # -- primaries
    def primary(self) -> Node:
        t = self.peek()
        if t is None:
            raise Unreadable("syntax", "an operand is missing at the end")
        k = t.kind
        if k == "num":
            return self.numeral()
        if k == "let":
            self.i += 1
            if t.val == "e" and self.euler is None and (self.at("op", "^") or self.at("sup")):
                raise Unreadable("e-power", "`e` as a power base: Euler's number or a letter")
            if t.val == "e" and self.euler is False and (self.at("op", "^") or self.at("sup")):
                self.applied.add("euler")
            if self.at("lpar"):
                return self.letter_paren(t)
            return self.letter(t)
        if k == "const":
            self.i += 1
            return Node("const", (), t.val)
        if k == "lpar":
            return self.group()
        if k == "lbrace":
            return self.brace()
        if k == "bar":
            self.i += 1
            self.abs_depth += 1
            inner = self.expr()
            self.take("bar")
            self.abs_depth -= 1
            return Node("abs", (inner,))
        if k == "frac":
            self.i += 1
            return Node("div", self.frac_args())
        if k == "sqrt":
            self.i += 1
            index = None
            if self.at("lbrack"):
                self.i += 1
                index = self.take("num")
                if "." in index.val:
                    raise Unreadable("root-index", index.val)
                self.take("rbrack")
            if not self.at("lbrace"):
                raise Unreadable("sqrt-operand", "\\sqrt without a braced argument")
            arg = self.braced()
            return Node("sqrt", (arg,)) if index is None else Node("root", (arg, _number(index.val)))
        if k in {"sqrtg", "cbrtg"}:
            self.i += 1
            nxt = self.peek()
            if nxt is None or nxt.kind not in {"lpar", "num", "let"}:
                raise Unreadable("sqrt-operand", "√ takes a number, a letter or a parenthesis")
            if nxt.kind == "lpar":
                arg = self.group()
            elif nxt.kind == "num":
                self.i += 1
                arg = _number(nxt.val)
            else:
                arg = self.letter(self.take("let"))
            return Node("sqrt" if k == "sqrtg" else "cbrt", (arg,))
        if k == "log":
            self.i += 1
            if not self.at("sub"):
                raise Unreadable("log-no-base", "\\log without a base: 10 or e")
            self.i += 1
            if self.at("lbrace"):
                base = self.braced()
            elif self.at("num"):
                base = _number(self.take("num").val)
            elif self.at("let"):
                base = self.letter(self.take("let"))
            else:
                raise Unreadable("syntax", "\\log_ without a base")
            return Node("log", (self.log_argument(), base))
        if k == "ln":
            self.i += 1
            return Node("ln", (self.log_argument(),))
        if k in {"minmax", "arg"}:
            return self.minmax()
        if k == "lsetb":
            return self.escaped_set()
        if k == "lbrack":
            return self.bracket(member=False)
        if k == "sub":
            raise Unreadable("subscript", f"`_` at {t.pos}")
        if k == "word":  # `or = N` (5.8.2): the word `or`, or the product o·r; the text does not say
            raise Unreadable("word-or-letters", f"{t.val!r} where an operand stands")
        raise Unreadable("syntax", f"unexpected {k} {t.val!r} at {t.pos}")

    def numeral(self) -> Node:
        t = self.take("num")
        node = _number(t.val)
        if node.kind != "int":
            return node
        nxt = self.peek()
        if nxt is not None and nxt.kind == "frac" and not nxt.space:
            self.i += 1
            num, den = self.frac_args()
            if num.kind != "int" or den.kind != "int":
                raise Unreadable("number-before-frac", f"{t.val}\\frac with a non-numeral part")
            return Node("mixed", (node, num, den))
        if self.at("op", "/") and not self.peek().space and self.at("num", k=1) and not self.peek(1).space:
            den = _number(self.peek(1).val)
            if den.kind == "int":
                self.i += 2
                return Node("div", (node, den), "numeral")
        if (nxt is not None and nxt.kind == "num" and nxt.space and _number(nxt.val).kind == "int"
                and self.at("op", "/", k=2) and not self.peek(2).space
                and self.at("num", k=3) and not self.peek(3).space):
            num, den = _number(nxt.val), _number(self.peek(3).val)
            if den.kind == "int":
                self.i += 3
                return Node("mixed", (node, num, den))
        return node

    def frac_args(self) -> tuple:
        if not self.at("lbrace"):
            raise Unreadable("frac-argument", "\\frac without braced arguments")
        num = self.braced()
        if not self.at("lbrace"):
            raise Unreadable("frac-argument", "\\frac without a braced denominator")
        return num, self.braced()

    def braced(self) -> Node:
        self.take("lbrace")
        node = self.expr()
        self.take("rbrace")
        return node

    def log_argument(self) -> Node:
        t = self.peek()
        if t is None:
            raise Unreadable("syntax", "a log without an argument")
        if t.kind == "lpar":
            arg = self.group()
        elif t.kind == "lbrace":
            arg = self.braced()
        elif t.kind == "frac":
            self.i += 1
            arg = Node("div", self.frac_args())
        elif t.kind == "sqrt":
            arg = self.primary()
        elif t.kind == "num":
            self.i += 1
            if self.at("op", "/") and not self.peek().space:
                raise Unreadable("log-argument", f"\\log of {t.val}/...: the text does not bound the argument")
            arg = _number(t.val)
        elif t.kind == "let":
            arg = self.letter(self.take("let"))
        elif t.kind == "const":
            self.i += 1
            arg = Node("const", (), t.val)
        else:
            raise Unreadable("log-argument", f"a log of {t.kind} {t.val!r}")
        if self.at("op", "^") or self.at("sup"):
            raise Unreadable("log-arg-power", "the log of a power or a power of the log")
        return arg

    def letter(self, t: Tok) -> Node:
        """A letter token already taken: a symbol, Euler's `e` or a declared function name."""
        self.letters.append(t.val)
        if t.val == "e" and self.euler:
            self.applied.add("euler")
            return Node("const", (), "E")
        if t.val == "φ" and self.golden:
            self.applied.add("golden")
            return Node("const", (), "GoldenRatio")
        if t.val == "i" and self.imaginary:
            self.applied.add("imaginary")
            return Node("const", (), "I")
        if self.functions is not None and self.functions != ALL_CALLS and t.val in self.functions:
            self.applied.add("functions")
            if t.val not in self.called:
                self.called.append(t.val)
            return Node("fn", (), t.val)
        if t.val not in self.symbols:
            self.symbols.append(t.val)
        return Node("sym", (), t.val)

    def letter_paren(self, t: Tok) -> Node:
        """A letter followed by `(`: a call when the parentheses hold a comma
        or the letter is a declared function, a product when the caller
        declared the function letters and this is not one, else residue."""
        close = self._matching(self.i, "lpar", "rpar")
        depth, comma = 0, False
        for tok in self.toks[self.i + 1: close]:
            if tok.kind in {"lpar", "lbrace"}:
                depth += 1
            elif tok.kind in {"rpar", "rbrace"}:
                depth -= 1
            elif tok.kind == "comma" and depth == 0:
                comma = True
        declared = self.functions == ALL_CALLS or (self.functions is not None and t.val in self.functions)
        if not (comma or declared):
            if self.functions is None:
                raise Unreadable("letter-call", f"{t.val}(...): a call or a product")
            self.applied.add("functions")
            return self.letter(t)  # declared functions exclude it: a product (juxtaposition)
        if not comma:
            self.applied.add("functions")
        self.letters.append(t.val)
        if t.val not in self.called:
            self.called.append(t.val)
        self.take("lpar")
        args = [self.logic()]
        while self.at("comma"):
            self.i += 1
            args.append(self.logic())
        self.take("rpar")
        for a in args:
            _no_paren_thousands(a)
        return Node("call", tuple(args), t.val)

    def _matching(self, start: int, open_kind: str, close_kind: str) -> int:
        depth = 0
        for j in range(start, len(self.toks)):
            if self.toks[j].kind == open_kind:
                depth += 1
            elif self.toks[j].kind == close_kind:
                depth -= 1
                if depth == 0:
                    return j
        raise Unreadable("syntax", f"unbalanced {open_kind}")

    def group(self, member: bool = False) -> Node:
        """`( ... )`: a parenthesized item, or a tuple when it holds a comma.
        `member`: the group is the set of `x \\in (a, b)`."""
        close = self._matching(self.i, "lpar", "rpar")
        depth_zero = self.i == 0  # this group opens the span (with `whole_group`: the span is this group)
        inner = self.toks[self.i + 1: close]
        lone_comma_number = (len(inner) == 1 and inner[0].kind == "num" and inner[0].comma) or \
            (len(inner) == 2 and inner[0].kind == "op" and inner[0].val in "+-" and inner[1].kind == "num" and inner[1].comma)
        self.take("lpar")
        saved, self.abs_depth = self.abs_depth, 0
        items = [self.logic()]
        while self.at("comma"):
            self.i += 1
            items.append(self.logic())
        self.take("rpar")
        self.abs_depth = saved
        if len(items) > 1:
            for it in items:
                _no_paren_thousands(it)
            if len(items) == 2:
                return self.pair(tuple(items), whole=self.whole_group and depth_zero, member=member)
            return Node("tuple", tuple(items))
        node = items[0]
        return Node(node.kind, node.args, node.text, paren=True) if lone_comma_number else node

    def pair(self, items: tuple, whole: bool, member: bool = False) -> Node:
        """`(a, b)`: a point (a tuple) or an open interval. The text decides an
        interval when the span is the pair and the prose before it ends in
        `interval`, or when the pair is the set of `x \\in (a, b)`; else the
        lane's `pairs` declaration decides; else residue."""
        if member:
            if self.pairs == "tuple":
                raise Unreadable("pair-or-interval", "x \\in (a, b) is an interval; the lane declares pairs=tuple")
            return Node("interval", items)
        if whole and self.interval_cue:
            if self.pairs == "tuple":
                raise Unreadable("pair-or-interval", "the prose says interval; the lane declares pairs=tuple")
            return Node("interval", items)
        if self.pairs is None:
            raise Unreadable("pair-or-interval", "(a, b): a point or an open interval; the text does not say")
        self.applied.add("pairs")
        return Node("interval" if self.pairs == "interval" else "tuple", items)

    def minmax(self) -> Node:
        """`\\max(a, b, ...)`, `\\min(...)` with two or more arguments: sympy
        Max/Min, anywhere in a span. With one argument, `\\max(e)` or `\\max e`
        (and `\\arg\\max e`, `\\arg\\min e`) asks for the extremum of `e` over
        the domain the question states elsewhere: the atom `extremum`. Without
        parentheses its operand is the rest of the expression (`\\min 1/(x−3)`
        is the min of 1/(x−3)). It is read only as the whole span
        (`_placement`): inside an expression (`\\max(x+1)^2`, `2\\max e`) the
        text does not bound it, residue `extremum-over-domain`."""
        arg = self.at("arg")
        if arg:
            self.i += 1
            if not self.at("minmax"):
                raise Unreadable("unknown-command", "\\arg without \\max or \\min")
        t = self.take("minmax")
        name = ("arg" if arg else "") + t.val.lower()
        if self.at("lpar"):
            self.take("lpar")
            saved, self.abs_depth = self.abs_depth, 0
            args = [self.logic()]
            while self.at("comma"):
                self.i += 1
                args.append(self.logic())
            self.take("rpar")
            self.abs_depth = saved
            for a in args:
                _no_paren_thousands(a)
            if len(args) >= 2 and not arg:
                return Node("minmax", tuple(args), t.val)
            if len(args) >= 2:
                raise Unreadable("extremum-over-domain", f"\\{name} of {len(args)} arguments")
            return self._extremum(name, args[0])
        return self._extremum(name, self.expr())

    @staticmethod
    def _extremum(name: str, operand: Node) -> Node:
        if operand.kind in _NOT_OPERAND:
            raise Unreadable("extremum-over-domain", f"\\{name} of a {operand.kind}: the operand is an expression")
        return Node("extremum", (operand,), name)

    def set_operand(self) -> Node:
        """The set after `\\in`: a brace set `{a, b}` (one item too), an
        escaped set `\\{...\\}`, `[a, b]` (closed) or `(a, b)` (open): the
        membership decides that a two-item group is an interval."""
        t = self.peek()
        if t is not None and t.kind == "lbrace":
            return self.set_items("lbrace", "rbrace")
        if t is not None and t.kind == "lsetb":
            return self.escaped_set()
        if t is not None and t.kind == "lbrack":
            return self.bracket(member=True)
        if t is not None and t.kind == "lpar":
            node = self.group(member=True)
            if node.kind != "interval":
                raise Unreadable("member-of-non-set", "x \\in (...) of one item: no set")
            return node
        got = f"{t.kind} {t.val!r}" if t else "the end"
        raise Unreadable("member-of-non-set", f"\\in before {got}: the transcriber reads a set literal there")

    def set_items(self, open_kind: str, close_kind: str) -> Node:
        """A finite set `{a, b, c}` (`\\{a, b, c\\}`): its items, each an
        expression, in question order. A thousands number inside is one number
        or two items: residue."""
        start = self.i
        close = self._matching(start, open_kind, close_kind)
        for tok in self.toks[start + 1: close]:
            if tok.kind == "num" and tok.comma:
                raise Unreadable("comma-run", f"{tok.val} with a comma inside a set: one number or two items")
        self.take(open_kind)
        items = [self.expr()]
        while self.at("comma"):
            self.i += 1
            items.append(self.expr())
        self.take(close_kind)
        return Node("finiteset", tuple(items))

    def escaped_set(self) -> Node:
        """`\\{z : c₁, c₂\\}` (set-builder: the points z where every condition
        holds; the conditions are relations, a comma between them is `and`) or
        `\\{a, b, c\\}` (a finite set). Anything else in escaped braces
        (`\\{3x+3y=5\\}`, 66.5) is residue `set-brace`."""
        start = self.peek().pos
        try:
            if self.at("let", k=1) and self.at("colon", k=2):
                self.take("lsetb")
                var = self.letter(self.take("let"))
                self.take("colon")
                conds = [self.logic()]
                while self.at("comma"):
                    self.i += 1
                    conds.append(self.logic())
                self.take("rsetb")
                for c in conds:
                    if c.kind not in {"rel", "chain", "or", "and"}:
                        raise Unreadable("set-brace", f"a set-builder condition that is a {c.kind}, not a relation")
                return Node("setbuilder", (var, conds[0] if len(conds) == 1 else Node("and", tuple(conds))))
            return self.set_items("lsetb", "rsetb")
        except Unreadable as exc:
            if exc.construct != "syntax":
                raise
            raise Unreadable("set-brace", f"\\{{ at {start}: {exc.detail}") from None

    def bracket(self, member: bool) -> Node:
        """`[a, b]`: a closed interval or a list (a vector, a commutator); the
        text decides an interval when the span is the pair and the prose
        before it ends in `interval`, or when it is the set of `x \\in [a, b]`;
        else the lane's `pairs=interval` decides (a two-item group is an
        interval: `(a, b)` open, `[a, b]` closed); else residue
        `pair-or-interval`. Brackets without a comma (`[ABD]`, 9.6's area) are
        `syntax` residue, as before; three or more items `bracket-list`."""
        t = self.peek()
        close = self._matching(self.i, "lbrack", "rbrack")
        depth, comma = 0, False
        for tok in self.toks[self.i + 1: close]:
            if tok.kind in {"lpar", "lbrace", "lbrack"}:
                depth += 1
            elif tok.kind in {"rpar", "rbrace", "rbrack"}:
                depth -= 1
            elif tok.kind == "comma" and depth == 0:
                comma = True
        if not comma:
            raise Unreadable("syntax", f"unexpected lbrack '[' at {t.pos}")
        whole = self.i == 0 and close == len(self.toks) - 1
        self.take("lbrack")
        items = [self.expr()]
        while self.at("comma"):
            self.i += 1
            items.append(self.expr())
        self.take("rbrack")
        for it in items:
            _no_paren_thousands(it)
        if len(items) != 2:
            raise Unreadable("bracket-list", f"[...] of {len(items)} items: a list or a vector")
        if member or (whole and self.interval_cue):
            if self.pairs == "tuple":
                raise Unreadable("pair-or-interval", "the text says interval; the lane declares pairs=tuple")
            return Node("interval", tuple(items), "closed")
        if self.pairs != "interval":
            raise Unreadable("pair-or-interval", "[a, b]: a closed interval or a list; the text does not say")
        self.applied.add("pairs")
        return Node("interval", tuple(items), "closed")

    def brace(self) -> Node:
        """`{ ... }` as an operand: a piecewise function (a `;` between
        pieces), a finite set (a comma between items, or right after `=`:
        `D={4}`, STYLE v2.6), else a group (`{x+1}`)."""
        close = self._matching(self.i, "lbrace", "rbrace")
        depth, semi, comma = 0, False, False
        for tok in self.toks[self.i + 1: close]:
            if tok.kind in {"lpar", "lbrace"}:
                depth += 1
            elif tok.kind in {"rpar", "rbrace"}:
                depth -= 1
            elif tok.kind == "semi" and depth == 0:
                semi = True
            elif tok.kind == "comma" and depth == 0:
                comma = True
        inner = self.toks[self.i + 1: close]
        if (len(inner) == 1 and inner[0].kind == "num" and inner[0].comma) or \
                (len(inner) == 2 and inner[0].kind == "op" and inner[0].val in "+-" and inner[1].kind == "num" and inner[1].comma):
            raise Unreadable("comma-run", "a lone comma number in braces: one number or a set of two")
        after_eq = self.i > 0 and self.toks[self.i - 1].kind == "rel" and self.toks[self.i - 1].val == "="
        if not semi and (comma or after_eq):
            return self.set_items("lbrace", "rbrace")
        if not semi:
            return self.braced()
        self.take("lbrace")
        pieces = []
        while True:
            value = self.expr()
            self.take("comma")
            cond = self.logic()
            pieces.append(Node("piece", (value, cond)))
            if self.at("semi"):
                self.i += 1
                continue
            self.take("rbrace")
            return Node("piecewise", tuple(pieces))


def _number(digits: str) -> Node:
    return Node("dec" if "." in digits else "int", (), digits)


def _no_bare_function(node: Node, top: bool = False) -> None:
    """A declared function letter without its argument (`f^{-1}(x)`) is a
    value only when it stands alone (`If $f$ is one-to-one`)."""
    if node.kind == "fn" and not top:
        raise Unreadable("function-in-expression", f"{node.text} without an argument inside an expression")
    for a in node.args:
        if isinstance(a, Node):
            _no_bare_function(a)


_PARTS_KINDS = frozenset({"cong", "divides", "blank"})  # a relation with parts and no single Python value
_SET_KINDS = frozenset({"finiteset", "setbuilder", "interval"})  # a set literal: the right side of `D =` or `x \\in`
# kinds that are no operand of an extremum (relations, sets, parts)
_NOT_OPERAND = frozenset({"rel", "chain", "or", "and", "cong", "divides", "blank", "reduce", "member", "setdef",
                          "extremum", "list", "tuple", "piecewise"}) | _SET_KINDS


def _placement(root: Node) -> None:
    """Nodes that have no place inside an expression, list, tuple or call:

    - a congruence, divisibility or blank relation has parts, not one value
      (`$5^6\\mid 7^2140,625^1$`, 8.4, is a list holding one): `nested-relation`;
    - an extremum `\\max e` stands for the whole span (`minmax` already
      refuses it elsewhere): `extremum-over-domain`;
    - a set (`{1,2}`, `[a, b]`, `(a, b)` read as an interval, `\\{z : ...\\}`)
      is the whole span, the set of `D = S` or of `x \\in S`
      (`[2,7]\\times[2,8]`, 66.5, is a product of two): `set-in-expression`.
    """
    allowed = {id(root)}
    if root.kind in {"setdef", "member"}:
        allowed.add(id(root.args[1]))
    for n in _walk(root):
        if id(n) in allowed:
            continue
        if n.kind in _PARTS_KINDS:
            raise Unreadable("nested-relation", f"a {n.kind} inside a {root.kind}: it has parts, not one value")
        if n.kind == "extremum":
            raise Unreadable("extremum-over-domain", f"\\{n.text} inside a {root.kind}")
        if n.kind in _SET_KINDS or n.kind in {"member", "setdef"}:
            raise Unreadable("set-in-expression", f"a {n.kind} inside a {root.kind}: a set stands alone, after `D =` or `x \\in`")


def _walk(node: Node):
    yield node
    for a in node.args:
        if isinstance(a, Node):
            yield from _walk(a)


def _no_paren_thousands(node: Node) -> None:
    """A lone thousands number in parentheses as a whole item (the span, a
    list or tuple item, a call argument) is a number or a pair: residue."""
    if node.paren:
        raise Unreadable("comma-run", "a lone comma number in parentheses: one number or a tuple")


# ---------------------------------------------------------------- values


def _check_power(base, exp) -> None:
    """Refuse a power too large to be an answer before sympy computes it
    (`2^1375^4` in 8.4): the comparator's bound, one source."""
    try:
        C._check_power(base, exp, "")
    except C.ValueError_ as exc:
        raise Unreadable("huge-power", str(exc)) from None


def _nonzero(v, what: str):
    if getattr(v, "is_zero", None) is True:
        raise Unreadable("division-by-zero", what)
    return v


def value_of(node: Node):
    """The sympy value of a node, built with sympy operations (no text)."""
    sp = _sympy()
    k, a = node.kind, node.args
    if k == "int":
        return sp.Integer(node.text)
    if k == "dec":
        return sp.Rational(node.text)
    if k == "sym":
        return sp.Symbol(node.text)
    if k == "fn":
        return sp.Function(node.text)
    if k == "const":
        return getattr(sp, CONSTANTS[node.text])
    if k in {"neg", "pos", "pct", "sqrt", "cbrt", "ln", "abs", "convert"}:
        v = value_of(a[0])
        return {"neg": lambda: -v, "pos": lambda: v, "pct": lambda: v / 100, "sqrt": lambda: sp.sqrt(v),
                "cbrt": lambda: sp.cbrt(v), "ln": lambda: sp.log(v), "abs": lambda: sp.Abs(v),
                "convert": lambda: v}[k]()
    if k == "mixed":
        den = _nonzero(sp.Integer(a[2].text), "mixed number")
        return sp.Integer(a[0].text) + sp.Rational(sp.Integer(a[1].text), den)
    if k in {"add", "sub", "mul", "div", "mod", "pow", "root", "log"}:
        x, y = value_of(a[0]), value_of(a[1])
        if k == "add":
            return x + y
        if k == "sub":
            return x - y
        if k == "mul":
            return x * y
        if k == "div":
            return x / _nonzero(y, "division")
        if k == "mod":
            return sp.Mod(x, _nonzero(y, "mod"))
        if k == "pow":
            _check_power(x, y)
            return x ** y
        if k == "root":
            return sp.root(x, _nonzero(y, "root index"))
        return sp.log(x, y)
    if k == "call":
        return sp.Function(node.text)(*[value_of(x) for x in a])
    if k == "minmax":
        return getattr(sp, node.text)(*[value_of(x) for x in a])
    if k == "interval":
        lo, hi = value_of(a[0]), value_of(a[1])
        return sp.Interval(lo, hi) if node.text == "closed" else sp.Interval.open(lo, hi)
    if k == "finiteset":
        return sp.FiniteSet(*[value_of(x) for x in a])
    if k == "member":
        return sp.Contains(value_of(a[0]), value_of(a[1]))
    if k == "setdef":
        return value_of(a[1])
    if k in {"tuple", "list"}:
        return tuple(value_of(x) for x in a)
    if k == "piecewise":
        return sp.Piecewise(*[(value_of(p.args[0]), value_of(p.args[1])) for p in a])
    if k == "rel":
        return getattr(sp, _REL_FUNCS[node.text])(value_of(a[0]), value_of(a[1]))
    if k == "chain":
        vals, ops = [value_of(x) for x in a], node.text.split()
        return sp.And(*[getattr(sp, _REL_FUNCS[op])(vals[i], vals[i + 1]) for i, op in enumerate(ops)])
    if k in {"or", "and"}:
        return (sp.Or if k == "or" else sp.And)(*[value_of(x) for x in a])
    if k == "reduce":
        return sp.Mod(value_of(a[0]), _nonzero(value_of(a[1]), "modulus"))
    if k in {"cong", "divides", "blank", "extremum", "setbuilder"}:  # parts, no one value
        return tuple(value_of(x) for x in a)
    raise ValueError(f"no value for node kind {k!r}")


# ---------------------------------------------------------------- Python print

_INT, _EXACT, _SYM, _BOOL = "int", "exact", "sym", "bool"
_STYLES = ("sympy", "fraction")


def _attr(dotted: str) -> ast.expr:
    parts = dotted.split(".")
    node: ast.expr = ast.Name(id=parts[0], ctx=ast.Load())
    for p in parts[1:]:
        node = ast.Attribute(value=node, attr=p, ctx=ast.Load())
    return node


def _call(func: str, *args: ast.expr) -> ast.Call:
    return ast.Call(func=_attr(func), args=list(args), keywords=[])


def _join(*types: str) -> str:
    if _SYM in types:
        return _SYM
    if _EXACT in types:
        return _EXACT
    return _INT


class _Printer:
    """Python AST of a node in one style. Types: `int` (a Python int),
    `exact` (a Fraction or a sympy number), `sym` (a sympy expression),
    `bool` (a relation). Every int/int division and every negative integer
    power is written through the style's exact constructor, so no program
    built from a print meets a float."""

    def __init__(self, style: str) -> None:
        if style not in _STYLES:
            raise ValueError(f"style {style!r} is not one of {_STYLES}")
        self.style = style

    def exact_ctor(self) -> str:
        return "sympy.Rational" if self.style == "sympy" else "Fraction"

    def need_sympy(self, what: str) -> None:
        if self.style != "sympy":
            raise StyleError(f"{what} has no {self.style} print")

    def py(self, node: Node) -> tuple:
        k, a = node.kind, node.args
        if k == "int":
            return ast.Constant(int(node.text)), _INT
        if k == "dec":
            return _call(self.exact_ctor(), ast.Constant(node.text)), _EXACT
        if k == "sym":
            self.need_sympy(f"the letter {node.text}")
            return ast.Name(id=node.text, ctx=ast.Load()), _SYM
        if k == "fn":
            self.need_sympy(f"the function {node.text}")
            return ast.Name(id=node.text, ctx=ast.Load()), _SYM
        if k == "const":
            self.need_sympy(node.text)
            return _attr(f"sympy.{CONSTANTS[node.text]}"), _SYM
        if k in {"neg", "pos"}:
            x, t = self.py(a[0])
            return ast.UnaryOp(op=ast.USub() if k == "neg" else ast.UAdd(), operand=x), t
        if k == "convert":
            return self.py(a[0])
        if k in {"add", "sub", "mul", "mod"}:
            (x, tx), (y, ty) = self.py(a[0]), self.py(a[1])
            op = {"add": ast.Add, "sub": ast.Sub, "mul": ast.Mult, "mod": ast.Mod}[k]()
            return ast.BinOp(left=x, op=op, right=y), _join(tx, ty)
        if k == "div":
            (x, tx), (y, ty) = self.py(a[0]), self.py(a[1])
            if tx == _INT and ty == _INT:
                return _call(self.exact_ctor(), x, y), _EXACT
            return ast.BinOp(left=x, op=ast.Div(), right=y), _join(tx, ty)
        if k == "mixed":
            frac = _call(self.exact_ctor(), ast.Constant(int(a[1].text)), ast.Constant(int(a[2].text)))
            return ast.BinOp(left=ast.Constant(int(a[0].text)), op=ast.Add(), right=frac), _EXACT
        if k == "pct":
            x, tx = self.py(a[0])
            if tx == _INT:
                return _call(self.exact_ctor(), x, ast.Constant(100)), _EXACT
            return ast.BinOp(left=x, op=ast.Div(), right=ast.Constant(100)), _EXACT
        if k == "pow":
            return self.power(a[0], a[1])
        if k in {"sqrt", "cbrt", "ln", "abs"}:
            self.need_sympy(k)
            x, _ = self.py(a[0])
            return _call({"sqrt": "sympy.sqrt", "cbrt": "sympy.cbrt", "ln": "sympy.log", "abs": "sympy.Abs"}[k], x), _SYM
        if k in {"root", "log"}:
            self.need_sympy(k)
            (x, _), (y, _) = self.py(a[0]), self.py(a[1])
            return _call("sympy.root" if k == "root" else "sympy.log", x, y), _SYM
        if k == "call":
            self.need_sympy(f"the call {node.text}(...)")
            return ast.Call(func=ast.Name(id=node.text, ctx=ast.Load()), args=[self.py(x)[0] for x in a], keywords=[]), _SYM
        if k == "minmax":
            self.need_sympy(f"sympy.{node.text}")
            return _call(f"sympy.{node.text}", *[self.py(x)[0] for x in a]), _SYM
        if k == "interval":
            self.need_sympy("an interval")
            ctor = "sympy.Interval" if node.text == "closed" else "sympy.Interval.open"
            return _call(ctor, self.py(a[0])[0], self.py(a[1])[0]), _SYM
        if k == "finiteset":
            self.need_sympy("a set")
            return _call("sympy.FiniteSet", *[self.py(x)[0] for x in a]), _SYM
        if k == "member":
            self.need_sympy("a membership")
            return _call("sympy.Contains", self.py(a[0])[0], self.py(a[1])[0]), _BOOL
        if k == "setdef":
            return self.py(a[1])
        if k in {"tuple", "list"}:
            return ast.Tuple(elts=[self.py(x)[0] for x in a], ctx=ast.Load()), _SYM
        if k == "piecewise":
            self.need_sympy("a piecewise function")
            pairs = [ast.Tuple(elts=[self.py(p.args[0])[0], self.py(p.args[1])[0]], ctx=ast.Load()) for p in a]
            return _call("sympy.Piecewise", *pairs), _SYM
        if k == "rel":
            return self.relation(node.text, a[0], a[1]), _BOOL
        if k == "chain":
            ops = node.text.split()
            if self.style == "fraction":
                return ast.Compare(left=self.py(a[0])[0], ops=[_cmp_op(op) for op in ops],
                                   comparators=[self.py(x)[0] for x in a[1:]]), _BOOL
            return _call("sympy.And", *[self.relation(op, a[i], a[i + 1]) for i, op in enumerate(ops)]), _BOOL
        if k in {"or", "and"}:
            if self.style == "fraction":
                return ast.BoolOp(op=ast.Or() if k == "or" else ast.And(), values=[self.py(x)[0] for x in a]), _BOOL
            return _call("sympy.Or" if k == "or" else "sympy.And", *[self.py(x)[0] for x in a]), _BOOL
        if k == "reduce":
            (x, tx), (y, ty) = self.py(a[0]), self.py(a[1])
            return ast.BinOp(left=x, op=ast.Mod(), right=y), _join(tx, ty)
        raise NoPythonValue(f"a {k} has parts, not one Python value")

    def relation(self, op: str, lhs: Node, rhs: Node) -> ast.expr:
        x, y = self.py(lhs)[0], self.py(rhs)[0]
        if self.style == "sympy" and op in {"=", "!="}:  # `==`/`!=` on sympy objects compare structure, not value
            return _call("sympy.Eq" if op == "=" else "sympy.Ne", x, y)
        return ast.Compare(left=x, ops=[_cmp_op(op)], comparators=[y])

    def power(self, base: Node, exp: Node) -> tuple:
        (x, tx), (y, ty) = self.py(base), self.py(exp)
        if tx == _INT and ty == _INT:
            e = value_of(exp)
            if e < 0:  # a Python int to a negative power is a float
                ctor = "sympy.Integer" if self.style == "sympy" else "Fraction"
                return ast.BinOp(left=_call(ctor, x), op=ast.Pow(), right=y), _EXACT
            return ast.BinOp(left=x, op=ast.Pow(), right=y), _INT
        if self.style == "fraction" and ty != _INT:
            raise StyleError("a non-integer exponent has no fraction print")
        return ast.BinOp(left=x, op=ast.Pow(), right=y), tx if ty == _INT else _SYM


def _cmp_op(op: str) -> ast.cmpop:
    return {"=": ast.Eq(), "!=": ast.NotEq(), "<": ast.Lt(), "<=": ast.LtE(), ">": ast.Gt(), ">=": ast.GtE()}[op]


def canonical(expr: ast.expr) -> str:
    """The canonical print (STYLE §4.1) of one Python expression."""
    return CanonPrinter().visit(ast.fix_missing_locations(ast.Expression(body=expr)))


def python_of(node: Node, style: str = "sympy") -> str:
    return canonical(_Printer(style).py(node)[0])


# ---------------------------------------------------------------- atoms


_KIND = {"rel": "Rel", "chain": "Chain", "or": "Logic", "and": "Logic", "cong": "Congruence",
         "divides": "Divides", "blank": "Blank", "convert": "Convert", "list": "List", "tuple": "Tuple", "interval": "Interval",
         "reduce": "Reduce", "fn": "Function", "finiteset": "FiniteSet", "setbuilder": "SetBuilder", "member": "Member",
         "extremum": "Extremum"}


def _span_kind(node: Node) -> str:
    if node.kind == "setdef":  # `D = S`: the kind of the set S; `MathSpan.set_name` is D
        return _span_kind(node.args[1])
    if node.kind == "rel" and node.text == "=":
        return "Eq"
    return _KIND.get(node.kind, "Expr")


@dataclass(frozen=True)
class Term:
    """A sub-expression of a span (a side of a relation, a list item, a
    modulus): its sympy value and its Python print."""

    node: Node

    @property
    def value(self):
        return value_of(self.node)

    def python(self, style: str = "sympy") -> str:
        return python_of(self.node, style)


@dataclass(frozen=True)
class Residue:
    """A span the transcriber does not read: the construct and where."""

    ref: str
    text: str
    construct: str
    detail: str


@dataclass(frozen=True)
class MathSpan:
    """The reference `mN`: the N-th `$...$` span of the question.

    `kind`: Expr, Eq, Rel, Chain, Logic, Congruence, Reduce, Divides, Blank,
    Convert, List, Tuple, Interval, Function, FiniteSet, SetBuilder, Member,
    Extremum. `parts`: the sides of a relation, chain or congruence
    (`modulus` apart), the items of a list, tuple or finite set, the ends of
    an interval (`closed` says which), the operand of a conversion, the
    element and the set of a membership, the bound letter and the condition
    of a set-builder, the objective of an extremum (`extremum` says which);
    empty for an expression. `set_name`: the letter `D` of a span `D = S`
    (its kind is the kind of S). `symbols` and
    `functions` are the letters a program declares, in first-use order;
    `numbers` the numerals the span writes (normalized digits, superscripts
    included); `constants` the numbers a construct adds (`%` adds 100)."""

    ref: str
    text: str
    start: int
    end: int
    node: Node | None
    residue: Residue | None = None
    symbols: tuple = ()
    functions: tuple = ()
    superscripts: tuple = ()
    constants: tuple = ()
    letters: tuple = ()  # the letters read, in token order (checked against question_letters)
    words: tuple = ()  # the keywords read (`or`, `and`, `mod`)
    declared: tuple = ()  # the lane declarations that decided a reading of this span

    def _node(self) -> Node:
        if self.residue is not None:
            raise Unreadable(self.residue.construct, f"{self.ref} {self.text!r}: {self.residue.detail}")
        return self.node

    @property
    def kind(self) -> str:
        return _span_kind(self._node())

    @property
    def value(self):
        return value_of(self._node())

    def python(self, style: str = "sympy") -> str:
        return python_of(self._node(), style)

    @property
    def parts(self) -> tuple:
        node = self._node()
        if node.kind == "setdef":
            node = node.args[1]
        if node.kind in {"rel", "chain", "tuple", "interval", "list", "or", "and", "divides", "blank", "convert",
                         "finiteset", "member", "setbuilder", "extremum"}:
            return tuple(Term(x) for x in node.args)
        if node.kind in {"cong", "reduce"}:
            return tuple(Term(x) for x in node.args[:2]) if node.kind == "cong" else (Term(node.args[0]),)
        return ()

    @property
    def modulus(self) -> Term | None:
        node = self._node()
        if node.kind == "cong" and len(node.args) == 3:
            return Term(node.args[2])
        if node.kind == "reduce":
            return Term(node.args[1])
        return None

    @property
    def relation(self) -> str | None:
        node = self._node()
        return node.text if node.kind in {"rel", "chain"} else None

    @property
    def set_name(self) -> str | None:
        """`D` of a span `D = S` (`D={1,2,3}`, `D=\\{z:x+y\\le1\\}`), else None."""
        node = self._node()
        return node.args[0].text if node.kind == "setdef" else None

    @property
    def extremum(self) -> str | None:
        """`max`, `min`, `argmax` or `argmin` of an Extremum span: the
        extremum of `parts[0]` over the domain the question states elsewhere."""
        node = self._node()
        return node.text if node.kind == "extremum" else None

    @property
    def closed(self) -> bool | None:
        """True for `[a, b]`, False for an open `(a, b)`, None for no interval."""
        node = self._node()
        node = node.args[1] if node.kind == "setdef" else node
        return node.text == "closed" if node.kind == "interval" else None

    @property
    def numbers(self) -> tuple:
        return tuple(q.merged for q in LS.question_numbers(self.text)) + self.superscripts


PROSE_HEADS = ("function", "value", "integral")


@dataclass(frozen=True)
class ProseSpan(MathSpan):
    """The reference `eN`: the N-th expression the question writes in prose
    (module docstring, "Prose expressions"). The span is the expression's
    text and offsets in the question; read, its kind is `Expr`.

    `head`: `function` (`p(x)=e`), `value` (`x0=e`), `integral`
    (`∫_{a}^{b} (e) dx`) or, when the lane declares it (`prose=`),
    `sequence` (`a_n=e`) or `bare` (`x²+(−4)x+(3)`). `name`: the defined
    name (`p`, `x0`, `a`; "" for an integral or a bare expression).
    `variable`: the function's, the integral's, the sequence's or the bare
    expression's variable (the index `n`; "" for a value). `bounds`: an
    integral's lower and upper bound as Terms. `domain`: the ends of the
    closed interval a function head states with `on [a,b]` (W-READ2), as
    Terms; empty otherwise."""

    head: str = ""
    name: str = ""
    variable: str = ""
    bounds: tuple = ()
    domain: tuple = ()


@dataclass(frozen=True)
class Number:
    """The reference `nN`: the N-th question number (`lane_spec.question_numbers`;
    the two arguments of a `gcd`/`lcm` comma number are two). `negative` is the
    `sN` reading (a unary minus stands before it). `start`, `end`: its offsets
    in the question."""

    ref: str
    text: str
    merged: str
    negative: bool
    ambiguous: bool
    start: int = 0
    end: int = 0

    @property
    def value(self):
        if self.ambiguous:
            raise Unreadable("comma-run", f"{self.ref} {self.text!r}: one number or a list")
        sp = _sympy()
        v = sp.Rational(self.merged) if "." in self.merged else sp.Integer(self.merged)
        return -v if self.negative else v

    @property
    def type(self) -> str:
        return "Rational" if "." in self.merged else "Int"

    def python(self, style: str = "sympy") -> str:
        if self.ambiguous:
            raise Unreadable("comma-run", f"{self.ref} {self.text!r}: one number or a list")
        node = _number(self.merged)
        return python_of(Node("neg", (node,)) if self.negative else node, style)


@dataclass(frozen=True)
class Letter:
    """The reference `vN`: the N-th question letter (`lane_spec.question_letters`)."""

    ref: str
    name: str
    type: str = "Symbol"

    @property
    def value(self):
        return _sympy().Symbol(self.name)

    def python(self, style: str = "sympy") -> str:
        return self.name


@dataclass(frozen=True)
class StructureAtom:
    """The reference `dN`: the N-th question structure (STYLE v2.6)."""

    ref: str
    text: str
    node: tuple
    type: str = "Structure"

    def python(self, ordered: bool = False) -> str:
        return LS.structure_literal(self.node, ordered=ordered)


@dataclass(frozen=True)
class FormulaAtom:
    """The reference `fN`: the N-th question formula (STYLE v2.7)."""

    ref: str
    text: str
    node: tuple
    type: str = "Formula"

    def python(self) -> str:
        return LS.formula_python(self.node)


_REF = re.compile(r"([mnvdfe])([1-9]\d*)")


@dataclass(frozen=True)
class Atoms:
    question: str
    math: tuple
    numbers: tuple
    letters: tuple
    structures: tuple
    formulas: tuple
    declared: tuple = ()  # the lane's declared letters (`declare: letters=w`), Letter atoms without a reference
    prose: tuple = ()  # the prose expressions (`eN`, ProseSpan), W-READ

    def ref(self, name: str):
        """The atom a reference names. Raises UnknownReference for a position
        the question does not have, Unreadable for a residue span or an
        ambiguous number."""
        m = _REF.fullmatch(name)
        if not m:
            raise UnknownReference(f"{name!r} is not a reference (m1.., n1.., v1.., d1.., f1.., e1..)")
        pool = {"m": self.math, "n": self.numbers, "v": self.letters, "d": self.structures, "f": self.formulas,
                "e": self.prose}[m.group(1)]
        n = int(m.group(2))
        if n > len(pool):
            raise UnknownReference(f"{name}: the question has {len(pool)} of that kind")
        atom = pool[n - 1]
        if isinstance(atom, MathSpan):
            atom._node()
        if isinstance(atom, Number) and atom.ambiguous:
            raise Unreadable("comma-run", f"{name} {atom.text!r}: one number or a list")
        return atom

    @property
    def residue(self) -> tuple:
        return tuple(s.residue for s in self.math if s.residue is not None)

    @property
    def prose_residue(self) -> tuple:
        return tuple(s.residue for s in self.prose if s.residue is not None)


_MATH_SPAN = LS._MATH_SPAN


def _comma_ambiguous(question: str, start: int, end: int, spans: list) -> bool:
    """Whether a number written with commas (`63,144`) may be a list. Inside a
    span that parsed, the span decided (a thousands number); inside a
    `comma-run` residue span it is open; elsewhere (prose, other residue) it is
    open next to a bare comma or alone inside brackets."""
    for sp_ in spans:
        if sp_.start <= start < sp_.end:
            if sp_.residue is None:
                return False
            if sp_.residue.construct == "comma-run":
                return True
    bare_before = start >= 2 and question[start - 1] == "," and question[start - 2].isdigit()
    bare_after = question[end: end + 1] == "," and question[end + 1: end + 2].isdigit()
    bracketed = start >= 1 and question[start - 1] in "([{" and question[end: end + 1] in ")]}"
    return bare_before or bare_after or bracketed


ALL_CALLS = "all"  # `functions="all"`: every letter written before `(` is a call (5.11.1 draws H, F, h, G)
PAIRS = (None, "tuple", "interval")  # the `pairs` declaration: undecided, a point, an open interval
PROSE_HEADS = LS.PROSE_HEADS  # the `prose` declaration: opt-in prose heads (W-READ2)
CONSTANTS = {"pi": "pi", "E": "E", "GoldenRatio": "GoldenRatio", "I": "I"}  # a `const` node's text -> its sympy name

# The prose right before a span ends in the word `interval` ("the open interval $(4,10)$").
_INTERVAL_CUE = re.compile(r"(?<![A-Za-z])interval\s*$", re.IGNORECASE)
# A function of two or more arguments written before `(` (`gcd(`, `\gcd(`, `\operatorname{lcm}(`).
_MULTI_ARG_CALL = re.compile(r"(?:(?<![A-Za-z\\])|\\)(?:gcd|lcm)\($|\\operatorname\{(?:gcd|lcm)\}\($")


def _call_arguments(question: str, q: "LS.QNum", start: int, end: int) -> bool:
    """Whether a comma number is the whole argument list of a two-or-more
    argument call (`gcd(49,100)`): one comma, no group with a leading zero,
    `name(` directly before and `)` directly after."""
    groups = q.text.split(",")
    if len(groups) != 2 or any(len(g) > 1 and g[0] == "0" for g in groups):
        return False
    return question[end: end + 1] == ")" and bool(_MULTI_ARG_CALL.search(question[max(0, start - 24): start]))


@dataclass(frozen=True)
class Declarations:
    """What a lane may declare where the text does not decide (each None:
    undecided, so the span is residue). `functions`: the function letters (an
    empty set declares every letter before `(` a product; `"all"` declares
    every one a call, while a letter alone stays a symbol); `euler`: `e` as a
    power base is Euler's number (True) or a letter (False); `divisor_product`:
    `a/bc` is a/(bc) (True) or (a/b)c (False); `pairs`: a pair `(a, b)` is a
    point (`"tuple"`) or an open interval (`"interval"`); `golden`: `φ` is the
    golden ratio (True) or a letter (None, False); `imaginary`: `i` is the
    imaginary unit (True) or a letter (None, False); `prose`: the opt-in prose
    heads the reader adds (`PROSE_HEADS`; empty: none)."""

    functions: frozenset | str | None = None
    euler: bool | None = None
    divisor_product: bool | None = None
    pairs: str | None = None
    golden: bool | None = None
    imaginary: bool | None = None
    prose: frozenset = frozenset()

    def __post_init__(self) -> None:
        if self.pairs not in PAIRS:
            raise ValueError(f"pairs={self.pairs!r} is not one of {PAIRS}")
        if not set(self.prose) <= PROSE_HEADS:
            raise ValueError(f"prose={sorted(self.prose)} names a head outside {sorted(PROSE_HEADS)}")


def transcribe(question: str, *, functions=None, euler: bool | None = None, divisor_product: bool | None = None,
               pairs: str | None = None, letters: tuple = (), golden: bool | None = None,
               imaginary: bool | None = None, prose=frozenset(), verify: bool = True) -> Atoms:
    """Read a question into typed references (module docstring).

    `functions`, `euler`, `divisor_product`, `pairs`, `golden`, `imaginary`,
    `prose`: the lane's `Declarations` (None: undeclared, so a span that needs
    one is residue; `imaginary` and `prose` undeclared change no reading).
    `letters`: the lane's declared letters (`declare: letters=w`), names for
    objects the question does not name; they read nothing from the text and
    are kept in `Atoms.declared` for the ops that take one (`registry.Op.fresh`).
    `verify`: run `verify_span` on every parsed span and turn a failure into
    residue (on by default; the gate and the compiler rely on it).
    """
    if functions is None or functions == ALL_CALLS:
        funcs = functions
    else:
        funcs = frozenset(functions)
    decl = Declarations(funcs, euler, divisor_product, pairs, golden, imaginary, frozenset(prose))
    qa = LS.QuestionAtoms.of(question)
    spans = []
    for idx, m in enumerate(_MATH_SPAN.finditer(question), start=1):
        ref, text = f"m{idx}", m.group(1)
        cue = bool(_INTERVAL_CUE.search(question[:m.start()]))
        spans.append(read_span(ref, text, m.start(1), m.end(1), decl, verify, interval_cue=cue))
    numbers = []
    matches = LS._qnum_matches(question)
    for q, mt, neg in zip(LS.question_numbers(question), matches, qa.signed):
        if len(q.parts) > 1 and _call_arguments(question, q, mt.start(), mt.end()):
            first, second = q.text.split(",")
            cut = mt.start() + len(first)
            numbers.append(Number("", first, q.parts[0], bool(neg), False, mt.start(), cut))
            numbers.append(Number("", second, q.parts[1], False, False, cut + 1, mt.end()))
            continue
        amb = len(q.parts) > 1 and _comma_ambiguous(question, mt.start(), mt.end(), spans)
        numbers.append(Number("", q.text, q.merged, bool(neg), amb, mt.start(), mt.end()))
    numbers = [dataclasses.replace(x, ref=f"n{i}") for i, x in enumerate(numbers, start=1)]
    letter_atoms = tuple(Letter(f"v{i}", c) for i, c in enumerate(qa.letters, start=1))
    structs = tuple(StructureAtom(f"d{i}", s.text, s.node) for i, s in enumerate(qa.structures, start=1))
    forms = tuple(FormulaAtom(f"f{i}", f.text, f.node) for i, f in enumerate(qa.formulas, start=1))
    declared = tuple(Letter("", name) for name in letters)
    prose = read_prose(question, decl, verify)
    return Atoms(question, tuple(spans), tuple(numbers), letter_atoms, structs, forms, declared, prose)


def read_span(ref: str, text: str, start: int = 0, end: int = 0, decl: Declarations | None = None,
              verify: bool = True, interval_cue: bool = False) -> MathSpan:
    """One span as a MathSpan: parsed, and verified when `verify`.
    `interval_cue`: the prose right before the span ends in `interval`."""
    try:
        toks = tokenize(text)
        p = _Parser(toks, decl or Declarations(), interval_cue)
        node = p.span()
        both = sorted(set(p.symbols) & set(p.called))
        if both:  # `x(−9x + 90)` under `functions="all"`: one Python name cannot be a symbol and a function
            raise Unreadable("call-and-symbol", f"{both} used as a function and as a symbol")
        span = MathSpan(ref, text, start, end, node, None, tuple(p.symbols), tuple(p.called),
                        tuple(p.superscripts), tuple(p.constants), tuple(p.letters),
                        tuple(t.val for t in toks if t.kind == "word"), tuple(sorted(p.applied)))
        if verify:
            problems = verify_span(span)
            if problems:
                raise Unreadable("verify-failed", "; ".join(problems))
        return span
    except Unreadable as exc:
        return MathSpan(ref, text, start, end, None, Residue(ref, text, exc.construct, exc.detail))


# ---------------------------------------------------------------- prose expressions (W-READ)

_PROSE_LETTER = r"[A-Za-zΑ-ΡΣ-Ωα-ω]"
# `p(x)=`: a one-letter name, its one-letter variable in parentheses, then `=` (not `==`). No letter, digit, `_`,
# backslash or prime directly before the name (`2p(x)`, `a_p(x)`, `\\Pi(x)`, `p′(x)` are no heads).
_PROSE_FUNCTION = re.compile(r"(?<![\w\\′'])(" + _PROSE_LETTER + r")\(\s*(" + _PROSE_LETTER + r")\s*\)\s*=(?!=)")
# `x0=`, `h=`, `ε=`: one letter and optional digits directly before `=` (so `<=`, `>=`, `!=`, `==` are no heads).
_PROSE_VALUE = re.compile(r"(?<![\w\\′'.])(" + _PROSE_LETTER + r"[0-9]*)\s*=(?!=)")
# `a_n=` (opt-in, `prose=sequence`): a one-letter name, `_`, its one-letter index, then `=` (not `==`). No letter,
# digit, `_`, backslash or prime directly before the name; a braced index (`a_{n}=`) is no head.
_PROSE_SEQUENCE = re.compile(r"(?<![\w\\′'])(" + _PROSE_LETTER + r")_(" + _PROSE_LETTER + r")\s*=(?!=)")
# A bare expression (opt-in, `prose=bare`): a letter with nothing of `\w`, `\\`, a prime, `^`, `_` or `(` directly
# before it, directly followed by a power (a superscript digit or `^`): the first token of `x²+(−4)x+(3)`.
_PROSE_BARE = re.compile(r"(?<![\w\\′'^_(])(" + _PROSE_LETTER + r")(?=[²³⁴⁵⁶⁷⁸⁹^])")
# A function's closed domain at the end of its run: `e on [a,b]` (W-READ2); the run must end at the `]`.
_PROSE_DOMAIN = re.compile(r"(?P<e>.*\S)\s+on\s*\[(?P<a>[^\[\](){},;$]+),(?P<b>[^\[\](){},;$]+)\]")
# `∫_{a}^{b} (`: the head of a definite integral; the integrand runs to the matching `)`, then `dx` must follow.
_PROSE_INTEGRAL = re.compile(r"∫_\{([^{}$]*)\}\^\{([^{}$]*)\}[ \t]*\(")
_PROSE_DIFFERENTIAL = re.compile(r"[ \t]*d(" + _PROSE_LETTER + r")(?!\w)")
_PROSE_WORD = re.compile(_PROSE_LETTER + r"{2,}")
_LATEX_COMMAND = re.compile(r"\\[A-Za-z]+")
_STRUCTURE_OPENERS = ("[", "{", "\\{", "(")


def _prose_end(question: str, start: int) -> tuple:
    """(end, problem) of the prose expression that starts at `start`: the first `,` or `;` outside brackets, a
    `.` not followed by a digit, a `?`, a line end, a bracket that closes one opened before `start`, or the end of
    the question. `problem` is None, or (construct, detail) when the text does not decide the end."""
    depth, i, n = 0, start, len(question)
    while i < n:
        ch = question[i]
        if ch == "$":
            return i, ("prose-end", f"a `$` at {i} inside the expression")
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            if depth == 0:
                return i, None
            depth -= 1
        elif depth == 0:
            if ch in ",;":
                nxt = question[i + 1: i + 2]
                if nxt not in ("", " ", "\n", "\t"):
                    return i, ("prose-end", f"{ch!r} at {i} directly before {nxt!r}: a thousands mark, a list or an end")
                return i, None
            if ch == "." and not question[i + 1: i + 2].isdigit():
                return i, None
            if ch in "?\n":
                return i, None
        i += 1
    return n, None


def _matching_paren(question: str, open_at: int) -> int:
    """The index of the `)` that closes the `(` at `open_at`, or -1."""
    depth = 0
    for j in range(open_at, len(question)):
        if question[j] == "(":
            depth += 1
        elif question[j] == ")":
            depth -= 1
            if depth == 0:
                return j
        elif question[j] == "$":
            return -1
    return -1


def _is_formula_value(question: str, name: str, at: int) -> bool:
    """`φ=P&Q`: a Greek name whose value parses as a question formula (`lane_spec.question_formulas`, `fN`)."""
    if not LS._FORMULA_INTRO.fullmatch(f"{name}="):
        return False
    try:
        LS._formula_parse(question, at)
    except (LS._NotFormula, RecursionError):
        return False
    return True


def _prose_heads(question: str, extra: frozenset = frozenset()) -> list:
    """(head start, head, name, variable, expression start, expression end, bounds text, problem) of every prose
    head outside the `$...$` spans, in question order. An expression a head's expression covers is not read again.
    `extra`: the opt-in heads the lane declares (`Declarations.prose`)."""
    inside = [(m.start(), m.end()) for m in _MATH_SPAN.finditer(question)]

    def in_math(i: int) -> bool:
        return any(a <= i < b for a, b in inside)

    def skip_spaces(i: int) -> int:
        while i < len(question) and question[i] in " \t":
            i += 1
        return i

    found = []
    for m in _PROSE_FUNCTION.finditer(question):
        if in_math(m.start()) or "π" in (m.group(1), m.group(2)):
            continue
        start = skip_spaces(m.end())
        end, problem = _prose_end(question, start)
        found.append((m.start(), "function", m.group(1), m.group(2), start, end, (), problem))
    for m in _PROSE_VALUE.finditer(question):
        if in_math(m.start()) or m.group(1) == "π":
            continue
        start = skip_spaces(m.end())
        if question.startswith(_STRUCTURE_OPENERS, start) or _is_formula_value(question, m.group(1), m.end()):
            continue  # a structure (`dN`) or a formula (`fN`): another reader's datum
        end, problem = _prose_end(question, start)
        found.append((m.start(), "value", m.group(1), "", start, end, (), problem))
    if "sequence" in extra:
        for m in _PROSE_SEQUENCE.finditer(question):
            if in_math(m.start()) or "π" in (m.group(1), m.group(2)):
                continue
            start = skip_spaces(m.end())
            end, problem = _prose_end(question, start)
            found.append((m.start(), "sequence", m.group(1), m.group(2), start, end, (), problem))
    if "bare" in extra:
        for m in _PROSE_BARE.finditer(question):
            if in_math(m.start()) or m.group(1) == "π":
                continue
            end, problem = _prose_end(question, m.start())
            found.append((m.start(), "bare", "", m.group(1), m.start(), end, (), problem))
    for m in _PROSE_INTEGRAL.finditer(question):
        if in_math(m.start()):
            continue
        close = _matching_paren(question, m.end() - 1)
        if close < 0:
            continue
        d = _PROSE_DIFFERENTIAL.match(question, close + 1)
        if d is None:
            continue  # no `dx`: not the whole head, so no atom (`eN` numbers do not move with a near miss)
        found.append((m.start(), "integral", "", d.group(1), m.end(), close, (m.group(1), m.group(2)), None))
    found.sort(key=lambda x: x[0])
    out, covered = [], -1
    for item in found:
        if item[0] < covered:
            continue
        out.append(item)
        covered = max(item[5], item[0] + 1)
    return out


def _prose_atom(ref: str, question: str, item: tuple, decl: Declarations, verify: bool) -> ProseSpan:
    _, head, name, variable, start, end, bounds_text, problem = item
    text = question[start:end].rstrip()
    end = start + len(text)
    tags = {"head": head, "name": name, "variable": variable}
    domain = ()
    if head == "function" and problem is None:
        d = _PROSE_DOMAIN.fullmatch(text)
        ends = d and tuple(read_span(ref, d.group(k), 0, 0, decl, verify) for k in ("a", "b"))
        if ends and all(b.residue is None and not b.letters and b.kind == "Expr" for b in ends):
            # `p(x)=e on [a,b]` with two closed ends: the expression is `e`, the domain [a, b]; any other run is
            # left as it was, so the rule only reads a run that was residue (`prose-word` of `on`)
            text, end, domain = d.group("e"), start + d.end("e"), tuple(Term(b.node) for b in ends)
    try:
        if problem is not None:
            raise Unreadable(*problem)
        if not text:
            raise Unreadable("prose-empty", f"{head} {name or variable}: no expression after the head")
        if head == "function" and name == variable:
            raise Unreadable("prose-head", f"{name}({variable}): the name is its variable")
        if head == "sequence" and name == variable:
            raise Unreadable("prose-head", f"{name}_{variable}: the name is its index")
        word = _PROSE_WORD.search(_LATEX_COMMAND.sub(" ", text))
        if word:
            raise Unreadable("prose-word", f"{word.group(0)!r}: a word, or a product the prose does not mark")
        span = read_span(ref, text, start, end, decl, verify)
        if span.residue is not None:
            raise Unreadable(span.residue.construct, span.residue.detail)
        if span.kind != "Expr":
            raise Unreadable("prose-not-expression", f"a {span.kind}, not an expression")
        unit = {"i"} if "imaginary" in span.declared else set()  # the declared imaginary unit is no letter
        foreign = sorted(set(span.letters) - ({variable} if variable else set()) - unit)
        if foreign:
            raise Unreadable("prose-letter", f"{foreign}: a letter the head does not name as its variable")
        bounds = []
        for btext in bounds_text:
            b = read_span(ref, btext, 0, 0, decl, verify)
            if b.residue is not None or b.letters or b.kind != "Expr":
                why = b.residue.construct if b.residue is not None else f"a {b.kind} with letters {list(b.letters)}"
                raise Unreadable("prose-bound", f"integral bound {btext!r}: {why}")
            bounds.append(Term(b.node))
        fields = {f.name: getattr(span, f.name) for f in dataclasses.fields(MathSpan)}
        return ProseSpan(**fields, bounds=tuple(bounds), domain=domain, **tags)
    except Unreadable as exc:
        return ProseSpan(ref, text, start, end, None, Residue(ref, text, exc.construct, exc.detail), **tags)


def read_prose(question: str, decl: Declarations | None = None, verify: bool = True) -> tuple:
    """The question's prose expressions (`eN`, module docstring), in question order: a read `ProseSpan` or one
    with the residue that names what the text does not decide."""
    decl = decl or Declarations()
    return tuple(_prose_atom(f"e{i}", question, item, decl, verify)
                 for i, item in enumerate(_prose_heads(question, decl.prose), start=1))


# ---------------------------------------------------------------- verification (T-222)


def _has_float(v) -> bool:
    sp = _sympy()
    if isinstance(v, float):
        return True
    if isinstance(v, (tuple, list)):
        return any(_has_float(x) for x in v)
    if isinstance(v, sp.Basic):
        return bool(v.atoms(sp.Float))
    return False


def run_python(text: str, span: MathSpan):
    """Evaluate a printed span as Python with its symbols and functions bound,
    the way a compiled program would (`x = sympy.symbols('x')`)."""
    sp = _sympy()
    env = {"__builtins__": {}, "sympy": sp, "Fraction": Fraction}
    env.update({s: sp.Symbol(s) for s in span.symbols})
    env.update({f: sp.Function(f) for f in span.functions})
    return eval(compile(ast.parse(text, mode="eval"), "<span>", "eval"), env)  # noqa: S307  our own print, closed namespace


def _as_sympy(v):
    sp = _sympy()
    if isinstance(v, Fraction):
        return sp.Rational(v.numerator, v.denominator)
    if isinstance(v, bool):
        return sp.true if v else sp.false
    if isinstance(v, int):
        return sp.Integer(v)
    if isinstance(v, tuple):
        return tuple(_as_sympy(x) for x in v)
    return v


def _canonical_relations(v):
    """Python evaluates `-12 < e` (an int on the left) as `e > -12`, the
    reflected relation of the same meaning. The round trip compares
    relations in sympy's canonical form, which reads both alike; every other
    part of the value is compared as built."""
    sp = _sympy()
    if isinstance(v, tuple):
        return tuple(_canonical_relations(x) for x in v)
    if not isinstance(v, sp.Basic):
        return v
    return v.replace(lambda e: isinstance(e, sp.core.relational.Relational), lambda r: r.canonical)


def _printable_terms(span: MathSpan) -> list:
    """(label, Term-like) pairs whose Python print the checks run: the whole
    span when it has one value, else each part and the modulus."""
    node = span.node
    if node.kind == "setdef" and node.args[1].kind == "setbuilder":
        node = node.args[1]
    if node.kind in {"cong", "divides", "blank", "extremum", "setbuilder"}:
        return [(f"part{i}", Term(x)) for i, x in enumerate(node.args, start=1)]
    return [("span", Term(node))]


def _vn_reads_keywords_as_words() -> bool:
    """Whether `lane_spec.question_letters` reads a space-bounded `or`, `and`,
    `mod` inside a span as a word (S3-2D's LET change,
    `ignored/spec03/s3-2d/let.patch`), as the tokenizer does. Before that
    change it returns their letters and `verify_span` removes them; after it,
    there is nothing to remove. Delete this and the removal loop once the
    change is committed."""
    return LS.question_letters("$a or b$") == ["a", "b"]


def verify_span(span: MathSpan) -> list:
    """The T-222 checks on one parsed span; an empty list is a pass.

    1. round trip: each print (style `sympy`, and `fraction` where the span
       has one) run as Python gives the sympy value built from the parse tree;
    2. exactness: no float in any result;
    3. canonical: the print reparsed and printed again is the same text;
    4. numbers: the numbers of the prints are exactly the numbers the span
       writes (`question_numbers` of the span, its superscripts) plus the
       numbers a construct adds (`%` adds 100);
    5. letters: the letters read are the span's `question_letters` (the vN
       reader), `or`/`and`/`mod` words aside (`_vn_reads_keywords_as_words`)."""
    problems = []
    want = {q.merged for q in LS.question_numbers(span.text)} | set(span.superscripts) | set(span.constants)
    got_numbers = set()
    for label, term in _printable_terms(span):
        try:
            value = _as_sympy(term.value)
        except (TypeError, ValueError) as exc:  # a tree sympy cannot build is a failed check, reported by name
            problems.append(f"{label}: the parse has no sympy value: {type(exc).__name__}: {exc}")
            continue
        for style in _STYLES:
            try:
                text = term.python(style)
            except StyleError:
                continue
            reparsed = canonical(ast.parse(text, mode="eval").body)
            if reparsed != text:
                problems.append(f"{label} {style}: print not canonical ({text!r} -> {reparsed!r})")
            try:
                result = run_python(text, span)
            except Exception as exc:  # noqa: BLE001  a print that does not run is a failed check, reported by name
                problems.append(f"{label} {style}: {text!r} raises {type(exc).__name__}: {exc}")
                continue
            if _has_float(result):
                problems.append(f"{label} {style}: {text!r} gives a float")
            elif _as_sympy(result) != value and _canonical_relations(_as_sympy(result)) != _canonical_relations(value):
                problems.append(f"{label} {style}: {text!r} gives {result!r}, the parse gives {value!r}")
            got_numbers |= set(LS.python_numbers(text))
    if got_numbers != want:
        problems.append(f"numbers: print {sorted(got_numbers)} != span {sorted(want)}")
    read = list(span.letters)
    want_letters = LS.question_letters(f"${span.text}$")
    if not _vn_reads_keywords_as_words():  # a keyword's letters are no question letters of the program
        for w in span.words:
            for c in w:
                want_letters.remove(c)
    if sorted(read) != sorted(want_letters):
        problems.append(f"letters: read {read} != vN {want_letters}")
    return problems


# ---------------------------------------------------------------- the round-trip gate (T-222)
#
# Two independent checks run beside `verify_span`, because the round trip
# shares the parse tree with the value it compares against: a misread
# precedence would round-trip perfectly.
#
# - answer agreement: a draw whose only math span is a closed number (no
#   letter) is compared with its DSL answer read by the comparator
#   (`rational`); a closed relation with a 0/1 answer by its truth; a blank
#   relation (`a ? b`) by the relation the answer writes.
# - lexpr parity: every read span that `comparator.dsl_to_lexpr` can also
#   read is compared with that reading (the letter rules' own code).


def _answer_value(answer: str):
    try:
        return C.read_guess(answer, "rational", None)
    except C.ValueError_:
        return None


def _same_value(a, b) -> bool:
    sp = _sympy()
    if isinstance(a, tuple) or isinstance(b, tuple):
        return isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b) and all(_same_value(x, y) for x, y in zip(a, b))
    if isinstance(a, sp.Eq) != isinstance(b, sp.Eq):  # an unevaluated `Eq` of numbers against its truth value
        a, b = (sp.Eq(x.lhs, x.rhs) if isinstance(x, sp.Eq) else x for x in (a, b))
        return isinstance(a, sp.logic.boolalg.BooleanAtom) and isinstance(b, sp.logic.boolalg.BooleanAtom) and a == b
    if isinstance(a, sp.Eq):
        return _same_value(a.lhs, b.lhs) and _same_value(a.rhs, b.rhs)
    if a == b:
        return True
    try:
        return sp.simplify(sp.sympify(a) - sp.sympify(b)) == 0
    except (TypeError, AttributeError):
        return False


def _brief(v) -> str:
    """A value for a gate detail line: a number past Python's 4300-digit str
    limit (8.4 `$67,228^34^2$`) is named by its size, not printed."""
    sp = _sympy()
    if isinstance(v, sp.Rational) and max(abs(v.p), v.q).bit_length() > 4000:
        return f"<a rational of {max(abs(v.p), v.q).bit_length()} bits>"
    return str(v)


def answer_agreement(atoms: Atoms, answer: str):
    """(verdict, detail): verdict is `agree`, `disagree` or None (not comparable)."""
    sp = _sympy()
    if len(atoms.math) != 1 or atoms.math[0].residue is not None:
        return None, ""
    span = atoms.math[0]
    if span.symbols or span.functions:
        return None, ""
    kind = span.kind
    if kind in {"Expr", "Convert"}:
        want = _answer_value(answer)
        if want is None:
            return None, ""
        got = span.value
        return ("agree" if _same_value(got, want) else "disagree"), f"{span.python()} = {_brief(got)} vs {answer}"
    if kind in {"Rel", "Eq", "Chain"} and answer.strip() in {"0", "1"}:
        got = bool(span.value)
        return ("agree" if got == (answer.strip() == "1") else "disagree"), f"{span.python()} is {got} vs {answer}"
    if kind == "Blank":
        m = re.search(r"\s(<|>|=)\s", fold_dashes(answer))
        if not m:
            return None, ""
        a, b = (t.value for t in span.parts)
        op = {"<": sp.Lt, ">": sp.Gt, "=": sp.Eq}[m.group(1)]
        got = bool(op(a, b))
        return ("agree" if got else "disagree"), f"{a} {m.group(1)} {b} is {got} ({answer})"
    return None, ""


def lexpr_parity(span: MathSpan):
    """(verdict, detail): `agree`, `diverge`, or None when `dsl_to_lexpr`
    cannot read the span (LaTeX, relations other than `=`, lists).
    `numeral_fraction`: the span holds `a/b` and the readings differ there,
    which answer agreement decides. `declared`: the span read with the
    lexpr-equivalent declarations (no calls, `e` a letter, (a/b)c) agrees with
    lexpr, so a lane declaration is the only difference. Any other divergence
    fails the gate."""
    try:
        theirs = C.seval(C.dsl_to_lexpr(span.text), letters=True)
    except C.ValueError_:
        return None, ""
    ours = span.value
    if _same_value(ours, theirs):
        return "agree", ""
    # the numeral-fraction rule (`2/4 ÷ 1/3`) reads what lexpr reads as `2/4/1/3`; answer agreement decides those
    if re.search(r"\d/\d", span.text):
        return "numeral_fraction", f"ours {_brief(ours)} | lexpr {_brief(theirs)}"
    # a lane declaration (a call, Euler's e, a/(bc)) reads what lexpr reads as a product: the span read under the
    # lexpr-equivalent declarations must then agree with lexpr, so the declaration is the only difference
    lexpr_like = read_span(span.ref, span.text, decl=Declarations(frozenset(), False, False), verify=False)
    if span.declared and lexpr_like.residue is None and _same_value(lexpr_like.value, theirs):
        return "declared", f"ours {_brief(ours)} | lexpr {_brief(theirs)}"
    return "diverge", f"ours {_brief(ours)} | lexpr {_brief(theirs)}"


def _gate_stage(job: tuple) -> dict:
    stage, seeds = job[0], job[1]
    decl = job[2] if len(job) > 2 else {}
    from olympiad_data.tool_records.draw import Drawer

    global _GATE_DRAWER
    if "_GATE_DRAWER" not in globals():
        _GATE_DRAWER = Drawer(1.0)
    d = _GATE_DRAWER
    out = {"stage": stage, "draws": 0, "draw_errors": [], "spans": 0, "read": 0, "residue": {}, "examples": {},
           "verify_failed": [], "answer": {"agree": 0, "disagree": 0, "none": 0}, "answer_disagree": [],
           "lexpr": {"agree": 0, "diverge": 0, "numeral_fraction": 0, "declared": 0, "none": 0}, "lexpr_diverge": [],
           "ambiguous_numbers": 0, "kinds": {}}
    for j in range(len(d.generator_names(stage))):
        for seed in range(seeds[0], seeds[1] + 1):
            try:
                draw = d.draw(stage, seed, j)
            except Exception as exc:  # noqa: BLE001  recorded and reported; the gate names every draw error
                out["draw_errors"].append(f"{stage} gen {j} seed {seed}: {exc!r}"[:300])
                continue
            out["draws"] += 1
            atoms = transcribe(draw.question, **decl)
            out["ambiguous_numbers"] += sum(n.ambiguous for n in atoms.numbers)
            answer_verdict, answer_detail = answer_agreement(atoms, draw.answer)
            for span in atoms.math:
                out["spans"] += 1
                if span.residue is not None:
                    c = span.residue.construct
                    out["residue"][c] = out["residue"].get(c, 0) + 1
                    ex = out["examples"].setdefault(c, [])
                    if len(ex) < 3:
                        ex.append({"seed": seed, "gen": j, "span": span.text, "detail": span.residue.detail[:200]})
                    if c == "verify-failed":
                        out["verify_failed"].append({"seed": seed, "gen": j, "span": span.text, "detail": span.residue.detail})
                    continue
                out["read"] += 1
                out["kinds"][span.kind] = out["kinds"].get(span.kind, 0) + 1
                verdict, detail = lexpr_parity(span)
                out["lexpr"][verdict or "none"] += 1
                if verdict == "numeral_fraction":  # decided by the DSL answer where the draw has one to compare
                    key = {"agree": "numeral_fraction_answer_agrees", "disagree": "numeral_fraction_answer_disagrees"}.get(
                        answer_verdict, "numeral_fraction_unchecked")
                    out["lexpr"][key] = out["lexpr"].get(key, 0) + 1
                if verdict in {"diverge", "numeral_fraction"} and len(out["lexpr_diverge"]) < 5:
                    out["lexpr_diverge"].append({"seed": seed, "gen": j, "span": span.text, "detail": detail})
            out["answer"][answer_verdict or "none"] += 1
            if answer_verdict == "disagree":
                out["answer_disagree"].append({"seed": seed, "gen": j, "question": draw.question[:200], "detail": answer_detail})
    return out


def gate_stages(bands: tuple, extra: list) -> list:
    from olympiad_data.tool_records import family as F
    from olympiad_data.tool_records.admission import stage_band, stage_sort_key

    fam = F.load_family()
    stages = {s for s, _ in fam.blocks if bands[0] <= stage_band(s) <= bands[1]} | set(extra)
    return sorted(stages, key=stage_sort_key)


def cmd_gate(args) -> int:
    import json
    import multiprocessing
    import time
    from pathlib import Path

    from olympiad_data.tool_records.admission import parse_range

    bands, seeds = parse_range(args.bands), parse_range(args.seeds)
    extra = [s for s in args.stages.split(",") if s] if args.stages else []
    stages = gate_stages(bands, extra)
    t0 = time.time()
    declared = json.loads(Path(args.declare).read_text()) if args.declare else {}
    jobs = [(s, seeds, declared.get(s, {})) for s in stages]
    if args.jobs > 1:
        with multiprocessing.get_context("fork").Pool(args.jobs) as pool:
            parts = pool.map(_gate_stage, jobs, chunksize=4)
    else:
        parts = [_gate_stage(j) for j in jobs]
    total = {"stages": len(stages), "draws": 0, "spans": 0, "read": 0, "residue": {}, "residue_stages": {},
             "examples": {}, "verify_failed": [], "draw_errors": [], "answer": {"agree": 0, "disagree": 0, "none": 0},
             "answer_disagree": [], "lexpr": {"agree": 0, "diverge": 0, "numeral_fraction": 0, "declared": 0, "none": 0},
             "lexpr_diverge": [],
             "ambiguous_numbers": 0, "kinds": {}}
    for p in parts:
        for k in ("draws", "spans", "read", "ambiguous_numbers"):
            total[k] += p[k]
        total["draw_errors"] += p["draw_errors"]
        total["verify_failed"] += [dict(stage=p["stage"], **x) for x in p["verify_failed"]]
        for c, n in p["residue"].items():
            total["residue"][c] = total["residue"].get(c, 0) + n
            total["residue_stages"].setdefault(c, {})[p["stage"]] = n
            total["examples"].setdefault(c, [])
            if len(total["examples"][c]) < 6:
                total["examples"][c] += [dict(stage=p["stage"], **x) for x in p["examples"][c]][: 6 - len(total["examples"][c])]
        for c, n in p["kinds"].items():
            total["kinds"][c] = total["kinds"].get(c, 0) + n
        for k in ("answer", "lexpr"):
            for v, n in p[k].items():
                total[k][v] = total[k].get(v, 0) + n
        total["answer_disagree"] += [dict(stage=p["stage"], **x) for x in p["answer_disagree"]]
        total["lexpr_diverge"] += [dict(stage=p["stage"], **x) for x in p["lexpr_diverge"]]
    total["seconds"] = round(time.time() - t0, 1)
    total["args"] = {"bands": args.bands, "stages": args.stages, "seeds": args.seeds, "jobs": args.jobs,
                     "declare": args.declare, "known": args.known}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(total, indent=1, ensure_ascii=False, sort_keys=True))
    (out / "per_stage.json").write_text(json.dumps(parts, indent=1, ensure_ascii=False))
    residue = sum(total["residue"].values())
    print(f"stages {total['stages']}  draws {total['draws']}  spans {total['spans']}  read {total['read']}  "
          f"residue {residue}  verify-failed {len(total['verify_failed'])}  draw errors {len(total['draw_errors'])}")
    for c, n in sorted(total["residue"].items(), key=lambda x: -x[1]):
        print(f"  residue {c:26} {n:7}  stages {len(total['residue_stages'][c])}")
    print(f"answer agreement {total['answer']}  lexpr parity {total['lexpr']}  ambiguous numbers {total['ambiguous_numbers']}")
    print(f"wrote {out}/summary.json, per_stage.json  ({total['seconds']} s)")
    known = {}
    if args.known:
        for k in json.loads(Path(args.known).read_text()):
            known[(k["stage"], k["gen"], k["seed"])] = k["reason"]
    unknown = [x for x in total["answer_disagree"] if (x["stage"], x["gen"], x["seed"]) not in known]
    for x in total["answer_disagree"]:
        x["known"] = known.get((x["stage"], x["gen"], x["seed"]), "")
    (out / "summary.json").write_text(json.dumps(total, indent=1, ensure_ascii=False, sort_keys=True))
    print(f"answer disagreements: {len(total['answer_disagree'])}, of which listed as known generator defects "
          f"{len(total['answer_disagree']) - len(unknown)}; unexplained {len(unknown)}")
    for x in unknown[:20]:
        print(f"  UNEXPLAINED {x['stage']} gen {x['gen']} seed {x['seed']}: {x['detail']}")
    failed = total["verify_failed"] or total["draw_errors"] or unknown or total["lexpr"]["diverge"]
    return 1 if failed else 0


def main(argv: list | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="python -m olympiad_data.tool_records.ops.transcribe")
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gate", help="T-222: transcribe every draw, round-trip every span, report the residue")
    g.add_argument("--bands", default="2-6")
    g.add_argument("--stages", default="", help="extra stages, comma-separated (the pilots)")
    g.add_argument("--seeds", default="1-400")
    g.add_argument("--jobs", type=int, default=1)
    g.add_argument("--out", required=True)
    g.add_argument("--declare", default="", help="JSON {stage: {functions: [..], euler: bool, divisor_product: bool}}: "
                   "the declarations a lane would make, to measure the residue they resolve")
    g.add_argument("--known", default="", help="JSON list of {stage, gen, seed, reason}: answer disagreements "
                   "hand-checked as generator defects (the transcription is right, the DSL answer is not)")
    args = ap.parse_args(argv)
    return cmd_gate(args)


if __name__ == "__main__":
    raise SystemExit(main())
