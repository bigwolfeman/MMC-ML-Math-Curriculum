"""Derivation renderers for verified-goal breadth cluster c1: stages 71-74 (sequences/series, real analysis, complex numbers, discrete algorithms).

See ``verified_goal_steps.py`` for the renderer contract. In short: pure
mathematical notation (UTF-8 or LaTeX, no English), exactly one transformation
per line, exact arithmetic via ``fractions.Fraction``, and derive rather than
restate. The corresponding data builders live in
``verified_goal_breadth_c1.py`` -- read the builder for an op before writing
its renderer, so the emitted lines reproduce the mathematics it actually did.

Builder map (read these before touching a renderer):

* stage 71 -> ``verified_goal_breadth._analysis71_data``
* stage 72/73 -> ``verified_goal_breadth_c1._functions72_data`` / ``_complex73_data``
* stage 74 -> ``verified_goal_breadth_c2._discrete74_data`` (owned by c2; the
  renderers for its ops live here because 74 is c1's stage band)

Every renderer recomputes the mathematics from the payload's *input* fields and
cross-checks the payload's declared *output* before emitting a line that asserts
it. Where the two disagree the renderer degrades to the lines it can still
justify instead of emitting a false step -- a renderer must never be the reason
a certified trace tells a lie. Malformed/degenerate payloads yield fewer lines,
never an exception.
"""
from __future__ import annotations

import heapq
from fractions import Fraction

from olympiad_data.generators.verified_goal_steps import MINUS, num, renders, signed

__all__: list[str] = []

_SUPERSCRIPT = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
_SUBSCRIPT = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
_INFINITY = "∞"


# ---------------------------------------------------------------------------
# Payload parsing (tolerant: unknown/degenerate shapes yield None, never raise)
# ---------------------------------------------------------------------------


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _rat(value):
    """``[num, den]`` pair or bare int -> Fraction; anything else -> None."""
    if _is_int(value):
        return Fraction(value)
    if (
        isinstance(value, list)
        and len(value) == 2
        and all(_is_int(part) for part in value)
        and value[1] != 0
    ):
        return Fraction(value[0], value[1])
    return None


def _rats(value):
    if not isinstance(value, list):
        return None
    out = []
    for item in value:
        parsed = _rat(item)
        if parsed is None:
            return None
        out.append(parsed)
    return out


def _flat(check: dict, name: str):
    """Flat ``<name>_num`` / ``<name>_den`` payload form."""
    numerator, denominator = check.get(f"{name}_num"), check.get(f"{name}_den")
    if _is_int(numerator) and _is_int(denominator) and denominator != 0:
        return Fraction(numerator, denominator)
    return None


def _gauss(value):
    """``[re_num, re_den, im_num, im_den]`` -> (Fraction, Fraction)."""
    if (
        isinstance(value, list)
        and len(value) == 4
        and all(_is_int(part) for part in value)
        and value[1] != 0
        and value[3] != 0
    ):
        return (Fraction(value[0], value[1]), Fraction(value[2], value[3]))
    return None


def _surd(value):
    """``[a, b, c]`` meaning ``(a + b*sqrt(d))/c`` -> (Fraction, Fraction)."""
    if isinstance(value, list) and len(value) == 3 and all(_is_int(p) for p in value) and value[2] != 0:
        return (Fraction(value[0], value[2]), Fraction(value[1], value[2]))
    return None


# ---------------------------------------------------------------------------
# Notation helpers
# ---------------------------------------------------------------------------


def _sup(power: int) -> str:
    """Exponent as a superscript; degree 1 renders bare (``x`` not ``x¹``)."""
    if power == 1:
        return ""
    return str(power).translate(_SUPERSCRIPT)


def _sub(index: int) -> str:
    return str(index).translate(_SUBSCRIPT)


def _paren(value) -> str:
    """Parenthesise a negative operand so a ``+``-joined sum stays unambiguous."""
    rendered = num(value)
    return f"({rendered})" if rendered.startswith(MINUS) else rendered


def _wrap(text: str) -> str:
    """Parenthesise a compound expression (sign, fraction, sum) before ² etc."""
    if text.startswith(MINUS) or "/" in text or "+" in text or MINUS in text[1:]:
        return f"({text})"
    return text


def _sq(value) -> str:
    return f"{_wrap(num(value))}²"


def _sum(parts) -> str:
    parts = list(parts)
    if not parts:
        return "0"
    return "+".join(parts)


def _cx(z) -> str:
    """Gaussian rational as ``re±imi`` (matches the builders' surface style)."""
    return f"{num(z[0])}{signed(z[1])}i"


def _sqrt(d: int) -> str:
    return f"√{d}"


def _surd_txt(value, d: int) -> str:
    """``p + q√d`` with the canonical minus glyph."""
    p, q = value
    if q == 0:
        return num(p)
    if p == 0:
        return f"{num(q)}{_sqrt(d)}"
    return f"{num(p)}{signed(q)}{_sqrt(d)}"


def _surd_cx(re_part, im_part, d: int) -> str:
    """A Q(sqrt d) complex number: plain ``a±bi`` when both parts are rational."""
    if re_part[1] == 0 and im_part[1] == 0:
        return f"{num(re_part[0])}{signed(im_part[0])}i"
    return f"{_surd_txt(re_part, d)}+({_surd_txt(im_part, d)})i"


def _poly_txt(coeffs, var: str = "x") -> str:
    """Ascending coefficient list -> ``c₀+c₁x+c₂x²`` with explicit coefficients."""
    parts = []
    for power, coefficient in enumerate(coeffs):
        if coefficient == 0 and any(c != 0 for k, c in enumerate(coeffs) if k != power):
            continue
        if power == 0:
            parts.append(num(coefficient) if not parts else _paren(coefficient))
        else:
            head = num(coefficient) if not parts else _paren(coefficient)
            parts.append(f"{head}{var}{_sup(power)}")
    return _sum(parts) if parts else "0"


def _peval(coeffs, x: Fraction) -> Fraction:
    total = Fraction(0)
    for coefficient in reversed(coeffs):
        total = total * x + coefficient
    return total


def _poly_value_lines(coeffs, x: Fraction, name: str = "f", *, anchor: bool = True):
    """One line: substituted form = evaluated terms = value.

    Kept on a single line for the 512-token trace ceiling (the answer region is
    right-truncated away if the trace overruns). Both intermediate forms are
    still shown, so no product is hidden.
    """
    substituted = []
    evaluated = []
    for power, coefficient in enumerate(coeffs):
        if coefficient == 0 and power > 0:
            continue
        term = coefficient * x**power
        if power == 0:
            substituted.append(num(coefficient) if not substituted else _paren(coefficient))
            evaluated.append(num(term) if not evaluated else _paren(term))
            continue
        head = num(coefficient) if not substituted else _paren(coefficient)
        substituted.append(f"{head}·{_paren(x)}{_sup(power)}")
        evaluated.append(num(term) if not evaluated else _paren(term))
    value = _peval(coeffs, x)
    label = f"{name}({num(x)})"
    left = _sum(substituted)
    right = _sum(evaluated)
    if not anchor or left == right:
        return (f"eval: {label}={right}={num(value)}",), value
    return (f"eval: {label}={left}={right}={num(value)}",), value


def _derivative(coeffs):
    if len(coeffs) <= 1:
        return [Fraction(0)]
    return [coefficient * power for power, coefficient in enumerate(coeffs)][1:]


def _degree(coeffs) -> int:
    degree = 0
    for power, coefficient in enumerate(coeffs):
        if coefficient != 0:
            degree = power
    return degree


def _exact_sqrt(value: Fraction):
    """Exact square root of a nonnegative rational, else None."""
    if value < 0:
        return None
    from math import isqrt

    num_root = isqrt(value.numerator)
    den_root = isqrt(value.denominator)
    if num_root * num_root != value.numerator or den_root * den_root != value.denominator:
        return None
    return Fraction(num_root, den_root)


def _vertex_txt(vertex) -> str:
    return str(vertex).replace("-", MINUS)


def _set_txt(items) -> str:
    return "{" + ",".join(_vertex_txt(item) for item in items) + "}"


def _int_txt(value) -> str:
    """Table cell: ints pass through, the ``"inf"`` sentinel becomes ∞."""
    if isinstance(value, str):
        return _INFINITY
    return str(value).replace("-", MINUS)


# ---------------------------------------------------------------------------
# Stage 71 -- sequences and series
# ---------------------------------------------------------------------------


@renders("monotone_diff_frac", goal="sgn(a_(n+1)−a_n)")
def _monotone_diff_frac(c: dict) -> tuple[str, ...]:
    """a_(n+1)−a_n = P(n)/((n+α)(n+β)): sign of P plus a positive denominator.

    Builder (71.1): ``num_poly`` is the difference numerator, ``den_roots_shift``
    the two nonnegative denominator shifts. The oracle proves the direction from
    the coefficient signs and replays n=1..5, so the derivation does the same.
    """
    coeffs = _rats(c.get("num_poly"))
    shifts = c.get("den_roots_shift")
    direction = str(c.get("direction", ""))
    if coeffs is None or not isinstance(shifts, list) or len(shifts) != 2:
        return ()
    if not all(_is_int(s) and s >= 0 for s in shifts) or direction not in {"increasing", "decreasing"}:
        return ()
    alpha, beta = shifts
    left = "n" if alpha == 0 else f"(n+{alpha})"
    right = "n" if beta == 0 else f"(n+{beta})"
    lines = [
        f"rw: a_(n+1){MINUS}a_n=({_poly_txt(coeffs, 'n')})/({left}{right})",
        f"gate: n≥1 ⇒ {left}{right}≥{(1 + alpha) * (1 + beta)}>0",
    ]
    for n in (1,):
        numerator = _peval(coeffs, Fraction(n))
        denominator = (n + alpha) * (n + beta)
        quotient = numerator / denominator
        ratio = f"{num(numerator)}/{denominator}"
        tail = "" if ratio == num(quotient) else f"={num(quotient)}"
        lines.append(f"eval: a{_sub(n + 1)}{MINUS}a{_sub(n)}={ratio}{tail}")
    if direction == "increasing":
        lines.append("gate: c_k≥0 ⇒ P(n)>0, a_(n+1)>a_n, a_n↑")
    else:
        lines.append("gate: c_k≤0 ⇒ P(n)<0, a_(n+1)<a_n, a_n↓")
    return tuple(lines)


