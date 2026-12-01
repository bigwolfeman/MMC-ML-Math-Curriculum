r"""The typed comparator (STYLE.md §7) and the guess minus rule (STYLE.md §3).

Moved from `scripts/trace_design/lint_records.py` (identical code,
2026-09-26) so admission, evaluation and RL scoring read values the way the
linter does. `tests/tool_records/test_shared_parity.py` fails on any drift
until `lint_records.py` imports this module instead of its own copy.

A value is read from its text, never compared as bytes: `read_guess` reads a
guess (DSL notation, with an optional `read:` pattern), `read_stdout` reads a
program's one printed line, `lean_hole_value` reads a Lean hole, `same`
compares two values under an answer type, and `same_form` (v2.5) also
requires the printed value to have the guess's form.

Reading rules (REVIEW-2 M-7, B-4). A reader is a grader: `same` feeds
admission and the RL route `final_answer_exactness`, so a reader that
evaluates an answer pays for a copied question.

- `int`: an integer numeral and nothing else. Dashes fold to `-` first
  (`fold_dashes`), then: an optional sign, digits or groups of three joined by
  `,` (`1,476`), an optional trailing `°`. `2+3`, `10/2`, `5.0`, `18 × 82`,
  `(1,476)` are unreadable, never evaluated. Program output: sign and digits.
- `rational`: an integer numeral as above; a decimal `2,052.13`; `p/q` with
  `q > 1` and `gcd(p, q) = 1`; a mixed number `a b/c` with `0 < b < c` and
  `gcd(b, c) = 1`. The sign is on the front. `10/2`, `3/1`, `1/2+1/3` are
  unreadable. Program output: `p` or `p/q` in lowest terms, as `int`,
  `Fraction` and sympy print them.
- The same rules read a scalar `read:` capture when the lane's type is `int`
  or `rational`.
- `lexpr` (v2.3): an expression or one equation in one-letter names, Latin
  or Greek. The guess is tokenized (`dsl_to_lexpr`), so juxtaposed letters
  are a product (`kl` is `k*l`, not the name `kl`); every one-letter name is
  a symbol on both sides (`E`, `I` too); an equation equals an equation side
  by side. It takes no `read:` line.
- `realset` (Spec 03, T-302/T-303): a set of real numbers, read on both
  sides into a sympy set (`read_realset_guess`, `read_realset_output`). The
  guess is DSL: `x > −7`, `485 < x < 681`, `x ≤ −741` (LaTeX `leq` too),
  `y >= −28`, `x ≠ 3`, `x = −6, 11`, `x = 9 or x = 1`, `x < 3, x > 9`
  (comma-joined relations only when disjoint), `x = 19 ± √392`, a bare value
  list (LaTeX `log_{4}52`, `−2, −12`), interval notation
  (`(−∞, −3) ∪ (15, ∞)`, `[2, 5)`), `{8}`, `∅`; ` or ` and `∪` join parts.
  The program prints the sympy set (`Interval.open(-7, oo)`, `Union(...)`,
  `{-12, -2}`, `EmptySet`), a solver's list (a set of its elements) or one
  value. Two sets are the same when their intervals match one to one
  (endpoints by value, open ends equal) and their points as a multiset. It
  takes no `read:` line. The form rule (L95) is the value rule: sympy
  normalizes every element it reads (`√392` is `14*sqrt(2)`).
- `point` (Spec 03): a tuple of numbers, `(16, 253)`, `(0, −1,445)`,
  `(−1, −8/891)`: items split at `, ` so a thousands comma stays in its
  number. It takes no `read:` line.
- LaTeX in a guess (Spec 03 T-303/T-304, S3-CG). A `rational` guess may be
  `\frac{p}{q}` of two numerals with the sign in front (`−\frac{4}{5}`), under
  the `p/q` rules (lowest terms, `q > 1`). A plain `expr` guess (no `read:`
  line) that writes LaTeX (`3\sqrt{55}`, `\frac{x + 2}{x + 8}`, `11^{12}`,
  `\ln(12)/13`, `ln(79)/3`) is first rewritten into the DSL it spells
  (`latex_to_dsl`), so it reads as that DSL reads: a LaTeX answer is never
  read more leniently than the same answer in DSL notation. One stricter
  case: a guess that is one LaTeX power and nothing else (`11^{4}`) reads
  unevaluated, as `power` reads it, so neither `14641` nor `11**4` (which
  `expr` evaluates) has its form: such a lane needs `type: power` (N-42).
- `power` (S3-CG, DESIGN-GUIDE N-42): one power `b^{e}` whose form is the
  answer (the exponent rules of 6.9.x). Guess: an integer or a letter base
  (`(−2)^{3}` for a negative base), `^{e}` or `^e` with an integer exponent.
  Output: `b**e`, `b**(-e)`, `(-b)**e`, as `sympy.Pow(b, e, evaluate=False)`
  prints. Both read unevaluated (`sympy.Pow(..., evaluate=False)`); any other
  text reads as a plain value. `same` compares values (the power evaluated
  under `MAX_POW_BITS`); `same_form` also requires the same base and exponent,
  so `14641` is not the form of `11^{4}`, nor is `121^{2}`. No `read:` line.
- `family` (S3-CG): every integer point of a line, `x = −3 + 9t, y = 3 − 8t`,
  against the print of `sympy.diophantine`, `{(9*t_0 - 3, 3 - 8*t_0)}`. Each
  side reads as a family (a point at parameter 0 and a direction, integers):
  a guess of named components `name = a + bt` (put in the sorted order of the
  names, the order sympy gives the unknowns), a tuple of such expressions, a
  set that holds one such tuple, or the empty set (`∅`, `set()`,
  `EmptySet`). The parameter may have any name and there is one of it. Two
  families are equal when they are the same set of integer points: the
  directions are equal up to sign and the points differ by a whole multiple
  of the direction (`t -> -t` and `t -> t + k` are notation). A single point
  is not a family, and a direction twice as long is a different family.
  `read:` lines apply (`read: no integer solutions => set()`). The form is
  the value (as for `realset`).
- `decimal` (S3-DEC, ruling R-9, DESIGN-GUIDE N-61): a decimal numeral whose
  spelling is the answer: its value AND its scale (the digits after the
  point). Guess: a sign (ASCII or U+2212), digits or groups of three joined
  by `,`, an optional `.` and fraction digits (`9,700.20`, `−101.8`, `13`).
  Output: what `print` writes for a `decimal.Decimal`: a sign, digits with
  no comma and no leading zero, an optional `.` and fraction digits. A
  fraction (`847/125`), an exponent (`1E+1`, `9.4E+2`), `Infinity`, `NaN` and
  a comma are unreadable output. Two numerals are equal when their sign,
  digits and scale are equal (`decimal.Decimal.as_tuple`): `7.00` is not
  `7`, `9700.2` is not `9,700.20`, and a float print (`6.776000000000001`) is
  not `6.776`. The form is the value. No `read:` line.
- Every other type (`expr`, collections, `record` captures) is evaluated by
  `seval`, which is bounded: at most `MAX_TEXT` characters, a power whose
  result would pass `MAX_POW_BITS` bits (or whose exponent passes
  `MAX_SYMBOLIC_EXPONENT` over a non-rational base) is refused before it is
  computed, and division by zero is refused.
- Every exception raised while a text is read becomes `ValueError_` (a
  reject, with the original message). No reader lets another exception out.
- A `read:` template must use every capture of its pattern
  (`read_captures_unused`), so no part of a guess escapes the check.
"""
from __future__ import annotations

import ast
import re
from decimal import Decimal

from olympiad_data.core.text_norm import RENDER_MINUS, fold_dashes


def to_render_minus(text: str) -> str:
    """ASCII hyphen-minus -> U+2212 unless it is a word hyphen or an arrow.

    A '-' stays ASCII when both neighbours are letters (`first-order`,
    `negative-D`) or when it starts `->`. Every other '-' is a minus sign.
    Validated against every DSL answer drawn in the 13 families (STYLE.md §2).
    """
    out = []
    for i, ch in enumerate(text):
        if ch == "-":
            prev = text[i - 1] if i else ""
            nxt = text[i + 1] if i + 1 < len(text) else ""
            if nxt == ">" or (prev.isalpha() and nxt.isalpha()):
                out.append(ch)
            else:
                out.append(RENDER_MINUS)
        else:
            out.append(ch)
    return "".join(out)


def ambiguous_hyphens(text: str) -> list[str]:
    """REVIEW-1 m-5: places where the neighbour rule of `to_render_minus` is a
    guess. A `-` after a one-letter word (`x-y`) or between a digit and a
    letter (`2-adic`) could be a minus or a hyphen. No DSL answer has one in
    seeds 1-400 of the current families; if one appears the linter stops
    instead of choosing (L08)."""
    out = []
    for m in re.finditer(r"-", text):
        i = m.start()
        nxt = text[i + 1: i + 2]
        if nxt == ">":
            continue
        left = re.search(r"([A-Za-z]+|\d+)$", text[:i])
        if not left or not nxt.isalpha():
            continue
        if left.group(1).isdigit() or len(left.group(1)) == 1:
            out.append(text[max(0, i - 6): i + 6])
    return out


