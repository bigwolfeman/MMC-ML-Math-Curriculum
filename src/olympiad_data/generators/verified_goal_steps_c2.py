"""Derivation renderers for verified-goal breadth cluster c2: stages 75-77 (automata & logic, ODEs & dynamical systems, numerical analysis).

See ``verified_goal_steps.py`` for the renderer contract. In short: pure
mathematical notation (UTF-8 or LaTeX, no English), exactly one transformation
per line, exact arithmetic via ``fractions.Fraction``, and derive rather than
restate. The corresponding data builders live in
``verified_goal_breadth_c2.py`` -- read the builder for an op before writing
its renderer, so the emitted lines reproduce the mathematics it actually did.
"""
from __future__ import annotations

import math
from decimal import ROUND_FLOOR, Decimal
from fractions import Fraction

from olympiad_data.generators.trace_notation import eq_chain, over, sum_chain
from olympiad_data.generators.verified_goal_steps import MINUS, num, renders, signed

__all__: list[str] = []

# ---------------------------------------------------------------------------
# Shared exact helpers
#
# Payload numbers arrive as the oracle's ``rat`` format: a bare int, or
# ``[numerator, denominator]``.  Everything below stays in ``Fraction`` -- the
# 77.x numerical stages in particular must show exact rationals (49/4, not
# 12.25), because that is the arithmetic the oracle replays.
# ---------------------------------------------------------------------------

_SUPERSCRIPT = {"0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴",
                "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹"}
_SUBSCRIPT = {"0": "₀", "1": "₁", "2": "₂", "3": "₃", "4": "₄",
              "5": "₅", "6": "₆", "7": "₇", "8": "₈", "9": "₉"}


def _sup(power: int) -> str:
    return "".join(_SUPERSCRIPT[digit] for digit in str(power))


def _sub(index: int) -> str:
    return "".join(_SUBSCRIPT[digit] for digit in str(index))


def _rat(value) -> Fraction:
    """``[num, den]`` / int / Fraction -> Fraction (the payload's rat format)."""
    if isinstance(value, Fraction):
        return value
    if isinstance(value, bool):  # bools are ints; never a rat
        return Fraction(int(value))
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, (list, tuple)):
        if len(value) == 2:
            return Fraction(int(value[0]), int(value[1]))
        if len(value) == 1:
            return Fraction(int(value[0]))
    return Fraction(str(value))


def _flat_rat(check: dict, key: str) -> Fraction:
    """``{key}_num`` / ``{key}_den`` flat-field pair (76.3 affine recurrence)."""
    return Fraction(int(check[f"{key}_num"]), int(check[f"{key}_den"]))


def _poly(coeffs) -> list[Fraction]:
    return [_rat(c) for c in (coeffs or [])]


def _peval(coeffs: list[Fraction], x: Fraction) -> Fraction:
    total = Fraction(0)
    for coefficient in reversed(coeffs):
        total = total * x + coefficient
    return total


def _pder(coeffs: list[Fraction]) -> list[Fraction]:
    if len(coeffs) <= 1:
        return [Fraction(0)]
    return [c * power for power, c in enumerate(coeffs)][1:]


def _par(value) -> str:
    """Parenthesise a negative/rational value so products never read ``·−3``."""
    rendered = num(value)
    if isinstance(value, Fraction) and (value < 0 or value.denominator != 1):
        return f"({rendered})"
    if isinstance(value, int) and value < 0:
        return f"({rendered})"
    return rendered


def _coef_x(coefficient: Fraction, var: str = "x") -> str:
    """``m·var`` compactly: ``x``, ``−x``, ``2x``, ``(−1/2)x``."""
    if coefficient == 1:
        return var
    if coefficient == -1:
        return MINUS + var
    if coefficient.denominator == 1:
        return f"{num(coefficient)}{var}"
    return f"{_par(coefficient)}{var}"


def _join(parts: list[tuple[bool, str]]) -> str:
    """Join signed magnitudes: ``[(False,'2x²'),(True,'x')] -> '2x²−x'``."""
    out = []
    for index, (negative, magnitude) in enumerate(parts):
        if index == 0:
            out.append((MINUS if negative else "") + magnitude)
        else:
            out.append((MINUS if negative else "+") + magnitude)
    return "".join(out) if out else "0"


def _mono(magnitude: Fraction, power: int, var: str) -> str:
    if power == 0:
        return num(magnitude)
    symbol = var if power == 1 else var + _sup(power)
    return symbol if magnitude == 1 else f"{num(magnitude)}{symbol}"


def _poly_str(coeffs, var: str = "x") -> str:
    """Coefficient list (low -> high power) as a written polynomial."""
    cs = _poly(coeffs)
    parts: list[tuple[bool, str]] = []
    for power in range(len(cs) - 1, -1, -1):
        c = cs[power]
        if c == 0:
            continue
        parts.append((c < 0, _mono(abs(c), power, var)))
    return _join(parts)


def _factor_str(coeffs: list[Fraction], roots: list[Fraction]) -> str | None:
    """``2(x+3)(x−3)²`` when that product reproduces ``coeffs`` exactly."""
    if not roots or not coeffs:
        return None
    remainder = list(coeffs)
    multiplicity: dict[Fraction, int] = {}
    for root in roots:
        while len(remainder) > 1:
            quotient, rest = _divide_by_root(remainder, root)
            if rest != 0:
                break
            remainder = quotient
            multiplicity[root] = multiplicity.get(root, 0) + 1
    if len(remainder) != 1 or not multiplicity:
        return None
    lead = remainder[0]
    if sum(multiplicity.values()) != len(coeffs) - 1:
        return None
    parts = "" if lead == 1 else (MINUS if lead == -1 else num(lead))
    if lead == -1:
        parts = MINUS
    for root in sorted(multiplicity):
        power = multiplicity[root]
        shift = "x" if root == 0 else f"(x{signed(-root)})"
        if root == 0 and power == 1:
            parts += "x"
            continue
        parts += shift + ("" if power == 1 else _sup(power))
    return f"g(x)={parts}"


def _divide_by_root(coeffs: list[Fraction], root: Fraction):
    """Synthetic division by (x − root): returns (quotient, remainder)."""
    carry = Fraction(0)
    quotient = [Fraction(0)] * (len(coeffs) - 1)
    for index in range(len(coeffs) - 1, 0, -1):
        carry = coeffs[index] + carry * root
        quotient[index - 1] = carry
    return quotient, coeffs[0] + carry * root