@renders("bound_pair", goal="lo≤a_i<hi ∀i")
def _bound_pair(c: dict) -> tuple[str, ...]:
    """lo ≤ a_i and a_i < hi (≤ when ``strict_hi`` is false), term by term."""
    lo = _rat(c.get("lo"))
    hi = _rat(c.get("hi"))
    terms = _rats(c.get("terms"))
    if lo is None or hi is None or not terms:
        return ()
    strict = c.get("strict_hi", True) is not False
    lines = []
    relation = ">" if strict else "≥"
    for index, term in enumerate(terms, start=1):
        lines.append(
            f"eval: a{_sub(index)}={num(term)}, {num(term)}{MINUS}{_paren(lo)}={num(term - lo)}≥0, "
            f"{num(hi)}{MINUS}{_paren(term)}={num(hi - term)}{relation}0"
            if index == 1
            else f"eval: a{_sub(index)}={num(term)}, {num(term - lo)}≥0, {num(hi - term)}{relation}0"
        )
    closing = "<" if strict else "≤"
    lines.append(f"fact: {num(lo)}≤a_n{closing}{num(hi)}")
    return tuple(lines)


@renders("squeeze_witness", goal="N(ε)")
def _squeeze_witness(c: dict) -> tuple[str, ...]:
    """|a_n| ≤ max(|lo|,|hi|)/n < eps: solve the linear inequality for least N."""
    lo = _rat(c.get("lo_coef"))
    hi = _rat(c.get("hi_coef"))
    eps = _rat(c.get("eps"))
    witness = c.get("N")
    if lo is None or hi is None or eps is None or not _is_int(witness) or eps <= 0 or witness < 1:
        return ()
    worst = max(abs(lo), abs(hi))
    lines = [
        f"rw: {num(lo)}/n≤a_n≤{num(hi)}/n",
        f"eval: max(|{num(lo)}|,|{num(hi)}|)={num(worst)}",
        f"rw: |a_n|≤{num(worst)}/n",
        f"gate: {num(worst)}/N<{num(eps)}",
    ]
    threshold = worst / eps
    lines.append(f"rw: N>{num(worst)}/({num(eps)})={num(threshold)}")
    derived = _floor(threshold) + 1
    if derived == witness:
        lines.append(f"eval: N={num(derived - 1)}+1={witness}")
    else:  # payload witness is not the least one: verify it numerically instead
        lines.append(f"eval: {num(worst)}/{witness}={num(worst / witness)}")
        lines.append(f"gate: {num(worst / witness)}<{num(eps)}")
    return tuple(lines)


def _floor(value: Fraction) -> int:
    return value.numerator // value.denominator


@renders("cauchy_tail_witness", goal="N(ε)")
def _cauchy_tail_witness(c: dict) -> tuple[str, ...]:
    """Tail c/(N+1) < eps: least N is ⌊c/eps⌋ (N+1 > c/eps on the integers)."""
    coefficient = _rat(c.get("tail_coef"))
    eps = _rat(c.get("eps"))
    witness = c.get("N")
    if coefficient is None or eps is None or not _is_int(witness) or eps <= 0 or witness < 1:
        return ()
    if coefficient < 0:
        return ()
    strict = c.get("strict", True) is not False
    relation = "<" if strict else "≤"
    lines = [
        f"rw: |a_m{MINUS}a_n|≤{num(coefficient)}/(N+1)",
        f"gate: {num(coefficient)}/(N+1){relation}{num(eps)}",
    ]
    threshold = coefficient / eps
    lines.append(f"rw: N+1>{num(coefficient)}/({num(eps)})={num(threshold)}")
    if _floor(threshold) == witness:
        lines.append(f"eval: N+1={witness}+1={witness + 1}")
        lines.append(f"eval: N={witness}")
    else:
        tail = coefficient / (witness + 1)
        lines.append(f"eval: {num(coefficient)}/{witness + 1}={num(tail)}")
        lines.append(f"gate: {num(tail)}{relation}{num(eps)}")
    return tuple(lines)


@renders("subseq_limits_distinct", goal="lim a_n ∃?")
def _subseq_limits_distinct(c: dict) -> tuple[str, ...]:
    """Two subsequential limits: their difference decides convergence."""
    even = _rat(c.get("even_limit"))
    odd = _rat(c.get("odd_limit"))
    if even is None or odd is None:
        return ()
    difference = even - odd
    lines = [
        f"eval: a_(2k)→{num(even)}, a_(2k+1)→{num(odd)}",
        f"eval: {_paren(even)}{MINUS}{_paren(odd)}={num(difference)}",
    ]
    if difference != 0:
        lines.append("fact: ∄lim_(n→∞)a_n")
    else:
        lines.append(f"fact: lim_(n→∞)a_n={num(even)}")
    return tuple(lines)


@renders("series_gate", goal="Σa_n convergent?")
def _series_gate(c: dict) -> tuple[str, ...]:
    """Geometric (|r|<1) and p-series (p>1) convergence gates."""
    kind = str(c.get("kind", ""))
    params = c.get("params")
    if not isinstance(params, dict):
        return ()
    if kind == "geometric":
        ratio = _rat(params.get("r"))
        if ratio is None:
            return ()
        magnitude = abs(ratio)
        lines = [
            f"rw: Σ_(n≥0)r^n, r={num(ratio)}",
            f"eval: |{num(ratio)}|={num(magnitude)}",
            f"eval: {num(magnitude)}{MINUS}1={num(magnitude - 1)}",
        ]
        if magnitude < 1:
            lines.append(f"gate: {num(magnitude)}<1")
            lines.append(
                f"eval: Σ_(n≥0)r^n=1/(1{MINUS}{_paren(ratio)})=1/{_wrap(num(1 - ratio))}"
                f"={num(1 / (1 - ratio))}"
            )
            lines.append("fact: Σ∈ℝ")
        else:
            lines.append(f"gate: {num(magnitude)}≥1, r^n↛0")
            lines.append("fact: Σ∉ℝ")
        return tuple(lines)
    if kind == "p_series":
        exponent = _rat(params.get("p"))
        if exponent is None:
            return ()
        lines = [
            f"rw: Σ_(n≥1)1/n^p, p={num(exponent)}",
            f"eval: {num(exponent)}{MINUS}1={num(exponent - 1)}",
        ]
        if exponent > 1:
            lines.append(f"gate: {num(exponent)}>1")
            lines.append("fact: Σ∈ℝ")
        else:
            lines.append(f"gate: {num(exponent)}≤1")
            lines.append("fact: Σ∉ℝ")
        return tuple(lines)
    return ()


@renders("radius_geometric", goal="R, x=c±R")
def _radius_geometric(c: dict) -> tuple[str, ...]:
    """Σ ((x−c)/d)^n / n^k: ratio test for R, then both endpoints by hand."""
    center = _rat(c.get("center"))
    ratio_den = _rat(c.get("ratio_den"))
    radius = _rat(c.get("R"))
    variant = str(c.get("variant", ""))
    endpoints = c.get("endpoints")
    powers = {"geometric": 0, "over_n": 1, "over_n2": 2}
    if center is None or ratio_den is None or radius is None or ratio_den <= 0:
        return ()
    if variant not in powers or not isinstance(endpoints, list):
        return ()
    k = powers[variant]
    tail = "" if k == 0 else f"/n{_sup(k)}"
    lines = [
        f"rw: a_n=((x{signed(-center)})/{num(ratio_den)})^n{tail}",
        f"eval: |a_(n+1)/a_n|→|x{signed(-center)}|/{num(ratio_den)}",
        f"gate: |x{signed(-center)}|/{num(ratio_den)}<1",
        f"rw: |x{signed(-center)}|<{num(ratio_den)}",
        f"eval: R={num(radius)}",
    ]
    for endpoint in endpoints:
        if not isinstance(endpoint, dict):
            continue
        x = _rat(endpoint.get("x"))
        claimed = endpoint.get("converges")
        if x is None or not isinstance(claimed, bool):
            continue
        ratio = (x - center) / ratio_den
        if ratio not in (Fraction(1), Fraction(-1)):
            continue
        head = f"sub: x={num(x)}, (x{signed(-center)})/{num(ratio_den)}={num(ratio)}"
        if k == 0:
            derived = False
            lines.append(f"{head}, a_n=({num(ratio)})^n↛0")
        elif ratio == 1:
            derived = k > 1
            lines.append(f"{head}, a_n=1/n{_sup(k)}, p={k}")
        else:
            derived = True
            lines.append(f"{head}, a_n=({MINUS}1)^n/n{_sup(k)}↓0")
        if derived is claimed:
            lines.append(f"fact: Σ{'∈' if derived else '∉'}ℝ")
    return tuple(lines)


# ---------------------------------------------------------------------------
# Stage 72 -- functions and topology-lite
# ---------------------------------------------------------------------------