def _sympy():
    import sympy

    return sympy


class ValueError_(Exception):
    """The text cannot be read as a value of the type: a reject."""


# Bounds on evaluation (REVIEW-2 M-7). They are sizes, never times, so a read
# gives the same verdict on every machine.
MAX_TEXT = 4096  # characters in one text handed to `seval`
MAX_POW_BITS = 65536  # bits of an exact rational power's result
MAX_SYMBOLIC_EXPONENT = 256  # |exponent| over a symbolic, irrational or matrix base
MAX_ROOT_INDEX = 64  # denominator of a rational exponent (the root taken)


def seval(text: str, letters: bool = False):
    """Evaluate printed or DSL-derived text into exact Python/sympy values.

    Accepts Python literal syntax plus Fraction(...), Matrix(...), sqrt, pi, I,
    oo, Rational(...), sympy function calls and free symbols. Division of
    integers is exact. A float literal is an error: no record may produce one.

    `letters` (type `lexpr`, v2.3): every one-letter name is a symbol, `E`
    and `I` included (they are question letters there, not Euler's number
    and the imaginary unit), a longer name other than `pi` and `oo` is
    refused, and `Eq(a, b)` reads as an unevaluated equation.
    """
    sp = _sympy()
    if len(text) > MAX_TEXT:
        raise ValueError_(f"text of {len(text)} characters is longer than {MAX_TEXT}")
    try:
        tree = ast.parse(text.strip(), mode="eval")
    except (SyntaxError, ValueError, RecursionError, MemoryError) as exc:
        raise ValueError_(f"cannot parse {text!r}: {exc}") from None
    funcs = {
        "Fraction": lambda a, b=1: sp.Rational(a, b), "Rational": sp.Rational, "Integer": sp.Integer,
        "Matrix": lambda rows: sp.Matrix(rows), "sqrt": sp.sqrt, "set": lambda *a: set(*a),
        "Abs": sp.Abs, "abs": sp.Abs, "exp": sp.exp, "log": sp.log, "sin": sp.sin, "cos": sp.cos,
        "Max": sp.Max, "Min": sp.Min, "root": sp.root, "cbrt": sp.cbrt, "tan": sp.tan,
        "FiniteSet": lambda *a: set(a), "Interval": sp.Interval, "frozenset": lambda *a: set(*a),
    }
    consts = {"pi": sp.pi, "I": sp.I, "oo": sp.oo, "E": sp.E, "zoo": sp.zoo, "None": None, "True": True, "False": False}
    if letters:
        funcs = {"sqrt": sp.sqrt, "cbrt": sp.cbrt, "Rational": sp.Rational, "Eq": lambda a, b: sp.Eq(a, b, evaluate=False)}
        consts = {"pi": sp.pi, "oo": sp.oo}

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or node.value is None:
                return node.value
            if isinstance(node.value, int):
                return sp.Integer(node.value)
            if isinstance(node.value, str):
                return node.value
            raise ValueError_(f"float or complex literal {node.value!r} in {text!r}")
        if isinstance(node, ast.Tuple):
            return tuple(ev(e) for e in node.elts)
        if isinstance(node, ast.List):
            return [ev(e) for e in node.elts]
        if isinstance(node, ast.Set):
            return {_hashable(ev(e)) for e in node.elts}
        if isinstance(node, ast.Dict):  # v2.6: a map answer (`degrees=(a:1,b:0)` read through `{$0}`)
            if any(k is None for k in node.keys):
                raise ValueError_(f"dict unpacking in {text!r}")
            return {_hashable(ev(k)): ev(v) for k, v in zip(node.keys, node.values)}
        if isinstance(node, ast.UnaryOp):
            v = ev(node.operand)
            if isinstance(node.op, ast.USub):
                return -v
            if isinstance(node.op, ast.UAdd):
                return v
            raise ValueError_(f"operator {ast.dump(node.op)} in {text!r}")
        if isinstance(node, ast.BinOp):
            a, b = ev(node.left), ev(node.right)
            if isinstance(node.op, (ast.Div, ast.Mod)) and _is_zero(b):
                raise ValueError_(f"division by zero in {text!r}")
            if isinstance(node.op, ast.Pow):
                _check_power(a, b, text)
            ops = {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b,
                   ast.Div: lambda: sp.Rational(a, b) if _is_int(a) and _is_int(b) else a / b,
                   ast.Pow: lambda: a ** b, ast.Mod: lambda: a % b}
            for t, f in ops.items():
                if isinstance(node.op, t):
                    return f()
            raise ValueError_(f"operator {ast.dump(node.op)} in {text!r}")
        if isinstance(node, ast.Name):
            if node.id in consts:
                return consts[node.id]
            if letters and len(node.id) != 1:
                raise ValueError_(f"name {node.id!r} in {text!r}: a letter expression names one-letter symbols only")
            return sp.Symbol(node.id)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            name = node.func.id
            if name not in funcs:
                raise ValueError_(f"call to {name!r} in {text!r}")
            return funcs[name](*[ev(a) for a in node.args])
        raise ValueError_(f"unsupported syntax {ast.dump(node)[:60]} in {text!r}")

    try:
        value = ev(tree)
    except ValueError_:
        raise
    except Exception as exc:  # any failure to evaluate is a reject, never an escape (REVIEW-2 M-7)
        raise ValueError_(f"cannot evaluate {text!r}: {type(exc).__name__}: {exc}") from None
    if isinstance(value, sp.Basic) and value.has(sp.nan):
        raise ValueError_(f"{text!r} evaluates to nan")
    return value


def _is_zero(v) -> bool:
    sp = _sympy()
    return isinstance(v, sp.Basic) and v.is_number and v.is_zero is True


def _check_power(base, exp, text: str) -> None:
    """Refuse a power before it is computed when its result is too large to
    be an answer (REVIEW-2 M-7: `9^9^9` hung). The rule reads only sizes, so
    it gives the same verdict on every machine."""
    sp = _sympy()
    if not isinstance(exp, sp.Basic) or not exp.is_number:
        return  # a symbolic exponent (`2^n`) stays symbolic; it is not computed
    if not exp.is_Rational:
        if not exp.is_finite:
            raise ValueError_(f"non-finite exponent in {text!r}")
        if abs(complex(sp.N(exp, 15))) > MAX_SYMBOLIC_EXPONENT:
            raise ValueError_(f"exponent {exp} passes {MAX_SYMBOLIC_EXPONENT} in {text!r}")
        return
    p, q = abs(int(exp.p)), int(exp.q)
    if q > MAX_ROOT_INDEX:
        raise ValueError_(f"root index {q} passes {MAX_ROOT_INDEX} in {text!r}")
    if isinstance(base, sp.Basic) and base.is_Rational:
        if abs(base.p) <= 1 and base.q == 1:
            return  # 0, 1, -1 to any power stay small
        bits = max(int(base.p).bit_length(), int(base.q).bit_length())
        if bits * p > MAX_POW_BITS * q:
            raise ValueError_(f"power result near {bits * p // q} bits passes {MAX_POW_BITS} in {text!r}")
        return
    if p > MAX_SYMBOLIC_EXPONENT * q:
        raise ValueError_(f"exponent {exp} passes {MAX_SYMBOLIC_EXPONENT} over a non-rational base in {text!r}")


def _is_int(v) -> bool:
    sp = _sympy()
    return isinstance(v, sp.Integer)


def _hashable(v):
    """A set element: a list becomes a tuple, a set a frozenset (a set of sets is a DSL answer shape)."""
    if isinstance(v, list):
        return tuple(_hashable(x) for x in v)
    if isinstance(v, set):
        return frozenset(_hashable(x) for x in v)
    return v


THOUSANDS = re.compile(r"(?<![\d.])-?\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d,])")


def dsl_to_python(text: str, *, scalar: bool, mixed: bool = False) -> str:
    """Rewrite DSL answer notation into the seval language (STYLE.md §8.3)."""
    s = fold_dashes(text).strip()
    s = s.replace("\\{", "{").replace("\\}", "}").replace("∅", "set()")
    s = s.replace("°", "")
    s = s.replace("π", "pi").replace("∞", "oo").replace("×", "*").replace("·", "*").replace("÷", "/")
    s = s.replace("^", "**")
    s = re.sub(r"√(\d{1,3}(?:,\d{3})+)(?![\d,])", lambda m: "√" + m.group(1).replace(",", ""), s)
    if scalar:
        s = THOUSANDS.sub(lambda m: m.group(0).replace(",", ""), s)
    s = re.sub(r"√\(", "sqrt(", s)
    s = re.sub(r"√(\d+|[A-Za-z]\w*)", r"sqrt(\1)", s)
    if mixed:
        m = re.fullmatch(r"(-?)(\d+) (\d+/\d+)", s)
        if m:
            s = f"{m.group(1)}({m.group(2)} + {m.group(3)})"
    s = re.sub(r"(\d+\.\d+)", r"Rational('\1')", s)
    s = re.sub(r"(\d)\s*(sqrt|pi|[A-Za-z(])", r"\1*\2", s)
    s = re.sub(r"\)\s*(\(|sqrt|[A-Za-z0-9])", r")*\1", s)
    return s