def _eval_terms(coeffs, x: Fraction) -> tuple[str, list[Fraction]]:
    """Substituted form of a polynomial at ``x`` and the value of each term.

    ``('2·4²−4−5', [32, −4, −5])`` for ``2x²−x−5`` at 4. Terms are in
    descending power with zero coefficients skipped, so the term list lines up
    with the substituted form token for token.
    """
    cs = _poly(coeffs)
    subs: list[tuple[bool, str]] = []
    values: list[Fraction] = []
    for power in range(len(cs) - 1, -1, -1):
        c = cs[power]
        if c == 0:
            continue
        if power == 0:
            magnitude = num(abs(c))
        else:
            base = _par(x) if (x < 0 or x.denominator != 1) else num(x)
            powered = base if power == 1 else base + _sup(power)
            magnitude = powered if abs(c) == 1 else f"{num(abs(c))}·{powered}"
        subs.append((c < 0, magnitude))
        values.append(c * x**power)
    return _join(subs), values


def _eval_line(coeffs, x: Fraction, name: str = "f", arg: str | None = None,
               common_denominator: bool = False) -> str:
    """One polynomial evaluation: substituted form = term values = total.

    ``f(4)=2·4²−4−5=32−4−5=23``. Each intermediate representation is visible,
    so nothing has to be inferred; powers/products of rationals are operations
    the curriculum has already taught by stage 77. With
    ``common_denominator=True`` a rational point gets one more step between
    the term values and the total, the terms over their least common
    denominator (``=343/32+294/32−224/32+64/32=477/32``), and an unreduced
    sum is shown before the reduced total (see ``trace_notation.sum_chain``).
    """
    substituted, values = _eval_terms(coeffs, x)
    label = f"{name}({arg if arg is not None else num(x)})"
    if not values:
        return f"eval: {label}=0"
    if common_denominator:
        # Terms, terms over the LCD, unreduced numerator sum, total; links
        # that repeat their neighbour are dropped (see trace_notation.sum_chain).
        return f"eval: {label}=" + sum_chain(values, substituted)
    total = sum(values, Fraction(0))
    terms = "".join(num(v) if i == 0 else signed(v) for i, v in enumerate(values))
    return f"eval: {label}=" + eq_chain(substituted, terms, num(total))


def _chunk(items: list[str], size: int) -> list[str]:
    """Group short parallel facts onto one line (step tokens are not free)."""
    return ["; ".join(items[i:i + size]) for i in range(0, len(items), size)]


def _sum_line(values: list[Fraction], label: str) -> str:
    """``Σ`` of an explicit term list, terms shown then totalled."""
    total = sum(values, Fraction(0))
    if not values:
        return f"eval: {label}=0"
    terms = "".join(num(v) if i == 0 else signed(v) for i, v in enumerate(values))
    if terms == num(total):
        return f"eval: {label}={terms}"
    return f"eval: {label}={terms}={num(total)}"


# ---------------------------------------------------------------------------
# Stage 75 -- automata, languages, boolean structure
# ---------------------------------------------------------------------------


@renders("dfa_run", goal="δ*(q₀,w) ∈ F?")
def _dfa_run(c: dict) -> tuple[str, ...]:
    """The transition ledger as one chain, then the acceptance test.

    The stage used to assert the machine's verdict; showing the run IS the
    derivation. Each consumed symbol labels its arrow, so every δ lookup is
    still visible -- batched onto one line because a word can be 8 symbols
    long and one line per symbol blows the 512-token training ceiling.
    """
    word = str(c.get("word", ""))
    path = [str(state) for state in (c.get("path") or [])]
    accept = [str(state) for state in (c.get("accept") or [])]
    start = str(c.get("start", path[0] if path else ""))
    chain = (path[0] if path else start) + "".join(
        f"→({word[step]}){path[step + 1]}"
        for step in range(len(path) - 1)
        if step < len(word)
    )
    witness = c.get("invalid_symbol")
    if isinstance(witness, dict):
        index = int(witness.get("index", len(path) - 1))
        symbol = str(witness.get("symbol", word[index] if index < len(word) else "?"))
        return (
            f"eval: {chain}",
            f"eval: δ({path[-1] if path else start},{symbol})=∅",
            f"wit: i={index}",
        )
    final = path[-1] if path else start
    accept_set = "{" + ",".join(accept) + "}" if accept else "∅"
    return (
        f"eval: {chain}",
        f"gate: {final}{'∈' if final in accept else '∉'}{accept_set}",
    )

def _set_str(items) -> str:
    ordered = sorted(items, key=lambda v: (isinstance(v, str), v))
    return "{" + ",".join(str(v) for v in ordered) + "}" if ordered else "∅"


@renders("nfa_subset_step", goal="δ_N(S,a)")
def _nfa_subset_step(c: dict) -> tuple[str, ...]:
    """Subset construction: both symbols per source subset, unions expanded.

    A single-element source needs no union (Δ is one table lookup), so only
    multi-element subsets pay for the ``∪`` expansion, and the dead subset
    collapses to a single statement over both symbols.
    """
    moves: dict[tuple, set] = {}
    for row in c.get("delta") or []:
        state, symbol, target = row[0], str(row[1]), row[2]
        moves.setdefault((state, symbol), set()).add(target)

    def step(source: list, symbol: str, target: list) -> str:
        ordered = sorted(source, key=lambda v: (isinstance(v, str), v))
        head = f"Δ({_set_str(source)},{symbol})="
        if len(ordered) <= 1:
            return head + _set_str(target)
        union = "∪".join(_set_str(moves.get((state, symbol), set())) for state in ordered)
        return head + union + "=" + _set_str(target)

    rows = [(list(row[0]), str(row[1]), list(row[2])) for row in (c.get("transitions") or [])]
    lines: list[str] = []
    for index in range(0, len(rows), 2):  # the 'a' and 'b' rows of one subset
        batch = rows[index:index + 2]
        if all(not source for source, _, _ in batch):
            lines.append("eval: Δ(∅,·)=∅")
            continue
        lines.append("eval: " + ", ".join(step(*row) for row in batch))
    lines.append(f"eval: |Q|={len(c.get('subsets') or [])}")
    return tuple(lines)