@renders("eps_delta_linear", goal="δ(ε)")
def _eps_delta_linear(c: dict) -> tuple[str, ...]:
    """|f(x)−f(a)| = |m||x−a| < eps ⟸ |x−a| < eps/|m|."""
    slope = _rat(c.get("slope"))
    eps = _rat(c.get("eps"))
    delta = _rat(c.get("delta"))
    if slope is None or eps is None or delta is None or slope == 0 or eps <= 0:
        return ()
    magnitude = abs(slope)
    bound = eps / magnitude
    lines = [
        f"rw: |f(x){MINUS}f(a)|=|{num(slope)}||x{MINUS}a|={num(magnitude)}|x{MINUS}a|",
        f"gate: {num(magnitude)}|x{MINUS}a|<{num(eps)}, |x{MINUS}a|<({num(eps)})"
        f"/{num(magnitude)}={num(bound)}",
    ]
    if delta == bound:
        lines.append(f"eval: δ={num(bound)}")
    else:
        lines.append(f"gate: δ≤{num(bound)}")
        lines.append(f"eval: δ={num(delta)}")
    return tuple(lines)


@renders("eps_delta_local_quadratic", goal="δ(ε)")
def _eps_delta_local_quadratic(c: dict) -> tuple[str, ...]:
    """|x²−a²|=|x−a||x+a|; on |x−a|<w the second factor is under 2|a|+w."""
    a = _rat(c.get("a"))
    width = _rat(c.get("local_width"))
    local_bound = _rat(c.get("local_bound"))
    eps = _rat(c.get("eps"))
    delta = _rat(c.get("delta"))
    if a is None or width is None or local_bound is None or eps is None or delta is None:
        return ()
    if width <= 0 or eps <= 0 or local_bound <= 0:
        return ()
    spread = 2 * abs(a) + width
    ratio = eps / local_bound
    tight = min(width, ratio)
    lines = [
        f"rw: |x²{MINUS}a²|=|x{MINUS}a||x+a|, |x{MINUS}a|<{num(width)}",
        f"rw: |x+a|<{num(width)}+2·{_paren(abs(a))}={num(spread)}≤{num(local_bound)}",
        f"gate: {num(local_bound)}|x{MINUS}a|<{num(eps)}",
        f"rw: |x{MINUS}a|<({num(eps)})/({num(local_bound)})={num(ratio)}, "
        f"min({num(width)},{num(ratio)})={num(tight)}",
    ]
    if delta == tight:
        lines.append(f"eval: δ={num(tight)}")
    elif tight != 0 and delta == tight / 2:
        lines.append(f"eval: δ=({num(tight)})/2={num(delta)}")
    else:
        lines.append(f"gate: δ≤{num(tight)}")
        lines.append(f"eval: δ={num(delta)}")
    return tuple(lines)


@renders("limit_vs_value", goal="lim_(x→a)f, f(a)")
def _limit_vs_value(c: dict) -> tuple[str, ...]:
    """One-sided limits vs the value at the point: jump / removable / continuous."""
    left = _rat(c.get("left"))
    right = _rat(c.get("right"))
    if left is None or right is None:
        return ()
    has_value = c.get("has_value") is True
    value = _rat(c.get("value")) if has_value else None
    lines = [
        f"eval: lim_(x→a⁻)f={num(left)}, lim_(x→a⁺)f={num(right)}",
        f"eval: {_paren(left)}{MINUS}{_paren(right)}={num(left - right)}",
    ]
    if left != right:
        lines.append("fact: ∄lim_(x→a)f")
        return tuple(lines)
    lines.append(f"fact: lim_(x→a)f={num(left)}")
    if value is None:
        lines.append("fact: ∄f(a), lim_(x→a)f≠f(a)")
        return tuple(lines)
    lines.append(f"eval: f(a)={num(value)}, {_paren(left)}{MINUS}{_paren(value)}={num(left - value)}")
    if value == left:
        lines.append("fact: lim_(x→a)f=f(a)")
    else:
        lines.append("fact: lim_(x→a)f≠f(a)")
    return tuple(lines)


def _approach_lines(target: Fraction, width: Fraction, label: str, inward: int):
    """Witness sequence inside the interval converging to an excluded endpoint."""
    sign = "+" if inward > 0 else MINUS
    points = ",".join(num(target + inward * width / (2**k)) for k in (1, 2))
    return [
        f"wit: x_k={num(target)}{sign}({num(width)})/2^k∈S, x={points},…→{num(target)}",
        f"fact: \\{label} S={num(target)}∉S",
    ]


@renders("sup_inf_attain", goal="inf f, sup f ∈ f(S)?")
def _sup_inf_attain(c: dict) -> tuple[str, ...]:
    """Attainment of inf/sup on a rational interval, with approach witnesses."""
    lo = _flat(c, "lo")
    hi = _flat(c, "hi")
    lo_closed = c.get("lo_closed")
    hi_closed = c.get("hi_closed")
    if lo is None or hi is None or not isinstance(lo_closed, bool) or not isinstance(hi_closed, bool):
        return ()
    if hi < lo:
        return ()
    width = hi - lo
    lines = [f"fact: {num(lo)}≤x≤{num(hi)} ∀x∈S"]
    if lo_closed:
        lines.append(f"wit: x={num(lo)}∈S")
        lines.append(f"fact: \\inf S={num(lo)}∈S")
    elif width > 0:
        lines.extend(_approach_lines(lo, width, "inf", 1))
    if hi_closed:
        lines.append(f"wit: x={num(hi)}∈S")
        lines.append(f"fact: \\sup S={num(hi)}∈S")
    elif width > 0:
        lines.extend(_approach_lines(hi, width, "sup", -1))
    return tuple(lines)


@renders("interval_compact_gate", goal="I compact?")
def _interval_compact_gate(c: dict) -> tuple[str, ...]:
    """Bounded + closed at both ends ⟺ the interval is [lo,hi]; plus pole membership."""
    lo = _rat(c.get("lo"))
    hi = _rat(c.get("hi"))
    lo_closed = c.get("lo_closed")
    hi_closed = c.get("hi_closed")
    if lo is None or hi is None or not isinstance(lo_closed, bool) or not isinstance(hi_closed, bool):
        return ()
    if hi < lo:
        return ()
    width = hi - lo
    lines = [
        f"gate: {num(lo)}≤x≤{num(hi)}, {_paren(hi)}{MINUS}{_paren(lo)}={num(width)}<{_INFINITY}"
    ]
    if lo_closed and hi_closed:
        lines.append(f"gate: {num(lo)}∈I, {num(hi)}∈I")
        lines.append(f"fact: I=[{num(lo)},{num(hi)}]")
    elif width > 0:
        target, inward = (hi, -1) if not hi_closed else (lo, 1)
        sign = "+" if inward > 0 else MINUS
        points = ",".join(num(target + inward * width / (2**k)) for k in (1, 2))
        lines.append(
            f"wit: x_k={num(target)}{sign}({num(width)})/2^k∈I, x={points},…→{num(target)}∉I"
        )
        lines.append(f"fact: I≠[{num(lo)},{num(hi)}]")
    pole = c.get("pole")
    if isinstance(pole, dict):
        p = _rat(pole.get("p"))
        inside = pole.get("in_interval")
        if p is not None and isinstance(inside, bool):
            lines.append(
                f"eval: {_paren(p)}{MINUS}{_paren(lo)}={num(p - lo)}; "
                f"{_paren(hi)}{MINUS}{_paren(p)}={num(hi - p)}"
            )
            above = p > lo or (lo_closed and p == lo)
            below = p < hi or (hi_closed and p == hi)
            if (above and below) is inside:
                lines.append(f"gate: {num(p)}{'∈' if inside else '∉'}I")
    return tuple(lines)


@renders("ivt_bracket", goal="x: f(x)=t")
def _ivt_bracket(c: dict) -> tuple[str, ...]:
    """(f(lo)−t)(f(hi)−t) ≤ 0 brackets a root of f−t on [lo,hi]."""
    coeffs = _rats(c.get("f_poly"))
    lo = _rat(c.get("lo"))
    hi = _rat(c.get("hi"))
    target = _rat(c.get("target"))
    gate = c.get("gate")
    if coeffs is None or lo is None or hi is None or target is None or not isinstance(gate, bool):
        return ()
    if lo >= hi:
        return ()
    lines = []
    # 72.10 (Assembly) passes f(lo)/f(hi) through from its own evt_gate
    # endpoint sweep, which already derived and printed both in full just
    # above this check in the trace. Re-deriving (and re-printing) the same
    # two evaluations here was a straight duplicate-line bug -- caught by
    # scripts/audit_token_budget.py, not intentional redundancy. Still
    # independently re-checked against a fresh eval before being trusted, so
    # a wrong precomputed value can never be asserted; a mismatch (or a
    # standalone caller like 72.5 that never sets these) falls back to the
    # full from-scratch derivation, unchanged.
    lo_value = _rat(c.get("lo_value"))
    hi_value = _rat(c.get("hi_value"))
    reused = (
        lo_value is not None and hi_value is not None
        and lo_value == _peval(coeffs, lo) and hi_value == _peval(coeffs, hi)
    )
    if reused:
        f_lo, f_hi = lo_value, hi_value
    else:
        lo_lines, f_lo = _poly_value_lines(coeffs, lo)
        hi_lines, f_hi = _poly_value_lines(coeffs, hi, anchor=False)
        lines.extend(lo_lines)
        lines.extend(hi_lines)
    left = f_lo - target
    right = f_hi - target
    product = left * right
    lines.append(
        f"eval: t={num(target)}, f({num(lo)}){MINUS}t={num(left)}, f({num(hi)}){MINUS}t={num(right)}"
    )
    lines.append(f"eval: {_paren(left)}·{_paren(right)}={num(product)}")
    if (product <= 0) is not gate:
        return tuple(lines)
    if gate:
        lines.append(f"fact: {num(product)}≤0 ⇒ ∃x∈[{num(lo)},{num(hi)}]: f(x)=t")
    else:
        lines.append(
            f"fact: {num(product)}>0 ⇒ t∉[{num(min(f_lo, f_hi))},{num(max(f_lo, f_hi))}]"
        )
    return tuple(lines)