# `word` is tried before `let`: the Greek class α-ω contains π (U+03C0), and π
# is the constant, never a question letter (STYLE §8.4.3; W2C 2026-09-28 found
# `2×π` read as the product of 2 and a symbol π).
_LEXPR_TOKEN = re.compile(r"\s*(?:(?P<num>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)|(?P<word>√|∛|π)"
                          r"|(?P<let>[A-Za-zΑ-ΡΣ-Ωα-ω])|(?P<pow>[²³])|(?P<op>\*\*|[-+*/()=^]))")
_LEXPR_OPERAND_END = {"num", "let", "pi", ")", "pow"}
_LEXPR_OPERAND_START = {"num", "let", "pi", "sqrt", "cbrt", "("}


def dsl_to_lexpr(text: str) -> str:
    """A `lexpr` guess (v2.3) in the seval language, `letters=True`.

    The DSL writes a product of letters by juxtaposition (`kl`, `(P − m)H`,
    `−1/4e`, `−3ν`), which `dsl_to_python` cannot read: it inserts `*` only
    after a digit or `)` and before a Latin letter, so `kl` became one symbol
    and `−3ν` did not parse. Here each letter is a token, and `*` goes between
    an operand's end (a number, a letter, π, `)`, a power `²`) and an
    operand's start (a number, a letter, π, √, `(`), except a number right
    after a letter (`x2` is refused: a subscript or a product, the text cannot
    say). `√(…)` and `√x` are `sqrt`, `∛(…)` and `∛x` are `cbrt`, `π` is `pi`, `²`/`³` powers, `^` is `**`,
    thousands commas fold. One top-level `=` makes an equation
    `Eq(lhs, rhs)`. The multiplication binds as Python reads the result:
    `−1/4e` is `(−1/4)·e`, the DSL's meaning (5.10.3 seed 5)."""
    s = fold_dashes(text).strip()
    s = s.replace("×", "*").replace("·", "*").replace("÷", "/")
    toks, pos = [], 0
    while pos < len(s):
        m = _LEXPR_TOKEN.match(s, pos)
        if not m or m.end() == pos:
            raise ValueError_(f"cannot read {text!r} as a letter expression at {s[pos:pos + 8]!r}")
        pos = m.end()
        if m.group("num"):
            toks.append(("num", m.group("num").replace(",", "")))
        elif m.group("let"):
            toks.append(("let", m.group("let")))
        elif m.group("word"):
            toks.append({"√": ("sqrt", "sqrt"), "∛": ("cbrt", "cbrt"), "π": ("pi", "pi")}[m.group("word")])
        elif m.group("pow"):
            toks.append(("pow", "**2" if m.group("pow") == "²" else "**3"))
        else:
            op = m.group("op")
            toks.append((op if op in "()" else "op", "**" if op == "^" else op))
    sides, prev = [[]], None
    for i, (kind, val) in enumerate(toks):
        if kind == "op" and val == "=":
            if len(sides) > 1:
                raise ValueError_(f"{text!r} has more than one `=`")
            sides.append([])
            prev = None
            continue
        if prev in _LEXPR_OPERAND_END and kind in _LEXPR_OPERAND_START:
            if prev == "let" and kind == "num":
                raise ValueError_(f"{text!r}: a number right after a letter is a subscript or a product; the text does not say which")
            sides[-1].append("*")
        if kind in ("sqrt", "cbrt"):
            sign = "√" if kind == "sqrt" else "∛"
            nxt = toks[i + 1][0] if i + 1 < len(toks) else None
            if nxt not in {"(", "num", "let"}:
                raise ValueError_(f"{text!r}: {sign} takes a number, a letter or a parenthesis")
            if nxt == "(":
                sides[-1].append(kind)
            else:  # √x, ∛12: the operand is the next token alone
                sides[-1].append(kind + "(")
                toks[i + 1] = (toks[i + 1][0], toks[i + 1][1] + ")")
            prev = kind
            continue
        if kind == "num" and "." in val:
            val = f"Rational('{val}')"
        sides[-1].append(val)
        prev = kind
    for side in sides:
        if not side:
            raise ValueError_(f"{text!r} has an empty side")
    parts = [" ".join(side) for side in sides]
    return f"Eq({parts[0]}, {parts[1]})" if len(parts) == 2 else parts[0]


def seval_rational_str(s: str):
    sp = _sympy()
    return sp.Rational(s)


# ---------------------------------------------------------------- numerals (REVIEW-2 M-7)
_DIGITS = r"(?:\d{1,3}(?:,\d{3})+|\d+)"  # `1,476` in a guess; digits alone otherwise
_INT_GUESS = re.compile(rf"(?P<sign>[+-]?)(?P<n>{_DIGITS})°?")
_RATIONAL_GUESS = re.compile(
    rf"(?P<sign>[+-]?)(?:"
    rf"(?P<whole>{_DIGITS}) (?P<mnum>{_DIGITS})/(?P<mden>{_DIGITS})"  # mixed `3 11/12`
    rf"|(?P<num>{_DIGITS})/(?P<den>{_DIGITS})"  # `p/q`
    rf"|(?P<ip>{_DIGITS})\.(?P<fp>\d+)"  # decimal `2,052.13`
    rf"|(?P<int>{_DIGITS})"  # integer
    rf")°?"
)
_INT_OUT = re.compile(r"(?P<sign>[+-]?)(?P<n>\d+)")
_RATIONAL_OUT = re.compile(r"(?P<sign>[+-]?)(?P<num>\d+)(?:/(?P<den>\d+))?")


def _numeral(text: str) -> int:
    digits = text.replace(",", "")
    if len(digits) > MAX_TEXT:
        raise ValueError_(f"numeral of {len(digits)} digits is longer than {MAX_TEXT}")
    return int(digits)


def _lowest_terms(num: int, den: int, text: str) -> None:
    from math import gcd

    if den == 0:
        raise ValueError_(f"zero denominator in {text!r}")
    if den == 1:
        raise ValueError_(f"{text!r} has denominator 1: an integer is written without it")
    if gcd(num, den) != 1:
        raise ValueError_(f"{text!r} is not in lowest terms: an unreduced fraction is unevaluated")


def read_int(text: str):
    """An `int` guess (or a scalar `read:` capture typed `int`): an integer
    numeral after the dash fold, never an expression (REVIEW-2 M-7)."""
    sp = _sympy()
    s = fold_dashes(text).strip()
    m = _INT_GUESS.fullmatch(s)
    if not m:
        raise ValueError_(f"{text!r} is not an integer numeral")
    n = _numeral(m.group("n"))
    return sp.Integer(-n if m.group("sign") == "-" else n)


_LATEX_FRAC = re.compile(rf"(?P<sign>[+-]?)\\frac\{{(?P<num>{_DIGITS})\}}\{{(?P<den>{_DIGITS})\}}")


def read_rational(text: str):
    """A `rational` guess: an integer, a decimal, `p/q` in lowest terms with
    `q > 1` (also written `\\frac{p}{q}`, sign in front), or a mixed number
    `a b/c` with `0 < b < c` in lowest terms. Never an expression (REVIEW-2 M-7)."""
    sp = _sympy()
    s = fold_dashes(text).strip()
    frac = _LATEX_FRAC.fullmatch(s)
    if frac:  # `\frac{4}{5}` is the numeral `4/5`, read under the same rules (lowest terms, q > 1)
        s = f"{frac.group('sign')}{frac.group('num')}/{frac.group('den')}"
    m = _RATIONAL_GUESS.fullmatch(s)
    if not m:
        raise ValueError_(f"{text!r} is not a rational numeral")
    if m.group("whole") is not None:
        whole, num, den = _numeral(m.group("whole")), _numeral(m.group("mnum")), _numeral(m.group("mden"))
        _lowest_terms(num, den, text)
        if not 0 < num < den:
            raise ValueError_(f"{text!r} is not a mixed number: its fraction is not proper")
        v = whole + sp.Rational(num, den)
    elif m.group("num") is not None:
        num, den = _numeral(m.group("num")), _numeral(m.group("den"))
        _lowest_terms(num, den, text)
        v = sp.Rational(num, den)
    elif m.group("ip") is not None:
        frac = m.group("fp")
        if len(frac) > MAX_TEXT:
            raise ValueError_(f"decimal of {len(frac)} places is longer than {MAX_TEXT}")
        v = sp.Rational(_numeral(m.group("ip"))) + sp.Rational(int(frac), 10 ** len(frac))
    else:
        v = sp.Integer(_numeral(m.group("int")))
    return -v if m.group("sign") == "-" else v


def _read_scalar_output(text: str, typ: str):
    """A program's printed `int` or `rational`: the digits `print` writes for
    an `int`, a `Fraction` or a sympy `Rational`, nothing else."""
    sp = _sympy()
    s = text.strip()
    if typ == "int":
        m = _INT_OUT.fullmatch(s)
        if not m:
            raise ValueError_(f"output {text!r} is not an integer")
        n = _numeral(m.group("n"))
        return sp.Integer(-n if m.group("sign") == "-" else n)
    m = _RATIONAL_OUT.fullmatch(s)
    if not m:
        raise ValueError_(f"output {text!r} is not an integer or p/q")
    num = _numeral(m.group("num"))
    if m.group("den") is None:
        v = sp.Integer(num)
    else:
        den = _numeral(m.group("den"))
        _lowest_terms(num, den, text)
        v = sp.Rational(num, den)
    return -v if m.group("sign") == "-" else v