@renders("regex_lite_accept", goal="w ∈ L(r)?")
def _regex_lite_accept(c: dict) -> tuple[str, ...]:
    """Closed-family predicate decided on the word itself, not asserted."""
    kind = str(c.get("kind", ""))
    word = str(c.get("word", ""))
    if kind == "first_symbol":
        symbol = str(c.get("symbol", ""))
        if not word:
            return ("eval: w=ε", f"gate: ε≠{symbol}(a|b)*")
        return (
            f"eval: w[0]={word[0]}",
            f"gate: {word[0]}{'=' if word[0] == symbol else '≠'}{symbol}",
        )
    if kind == "suffix":
        suffix = str(c.get("suffix", ""))
        lines = [f"eval: |w|={len(word)}", f"eval: |s|={len(suffix)}"]
        if len(word) < len(suffix):
            lines.append(f"gate: {len(word)}<{len(suffix)}")
            return tuple(lines)
        cut = len(word) - len(suffix)
        tail = word[cut:]
        lines.append(f"eval: w[{cut}..{len(word) - 1}]={tail}")
        lines.append(f"gate: {tail}{'=' if tail == suffix else '≠'}{suffix}")
        return tuple(lines)
    pair = str(c.get("pair", ""))
    lines = [f"eval: |w|={len(word)}", f"eval: |p|={len(pair)}"]
    if not pair:
        return tuple(lines)
    remainder = len(word) % len(pair)
    if remainder:
        lines.append(f"eval: {len(word)}\\bmod {len(pair)}={remainder}")
        lines.append(f"gate: {remainder}≠0")
        return tuple(lines)
    repeats = len(word) // len(pair)
    lines.append(f"eval: |w|/|p|={repeats}")
    lines.append(f"eval: p{_sup(repeats)}={pair * repeats}")
    lines.append(f"gate: {pair * repeats}{'=' if pair * repeats == word else '≠'}{word}")
    return tuple(lines)


@renders("grammar_anbn", goal="w ∈ L(S)?")
def _grammar_anbn(c: dict) -> tuple[str, ...]:
    """S→aSb|ab: the derivation chain itself, or the witness that refutes one."""
    word = str(c.get("word", ""))
    count_a = word.count("a")
    count_b = word.count("b")
    if c.get("derivable"):
        k = len(word) // 2
        forms = ["S"] + ["a" * i + "S" + "b" * i for i in range(1, k)] + [word]
        return (
            f"eval: |w|_a={count_a}, |w|_b={count_b}",
            f"gate: {count_a}={count_b}",
            "rw: " + "→".join(forms),
        )
    reason = str(c.get("reason", ""))
    if reason == "count":
        return (
            f"eval: |w|_a={count_a}, |w|_b={count_b}",
            f"gate: {count_a}≠{count_b}",
        )
    index = int(c.get("witness_index", 0))
    if reason == "bad_char":
        symbol = word[index] if index < len(word) else "?"
        return (f"eval: w[{index}]={symbol}", f"gate: {symbol}∉{{a,b}}")
    first_b = word.find("b")
    return (
        f"eval: w[{first_b}]=b, w[{index}]=a",
        f"gate: {first_b}<{index}⇒w∉a*b*",
    )

_GATE_GLYPH = {"AND": "∧", "OR": "∨", "XOR": "⊕", "NAND": "↑", "NOR": "↓"}


@renders("circuit_eval", goal="out(C,x)")
def _circuit_eval(c: dict) -> tuple[str, ...]:
    """Netlist replay: every gate evaluated on its resolved operand bits."""
    inputs = dict(c.get("inputs") or {})
    values: list[int] = []

    def name(ref) -> str:
        return str(ref) if isinstance(ref, str) else f"g{ref}"

    def bit(ref) -> int:
        return int(inputs[ref]) if isinstance(ref, str) else int(values[int(ref)])

    lines: list[str] = []
    for index, gate in enumerate(c.get("gates") or []):
        op = str(gate[0])
        if op == "NOT":
            operand = gate[1]
            value = 1 - bit(operand)
            lines.append(f"eval: g{index}=¬{name(operand)}=¬{bit(operand)}={value}")
        else:
            left, right = gate[1], gate[2]
            glyph = _GATE_GLYPH.get(op, op)
            a, b = bit(left), bit(right)
            value = {"AND": a & b, "OR": a | b, "XOR": a ^ b,
                     "NAND": 1 - (a & b), "NOR": 1 - (a | b)}[op]
            lines.append(
                f"eval: g{index}={name(left)}{glyph}{name(right)}={a}{glyph}{b}={value}"
            )
        values.append(value)
    return tuple(lines)

def _lit(var: int, polarity: int) -> str:
    return ("" if polarity else "¬") + f"x{var}"


@renders("cnf_model", goal="φ(m)")
def _cnf_model(c: dict) -> tuple[str, ...]:
    """Every clause evaluated literal-by-literal under the declared model.

    The symbolic clause form is already in ``given:``; only the per-literal
    bits it induces are new information, so only those are shown.
    """
    assignment = {int(var): int(value) for var, value in (c.get("assignment") or [])}
    clauses = c.get("clauses") or []
    lines: list[str] = []
    clause_values: list[int] = []
    for index, clause in enumerate(clauses, start=1):
        bits = [1 if assignment.get(int(var)) == int(pol) else 0 for var, pol in clause]
        value = 1 if any(bits) else 0
        clause_values.append(value)
        lines.append(f"eval: C{index}=" + "∨".join(str(b) for b in bits) + f"={value}")
    if clause_values:
        lines.append(
            "gate: " + "∧".join(str(v) for v in clause_values) + f"={min(clause_values)}"
        )
    return tuple(lines)