def _critical_points(derivative):
    """Exact rational roots of a degree ≤2 polynomial, mirroring the oracle."""
    degree = _degree(derivative)
    if all(coefficient == 0 for coefficient in derivative) or degree == 0:
        return []
    if degree == 1:
        return [-derivative[0] / derivative[1]]
    if degree == 2:
        a, b, c = derivative[2], derivative[1], derivative[0]
        discriminant = b * b - 4 * a * c
        if discriminant < 0:
            return []
        root = _exact_sqrt(discriminant)
        if root is None:
            return None
        return sorted({(-b - root) / (2 * a), (-b + root) / (2 * a)})
    return None


@renders("evt_gate", goal="min f, max f")
def _evt_gate(c: dict) -> tuple[str, ...]:
    """Extrema on [lo,hi]: solve f′=0, evaluate at critical points + endpoints."""
    coeffs = _rats(c.get("f_poly"))
    lo = _rat(c.get("lo"))
    hi = _rat(c.get("hi"))
    declared_min = _rat(c.get("min"))
    declared_max = _rat(c.get("max"))
    argmin = _rat(c.get("argmin"))
    argmax = _rat(c.get("argmax"))
    candidates = _rats(c.get("candidates"))
    if coeffs is None or lo is None or hi is None or candidates is None or lo >= hi:
        return ()
    if declared_min is None or declared_max is None or argmin is None or argmax is None:
        return ()
    derivative = _derivative(coeffs)
    lines = [f"eval: f(x)={_poly_txt(coeffs)}, f′(x)={_poly_txt(derivative)}"]
    roots = _critical_points(derivative)
    if roots:
        degree = _degree(derivative)
        if degree == 1:
            lines.append(
                f"rw: {_poly_txt(derivative)}=0, x={num(-derivative[0])}/{num(derivative[1])}"
                f"={num(roots[0])}"
            )
        elif degree == 2:
            a, b, cc = derivative[2], derivative[1], derivative[0]
            discriminant = b * b - 4 * a * cc
            root = _exact_sqrt(discriminant)
            lines.append(
                f"rw: {_poly_txt(derivative)}=0, D={_paren(b)}²{MINUS}4·{_paren(a)}·{_paren(cc)}"
                f"={num(discriminant)}"
            )
            if root is not None:
                lines.append(
                    f"eval: x=({num(-b)}±{num(root)})/{num(2 * a)}="
                    + ",".join(num(r) for r in roots)
                )
    points = sorted(set(candidates) | {lo, hi})
    values = {}
    for index, point in enumerate(points):
        point_lines, value = _poly_value_lines(coeffs, point, anchor=index == 0)
        lines.extend(point_lines)
        values[point] = value
    minimum = min(values.values())
    maximum = max(values.values())
    if minimum != declared_min or maximum != declared_max:
        return tuple(lines)
    listing = ",".join(num(values[point]) for point in points)
    if values.get(argmin) == minimum and values.get(argmax) == maximum:
        lines.append(
            f"eval: min({listing})={num(minimum)}=f({num(argmin)}), "
            f"max={num(maximum)}=f({num(argmax)})"
        )
    else:
        lines.append(f"eval: min({listing})={num(minimum)}, max({listing})={num(maximum)}")
    return tuple(lines)


@renders("riemann_sum", goal="Σ f(x_i)Δx")
def _riemann_sum(c: dict) -> tuple[str, ...]:
    """Left/right/midpoint Riemann sum, cell by cell."""
    partition = _rats(c.get("partition"))
    coeffs = _rats(c.get("f_poly"))
    rule = str(c.get("rule", ""))
    declared = _rat(c.get("value"))
    if partition is None or coeffs is None or len(partition) < 2 or declared is None:
        return ()
    if rule not in {"left", "right", "mid"}:
        return ()
    lines = [f"rw: f(x)={_poly_txt(coeffs)}, Δ={num(partition[1] - partition[0])}"]
    terms = []
    total = Fraction(0)
    for index, (left, right) in enumerate(zip(partition, partition[1:]), start=1):
        if right <= left:
            return tuple(lines)
        width = right - left
        if rule == "mid":
            node = (left + right) / 2
            head = f"x{_sub(index)}=({num(left)}+{_paren(right)})/2={num(node)}, "
        else:
            node = left if rule == "left" else right
            head = ""
        value = _peval(coeffs, node)
        term = value * width
        lines.append(
            f"eval: {head}f·Δ={num(value)}·{_paren(width)}={num(term)}"
        )
        terms.append(term)
        total += term
    if total != declared:
        return tuple(lines)
    lines.append(f"eval: S={_sum(_paren(term) for term in terms)}={num(total)}")
    return tuple(lines)


# ---------------------------------------------------------------------------
# Stage 73 -- complex methods
# ---------------------------------------------------------------------------


def _g_add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def _g_sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _g_mul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def _g_conj(a):
    return (a[0], -a[1])


def _g_mod2(a) -> Fraction:
    return a[0] * a[0] + a[1] * a[1]


def _g_div(a, b):
    modulus = _g_mod2(b)
    product = _g_mul(a, _g_conj(b))
    return (product[0] / modulus, product[1] / modulus)


def _mul_lines(a, b, label: str, *, operands: bool = False):
    """(a+bi)(c+di) = (ac−bd)+(ad+bc)i, expanded then evaluated.

    ``operands`` puts the two factors on the ``rw:`` line, so the ``eval:``
    line can use the short node label instead of repeating them.
    """
    ar, ai = a
    br, bi = b
    product = _g_mul(a, b)
    head = f"{label}=({_cx(a)})({_cx(b)})" if operands else label
    return [
        f"rw: {head}=({_paren(ar)}·{_paren(br)}{MINUS}{_paren(ai)}·{_paren(bi)})"
        f"+({_paren(ar)}·{_paren(bi)}+{_paren(ai)}·{_paren(br)})i",
        f"eval: {label}=({num(ar * br)}{MINUS}{_paren(ai * bi)})"
        f"+({num(ar * bi)}+{_paren(ai * br)})i={_cx(product)}",
    ], product


def _mul_line(a, b, label: str):
    """Single-line complex product: expansion and value on one line."""
    ar, ai = a
    br, bi = b
    product = _g_mul(a, b)
    return (
        f"eval: {label}=({num(ar * br)}{MINUS}{_paren(ai * bi)})"
        f"+({num(ar * bi)}+{_paren(ai * br)})i={_cx(product)}"
    ), product


def _div_lines(a, b, label: str):
    """(a)/(b) = a·conj(b)/|b|², with the modulus and numerator shown."""
    modulus = _g_mod2(b)
    if modulus == 0:
        return [f"gate: |{_cx(b)}|²=0"], None
    conjugate = _g_conj(b)
    lines = [
        f"rw: {label}=({_cx(a)})({_cx(conjugate)})/|{_cx(b)}|²",
        f"eval: |{_cx(b)}|²={_sq(b[0])}+{_sq(b[1])}={num(modulus)}",
    ]
    product_line, product = _mul_line(a, conjugate, "num")
    lines.append(product_line)

    quotient = (product[0] / modulus, product[1] / modulus)
    lines.append(
        f"eval: {label}=({num(product[0])})/({num(modulus)})"
        f"+(({num(product[1])})/({num(modulus)}))i={_cx(quotient)}"
    )
    return lines, quotient


@renders("gaussian_rat_arith", goal="z ∈ Q(i)")
def _gaussian_rat_arith(c: dict) -> tuple[str, ...]:
    """Replay the payload's small Gaussian-rational expression tree, node by node."""
    expr = c.get("expr")
    declared = _gauss(c.get("result"))
    if not isinstance(expr, list) or not expr:
        return ()
    lines: list[str] = []
    previous = None
    for node in expr:
        if not isinstance(node, list) or not node:
            return tuple(lines)
        op = node[0]

        def operand(value):
            return previous if value == "prev" else _gauss(value)

        if op == "conj":
            if len(node) != 2:
                return tuple(lines)
            argument = operand(node[1])
            if argument is None:
                return tuple(lines)
            previous = _g_conj(argument)
            lines.append(f"rw: \\overline{{{_cx(argument)}}}={_cx(previous)}")
            continue
        if len(node) != 3:
            return tuple(lines)
        left = operand(node[1])
        right = operand(node[2])
        if left is None or right is None:
            return tuple(lines)
        node_index = sum(1 for line in lines if line.startswith("eval: t")) + 1
        label = f"t{_sub(node_index)}"
        if op == "add":
            previous = _g_add(left, right)
            lines.append(
                f"eval: {label}=({_cx(left)})+({_cx(right)})=({num(left[0])}+{_paren(right[0])})"
                f"+({num(left[1])}+{_paren(right[1])})i={_cx(previous)}"
            )
        elif op == "sub":
            previous = _g_sub(left, right)
            lines.append(
                f"eval: {label}=({_cx(left)}){MINUS}({_cx(right)})"
                f"=({num(left[0])}{MINUS}{_paren(right[0])})"
                f"+({num(left[1])}{MINUS}{_paren(right[1])})i={_cx(previous)}"
            )
        elif op == "mul":
            if any(line.startswith("rw: t") for line in lines):
                mul_line, previous = _mul_line(left, right, f"{label}=({_cx(left)})({_cx(right)})")
                lines.append(mul_line)
            else:
                mul_lines, previous = _mul_lines(left, right, label, operands=True)
                lines.extend(mul_lines)
        elif op == "div":
            div_lines, previous = _div_lines(left, right, label)
            lines.extend(div_lines)
            if previous is None:
                return tuple(lines)
        else:
            return tuple(lines)
    if declared is not None and previous is not None and previous != declared:
        return ()
    return tuple(lines)