_STRICT_SCALAR = {"int": read_int, "rational": read_rational}


# ---------------------------------------------------------------- `read:` patterns (STYLE §7)
_READ_CAPTURE = re.compile(r"\$(\d+)")


def _split_read(read: str) -> tuple:
    if "=>" not in read:
        raise ValueError_(f"read line {read!r} has no `=>`")
    pattern, template = [x.strip() for x in read.split("=>", 1)]
    return pattern, template


def read_captures_unused(read: str) -> list:
    """The captures (`$k`) of a `read:` pattern that its template never uses,
    in pattern order. A non-empty list means part of the guess is never
    compared (REVIEW-2 B-4: 24.10 `3+$0+x+$1 => $0`). The linter reports it;
    `read_guess` refuses to read through such a line."""
    pattern, template = _split_read(read)
    used = set(_READ_CAPTURE.findall(template))
    out = []
    for k in _READ_CAPTURE.findall(pattern):
        if k not in used and f"${k}" not in out:
            out.append(f"${k}")
    return out


def list_slots(template: str) -> set:
    """The captures `$k` a `read:` template places directly inside `[ ]` or
    `{ }`: its list (and, v2.6, map) slots."""
    return set(re.findall(r"[\[{]\s*\$(\d+)\s*[\]}]", template))


def read_line_regex(read: str) -> tuple:
    """`read_pattern_regex` of a whole `read:` line: a capture that is a list
    slot of the template may be empty (v2.6: `intersection=[$1]` reads the
    guess `intersection=[]` as the empty collection)."""
    pattern, template = _split_read(read)
    return read_pattern_regex(pattern, empty=list_slots(template))


def read_pattern_regex(pattern: str, empty: set = frozenset()) -> tuple:
    """The one regex a `read:` pattern (or a pattern outcome label) means:
    literal text escaped exactly as written (spaces count), `$k` a lazy
    capture, a repeated `$k` a backreference. Returns (anchored regex source,
    the capture numbers). `lane_spec` selects a read line with this same
    regex, so the line it selects is the line this module can read. A capture
    in `empty` (the list slots of the line's template, `read_line_regex`) may
    match the empty text; every other capture takes at least one character."""
    seen: list = []
    rx_parts = []
    for part in re.split(r"(\$\d+)", fold_dashes(pattern)):
        if not part:
            continue
        cap = re.fullmatch(r"\$(\d+)", part)
        if cap:
            k = cap.group(1)
            rx_parts.append(f"(?P=s{k})" if k in seen else (f"(?P<s{k}>.*?)" if k in empty else f"(?P<s{k}>.+?)"))
            if k not in seen:
                seen.append(k)
        else:
            rx_parts.append(re.escape(part))
    return "^" + "".join(rx_parts) + "$", set(seen)


def _read_through(guess: str, typ: str, read: str):
    pattern, template = _split_read(read)
    unused = read_captures_unused(read)
    if unused:
        raise ValueError_(f"read line {read!r}: capture(s) {', '.join(unused)} never reach the template, so that part of the guess is not compared")
    missing = sorted(set(_READ_CAPTURE.findall(template)) - set(_READ_CAPTURE.findall(pattern)), key=int)
    if missing:
        raise ValueError_(f"read line {read!r}: the template uses ${', $'.join(missing)}, which the pattern does not capture")
    rx, seen = read_line_regex(read)
    g = fold_dashes(guess).strip()
    m = re.match(rx, g) or re.match(rx.replace(".+?)", ".+)").replace(".*?)", ".*)"), g)
    if not m:
        raise ValueError_(f"guess {guess!r} does not match read pattern {pattern!r}")
    strict = _STRICT_SCALAR.get(typ)
    out = template
    for k in sorted(seen, key=int, reverse=True):
        slot = m.group(f"s{k}")
        quoted = f"'${k}'"
        if quoted in out:
            out = out.replace(quoted, repr(slot))
            continue
        listy = re.search(r"[\[{]\s*\$" + k + r"\s*[\]}]", template)
        if strict is not None:
            if listy:
                raise ValueError_(f"read slot ${k} is a collection slot under the scalar type {typ!r}")
            v = strict(slot)
            text = str(v.p) if v.q == 1 else f"Rational({v.p}, {v.q})"
        else:
            text = dsl_to_python(slot, scalar=not listy)
            if listy:
                text = quote_names(text)
                if not text.strip() and re.search(r"\{\s*\$" + k + r"\s*\}", template):
                    out = re.sub(r"\{\s*\$" + k + r"\s*\}", "set()", out)  # `{}` would be a dict: the empty capture is the empty set
                    continue
            if not listy and isinstance(seval(text), (tuple, list, set, dict)):
                raise ValueError_(f"read slot ${k} = {slot!r} reads as a collection; put it in [ ] or {{ }} in the template")
        out = re.sub(r"\$" + k + r"(?!\d)", (f"({text})" if not listy else text).replace("\\", "\\\\"), out)
    return seval(out)


# A name atom of a list or map slot (v2.6): a letter, then letters, digits or
# `_`, standing alone between delimiters (`,` `:` `;` or a bracket that is not
# a call's). `pi` and `oo` are what `dsl_to_python` writes for the glyphs `π`
# and `∞`, so they stay constants.
_NAME_TOKEN = re.compile(r"[A-Za-zΑ-ΡΣ-Ωα-ω][A-Za-z0-9_Α-ΡΣ-Ωα-ω]*")
_NOT_NAMES = frozenset({"pi", "oo", "True", "False", "None"})


def quote_names(text: str) -> str:
    """The text of a list or map slot with every bare name atom quoted (v2.6,
    STYLE §7): `a,b,(a,c)` -> `'a','b',('a','c')`, `a:1,b:0` -> `'a':1,'b':0`.
    A name is data there (a set element, a vertex, a map key), never an
    unknown: the program holds it as a string, and `E`, `I` are names, not
    Euler's number and the imaginary unit. An atom inside an expression or a
    call (`2*a`, `x + 1`, `sqrt(a)`, `Max(a, b)`) is not bare and keeps its
    reading."""
    out, stack, i, n = [], [], 0, len(text)
    while i < n:
        ch = text[i]
        if ch in "([{":
            prev = text[:i].rstrip()[-1:]
            stack.append("call" if ch == "(" and (prev.isalnum() or prev in "_)]") else "group")
            out.append(ch)
            i += 1
            continue
        if ch in ")]}":
            if stack:
                stack.pop()
            out.append(ch)
            i += 1
            continue
        m = _NAME_TOKEN.match(text, i)
        if m and not (i and (text[i - 1].isalnum() or text[i - 1] in "_'\"")):
            name, j = m.group(0), m.end()
            before = text[:i].rstrip()[-1:]
            after = text[j:].lstrip()[:1]
            bare = (before in ("", ",", ":", ";", "(", "[", "{") and after in ("", ",", ":", ";", ")", "]", "}")
                    and not (stack and stack[-1] == "call") and name not in _NOT_NAMES)
            out.append(repr(name) if bare else name)
            i = j
            continue
        if ch in "'\"":  # an already quoted string passes through whole
            j = text.find(ch, i + 1)
            j = n - 1 if j < 0 else j
            out.append(text[i:j + 1])
            i = j + 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def read_guess(guess: str, typ: str, read: str | None):
    """The guess as a typed value (STYLE.md §7, §8.3; reading rules in the
    module docstring). Raises `ValueError_` for any guess it cannot read."""
    if len(guess) > MAX_TEXT:
        raise ValueError_(f"guess of {len(guess)} characters is longer than {MAX_TEXT}")
    if typ == "lexpr":
        if read:
            raise ValueError_("type lexpr reads the whole guess; it takes no `read:` line")
        return _check_lexpr(seval(dsl_to_lexpr(guess), letters=True), guess)
    if typ in _NO_READ_TYPES:
        if read:
            raise ValueError_(f"type {typ} reads the whole guess; it takes no `read:` line")
        return _NO_READ_TYPES[typ](guess)
    if typ == "family":  # a `read:` line (`no integer solutions => set()`) builds a value; it must be a family
        return as_family(_read_through(guess, typ, read), guess) if read else read_family_guess(guess)
    if typ == "decimals":
        return read_decimals_guess(guess, read)
    if read:
        return _read_through(guess, typ, read)
    if typ == "label":
        return fold_dashes(guess).strip()
    if typ in _STRICT_SCALAR:
        return _STRICT_SCALAR[typ](guess)
    scalar = typ == "expr"
    if scalar and _LATEX_IN_GUESS.search(guess):
        if _POWER_GUESS.fullmatch(fold_dashes(guess).strip()):
            # `11^{4}` alone is an answer whose form is the power (N-42): it reads unevaluated, so under `expr` no
            # print matches its form (L95, `answer_form_mismatch`); a power lane is typed `power`
            return read_power_guess(guess)
        return seval(dsl_to_python(latex_to_dsl(guess), scalar=True))
    return seval(dsl_to_python(guess, scalar=scalar))