@renders("cnf_unsat_enum", goal="φ satisfiable?")
def _cnf_unsat_enum(c: dict) -> tuple[str, ...]:
    """Exhaustive truth table: each row refuted by a named clause, or a model."""
    names = c.get("vars") or []
    n = len(names)
    clauses = [[(int(var), int(pol)) for var, pol in clause] for clause in (c.get("clauses") or [])]
    header = "(" + ",".join(f"x{i}" for i in range(1, n + 1)) + ")"
    lines = [f"rw: {header}"]
    witness = None
    rows: list[str] = []
    for row in range(2**n):
        bits = tuple((row >> (n - 1 - position)) & 1 for position in range(n))
        falsified = None
        for index, clause in enumerate(clauses, start=1):
            if not any(bits[var - 1] == pol for var, pol in clause):
                falsified = index
                break
        assignment = "(" + ",".join(str(b) for b in bits) + ")"
        if falsified is None:
            witness = bits
            lines.extend(f"eval: {chunk}" for chunk in _chunk(rows, 2))
            lines.append(f"wit: {assignment}")
            break
        rows.append(f"{assignment}⇒C{falsified}=0")
    if witness is None:
        lines.extend(f"eval: {chunk}" for chunk in _chunk(rows, 2))
        lines.append(f"gate: ∄{header}:⋀Ci=1")
        return tuple(lines)
    for index, clause in enumerate(clauses, start=1):
        bits = [1 if witness[var - 1] == pol else 0 for var, pol in clause]
        lines.append(f"eval: C{index}=" + "∨".join(str(b) for b in bits) + "=1")
    lines.append("gate: ⋀Ci=1")
    return tuple(lines)

@renders("resolution_step", goal="res(C₁,C₂)")
def _resolution_step(c: dict) -> tuple[str, ...]:
    """One resolution step: pivot removal, union of the remainders, width."""
    pivot = int(c.get("pivot", 0))
    c1 = [(int(var), int(pol)) for var, pol in (c.get("c1") or [])]
    c2 = [(int(var), int(pol)) for var, pol in (c.get("c2") or [])]
    resolvent = [(int(var), int(pol)) for var, pol in (c.get("resolvent") or [])]
    pol1 = next((pol for var, pol in c1 if var == pivot), 1)
    pol2 = next((pol for var, pol in c2 if var == pivot), 0)
    rest1 = sorted({(var, pol) for var, pol in c1 if var != pivot})
    rest2 = sorted({(var, pol) for var, pol in c2 if var != pivot})

    def render(literals) -> str:
        return "{" + ",".join(_lit(var, pol) for var, pol in literals) + "}" if literals else "∅"

    return (
        f"gate: {_lit(pivot, pol1)}∈C1, {_lit(pivot, pol2)}∈C2",
        f"rw: R=(C1∖{render([(pivot, pol1)])})∪(C2∖{render([(pivot, pol2)])})",
        f"eval: C1∖{render([(pivot, pol1)])}={render(rest1)}",
        f"eval: C2∖{render([(pivot, pol2)])}={render(rest2)}",
        f"eval: R={render(rest1)}∪{render(rest2)}={render(sorted(resolvent))}",
        f"eval: |R|={len(resolvent)}",
    )


# ---------------------------------------------------------------------------
# Stage 76 -- ODE / dynamics lite
# ---------------------------------------------------------------------------


@renders("ode_exp_poly_check", goal="y′=p′y, y′(x₀)")
def _ode_exp_poly_check(c: dict) -> tuple[str, ...]:
    """y=C·e^p(x) solves y'=p'(x)y; p(x0)=0 makes y(x0) exactly C, and the
    slope there is C·p'(x0).

    ``p_prime_coeffs`` is read from the payload (the oracle's own witness) so
    the shown derivative cannot drift from the certified one.
    """
    p_coeffs = _poly(c.get("p_coeffs"))
    p_prime = _poly(c.get("p_prime_coeffs"))
    x0 = _rat(c.get("x0"))
    y0 = _rat(c.get("y0"))
    slope_at_x0 = _peval(p_prime, x0)
    return (
        "rw: y=C·e^{p(x)}",
        f"eval: p(x)={_poly_str(p_coeffs)}; p′(x)={_poly_str(p_prime)}",
        "rw: y′=p′(x)·C·e^{p(x)}=p′(x)y",
        _eval_line(p_coeffs, x0, name="p"),
        f"eval: e^{{p({num(x0)})}}=e{_sup(0)}=1",
        f"eval: y({num(x0)})=C·1={num(y0)}",
        _eval_line(p_prime, x0, name="p′"),
        f"eval: y′({num(x0)})={_par(y0)}·{_par(slope_at_x0)}={num(y0 * slope_at_x0)}",
    )

@renders("ode_linear_ic", goal="y′+by=r, y(x₀)")
def _ode_linear_ic(c: dict) -> tuple[str, ...]:
    """y=q(x)+C·e^(−bx) solves y'+by=r with r=q'+bq; b·x0=0 keeps y(x0) exact."""
    b = _rat(c.get("b"))
    q_coeffs = _poly(c.get("q_coeffs"))
    r_coeffs = _poly(c.get("r_coeffs"))
    constant = _rat(c.get("C"))
    x0 = _rat(c.get("x0"))
    y0 = _rat(c.get("y0"))
    q_prime = _pder(q_coeffs)
    b_q = [b * coefficient for coefficient in q_coeffs]
    q_at_x0 = _peval(q_coeffs, x0)
    return (
        f"rw: y=q(x)+C·e^{{{_coef_x(-b)}}}",
        f"eval: q(x)={_poly_str(q_coeffs)}; q′(x)={_poly_str(q_prime)}; "
        f"{_par(b)}q(x)={_poly_str(b_q)}",
        f"eval: r(x)=q′(x)+{_par(b)}q(x)={_poly_str(r_coeffs)}",
        _eval_line(q_coeffs, x0, name="q"),
        f"eval: y({num(x0)})=q({num(x0)})+C·e^{{{_par(-b)}·{num(x0)}}}"
        f"={num(q_at_x0)}{signed(constant)}·1={num(y0)}",
    )