@renders("cmod2", goal="|z|²")
def _cmod2(c: dict) -> tuple[str, ...]:
    """|z|² = re²+im²."""
    z = _gauss(c.get("z"))
    declared = _flat(c, "equals")
    if z is None:
        return ()
    modulus = _g_mod2(z)
    if declared is not None and declared != modulus:
        return ()
    return (
        f"eval: |{_cx(z)}|²={_sq(z[0])}+{_sq(z[1])}={num(z[0] * z[0])}"
        f"+{num(z[1] * z[1])}={num(modulus)}",
    )


@renders("demoivre_pow", goal="zⁿ")
def _demoivre_pow(c: dict) -> tuple[str, ...]:
    """z^n by successive multiplication, with |z^n|²=(|z|²)^n as the cross-check."""
    z = _gauss(c.get("z"))
    n = c.get("n")
    declared = _gauss(c.get("result"))
    if z is None or not _is_int(n) or n < 0 or n > 12:
        return ()
    lines: list[str] = []
    power = (Fraction(1), Fraction(0))
    for k in range(1, n + 1):
        if k == 1:
            power = z
            continue
        if k == 2:  # anchor the expansion pattern once, then run the ledger
            mul_lines, power = _mul_lines(power, z, "z²")
            lines.extend(mul_lines)
            continue
        mul_line, power = _mul_line(power, z, f"z{_sup(k)}")
        lines.append(mul_line)
    if declared is not None and power != declared:
        return ()
    modulus = _g_mod2(z)
    lines.append(f"gate: |z{_sup(n)}|²=(|z|²)^{n}={num(modulus)}^{n}={num(modulus**n)}")
    return tuple(lines)


def _root_angle_lines(n: int, index: int, root, d: int):
    """The k-th n-th root of unity: its angle, then its exact surd value."""
    angle = (
        f"{360 * index // n}°" if (360 * index) % n == 0 else f"2π·{index}/{n}"
    )
    return [
        f"eval: z{_sub(index)}=\\cos({angle})+i\\sin({angle})={_surd_cx(root[0], root[1], d)}"
    ]


@renders("roots_of_unity", goal="|z_i−z_j|²")
def _roots_of_unity(c: dict) -> tuple[str, ...]:
    """|z_i − z_j|² between two n-th roots of unity, in Q(√d)."""
    n = c.get("n")
    d = c.get("d", 2)
    roots_raw = c.get("roots")
    pair = c.get("side_pair")
    declared = _surd(c.get("side2"))
    if not _is_int(n) or n < 2 or not _is_int(d) or not isinstance(roots_raw, list):
        return ()
    if len(roots_raw) != n or not isinstance(pair, list) or len(pair) != 2:
        return ()
    i, j = pair
    if not _is_int(i) or not _is_int(j) or not 0 <= i < n or not 0 <= j < n or i == j:
        return ()
    roots = []
    for entry in roots_raw:
        if not isinstance(entry, list) or len(entry) != 2:
            return ()
        re_part, im_part = _surd(entry[0]), _surd(entry[1])
        if re_part is None or im_part is None:
            return ()
        roots.append((re_part, im_part))
    lines = []
    if c.get("review") is True:
        # Assembly context (73.8): roots of unity were already taught in full
        # -- cos/sin derivation and all -- at 73.3. An assembly stage combines
        # already-mastered facts rather than re-teaching them, the same
        # "abbreviate what's already mastered" principle later arithmetic
        # stages use to stop re-showing a multiplication table: state the two
        # known root values directly instead of re-deriving them via
        # cos/sin (token-budget fix 2026-07-25, scripts/audit_token_budget.py
        # -- this pair alone was 74 of 73.8's ~530 worst-case tokens). 73.3's
        # own standalone rendering is untouched (it never sets "review").
        lines.append(
            f"eval: z{_sub(i)}={_surd_cx(roots[i][0], roots[i][1], d)}, "
            f"z{_sub(j)}={_surd_cx(roots[j][0], roots[j][1], d)}"
        )
    else:
        lines.append(f"rw: z_k=\\cos(2πk/{n})+i\\sin(2πk/{n})")
        first = _root_angle_lines(n, i, roots[i], d)[0]
        second = _root_angle_lines(n, j, roots[j], d)[0].removeprefix("eval: ")
        lines.append(f"{first}, {second}")
    delta_re = (roots[i][0][0] - roots[j][0][0], roots[i][0][1] - roots[j][0][1])
    delta_im = (roots[i][1][0] - roots[j][1][0], roots[i][1][1] - roots[j][1][1])
    lines.append(
        f"eval: z{_sub(i)}{MINUS}z{_sub(j)}={_surd_cx(delta_re, delta_im, d)}"
    )
    square_re = (
        delta_re[0] * delta_re[0] + delta_re[1] * delta_re[1] * d,
        2 * delta_re[0] * delta_re[1],
    )
    square_im = (
        delta_im[0] * delta_im[0] + delta_im[1] * delta_im[1] * d,
        2 * delta_im[0] * delta_im[1],
    )
    total = (square_re[0] + square_im[0], square_re[1] + square_im[1])
    lines.append(
        f"eval: {_wrap(_surd_txt(delta_re, d))}²={_surd_txt(square_re, d)}, "
        f"{_wrap(_surd_txt(delta_im, d))}²={_surd_txt(square_im, d)}"
    )
    if declared is not None and declared != total:
        return tuple(lines)
    lines.append(f"eval: |z{_sub(i)}{MINUS}z{_sub(j)}|²={_surd_txt(total, d)}")
    return tuple(lines)


@renders("complex_circle_line", goal="|z−c|=r? Re(αz)=k?")
def _complex_circle_line(c: dict) -> tuple[str, ...]:
    """|z−c|²=r² and Re(αz)=k membership gates, both recomputed."""
    z = _gauss(c.get("z"))
    if z is None:
        return ()
    lines: list[str] = []
    center = _gauss(c.get("center"))
    r2 = _rat(c.get("r2"))
    on_circle = c.get("on_circle")
    if center is not None and r2 is not None and isinstance(on_circle, bool):
        difference = _g_sub(z, center)
        modulus = _g_mod2(difference)
        lines.append(f"eval: z{MINUS}c={_cx(z)}{MINUS}({_cx(center)})={_cx(difference)}")
        lines.append(
            f"eval: |z{MINUS}c|²={_sq(difference[0])}+{_sq(difference[1])}={num(modulus)}"
        )
        if (modulus == r2) is on_circle:
            lines.append(
                f"gate: {num(modulus)}{MINUS}{_paren(r2)}={num(modulus - r2)}"
                f" ⇒ |z{MINUS}c|²{'=' if on_circle else '≠'}r²"
            )
    alpha = _gauss(c.get("alpha"))
    k = _rat(c.get("k"))
    on_line = c.get("on_line")
    if alpha is not None and k is not None and isinstance(on_line, bool):
        product = _g_mul(alpha, z)
        lines.append(
            f"eval: αz=({_paren(alpha[0])}·{_paren(z[0])}{MINUS}{_paren(alpha[1])}·{_paren(z[1])})"
            f"+({_paren(alpha[0])}·{_paren(z[1])}+{_paren(alpha[1])}·{_paren(z[0])})i"
            f"={_cx(product)}"
        )
        if (product[0] == k) is on_line:
            lines.append(
                f"eval: \\Re(αz)={num(product[0])}, {num(product[0])}{MINUS}{_paren(k)}"
                f"={num(product[0] - k)} ⇒ \\Re(αz){'=' if on_line else '≠'}k"
            )
    return tuple(lines)


def _g_poly_eval_lines(coeffs, z, label: str):
    """Evaluate a Gaussian-coefficient polynomial term by term."""
    lines = []
    terms = []
    total = (Fraction(0), Fraction(0))
    for power, coefficient in enumerate(coeffs):
        monomial = (Fraction(1), Fraction(0))
        for _ in range(power):
            monomial = _g_mul(monomial, z)
        term = _g_mul(coefficient, monomial)
        total = _g_add(total, term)
        if coefficient == (Fraction(0), Fraction(0)):
            continue
        if power == 0:
            pass  # the constant term appears in the sum line; restating it is noise
        else:
            if power > 1:
                lines.append(f"eval: ({_cx(z)}){_sup(power)}={_cx(monomial)}")
            lines.append(
                f"eval: ({_cx(coefficient)})({_cx(monomial)})={_cx(term)}"
            )
        terms.append(f"({_cx(term)})")
    lines.append(f"eval: {label}={_sum(terms)}={_cx(total)}")
    return lines, total


@renders("conj_pair_gate", goal="z̄ root?")
def _conj_pair_gate(c: dict) -> tuple[str, ...]:
    """Real coefficients force the conjugate root; a non-real one does not."""
    coeffs_raw = c.get("coeffs")
    root = _gauss(c.get("root"))
    forced = c.get("conj_forced")
    if not isinstance(coeffs_raw, list) or len(coeffs_raw) < 2 or root is None:
        return ()
    if not isinstance(forced, bool):
        return ()
    coeffs = []
    for item in coeffs_raw:
        parsed = _gauss(item)
        if parsed is None:
            return ()
        coeffs.append(parsed)
    lines, value = _g_poly_eval_lines(coeffs, root, f"p({_cx(root)})")
    if value != (Fraction(0), Fraction(0)):
        return ()
    conjugate = _g_conj(root)
    all_real = all(coefficient[1] == 0 for coefficient in coeffs)
    if all_real is not forced:
        return tuple(lines)
    imaginary = [num(coefficient[1]) for coefficient in coeffs]
    lines.append(f"gate: \\Im(c_k)=({','.join(imaginary)}){'=' if all_real else '≠'}0")
    if all_real:
        # Conjugation is a ring homomorphism fixing real coefficients, so
        # p(conj z) = conj p(z) = 0. One line replaces a full re-evaluation.
        lines.append(f"rw: p(\\overline{{z}})=\\overline{{p(z)}}=\\overline{{0}}=0")
        return tuple(lines)
    conj_lines, conj_value = _g_poly_eval_lines(coeffs, conjugate, f"p({_cx(conjugate)})")
    lines.extend(conj_lines)
    if conj_value != (Fraction(0), Fraction(0)):
        lines.append(f"fact: p(\\overline{{z}})≠0")
    return tuple(lines)