def _check_lexpr(v, text: str):
    """A `lexpr` value is one sympy expression or one equation."""
    sp = _sympy()
    if isinstance(v, sp.Equality) or (isinstance(v, sp.Expr) and not isinstance(v, bool)):
        return v
    raise ValueError_(f"{text!r} is not a letter expression or an equation")


def read_stdout(stdout: str, typ: str):
    text = stdout.rstrip("\n")
    if "\n" in text:
        raise ValueError_("program printed more than one line")
    if len(text) > MAX_TEXT:
        raise ValueError_(f"output of {len(text)} characters is longer than {MAX_TEXT}")
    if typ == "label":
        return fold_dashes(text).strip()
    if typ == "decimal":  # the one type whose answer is a decimal numeral: the point is the answer's, not a float's
        return read_decimal_output(text)
    if typ == "decimals":  # several decimal numerals on one line, `print(a, b)` (maintainer 2026-10-05, 6.12.2)
        return read_decimals_output(text)
    if re.search(r"(?<![\w'])\d+\.\d+", text) and "Rational(" not in text:
        raise ValueError_(f"decimal point in output {text!r}: a float reached the answer")
    if typ in _STRICT_SCALAR:
        return _read_scalar_output(text, typ)
    if typ == "realset":
        return read_realset_output(text)
    if typ == "point":
        return _as_point(seval(text), text)
    if typ == "power":
        return read_power_output(text)
    if typ == "family":
        return read_family_output(text)
    if typ == "lexpr":
        return _check_lexpr(seval(text, letters=True), text)
    return seval(text)


def canon(v, typ: str):
    sp = _sympy()
    if isinstance(v, sp.MatrixBase):
        rows = v.tolist()
        if typ == "vector":
            return [x for row in rows for x in row]
        return rows
    if isinstance(v, (list, tuple)):
        return type(v)(canon(x, typ) for x in v) if not isinstance(v, tuple) else tuple(canon(x, typ) for x in v)
    if isinstance(v, (set, frozenset)):
        return {_hashable(canon(x, typ)) for x in v}
    if isinstance(v, dict):
        return {_hashable(canon(k, typ)): canon(x, typ) for k, x in v.items()}
    return v


def same(a, b, typ: str) -> bool:
    sp = _sympy()
    if typ == "realset":
        return _same_realset(a, b)
    if typ == "family":
        return isinstance(a, Family) and isinstance(b, Family) and a.same_points(b)
    if typ == "power":
        return same(_power_value(a), _power_value(b), "expr")
    if typ == "decimal":  # the numeral is the answer: sign, digits and scale (`7.00` is not `7`)
        return isinstance(a, Decimal) and isinstance(b, Decimal) and a.as_tuple() == b.as_tuple()
    if typ == "decimals":  # a solution set of numerals: the same numerals, each with its scale, in any order
        return _same_decimals(a, b)
    a, b = canon(a, typ), canon(b, typ)
    if typ == "set":
        a = list(a) if isinstance(a, (list, tuple, set)) else [a]
        b = list(b) if isinstance(b, (list, tuple, set)) else [b]
        return _multimatch(a, b)
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, str) or isinstance(b, str):
        return isinstance(a, str) and isinstance(b, str) and fold_dashes(a).strip() == fold_dashes(b).strip()
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, dict) or isinstance(b, dict):  # v2.6: a map equals a map entry by entry
        if not (isinstance(a, dict) and isinstance(b, dict)):
            return False
        return _pairs_match(list(a.items()), list(b.items()), lambda x, y: same(x, y, "scalar"))
    if isinstance(a, (set, frozenset)) or isinstance(b, (set, frozenset)):
        if not (isinstance(a, (set, frozenset)) and isinstance(b, (set, frozenset))):
            return False
        return _multimatch(list(a), list(b))
    if isinstance(a, (list, tuple)) or isinstance(b, (list, tuple)):
        if not (isinstance(a, (list, tuple)) and isinstance(b, (list, tuple))) or len(a) != len(b):
            return False
        return all(same(x, y, "scalar") for x, y in zip(a, b))
    if isinstance(a, sp.Equality) or isinstance(b, sp.Equality):
        # An equation (`lexpr`, v2.3) equals an equation side by side: the
        # DSL writes `υ = −10r − 2`, the dependent letter first, and a
        # program that prints `Eq(-10*r - 2, υ)` states a different form.
        if not (isinstance(a, sp.Equality) and isinstance(b, sp.Equality)):
            return False
        return same(a.lhs, b.lhs, "scalar") and same(a.rhs, b.rhs, "scalar")
    if typ == "int" and not (isinstance(a, sp.Integer) and isinstance(b, sp.Integer)):
        return False
    try:
        a, b = sp.sympify(a), sp.sympify(b)
        if a.is_Rational and b.is_Rational:
            return a == b
        if a.is_infinite or b.is_infinite:  # oo - oo is nan, never 0 (v2.1, bug 1: a `⊤` hole)
            return a == b
        return bool(sp.simplify(a - b) == 0)
    except Exception:
        return False


def same_form(a, b, typ: str) -> bool:
    """`same`, and the printed value is in the guess's form (v2.5, L95).

    The boxed answer transcribes what the program printed. A value-equal print
    in another form hides a step between the print and the box: `Factor
    20x^3 + 28x^2` printing `20*x**3 + 28*x**2`, a change of base printing
    `log(3125)/log(5)` for 5, a rationalize question printing the fraction it
    was given. Form is sympy structure after `signsimp` on both sides, so where
    a sign sits (`-E/(V - λ)` against `E/(λ − V)`) is notation, not form. A
    one-element list or tuple reads as its element (`[-2]` against `−2`).
    `int`, `rational` and string values have one form, so `same` decides them.
    """
    if not same(a, b, typ):
        return False
    if typ in {"realset", "family", "decimal", "decimals"}:  # the form is the value: sympy normalized every element when it
        return True                             # read it; a family's parameter name, sign and offset are notation;
                                                # a decimal's scale is already part of `same`
    if typ == "power":  # the answer is the power: the same base and exponent, not only the value (N-42)
        return _power_form(a) == _power_form(b)
    return _form_equal(canon(a, typ), canon(b, typ))


def _form_equal(a, b) -> bool:
    sp = _sympy()
    for x, y in ((a, b), (b, a)):
        if isinstance(x, (list, tuple)) and len(x) == 1 and not isinstance(y, (list, tuple, set, frozenset)):
            return _form_equal(x[0], y)
    if isinstance(a, (list, tuple, set, frozenset)) and isinstance(b, (list, tuple, set, frozenset)):
        if len(a) != len(b):
            return False
        if isinstance(a, (set, frozenset)) or isinstance(b, (set, frozenset)):
            rest = list(b)
            for x in a:
                for j, y in enumerate(rest):
                    if _form_equal(x, y):
                        del rest[j]
                        break
                else:
                    return False
            return True
        return all(_form_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, sp.Equality) and isinstance(b, sp.Equality):
        return _form_equal(a.lhs, b.lhs) and _form_equal(a.rhs, b.rhs)
    if isinstance(a, dict) and isinstance(b, dict):
        return _pairs_match(list(a.items()), list(b.items()), _form_equal)
    if isinstance(a, (bool, str, dict)) or isinstance(b, (bool, str, dict)) or a is None or b is None:
        return a == b
    return sp.signsimp(sp.sympify(a)) == sp.signsimp(sp.sympify(b))


def _pairs_match(a: list, b: list, eq) -> bool:
    """Two maps' (key, value) lists match one to one: each key and its value
    equal under `eq`."""
    if len(a) != len(b):
        return False
    rest = list(b)
    for ka, va in a:
        for j, (kb, vb) in enumerate(rest):
            if eq(ka, kb) and eq(va, vb):
                del rest[j]
                break
        else:
            return False
    return True


def _multimatch(a: list, b: list) -> bool:
    if len(a) != len(b):
        return False
    rest = list(b)
    for x in a:
        for j, y in enumerate(rest):
            if same(x, y, "scalar"):
                del rest[j]
                break
        else:
            return False
    return True


# ---------------------------------------------------------------- sets of reals and points (Spec 03 T-302/T-303)
#
# `realset` and `point` read the prints the op compiler makes canonical: a set
# of reals printed as the sympy set, never as its `.args` (DESIGN-GUIDE N-27),
# and a point printed as a tuple. Grammar in the module docstring.

_LATEX_WORDS = (
    (r"\text{ or }", " or "), (r"\text{or}", " or "), (r"\left", ""), (r"\right", ""), (r"\cdot", "*"),
    (r"\leq", "<="), (r"\geq", ">="), (r"\neq", "!="), (r"\le", "<="), (r"\ge", ">="), (r"\lt", "<"), (r"\gt", ">"),
    (r"\pm", "±"), (r"\infty", "∞"), (r"\cup", "∪"), (r"\emptyset", "∅"), (r"\varnothing", "∅"), (r"\ln", "log"),
    ("≤", "<="), ("≥", ">="), ("≠", "!="), ("∞", "oo"),
)
_REL_SPLIT = re.compile(r"\s*(<=|>=|!=|<|>|=)\s*")
_VARIABLE = re.compile(r"[A-Za-zΑ-ΡΣ-Ωα-ω]")
_THOUSANDS_COMMA = re.compile(r",\d{3}(?!\d)")