@renders("affine_recurrence_solution", goal="x*")
def _affine_recurrence_solution(c: dict) -> tuple[str, ...]:
    """x_(n+1)=αx_n+β: solve the fixed-point equation, then replay one step."""
    alpha = _flat_rat(c, "alpha")
    beta = _flat_rat(c, "beta")
    x0 = _flat_rat(c, "x0")
    fixed = _flat_rat(c, "fixed")
    coef = _flat_rat(c, "coef")
    one_minus = 1 - alpha
    return (
        f"gate: L={_par(alpha)}L{signed(beta)}",
        f"rw: (1{MINUS}{_par(alpha)})L={num(beta)}",
        f"eval: 1{MINUS}{_par(alpha)}={num(one_minus)}",
        f"eval: L={num(beta)}/{_par(one_minus)}={num(fixed)}",
        f"eval: c=x{_sub(0)}{MINUS}L={num(x0)}{MINUS}{_par(fixed)}={num(coef)}",
        f"eval: x{_sub(1)}={_par(alpha)}·{_par(x0)}{signed(beta)}={num(alpha * x0 + beta)}"
        f"=L+cα={num(fixed)}{signed(coef * alpha)}",
    )

_CLASS_GLYPH = {-1: "<", 1: ">", 0: "="}


@renders("stability_1d", goal="x*, sgn g′(x*)")
def _stability_1d(c: dict) -> tuple[str, ...]:
    """x'=g(x): exhibit the equilibria as factors, then classify by sgn g'.

    The factored form ``g(x)=2(x+3)(x−3)²`` proves every declared equilibrium
    is a root in ONE line (and shows the multiplicity that makes a point
    semistable), where per-point evaluation of a cubic costs ~45 tokens each.
    If the factorisation does not reproduce the coefficients exactly the
    renderer falls back to explicit evaluations.
    """
    g_coeffs = _poly(c.get("g_coeffs"))
    g_prime = _pder(g_coeffs)
    equilibria = [_rat(point) for point in (c.get("equilibria") or [])]
    signs = list(c.get("g_prime_signs") or [])
    classes = list(c.get("classes") or [])
    factored = _factor_str(g_coeffs, equilibria)
    lines = [
        f"eval: g(x)={_poly_str(g_coeffs)}"
        + (f"={factored.partition('=')[2]}" if factored else "")
        + f"; g′(x)={_poly_str(g_prime)}"
    ]
    if factored is None:
        lines.extend(_eval_line(g_coeffs, point, name="g") for point in equilibria)
    for index, point in enumerate(equilibria):
        sign = int(signs[index]) if index < len(signs) else 0
        label = str(classes[index]) if index < len(classes) else ""
        # sgn is read off the same evaluation; a zero slope already ends the
        # line with "=0", so only a nonzero sign needs the comparison appended.
        verdict = f"→{label}" if sign == 0 else f"{_CLASS_GLYPH[sign]}0→{label}"
        lines.append(_eval_line(g_prime, point, name="g′") + verdict)
    return tuple(lines)

@renders("eigen_stability_gate", goal="Re λ_i<0 ∀i?")
def _eigen_stability_gate(c: dict) -> tuple[str, ...]:
    """Asymptotic stability iff every eigenvalue has negative real part."""
    eigs = list(c.get("eigs") or [])
    stable = bool(c.get("asymptotically_stable"))
    parts: list[str] = []
    for index, eig in enumerate(eigs, start=1):
        if isinstance(eig, (list, tuple)) and len(eig) == 4:
            real = Fraction(int(eig[0]), int(eig[1]))
            imaginary = Fraction(int(eig[2]), int(eig[3]))
            subject = f"ℜ({num(real)}{signed(imaginary)}i)"
        else:
            real = _rat(eig)
            subject = f"ℜ(λ{_sub(index)})"
        parts.append(f"{subject}={num(real)}{'<' if real < 0 else '≥'}0")
    verdict = "⊤→stable" if stable else "⊥→unstable"
    return ("gate: " + ", ".join(parts), f"gate: ⋀={verdict}")

def _power_label(exponent: int) -> str:
    return "M" if exponent == 1 else "M" + _sup(exponent)


def _matrix_str(matrix: list[list[Fraction]]) -> str:
    return "[" + ";".join(",".join(num(v) for v in row) for row in matrix) + "]"


@renders("matrix_power_2x2", goal="M^k x₀")
def _matrix_power_2x2(c: dict) -> tuple[str, ...]:
    """Iterate the state x_(k+1)=M·x_k, which is what the stage's answer is.

    The payload also certifies M^t itself, but the ANSWER is x_t, and running
    the recurrence on the 2-vector costs two multiply-adds per step where
    forming M^t costs eight. Same certified x_t, ~half the tokens, and it is
    the recurrence the substage is named for. The final vector is taken from
    the payload so the trace cannot drift from the answer.
    """
    m = [[_rat(v) for v in row] for row in (c.get("m") or [])]
    t = int(c.get("t", 0))
    if not m or "x0" not in c or "xt" not in c:  # matrix-only payload
        power = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
        lines = []
        for step in range(1, t + 1):
            nxt = [
                [power[0][0] * m[0][0] + power[0][1] * m[1][0],
                 power[0][0] * m[0][1] + power[0][1] * m[1][1]],
                [power[1][0] * m[0][0] + power[1][1] * m[1][0],
                 power[1][0] * m[0][1] + power[1][1] * m[1][1]],
            ]
            if step > 1:
                lines.append(
                    f"eval: {_power_label(step)}={_power_label(step - 1)}·M={_matrix_str(nxt)}"
                )
            power = nxt
        return tuple(lines)
    vector = [_rat(v) for v in (c.get("x0") or [])]
    xt = [_rat(v) for v in (c.get("xt") or [])]
    lines = [f"rw: x_(k+1)=M·x_k"]
    for step in range(1, t + 1):
        body = ";".join(
            f"{_par(m[i][0])}·{_par(vector[0])}+{_par(m[i][1])}·{_par(vector[1])}"
            for i in (0, 1)
        )
        vector = [m[0][0] * vector[0] + m[0][1] * vector[1],
                  m[1][0] * vector[0] + m[1][1] * vector[1]]
        target = xt if step == t else vector
        lines.append(
            f"eval: x{_sub(step)}=[{body}]=[" + ";".join(num(v) for v in target) + "]"
        )
    return tuple(lines)