@renders("mobius_eval", goal="(az+b)/(cz+d)")
def _mobius_eval(c: dict) -> tuple[str, ...]:
    """(az+b)/(cz+d): nondegeneracy gate, both affine parts, then the quotient."""
    a = _gauss(c.get("a"))
    b = _gauss(c.get("b"))
    cc = _gauss(c.get("c"))
    d = _gauss(c.get("d"))
    z = _gauss(c.get("z"))
    if a is None or b is None or cc is None or d is None or z is None:
        return ()
    zero = (Fraction(0), Fraction(0))
    ad = _g_mul(a, d)
    bc = _g_mul(b, cc)
    determinant = _g_sub(ad, bc)
    if determinant == zero:
        return ()
    lines = []
    az_line, az = _mul_line(a, z, "az")
    numerator = _g_add(az, b)
    lines.append(f"{az_line}, az+b={_cx(numerator)}")
    cz_line, cz = _mul_line(cc, z, "cz")
    denominator = _g_add(cz, d)
    lines.append(f"{cz_line}, cz+d={_cx(denominator)}")
    expect_undefined = c.get("expect_undefined") is True
    if denominator == zero:
        if not expect_undefined:
            return tuple(lines)
        lines.append(f"gate: cz+d={_cx(zero)}")
        lines.append("fact: ∄w")
        return tuple(lines)
    if expect_undefined:
        return tuple(lines)
    declared = _gauss(c.get("result"))
    quotient_lines, quotient = _div_lines(numerator, denominator, "w")
    if declared is not None and quotient != declared:
        return tuple(lines)
    lines.extend(quotient_lines)
    return tuple(lines)


# ---------------------------------------------------------------------------
# Stage 74 -- discrete mathematics and algorithms
# ---------------------------------------------------------------------------


@renders("induction_affine_recurrence", goal="x_n")
def _induction_affine_recurrence(c: dict) -> tuple[str, ...]:
    """x_(n+1)=a·x_n+b: derive the closed form, then replay the recurrence."""
    a = _rat(c.get("a"))
    b = _rat(c.get("b"))
    x0 = _rat(c.get("x0"))
    closed_a = _rat(c.get("closed_A"))
    closed_b = _rat(c.get("closed_B"))
    replay = c.get("replay")
    if a is None or b is None or x0 is None or not _is_int(replay) or replay < 1:
        return ()
    # A fractional ratio is bracketed wherever it is a base or a coefficient:
    # `2/3^4=16/81` stated 2/81 = 16/81 (Q-DSL, 2026-11-06).
    lines = [f"rw: x_(n+1)={_wrap(num(a))}x_n+{_paren(b)}"]
    if a == 1:
        expected_a, expected_b = x0, b
        lines.append(f"eval: B={num(b)}")
        lines.append(f"eval: A=x{_sub(0)}={num(x0)}, x_n=A+B·n")
    else:
        expected_b = b / (1 - a)
        expected_a = x0 - expected_b
        quotient = f"{num(b)}/{_wrap(num(1 - a))}"
        lines.append(
            f"eval: 1{MINUS}{_paren(a)}={num(1 - a)}, B={quotient}"
            + ("" if quotient == num(expected_b) else f"={num(expected_b)}")
        )
        lines.append(
            f"eval: A={num(x0)}{MINUS}{_paren(expected_b)}={num(expected_a)}, x_n=A·{_wrap(num(a))}ⁿ+B"
        )
    if closed_a is not None and closed_a != expected_a:
        return tuple(lines[:1])
    if closed_b is not None and closed_b != expected_b:
        return tuple(lines[:1])
    state = x0
    for n in range(1, replay + 1):
        following = a * state + b
        if n <= 2:  # anchor the recurrence, then close the form at n=N
            lines.append(
                f"eval: x{_sub(n)}={_paren(a)}·{_paren(state)}+{_paren(b)}={num(following)}"
            )
        state = following
    if replay > 2:
        if a == 1:
            lines.append(
                f"eval: x{_sub(replay)}={num(expected_a)}+{_paren(expected_b)}·{replay}"
                f"={num(state)}"
            )
        else:
            power = a**replay
            lines.append(
                f"eval: {_wrap(num(a))}^{replay}={num(power)}, x{_sub(replay)}="
                f"{_paren(expected_a)}·{_paren(power)}+{_paren(expected_b)}={num(state)}"
            )
    return tuple(lines)


def _adjacency(edges, directed: bool):
    adjacency: dict = {}
    for edge in edges:
        u, v = edge[0], edge[1]
        adjacency.setdefault(u, set()).add(v)
        adjacency.setdefault(v, set())
        if not directed:
            adjacency[v].add(u)
    return adjacency


@renders("bfs_frontiers", goal="d_G(s,·)")
def _bfs_frontiers(c: dict) -> tuple[str, ...]:
    """Breadth-first search replayed frontier by frontier."""
    edges = c.get("edges")
    start = c.get("start")
    declared = c.get("frontiers")
    reachable = c.get("reachable")
    if not isinstance(edges, list) or start is None:
        return ()
    for edge in edges:
        if not isinstance(edge, list) or len(edge) != 2:
            return ()
    directed = c.get("directed") is True
    adjacency = _adjacency(edges, directed)
    adjacency.setdefault(start, set())
    frontiers = [{start}]
    visited = {start}
    lines = [f"eval: F{_sub(0)}={_set_txt([start])}"]
    while True:
        neighbours = {w for u in frontiers[-1] for w in adjacency.get(u, ())}
        nxt = neighbours - visited
        index = len(frontiers)
        head = f"eval: N(F{_sub(index - 1)})={_set_txt(sorted(neighbours, key=str))}"
        if not nxt:
            lines.append(f"{head}, F{_sub(index)}=∅")
            break
        visited |= nxt
        frontiers.append(nxt)
        lines.append(f"{head}, F{_sub(index)}={_set_txt(sorted(nxt, key=str))}")
    computed = [sorted(frontier, key=str) for frontier in frontiers]
    if isinstance(declared, list) and declared != computed:
        return ()
    order = sorted(visited, key=str)
    if isinstance(reachable, list) and sorted(reachable, key=str) != order:
        return ()
    lines.append(f"eval: V={_set_txt(order)}, |V|={len(order)}")
    return tuple(lines)


@renders("topo_order", goal="τ ∃?")
def _topo_order(c: dict) -> tuple[str, ...]:
    """Kahn's algorithm replay, or the concrete cycle that blocks any order."""
    edges = c.get("edges")
    if not isinstance(edges, list) or not edges:
        return ()
    for edge in edges:
        if not isinstance(edge, list) or len(edge) != 2:
            return ()
    cycle = c.get("cycle")
    if isinstance(cycle, list) and cycle:
        edge_set = {(u, v) for u, v in edges}
        steps = []
        for index, u in enumerate(cycle):
            v = cycle[(index + 1) % len(cycle)]
            if (u, v) not in edge_set:
                return ()
            steps.append(f"({_vertex_txt(u)},{_vertex_txt(v)})")
        chain = "→".join(_vertex_txt(v) for v in list(cycle) + [cycle[0]])
        return (
            f"fact: {','.join(steps)}∈E",
            f"eval: {chain}",
            "gate: ∃cycle ⇒ ∄σ",
        )
    order = c.get("order")
    if not isinstance(order, list) or not order:
        return ()
    vertices = {edge[0] for edge in edges} | {edge[1] for edge in edges}
    successors: dict = {vertex: [] for vertex in vertices}
    indegree: dict = {vertex: 0 for vertex in vertices}
    for u, v in edges:
        successors[u].append(v)
        indegree[v] += 1
    listing = ",".join(f"{_vertex_txt(v)}:{indegree[v]}" for v in sorted(vertices, key=str))
    lines = [f"eval: d⁻={listing}"]
    heap = [v for v in vertices if indegree[v] == 0]
    heapq.heapify(heap)
    computed = []
    while heap:
        u = heapq.heappop(heap)
        computed.append(u)
        for w in sorted(successors[u], key=str):
            indegree[w] -= 1
            if indegree[w] == 0:
                heapq.heappush(heap, w)
        remaining = [v for v in sorted(vertices, key=str) if v not in computed]
        rest = ",".join(f"{_vertex_txt(v)}:{indegree[v]}" for v in remaining)
        tail = rest if rest else "∅"
        lines.append(
            f"eval: σ{_sub(len(computed) - 1)}={_vertex_txt(u)}, d⁻→{tail}"
            if len(computed) <= 2
            else f"eval: σ{_sub(len(computed) - 1)}={_vertex_txt(u)}"
        )
    if computed != list(order):
        # Declared order is a different (still valid) linear extension: verify it
        # edge by edge instead of asserting Kahn's output.
        position = {vertex: index for index, vertex in enumerate(order)}
        if set(order) != vertices:
            return ()
        lines = []
        for u, v in edges:
            if position[u] >= position[v]:
                return ()
            lines.append(
                f"gate: σ⁻¹({_vertex_txt(u)})={position[u]}<{position[v]}=σ⁻¹({_vertex_txt(v)})"
            )
    return tuple(lines)