def _split_items(text: str) -> list:
    """The items of a list at its top-level commas; a comma before exactly three
    digits is a thousands comma (`2,500`), a comma inside brackets belongs to a call."""
    out, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == "," and depth == 0 and not _THOUSANDS_COMMA.match(text, i):
            out.append(text[start:i].strip())
            start = i + 1
    out.append(text[start:].strip())
    return out


def _latex_braces(s: str, i: int) -> tuple:
    """(content, end) of the `{...}` group that opens at s[i]."""
    if i >= len(s) or s[i] != "{":
        raise ValueError_(f"expected `{{` at {s[i:i + 8]!r}")
    depth = 0
    for j in range(i, len(s)):
        depth += {"{": 1, "}": -1}.get(s[j], 0)
        if depth == 0:
            return s[i + 1:j], j + 1
    raise ValueError_(f"unclosed `{{` in {s!r}")


# A guess that writes LaTeX: a command (`\frac`, `\sqrt`, `\ln`; not the set braces `\{ \}`), a braced
# exponent `^{12}`, or the natural log written `ln(` (6.10.6's DSL).
_LATEX_IN_GUESS = re.compile(r"\\[A-Za-z]|\^\{|(?<![A-Za-z])ln\(")
_BARE_LN = re.compile(r"(?<![A-Za-z])ln\(")


def latex_to_dsl(text: str) -> str:
    r"""A guess's LaTeX (`\frac{a}{b}`, `\sqrt{a}`, `\log_{b}a`, `\ln(a)`, `ln(a)`,
    `a^{e}`) in the DSL notation `dsl_to_python` reads, dashes folded. A LaTeX
    command with no reading is refused (`ValueError_`)."""
    return _latex_to_dsl(fold_dashes(text).strip())


def _latex_to_dsl(s: str) -> str:
    r"""The LaTeX an answer writes (`\frac`, `\sqrt`, `\log_{b}`, `^{e}`, `\ln`) in the DSL `dsl_to_python` reads."""
    for a, b in _LATEX_WORDS:
        s = s.replace(a, b)
    s = _BARE_LN.sub("log(", s)
    out, i = [], 0
    while i < len(s):
        if s.startswith("^{", i):  # `11^{12}`, `4^{−3}`: the braced exponent is one group
            arg, i = _latex_braces(s, i + 1)
            out.append(f"^({_latex_to_dsl(arg)})")
        elif s.startswith(r"\frac", i):
            num, i = _latex_braces(s, i + 5)
            den, i = _latex_braces(s, i)
            out.append(f"(({_latex_to_dsl(num)})/({_latex_to_dsl(den)}))")
        elif s.startswith(r"\sqrt", i):
            arg, i = _latex_braces(s, i + 5)
            out.append(f"sqrt({_latex_to_dsl(arg)})")
        elif s.startswith(r"\log_", i):
            i += 5
            if i < len(s) and s[i] == "{":
                base, i = _latex_braces(s, i)
            else:
                base, i = s[i], i + 1
            m = re.match(r"\(|\d+(?:\.\d+|/\d+)?|[A-Za-z]", s[i:])  # `\log_{7}1/90` is log_7(1/90), the DSL's reading
            if not m:
                raise ValueError_(f"`\\log_{{{base}}}` takes a number, a letter or a parenthesis in {s!r}")
            if m.group(0) == "(":
                depth, j = 0, i
                for j in range(i, len(s)):
                    depth += {"(": 1, ")": -1}.get(s[j], 0)
                    if depth == 0:
                        break
                arg, i = s[i + 1:j], j + 1
            else:
                arg, i = m.group(0), i + m.end()
            out.append(f"log({_latex_to_dsl(arg)}, {_latex_to_dsl(base)})")
        elif s[i] == "\\":
            m = re.match(r"\\[A-Za-z]+", s[i:])
            raise ValueError_(f"LaTeX command {m.group(0) if m else s[i:i + 4]!r} in {s!r} has no reading")
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def _real(text: str):
    """One real number of a set, read by `dsl_to_python` (thousands commas fold)."""
    sp = _sympy()
    v = seval(dsl_to_python(text, scalar=True))
    if not isinstance(v, sp.Expr) or v.free_symbols or v.is_extended_real is False:
        raise ValueError_(f"{text!r} is not a real number")
    return v


def _reals(text: str) -> list:
    """The values of a list `a, b ± c`: an item with `±` is two values, one with
    `+` and one with `-` in its place (`(−37 ± √1)/2`, `±3`)."""
    out = []
    for item in _split_items(text.strip()):
        if not item:
            raise ValueError_(f"empty item in {text!r}")
        if item.count("±") > 1:
            raise ValueError_(f"{item!r} has more than one `±`")
        out += [_real(item.replace("±", sign)) for sign in "-+"] if "±" in item else [_real(item)]
    return out


def _ray(op: str, bound, var_left: bool):
    sp = _sympy()
    if not var_left:
        op = {"<": ">", ">": "<", "<=": ">=", ">=": "<=", "!=": "!="}[op]
    if op == "<":
        return sp.Interval.open(-sp.oo, bound)
    if op == "<=":
        return sp.Interval(-sp.oo, bound)
    if op == ">":
        return sp.Interval.open(bound, sp.oo)
    if op == ">=":
        return sp.Interval(bound, sp.oo)
    return sp.Union(sp.Interval.open(-sp.oo, bound), sp.Interval.open(bound, sp.oo))


def _realset_part(part: str, letters: set):
    sp = _sympy()
    p = part.strip()
    if p in {"∅", "{}", "set()"}:
        return sp.S.EmptySet
    m = re.fullmatch(r"([(\[])(.+)([)\]])", p)
    if m and not _REL_SPLIT.search(p):
        ends = _split_items(m.group(2).strip())
        if len(ends) == 2:
            return sp.Interval(_real(ends[0]), _real(ends[1]), m.group(1) == "(", m.group(3) == ")")
    m = re.fullmatch(r"\{(.*)\}", p)
    if m:
        return sp.FiniteSet(*_reals(m.group(1)))
    pieces = _REL_SPLIT.split(p)
    if len(pieces) == 1:
        return sp.FiniteSet(*_reals(p))
    items = _split_items(p)
    if len(items) > 1 and all(_REL_SPLIT.search(it) and "=" not in _REL_SPLIT.split(it)[1::2] for it in items):
        # `x < 3, x > 9`: relations joined by commas. Read as `or` only when the sets are disjoint;
        # overlapping parts could mean `and`, and the text does not say which.
        sets = [_realset_part(it, letters) for it in items]
        for i, a in enumerate(sets):
            for b in sets[i + 1:]:
                if sp.Intersection(a, b) != sp.S.EmptySet:
                    raise ValueError_(f"{part!r}: comma-joined relations that overlap read as `and` or `or`; the text does not say which")
        return sp.Union(*sets)
    sides, ops = pieces[0::2], pieces[1::2]
    variables = [k for k, t in enumerate(sides) if _VARIABLE.fullmatch(t.strip())]
    if len(variables) != 1:
        raise ValueError_(f"{part!r} does not name one variable")
    k = variables[0]
    letters.add(sides[k].strip())
    if len(sides) == 2:
        op, other = ops[0], sides[1 - k]
        if op == "=":
            return sp.FiniteSet(*_reals(other))
        return _ray(op, _real(other), var_left=k == 0)
    if len(sides) == 3 and k == 1 and "=" not in ops and "!=" not in ops:
        return sp.Intersection(_ray(ops[0], _real(sides[0]), var_left=False), _ray(ops[1], _real(sides[2]), var_left=True))
    raise ValueError_(f"{part!r} is not a relation of one variable, a chain `a < x < b`, or a value list")


def read_realset_guess(guess: str):
    """A DSL set of reals as a sympy set (the grammar is in the module docstring)."""
    sp = _sympy()
    s = _latex_to_dsl(fold_dashes(guess).strip())
    parts = [q for p in re.split(r"\s+or\s+", s) for q in p.split("∪")]
    letters: set = set()
    sets = [_realset_part(p, letters) for p in parts]
    if len(letters) > 1:
        raise ValueError_(f"{guess!r} names more than one variable: {sorted(letters)}")
    return sp.Union(*sets) if len(sets) > 1 else sets[0]


_INTERVAL_KINDS = {"open": (True, True), "Lopen": (True, False), "Ropen": (False, True)}