@renders("logistic_closed_form", goal="C")
def _logistic_closed_form(c: dict) -> tuple[str, ...]:
    """C from the initial condition P(0)=P0 on P(t)=K/(1+C·e^(−rt))."""
    rate = _rat(c.get("r"))
    capacity = _rat(c.get("K"))
    initial = _rat(c.get("P0"))
    constant = _rat(c.get("C"))
    if initial == 0:  # oracle forbids P0=0; render the gate rather than divide
        return (
            f"rw: P(t)=K/(1+C·e^{{{MINUS}{_coef_x(rate, 't')}}})",
            f"eval: P{_sub(0)}=0",
            f"gate: K/P{_sub(0)}∄",
        )
    ratio = capacity / initial
    quotient = f"{num(capacity)}/{num(initial)}"
    ratio_chain = quotient if quotient == num(ratio) else f"{quotient}={num(ratio)}"
    return (
        f"rw: P(t)=K/(1+C·e^{{{MINUS}{_coef_x(rate, 't')}}})",
        f"eval: e{_sup(0)}=1⇒P(0)=K/(1+C)",
        f"gate: K/(1+C)=P{_sub(0)}⇒1+C=K/P{_sub(0)}",
        f"eval: K/P{_sub(0)}={ratio_chain}",
        f"eval: C={num(ratio)}{MINUS}1={num(constant)}",
    )

# ---------------------------------------------------------------------------
# Stage 77 -- numerical and approximation methods
#
# Float-free by contract: 77.1 replays decimal.Decimal ROUND_HALF_UP, every
# other substage stays in Fraction. Rendered lines mirror that exactly -- 49/4,
# never 12.25.
# ---------------------------------------------------------------------------


def _dec(value: Decimal) -> str:
    """Positional decimal string with the canonical minus glyph (no exponent)."""
    return format(value, "f").replace("-", MINUS)


@renders("round_half_up", goal="round(v,q)")
def _round_half_up(c: dict) -> tuple[str, ...]:
    """Locate the quantum, split value = multiple + remainder, compare to half.

    ROUND_HALF_UP is round-half-away-from-zero, so the split is performed on
    |value| and the sign restored; the builder only draws positives, but the
    negative lane is handled rather than silently wrong.
    """
    value = Decimal(str(c.get("value", "0")))
    mode = str(c.get("mode", "dp"))
    places = int(c.get("places", 0))
    result = Decimal(str(c.get("result", "0")))
    magnitude = abs(value)
    lines: list[str] = []
    if value < 0:
        lines.append(f"eval: |v|={_dec(magnitude)}")
    if mode == "sigfig":
        adjusted = magnitude.adjusted() if magnitude != 0 else 0
        lines.append(
            f"gate: 10^({num(adjusted)})≤{_dec(magnitude)}<10^({num(adjusted + 1)})"
        )
        exponent = adjusted - places + 1
        lines.append(
            f"eval: k={num(adjusted)}{MINUS}{num(places)}+1={num(exponent)}"
        )
    else:
        exponent = -places
    quantum = Decimal(1).scaleb(exponent)
    lines.append(f"eval: q=10^({num(exponent)})={_dec(quantum)}")
    lower = magnitude.quantize(quantum, rounding=ROUND_FLOOR)
    remainder = magnitude - lower
    half = quantum / 2
    lines.append(f"eval: {_dec(magnitude)}={_dec(lower)}+{_dec(remainder)}")
    lines.append(f"eval: q/2={_dec(half)}")
    if remainder >= half:
        lines.append(f"gate: {_dec(remainder)}≥{_dec(half)}")
        rounded = lower + quantum
        lines.append(f"eval: {_dec(lower)}+{_dec(quantum)}={_dec(rounded)}")
    else:
        lines.append(f"gate: {_dec(remainder)}<{_dec(half)}")
        rounded = lower
        lines.append(f"eval: r={_dec(rounded)}")
    if value < 0:
        lines.append(f"eval: r={MINUS}{_dec(rounded)}={_dec(result)}")
    return tuple(lines)


@renders("error_propagation_first_order", goal="|Δy|")
def _error_propagation_first_order(c: dict) -> tuple[str, ...]:
    """|Δy| ≤ |f'(x)|·|Δx|, then the relative bound (or its f(x)=0 gate)."""
    dx = _rat(c.get("dx_bound"))
    derivative = _rat(c.get("deriv_at_x"))
    abs_bound = _rat(c.get("abs_bound"))
    lines = [
        "rw: |Δy|≤|f′(x)|·|Δx|",
        f"eval: |f′(x)|=|{num(derivative)}|={num(abs(derivative))}",
        f"eval: |Δy|≤{num(abs(derivative))}·{num(dx)}={num(abs_bound)}",
    ]
    if c.get("rel_undefined"):
        lines.append(f"eval: f(x)={num(_rat(c.get('f_at_x', 0)))}")
        lines.append(f"gate: {_par(abs_bound)}/0∄")
        return tuple(lines)
    if "rel_bound" in c:
        f_at_x = _rat(c.get("f_at_x"))
        rel = _rat(c.get("rel_bound"))
        lines.append("rw: ρ=|Δy|/|f(x)|")
        lines.append(f"eval: |f(x)|=|{num(f_at_x)}|={num(abs(f_at_x))}")
        lines.append(f"eval: ρ={_par(abs_bound)}/{_par(abs(f_at_x))}={num(rel)}")
    return tuple(lines)