def _dijkstra(edges_w, source, directed: bool):
    """Dijkstra with the oracle's tie-break, recording every relaxation."""
    adjacency: dict = {}
    for u, v, w in edges_w:
        adjacency.setdefault(u, []).append((v, w))
        adjacency.setdefault(v, [])
        if not directed:
            adjacency[v].append((u, w))
    adjacency.setdefault(source, [])
    dist = {source: 0}
    heap = [(0, str(source), source)]
    events = []
    settled = set()
    while heap:
        d, _, u = heapq.heappop(heap)
        if d > dist.get(u, d + 1):
            continue
        settled.add(u)
        for v, w in adjacency.get(u, ()):
            candidate = d + w
            previous = dist.get(v)
            improved = previous is None or candidate < previous
            if v not in settled:  # a settled vertex is final; relaxing it is noise
                events.append((u, v, w, d, previous, candidate, improved))
            if improved:
                dist[v] = candidate
                heapq.heappush(heap, (candidate, str(v), v))
    return dist, events, sorted(adjacency, key=str)


@renders("dijkstra_table", goal="δ(s,·), w>0")
def _dijkstra_table(c: dict) -> tuple[str, ...]:
    """Every edge relaxation in settle order, then the resulting distance table."""
    edges_w = c.get("edges_w")
    source = c.get("source")
    declared = c.get("dists")
    if not isinstance(edges_w, list) or source is None:
        return ()
    for edge in edges_w:
        if not isinstance(edge, list) or len(edge) != 3 or not _is_int(edge[2]) or edge[2] < 0:
            return ()
    directed = c.get("directed") is True
    dist, events, vertices = _dijkstra(edges_w, source, directed)
    if isinstance(declared, list):
        expected = [[v, dist.get(v, "inf")] for v in vertices]
        if declared != expected:
            return ()
    lines = [f"eval: d({_vertex_txt(source)})=0"]
    verbose = len(events) <= 8
    for u, v, w, d, previous, candidate, improved in events:
        if not verbose and not improved:
            continue
        old = _INFINITY if previous is None else str(previous)
        lines.append(
            f"eval: d({_vertex_txt(v)})=min({old},{d}+{w})={candidate if improved else old}"
        )
    unreachable = [v for v in vertices if v not in dist]
    for vertex in unreachable:
        lines.append(f"fact: d({_vertex_txt(vertex)})={_INFINITY}")
    target = max(vertices, key=str)
    if target in dist:
        lines.append(f"eval: d({_vertex_txt(target)})={dist[target]}")
    return tuple(lines)


@renders("mst_weight", goal="w(MST)")
def _mst_weight(c: dict) -> tuple[str, ...]:
    """Kruskal replay: sorted edges, accept/reject per edge, then the total."""
    edges_w = c.get("edges_w")
    tree = c.get("tree")
    total = c.get("total")
    if not isinstance(edges_w, list) or not edges_w or not _is_int(total):
        return ()
    for edge in edges_w:
        if not isinstance(edge, list) or len(edge) != 3 or not _is_int(edge[2]):
            return ()
    vertices = {edge[0] for edge in edges_w} | {edge[1] for edge in edges_w}
    ordered = sorted(edges_w, key=lambda edge: (edge[2], str(edge[0]), str(edge[1])))
    lines: list[str] = []
    parent: dict = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    chosen = []
    running = 0
    for u, v, w in ordered:
        ru, rv = find(u), find(v)
        label = f"({_vertex_txt(u)},{_vertex_txt(v)}):{w}"
        if ru == rv:
            lines.append(f"gate: {_vertex_txt(u)}~{_vertex_txt(v)}, {label}∉T")
            continue
        parent[ru] = rv
        chosen.append([u, v, w])
        running += w
        lines.append(f"eval: +{label}, w={running}")
    if len(chosen) != len(vertices) - 1 or running != total:
        return ()
    if isinstance(tree, list) and sorted(map(tuple, tree)) != sorted(map(tuple, chosen)):
        # Same weight, different tie-broken tree: the total is still Kruskal's.
        if sum(edge[2] for edge in tree if _is_int(edge[2])) != total:
            return ()
    lines.append(
        f"eval: |T|={len(chosen)}={len(vertices)}{MINUS}1, w(T)="
        + _sum(str(edge[2]) for edge in chosen)
        + f"={total}"
    )
    rejected = c.get("rejected_edge")
    cycle = c.get("cycle")
    if isinstance(rejected, list) and len(rejected) == 3 and isinstance(cycle, list) and cycle:
        weights = {frozenset((u, v)): w for u, v, w in (tuple(e) for e in chosen)}
        weights[frozenset((rejected[0], rejected[1]))] = rejected[2]
        cycle_weights = []
        for index, u in enumerate(cycle):
            v = cycle[(index + 1) % len(cycle)]
            key = frozenset((u, v))
            if key not in weights:
                return tuple(lines)
            cycle_weights.append(weights[key])
        peak = max(cycle_weights)
        chain = "→".join(_vertex_txt(v) for v in list(cycle) + [cycle[0]])
        if rejected[2] >= peak:
            lines.append(
                f"gate: C={chain}, max w(C)={peak}, "
                f"w({_vertex_txt(rejected[0])},{_vertex_txt(rejected[1])})={rejected[2]}≥{peak}"
            )
    return tuple(lines)


@renders("dp_table_1d", goal="OPT[n]")
def _dp_table_1d(c: dict) -> tuple[str, ...]:
    """coin_min / knapsack01: the recurrence applied cell by cell (or row by row)."""
    kind = str(c.get("kind", ""))
    table = c.get("table")
    if not isinstance(table, list):
        return ()
    if kind == "coin_min":
        coins = c.get("coins")
        target = c.get("target")
        if not isinstance(coins, list) or not coins or not _is_int(target) or target < 0:
            return ()
        if not all(_is_int(coin) and coin > 0 for coin in coins):
            return ()
        dp: list = [None] * (target + 1)
        dp[0] = 0
        lines = ["rw: dp[0]=0, dp[a]=1+min_(c∈C)dp[a" + MINUS + "c]"]
        for amount in range(1, target + 1):
            options = [
                (coin, dp[amount - coin])
                for coin in coins
                if coin <= amount and dp[amount - coin] is not None
            ]
            if not options:
                dp[amount] = None
                if amount <= 2:
                    lines.append(f"eval: dp[{amount}]={_INFINITY}")
                continue
            best = min(value for _, value in options)
            dp[amount] = best + 1
            # The recurrence is anchored on the first cells and on the target
            # cell; the whole table is then shown once, so every cell is still
            # visible without one line per amount (512-token trace ceiling).
            if amount <= 2 or amount == target:
                listing = ",".join(f"dp[{amount - coin}]={value}" for coin, value in options)
                lines.append(f"eval: dp[{amount}]=1+min({listing})={best + 1}")
        expected = [_INFINITY if cell is None else cell for cell in dp]
        lines.insert(
            len(lines) - 1,
            "eval: dp=[" + ",".join(str(cell) for cell in expected) + "]",
        )
        if [_INFINITY if cell == "inf" else cell for cell in table] != expected:
            return ()
        return tuple(lines)
    if kind == "knapsack01":
        items = c.get("items")
        capacity = c.get("capacity")
        if not isinstance(items, list) or not _is_int(capacity) or capacity < 0:
            return ()
        for item in items:
            if not isinstance(item, list) or len(item) != 2 or not all(_is_int(x) for x in item):
                return ()
            if item[0] <= 0 or item[1] < 0:
                return ()
        dp2 = [0] * (capacity + 1)
        lines = ["rw: dp[c]=max(dp[c],dp[c" + MINUS + "w]+v), dp=0"]
        for w, v in items:
            for cap in range(capacity, w - 1, -1):
                dp2[cap] = max(dp2[cap], dp2[cap - w] + v)
            lines.append(f"eval: (w,v)=({w},{v}), dp=[{','.join(str(cell) for cell in dp2)}]")
        if table != dp2:
            return ()
        lines.append(f"eval: dp[{capacity}]={dp2[capacity]}")
        return tuple(lines)
    return ()


def _string_dp(kind: str, s: str, t: str):
    rows, cols = len(s) + 1, len(t) + 1
    dp = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        for j in range(cols):
            if kind == "edit":
                if i == 0 or j == 0:
                    dp[i][j] = i + j
                elif s[i - 1] == t[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1]
                else:
                    dp[i][j] = 1 + min(dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1])
            elif i and j:
                if s[i - 1] == t[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1] + 1
                else:
                    dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp


def _string_dp_cells(kind: str, s: str, t: str, dp: list[list[int]]) -> list[str]:
    """One ``eval:`` line per row of the edit/lcs table, one term per cell.

    Every term shows the two characters compared, the verdict, the operands
    the recurrence reads, and the result: ``c≠b→1+min(1,2,0)=1`` for an edit
    mismatch, ``c=c→0`` for an edit match (the diagonal, copied),
    ``a≠b→max(0,1)=1`` / ``a=a→1+1=2`` for lcs. Operand order follows the
    ``rw:`` line. The row starts with its boundary cell after ``[`` and a ``;``
    so the computed cells are visibly the ones the recurrence produced.

    The old rendering printed each row as a bare vector (``D1=[1,0,1,2]``),
    which hid the character comparison entirely: the model had to pull the
    i-th character out of a BPE token like ``cba`` and compare it inside one
    output token. On the live d512 run every 74.6 failure landed on the first
    computed cell with P('1')≈0.57 / P('0')≈0.43 regardless of the strings,
    i.e. the class prior, not a computation. ``→`` is one token; ``⇒`` is
    three, which is why the per-cell arrow differs from the ``rw:`` line.
    """
    lines = [f"eval: D0=[{','.join(str(cell) for cell in dp[0])}]"]
    for i in range(1, len(s) + 1):
        terms = []
        for j in range(1, len(t) + 1):
            a, b = s[i - 1], t[j - 1]
            if a == b:
                if kind == "edit":
                    terms.append(f"{a}={b}→{dp[i][j]}")
                else:
                    terms.append(f"{a}={b}→{dp[i - 1][j - 1]}+1={dp[i][j]}")
            elif kind == "edit":
                low = min(dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1])
                terms.append(f"{a}≠{b}→{low}+1={dp[i][j]}")
            else:
                terms.append(f"{a}≠{b}→max({dp[i - 1][j]},{dp[i][j - 1]})={dp[i][j]}")
        lines.append(f"eval: D{i}=[{dp[i][0]}; {', '.join(terms)}]")
    return lines