def read_realset_output(text: str):
    """A printed set of reals (`Interval.open(-7, oo)`, `Union(...)`, `{-12, -2}`, `EmptySet`, a
    solver's list, one value) as a sympy set. A scalar sub-expression is read by `seval`."""
    sp = _sympy()
    if len(text) > MAX_TEXT:
        raise ValueError_(f"output of {len(text)} characters is longer than {MAX_TEXT}")
    try:
        tree = ast.parse(text.strip(), mode="eval").body
    except (SyntaxError, ValueError, RecursionError, MemoryError) as exc:
        raise ValueError_(f"cannot parse {text!r}: {exc}") from None

    def real(node):
        v = seval(ast.unparse(node))
        if not isinstance(v, sp.Expr) or v.free_symbols or v.is_extended_real is False:
            raise ValueError_(f"{ast.unparse(node)!r} in {text!r} is not a real number")
        return v

    def flags(node) -> bool:
        if not (isinstance(node, ast.Constant) and isinstance(node.value, bool)):
            raise ValueError_(f"an Interval end flag is True or False in {text!r}")
        return node.value

    def ev(node):
        if isinstance(node, ast.Name) and node.id == "EmptySet":
            return sp.S.EmptySet
        if isinstance(node, ast.Name) and node.id == "Reals":
            return sp.S.Reals
        if isinstance(node, (ast.Set, ast.List)):
            return sp.FiniteSet(*[real(e) for e in node.elts])
        if isinstance(node, ast.Call) and not node.keywords:
            f = node.func
            if isinstance(f, ast.Name) and f.id == "Interval" and 2 <= len(node.args) <= 4:
                ends = [real(a) for a in node.args[:2]]
                return sp.Interval(*ends, *[flags(a) for a in node.args[2:]])
            if (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "Interval"
                    and f.attr in _INTERVAL_KINDS and len(node.args) == 2):
                return sp.Interval(*[real(a) for a in node.args], *_INTERVAL_KINDS[f.attr])
            if isinstance(f, ast.Name) and f.id in {"Union", "Intersection"} and node.args:
                return (sp.Union if f.id == "Union" else sp.Intersection)(*[ev(a) for a in node.args])
            if isinstance(f, ast.Name) and f.id == "FiniteSet":
                return sp.FiniteSet(*[real(a) for a in node.args])
        return sp.FiniteSet(real(node))

    try:
        return ev(tree)
    except ValueError_:
        raise
    except Exception as exc:  # any failure to build the set is a reject, never an escape (REVIEW-2 M-7)
        raise ValueError_(f"cannot read {text!r} as a set of reals: {type(exc).__name__}: {exc}") from None


def _set_parts(s) -> tuple:
    """(intervals as (start, end, left_open, right_open), points) of a sympy set of reals."""
    sp = _sympy()
    items = s.args if isinstance(s, sp.Union) else (s,)
    intervals, points = [], []
    for it in items:
        if it == sp.S.Reals:
            intervals.append((-sp.oo, sp.oo, True, True))
        elif isinstance(it, sp.Interval):
            intervals.append((it.start, it.end, bool(it.left_open), bool(it.right_open)))
        elif isinstance(it, sp.FiniteSet):
            points += list(it.args)
        elif it != sp.S.EmptySet:
            raise ValueError_(f"no reading compares the set {it}")
    return intervals, points


def _same_realset(a, b) -> bool:
    sp = _sympy()
    if not (isinstance(a, sp.Set) and isinstance(b, sp.Set)):
        return False
    if a == b:
        return True
    (ia, pa), (ib, pb) = _set_parts(a), _set_parts(b)
    if len(ia) != len(ib) or not _multimatch(pa, pb):
        return False
    rest = list(ib)
    for x in ia:
        for j, y in enumerate(rest):
            if x[2:] == y[2:] and same(x[0], y[0], "scalar") and same(x[1], y[1], "scalar"):
                del rest[j]
                break
        else:
            return False
    return True


def _as_point(v, text: str) -> tuple:
    sp = _sympy()
    if not isinstance(v, tuple) or len(v) < 2 or not all(isinstance(x, sp.Expr) for x in v):
        raise ValueError_(f"{text!r} is not a point (a tuple of numbers)")
    return v


def read_point_guess(guess: str) -> tuple:
    """A DSL point `(0, −1,445)`: items split at a comma that is not a thousands comma."""
    s = _latex_to_dsl(fold_dashes(guess).strip())
    m = re.fullmatch(r"\((.*)\)", s)
    if not m:
        raise ValueError_(f"{guess!r} is not a point `(a, b)`")
    return _as_point(tuple(seval(dsl_to_python(item, scalar=True)) for item in _split_items(m.group(1).strip())), guess)


# ---------------------------------------------------------------- powers whose form is the answer (S3-CG, N-42)
#
# The exponent rules of 6.9.x answer a power (`11^{4}` for 11^12 / 11^8); a
# program that prints the evaluated number (`14641`, 6.9.4's 256 digits for
# `20^{196}`) has the value and not the answer. Both sides read unevaluated,
# so `same_form` sees the base and the exponent.

_POWER_GUESS = re.compile(
    rf"(?:(?P<int>{_DIGITS})|(?P<let>[A-Za-zΑ-ΡΣ-Ωα-ω])|\((?P<neg>-{_DIGITS})\))"
    r"\^(?:\{(?P<be>[+-]?\d+)\}|(?P<e>[+-]?\d+))")


def _power(base, exp, text: str):
    """`sympy.Pow(base, exp, evaluate=False)` after the size rule of `seval` (the value is computed only by `same`)."""
    sp = _sympy()
    base, exp = sp.sympify(base), sp.Integer(exp)
    _check_power(base, exp, text)
    return sp.Pow(base, exp, evaluate=False)


def read_power_guess(guess: str):
    """A `power` guess: `11^{4}`, `4^{−3}`, `x^{12}`, `(−2)^{3}` (also `^e` without braces) as an
    unevaluated power; any other guess reads as a plain `expr` value (its form is then not a power)."""
    s = fold_dashes(guess).strip()
    m = _POWER_GUESS.fullmatch(s)
    if not m:
        return read_guess(guess, "expr", None)
    sp = _sympy()
    base = (sp.Integer(_numeral(m.group("int"))) if m.group("int") else sp.Symbol(m.group("let")) if m.group("let")
            else -sp.Integer(_numeral(m.group("neg")[1:])))
    return _power(base, int(m.group("be") or m.group("e")), guess)


def read_power_output(text: str):
    """A printed power: `11**4`, `4**(-3)`, `(-2)**3`, `x**12`, as `sympy.Pow(b, e, evaluate=False)`
    prints; any other print reads as a plain value (`seval`)."""
    sp = _sympy()
    try:
        node = ast.parse(text.strip(), mode="eval").body
    except (SyntaxError, ValueError, RecursionError, MemoryError) as exc:
        raise ValueError_(f"cannot parse {text!r}: {exc}") from None

    def integer(n):
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            v = integer(n.operand)
            return None if v is None else -v
        if isinstance(n, ast.Constant) and isinstance(n.value, int) and not isinstance(n.value, bool):
            return n.value
        return None

    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
        exp = integer(node.right)
        base = integer(node.left)
        if base is None and isinstance(node.left, ast.Name) and len(node.left.id) == 1:
            base = sp.Symbol(node.left.id)
        if base is not None and exp is not None:
            return _power(base, exp, text)
    return seval(text)


def _power_value(v):
    """The value of a read power (unevaluated `Pow` evaluated, bounded by the read's size rule)."""
    sp = _sympy()
    return v.doit() if isinstance(v, sp.Basic) else v


def _power_form(v) -> tuple:
    """(base, exponent) of an unevaluated power, ('value', v) of anything else."""
    sp = _sympy()
    if isinstance(v, sp.Pow):
        return (v.base, v.exp)
    return ("value", v)


# ---------------------------------------------------------------- integer families (S3-CG, 8.6 bezout_family)


class Family:
    """Every integer point `point + k * direction`, k an integer (a line of a
    linear Diophantine equation); `EMPTY` (no point) when `point` is None."""

    def __init__(self, point, direction) -> None:
        self.point = point
        self.direction = direction

    def __repr__(self) -> str:
        return "Family(empty)" if self.point is None else f"Family({self.point} + t*{self.direction})"

    def same_points(self, other: "Family") -> bool:
        if self.point is None or other.point is None:
            return self.point is None and other.point is None
        if len(self.point) != len(other.point):
            return False
        d, e = self.direction, other.direction
        if not (d == e or d == tuple(-x for x in e)):
            return False
        shift = [p - q for p, q in zip(self.point, other.point)]
        ks = {s / x for s, x in zip(shift, d) if x != 0}
        if any(s != 0 for s, x in zip(shift, d) if x == 0):
            return False
        if all(x == 0 for x in d):  # a single point (a family with no direction)
            return all(s == 0 for s in shift)
        return len(ks) == 1 and next(iter(ks)).is_integer


EMPTY_FAMILY = Family(None, None)


def _family_of_components(values, text: str) -> Family:
    """A family from its components, each an expression linear in one shared parameter with integer
    coefficients (`9*t_0 - 3`, `3 - 8*t`)."""
    sp = _sympy()
    if len(values) < 2 or not all(isinstance(v, sp.Expr) for v in values):
        raise ValueError_(f"{text!r} is not a family of points (two or more expressions in one parameter)")
    params = set().union(*(v.free_symbols for v in values))
    if not params:
        raise ValueError_(f"{text!r} does not depend on a parameter: one point, not a family")
    if len(params) > 1:
        raise ValueError_(f"{text!r} has parameters {sorted(map(str, params))}: a family has exactly one")
    t = params.pop()
    point, direction = [], []
    for v in values:
        poly = sp.Poly(v, t)
        if poly.degree() > 1:
            raise ValueError_(f"{v} in {text!r} is not linear in {t}")
        a, b = poly.coeff_monomial(t), poly.coeff_monomial(1)
        if not (a.is_Integer and b.is_Integer):
            raise ValueError_(f"{v} in {text!r} has a coefficient that is not an integer: not an integer family")
        point.append(b)
        direction.append(a)
    return Family(tuple(point), tuple(direction))  # the parameter is free in some component: a direction is not 0