@renders("bisection_bracket", goal="[a_k,b_k]")
def _bisection_bracket(c: dict) -> tuple[str, ...]:
    """Every iterate shown: midpoint, its sign test, and the half that is kept.

    The builder only ever emits f=x²−c (a non-square c, so no midpoint is a
    root). For that family the sign of f(m) IS the comparison m² vs c, which
    is both the real mathematics and one line instead of three. Any other
    polynomial falls back to explicit f-evaluations.

    NOTE (reported upstream): the builder draws 2..5 halvings; at 4-5 halvings
    the exact rationals alone (denominators to 32, squares to 1024) push the
    trace past the 512-token training ceiling. Capping the halving count is a
    generator-side decision, not something a renderer can compress away.
    """
    coeffs = _poly(c.get("poly"))
    square_family = (
        len(coeffs) == 3 and coeffs[2] == 1 and coeffs[1] == 0 and coeffs[0] < 0
    )
    radicand = -coeffs[0] if square_family else None
    lines = [f"eval: f(x)={_poly_str(coeffs)}"]

    def sign_line(point: Fraction, label: str, keep: str = "") -> str:
        value = _peval(coeffs, point)
        relation = ">" if value > 0 else ("<" if value < 0 else "=")
        if square_family:
            return f"{label}{_sup(2)}={num(point * point)}{relation}{num(radicand)}{keep}"
        return _eval_line(coeffs, point, arg=label).partition(": ")[2] + f"{relation}0{keep}"

    if c.get("gate") is False:
        lo, hi = _rat(c.get("lo")), _rat(c.get("hi"))
        return tuple(lines + [f"gate: {sign_line(lo, num(lo))}, {sign_line(hi, num(hi))}"])

    brackets = [(_rat(pair[0]), _rat(pair[1])) for pair in (c.get("brackets") or [])]
    if not brackets:
        return tuple(lines)
    lo, hi = brackets[0]
    if square_family:
        lines.append(
            f"gate: {num(lo)}{_sup(2)}={num(lo * lo)}<{num(radicand)}<"
            f"{num(hi * hi)}={num(hi)}{_sup(2)}"
        )
    else:
        lines.append(f"gate: {sign_line(lo, num(lo))}, {sign_line(hi, num(hi))}")
    for index in range(1, len(brackets)):
        prev_lo, prev_hi = brackets[index - 1]
        mid = (prev_lo + prev_hi) / 2
        new_lo, new_hi = brackets[index]
        keep = f"→[{num(new_lo)},{num(new_hi)}]"
        # Midpoint and its sign test share a line: they are one halving step,
        # and separate steps cost ~2 tokens of step token for no extra signal.
        lines.append(
            f"eval: m{_sub(index)}=({num(prev_lo)}+{num(prev_hi)})/2={num(mid)}, "
            + sign_line(mid, f"m{_sub(index)}", keep)
        )
    return tuple(lines)

@renders("newton_root_step", goal="x₁")
def _newton_root_step(c: dict) -> tuple[str, ...]:
    """x₁ = x₀ − f(x₀)/f′(x₀), with both samples and the quotient shown."""
    coeffs = _poly(c.get("poly"))
    derivative = _pder(coeffs)
    x0 = _flat_rat(c, "x0")
    slope = _peval(derivative, x0)
    lines = [f"eval: f(x)={_poly_str(coeffs)}; f′(x)={_poly_str(derivative)}"]
    if c.get("zero_derivative") or slope == 0:
        lines.append(_eval_line(derivative, x0, name="f′"))
        lines.append(f"gate: f′(x{_sub(0)})=0⇒x{_sub(1)}∄")
        return tuple(lines)
    value = _peval(coeffs, x0)
    quotient = value / slope
    x1 = _flat_rat(c, "x1")
    # Every link of the chain restates x₁: `x₀−f/f′`, then `x₀−(f/f′ reduced)`, then
    # the value. Writing the reduced quotient alone as a middle term
    # (`x₁=2−(−11)/4=−11/4=19/4`) asserted `2−(−11)/4 = −11/4` (Q-DSL W1, 2026-11-06).
    raw_quotient = f"{_par(value)}/{_par(slope)}"
    chain = f"{num(x0)}{MINUS}{raw_quotient}"
    if raw_quotient != num(quotient):
        chain += f"={num(x0)}{MINUS}{_par(quotient)}"
    return tuple(lines + [
        _eval_line(coeffs, x0),
        _eval_line(derivative, x0, name="f′"),
        f"rw: x{_sub(1)}=x{_sub(0)}{MINUS}f(x{_sub(0)})/f′(x{_sub(0)})",
        f"eval: x{_sub(1)}={chain}={num(x1)}",
    ])

@renders("quadrature_trap_mid", goal="∫f dx")
def _quadrature_trap_mid(c: dict) -> tuple[str, ...]:
    """Composite rule with every node evaluated, then weighted and scaled by h.

    NOTE (reported upstream): with the builder's n up to 8 and a degree-3
    integrand this derivation legitimately exceeds the 512-token training
    ceiling -- nine polynomial evaluations at fractional nodes is the actual
    mathematics, and compressing it further would reintroduce a magic jump.
    Capping n (or the degree) is a generator-side decision.
    """
    coeffs = _poly(c.get("poly"))
    lo = _rat(c.get("lo"))
    hi = _rat(c.get("hi"))
    n = int(c.get("n", 1))
    rule = str(c.get("rule", "trapezoid"))
    value = _rat(c.get("value"))
    if n <= 0:
        return (f"eval: f(x)={_poly_str(coeffs)}",)
    h = (hi - lo) / n
    lines = [
        f"eval: f(x)={_poly_str(coeffs)}",
        f"eval: h=({num(hi)}{MINUS}{_par(lo)})/{n}={num(h)}",
    ]
    if rule == "midpoint":
        nodes = [lo + Fraction(2 * i + 1, 2) * h for i in range(n)]
        lines.append(f"rw: m_i={num(lo)}+(2i+1)/2·{_par(h)}")
        lines.extend(_eval_line(coeffs, node) for node in nodes)
        total = sum((_peval(coeffs, node) for node in nodes), Fraction(0))
        lines.append(_sum_line([_peval(coeffs, node) for node in nodes], "T"))
    else:
        nodes = [lo + i * h for i in range(n + 1)]
        lines.append(f"rw: x_i={num(lo)}+i·{_par(h)}")
        lines.extend(_eval_line(coeffs, node) for node in nodes)
        f_lo, f_hi = _peval(coeffs, lo), _peval(coeffs, hi)
        ends = (f_lo + f_hi) / 2
        interior = [_peval(coeffs, node) for node in nodes[1:-1]]
        lines.append(
            f"eval: (f({num(lo)})+f({num(hi)}))/2=({num(f_lo)}{signed(f_hi)})/2={num(ends)}"
        )
        if interior:
            inner = sum(interior, Fraction(0))
            terms = "".join(num(v) if i == 0 else signed(v) for i, v in enumerate(interior))
            lines.append(f"eval: T={num(ends)}+({terms})={num(ends + inner)}")
            total = ends + inner
        else:
            total = ends
            lines.append(f"eval: T={num(total)}")
    lines.append(f"eval: I=h·T={_par(h)}·{_par(total)}={num(value)}")
    return tuple(lines)

_DIFF_FORM = {
    "forward": "D=(f(x+h){0}f(x))/h",
    "backward": "D=(f(x){0}f(x{0}h))/h",
    "centered": "D=(f(x+h){0}f(x{0}h))/(2h)",
}