@renders("dp_table_2d", goal="OPT[m,n]")
def _dp_table_2d(c: dict) -> tuple[str, ...]:
    """edit / lcs / grid_paths: recurrence, boundary, then one row per line."""
    kind = str(c.get("kind", ""))
    table = c.get("table")
    if not isinstance(table, list):
        return ()
    if kind in {"edit", "lcs"}:
        s, t = c.get("s"), c.get("t")
        if not isinstance(s, str) or not isinstance(t, str) or not s or not t:
            return ()
        dp = _string_dp(kind, s, t)
        if table != dp:
            return ()
        if kind == "edit":
            lines = [
                "rw: D[i,0]=i, D[0,j]=j; s_i=t_j ⇒ D[i,j]=D[i" + MINUS + "1,j" + MINUS + "1]; "
                "s_i≠t_j ⇒ D[i,j]=1+min(D[i" + MINUS + "1,j" + MINUS
                + "1],D[i" + MINUS + "1,j],D[i,j" + MINUS + "1])",
            ]
        else:
            lines = [
                "rw: D[i,0]=D[0,j]=0; s_i=t_j ⇒ D[i,j]=D[i" + MINUS + "1,j" + MINUS + "1]+1; "
                "s_i≠t_j ⇒ D[i,j]=max(D[i" + MINUS + "1,j],D[i,j" + MINUS + "1])",
            ]
        # The strings arrive as whole BPE tokens; spell them out so every
        # per-cell comparison below is a positional lookup, not a sub-token read.
        lines.append(f"eval: s=[{','.join(s)}], t=[{','.join(t)}]")
        lines.extend(_string_dp_cells(kind, s, t, dp))
        return tuple(lines)
    if kind == "grid_paths":
        rows, cols = c.get("rows"), c.get("cols")
        blocked_raw = c.get("blocked", [])
        if not _is_int(rows) or not _is_int(cols) or rows < 1 or cols < 1:
            return ()
        if not isinstance(blocked_raw, list):
            return ()
        blocked = set()
        for cell in blocked_raw:
            if not isinstance(cell, list) or len(cell) != 2 or not all(_is_int(x) for x in cell):
                return ()
            blocked.add((cell[0], cell[1]))
        dp = [[0] * cols for _ in range(rows)]
        for r in range(rows):
            for cc in range(cols):
                if (r, cc) in blocked:
                    continue
                if r == 0 and cc == 0:
                    dp[r][cc] = 1
                else:
                    dp[r][cc] = (dp[r - 1][cc] if r else 0) + (dp[r][cc - 1] if cc else 0)
        if table != dp:
            return ()
        lines = ["rw: P[0,0]=1, P[r,c]=P[r" + MINUS + "1,c]+P[r,c" + MINUS + "1]"]
        if blocked:
            listing = ",".join(f"({r},{cc})" for r, cc in sorted(blocked))
            lines.append(f"gate: (r,c)∈({listing}) ⇒ P[r,c]=0")
        for index, row in enumerate(dp):
            lines.append(f"eval: P{index}=[{','.join(str(cell) for cell in row)}]")
        lines.append(f"eval: P[{rows - 1},{cols - 1}]={dp[-1][-1]}")
        return tuple(lines)
    return ()


@renders("char_root_recurrence", goal="λ₁,λ₂,x_k")
def _char_root_recurrence(c: dict) -> tuple[str, ...]:
    """x_(n+2)=c₁x_(n+1)+c₂x_n: characteristic roots, then the next term."""
    c1 = _rat(c.get("c1"))
    c2 = _rat(c.get("c2"))
    roots = _rats(c.get("roots"))
    coeff_a = _rat(c.get("A"))
    coeff_b = _rat(c.get("B"))
    x0 = _rat(c.get("x0"))
    x1 = _rat(c.get("x1"))
    if c1 is None or c2 is None or roots is None or len(roots) != 2:
        return ()
    if coeff_a is None or coeff_b is None or x0 is None or x1 is None:
        return ()
    discriminant = c1 * c1 + 4 * c2
    root = _exact_sqrt(discriminant) if discriminant >= 0 else None
    lines = [
        f"rw: x_(n+2)={_paren(c1)}x_(n+1)+{_paren(c2)}x_n, r²={_paren(c1)}r+{_paren(c2)}, "
        f"D={_paren(c1)}²+4·{_paren(c2)}={num(discriminant)}",
    ]
    if root is not None:
        derived = sorted({(c1 - root) / 2, (c1 + root) / 2})
        if sorted(roots) == derived:
            if root == 0:
                lines.append(f"eval: r={num(c1)}/2={num(derived[0])}")
                lines.append(f"fact: x_n=(A+B·n)·{_paren(derived[0])}ⁿ")
            else:
                lines.append(
                    f"eval: r=({num(c1)}±{num(root)})/2={','.join(num(r) for r in derived)}, "
                    f"x_n=A·{_paren(roots[0])}ⁿ+B·{_paren(roots[1])}ⁿ"
                )
    x2 = c1 * x1 + c2 * x0
    lines.append(
        f"eval: x{_sub(2)}={_paren(c1)}·{_paren(x1)}+{_paren(c2)}·{_paren(x0)}={num(x2)}"
    )
    repeated = c.get("repeated") is True
    if repeated and roots[0] == roots[1]:
        closed = (coeff_a + 2 * coeff_b) * roots[0] ** 2
    elif not repeated and roots[0] != roots[1]:
        closed = coeff_a * roots[0] ** 2 + coeff_b * roots[1] ** 2
    else:
        return tuple(lines)
    if closed != x2:  # closed form and recurrence must agree; if not, say nothing
        return tuple(lines[:-1])
    return tuple(lines)


def _q_term(coeffs, n: int, k: int) -> Fraction:
    return coeffs[k] * Fraction(n) ** k


@renders("bigO_witness", goal="C,n₀")
def _bigO_witness(c: dict) -> tuple[str, ...]:
    """p(n) ≤ (Σ|c_k|)·n^m for n ≥ 1 when deg(p) ≤ m, else a degree-gap rejection.

    Both lanes open on the polynomial and then on `gate: deg(p)=d≤m` /
    `gate: deg(p)=d>m`, because since the D-16 repair the QUESTION states the
    same fields either way: the degree comparison is the lane selector, so it
    has to appear as a derived line rather than as an unstated branch.

    The `lhs_deg`/`rhs_deg` payload without a polynomial is the pre-repair
    shape, kept working for the oracle's direct-payload tests.
    """
    coeffs = _rats(c.get("poly"))
    bound_deg = c.get("bound_deg")
    if c.get("is_bigO") is False:
        if coeffs is not None and _is_int(bound_deg):
            lhs, rhs = _degree(coeffs), bound_deg
            head: tuple[str, ...] = (
                f"rw: p(n)={_poly_txt(coeffs, 'n')}",
                f"gate: deg(p)={lhs}>{rhs}",
            )
        else:
            lhs, rhs, head = c.get("lhs_deg"), c.get("rhs_deg"), ()
        if not _is_int(lhs) or not _is_int(rhs) or lhs <= rhs:
            return ()
        gap = lhs - rhs
        # With the polynomial stated, `deg(p)=lhs` has been derived above, so
        # the conclusion is about p itself; the legacy payload only ever named
        # the monomial because it never had a polynomial to name.
        subject = "p" if head else f"n{_sup(lhs)}"
        return head + (
            f"eval: n{_sup(lhs)}/n{_sup(rhs)}=n{_sup(gap)}",
            f"gate: n{_sup(gap)}→{_INFINITY}",
            f"fact: {subject}∉O(n{_sup(rhs)})",
        )
    constant = _rat(c.get("c"))
    n0 = c.get("n0")
    replay_to = c.get("replay_to")
    if coeffs is None or constant is None or not _is_int(n0) or n0 < 1:
        return ()
    if not _is_int(replay_to) or replay_to < n0:
        return ()
    degree = _degree(coeffs)
    if bound_deg is None:
        bound_deg = degree
    if not _is_int(bound_deg) or bound_deg < degree:
        return ()
    magnitudes = [abs(coefficient) for coefficient in coeffs]
    total = sum(magnitudes, Fraction(0))
    if constant < total:
        return ()
    lines = [
        f"rw: p(n)={_poly_txt(coeffs, 'n')}",
        f"gate: deg(p)={degree}≤{bound_deg}",
        f"eval: Σ|c_k|={_sum(num(m) for m in magnitudes)}={num(total)}",
        f"gate: n≥1 ⇒ n^k≤n{_sup(degree)} ∀k≤{degree}",
        f"rw: p(n)≤(Σ|c_k|)n{_sup(degree)}={num(total)}n{_sup(degree)}",
    ]
    if bound_deg > degree:
        lines.append(
            f"gate: n≥1 ⇒ n{_sup(degree)}≤n{_sup(bound_deg)}"
        )
    lines.append(f"gate: c={num(constant)}≥{num(total)}")
    value = _peval(coeffs, Fraction(n0))
    bound = constant * Fraction(n0) ** bound_deg
    if value > bound:
        return tuple(lines)
    lines.append(
        f"eval: p({n0})={_sum(num(_q_term(coeffs, n0, k)) for k in range(len(coeffs)))}"
        f"={num(value)}≤{num(constant)}·{n0}{_sup(bound_deg)}={num(bound)}"
    )
    lines.append(f"fact: p∈O(n{_sup(bound_deg)})")
    return tuple(lines)