def as_family(v, text: str) -> Family:
    """A read value as a family: a Family; the empty set (`set()`, `EmptySet`); a tuple or list of
    component expressions; a set holding one such tuple. Anything else is refused."""
    sp = _sympy()
    if isinstance(v, Family):
        return v
    if isinstance(v, (set, frozenset, sp.FiniteSet)) or v == sp.S.EmptySet:
        items = list(v.args if isinstance(v, sp.Basic) else v)
        if not items:
            return EMPTY_FAMILY
        if len(items) != 1:
            raise ValueError_(f"{text!r} holds {len(items)} families; a linear equation has one")
        v = items[0]
    if isinstance(v, (tuple, list, sp.Tuple)):
        return _family_of_components(list(v), text)
    raise ValueError_(f"{text!r} is not a family of integer points")


_EMPTY_WORDS = {"∅", "{}", "set()", "EmptySet", "\\emptyset", "\\varnothing"}


def read_family_guess(guess: str) -> Family:
    """A DSL family `x = −3 + 9t, y = 3 − 8t` (components put in the sorted order of their names,
    sympy's order of the unknowns), or the empty set."""
    sp = _sympy()
    s = fold_dashes(guess).strip()
    if s in _EMPTY_WORDS:
        return EMPTY_FAMILY
    comps = []
    for item in _split_items(s):
        name, sep, rhs = item.partition("=")
        name = name.strip()
        if not sep or not re.fullmatch(r"[A-Za-zΑ-ΡΣ-Ωα-ω]", name) or "=" in rhs:
            raise ValueError_(f"{guess!r}: a family is `name = expression` components joined by `,`")
        comps.append((name, seval(dsl_to_lexpr(rhs), letters=True)))
    names = [n for n, _ in comps]
    if len(set(names)) != len(names):
        raise ValueError_(f"{guess!r} names a component twice")
    if any(sp.Symbol(n) in v.free_symbols for n, v in comps for n in names):
        raise ValueError_(f"{guess!r}: a component is written in the unknowns, not in the parameter")
    comps.sort(key=lambda c: sp.default_sort_key(sp.Symbol(c[0])))
    return _family_of_components([v for _, v in comps], guess)


def read_family_output(text: str) -> Family:
    """A printed family: `{(9*t_0 - 3, 3 - 8*t_0)}` (sympy.diophantine through FiniteSet), `EmptySet`, `set()`."""
    s = text.strip()
    if s in _EMPTY_WORDS:
        return EMPTY_FAMILY
    return as_family(seval(s), text)


# ---------------------------------------------------------------- decimal numerals (S3-DEC, ruling R-9)
#
# A decimal question's answer is the decimal numeral itself (`6.776`, `9,700.20`), so its scale is part of the
# answer: band 4's DSL writes the shortest numeral (`7.8 + 5.2` is `13`, `5.25 × 682.18` is `3,581.445`), 6.21.1
# writes cents (`1,000.00`), 6.12.2 one place (`1006.0`). Both sides read as a `decimal.Decimal`, which keeps
# the scale, and `same` compares `as_tuple()` (sign, digits, exponent). A `p/q` print is the value in another
# object (N-61): it does not read.

_DECIMAL_GUESS = re.compile(r"(?P<sign>-?)(?P<ip>0|[1-9]\d{0,2}(?:,\d{3})+|[1-9]\d*)(?:\.(?P<fp>\d+))?")
_DECIMAL_OUT = re.compile(r"(?P<sign>-?)(?P<ip>0|[1-9]\d*)(?:\.(?P<fp>\d+))?")


def _decimal_of(m, text: str) -> Decimal:
    ip, fp = m.group("ip").replace(",", ""), m.group("fp")
    if len(ip) + len(fp or "") > MAX_TEXT:
        raise ValueError_(f"decimal numeral {text[:40]!r}... has more than {MAX_TEXT} digits")
    return Decimal(m.group("sign") + ip + ("" if fp is None else "." + fp))


def read_decimal_guess(guess: str) -> Decimal:
    """A `decimal` guess: `9,700.20`, `−101.8`, `13` (thousands groups of three, U+2212 folded), as a
    `decimal.Decimal` that keeps its scale. Anything else (`847/125`, `.5`, `5.`, `1,00.5`, `+3`) is unreadable."""
    s = fold_dashes(guess).strip()
    m = _DECIMAL_GUESS.fullmatch(s)
    if not m:
        raise ValueError_(f"{guess!r} is not a decimal numeral")
    return _decimal_of(m, guess)


def read_decimal_output(text: str) -> Decimal:
    """A printed `decimal.Decimal`: `6.776`, `-101.8`, `9700.20`, `13`. A fraction, an exponent (`1E+1`), a
    comma, `Infinity` or `NaN` is not a decimal numeral."""
    s = text.strip()
    m = _DECIMAL_OUT.fullmatch(s)
    if m:
        return _decimal_of(m, text)
    why = ("a fraction, not a decimal numeral (N-61)" if "/" in s
           else "an exponent, not a decimal numeral" if re.search(r"\d[Ee][+-]?\d", s)
           else "not a decimal numeral")
    raise ValueError_(f"output {text!r} is {why}")


# `decimals` (maintainer 2026-10-05, 6.12.2; DESIGN-GUIDE N-114): a solution set of decimal numerals, printed by one
# `print(a, b)` as numerals split by single spaces (`585.3 640.1`), since every one-argument print of two Decimals
# writes their repr (N-30) or a fraction (N-61). The DSL answer (`x = 640.1 \text{ or } x = 585.3`) reads through
# its `read:` line, whose template lists the captures split by single spaces (`$0 $1`). Both sides are tuples of
# `decimal.Decimal`; they are equal when they hold the same numerals (sign, digits, scale), in any order.
_DECIMALS_TEMPLATE = re.compile(r"\$\d+(?: \$\d+)+")


def read_decimals_guess(guess: str, read: str | None) -> tuple:
    """A `decimals` guess through its `read:` line, as a tuple of `decimal.Decimal` in the template's order."""
    if not read:
        raise ValueError_("type decimals reads the guess through a `read:` line (`x = $0 or x = $1 => $0 $1`)")
    pattern, template = _split_read(read)
    if not _DECIMALS_TEMPLATE.fullmatch(template):
        raise ValueError_(f"read line {read!r}: a decimals template lists two or more captures split by single spaces")
    unused = read_captures_unused(read)
    if unused:
        raise ValueError_(f"read line {read!r}: capture(s) {', '.join(unused)} never reach the template")
    rx, seen = read_line_regex(read)
    missing = sorted(set(_READ_CAPTURE.findall(template)) - seen, key=int)
    if missing:
        raise ValueError_(f"read line {read!r}: the template uses ${', $'.join(missing)}, which the pattern does not capture")
    m = re.match(rx, fold_dashes(guess).strip())
    if not m:
        raise ValueError_(f"guess {guess!r} does not match read pattern {pattern!r}")
    return tuple(read_decimal_guess(m.group(f"s{k}")) for k in _READ_CAPTURE.findall(template))


def read_decimals_output(text: str) -> tuple:
    """What `print(a, b, ...)` writes for two or more `decimal.Decimal`s: numerals split by single spaces."""
    parts = text.split(" ")
    if len(parts) < 2:
        raise ValueError_(f"output {text!r} is one value; type decimals reads two or more numerals split by single spaces")
    if "" in parts:
        raise ValueError_(f"output {text!r} has an empty part: numerals are split by single spaces")
    return tuple(read_decimal_output(p) for p in parts)


def _same_decimals(a, b) -> bool:
    if not (isinstance(a, tuple) and isinstance(b, tuple) and all(isinstance(x, Decimal) for x in a + b)):
        return False
    return sorted(x.as_tuple() for x in a) == sorted(x.as_tuple() for x in b)


_NO_READ_TYPES = {"realset": read_realset_guess, "point": read_point_guess, "power": read_power_guess,
                  "decimal": read_decimal_guess}


def lean_hole_value(hole: str):
    s = hole.strip()
    s = re.sub(r"\(([^():]+?) : [^()]+\)", r"(\1)", s)  # drop ascriptions
    s = re.sub(r"!!\[(.*?)\]", lambda m: "Matrix([[" + m.group(1).replace(";", "], [") + "]])", s)
    # `⊤` is the top of `ℕ∞`/`EReal` (`emultiplicity p 0 = ⊤`): it reads as oo (v2.1, bug 1, G4)
    s = s.replace("![", "[").replace("∅", "set()").replace("√", "sqrt").replace("π", "pi").replace("^", "**").replace("⊤", "oo")
    s = re.sub(r"sqrt\s*(\d+|\w+)", r"sqrt(\1)", s)
    return seval(s)