def _sub_operand(text: str) -> str:
    """Right operand of a subtraction: parenthesised only when negative."""
    return f"({text})" if text.startswith(MINUS) else text


def _quotient_line(f_left: Fraction, f_right: Fraction, scale: Fraction, value: Fraction) -> str:
    """``D=(477/32−991/32)/(1/2)=(−514/32)·2=−1028/32=−257/8``.

    Three transformations the old line fused into one: the two evaluations
    are put over a common denominator before subtracting (623/8−52 was a live
    miss), the division by a fraction is written as the reciprocal product
    (the stage-3 flip, which CLAUDE.md names as the canonical magic jump),
    and the raw product is reduced on its own step. Every intermediate is
    unreduced so each ``=`` is one operation. A two-line form (``Δf=`` then
    ``D=``) was measured at +12 tokens for the extra label and prefix and
    rejected; the ceiling binds on this stage.
    """
    lcd = f_left.denominator * f_right.denominator // math.gcd(
        f_left.denominator, f_right.denominator)
    left_n = f_left.numerator * (lcd // f_left.denominator)
    right_n = f_right.numerator * (lcd // f_right.denominator)
    diff_n = left_n - right_n
    chain = [f"({num(f_left)}{MINUS}{_sub_operand(num(f_right))})/{_par(scale)}"]
    if f_left.denominator != lcd or f_right.denominator != lcd:
        chain.append(
            f"({over(left_n, lcd)}{MINUS}{_sub_operand(over(right_n, lcd))})/{_par(scale)}"
        )
    if scale == 1:
        raw_n, raw_d = diff_n, lcd  # dividing by 1 is not a step
    elif scale.denominator == 1:
        chain.append(f"({over(diff_n, lcd)})/{_par(scale)}")
        raw_n, raw_d = diff_n, lcd * scale.numerator
    else:
        flip = 1 / scale
        chain.append(f"({over(diff_n, lcd)})·{_par(flip)}")
        raw_n, raw_d = diff_n * flip.numerator, lcd * flip.denominator
    if raw_d < 0:
        raw_n, raw_d = -raw_n, -raw_d
    chain.append(over(raw_n, raw_d))
    chain.append(num(value))
    return "eval: D=" + eq_chain(*chain)


@renders("finite_difference", goal="Δf/h")
def _finite_difference(c: dict) -> tuple[str, ...]:
    """Difference quotient: sample points, both evaluations, then the quotient.

    Shape is a function of (rule, x, h), all stated in the question: the
    points line always appears; each evaluation line carries a
    common-denominator step exactly when its point is not an integer; the
    quotient line's inner steps are fixed by whether h is integral.
    """
    coeffs = _poly(c.get("poly"))
    x = _rat(c.get("x"))
    h = _rat(c.get("h"))
    if c.get("undefined") or h == 0:
        return (
            f"eval: f(x)={_poly_str(coeffs)}; h={num(h)}",
            f"gate: (f(x+h){MINUS}f(x))/h∄",
        )
    rule = str(c.get("rule", "forward"))
    value = _rat(c.get("value"))
    if rule == "forward":
        left, right, scale = x + h, x, h
        points = [f"x+h={num(x)}{signed(h)}={num(left)}"]
    elif rule == "backward":
        left, right, scale = x, x - h, h
        points = [f"x{MINUS}h={num(x)}{signed(-h)}={num(right)}"]
    else:
        left, right, scale = x + h, x - h, 2 * h
        points = [f"x+h={num(x)}{signed(h)}={num(left)}",
                  f"x{MINUS}h={num(x)}{signed(-h)}={num(right)}",
                  f"2h={num(scale)}"]
    lines = [
        f"rw: f(x)={_poly_str(coeffs)}; "
        f"{_DIFF_FORM.get(rule, _DIFF_FORM['forward']).format(MINUS)}",
        "eval: " + "; ".join(points),
    ]
    lines.append(_eval_line(coeffs, left, common_denominator=True))
    lines.append(_eval_line(coeffs, right, common_denominator=True))
    lines.append(_quotient_line(_peval(coeffs, left), _peval(coeffs, right), scale, value))
    return tuple(lines)

@renders("condition_number_rel", goal="κ")
def _condition_number_rel(c: dict) -> tuple[str, ...]:
    """κ=|x·f′(x)/f(x)|, with the f(x)=0 lane rendered as the gate it is."""
    coeffs = _poly(c.get("poly"))
    derivative = _pder(coeffs)
    x = _rat(c.get("x"))
    f_value = _peval(coeffs, x)
    lines = [
        f"eval: f(x)={_poly_str(coeffs)}; f′(x)={_poly_str(derivative)}",
        _eval_line(coeffs, x),
    ]
    if c.get("undefined") or f_value == 0:
        return tuple(lines + ["gate: x·f′(x)/0∄"])
    kappa = _rat(c.get("kappa"))
    slope = _peval(derivative, x)
    product = x * slope
    # The x·f′ product must be formed on the page: dropping this first stage
    # made 60 appear out of nowhere, which is the exact magic jump this module
    # exists to remove. It costs ~10 tokens and it is not optional.
    chain = [f"|{_par(x)}·{_par(slope)}/{_par(f_value)}|",
             f"|{num(product)}/{_par(f_value)}|",
             f"|{num(product / f_value)}|",
             num(kappa)]
    deduped = [chain[0]]
    for item in chain[1:]:
        if item != deduped[-1]:
            deduped.append(item)
    return tuple(lines + [
        _eval_line(derivative, x, name="f′"),
        "rw: κ=|x·f′(x)/f(x)|",
        "eval: κ=" + "=".join(deduped),
    ])

@renders("abs_diff_lt", goal="|a−b|<tol?")
def _abs_diff_lt(c: dict) -> tuple[str, ...]:
    """|a−b|<tol by exact rational comparison."""
    a = _rat(c.get("a"))
    b = _rat(c.get("b"))
    tol = _rat(c.get("tol"))
    difference = a - b
    return (
        f"eval: a{MINUS}b={num(a)}{MINUS}{_par(b)}={num(difference)}",
        f"eval: |{num(difference)}|={num(abs(difference))}",
        f"gate: {num(abs(difference))}<{num(tol)}",
    )
